import { resolveContent } from "../content/index";
import { unitById } from "./curriculum";

/** One exercise of a file lesson's Practice, remembered as solved by the exercise's own ID,
 *  so adding, removing or reordering exercises never moves a learner's progress. */
export const fileExerciseKey = (unit: string, exerciseId: string) =>
  `${unit}/practice-${exerciseId}`;

/** The Practice order a lesson had when its progress was saved by position ("practice-N"),
 *  for the lessons whose Practice changed since (2026-11-11: Practice became SQL only, its
 *  choice questions moved to the Quiz or, being Quiz copies, were dropped). Others kept
 *  their order, so their current one is the one the keys were made on. */
const POSITIONAL_ORDER: Record<string, string[]> = {
  "sql-basic-bieu-thuc-so-hoc": [
    "sql-basic-12-ex-01",
    "sql-basic-12-ex-02",
    "sql-basic-12-ex-03",
    "sql-basic-12-ex-04",
    "sql-basic-12-ex-05",
  ],
  "sql-basic-ham-so": [
    "sql-basic-13-ex-01",
    "sql-basic-13-ex-02",
    "sql-basic-13-ex-03",
    "sql-basic-13-ex-04",
    "sql-basic-13-ex-05",
  ],
  "sql-basic-ngay-gio": [
    "sql-basic-14-ex-01",
    "sql-basic-14-ex-02",
    "sql-basic-14-ex-03",
    "sql-basic-14-ex-04",
    "sql-basic-14-ex-05",
  ],
  "sql-basic-cast-chuyen-kieu": [
    "sql-basic-15-ex-01",
    "sql-basic-15-ex-02",
    "sql-basic-15-ex-03",
    "sql-basic-15-ex-04",
  ],
  "sql-basic-case-when": [
    "sql-basic-16-ex-01",
    "sql-basic-16-ex-02",
    "sql-basic-16-ex-03",
    "sql-basic-16-ex-04",
  ],
  "sql-basic-cau-select-hoan-chinh": [
    "sql-basic-17-ex-01",
    "sql-basic-17-ex-02",
    "sql-basic-17-ex-03",
    "sql-basic-17-ex-04",
  ],
  "sql-basic-thuc-hanh-tong-hop": [
    "sql-basic-18-ex-01",
    "sql-basic-18-ex-02",
    "sql-basic-18-ex-03",
    "sql-basic-18-ex-04",
    "sql-basic-18-ex-05",
  ],
  "sql-intermediate-inner-join": [
    "sql-intermediate-01-ex-01",
    "sql-intermediate-01-ex-02",
    "sql-intermediate-01-ex-03",
    "sql-intermediate-01-ex-04",
  ],
  "sql-intermediate-left-join": [
    "sql-intermediate-02-ex-01",
    "sql-intermediate-02-ex-02",
    "sql-intermediate-02-ex-03",
    "sql-intermediate-02-ex-04",
  ],
  "sql-intermediate-join-nhieu-bang": [
    "sql-intermediate-03-ex-01",
    "sql-intermediate-03-ex-02",
    "sql-intermediate-03-ex-03",
    "sql-intermediate-03-ex-04",
  ],
  "sql-intermediate-right-full-join": [
    "sql-intermediate-04-ex-01",
    "sql-intermediate-04-ex-02",
    "sql-intermediate-04-ex-03",
    "sql-intermediate-04-ex-04",
  ],
  "sql-intermediate-self-join": [
    "sql-intermediate-05-ex-01",
    "sql-intermediate-05-ex-02",
    "sql-intermediate-05-ex-03",
    "sql-intermediate-05-ex-04",
  ],
  "sql-intermediate-cross-join": [
    "sql-intermediate-06-ex-01",
    "sql-intermediate-06-ex-02",
    "sql-intermediate-06-ex-03",
    "sql-intermediate-06-ex-04",
  ],
  "sql-intermediate-set-operations": [
    "sql-intermediate-07-ex-01",
    "sql-intermediate-07-ex-02",
    "sql-intermediate-07-ex-03",
    "sql-intermediate-07-ex-04",
  ],
  "sql-intermediate-subquery": [
    "sql-intermediate-08-ex-01",
    "sql-intermediate-08-ex-02",
    "sql-intermediate-08-ex-03",
    "sql-intermediate-08-ex-04",
  ],
  "sql-intermediate-cte": [
    "sql-intermediate-09-ex-01",
    "sql-intermediate-09-ex-02",
    "sql-intermediate-09-ex-03",
    "sql-intermediate-09-ex-04",
  ],
  "sql-intermediate-conditional-aggregation": [
    "sql-intermediate-10-ex-01",
    "sql-intermediate-10-ex-02",
    "sql-intermediate-10-ex-03",
    "sql-intermediate-10-ex-04",
  ],
  "sql-intermediate-ranking-window": [
    "sql-intermediate-11-ex-01",
    "sql-intermediate-11-ex-02",
    "sql-intermediate-11-ex-03",
    "sql-intermediate-11-ex-04",
  ],
  "sql-intermediate-aggregate-window": [
    "sql-intermediate-12-ex-01",
    "sql-intermediate-12-ex-02",
    "sql-intermediate-12-ex-03",
    "sql-intermediate-12-ex-04",
  ],
  "sql-intermediate-value-offset-window": [
    "sql-intermediate-13-ex-01",
    "sql-intermediate-13-ex-02",
    "sql-intermediate-13-ex-03",
    "sql-intermediate-13-ex-04",
  ],
  "sql-intermediate-distribution-window": [
    "sql-intermediate-14-ex-01",
    "sql-intermediate-14-ex-02",
    "sql-intermediate-14-ex-03",
    "sql-intermediate-14-ex-04",
  ],
  "sql-intermediate-advanced-grouping": [
    "sql-intermediate-15-ex-01",
    "sql-intermediate-15-ex-02",
    "sql-intermediate-15-ex-03",
    "sql-intermediate-15-ex-04",
  ],
  "sql-intermediate-index-sargable": [
    "sql-intermediate-16-ex-01",
    "sql-intermediate-16-ex-02",
    "sql-intermediate-16-ex-03",
    "sql-intermediate-16-ex-04",
  ],
  "sql-intermediate-explain-plan": [
    "sql-intermediate-17-ex-01",
    "sql-intermediate-17-ex-02",
    "sql-intermediate-17-ex-03",
    "sql-intermediate-17-ex-04",
  ],
  "sql-intermediate-thuc-hanh-tong-hop": [
    "sql-intermediate-18-ex-01",
    "sql-intermediate-18-ex-02",
    "sql-intermediate-18-ex-03",
    "sql-intermediate-18-ex-04",
    "sql-intermediate-18-ex-05",
  ],
};

/** Moves "<unit>/practice-N" keys of file lessons to the exercise they were made on; a key
 *  whose exercise has left the Practice is dropped. Other keys pass unchanged. */
export function moveExerciseKeys(keys: string[]): string[] {
  const moved = keys.flatMap((key) => {
    const m = /^([\w-]+)\/practice-(\d+)$/.exec(key);
    const lesson = m ? resolveContent(m[1]) : undefined;
    if (!m || !lesson) return [key];
    // A guided lab has chapter progress and no file exercises to migrate.
    if (unitById(m[1])?.kind === "practice" && !lesson.exercises.length) return [key];
    const order = POSITIONAL_ORDER[lesson.id] ?? lesson.exercises.map((e) => e.id);
    const id = order[Number(m[2]) - 1];
    return id && lesson.exercises.some((e) => e.id === id) ? [fileExerciseKey(m[1], id)] : [];
  });
  return [...new Set(moved)];
}
