/// <reference types="vitest" />
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { contentPlugin } from "./scripts/content-plugin.mjs";
import { lessonMetaPlugin } from "./scripts/lesson-meta-plugin.mjs";

// `--mode e2e` (make e2e) builds the browser tests' lessons in (spec 045); the app has none.
const fixtures = decodeURIComponent(new URL("./e2e/fixtures/content.ts", import.meta.url).pathname);

export default defineConfig(({ mode }) => ({
  plugins: [react(), contentPlugin(), lessonMetaPlugin()],
  resolve: mode === "e2e" ? { alias: [{ find: /^\.\/fixtures$/, replacement: fixtures }] } : {},
  server: {
    host: "127.0.0.1",
    fs: {
      deny: [
        "**/.env*",
        "**/private/**",
        "**/_imports/**",
        "**/.local/**",
        "**/*.pgpass",
        "**/.git/**",
      ],
    },
    proxy: { "/api": "http://127.0.0.1:8000" },
  },
  // Browser tests in e2e/ run with Playwright (`make e2e`), not Vitest.
  build: {
    // The browser tests' build goes beside the app's, so a test run never replaces the
    // build `make dev` serves.
    outDir: mode === "e2e" ? "dist-e2e" : "dist",
    rollupOptions: {
      output: {
        // Libraries that change rarely sit in their own files, so a new release of the app
        // does not make the reader download them again.
        manualChunks: {
          react: ["react", "react-dom"],
          codemirror: [
            "codemirror",
            "@codemirror/state",
            "@codemirror/view",
            "@codemirror/language",
            "@codemirror/lang-sql",
            "@lezer/highlight",
          ],
        },
      },
    },
  },
  test: { environment: "node", include: ["src/**/*.test.ts", "src/**/*.test.tsx"] },
}));
