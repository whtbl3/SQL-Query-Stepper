import { defineConfig } from "@playwright/test";

// Screenshots and the GIF for the README (`make media`); not a test suite.
export default defineConfig({
  testDir: "media",
  timeout: 120_000,
  workers: 1,
  reporter: "list",
  use: {
    baseURL: "http://127.0.0.1:8766",
    viewport: { width: 1440, height: 860 },
    colorScheme: "dark",
    deviceScaleFactor: 1,
  },
  webServer: {
    command: "cd ../backend && uv run uvicorn sqlstepper.app:app --host 127.0.0.1 --port 8766",
    url: "http://127.0.0.1:8766",
    reuseExistingServer: false,
    timeout: 60_000,
  },
});
