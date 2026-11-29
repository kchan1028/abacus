"""CSV layouts and parsing. The only module that reads raw CSV cells or turns text into cents."""
import csv
import io
import re
from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class Layout:
    kind: str  # the account kind this layout belongs to: checking or card
    header: tuple[str, ...]
    date_format: str
    posted_column: str
    description_column: str
    amount_column: str
    # Multiplies the bank's amount into the sign convention in docs/architecture.md:
    # the signed change to the account's balance as its statement shows it.
    amount_sign: int
    transaction_date_column: str | None = None


# Bank of America layout IDs saved on accounts. The card account accepts both
# the original layout below and the card activity download layout.
LAYOUTS: dict[str, Layout] = {
    "checking_v1": Layout(
        kind="checking",
        header=("Date", "Description", "Amount", "Running Bal."),
        date_format="%m/%d/%Y",
        posted_column="Date",
        description_column="Description",
        amount_column="Amount",
        amount_sign=1,  # deposits positive, withdrawals negative
    ),
    "card_v1": Layout(
        kind="card",
        header=("Posted Date", "Reference Number", "Payee", "Address", "Amount"),
        date_format="%m/%d/%Y",
        posted_column="Posted Date",
        description_column="Payee",
        amount_column="Amount",
        amount_sign=-1,  # this layout shows charges as negative
    ),
}

CARD_ACTIVITY_LAYOUT = Layout(
    kind="card",
    header=("CardHolder Name", "Account/Card Number - last 4 digits", "Posting Date",
            "Trans. Date", "Reference ID", "Description", "Amount", "MCC",
            "Merchant Category", "Transaction Type", "Expense Category"),
    date_format="%m/%d/%Y",
    posted_column="Posting Date",
    description_column="Description",
    amount_column="Amount",
    amount_sign=1,
    transaction_date_column="Trans. Date",
)
CARD_ACTIVITY_SUMMARY = ("Description", "Total credits", "Total debits")


@dataclass(frozen=True)
class ParsedRow:
    row_number: int
    posted_date: date
    transaction_date: date | None
    description: str
    amount_cents: int
    raw: dict[str, str]


@dataclass(frozen=True)
class RowError:
    row_number: int
    message: str


class ParseError(Exception):
    def __init__(self, errors: list[RowError]):
        super().__init__(f"{len(errors)} problem(s) in file")
        self.errors = errors


_AMOUNT = re.compile(r"([+-]?)(\d+)(?:\.(\d{1,2}))?")
_GROUPED_AMOUNT = re.compile(r"[+-]?\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?")
_BALANCE_DATE = r"\d{1,2}/\d{1,2}/\d{4}"
# Far above any real statement amount and well inside SQLite's 64-bit integers: one trillion dollars.
MAX_ABS_CENTS = 100_000_000_000_000


def to_cents(text: str) -> int:
    """Plain amounts only: optional sign, digits, up to two decimals. No separators, symbols or exponents."""
    match = _AMOUNT.fullmatch(text.strip())
    if not match:
        raise ValueError(f"not a plain amount with at most two decimals: {text!r}")
    sign, whole, fraction = match.groups()
    cents = int(whole) * 100 + int((fraction or "0").ljust(2, "0"))
    if cents > MAX_ABS_CENTS:
        raise ValueError(f"amount {text.strip()} is larger than any statement amount Abacus accepts")
    return -cents if sign == "-" else cents


def parse(data: bytes, layout_id: str, period_start: date, period_end: date) -> list[ParsedRow]:
    """Parse a whole file. Returns every row, or raises ParseError listing every bad row."""
    layout = LAYOUTS[layout_id]
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ParseError([RowError(1, "the file is not UTF-8 text")]) from None

    delimiter = "\t" if layout_id == "checking_v1" and "\t" in text.partition("\n")[0] else ","
    records, malformed = _records(text, delimiter)
    header_errors = [e for e in malformed if e.row_number == 1]
    if header_errors or (not records and malformed):
        raise ParseError(header_errors or malformed)  # without a readable header no row can be checked
    header_line = 1
    opening_balance = None
    if layout_id == "card_v1":
        if _has_card_activity_summary(records):
            records = records[4:]
            layout = CARD_ACTIVITY_LAYOUT
            header_line = 5
        elif records and tuple(cell.strip() for cell in records[0][1]) == CARD_ACTIVITY_LAYOUT.header:
            layout = CARD_ACTIVITY_LAYOUT
    elif delimiter == "\t" and _has_checking_summary(records):
        opening_balance = records[1][1]
        records = records[6:]
        header_line = 7
    if not records or records[0][0] != header_line or tuple(cell.strip() for cell in records[0][1]) != layout.header:
        found = ", ".join(records[0][1]) if records else "an empty file"
        expected = ", ".join(layout.header)
        header_errors = [error for error in malformed if error.row_number == header_line]
        raise ParseError(header_errors or [RowError(header_line, f"header does not match {layout_id}: expected {expected}; found {found}")])

    rows: list[ParsedRow] = []
    errors: list[RowError] = []
    transactions = records[1:]
    if opening_balance and transactions and _is_opening_balance_row(transactions[0][1], opening_balance):
        transactions = transactions[1:]
    for row_number, cells in transactions:
        if not cells:
            continue  # an empty line; separators or a quoted empty field are validated like any other row
        if len(cells) != len(layout.header):
            errors.append(RowError(row_number, f"expected {len(layout.header)} cells, found {len(cells)}"))
            continue
        raw = dict(zip(layout.header, cells))
        problems: list[str] = []
        posted = _date(raw[layout.posted_column], layout.date_format, problems, "posted date")
        transaction_date = None
        if layout.transaction_date_column:
            transaction_date = _date(raw[layout.transaction_date_column], layout.date_format, problems, "transaction date")
        try:
            amount_text = raw[layout.amount_column]
            if delimiter == "\t" and _GROUPED_AMOUNT.fullmatch(amount_text.strip()):
                amount_text = amount_text.replace(",", "")
            amount = to_cents(amount_text) * layout.amount_sign
        except ValueError as exc:
            problems.append(str(exc))
        if posted and not period_start <= posted <= period_end:
            problems.append(f"posted date {posted} is outside the statement period {period_start} to {period_end}")
        if problems:
            errors.append(RowError(row_number, "; ".join(problems)))
            continue
        rows.append(ParsedRow(row_number, posted, transaction_date, raw[layout.description_column].strip(), amount, raw))

    errors.extend(malformed)
    if errors:
        raise ParseError(sorted(errors, key=lambda e: e.row_number))
    return rows


def _has_card_activity_summary(records: list[tuple[int, list[str]]]) -> bool:
    if len(records) < 4 or records[3] != (4, []):
        return False
    return all(
        line == index and len(cells) == 5 and cells[0].strip() == label
        and all(not cell.strip() for cell in cells[1:4])
        for index, ((line, cells), label) in enumerate(zip(records, CARD_ACTIVITY_SUMMARY), start=1)
    )


def _has_checking_summary(records: list[tuple[int, list[str]]]) -> bool:
    if len(records) < 6 or records[5] != (6, []):
        return False
    labels = ("Description", f"Beginning balance as of {_BALANCE_DATE}", "Total credits", "Total debits",
              f"Ending balance as of {_BALANCE_DATE}")
    return all(
        line == index and len(cells) == 3 and not cells[1].strip()
        and re.fullmatch(label, cells[0].strip())
        for index, ((line, cells), label) in enumerate(zip(records, labels), start=1)
    )


def _is_opening_balance_row(cells: list[str], summary: list[str]) -> bool:
    label = summary[0].strip()
    return len(cells) == 4 and [cell.strip() for cell in cells] == [
        label.rsplit(" ", 1)[-1], label, "", summary[2].strip(),
    ]


def _records(text: str, delimiter: str) -> tuple[list[tuple[int, list[str]]], list[RowError]]:
    """CSV records with the file line each one starts on, and the malformed records (RFC 4180).

    Malformed records are left out of the returned records, so the rest of the file is still validated
    and every problem is reported. Python's reader stops at an unclosed quote, and accepts a quote inside
    an unquoted field as a literal character; both are malformed here.
    """
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=delimiter, strict=True)
    records: list[tuple[int, list[str]]] = []
    malformed = [RowError(line, "malformed CSV: a quote inside an unquoted field") for line in _bare_quote_lines(text, delimiter)]
    bad_lines = {e.row_number for e in malformed}
    start = 1
    try:
        for cells in reader:
            if start not in bad_lines:
                records.append((start, cells))
            start = reader.line_num + 1
    except csv.Error as exc:
        if start not in bad_lines:
            malformed.append(RowError(start, f"malformed CSV starting here, probably an unclosed quote ({exc})"))
    return records, malformed


def _bare_quote_lines(text: str, delimiter: str) -> list[int]:
    """Start lines of records that contain a quote inside a field that does not begin with a quote."""
    lines: list[int] = []
    line = record_start = 1
    state = "field_start"  # field_start | unquoted | quoted | after_quote
    i = 0
    while i < len(text):
        char = text[i]
        if char == "\r" and text[i + 1:i + 2] == "\n":
            i += 1
            char = "\n"
        if state == "quoted":
            if char == '"':
                if text[i + 1:i + 2] == '"':
                    i += 1  # escaped quote
                else:
                    state = "after_quote"
            elif char in "\r\n":
                line += 1
        elif char in "\r\n":
            line += 1
            record_start = line
            state = "field_start"
        elif char == delimiter:
            state = "field_start"
        elif char == '"':
            if state == "field_start":
                state = "quoted"
            elif state == "unquoted" and (not lines or lines[-1] != record_start):
                lines.append(record_start)
        elif state == "field_start":
            state = "unquoted"
        i += 1
    return lines


def _date(text: str, date_format: str, problems: list[str], label: str) -> date | None:
    try:
        return datetime.strptime(text.strip(), date_format).date()
    except ValueError:
        problems.append(f"{label} {text!r} is not a valid {date_format} date")
        return None
