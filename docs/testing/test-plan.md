# Test plan

Status: Implemented (adopted 2026-11-29). How changes to Abacus are tested, who verifies them, and what evidence is kept. Requirements and acceptance criteria are in [product.md](../../product.md); priorities, phase gates, and what is Verified are in [roadmap.md](../../roadmap.md).

## Commands

| Purpose | Command |
|---|---|
| Install | `python3 -m venv .venv && .venv/bin/pip install pytest` (Planned: works once M1 code lands) |
| Typecheck | None: Python, no type checker in M1 |
| Tests for one file | `.venv/bin/python -m pytest tests/<file>.py` (Planned) |
| Full test suite | `.venv/bin/python -m pytest` (Planned) |
| Full check (predeployment) | `.venv/bin/python -m pytest` plus the [M1 exit checks](../../SPEC.md#m1-exit-checks-real-month-run-locally) (Planned) |
| Local screen security tests | `.venv/bin/python -m pytest tests/test_web.py` (Planned; in-process, exact HTTP control) |
| Browser tests for one file | `npx playwright test tests/e2e/<file>.spec.ts` |
| Full browser suite | `npm run test:e2e` (passes with no tests until the screen exists) |
| Relative links and heading anchors in tracked Markdown | `node scripts/check-doc-links.mjs` |

## 1. Pull request testing

A pull request tests what it changes, not the whole application.

- **Changed behavior.** Run the typecheck and the test files for the changed code, and the browser tests for any changed screen. New or changed behavior gets a new or updated test, including the failure case for tax calculations, personal and financial data (SSNs, income, bank details), or filing deadlines.
- **Affected integrations.** When the change touches shared code (`src/shared/`), sign-in or roles, data storage, dependencies, or a flow in the [risk table](#2-risk-based-coverage), also run the tests for every flow that uses what changed.
- **Relevant regressions.** Add tests for behavior the change could plausibly break.
- **Explain the scope.** The pull request says which tests ran, why that set covers the change, and what was left out.
- **Not for a pull request:** the full check runs locally only at the [predeployment gate](#4-predeployment-testing). CI runs the full suite on every code pull request.
- **Documentation-only changes** run no application tests; run `node scripts/check-doc-links.mjs`. CI's Documentation links job runs it on every change and is a required check.

### Phase completion and requested full runs

Reserve full local suite runs for phase completion, predeployment, or an explicit owner request. Before marking a phase complete, run `.venv/bin/python -m pytest` on its completion commit and record the commit, commands, results and gaps in the pull request or a linked test report. Passing automation does not replace the phase's manual or provider acceptance gates. Ordinary changes still run targeted checks, independent verification and required CI.

## 2. Risk-based coverage

| Flow or area | What could break | Tests to run |
|---|---|---|
| Documentation | Broken links or anchors | `node scripts/check-doc-links.mjs` |
| Import (`formats`, `importer`) | Partial imports, wrong signs, silent duplicates | `tests/test_formats.py`, `tests/test_importer.py` |
| Duplicates | Dropped or doubled transactions | `tests/test_duplicates.py`, `tests/test_importer.py` |
| Transfers and totals | Card payment counted as expense | `tests/test_transfers.py`, `tests/test_reconcile.py` |
| Store constraints and audit | Untraceable rows, unaudited changes, splits that do not sum | `tests/test_store.py` |
| Export | Wrong columns, nondeterministic output, handoff with blockers | `tests/test_export.py` |
| Local screen | Other local pages acting on the data, unescaped output, logged financial text | `tests/test_web.py` |
| Whole month | Any of the above across the full flow | `tests/test_month_flow.py` |

### M1 acceptance criteria to tests (Planned)

All fixtures are fabricated and live in `tests/fixtures/`. Real statements never enter the repository.

| SPEC.md M1 criterion | Test | What it asserts |
|---|---|---|
| Both statements reconcile to the cent | `test_month_flow.py::test_fixture_month_reconciles` | Checking and card fixtures with typed balances give difference 0 |
| A deliberately omitted row produces an unexplained difference | `test_reconcile.py::test_omitted_row_shows_difference`, `test_month_flow.py::test_omitted_row_blocks_handoff` | Removing one row gives a difference equal to its amount, and handoff is refused |
| A confirmed card payment contributes zero income or expense; purchases remain | `test_transfers.py::test_candidate_window_and_one_to_one`, `test_reconcile.py::test_transfer_excluded_from_totals` | Both legs count in their reconciliations, neither in totals; card purchases still count as expenses |
| Reimporting the same files changes no counts or totals | `test_importer.py::test_exact_reimport_skipped` | Second import of identical bytes writes nothing and reports the earlier import; revision unchanged |
| Two legitimate same-account, same-date, same-amount purchases are both kept | `test_duplicates.py::test_same_file_occurrences_never_paired` | Both rows active |
| An overlapping export surfaces ambiguous matches before they affect totals | `test_duplicates.py::test_overlap_pairs_by_occurrence`, `test_importer.py::test_reformatted_reexport_held` | 2 existing + 3 incoming same key gives 2 held, 1 active; held rows excluded from reconciliation; handoff refused until decided |
| Each exported amount traces to a source row or documented adjustment | `test_store.py::test_untraceable_row_rejected`, `test_export.py::test_every_row_traces` | Schema refuses a row without source, parent or reason; every ledger row's source cells match the fixture |
| A reviewer can tell a balanced statement from missing coverage or unfinished classification | `test_export.py::test_draft_manifest_lists_blockers` | Draft manifest lists missing balances, differences, held duplicates and unreviewed rows |
| A file with an invalid row imports nothing | `test_importer.py::test_invalid_row_rolls_back`, `test_formats.py::test_reports_every_bad_row` | Database unchanged after a bad file; every bad row number reported; out-of-period rows rejected |
| The question sheet lists every allowed-open item; export refuses handoff while a blocker exists | `test_export.py::test_question_sheet_rows`, `test_export.py::test_handoff_refused_with_blockers` | CPA questions and unmatched transfers appear once each; each blocker type alone refuses handoff |

Supporting tests the design adds:

| Behavior | Test |
|---|---|
| Header mismatch, bad date, more than two decimals rejected | `test_formats.py::test_rejects_bad_layouts` |
| Each layout's sign rule gives the [sign convention](../architecture.md#sign-convention) | `test_formats.py::test_sign_rules` |
| Exact-reimport hash is per account | `test_importer.py::test_same_bytes_other_account_not_skipped` |
| Handoff refused when either account has no imported statement | `test_export.py::test_missing_statement_blocks_handoff` |
| Totals by category type: purchase then partial refund nets in expenses; owner contribution goes to owner equity, not income | `test_reconcile.py::test_totals_by_category_type` |
| Unmatched card payment open only when its partner window is outside the imported period; in-period unmatched blocks; no confirmed pair blocks; manual link outside the window works | `test_transfers.py::test_unmatched_allowed_only_out_of_period`, `test_export.py::test_requires_confirmed_transfer` |
| Third download A, B, C after B confirmed duplicate of A: C held, not counted | `test_duplicates.py::test_third_download_pairs_against_active` |
| Posted date decides membership: transaction date before the period, posted date inside, imports | `test_formats.py::test_posted_date_membership` |
| Custom `--data` folder: import refused on an unencrypted volume; delete touches only a marked folder's own files | `test_store.py::test_data_folder_checks`, `test_web.py::test_delete_only_marked_folder` |
| Reconciliation reports imported movement and adjustments separately | `test_reconcile.py::test_adjustments_reported_separately` |
| Mapping question with no linked row appears on the question sheet | `test_export.py::test_unlinked_question_exported` |
| Export filenames carry revision, mapping and mode, and stay valid when copied elsewhere | `test_export.py::test_filenames_self_identify` |
| Each ledger row carries the source file hash prefix; two same-named files stay distinct | `test_export.py::test_same_filename_rows_distinct` |
| Duplicate `same` / `different` decisions audited; bulk confirm only identical descriptions | `test_duplicates.py::test_decisions`, `test_store.py::test_audit_events` |
| Split children must sum to the parent and keep its source | `test_store.py::test_split_sum_enforced` |
| Unreviewed rows block handoff, not drafts | `test_export.py::test_unreviewed_blocks_handoff_only` |
| Re-export of the same revision and mapping is byte-identical | `test_export.py::test_reexport_byte_identical` |
| Token and Host checks return 403; POST without form token refused | `test_web.py::test_rejects_missing_token_and_bad_host` |
| Descriptions are HTML-escaped on every page | `test_web.py::test_output_escaped` |
| Request log has no query string or row text | `test_web.py::test_log_has_no_financial_text` |
| Delete all data needs the typed confirmation | `test_web.py::test_delete_requires_confirmation` |

The [M1 exit checks](../../SPEC.md#m1-exit-checks-real-month-run-locally) run by hand on a real month, locally, and are recorded without transaction details.

## 3. Independent verification

The author of a change never verifies it alone.

- **Who verifies:** a reviewer who did not write the change. The verifier does not edit, commit, push, or merge.
- **The author still tests** under [section 1](#1-pull-request-testing) before handing off.
- **The verifier thinks independently:** checks the change against the requirement, edge cases, and regressions, and writes its own scenarios where they matter.
- **Findings** are fixed in the same pull request and retested, for at most three rounds. A finding deferred past the merge becomes a GitHub issue ([labels](../coding-guide.md#labels-and-milestones-on-issues)).
- **Unavailable verifier:** record verification as **Pending**, never passed.

Where findings from any testing are recorded:

- **On an open pull request:** a pull request comment, fixed in that pull request.
- **On `main` or outside the change's scope:** a GitHub issue plus a line under "Open questions". A defect touching tax calculations, personal and financial data (SSNs, income, bank details), or filing deadlines is a `release-blocker`. Update [AUDIT.md](../../AUDIT.md) when it changes the launch picture.
- **A security weakness or exposed private data:** reported privately ([SECURITY.md](../../SECURITY.md)), never in public.
- **An observation, not a bug:** an issue labeled `usability`; the owner decides before anyone codes.

Each pull request records, naming roles rather than tools:

```text
Author: <author>
Verifier: <independent verifier> | Pending (reason)
Tested commit: <full SHA>
Author checks: <commands run> -> <results>
Verifier checks: <commands and scenarios> -> <results>
Remaining gaps: <untested areas, blocked checks, assumptions>
```

## 4. Predeployment testing

Before any deployment, record evidence on the commit being deployed:

1. **Full automated suite** passes locally and in CI.
2. **Critical user journeys** from [product.md](../../product.md#core-flows-and-acceptance-criteria) checked against the running build with fake data.
3. **Integration checks** against each provider's test or sandbox instance, not a stub.
4. **Operational readiness:** health check, backups and a demonstrated restore, monitoring, a support owner, and a way back to the previous version.

## 5. Manual checks

| Check | Required when | How |
|---|---|---|
| Accessibility | Before calling a flow Verified | [ACCESSIBILITY.md](../../ACCESSIBILITY.md#how-accessibility-will-be-checked) |
| Mobile and browser | When layout, navigation, or forms change | 375 px and desktop; a real phone before Verified |
| Tax calculations | When any calculation changes | Worked examples checked by hand against the official form |

## 6. Release blockers

A release does not go out while any of these is true:

- A required CI check fails, or [predeployment](#4-predeployment-testing) evidence is incomplete.
- An open issue labeled `release-blocker`.
- Independent verification is Pending or Fail for a change in the release.
- An unresolved launch dependency in [roadmap.md](../../roadmap.md).

## 7. Evidence template

| Requirement | Scenario | Expected result | Actual result | Environment | Commit | Verifier | Evidence | Status |
|---|---|---|---|---|---|---|---|---|

Status values: **Pass**, **Fail**, **Blocked** (say what blocks it), **Not Run**. Only Pass is evidence that a requirement works.

## 8. Keeping this plan current

Every change reviews this plan and updates it in the same pull request when it introduces or modifies:

- User workflows or acceptance criteria.
- Integration behavior, failure handling, or operational risks.
- Test commands, environments, fixtures, or CI checks.
- Required coverage, verification responsibilities, or release gates.

Individual results stay in the pull request or a linked report. Every pull request's `Test plan` line says **Test plan updated:** what and why, or **No test plan update needed:** why.
