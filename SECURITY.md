# Security policy

Status: Only documentation exists. No code handles sign-in, payments, or personal data yet. Abacus will handle sensitive tax data, so where it is stored is decided before any is collected ([D3](product.md#open-decisions)). Keep this paragraph true; every change that makes it untrue updates it.

## Supported versions

`main` only.

## What to report

Anything that could expose personal data, let someone act with permissions they should not have, move money incorrectly, or leak secrets.

## How to report

Do not open a public issue, pull request, or discussion. Use GitHub's private vulnerability reporting: https://github.com/kchan1028/abacus/security/advisories/new. Include what you found, how to reproduce it with fake data, and the impact you expect.

## What happens next

The project owner acknowledges reports within 7 days, agrees a fix and disclosure date with the reporter, and credits them unless they prefer not to be named.

## Security requirements the product is held to (Planned)

Provisional: taxpayer data never in the repository, logs, or fixtures; secrets only from the environment; storage and encryption set by [D3](product.md#open-decisions). Homes: [product.md](product.md#quality-requirements) and the [coding guide](docs/coding-guide.md).
