# Codebase map

Where to start reading for a change, which tests cover each area, and constraints that are easy to miss. It is navigation: open the files it names and check the current code before changing anything. Design is in [architecture.md](architecture.md); rules are in the [coding guide](coding-guide.md).

Paths verified against `main` on 2026-11-29. When a change makes an entry untrue, fix it in the same pull request. If this map and the code disagree, the code wins.

## How the pieces fit

No application code yet. Today the repository holds documentation, GitHub templates and workflows, and `scripts/check-doc-links.mjs`.

## By task area

| Area | Start here | Shared rules | Tests |
|---|---|---|---|
| Documentation links | `scripts/check-doc-links.mjs` | None | Runs in `.github/workflows/docs.yml` |

## Constraints that are easy to miss

AGENTS.md and CLAUDE.md are local files, excluded through `.git/info/exclude`; shared rules live in the tracked guides.

## Tests and commands

See the [test plan](testing/test-plan.md#commands).
