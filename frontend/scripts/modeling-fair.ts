/** Writes each modeling exercise's `fair` (spec 065): the rules its reference schema meets,
 *  so the browser grades a draft without the reference, which stays behind chalk.
 *
 *      npx vite-node scripts/modeling-fair.ts
 *
 *  Run it after any change to an exercise (scripts/build_modeling_originals.py too); the
 *  vitest suite fails while a file's `fair` is stale. Format with Biome after it. */
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { fairOf } from "../src/learn/modeling/grade";

const dir = resolve(import.meta.dirname, "../src/learn/modeling");
let changed = 0;
for (const file of readdirSync(dir).filter((f) => f.endsWith(".json"))) {
  const path = resolve(dir, file);
  const text = readFileSync(path, "utf8");
  const exercise = JSON.parse(text);
  if (!exercise.reference) continue;
  const fair = fairOf(exercise);
  if (JSON.stringify(fair) === JSON.stringify(exercise.fair)) continue;
  exercise.fair = fair;
  writeFileSync(path, `${JSON.stringify(exercise, null, 2)}\n`);
  changed += 1;
}
console.log(`${changed} exercises updated`);
