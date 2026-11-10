import { execFile } from "node:child_process";
import { readFileSync, readdirSync, realpathSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
const app = fileURLToPath(new URL("../../", import.meta.url));
const privateRoot = resolve(app, "private");
const localRoot = resolve(app, ".local");
const contentRoot = resolve(app, "content");
const virtualId = "virtual:chalkline-content";
export async function compileContent() {
  const python = process.env.CONTENT_PYTHON || resolve(app, "backend/.venv/bin/python");
  const { stdout, stderr } = await promisify(execFile)(
    python,
    ["-m", "sqlstepper.content_system", "--json"],
    {
      cwd: resolve(app, "backend"),
      encoding: "utf8",
      maxBuffer: 8 * 1024 * 1024,
    },
  );
  if (stderr) process.stderr.write(stderr);
  return stdout;
}
export function assertPublicModule(path) {
  const clean = path
    .replace(/^\0/, "")
    .replace(/^\/@fs/, "")
    .split("?")[0];
  let canonical = clean;
  try {
    canonical = realpathSync(clean);
  } catch {
    /* Missing files are handled by Vite. */
  }
  if (
    [clean, canonical].some((candidate) =>
      [privateRoot, localRoot].some(
        (root) => candidate === root || candidate.startsWith(`${root}/`),
      ),
    )
  )
    throw new Error(
      `Private grading data or local server configuration cannot be imported by frontend: ${path}`,
    );
}
export function assertPublicSource(source, path) {
  for (const token of [
    "CHALKLINE_PRIVATE_GRADING_NEVER_SHIP_73b91",
    "correct_option_ids",
    "reference_sql",
  ])
    if (source.includes(token)) throw new Error(`Private answer leakage in ${path}: ${token}`);
}
export function contentPlugin() {
  let compiled = "";
  return {
    name: "chalkline-content-v1",
    enforce: "pre",
    async buildStart() {
      compiled = await compileContent();
    },
    resolveId(source, importer) {
      if (source === virtualId) return `\0${virtualId}`;
      if (source.startsWith(".") || source.startsWith("/")) {
        const path = resolve(
          importer ? dirname(importer.split("?")[0]) : app,
          source.split("?")[0],
        );
        assertPublicModule(path);
      }
    },
    async load(id) {
      assertPublicModule(id);
      if (id === `\0${virtualId}`) return `export default ${compiled || (await compileContent())};`;
    },
    configureServer(server) {
      server.watcher.add(contentRoot);
      server.watcher.on("all", async (_event, path) => {
        if (path.startsWith(`${contentRoot}/`)) {
          try {
            compiled = await compileContent();
            const module = server.moduleGraph.getModuleById(`\0${virtualId}`);
            if (module) server.moduleGraph.invalidateModule(module);
            server.ws.send({ type: "full-reload" });
          } catch (error) {
            server.ws.send({
              type: "error",
              err: { message: String(error), stack: "", plugin: "chalkline-content-v1" },
            });
          }
        }
      });
    },
    generateBundle(_options, bundle) {
      for (const [path, item] of Object.entries(bundle))
        assertPublicSource(item.type === "chunk" ? item.code : String(item.source), path);
      const scanPublic = (directory) => {
        for (const entry of readdirSync(directory, { withFileTypes: true })) {
          const path = resolve(directory, entry.name);
          if (entry.isSymbolicLink()) throw new Error(`Public assets cannot be symlinks: ${path}`);
          if (entry.isDirectory()) scanPublic(path);
          else assertPublicSource(readFileSync(path, "utf8"), path);
        }
      };
      scanPublic(resolve(app, "frontend/public"));
    },
  };
}
