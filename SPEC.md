# SPEC.md — Proposed Revision

> Status: Proposed (2026-11-29), not approved. Copied from the Notion page "SPEC.md — Proposed Revision", which was reconstructed from the "SPEC.md Review — LLC Bank Statement Extractor". Cross-check against the original SPEC.md when it is available. Approve the M1 scope before treating this draft as the build contract.

## 1. Goal

Abacus turns LLC bank and credit card statements into a reconciled transaction ledger and an exception list for CPA review. The first milestone proves the workflow on one real month of checking and credit card activity. Use the CPA’s feedback on that sample to finalize the year-end export.

## 2. M1 — Reconcile and export one month

1. Import supported checking and credit card CSVs. Identify the account, statement period, filename and source row for every imported transaction. Reject unsupported layouts or invalid rows with an actionable error before committing the import.
2. Enter each statement’s opening and closing balances manually. Show opening balance, balance movement from imported activity, calculated closing balance, statement closing balance, and the unexplained difference. Reconcile each account independently using its balance direction.
3. Review possible duplicates, identify card payments between imported accounts, and classify expenses and other activity. Link both sides of a confirmed transfer. Keep both entries in their account reconciliation and exclude both from income and expense totals. Surface unmatched transfers for review.
4. Export a ledger CSV and an exception list. Include account, transaction date when supplied, posted date, description, signed amount, classification, source reference, and review status. Include reconciliation differences, coverage gaps, suspected duplicates, unmatched transfers, and items awaiting user or CPA input. Clearly label exports with unresolved items.
5. Give the CPA the sample ledger and exception list through the existing handoff process. Confirm the columns, category mapping, and which open items they want to receive before expanding to the full year.

### M1 acceptance criteria

- Both statements reconcile to the cent. A deliberately omitted row produces an unexplained difference.
- A confirmed card payment contributes zero income or expense. The underlying card purchases remain in the ledger.
- Reimporting the same files changes no counts or totals. Two legitimate purchases with the same account, date, and amount are both retained. An overlapping export surfaces ambiguous matches for review before they affect totals.
- Each exported amount traces to the original source row or a documented adjustment. A reviewer can distinguish a balanced statement from one with missing coverage or unfinished classification.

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

- Which accounts, statement formats, and payment processors must the first handoff cover?
- What export columns, category mapping, and exception format does the CPA want?
- Which accounting method, transaction-date policy, and tax-year rules apply? Who resolves ambiguous transactions?
- What is the handoff date, and is contractor reporting part of the initial scope?
- What source documents, audit details, and backups must be retained, and for how long?
