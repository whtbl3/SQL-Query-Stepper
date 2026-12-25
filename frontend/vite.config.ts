/// <reference types="vitest" />
import react from "@vitejs/plugin-react";
import { type Plugin, defineConfig } from "vite";
import { contentPlugin } from "./scripts/content-plugin.mjs";
import { lessonMetaPlugin } from "./scripts/lesson-meta-plugin.mjs";

// `--mode e2e` (make e2e) builds the browser tests' lessons in (spec 045); the app has none.
const fixtures = decodeURIComponent(new URL("./e2e/fixtures/content.ts", import.meta.url).pathname);

// The faces the first screen is set in load with the page instead of after the CSS, so text
// does not reflow when they arrive (2026-11-13).
const FIRST_FACES = [
  /^geist-latin-(400|600)-normal-.*\.woff2$/,
  /^newsreader-latin-400-normal-.*\.woff2$/,
];
function preloadFaces(): Plugin {
  return {
    name: "chalkline-preload-faces",
    apply: "build",
    transformIndexHtml(_html, ctx) {
      const files = Object.keys(ctx.bundle ?? {}).filter((file) =>
        FIRST_FACES.some((face) => face.test(file.split("/").pop() ?? "")),
      );
      return files.map((file) => ({
        tag: "link",
        attrs: {
          rel: "preload",
          as: "font",
          type: "font/woff2",
          href: `/${file}`,
          crossorigin: "",
        },
        injectTo: "head" as const,
      }));
    },
  };
}

// The app's stylesheet loads beside the page instead of holding its first paint, so the
// splash in index.html shows at once on a slow line; main.tsx waits for it before the app
// mounts, so nothing is ever drawn unstyled (2026-11-13).
function stylesAfterSplash(): Plugin {
  return {
    name: "chalkline-styles-after-splash",
    apply: "build",
    enforce: "post",
    transformIndexHtml(html) {
      return html.replace(
        /<link rel="stylesheet"( crossorigin)? href="([^"]+)">/g,
        (_all, cross: string | undefined, href: string) =>
          `<link rel="stylesheet"${cross ?? ""} href="${href}" media="print" data-app-css onload="this.media='all'">`,
      );
    },
  };
}

export default defineConfig(({ mode }) => ({
  plugins: [react(), contentPlugin(), lessonMetaPlugin(), preloadFaces(), stylesAfterSplash()],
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
          xyflow: ["@xyflow/react"],
          sqlFormatter: ["sql-formatter"],
        },
      },
    },
  },
  test: { environment: "node", include: ["src/**/*.test.ts", "src/**/*.test.tsx"] },
}));
