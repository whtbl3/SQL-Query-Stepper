import { defineConfig } from "@playwright/test";

// Browser tests of the layout (run with `make e2e`): the built UI served by the backend
// on a port of its own, a fresh server (no tables, no sessions: a new accounts file) per run.
export default defineConfig({
  testDir: "e2e",
  timeout: 30_000,
  fullyParallel: false,
  workers: 1,
  reporter: "list",
  // Every test starts signed in (spec 043); the sign-in tests empty this state.
  globalSetup: "./e2e/global-setup.ts",
  use: {
    storageState: "e2e/.auth.json",
    baseURL: "http://127.0.0.1:8765",
    viewport: { width: 1440, height: 900 },
    colorScheme: "light",
  },
  webServer: {
    // No model in browser tests (specs 034, 038): no API key; they fake its answers.
    // Python programs (spec 061) run under bubblewrap where it is installed; on a machine
    // without it, this local test server runs them under resource limits only.
    command:
      "rm -f /tmp/chalkline-e2e-accounts.sqlite3* && cd ../backend && CHALKLINE_PYTHON_SANDBOX=$(command -v bwrap >/dev/null && echo bwrap || echo rlimit) CHALKLINE_ACCOUNTS_DB=/tmp/chalkline-e2e-accounts.sqlite3 CHALKLINE_FRONTEND_DIST=../frontend/dist-e2e CHALKLINE_LOCAL_INTERVIEWS=0 uv run uvicorn sqlstepper.app:app --host 127.0.0.1 --port 8765",
    url: "http://127.0.0.1:8765",
    reuseExistingServer: false,
    timeout: 60_000,
  },
});
