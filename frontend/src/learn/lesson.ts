import type { StepId, Unit } from "./curriculum";

/** The shape of a lesson or review file (spec 040, revision 3), named by its unit id.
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

export type Block = { text: string } | { sql: string; caption?: string };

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
}

export interface Content {
  unit: string;
  learn?: { blocks: Block[] };
  quiz?: { questions: Question[] };
  practice?: { exercises: Exercise[] };
}

const files = import.meta.glob<Content>(["./lessons/*.json", "./reviews/*.json"], {
  eager: true,
  import: "default",
});

/** Every written lesson and review, by unit id. */
export const CONTENT: Record<string, Content> = Object.fromEntries(
  Object.values(files).map((content) => [content.unit, content]),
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
