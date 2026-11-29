# 0001. Python standard library, local screen, eight modules

Status: Accepted (2026-11-29, project owner)

## Context
[SPEC.md](../../SPEC.md) M1 needs a local tool that imports two CSVs, stores transactions, supports review, and writes three CSV exports. [product.md D2](../../product.md#open-decisions) (stack) and [SPEC.md K5](../../SPEC.md#6-open-decisions) (command line or local screen) blocked code.

## Options considered
### Stack A: TypeScript on Node 24
Built-in `node:sqlite`, native `.ts` execution, Vitest. Matches the owner's other projects. `node:sqlite` is still marked release-candidate.
### Stack B: Python 3 standard library with pytest
`sqlite3`, `csv`, `decimal`, `hashlib` and `http.server` are long-established; no runtime dependencies. A second toolchain beside the owner's Node projects.
### Interface A: command line
Smallest build; categorizing many rows one prompt at a time is slow.
### Interface B: local screen
Plain HTML forms on `127.0.0.1`; faster bulk review; adds a local server to secure and test.
### Structure: five modules by knowledge, or eight modules
Five: `store`, `ingest`, `review`, `export`, `cli`. Eight: `formats`, `importer`, `store`, `duplicates`, `transfers`, `reconcile`, `export`, `web`.

## Decision
Python 3.12+ standard library at runtime, pytest for tests, a local screen, and the eight-module arrangement. The owner preferred the maturity of Python's standard library for money and SQLite work, review ergonomics over the smallest build, and smaller single-purpose files.

## Consequences
- Commands: create a virtual environment and install pytest; run tests with `python -m pytest`.
- The local screen needs token, Host-header and escaping tests ([architecture](../architecture.md#local-screen-and-security)).
- With eight modules, the one-writer, one-layout-table and one-money-format rules in the [architecture](../architecture.md#modules) must hold; reviews check them.
