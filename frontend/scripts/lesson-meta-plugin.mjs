import { readFileSync, readdirSync } from "node:fs";

/** `virtual:lesson-meta`: one small record per lesson file (is it written, how many blocks,
 *  questions and exercises, how long), so Home, the course pages and the bar can say what
 *  exists without loading the lessons themselves. A lesson's body is its own file, loaded
 *  when the lesson is opened. */
export function lessonMetaPlugin() {
  const id = "virtual:lesson-meta";
  const dir = new URL("../src/learn/lessons/", import.meta.url);
  return {
    name: "lesson-meta",
    resolveId(source) {
      return source === id ? `\0${id}` : null;
    },
    load(loaded) {
      if (loaded !== `\0${id}`) return null;
      const meta = {};
      for (const file of readdirSync(dir)
        .filter((f) => f.endsWith(".json"))
        .sort()) {
        const content = JSON.parse(readFileSync(new URL(file, dir), "utf8"));
        meta[content.unit] = {
          file,
          legacy: content.legacy === true || undefined,
          draft: content.draft === true || undefined,
          minutes: content.minutes,
          learn: content.learn?.blocks?.length ?? 0,
          quiz: content.quiz?.questions?.length ?? 0,
          practice: content.practice?.exercises?.length ?? 0,
          has: ["learn", "quiz", "practice"].filter((step) => content[step]),
        };
        this.addWatchFile(new URL(file, dir).pathname);
      }
      return `export default ${JSON.stringify(meta)};`;
    },
  };
}
