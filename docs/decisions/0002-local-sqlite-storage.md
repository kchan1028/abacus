# 0002. Local SQLite file outside the repository

Status: Accepted (2026-11-29, project owner)

## Context
[product.md D3](../../product.md#open-decisions) decided for M1 that tax data stays on the owner's encrypted disk, outside backups, with a delete-everything step. M1 needs atomic imports, uniqueness rules for reimports, and an audit log.

## Options considered
### Option A: SQLite file in a data folder outside the repository
Transactions give all-or-nothing imports; unique and check constraints enforce reimport and traceability rules; one file to delete.
### Option B: CSV or JSON files
No database, but atomic multi-file writes and uniqueness checks would be hand-written.

## Decision
Option A. One `abacus.db` in `~/AbacusData/` (configurable), with exports in `~/AbacusData/exports/`. The folder is excluded from Time Machine and never inside the repository.

## Consequences
- Delete all data removes `abacus.db` and `exports/`.
- Schema changes need a migration step in `store.py` with a schema version.
- Retention and purge beyond delete-everything wait for CPA answer C7 (M2).
