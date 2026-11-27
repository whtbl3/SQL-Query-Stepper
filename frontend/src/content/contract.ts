/** Public projection of content_contract.py (authoring authority, emits JSON Schemas). */
export interface MarkdownNode {
  type: string;
  raw?: string;
  attrs?: {
    level?: number;
    info?: string;
    url?: string;
    title?: string;
    ordered?: boolean;
    start?: number;
    align?: "left" | "center" | "right" | null;
    head?: boolean;
  };
  children?: MarkdownNode[];
  id?: string;
  tables?: string[];
}
export interface SqlExercise {
  id: string;
  type: "sql_read_only" | "sql_workspace";
  title: string;
  instructions: string;
  difficulty: "easy" | "medium" | "hard";
  dataset_id: string;
  allowed_tables: string[];
  starter_code: string;
  hints: string[];
  validation: { mode: "result" | "structure" | "workspace" };
}
export interface ChoiceItem {
  id: string;
  text: string;
}
/** What a choice activity shows (never its answer): options, or two columns to pair. */
export interface ChoiceFields {
  prompt: string;
  sql?: string | null;
  options: ChoiceItem[];
  /** matching only: the left column in order, the right column as shown. */
  left?: ChoiceItem[] | null;
  right?: ChoiceItem[] | null;
  /** Revealed one at a time on request. */
  hints?: string[];
}
/** A practice exercise answered by choosing or pairing, graded like a quiz question. */
export interface ChoiceExercise extends ChoiceFields {
  id: string;
  type: "multiple_choice" | "multiple_select" | "matching";
  title: string;
  difficulty: "easy" | "medium" | "hard";
  hints: string[];
}
/** A Python program to write (spec 061): it reads stdin and prints; Run executes it in the
 *  browser (Pyodide), Submit grades it on the server against private cases. */
export interface PythonExercise {
  id: string;
  type: "python_code";
  title: string;
  instructions: string;
  difficulty: "easy" | "medium" | "hard";
  starter_code: string;
  hints: string[];
  validation: { mode: "stdout" };
  /** What Run feeds input() by default: the first example's input. */
  stdin: string;
  public_examples: { stdin: string; stdout: string }[];
}
export type Exercise = SqlExercise | ChoiceExercise | PythonExercise;
export const isSqlExercise = (exercise: Exercise): exercise is SqlExercise =>
  exercise.type === "sql_read_only" || exercise.type === "sql_workspace";
export const isPythonExercise = (exercise: Exercise): exercise is PythonExercise =>
  exercise.type === "python_code";
export interface Quiz extends ChoiceFields {
  id: string;
  type:
    | "multiple_choice"
    | "multiple_select"
    | "true_false"
    | "predict_sql_output"
    | "find_sql_error"
    | "matching";
  feedback: { mode: "server"; pending_message: string };
}
export interface FileLesson {
  schema_version: 1;
  id: string;
  /** Premium (spec 063): the build leaves out its text and activities; the API sends them. */
  premium?: boolean;
  title: string;
  description: string;
  order: number;
  estimated_minutes: number;
  time_breakdown?: { reading: number; practice: number; quiz: number };
  columns_used?: Record<string, string[]>;
  replaces_legacy_id?: string | null;
  supersedes_pilot_ids?: string[];
  dataset_id: string;
  tables_used: string[];
  prerequisites: string[];
  status: "draft" | "published";
  slug: string;
  chapter_id: string;
  level_id: "basic" | "intermediate" | "advanced";
  blocks: MarkdownNode[];
  exercises: Exercise[];
  quizzes: Quiz[];
  /** Python lessons only (spec 061): the course they are on, e.g. "python-basic". */
  course?: string;
  /** Set by localizeLesson (spec 060): the language this copy is read in. */
  read_in?: "vi" | "en";
  /** The lesson in English (spec 060): the same activities, in other words. */
  en?: {
    title: string;
    description: string;
    blocks: MarkdownNode[];
    exercises: Exercise[];
    quizzes: Quiz[];
  };
}
export interface ContentIndex {
  schema_version: 1;
  course_id: string;
  title: string;
  levels: {
    id: FileLesson["level_id"];
    title: string;
    order: number;
    chapters: { path: string; order: number }[];
  }[];
  chapters: {
    id: string;
    title: string;
    description: string;
    title_en?: string | null;
    description_en?: string | null;
    order: number;
    lessons: string[];
    prerequisites: string[];
    level_id: FileLesson["level_id"];
  }[];
  lessons: FileLesson[];
  /** The Python course (spec 061), loaded by its own loader beside SQL's. */
  python?: PythonIndex | null;
}
export interface PythonIndex {
  schema_version: 1;
  course_id: "python";
  title: string;
  title_en: string;
  description: string;
  description_en: string;
  levels: {
    id: FileLesson["level_id"];
    title: string;
    title_en: string;
    order: number;
    chapters: { path: string; order: number }[];
  }[];
  chapters: (ContentIndex["chapters"][number] & { course: string })[];
  lessons: FileLesson[];
}
