# 0003. Playwright browser tests for the local screen

Status: Accepted (2026-11-29, project owner)

## Context
The owner ships changes through the shared `agent-pipeline` skill, which writes Playwright tests for every code change and gates auto-merge on a CI check named `playwright`. [ADR 0001](0001-python-local-screen.md) chose Python and a local screen, and the test plan planned in-process screen tests with no browser automation.

## Options considered
### Option A: Add Playwright as test-only tooling
A `package.json` with `@playwright/test`, a `playwright.config.ts` that starts the screen in e2e mode, and a CI job that runs pytest and then Playwright. The application stays Python with no runtime dependencies.
### Option B: Repository settings only
Auto-merge and branch protection without the pipeline's test step; code changes merge by hand.
### Option C: No agent-pipeline in this repository

## Decision
Option A. Browser tests exercise the local screen as the owner uses it, and the pipeline works as designed.

## Consequences
- Node 24 and npm are needed to run browser tests, not to run Abacus.
- The screen needs an e2e mode: fixed port, token from `ABACUS_E2E_TOKEN`, a fresh temporary data folder, and fabricated fixtures only ([architecture](../architecture.md#browser-tests)).
- CI job `playwright` runs pytest and Playwright and is the required merge check.
- In-process tests in `tests/test_web.py` stay for security checks that need exact HTTP control.
