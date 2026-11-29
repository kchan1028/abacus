# Product brief: Abacus

Status: Proposed (2026-11-29). This is the only home for requirements, scope, business rules, and acceptance criteria. Priorities and delivery status live in [roadmap.md](roadmap.md).

## Product decision

Abacus is a tool that helps people prepare their tax returns. Who it is for, which jurisdictions and tax years it covers, and whether it files or only prepares are not decided yet; the owner's spec will settle them ([D1](#open-decisions)).

A proposed spec is in [SPEC.md](SPEC.md) (Proposed, not approved). Until its M1 scope is approved, it is input to this brief, not a requirement; approved content moves here.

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
- **Resolution:**

### D2. Technology stack

- **Question:** Which framework, language, test tools, and hosting?
- **Raised:** 2026-11-29, **Owner:** project owner
- **Why it matters:** the commands in the [test plan](docs/testing/test-plan.md#commands) and [local setup](docs/runbooks/local-setup.md) are unset until it is chosen.
- **Provisional assumption:** none; the choice is recorded as an ADR in [docs/decisions](docs/decisions/README.md).
- **Can proceed / blocked:** blocks code.
- **Revisit when:** the spec arrives.
- **Resolution:**

### D3. Where tax data is stored

- **Question:** Does taxpayer data stay on the user's device, or is it stored on a server? If on a server, how is it encrypted and who can read it?
- **Raised:** 2026-11-29, **Owner:** project owner
- **Why it matters:** sets the privacy and security design, the data model, and the legal obligations.
- **Provisional assumption:** none.
- **Can proceed / blocked:** blocks collecting any real data.
- **Revisit when:** the spec arrives, before the data model is designed.
- **Resolution:**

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
- **Resolution:**

## Research baseline

Dated sources that support claims in this document. Competitor capabilities, fees, and external rules are unverified unless a dated source is listed here.
