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

export interface TableInfo {
  name: string;
  columns: string[];
  types: string[];
  rows: Cell[][];
}

export interface LoadResult {
  name: string;
  replaced: boolean;
  row_count: number;
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const response = await fetch(path, {
    method,
    headers: body === undefined ? undefined : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new ApiError(data.error ?? response.statusText, data.kind ?? "http");
  }
  return data as T;
}

const post = <T>(path: string, body: unknown) => request<T>("POST", path, body);

export async function loadMarkdown(markdown: string, defaultName: string): Promise<LoadResult[]> {
  const data = await post<{ tables: LoadResult[] }>("/api/tables", {
    markdown,
    default_name: defaultName,
  });
  return data.tables;
}

export async function loadCsv(name: string, csv: string): Promise<LoadResult[]> {
  const data = await post<{ tables: LoadResult[] }>("/api/tables/csv", { name, csv });
  return data.tables;
}

export async function listTables(): Promise<TableInfo[]> {
  const data = await request<{ tables: TableInfo[] }>("GET", "/api/tables");
  return data.tables;
}

export async function deleteTable(name: string): Promise<void> {
  await request("DELETE", `/api/tables/${encodeURIComponent(name)}`);
}

export async function runSteps(sql: string): Promise<Step[]> {
  const data = await post<{ steps: Step[] }>("/api/steps", { sql });
  return data.steps;
}
