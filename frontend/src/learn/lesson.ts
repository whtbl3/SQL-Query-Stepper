/** The shape of a lesson file in `lessons/` (spec 040), named by its lesson id. Results are
 *  never written here: every example and expected result is computed by DuckDB at run time. */

export interface QuizOption {
  text: string;
  correct?: boolean;
  /** Why this option is right or wrong; shown once it is picked. */
  why: string;
}

export interface Question {
  question: string;
  sql?: string;
  options: QuizOption[];
}

export type Block = { text: string } | { sql: string; caption?: string } | { check: Question };

export interface LessonContent {
  lesson: string;
  kind: "lesson";
  blocks: Block[];
}

export interface QuizContent {
  lesson: string;
  kind: "quiz";
  questions: Question[];
}

export interface PracticeContent {
  lesson: string;
  kind: "practice";
  task: string;
  /** The sample tables the task is about. */
  tables: string[];
  starter?: string;
  reference: string;
  /** The task asks for a row order; otherwise rows compare as a multiset. */
  ordered?: boolean;
  hint?: string;
}

export type Content = LessonContent | QuizContent | PracticeContent;

const files = import.meta.glob<Content>("./lessons/*.json", { eager: true, import: "default" });

/** Every written lesson, by lesson id. */
export const CONTENT: Record<string, Content> = Object.fromEntries(
  Object.values(files).map((content) => [content.lesson, content]),
);

export function hasContent(id: string): boolean {
  return id in CONTENT;
}

export const KIND_NAMES = { lesson: "Lesson", quiz: "Quiz", practice: "Practice" } as const;
