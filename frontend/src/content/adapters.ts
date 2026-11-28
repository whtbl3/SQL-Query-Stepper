import { type Earned, announceEarned } from "../learn/rewards";
import { contentLang } from "./lang";

export type ExecutionStatus = "idle" | "running" | "success" | "error";
export type Cell = string | number | boolean | null;
export interface QueryRequest {
  sql: string;
  datasetId: string;
  allowedTables: string[];
  mode: "read_only" | "isolated_workspace";
  workspaceId?: string;
  signal?: AbortSignal;
  lessonId?: string;
  exerciseId?: string;
}
export interface QueryResult {
  columns: string[];
  rows: Cell[][];
  truncated: boolean;
  error?: QueryError;
  engine: "mock" | "postgresql" | "duckdb";
}
/** `kind` says whose fault it is: "sql" the learner's query, "unsupported" valid SQL this
 *  learning runner does not allow, "system" the parser, the database or the connection. */
export interface QueryError {
  code: string;
  message: string;
  kind?: "sql" | "unsupported" | "system";
  hint?: string;
  detail?: string;
}
export interface ExpectedOutput {
  columns: string[];
  rows: Cell[][];
  row_count: number;
  ordered: boolean;
}
export interface Solution {
  sql: string;
  explanation?: {
    summary: string | null;
    steps: { clause: string; text: string }[];
    output?: string;
  };
}
export interface GradingFeedback {
  status: "correct" | "incorrect" | "unavailable";
  message: string;
}
export interface SqlRunner {
  readonly engine: "mock" | "postgresql";
  execute(request: QueryRequest): Promise<QueryResult>;
  resetWorkspace(workspaceId: string): Promise<void>;
}
export interface GradingEngine {
  /** The Expected Output a coding exercise is graded against; never the reference SQL. */
  expectedOutput?(lessonId: string, exerciseId: string): Promise<ExpectedOutput | null>;
  /** The reference SQL and its explanation, fetched only when the learner asks for them. */
  solution?(lessonId: string, exerciseId: string): Promise<Solution>;
  validateSubmission(input: {
    lessonId: string;
    activityId: string;
    sql?: string;
    optionIds?: string[];
    /** matching: each left item's right item. */
    matches?: Record<string, string>;
    preview?: boolean;
    workspaceId?: string;
  }): Promise<GradingFeedback>;
}
/** No evaluator, SQL rewriting, or security boundary here. Fixtures only. */
export const mockRunner: SqlRunner = {
  engine: "mock",
  async execute(request) {
    if (request.signal?.aborted) throw new Error("Preview cancelled.");
    if (request.mode === "isolated_workspace")
      return {
        engine: "mock",
        columns: [],
        rows: [],
        truncated: false,
        error: {
          code: "WORKSPACE_UNAVAILABLE",
          message: "The isolated workspace is not built yet.",
        },
      };
    if (!request.sql.trim())
      return {
        engine: "mock",
        columns: [],
        rows: [],
        truncated: false,
        error: {
          code: "EMPTY_QUERY",
          message: "Enter SQL before running the preview.",
        },
      };
    return {
      engine: "mock",
      columns: ["mock_status"],
      rows: [["Sample UI data; the SQL was not run."]],
      truncated: false,
    };
  },
  async resetWorkspace() {
    throw new Error("The mock has no workspace to reset.");
  },
};
export const mockGrading: GradingEngine = {
  async validateSubmission() {
    return {
      status: "unavailable",
      message:
        "Received in this session. There is no grading backend, so it is not marked right or wrong.",
    };
  },
};

/** Server-side grading keeps answer keys out of the public content index and bundle. */
export const serverGrading: GradingEngine = {
  async solution(lessonId, exerciseId) {
    const response = await fetch("/api/content/exercise/solution", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "same-origin",
      body: JSON.stringify({ lesson_id: lessonId, exercise_id: exerciseId }),
    });
    const result = (await response.json()) as Partial<Solution> & { error?: { message?: string } };
    if (!response.ok || typeof result.sql !== "string")
      throw new Error(result.error?.message ?? "Could not load the answer.");
    return { sql: result.sql, explanation: result.explanation };
  },
  async expectedOutput(lessonId, exerciseId) {
    try {
      const response = await fetch("/api/content/exercise/expected", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "same-origin",
        body: JSON.stringify({ lesson_id: lessonId, exercise_id: exerciseId }),
      });
      if (!response.ok) return null;
      const result = (await response.json()) as ExpectedOutput;
      return Array.isArray(result.columns) && Array.isArray(result.rows) ? result : null;
    } catch {
      return null; // no expected output to show is not an error the learner can fix
    }
  },
  async validateSubmission(input) {
    if (input.sql !== undefined) {
      const response = await fetch("/api/content/exercise/grade", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "same-origin",
        body: JSON.stringify({
          lesson_id: input.lessonId,
          exercise_id: input.activityId,
          sql: input.sql,
          preview: input.preview ?? false,
        }),
      });
      const result: unknown = await response.json();
      if (!response.ok) {
        const error = result as { error?: { message?: string } };
        throw new Error(error.error?.message ?? "Could not grade the exercise.");
      }
      const feedback = result as GradingFeedback & { earned?: Earned };
      if (
        !["correct", "incorrect"].includes(feedback.status) ||
        typeof feedback.message !== "string"
      )
        throw new Error("The grading response is not valid.");
      // Spec 065: a first correct exercise earns chalk; the toast says so.
      announceEarned(feedback.earned);
      return feedback;
    }
    if (!input.optionIds?.length && !input.matches)
      throw new Error("Pick an answer before submitting.");
    const response = await fetch("/api/content/quiz/grade", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "same-origin",
      body: JSON.stringify({
        lesson_id: input.lessonId,
        quiz_id: input.activityId,
        ...(input.matches ? { matches: input.matches } : { option_ids: input.optionIds }),
        preview: input.preview ?? false,
        // The explanation comes in the language the lesson is read in (spec 060).
        lang: contentLang(),
      }),
    });
    const result: unknown = await response.json();
    if (!response.ok) {
      const error = result as { error?: { message?: string } };
      throw new Error(error.error?.message ?? "Could not grade the quiz.");
    }
    const feedback = result as GradingFeedback;
    if (!["correct", "incorrect"].includes(feedback.status) || typeof feedback.message !== "string")
      throw new Error("The quiz grading response is not valid.");
    return feedback;
  },
};

/** Real native PostgreSQL endpoint. Credentials and table authorization stay server-side. */
export const postgresRunner: SqlRunner = {
  engine: "postgresql",
  async execute(request) {
    if (request.mode !== "read_only") throw new Error("The writable workspace is not built yet.");
    if (!request.lessonId) throw new Error("The lesson context is missing.");
    const response = await fetch("/api/sql/execute", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "same-origin",
      signal: request.signal,
      body: JSON.stringify({
        sql: request.sql,
        dataset_id: request.datasetId,
        lesson_id: request.lessonId,
        exercise_id: request.exerciseId ?? null,
      }),
    });
    const result: QueryResult = await response.json();
    if (
      result.engine !== "postgresql" ||
      !Array.isArray(result.columns) ||
      !Array.isArray(result.rows)
    )
      throw new Error("The PostgreSQL response is not valid.");
    if (!response.ok && !result.error) throw new Error("Could not run the PostgreSQL query.");
    return result;
  },
  async resetWorkspace() {
    throw new Error("The read-only runner has no workspace to reset.");
  },
};

/** One of a Python submission's cases (spec 061): the public example in full; a hidden case
 *  only passed or not, and how it failed, never its input or expected output. */
export interface PythonCaseReport {
  public: boolean;
  passed: boolean;
  reason?: string;
  stdin?: string;
  expected?: string;
  stdout?: string;
  stderr?: string;
}
export interface PythonGrade extends GradingFeedback {
  cases: PythonCaseReport[];
}

export interface PythonSolution {
  code: string;
  explanation: string;
}

/** Fetches the private reference program only when the learner opens the answer. */
export async function getPythonSolution(input: {
  lessonId: string;
  exerciseId: string;
  lang: "vi" | "en";
}): Promise<PythonSolution> {
  const response = await fetch("/api/python/solution", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "same-origin",
    body: JSON.stringify({
      lesson_id: input.lessonId,
      exercise_id: input.exerciseId,
      lang: input.lang,
    }),
  });
  const result: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const error = result as { error?: { message?: string } } | null;
    throw new Error(error?.error?.message ?? "Could not load the answer.");
  }
  const answer = result as PythonSolution;
  if (typeof answer?.code !== "string" || typeof answer.explanation !== "string")
    throw new Error("The answer response is not valid.");
  return answer;
}

/** Grades a Python program on the server, in its sandbox, on the exercise's private cases. */
export async function gradePython(input: {
  lessonId: string;
  exerciseId: string;
  code: string;
}): Promise<PythonGrade> {
  const response = await fetch("/api/python/grade", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    credentials: "same-origin",
    body: JSON.stringify({
      lesson_id: input.lessonId,
      exercise_id: input.exerciseId,
      code: input.code,
      lang: contentLang(),
    }),
  });
  const result: unknown = await response.json().catch(() => null);
  if (!response.ok) {
    const error = result as { error?: { message?: string } } | null;
    throw new Error(error?.error?.message ?? "Could not grade the program.");
  }
  const grade = result as PythonGrade & { earned?: Earned };
  if (
    !["correct", "incorrect", "unavailable"].includes(grade?.status) ||
    typeof grade.message !== "string" ||
    !Array.isArray(grade.cases)
  )
    throw new Error("The grading response is not valid.");
  announceEarned(grade.earned);
  return grade;
}
