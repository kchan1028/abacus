# Data model

The current database: tables, relationships, constraints, and deletion behavior. It describes what is implemented; requirements for the target model are in [product.md](product.md). Every change that affects the schema or data behavior updates this file in the same change.

## Storage and migrations

Not chosen. Depends on the stack ([D2](product.md#open-decisions)) and where tax data is stored ([D3](product.md#open-decisions)). Once chosen, migrations are append-only: never edit one that has been applied.

## Relationships

Nothing built yet.

## Tables

No tables yet.

## Deletion behavior

Decided with the data storage model ([D3](product.md#open-decisions)), including how a user deletes all of their tax data.

## Not in the database yet

Planned entities come from the spec ([D1](product.md#open-decisions)).
