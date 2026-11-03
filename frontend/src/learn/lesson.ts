/** The shape of a lesson file in `topics/` (spec 040). Results are never written here:
 *  every example and every expected result is computed by DuckDB when it runs. */

export type Block = { text: string } | { sql: string; caption?: string };

export interface TheoryPart {
  kind: "theory";
  title: string;
  blocks: Block[];
}

export interface QuizOption {
  text: string;
  correct?: boolean;
  /** Why this option is right or wrong; shown once it is picked. */
  why: string;
}

export interface QuizPart {
  kind: "quiz";
  title: string;
  question: string;
  sql?: string;
  options: QuizOption[];
}

export interface PracticePart {
  kind: "practice";
  title: string;
  task: string;
  /** The sample tables the task is about. */
  tables: string[];
  starter?: string;
  reference: string;
  /** The task asks for a row order; otherwise rows compare as a multiset. */
  ordered?: boolean;
  hint?: string;
}

export type Part = TheoryPart | QuizPart | PracticePart;

export interface Lesson {
  topic: string;
  parts: Part[];
}

export const PART_NAMES: Record<Part["kind"], string> = {
  theory: "Theory",
  quiz: "Quiz",
  practice: "Practice",
};

const files = import.meta.glob<Lesson>("./topics/*.json", { eager: true, import: "default" });

/** Every lesson in the repo, by topic id. */
export const LESSONS: Record<string, Lesson> = Object.fromEntries(
  Object.values(files).map((lesson) => [lesson.topic, lesson]),
);
