import type { Content } from "../../src/learn/lesson";

/** Lessons for the browser tests only (spec 045): built in with `vite build --mode e2e`
 *  in place of `src/learn/fixtures.ts`, so the lesson screens are tested on lessons that
 *  do not change as the author writes the real ones. Never part of the app. */
const files = import.meta.glob<Content>("./lessons/*.json", { eager: true, import: "default" });

export const FIXTURES: Content[] = Object.values(files);
