from datetime import date
from pathlib import Path

import pytest

from abacus.formats import ParseError, parse, to_cents

CHECKING_PERIOD = date(2026, 9, 1), date(2026, 9, 30)
CARD_PERIOD = date(2026, 8, 15), date(2026, 9, 14)
FIXTURES = Path(__file__).parent / "fixtures"


def read(name):
    return (FIXTURES / name).read_bytes()


@pytest.mark.parametrize("text,cents", [
    ("12.30", 1230), ("12.3", 1230), ("12", 1200), ("-4.50", -450), ("+500.00", 50000), ("-0.01", -1), (" 7.05 ", 705),
])
def test_to_cents_accepts_plain_amounts(text, cents):
    assert to_cents(text) == cents


@pytest.mark.parametrize("text", ["", "abc", "1.234", "1,000.00", "$5.00", "1e3", "--1.00", "."])
def test_to_cents_rejects_anything_else(text):
    with pytest.raises(ValueError):
        to_cents(text)


def test_checking_layout_keeps_signs_rows_and_raw_cells():
    rows = parse(read("checking_basic.csv"), "checking_v1", *CHECKING_PERIOD)
    assert [r.amount_cents for r in rows] == [250000, -450, -450, -50000, -2999]
    assert [r.row_number for r in rows] == [2, 3, 4, 5, 6]
    assert rows[0].posted_date == date(2026, 9, 2)
    assert rows[0].transaction_date is None
    assert rows[1].raw == {"Date": "09/03/2026", "Description": "Coffee Shop 12", "Amount": "-4.50", "Running Bal.": "7495.50"}


def test_card_layout_turns_bank_signs_into_amount_owed():
    rows = parse(read("card_basic.csv"), "card_v1", *CARD_PERIOD)
    # The bank shows charges as negative; Abacus stores the change in amount owed: charges up, payments down.
    assert [r.amount_cents for r in rows] == [4210, 1200, 1200, -50000, -1000]
    assert rows[3].raw["Amount"] == "500.00"


def test_tab_checking_skips_only_the_opening_balance_and_preserves_source_lines():
    rows = parse(read("checking_activity.csv"), "checking_v1", *CHECKING_PERIOD)
    assert [row.row_number for row in rows] == [9, 10]
    assert [row.amount_cents for row in rows] == [250000, -53899]
    assert rows[0].description == "Fixture payment, first installment"
    assert rows[0].raw["Amount"] == "2,500.00"


@pytest.mark.parametrize("original,replacement,line", [
    (b"\t\t5,000.00\n09/02", b"\t\t5,001.00\n09/02", 8),
    (b"2,500.00\t7,500.00", b"25,00.00\t7,500.00", 9),
    (b"09/10/2026\tFixture", b"10/01/2026\tFixture", 10),
])
def test_tab_checking_rejects_invalid_rows(original, replacement, line):
    data = read("checking_activity.csv").replace(original, replacement)
    with pytest.raises(ParseError) as caught:
        parse(data, "checking_v1", *CHECKING_PERIOD)
    assert [error.row_number for error in caught.value.errors] == [line]


@pytest.mark.parametrize("with_summary", [True, False])
def test_card_activity_keeps_source_lines_dates_and_signs(with_summary):
    data = read("card_activity.csv")
    if not with_summary:
        data = b"\n".join(data.splitlines()[4:])
    rows = parse(data, "card_v1", *CARD_PERIOD)
    first = 6 if with_summary else 2
    assert [row.row_number for row in rows] == list(range(first, first + 3))
    assert [row.amount_cents for row in rows] == [4210, -2500, -500]
    assert rows[0].posted_date == date(2026, 8, 15)
    assert rows[0].transaction_date == date(2026, 8, 14)
    assert rows[0].raw["Reference ID"] == "FAKE1"


def test_card_activity_reports_bad_header_at_physical_line():
    data = read("card_activity.csv").replace(b"CardHolder Name,", b'Card"Holder Name,')
    with pytest.raises(ParseError) as caught:
        parse(data, "card_v1", *CARD_PERIOD)
    assert caught.value.errors[0].row_number == 5
    assert "quote" in caught.value.errors[0].message


def test_reports_every_bad_row_not_just_the_first():
    with pytest.raises(ParseError) as caught:
        parse(read("checking_invalid.csv"), "checking_v1", *CHECKING_PERIOD)
    assert [e.row_number for e in caught.value.errors] == [3, 4]
