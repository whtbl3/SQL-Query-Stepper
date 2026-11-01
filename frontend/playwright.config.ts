import { defineConfig } from "@playwright/test";

// Browser tests of the layout (run with `make e2e`): the built UI served by the backend
// on a port of its own, a fresh server (no tables) per run.
export default defineConfig({
  testDir: "e2e",
  timeout: 30_000,
  fullyParallel: false,
  workers: 1,
  reporter: "list",
  use: {
    baseURL: "http://127.0.0.1:8765",
    viewport: { width: 1440, height: 900 },
    colorScheme: "dark",
  },
  webServer: {
    // No local model in browser tests (spec 034): they fake its answers where needed.
    command:
      "cd ../backend && SQLSTEPPER_OLLAMA_URL=http://127.0.0.1:9 uv run uvicorn sqlstepper.app:app --host 127.0.0.1 --port 8765",
    url: "http://127.0.0.1:8765",
    reuseExistingServer: false,
    timeout: 60_000,
  },
});
