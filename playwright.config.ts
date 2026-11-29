import { existsSync } from 'node:fs';
import { defineConfig, devices } from '@playwright/test';

// The local screen runs in e2e mode: a fixed port, a token from ABACUS_E2E_TOKEN, and a fresh
// temporary data folder with fabricated fixtures only (docs/architecture.md, "Browser tests").
// Until src/abacus/web.py exists there is no server to start, and the suite has no tests.
const hasScreen = existsSync('src/abacus/web.py');
const port = 8765;

export default defineConfig({
  testDir: 'tests/e2e',
  forbidOnly: !!process.env.CI,
  reporter: process.env.CI ? [['list'], ['html', { open: 'never' }]] : 'list',
  use: { baseURL: `http://127.0.0.1:${port}` },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
  webServer: hasScreen
    ? {
        command: `.venv/bin/python -m abacus --e2e --port ${port}`,
        url: `http://127.0.0.1:${port}/health`,
        env: { ABACUS_E2E_TOKEN: process.env.ABACUS_E2E_TOKEN ?? 'e2e-local-token' },
        reuseExistingServer: !process.env.CI,
      }
    : undefined,
});
