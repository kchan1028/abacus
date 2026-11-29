# Product brief: Abacus

Status: Proposed (2026-11-29). This is the only home for requirements, scope, business rules, and acceptance criteria. Priorities and delivery status live in [roadmap.md](roadmap.md).

## Product decision

Abacus turns an LLC's bank and credit card statements into a reconciled ledger and a question sheet for the CPA who prepares the tax return. Scope is settled in [D1](#open-decisions).

The spec is [SPEC.md](SPEC.md): its M1 scope is Approved (2026-11-29) and later sections are Proposed. Approved content moves here as each milestone is built.

## Problem

Not yet written. The owner is writing a spec; see [Open decisions](#open-decisions) D1.

## Intended outcome

Not yet written. The owner is writing a spec; see [Open decisions](#open-decisions) D1.

## Users and jobs

| User | Job to be done | Must be true |
|---|---|---|
| Not yet defined ([D1](#open-decisions)) | | |

## Scope of the first release

Not yet written. The owner is writing a spec; see [Open decisions](#open-decisions) D1.

## Keep the concepts separate

Defined once the spec lands. Likely candidates, to confirm then: tax year versus the year a return is prepared, income versus taxable income, deduction versus credit, and an estimate shown to the user versus a figure entered on a form. The glossary in the [documentation guide](docs/documentation-guide.md#glossary) repeats them briefly.

## Core flows and acceptance criteria

Not yet written. The owner is writing a spec; see [Open decisions](#open-decisions) D1.

## Quality requirements

Provisional until the spec is approved; these follow from what the product handles:

- **Privacy and security:** tax data includes identity numbers, income, and bank details. Where it is stored and who can read it is decided before any of it is collected ([D3](#open-decisions)). Secrets and real taxpayer data never go in the repository, logs, or test fixtures.
- **Correctness:** every calculation cites the rule or form line it implements and has tests with worked examples.
- **Accessibility:** target in [ACCESSIBILITY.md](ACCESSIBILITY.md).
- Performance, reliability, and support expectations: set with the spec.

## Success measures

Not yet written. The owner is writing a spec; see [Open decisions](#open-decisions) D1.

## Out of scope initially

Set with the spec. Until then, assume Abacus does not give tax advice and does not submit returns to a tax authority ([D5](#open-decisions)).

## Launch criteria

Before any real taxpayer data is entered: the data storage decision ([D3](#open-decisions)) is made and Verified, calculations covered by the first release are Verified against worked examples, and [SECURITY.md](SECURITY.md) describes what is built. The rest comes with the spec.

## Open decisions

Unanswered questions that affect requirements. Each entry records:

- **Question:**
- **Raised:** <date>, **Owner:** <role or Unassigned>
- **Why it matters:**
- **Provisional assumption:** (provisional, not approved)
- **Can proceed / blocked:**
- **Revisit when:**
- **Resolution:** <decision and date, once answered>

### D1. Scope of the first release

- **Question:** Who is Abacus for (individuals, preparers), which jurisdiction(s) and tax years, and which forms and situations does the first release cover?
- **Raised:** 2026-11-29, **Owner:** project owner
- **Why it matters:** every requirement, flow, and calculation depends on it.
- **Provisional assumption:** none.
- **Can proceed / blocked:** blocks all product work; documentation can proceed.
- **Revisit when:** the owner's spec arrives.
- **Resolution:** 2026-11-29: Abacus turns one LLC's checking and credit card statements into a reconciled ledger and a CPA question sheet. M1 scope is Approved in [SPEC.md](SPEC.md#2-m1--reconcile-and-export-one-month-approved-2026-11-29); requirements move here as each milestone is approved.

### D2. Technology stack

- **Question:** Which framework, language, test tools, and hosting?
- **Raised:** 2026-11-29, **Owner:** project owner
- **Why it matters:** the commands in the [test plan](docs/testing/test-plan.md#commands) and [local setup](docs/runbooks/local-setup.md) are unset until it is chosen.
- **Provisional assumption:** none; the choice is recorded as an ADR in [docs/decisions](docs/decisions/README.md).
- **Can proceed / blocked:** blocks code.
- **Revisit when:** the spec arrives.
- **Resolution:** 2026-11-29: Python 3 standard library with pytest, a local screen on `127.0.0.1`, and a local SQLite file ([ADR 0001](docs/decisions/0001-python-local-screen.md), [ADR 0002](docs/decisions/0002-local-sqlite-storage.md)).

### D3. Where tax data is stored

- **Question:** Does taxpayer data stay on the user's device, or is it stored on a server? If on a server, how is it encrypted and who can read it?
- **Raised:** 2026-11-29, **Owner:** project owner
- **Why it matters:** sets the privacy and security design, the data model, and the legal obligations.
- **Provisional assumption:** none.
- **Can proceed / blocked:** blocks collecting any real data.
- **Revisit when:** the spec arrives, before the data model is designed.
- **Resolution:** 2026-11-29, for M1: data stays on the owner's own computer, on an encrypted disk, never on a server; a manual delete-everything step removes imports, ledger data, audit history and exports. The Abacus data folder is excluded from the owner's disk backups during M1, so no copy survives the delete. Retention and purge rules wait for the CPA's answer on what must be kept (SPEC.md C7) and are decided before M2 purge work.

### D4. License

- **Question:** Which license does this public repository use?
- **Raised:** 2026-11-29, **Owner:** project owner
- **Why it matters:** without one, others may read the code but not reuse it, and contributions have no stated terms.
- **Provisional assumption:** none chosen.
- **Can proceed / blocked:** can proceed.
- **Revisit when:** before accepting outside contributions.
- **Resolution:**

### D5. Advice and filing

- **Question:** Does Abacus only help prepare figures, or does it also give advice or submit returns electronically?
- **Raised:** 2026-11-29, **Owner:** project owner
- **Why it matters:** advice and e-filing carry regulatory requirements (for example, authorized e-file provider status in the US).
- **Provisional assumption:** preparation only; no advice, no submission (provisional, not approved).
- **Can proceed / blocked:** can proceed under the assumption.
- **Revisit when:** the spec arrives.
- **Resolution:** 2026-11-29: preparation only. Abacus produces a ledger and questions for the CPA; it gives no advice and files nothing.

## Research baseline

Dated sources that support claims in this document. Competitor capabilities, fees, and external rules are unverified unless a dated source is listed here.

- 2026-11-29: practitioner articles on what CPAs want at year-end (reconciled bank and card accounts, full ledger detail, settled categories; owner draw versus expense as a common bottleneck): [CPA Practice Advisor, 2026-09-02](https://cpapracticeadvisor.com/2026/09/02/split-the-year-with-your-bookkeeper-so-tax-season-isnt-a-cleanup/), [RemoteBooks](https://www.remotebooksonline.com/blog/what-cpas-want-before-tax-season), [Zoho year-end checklist](https://www.zoho.com/us/books/academy/taxes-and-compliance/getting-your-books-tax-ready-a-year-end-accounting-checklist-for-US-small-businesses.html). Practitioner opinion, not standards.
- 2026-11-29: nearest open-source tool, [reckon](https://github.com/cantino/reckon), converts bank CSVs into Ledger entries; it does not reconcile against statement balances.
