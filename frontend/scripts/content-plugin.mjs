import { execFile } from "node:child_process";
import { readFileSync, readdirSync, realpathSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
const app = fileURLToPath(new URL("../../", import.meta.url));
const privateRoot = resolve(app, "private");
const localRoot = resolve(app, ".local");
const importsRoot = resolve(app, "_imports");
const contentRoot = resolve(app, "content");
const virtualId = "virtual:chalkline-content";
// Each lesson's body (its blocks, in both languages) is a module of its own, loaded when the
// lesson opens, so the first screen does not carry every lesson's text (2026-11-13). Unit
// tests keep the bodies inline: they read lessons without a browser to load them.
const bodyPrefix = `${virtualId}/lesson/`;
const inlineBodies = Boolean(process.env.VITEST);

/** Whether a lesson is Premium (spec 063), by content/access.yaml's course levels. */
export function isPremium(rules, course, lesson) {
  const levels = rules?.courses?.[course];
  return levels === "all" || (Array.isArray(levels) && levels.includes(lesson.level_id));
}

/** A Premium lesson keeps its title and the ids of its activities, nothing they say: the
 *  text, exercises and quizzes come from the API to an account with Premium (spec 063). */
function leaveOut(lesson) {
  const stub = (items) => (items ?? []).map((item) => ({ id: item.id }));
  lesson.premium = true;
  lesson.blocks = [];
  lesson.exercises = stub(lesson.exercises);
  lesson.quizzes = stub(lesson.quizzes);
  if (lesson.en) {
    lesson.en.blocks = [];
    lesson.en.exercises = stub(lesson.en.exercises);
    lesson.en.quizzes = stub(lesson.en.quizzes);
  }
}

/** The index module: every lesson without its body, and a loader for each body. */
export function splitContent(compiled, compiledPython = null, rules = null) {
  const index = JSON.parse(compiled);
  // The Python course (spec 061) rides in the same module: its index beside SQL's, its
  // lesson bodies loaded the same way.
  index.python = compiledPython ? JSON.parse(compiledPython) : null;
  const bodies = {};
  const courses = [
    ["sql", index.lessons],
    ["python", index.python?.lessons ?? []],
  ];
  if (!inlineBodies)
    for (const [course, lessons] of courses)
      for (const lesson of lessons) {
        if (isPremium(rules, course, lesson)) {
          leaveOut(lesson);
          continue;
        }
        bodies[lesson.id] = { blocks: lesson.blocks, en: lesson.en ? lesson.en.blocks : null };
        lesson.blocks = [];
        if (lesson.en) lesson.en.blocks = [];
      }
  const loaders = Object.keys(bodies)
    .map((id) => `${JSON.stringify(id)}: () => import(${JSON.stringify(bodyPrefix + id)})`)
    .join(",\n");
  return {
    index: `export const bodies = {\n${loaders}\n};\nexport default ${JSON.stringify(index)};`,
    bodies,
  };
}
export async function compileContent(includeDrafts = false, module = "sqlstepper.content_system") {
  const python = process.env.CONTENT_PYTHON || resolve(app, "backend/.venv/bin/python");
  const { stdout, stderr } = await promisify(execFile)(
    python,
    ["-m", module, "--json", ...(includeDrafts ? ["--include-drafts"] : [])],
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
      [privateRoot, localRoot, importsRoot].some(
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
    "correct_option_id",
    "wrong_option_reasons",
    "Tập hợp bản ghi không phải hệ quản trị",
    "reference_sql",
    "expected_stdout",
    "reference_solution",
  ])
    if (source.includes(token)) throw new Error(`Private answer leakage in ${path}: ${token}`);
}
export const compilePython = () => compileContent(false, "sqlstepper.python_content");
/** content/access.yaml as the backend reads it (spec 063). */
export const compileAccess = () => compileContent(false, "sqlstepper.access");
export function contentPlugin() {
  let compiled = "";
  let compiledPython = "";
  let compiledAccess = "";
  let split = null;
  const current = async () => {
    if (!split)
      split = splitContent(
        compiled || (await compileContent()),
        compiledPython || (await compilePython()),
        JSON.parse(compiledAccess || (await compileAccess())),
      );
    return split;
  };
  return {
    name: "chalkline-content-v1",
    enforce: "pre",
    async buildStart() {
      compiled = await compileContent();
      compiledPython = await compilePython();
      compiledAccess = await compileAccess();
      split = null;
    },
    resolveId(source, importer) {
      if (source === virtualId) return `\0${virtualId}`;
      if (source.startsWith(bodyPrefix)) return `\0${source}`;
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
      if (id === `\0${virtualId}`) return (await current()).index;
      if (id.startsWith(`\0${bodyPrefix}`)) {
        const body = (await current()).bodies[id.slice(bodyPrefix.length + 1)];
        if (!body) throw new Error(`No lesson body for ${id}`);
        return `export default ${JSON.stringify(body)};`;
      }
    },
    configureServer(server) {
      // Served only by Vite's development server. Production builds never contain draft data.
      server.middlewares.use("/__chalkline/draft-preview", async (request, response) => {
        const id = new URL(request.url ?? "/", "http://localhost").searchParams.get("id") ?? "";
        if (!/^[a-z][a-z0-9_-]*$/.test(id)) {
          response.writeHead(400).end();
          return;
        }
        try {
          const index = JSON.parse(await compileContent(true));
          const lesson = index.lessons.find((item) => item.id === id && item.status === "draft");
          const next = lesson
            ? index.lessons.find(
                (item) => item.chapter_id === lesson.chapter_id && item.order > lesson.order,
              )
            : null;
          const previous = lesson
            ? index.lessons
                .filter(
                  (item) => item.chapter_id === lesson.chapter_id && item.order < lesson.order,
                )
                .at(-1)
            : null;
          const chapter = lesson
            ? index.chapters.find((item) => item.id === lesson.chapter_id)
            : null;
          const lessonLink = (item) =>
            item
              ? {
                  id: item.id,
                  title: item.title,
                  status: item.status,
                  replaces_legacy_id: item.replaces_legacy_id,
                }
              : null;
          response.setHeader("Cache-Control", "no-store");
          response.setHeader("Content-Type", "application/json; charset=utf-8");
          response.writeHead(lesson ? 200 : 404).end(
            JSON.stringify(
              lesson
                ? {
                    lesson,
                    chapter: chapter ? { id: chapter.id, title: chapter.title } : null,
                    next: lessonLink(next),
                    previous: lessonLink(previous),
                  }
                : { error: "Draft not found" },
            ),
          );
        } catch (error) {
          response.writeHead(500).end(JSON.stringify({ error: String(error) }));
        }
      });
      server.watcher.add(contentRoot);
      server.watcher.on("all", async (_event, path) => {
        if (path.startsWith(`${contentRoot}/`)) {
          try {
            compiled = await compileContent();
            compiledPython = await compilePython();
            compiledAccess = await compileAccess();
            split = null;
            for (const [id, module] of server.moduleGraph.idToModuleMap)
              if (id.startsWith(`\0${virtualId}`)) server.moduleGraph.invalidateModule(module);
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
