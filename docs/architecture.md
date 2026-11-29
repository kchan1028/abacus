# Architecture

Status: Proposed (2026-11-29) until accepted decision records cover it. Requirements are in [product.md](../product.md); decisions are in [decisions/](decisions/README.md).

## What exists today (implemented)

Documentation and the Markdown link check (`scripts/check-doc-links.mjs`, run by `.github/workflows/docs.yml`). No application code.

## Constraints from the product brief

Sensitive tax data ([quality requirements](../product.md#quality-requirements)); the rest comes with the spec ([D1](../product.md#open-decisions)).

## Proposed logical components

Proposed once the stack ([D2](../product.md#open-decisions)) and data storage ([D3](../product.md#open-decisions)) are decided.

## Data boundaries

Not designed. Where taxpayer data lives is open decision [D3](../product.md#open-decisions).

## Open technical questions

Recorded with date, owner, and revisit condition, as [product.md](../product.md#open-decisions) describes.

## How this document changes

Update it in the same change as any code that alters the structure. A significant choice gets an ADR first.
