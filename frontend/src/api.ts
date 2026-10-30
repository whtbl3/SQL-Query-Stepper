export type Cell = string | number | boolean | null;

export type RowStatus = "added" | "kept" | "removed" | "null_extended";

export interface Step {
  kind: string;
  label: string;
  sql: string;
  columns: string[];
  rows: Cell[][];
  row_status: RowStatus[];
}

export class ApiError extends Error {
  constructor(
    message: string,
    readonly kind: string,
  ) {
    super(message);
  }
}

async function post<T>(path: string, body: unknown): Promise<T> {
  const response = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new ApiError(data.error ?? response.statusText, data.kind ?? "http");
  }
  return data as T;
}

export function loadTable(name: string, markdown: string) {
  return post<{ name: string; columns: string[]; row_count: number }>("/api/tables", {
    name,
    markdown,
  });
}

export async function runSteps(sql: string): Promise<Step[]> {
  const data = await post<{ steps: Step[] }>("/api/steps", { sql });
  return data.steps;
}
