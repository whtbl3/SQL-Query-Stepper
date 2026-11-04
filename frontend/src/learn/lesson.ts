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
  sql?: string;
  hint?: string;
  options: QuizOption[];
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

/** An aside the author sets apart ("Bạn có biết?"); a blank line splits its paragraphs. */
export interface NoteBlock {
  note: string;
}

/** A table written in the text, header row first; cells as written, with inline marks. */
export interface TableBlock {
  table: string[][];
}

/** Lines shown as they are, such as a plain file's contents. */
export interface PlainBlock {
  plain: string;
}

export type Block =
  | { text: string }
  | { sql: string; caption?: string }
  | FigureBlock
  | HeadingBlock
  | NoteBlock
  | TableBlock
  | PlainBlock;

export interface Exercise {
  title: string;
  task: string;
  /** The sample tables the task is about. */
  tables: string[];
  starter?: string;
  reference: string;
  /** The task asks for a row order; otherwise rows compare as a multiset. */
  ordered?: boolean;
  hint?: string;
  /** What the result shows, once the exercise is solved. */
  explain?: string;
}

export interface Content {
  unit: string;
  /** Draft content written to try the screens; shown with a "Draft" tag until replaced. */
  draft?: boolean;
  learn?: { blocks: Block[] };
  quiz?: { questions: Question[] };
  practice?: { exercises: Exercise[] };
}

const files = import.meta.glob<Content>("./lessons/*.json", {
  eager: true,
  import: "default",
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

/** Every written unit, by unit id. In the browser tests' build the test lessons are added
 *  and win over a real one of the same id (spec 045). */
export const CONTENT: Record<string, Content> = Object.fromEntries(
  [...Object.values(files), ...FIXTURES].map((content) => [content.unit, content]),
);

/** Whether a step of a unit has been written. */
export function hasContent(unit: Unit, step: StepId): boolean {
  const content = CONTENT[unit.id];
  if (!content) return false;
  if (step === "learn") return (content.learn?.blocks.length ?? 0) > 0;
  if (step === "quiz") return (content.quiz?.questions.length ?? 0) > 0;
  return (content.practice?.exercises.length ?? 0) > 0;
}

export const STEP_NAMES: Record<StepId, string> = {
  learn: "Learn",
  quiz: "Quiz",
  practice: "Practice",
};

/** Steps of a unit done or skipped, of those that can be done here. */
export function stepProgress(
  unit: Unit,
  progress: { done: string[]; skipped: string[] },
): { finished: number; total: number; percent: number } {
  const steps = unit.steps.filter((s) => s !== "practice" || unit.runnable);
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
