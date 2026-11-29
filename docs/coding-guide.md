# Coding guide

Domain and code rules for Abacus. Where code lives is in the [codebase map](codebase-map.md); system design is in [architecture.md](architecture.md).

## Repository structure and commands

`docs/` (guides, decisions, runbooks, test plan), `scripts/` (repository scripts), `.github/` (templates and workflows). Application folders come with the stack ([D2](../product.md#open-decisions)). Commands are listed once, in the [test plan](testing/test-plan.md#commands) and [local setup](runbooks/local-setup.md).

## Document maintenance rule (mandatory)

See [CONTRIBUTING.md](../CONTRIBUTING.md#the-one-rule-that-applies-to-every-change).

## General principles

- The server is the authority; never trust the client.
- Rules every caller needs live in `src/shared/`, and every caller uses them.
- Fail loudly: no swallowed errors, no silent fallbacks that hide a wrong result.

## Keep the code simple

**One rule, one place**

- Before writing a rule, calculation, query, formatter, or validation, search for one that exists (`src/shared/` first). Use it; if it almost fits, extend it.
- A condition or query used in more than one place is defined once and reused.
- Types shared across a boundary are imported, not retyped.
- Numbers and labels with one meaning are constants, never retyped as text.

**No complexity without a second caller**

- Do not add a helper, option, parameter, or default until two real callers need it.
- No fallback, optional field, or branch for a case that cannot happen.
- No configuration, feature flag, or new dependency for something one line does.
- Prefer deleting code to adding it.

**Leave nothing stale**

- When a change makes code unused, delete it in the same change, including tests of removed behavior.
- When a change makes a comment, name, message, or document untrue, fix it in the same change.
- Do not write "for now" or "until X exists" without checking it is still true.

A duplicate, dead code, or stale assumption found outside your task goes under "Open questions" in the change summary; do not fix it silently.

## Naming conventions

Set with the stack ([D2](../product.md#open-decisions)). Tax terms use the names on the official form, so code and form line can be matched.

## Domain rules

Provisional until the spec: each calculation cites the rule or form line it implements, so it can be checked; money uses exact decimal or integer cents, never floating point, so rounding matches the form; each tax year's rules are kept apart, because rates and limits change every year. Requirements live in [product.md](../product.md).

## Roles, privacy, secrets, and audit history

- **Secrets** come from the environment, never from the repository. `.env` files are never committed.
- **Privacy:** collect only what a requirement needs; fixtures use clearly fake data.
- Roles and audit history: decided with data storage ([D3](../product.md#open-decisions)).

## Accessibility and mobile usability

- Target WCAG 2.2 AA ([ACCESSIBILITY.md](../ACCESSIBILITY.md)).
- Every action works with a keyboard alone; focus is visible.
- Every form field has a visible label; errors say what is wrong and how to fix it.
- Layouts work at 375 px wide with no horizontal scroll; touch targets are at least 44 by 44 px.
- Color is never the only signal.

## Testing and review

### What must be tested

New or changed behavior gets a test, including the failure case for tax calculations, personal and financial data (SSNs, income, bank details), or filing deadlines. When to run what: [test plan](testing/test-plan.md).

### Review

- Every change is reviewed by someone other than the author when possible ([CONTRIBUTING.md](../CONTRIBUTING.md#review-expectations)).
- Changes touching tax calculations, personal and financial data (SSNs, income, bank details), or filing deadlines need a reviewer who knows that area.

### Labels and milestones on issues

Every new GitHub issue gets:

- One type: `bug`, `documentation`, `accessibility`, `ci`, `enhancement`, or `usability` (an observation; the owner decides before anyone codes).
- One severity on a bug: `sev:high` (wrong result in tax calculations, personal and financial data (SSNs, income, bank details), or filing deadlines with no workaround), `sev:medium` (wrong behavior with a workaround), or `sev:low` (minor or cosmetic).
- `release-blocker` when the bug touches tax calculations, personal and financial data (SSNs, income, bank details), or filing deadlines.
- Its area labels: `area:calculations`, `area:data`, `area:ui`, `area:docs`.
- The milestone for the [roadmap](../roadmap.md) phase that must fix it.

Milestones only group issues. Scope, priority, and status stay in `roadmap.md`; there is no project board.

### Branches after a pull request

- GitHub deletes a merged pull request's branch (repository setting "Automatically delete head branches") and a closed one's ([delete-closed-branch.yml](../.github/workflows/delete-closed-branch.yml)).
- Locally, remove the worktree (only when it has no uncommitted work) and branch as soon as the pull request merges or closes. Set `git config fetch.prune true` once per clone.

## Architecture decision records

Write an ADR before a choice that is expensive to reverse: the stack, data store, hosting, authentication, a provider, or an integration pattern ([process](decisions/README.md)).
