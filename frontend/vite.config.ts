/// <reference types="vitest" />
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { contentPlugin } from "./scripts/content-plugin.mjs";

// `--mode e2e` (make e2e) builds the browser tests' lessons in (spec 045); the app has none.
const fixtures = decodeURIComponent(new URL("./e2e/fixtures/content.ts", import.meta.url).pathname);

export default defineConfig(({ mode }) => ({
  plugins: [react(), contentPlugin()],
  resolve: mode === "e2e" ? { alias: [{ find: /^\.\/fixtures$/, replacement: fixtures }] } : {},
  server: {
    host: "127.0.0.1",
    fs: { deny: ["**/.env*", "**/private/**", "**/.local/**", "**/*.pgpass", "**/.git/**"] },
    proxy: { "/api": "http://127.0.0.1:8000" },
  },
  // Browser tests in e2e/ run with Playwright (`make e2e`), not Vitest.
  test: { environment: "node", include: ["src/**/*.test.ts", "src/**/*.test.tsx"] },
}));
