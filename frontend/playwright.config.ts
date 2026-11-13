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
    command:
      "cd ../backend && CHALKLINE_ACCOUNTS_DB=$(mktemp -d)/accounts.sqlite3 CHALKLINE_FRONTEND_DIST=../frontend/dist-e2e CHALKLINE_LOCAL_INTERVIEWS=0 uv run uvicorn sqlstepper.app:app --host 127.0.0.1 --port 8765",
    url: "http://127.0.0.1:8765",
    reuseExistingServer: false,
    timeout: 60_000,
  },
});
