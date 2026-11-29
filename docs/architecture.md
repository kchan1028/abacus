# Architecture

Status: Proposed (2026-11-29) until M1 code implements it; its stack and storage choices are Accepted in [ADR 0001](decisions/0001-python-local-screen.md) and [ADR 0002](decisions/0002-local-sqlite-storage.md). It covers SPEC.md M1. Requirements are in [SPEC.md](../SPEC.md) and [product.md](../product.md); decisions are in [decisions/](decisions/README.md).

## What exists today (implemented)

Documentation and the Markdown link check (`scripts/check-doc-links.mjs`, run by `.github/workflows/docs.yml`). No application code. Everything below is Planned.

## Constraints from the spec

- One checking account and one card, each bank's standard CSV for a closed statement period ([SPEC.md 2.1](../SPEC.md#21-scope)).
- Runs only on the owner's computer; data stays on an encrypted disk, outside backups, with a delete-everything step ([product.md D3](../product.md#open-decisions)).
- Money in integer cents; source values and both dates kept; every exported amount traces to a source row or a documented adjustment ([SPEC.md 3](../SPEC.md#3-ledger-and-review-rules)).
- Statement text and financial details never appear in logs.

## Stack

Python 3.12 or later, standard library only at runtime: `sqlite3`, `csv`, `decimal`, `hashlib`, `http.server`, `html`, `secrets`. Tests use pytest. The review interface is a local screen: plain HTML forms served on `127.0.0.1`, with no JavaScript framework. See [ADR 0001](decisions/0001-python-local-screen.md).

## Workflow

```text
 bank CSV ──► importer ──► formats.parse ──errors?──► reject whole file (nothing written)
 (path you       │              │ rows
  type in)       │              ▼
                 │        sha256 already imported for this account? ──yes──► skip, say so
                 │              │ no
                 │              ▼
                 │        duplicates.pair(incoming, existing in overlapping dates)
                 │              │ held pairs + new rows
                 ▼              ▼
              store.transaction():  import_file + source_rows + transactions
                                    + duplicate_pairs + audit_event   (one COMMIT)

 statement balances ──► store.set_balances ──► reconcile.statement() ──► difference
 review screen ──► duplicates: same | different      transfers: confirm card payment
                   classify: category | CPA question  split (only if the month needs it)
 export ──► blockers? ──yes──► DRAFT export only, with counts of what blocks handoff
                │ no
                ▼
          handoff export: ledger.csv, reconciliation.csv, cpa-questions.csv, manifest.txt
```

## Modules

Package `src/abacus/`. Eight modules ([ADR 0001](decisions/0001-python-local-screen.md) records the arrangement).

| Module | Owns | Writes to the database? |
|---|---|---|
| `formats.py` | CSV layouts (expected header, date format, sign rule, which columns hold which value) and parsing one file into rows or a list of row errors | No (pure) |
| `importer.py` | One import: hash the file, check for an exact reimport, call `formats`, call `duplicates`, then write through `store` in one transaction | Through `store` only |
| `store.py` | The SQLite schema, constraints, every write, the audit log and the ledger revision | Yes, the only writer |
| `duplicates.py` | Matching keys, which existing rows an incoming file overlaps, pairing suspected duplicates | No (pure) |
| `transfers.py` | Card payment candidates between checking and card | No (pure) |
| `reconcile.py` | Statement math: movement, calculated closing, difference; income and expense totals | No (pure) |
| `export.py` | The three export files, the manifest, blocker rules, deterministic ordering and formatting | No; reads through `store` |
| `web.py` | The local screen: server, token, pages and forms; `python -m abacus` starts it through a two-line `__main__.py` | Through `store` only |

Rules that keep this arrangement safe:

- **One writer.** Only `store.py` opens a write transaction. `duplicates`, `transfers` and `reconcile` take rows and return decisions or numbers; callers pass the results to `store`.
- **One layout table.** Column names, date formats and sign rules live only in `formats.py`. No other module reads raw CSV cells.
- **One money format.** Cents to text (`-12.34`) happens only in `export.py`; text to cents only in `formats.py`.

## Data model

SQLite file `abacus.db` in the data folder (default `~/AbacusData/`, outside the repository).

| Table | Purpose | Key constraints |
|---|---|---|
| `accounts` | The two accounts | `kind` in (`checking`, `card`); `layout_id` names a `formats` layout |
| `statements` | One statement period per account | unique (account, period start, period end); `opening_cents`, `closing_cents` null until typed in |
| `import_files` | One imported file | unique (account, `sha256`); filename, byte size, row count, time |
| `source_rows` | Every CSV data row exactly as read | unique (file, row number); original cells as JSON |
| `transactions` | Ledger rows | see below |
| `duplicate_pairs` | Suspected duplicate: existing row and incoming row | incoming row unique; `decision` null, `same` or `different` |
| `questions` | CPA questions, with a stable ID `Q-<n>`, text, answer options and optional linked rows | a mapping question needs no linked row |
| `transfers` | Confirmed card payment | checking row unique, card row unique |
| `audit_events` | Every change: time, actor, action, row, reason, before and after | append-only; its highest id is the ledger revision |

`transactions` columns: account, statement, `kind` (`imported`, `adjustment`, `split`), `source_row_id`, `parent_id`, posted date, transaction date (nullable), description, `amount_cents`, category, `review_status` (`unreviewed`, `classified`, `cpa_question`), question id, `status` (`active`, `held_duplicate`, `duplicate`, `split_parent`), transfer id, adjustment reason.

A check constraint makes untraceable rows impossible: an `imported` row has a `source_row_id`, an `adjustment` row has a reason, a `split` row has a parent. Split children must sum to the parent's amount; `store` checks the sum inside the same transaction before commit.

### Sign convention

`amount_cents` is the signed change to the account's balance as its statement shows it.

| Account | Positive | Negative |
|---|---|---|
| Checking | Deposit | Withdrawal |
| Card | Charge (amount owed goes up) | Payment or credit (amount owed goes down) |

Each layout in `formats.py` declares how its CSV maps to this (one signed column, or separate debit and credit columns, and whether the bank shows charges as negative). The original cells stay in `source_rows`.

Income and expense totals come from categories, not from the sign of the money. Each category in `config/categories.json` has a type: `income`, `expense`, `owner_equity` (contributions and draws), `transfer` or `other`. A row's contribution is its business effect (`amount_cents` for checking, `-amount_cents` for the card) added to the total for its category's type, so a card refund in an expense category reduces expenses and an owner contribution goes to owner equity, not income. Rows linked as a transfer are left out. Rows waiting on a CPA question are totaled separately as unresolved.

## How the required behaviors work

### Failed imports roll back

1. `formats.parse` reads the whole file before anything is written. It rejects a header that does not match the account's layout, an unparseable date or amount, an amount with more than two decimal places, and any row whose posted date is outside the statement period (owner decision 2026-11-29). The posted date decides statement membership because statements list activity by posting; a purchase made the day before the period opens that posts on day one belongs to the period. It returns every error with its row number, not only the first.
2. If there is any error, the import stops and nothing is written. The screen lists the errors without echoing row contents into logs.
3. If parsing succeeds, `store` writes the file record, source rows, transactions, duplicate pairs and one audit event inside one `BEGIN IMMEDIATE` … `COMMIT`. Any exception rolls the whole file back.

### Exact reimports are skipped

The importer hashes the file's bytes with SHA-256. If `import_files` already holds that hash for the same account, the import writes nothing and reports which earlier import it matches. The hash is scoped to the account, so identical bytes imported under the other account are not silently skipped.

### Overlapping files keep genuine same-day, same-amount transactions

A re-downloaded or overlapping export has different bytes, so it is not an exact reimport. `duplicates.pair` handles it:

1. The matching key is (account, posted date, amount in cents). The description is evidence, not part of the key, because banks change description formatting.
2. Only incoming rows dated inside the dates already covered by earlier imports for that account are compared.
3. Rows within one file are never paired with each other. Two coffees on the same day for the same amount in one file are two transactions.
4. For each key, the incoming file's occurrences pair one-to-one with existing `active` rows only (rows already marked `duplicate` are never candidates), identical descriptions first, then file order. Pairing is per incoming file, so confirming file B as a copy of file A leaves A's rows available to match a later file C. A paired incoming row is stored as `held_duplicate`: kept with its source reference but left out of reconciliation and totals. An unpaired incoming row is `active`. If the old file had two $4.50 rows on a day and the new file has three, two are held and the third counts.
5. On the review screen you mark each pair `same` (the incoming row becomes `duplicate` and stays excluded) or `different` (it becomes `active`). A bulk action confirms every pair whose descriptions match exactly. Every decision is audited.
6. Any `held_duplicate` row blocks the handoff export.

### Confirmed card payments

`transfers.candidates` proposes pairs of a negative checking row and a negative card row with the same absolute amount, the card credit posted 2 days before to 7 days after the checking debit, neither already linked. You confirm a pair on the screen; `store` links both rows.

| Effect of a confirmed $500 payment | Checking row (-50000) | Card row (-50000) |
|---|---|---|
| Account reconciliation | Counted: balance goes down $500 | Counted: amount owed goes down $500 |
| Income and expense totals | Left out | Left out |
| Ledger export | Listed, with the transfer link | Listed, with the transfer link |

The card purchases the payment covers stay in the ledger as expenses. You can also link a pair manually when it falls outside the suggested window. A row classified as a card payment with no confirmed partner may stay open at handoff only if its partner's expected posted date (2 days before to 7 days after) falls outside the other account's imported statement period; Abacus records that reason and lists it on the question sheet as an unmatched transfer. An unmatched card payment whose partner window is inside the imported periods blocks handoff. At least one confirmed transfer is required for handoff, because the sample is chosen to contain one ([SPEC.md 2.1](../SPEC.md#21-scope)).

### Classification

Categories come from `config/categories.json`, which is provisional until the CPA answers C2. The mapping version is the first 12 characters of the file's SHA-256. Each row ends review as `classified` (a category) or `cpa_question` (question text and answer options). The handoff export is blocked while any active row is `unreviewed` (owner decision 2026-11-29); a DRAFT export works at any time.

### Reconciliation

For each statement: imported movement = sum of `amount_cents` over active imported and split rows (split parents are replaced by their children); adjustments = sum over active adjustment rows; calculated closing = opening + imported movement + adjustments; difference = statement closing - calculated closing. Imported movement and adjustments are reported separately, so an adjustment can never hide a missing bank row from the CPA. Held duplicates are excluded, so a genuine row wrongly held shows up as a difference. Leaving out a row from the CSV also shows up as a difference.

### Tracing an exported amount

```text
ledger.csv row ──► transaction_id
                     ├─ kind=imported   ──► source_file (name + sha256) + source_row ──► original cells
                     ├─ kind=split      ──► parent transaction ──► its source row; split_index
                     └─ kind=adjustment ──► adjustment_ref ADJ-<id> ──► audit event (who, when, why)
```

Every ledger row carries `source_file`, `source_sha256` (first 12 characters of the file's hash), `source_row`, `adjustment_ref` and `transaction_id`, so two downloads both named `transactions.csv` stay distinguishable. The manifest lists each input file with its full SHA-256.

### Export

| Mode | When | Output |
|---|---|---|
| Draft | Any time | Folder `DRAFT-<revision>-<mapping>/` and a manifest listing every blocker and open item |
| Handoff | No blockers | Folder `handoff-<revision>-<mapping>/` |

Handoff blockers: either account without an imported statement for the sample period, a statement without both balances, any nonzero difference, any `held_duplicate`, any `unreviewed` active row, no confirmed transfer, or an unmatched card payment whose partner window is inside the imported periods.

Files, each named `abacus-<file>-r<revision>-m<mapping>-<HANDOFF|DRAFT>.csv` so it stays identifiable when copied out of the folder: `ledger` (SPEC.md 2.2 columns plus `transaction_id` and `source_sha256`), `reconciliation` (per statement: opening, imported movement, adjustments, calculated closing, statement closing, difference; then totals by category type), `cpa-questions` (question sheet with a blank answer column; its first row states the open item count, including zero), plus `manifest.txt` (input files and hashes, ledger revision, mapping version, mode, open item counts, export time).

Determinism: rows sorted by account, posted date, source file, source row and split index; Python `csv` with fixed dialect, UTF-8 without BOM; amounts as `-12.34`. The three CSV files contain no timestamps, so re-exporting the same revision and mapping produces byte-identical CSVs. Only `manifest.txt` records the export time.

## Local screen and security

- `python -m abacus [--data DIR]` starts a single-threaded `http.server` bound to `127.0.0.1` on a free port and opens the browser to `http://127.0.0.1:<port>/?t=<token>`. The token is new each launch (`secrets.token_urlsafe(32)`) and is set as an `HttpOnly`, `SameSite=Strict` cookie on first visit.
- Every request must carry the token cookie and a `Host` header of `127.0.0.1:<port>` or `localhost:<port>`, which blocks other local web pages and DNS rebinding. Every change is a POST that also carries the token in the form.
- All output is escaped with `html.escape`. Import takes a local file path you type in, so no upload parsing is needed.
- The request log records method, path without query string, and status only.
- Pages: statements and balances, import, review (duplicates, transfer candidates, a classification table saved in one form), reconciliation, export, and delete all data (requires typing `DELETE`).

## Browser tests

[ADR 0003](decisions/0003-playwright-browser-tests.md). `playwright.config.ts` starts `python -m abacus --e2e --port 8765`. In e2e mode the screen:

- takes its token from `ABACUS_E2E_TOKEN` instead of generating one, so tests can sign in;
- creates a fresh temporary data folder and refuses any folder that carries the real-data marker;
- skips the encryption and backup checks, which only apply to real data (CI runners have no `diskutil`);
- serves `GET /health` for the test runner to wait on.

Browser tests import only fabricated fixtures from `tests/fixtures/`. A `--e2e` start without `ABACUS_E2E_TOKEN` set refuses to run.

## Data boundaries

| Data | Where | Leaves the machine? |
|---|---|---|
| Real CSVs | Wherever you downloaded them; Abacus reads, never copies the file | No |
| Ledger, source rows, audit history | `~/AbacusData/abacus.db` | No |
| Exports | `~/AbacusData/exports/` | Only when you hand them to the CPA |
| Test fixtures | `tests/fixtures/`, fabricated, committed | Public repository |

Checks run on the resolved data folder, including a custom `--data DIR`: at first use Abacus excludes that folder from Time Machine (`tmutil addexclusion`), and before any import it refuses to continue unless `diskutil info` for the folder's volume reports `FileVault: Yes` (on APFS the separate `Encrypted` field can read `No` on a FileVault volume, so it is not used). Abacus writes a marker file in its data folder; delete all data removes only `abacus.db`, `exports/` and the marker in a folder that carries that marker, never anything else.

## Failure modes

| Path | Realistic failure | Handling | What you see |
|---|---|---|---|
| Import | Bank changes its CSV header | Header check rejects the file | Error naming expected and actual header |
| Import | Wrong file chosen for an account | Header or period check rejects it | Error with row numbers |
| Import | Re-downloaded file with reformatted descriptions | Pairs held as suspected duplicates | Review list; handoff blocked until resolved |
| Import | Process killed mid-import | SQLite transaction never commits | Import absent; rerun it |
| Transfers | Two same-amount payments in one month | Candidates shown, one-to-one confirmation | Both pairs listed; you pick |
| Reconcile | Balance typed wrong | Nonzero difference | Difference shown; handoff blocked |
| Export | Category file edited after review | New mapping version in folder name and manifest | Different folder; old export unchanged |
| Screen | Another local page posts to the server | Token and Host checks | 403 |
| Storage | `--data` points at an unencrypted or backed-up volume | Encryption check before import; Time Machine exclusion | Import refused with the reason |
| Duplicates | Third download after an earlier duplicate decision | Pair only against active rows | Held for review; never counted twice |

## Second shape considered

A five-module arrangement (`store`, `ingest`, `review`, `export`, `cli`) grouped by knowledge. The owner chose the eight-module arrangement on 2026-11-29. The one-writer, one-layout-table and one-money-format rules above keep its smaller modules from sharing ownership of state.

## Build order

1. Fabricated fixtures with each bank's real header layout ([SPEC.md K2](../SPEC.md#6-open-decisions)) before `formats` and `importer`.
2. `store`, `formats`, `importer`, `duplicates` (import change).
3. `reconcile`, `transfers` and the review pages (reconciliation change).
4. `export` (export change).
5. Split support only if the sample month ([SPEC.md K3](../SPEC.md#6-open-decisions)) contains a mixed-use charge.

## Not in M1

Coverage checks across many periods, processor matching, vendor data, tax summaries, re-importing CPA answers, PDF or OCR input, multi-user access, and any network service. See [SPEC.md 4 and 5](../SPEC.md#4-m2--prepare-the-full-year-cpa-handoff).

## How this document changes

Update it in the same change as any code that alters the structure. A significant choice gets an ADR first.
