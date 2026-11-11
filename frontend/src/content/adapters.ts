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
  error?: { code: string; message: string };
  engine: "mock" | "postgresql";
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
  validateSubmission(input: {
    lessonId: string;
    activityId: string;
    sql?: string;
    optionIds?: string[];
    preview?: boolean;
    workspaceId?: string;
  }): Promise<GradingFeedback>;
}
/** No evaluator, SQL rewriting, or security boundary here. Fixtures only. */
export const mockRunner: SqlRunner = {
  engine: "mock",
  async execute(request) {
    if (request.signal?.aborted) throw new Error("Đã hủy mô phỏng.");
    if (request.mode === "isolated_workspace")
      return {
        engine: "mock",
        columns: [],
        rows: [],
        truncated: false,
        error: { code: "WORKSPACE_UNAVAILABLE", message: "Workspace cô lập chưa được triển khai." },
      };
    if (!request.sql.trim())
      return {
        engine: "mock",
        columns: [],
        rows: [],
        truncated: false,
        error: { code: "EMPTY_QUERY", message: "Nhập SQL trước khi chạy mô phỏng." },
      };
    return {
      engine: "mock",
      columns: ["mock_status"],
      rows: [["Dữ liệu UI mẫu; SQL chưa được thực thi."]],
      truncated: false,
    };
  },
  async resetWorkspace() {
    throw new Error("Mock không có workspace để reset.");
  },
};
export const mockGrading: GradingEngine = {
  async validateSubmission() {
    return {
      status: "unavailable",
      message: "Đã nhận bài trong phiên này. Chưa có grading backend; chưa xác định đúng/sai.",
    };
  },
};

/** Server-side grading keeps answer keys out of the public content index and bundle. */
export const serverGrading: GradingEngine = {
  async validateSubmission(input) {
    if (!input.optionIds?.length) throw new Error("Chọn đáp án trước khi gửi.");
    const response = await fetch("/api/content/quiz/grade", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "same-origin",
      body: JSON.stringify({
        lesson_id: input.lessonId,
        quiz_id: input.activityId,
        option_ids: input.optionIds,
        preview: input.preview ?? false,
      }),
    });
    const result: unknown = await response.json();
    if (!response.ok) {
      const error = result as { error?: { message?: string } };
      throw new Error(error.error?.message ?? "Không thể chấm Quiz.");
    }
    const feedback = result as GradingFeedback;
    if (!["correct", "incorrect"].includes(feedback.status) || typeof feedback.message !== "string")
      throw new Error("Phản hồi chấm Quiz không hợp lệ.");
    return feedback;
  },
};

/** Real native PostgreSQL endpoint. Credentials and table authorization stay server-side. */
export const postgresRunner: SqlRunner = {
  engine: "postgresql",
  async execute(request) {
    if (request.mode !== "read_only")
      throw new Error("Workspace ghi dữ liệu chưa được triển khai.");
    if (!request.lessonId) throw new Error("Thiếu ngữ cảnh bài học.");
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
      throw new Error("Phản hồi PostgreSQL không hợp lệ.");
    if (!response.ok && !result.error) throw new Error("Không thể chạy truy vấn PostgreSQL.");
    return result;
  },
  async resetWorkspace() {
    throw new Error("Read-only runner không có workspace để reset.");
  },
};
