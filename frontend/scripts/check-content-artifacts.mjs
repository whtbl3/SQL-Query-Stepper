import { readFileSync, readdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { assertPublicSource } from "./content-plugin.mjs";
let files = 0;
function scan(directory) {
  for (const entry of readdirSync(directory, { withFileTypes: true })) {
    const path = `${directory}/${entry.name}`;
    if (entry.isSymbolicLink()) throw new Error(`Unexpected symlink in build: ${path}`);
    if (entry.isDirectory()) scan(path);
    else {
      assertPublicSource(readFileSync(path, "utf8"), path);
      files++;
    }
  }
}
scan(fileURLToPath(new URL("../dist", import.meta.url)));
console.log(`Public artifact audit passed: ${files} files, no private grading fields or canary.`);
