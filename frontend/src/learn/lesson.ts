import LESSON_META from "virtual:lesson-meta";
import { PremiumRequired, resolveContent } from "../content/index";
import type { StepId, Unit } from "./curriculum";
import { FIXTURES } from "./fixtures";

/** The shape of a unit's file (spec 040, revision 3), named by its unit id.
 *  Results are never written here: every example and expected result is computed by
 *  DuckDB when it runs. */

export interface QuizOption {
  text: string;
  correct?: boolean;
  /** Why this option is right or wrong; shown once it is submitted. */
  why: string;
}

export interface Question {
  question: string;
  /** In a chapter quiz, the lesson the question comes from ("B04 · SELECT…", spec 047). */
  from?: string;
  /** More words of the question, when its title already says what it asks. */
  text?: string;
  sql?: string;
  /** A table or lines the question shows. */
  blocks?: Block[];
  hint?: string;
  options: QuizOption[];
  /** What follows the explanation (a result, a note), shown once the answer is given. */
  after?: Block[];
}

/** A drawing in the Learn step (spec 044): `figures/<figure>.svg`, drawn in the page's
 *  tokens. `alt` is read in its place; a figure of sample data names the `query` it was
 *  drawn from and the rows it `shows`, which the checks compare with DuckDB's result. */
export interface FigureBlock {
  figure: string;
  alt: string;
  caption?: string;
  query?: string;
  shows?: (string | number | boolean | null)[][];
}

/** A section of the Learn step (spec 044): its title, listed in the lesson's contents. */
export interface HeadingBlock {
  heading: string;
}

/** A query in a lesson (spec 047): `run: false` when it is shown only (not a SELECT on the
 *  course data, or after the unit changed the data); `fails` when it fails on purpose. */
export interface SqlBlock {
  sql: string;
  caption?: string;
  run?: boolean;
  fails?: boolean;
}

/** An aside the author sets apart ("Bạn có biết?"); a blank line splits its paragraphs. */
export interface NoteBlock {
  note: string;
}

/** A table written in the text, header row first; cells as written, with inline marks. */
export interface TableBlock {
  table: string[][];
  /** The stated result of the SQL block before it (spec 047). */
  result?: boolean;
  /** Rows of the result left out of the table ("… và N dòng nữa"). */
  more?: number;
}

/** Lines shown as they are, such as a plain file's contents. */
export interface PlainBlock {
  plain: string;
}

export type Block =
  | { text: string }
  | SqlBlock
  | FigureBlock
  | HeadingBlock
  | NoteBlock
  | TableBlock
  | PlainBlock;

export interface Exercise {
  title: string;
  /** The part of a long practice it belongs to ("Phần 1. Phía ứng dụng"). */
  part?: string;
  /** The task: plain text (the template), or the author's blocks (spec 047). */
  task: string | Block[];
  /** The tables the task is about. */
  tables: string[];
  starter?: string;
  /** The query whose result the learner's must match; none for a worked example. */
  reference?: string;
  /** The task asks for a row order; otherwise rows compare as a multiset. */
  ordered?: boolean;
  /** The column names the task asks for (2026-11-05); without it, every name counts. */
  names?: string[];
  hint?: string;
  /** Read, never checked (spec 047): its solution is not a SELECT on the course data. */
  worked?: boolean;
  /** A worked example's solution, as the author wrote it. */
  solution?: Block[];
  /** The result it wants as the learner sees it (spec 048): columns and first rows. */
  preview?: { columns: string[]; rows: string[][]; total: number };
  /** The stated result of the reference, kept for the checks; not shown. */
  result?: { table: string[][]; more?: number };
  /** What follows the solution, shown once the exercise is solved. */
  after?: Block[];
}

export interface Content {
  unit: string;
  /** Draft content written to try the screens; shown with a "Draft" tag until replaced. */
  draft?: boolean;
  /** Not yet rewritten on the course's English data (spec 048): shown as being rewritten. */
  legacy?: boolean;
  /** Minutes of reading, as the draft says ("5 phút đọc"). */
  minutes?: number;
  learn?: { blocks: Block[] };
  quiz?: { intro?: Block[]; questions: Question[] };
  /** A chapter practice's opening, and its closing part ("Học gì tiếp?"), spec 047. */
  practice?: { intro?: Block[]; exercises: Exercise[]; outro?: Block[] };
}

// Each lesson file is its own chunk, fetched when the lesson is opened; META (a small summary,
// made at build time) answers "is it written" for every unit without them.
// Intermediate and Advanced are Premium (spec 063, content/access.yaml): left out of the
// build and fetched from the API by an account with Premium. The build's Premium check
// (python -m sqlstepper.access --check-dist) fails if this and access.yaml ever disagree.
const loaders = import.meta.glob<Content>(
  ["./lessons/*.json", "!./lessons/intermediate-*.json", "!./lessons/advanced-*.json"],
  { import: "default" },
);

interface Meta {
  file: string;
  legacy?: boolean;
  draft?: boolean;
  minutes?: number;
  learn: number;
  quiz: number;
  practice: number;
  has: StepId[];
}

const metaOf = (content: Content): Meta => ({
  file: "",
  legacy: content.legacy,
  draft: content.draft,
  minutes: content.minutes,
  learn: content.learn?.blocks.length ?? 0,
  quiz: content.quiz?.questions.length ?? 0,
  practice: content.practice?.exercises.length ?? 0,
  has: (["learn", "quiz", "practice"] as const).filter((step) => content[step]),
});

const drawings = import.meta.glob<string>("./figures/*.svg", {
  eager: true,
  query: "?raw",
  import: "default",
});

// A picture a draft names by its file sits beside the drafts: docs/lessons/images/<unit>/.
const pictures = import.meta.glob<string>("../../../docs/lessons/images/*/*.svg", {
  eager: true,
  query: "?raw",
  import: "default",
});

/** Every figure's drawing, by name (spec 044): `<name>`, or `<unit>/<name>` for a picture. */
export const FIGURES: Record<string, string> = Object.fromEntries([
  ...Object.entries(drawings).map(([path, svg]) => [path.replace(/^.*\/|\.svg$/g, ""), svg]),
  ...Object.entries(pictures).map(([path, svg]) => [
    path.replace(/^.*\/images\/|\.svg$/g, ""),
    svg,
  ]),
]);

/** What is known of every unit's lesson without loading it. In the browser tests' build the
 *  test lessons are added and win over a real one of the same id (spec 045). */
export const META: Record<string, Meta> = {
  ...LESSON_META,
  ...Object.fromEntries(FIXTURES.map((content) => [content.unit, metaOf(content)])),
};

/** A unit's lesson, fetched on demand; a unit being rewritten has nothing to show. */
export async function loadContent(unitId: string): Promise<Content | undefined> {
  const fixture = FIXTURES.find((content) => content.unit === unitId);
  if (fixture) return fixture;
  const meta = META[unitId];
  if (!meta || meta.legacy) return undefined;
  const bundled = loaders[`./lessons/${meta.file}`];
  if (bundled) return bundled();
  const response = await fetch(`/api/premium/legacy/${encodeURIComponent(unitId)}`, {
    credentials: "same-origin",
  });
  if (response.status === 402) throw new PremiumRequired();
  if (!response.ok) return undefined;
  return (await response.json()) as Content;
}

/** Whether a step of a unit has been written. */
/** Units whose content is still on the old data, being rewritten (spec 048). */
export function isLegacy(unitId: string): boolean {
  return !resolveContent(unitId) && META[unitId]?.legacy === true;
}

export function hasContent(unit: Unit, step: StepId): boolean {
  const fileLesson = resolveContent(unit.id);
  if (fileLesson)
    return (
      (step === "learn" && unit.kind === "lesson") ||
      (step === "quiz" && fileLesson.quizzes.length > 0) ||
      (step === "practice" && (unit.kind === "practice" || fileLesson.exercises.length > 0))
    );
  const meta = META[unit.id];
  if (!meta || meta.legacy) return false;
  return meta[step] > 0;
}

export const STEP_NAMES: Record<StepId, string> = {
  learn: "Lesson",
  quiz: "Quiz",
  practice: "Practice",
};

/** Steps of a unit done or skipped, of those that can be done here. */
export function stepProgress(
  unit: Unit,
  progress: { done: string[]; skipped: string[] },
): { finished: number; total: number; percent: number } {
  const steps = unit.steps.filter(
    (s) =>
      s !== "practice" ||
      hasContent(unit, "practice") ||
      (unit.runnable && !hasContent(unit, "learn")),
  );
  const finished = steps.filter((s) => {
    const key = `${unit.id}/${s}`;
    return progress.done.includes(key) || progress.skipped.includes(key);
  }).length;
  return {
    finished,
    total: steps.length,
    percent: steps.length === 0 ? 0 : Math.round((finished / steps.length) * 100),
  };
}
