# SPEC.md — Proposed Revision

> Status: M1 scope Approved (2026-11-29, office hours). Sections 3 to 6 remain Proposed. Copied from the Notion page "SPEC.md — Proposed Revision", which was reconstructed from the "SPEC.md Review — LLC Bank Statement Extractor". Cross-check against the original SPEC.md when it is available.

## 1. Goal

Abacus turns LLC bank and credit card statements into a reconciled transaction ledger and an exception list for CPA review. The first milestone proves the workflow on one real month of checking and credit card activity. Use the CPA’s feedback on that sample to finalize the year-end export.

## 2. M1 — Reconcile and export one month (Approved 2026-11-29)

M1 proves the mechanics (import, reconcile, transfer matching, export) on one month and gets the CPA's verdict on columns, category mapping and exception format before full-year work. It does not prove tax readiness.

### 2.1 Scope

- **Accounts:** exactly two. One business checking account and one business credit card that is paid from that checking account. No savings account, payment processor or other account exists today.
- **Formats:** each bank's standard CSV transaction export for a closed statement period. Opening and closing balances are typed in from the statement, because the CSVs do not carry them. No PDF parsing, OCR or processor files in M1.
- **The sample month:** one closed card statement whose period contains a payment credit (the payment of the previous card statement), plus the one checking statement that contains that payment's debit. Before choosing, confirm both sides of at least one card payment fall inside these two statements; if the debit falls in a different checking period, choose another card period. Prefer, where available, a period with a refund or fee on the card and an owner draw or contribution on checking. Pick the most varied period, not the latest.
- **Splits:** manual splits only if the chosen month contains a mixed-use charge.
- **Out of M1:** coverage checks across many periods, processor matching, vendor or contractor data, tax summaries, re-importing CPA answers (all M2 or later).

### 2.2 Workflow

1. Import the two CSVs. Identify the account, statement period, filename and source row for every imported transaction. Reject unsupported layouts or invalid rows with an actionable error, leaving nothing partially imported.
2. Enter each statement's opening and closing balances. Show opening balance, balance movement from imported activity, calculated closing balance, statement closing balance, and the unexplained difference. Reconcile each account independently using its balance direction.
3. Review possible duplicates, match card payments between the two accounts, and classify activity. Link both sides of a confirmed transfer. Keep both entries in their account reconciliation and exclude both from income and expense totals. A card payment whose other side falls outside the imported period stays an open exception, not an error.
4. Export three files, all labeled with the ledger revision and category mapping version, and clearly marked when unresolved items remain:
   - **Ledger CSV:** transaction ID, account, statement period, transaction date (when supplied), posted date, description, signed amount, category, transfer link, review status, source file, source row, adjustment reference.
   - **Reconciliation summary:** per account, opening balance, imported movement, calculated closing, statement closing, difference.
   - **CPA question sheet** (the exception list): one row per open item with exception ID, type, account, related transaction IDs, amount, what is known, the question, the answer options, a blank CPA answer column, and whether it blocks the full-year export. Answers come back by hand in M1; re-importing them is M2.
5. Give the CPA the three files through the existing handoff process, with the questions in [section 6](#6-open-decisions) marked "With the sample".

The column lists above are provisional. Export is built and run with them; CPA answers to C1 to C3 change the columns, categories or reporting date before the full-year export.

### 2.3 Open items allowed at the M1 handoff

| Allowed open (goes on the question sheet) | Never allowed open (blocks the handoff) |
|---|---|
| Classifications waiting on the CPA: owner draw versus expense, mixed use, ambiguous tax-related payments | Any unexplained reconciliation difference |
| Card payments unmatched only because the other side is outside the imported period | An unresolved suspected duplicate |
| Category mapping questions | An exported amount that does not trace to a source row or documented adjustment |

### M1 acceptance criteria

- Both statements reconcile to the cent. A deliberately omitted row produces an unexplained difference.
- A confirmed card payment contributes zero income or expense. The underlying card purchases remain in the ledger.
- Reimporting the same files changes no counts or totals. Two legitimate purchases with the same account, date, and amount are both retained. An overlapping export surfaces ambiguous matches for review before they affect totals.
- Each exported amount traces to the original source row or a documented adjustment. A reviewer can distinguish a balanced statement from one with missing coverage or unfinished classification.
- A file with an invalid row imports nothing.
- The question sheet lists every allowed-open item, and the export refuses to produce a handoff while any never-allowed-open item exists.

### M1 exit checks (real month, run locally)

1. Import the chosen real month for checking and card and enter statement balances. Both reconcile to the cent.
2. The matched card payment contributes zero income or expense; the underlying purchases remain.
3. Reimporting both files leaves counts and totals identical.
4. Spot-check at least ten ledger rows against their source rows, including every transfer and every split.
5. The question sheet shows every unresolved item, and nothing from the never-allowed-open column remains.
6. The CPA receives the three files and the section 6 questions. Record pass or fail in Notion without transaction details.

M1 is complete when checks 1 to 6 pass and the CPA has answered C1 and C2. Reworking the export to the CPA's confirmed columns and categories is the first M2 task. Answers to the other CPA questions can arrive during M2.

## 3. Ledger and review rules

- Store money in integer cents. Normalize signs per format and account type. Preserve original source values and both dates where available. Document the date used for reporting after the CPA confirms the accounting method.
- Use an account-scoped file fingerprint for exact reimports. Treat account, date, amount, and description as evidence for possible overlaps. Preserve confirmed duplicate decisions and source references. Changes to formatting or descriptions must not silently create extra ledger entries.
- Track statement reconciliation, coverage of expected accounts and periods, and classification review independently. Recompute reconciliation when an import or adjustment changes the underlying activity.
- Record edits with timestamp, actor, reason, and affected transaction. Preview bulk rule changes and exclude locked decisions unless explicitly unlocked. Use manual splits before the first CPA handoff if real statements require them. Splits must sum to the original signed amount and retain its source reference.
- Run locally for the first release. Keep statement text and financial details out of application logs. Define purge behavior across raw imports, ledger data, audit history, exports, and backups. Where audit events survive a purge, remove sensitive values under the retention policy.
- Record the input files, ledger revision, and rules or category mapping version used for each export. Re-exporting the same revision with the same configuration must produce the same transaction rows and totals.

## 4. M2 — Prepare the full-year CPA handoff

- Reconcile each expected account and statement period. Check adjacent periods for year-end activity and flag coverage gaps. Support manual splits and review of refunds, fees, transfers, mixed-use expenses, and ambiguous tax-related payments.
- Import processor detail when net deposits cannot explain gross receipts, fees, and refunds. Match processor activity to settlement deposits and report unmatched settlements.
- If contractor reporting applies, start collecting vendor information in parallel with the build. Prioritize a reviewable vendor payment export against the CPA-confirmed timetable. Keep sensitive vendor records out of the ledger export.
- Deliver the full-year ledger with a reconciliation summary and an explicit list of open CPA decisions.

## 5. Later milestones

- Add tax summaries after the CPA validates the ledger and confirms the entity treatment, reporting method, category mappings, and obligations for the applicable tax year. Keep tax-year mappings in one versioned source. Route capital assets, ambiguous agency payments, and items requiring outside information to review.
- Add PDF parsing when a required statement has no usable CSV. Add OCR only if required source documents are scanned. Evaluate AI categorization after measuring the time spent on manual review. Treat any future model output as a suggestion subject to review and preserve the decision used in the export.

## 6. Open decisions

Each item records the owner, when an answer is needed, and what it blocks. Raised 2026-11-29.

### Ask the CPA

Export is built with provisional columns, so no CPA answer blocks import or the M1 export. Answers to C1 and C2 are needed to close M1, and all answers shape the full-year export.

| ID | Question | Owner | When to send | Needed by | Blocks |
|---|---|---|---|---|---|
| C1 | Which export columns and file format do you want for the ledger and reconciliation summary? | CPA (KC asks) | Now | Closing M1 | Full-year export; M1 uses provisional columns |
| C2 | Which category list or chart of accounts should transactions map to? | CPA (KC asks) | Now | Closing M1 | Full-year export; M1 uses provisional categories |
| C3 | Cash basis? Should reporting use the transaction date or the posted date? | CPA (KC asks) | Now | Before the full-year export | Full-year export; both dates are stored either way |
| C4 | Does the question-sheet format work for you, and which open items do you want to see versus have KC resolve? | CPA (KC asks) | With the sample | Before the full-year export | Full-year export |
| C5 | How should owner draws, contributions and mixed-use charges be treated, and who resolves ambiguous ones? | CPA (KC asks) | With the sample | Before M2 | Neither; open items in M1 |
| C6 | What is the entity's tax treatment for the tax year, and does contractor (1099) reporting apply? | CPA (KC asks) | With the sample | Before M2 planning | Neither in M1 |
| C7 | Which source documents, audit details and backups must be kept, and for how long? | CPA (KC asks) | With the sample | Before purge behavior is built (M2) | Neither in M1 |
| C8 | What date do you need the full-year handoff by? KC assumes the sample by January and the full year by March. | CPA (KC asks) | Now | Before M2 planning | Neither; confirms the M2 schedule |

### KC decides

| ID | Decision | Status | Needed by | Blocks |
|---|---|---|---|---|
| K1 | Accounts in scope | Decided 2026-11-29: one checking and one card | — | — |
| K2 | Export format per account | Decided 2026-11-29: each bank's standard CSV; KC makes fabricated fixtures with the real header layout | Before import work | Import |
| K3 | Which period is the sample | Open: pick per section 2.1, scanning card and checking statements together | Before the engineering design (it settles whether splits are in M1) | Exit checks; split scope |
| K4 | Where Abacus runs and how M1 data is protected | Decided 2026-11-29: locally, with data only on KC's encrypted disk, excluded from disk backups, and a manual delete-everything step that also removes audit history; recorded in product.md D3. Retention-driven purge waits for C7 (M2) | — | — |
| K5 | Command line or local screen for review and balance entry | Decided 2026-11-29: local screen ([ADR 0001](docs/decisions/0001-python-local-screen.md)) | — | — |

Recorded in [product.md](product.md#open-decisions): D2 (stack) is resolved by [ADR 0001](docs/decisions/0001-python-local-screen.md); D3 is resolved for M1 (see K4); its retention and purge part waits for C7 and blocks only M2 purge work.
