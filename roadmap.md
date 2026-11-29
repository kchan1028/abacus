# Roadmap: Abacus

This is the only roadmap. Requirements live in [product.md](product.md). Status words follow the [status vocabulary](docs/documentation-guide.md#status-vocabulary); only Verified work counts as complete.

## Delivery status

| Item | Status | Evidence |
|---|---|---|
| Documentation and working rules | Implemented (2026-11-29) | This repository |
| Product spec and scope ([D1](product.md#open-decisions)) | Planned | |
| Stack choice and ADR ([D2](product.md#open-decisions)) | Planned | |
| Data storage decision ([D3](product.md#open-decisions)) | Planned | |
| M1 statement formats | Implemented | [Parsing tests](tests/test_formats.py) |

## Delivery approach

Small pull requests, each tested and independently verified ([test plan](docs/testing/test-plan.md)). Each phase has an exit gate; a phase is complete only when its gate is Verified.

## Phase 0: Establish the case to build

- **Goal:** know what the first release does and how it is built.
- **Work:** the owner's spec; resolve D1, D2, D3 and D5 in [product.md](product.md#open-decisions); fill product.md requirements and acceptance criteria; record the stack as an ADR.
- **Exit gate:** product.md has no Not yet written sections for the first release, and the stack ADR is Accepted.

## Phase 1: First usable slice

- **Goal, work, exit gate:** defined from the spec at the end of Phase 0.

## Priority definitions

- **P0:** required for the phase's exit gate.
- **P1:** expected in the phase; may slip with an owner decision.
- **P2:** later, only from observed demand.

## Responsibilities

| Role | Owns |
|---|---|
| project owner | Scope, priorities, approvals |
| Not yet assigned | Engineering, review, release |

## Critical risks and decision points

Open blockers and decisions about priority or delivery, recorded with date, owner, why it matters, what can proceed, and when to revisit (format as in [product.md open decisions](product.md#open-decisions)).

| Risk or decision | Raised | Owner | Blocks | Revisit |
|---|---|---|---|---|
| Scope undefined until the spec ([D1](product.md#open-decisions)) | 2026-11-29 | project owner | All product work | When the spec arrives |
| Data storage undecided ([D3](product.md#open-decisions)) | 2026-11-29 | project owner | Collecting real data | Before the data model |
| No license on a public repository ([D4](product.md#open-decisions)) | 2026-11-29 | project owner | Outside contributions | Before accepting contributions |

## Next actions

1. Owner writes the spec.
2. Turn the spec into product.md requirements and acceptance criteria.
3. Choose the stack and record it as an ADR.
