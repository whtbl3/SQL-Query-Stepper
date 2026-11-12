/** A cell value; a list comes from a correlated IN / ANY / ALL subquery (spec 010). */
export type Cell = string | number | boolean | null | Cell[];

export type RowStatus = "added" | "kept" | "removed" | "matched" | "null_extended";

/** A row that found no partner in a join and was dropped. */
export interface UnmatchedRow {
  side: "left" | "right";
  sources: { name: string; row: number }[];
  columns: string[];
  values: Cell[];
  reason: string;
}

export interface Step {
  kind: string;
  label: string;
  sql: string;
  columns: string[];
  rows: Cell[][];
  row_status: RowStatus[];
  reasons: (string | null)[];
  /** Join queries: alias of each source table, and per row its row number in each. */
  source_names: string[];
  sources: (number | null)[][];
  detail: StepDetail | null;
  /** CTE queries: the CTE this step builds; null for the main query. */
  scope?: string | null;
  highlight?: Highlight | null;
  /** What the step does, in one plain sentence (spec 028). */
  meaning?: string | null;
}

/** What the query returns, in plain words (spec 028), and each CTE's table. */
export interface QueryMeaning {
  summary: string;
  parts: { name: string; text: string }[];
  /** Spec 030: what the query is for (null: not a shape the rules know). */
  purpose?: string | null;
}

/** The table a CTE gives the rest of the query, and who reads it (null: the main query). */
/** The part of the user's SQL a step runs, reads and belongs to (spec 012): [start, end)
 *  spans in code points. */
export interface Highlight {
  main: number[][];
  reads: number[][];
  context: number[][];
}

export interface CteResult {
  name: string;
  /** A WITH, a subquery in FROM / JOIN, or a subquery inside an expression (spec 009). */
  kind: "cte" | "from" | "subquery" | "query" | "set";
  columns: string[];
  rows: number;
  /** CTEs only: how often, and by whom, they are read. */
  reads?: number;
  read_by?: (string | null)[];
  /** Expression subqueries: what the query using it gets. */
  returns?:
    | { kind: "value"; value: Cell }
    | { kind: "list"; values: Cell[]; has_null: boolean }
    | { kind: "rows"; count: number };
  notes: string[];
}

/** Where an aggregate is used: an output column of SELECT (by alias) or a clause. */
export interface AggregateUse {
  kind: "column" | "clause";
  name: string;
}

/** Kind-specific extras: joins fill the first two, WHERE the rest. */
/** Where a SELECT output comes from (spec 041): the input columns it reads, by index. */
export interface Lineage {
  reads: number[];
  kind: "same" | "renamed" | "computed" | "constant";
  /** The expression as written, alias removed; null for a column kept as it is. */
  expression: string | null;
}

export interface StepDetail {
  join_type?: string;
  unmatched?: UnmatchedRow[];
  /** Join: the joined table (shown beside the previous step) and colour groups per row. */
  right?: { columns: string[]; rows: Cell[][]; rids: number[] };
  match?: { left: (number | null)[]; right: (number | null)[]; result: (number | null)[] };
  colorable?: boolean;
  /** WHERE: top-level parts of the condition and how they combine. */
  parts?: string[];
  combinator?: "AND" | "OR" | "NOT" | null;
  /** Per row, per part: TRUE/FALSE/NULL; null when parts could not be evaluated alone. */
  part_values?: (boolean | null)[][] | null;
  results?: (boolean | null)[];
  /** False when only "kept or not" is known; removed rows were FALSE or NULL. */
  exact?: boolean;
  notes?: string[];
  /** GROUP BY: grouping keys and aggregates (the step's columns, in that order). */
  keys?: string[];
  aggregates?: string[];
  /** Per group: its member rows, by row number in the previous step. */
  members?: { row: number; values: Cell[] }[][];
  member_columns?: string[];
  /** Per group, per aggregate: how DuckDB arrived at the value. */
  calculations?: (string | null)[][];
  /** Per group, per aggregate, per member row: the value passed in (1 for COUNT(*)). */
  inputs?: Cell[][][];
  /** Per group, per aggregate: whether each member row passed FILTER (null: no FILTER). */
  passed?: ((boolean | null)[] | null)[][];
  /** SELECT / DISTINCT / ORDER BY / LIMIT: each row's number in the step before. */
  previous_rows?: (number | null)[];
  /** SELECT: `alias ← expression` per output column, null for plain columns. */
  expressions?: (string | null)[];
  /** SELECT (spec 041): the columns the step receives, and which of them each output reads. */
  columns_in?: string[];
  lineage?: Lineage[];
  /** ORDER BY: indexes of output columns that are sort keys, keys not selected, ties. */
  sort_columns?: number[];
  /** Per sort column: DESC or not, and its place among the sort keys (1 = first). */
  sort_desc?: boolean[];
  sort_rank?: number[];
  extra?: { header: string; values: Cell[] }[];
  ties?: boolean[];
  tie_groups?: number[];
  /** Window: the new columns and the source columns PARTITION BY reads (indexes), the
   *  partitions (rows by index), each row's frame (row indexes, null when frames do not
   *  apply), the frame in words, and per row one explanation per function. */
  result_columns?: number[];
  partition_columns?: number[];
  partitions?: { label: string; rows: number[] }[];
  frames?: number[][] | null;
  frame_text?: string;
  explanations?: string[][];
  functions?: string[];
  /** CTE queries: the last step of a CTE holds its table; FROM / JOIN name a CTE they read. */
  cte_result?: CteResult;
  cte_source?: string;
  /** Set operations (spec 011): the operator, the sides it reads (left first) and, per
   *  row, which side it comes from (0 left, 1 right). */
  set_op?: {
    operator: string;
    name: string;
    inputs: { name: string; rows: number }[];
    sides: number[];
    /** Per row: whether the other side has an equal row (for the diagram). */
    other?: boolean[];
  };
  /** WHERE over `x [NOT] IN (subquery)` (spec 024 diagram): the subquery's values and
   *  each row's x. */
  in_subquery?: {
    part: number;
    subquery: string;
    negated: boolean;
    values: Cell[];
    has_null: boolean;
    left: Cell[];
  };
  /** Correlated subqueries (per_row step): the subquery, what its answer is, the outer
   *  columns it reads, the outer row whose steps are shown, and how many inputs it ran for (input_count). */
  subquery?: string;
  answer_kind?: string;
  outer_refs?: string[];
  outer_columns?: string[];
  chosen?: number | null;
  input_count?: number;
  /** Recursive CTEs (iterations step, spec 021): the CTE, UNION or UNION ALL, per round
   *  its counts, each row's round. `chosen` is then the round whose steps follow. */
  cte?: string;
  union?: string;
  rounds?: { round: number; read: number; added: number; dropped: number }[];
  round_of_row?: number[];
  /** Window: per function, where the query uses it (SELECT outputs, QUALIFY). */
  uses?: AggregateUse[][];
  /** Per aggregate: where the query uses it, an output column (alias) or a clause. */
  aggregate_uses?: AggregateUse[][];
  /** Join: the columns an equi-join compares. GROUP BY: member columns the keys read. */
  key_columns?: string[];
  aggregate_columns?: string[][];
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
    // The session ended (spec 043): the app shows the sign-in screen again.
    if (response.status === 401) window.dispatchEvent(new Event(SIGNED_OUT));
    throw new ApiError(data.error ?? response.statusText, data.kind ?? "http");
  }
  return data as T;
}

/** Sent on window when the server says there is no session (spec 043). */
export const SIGNED_OUT = "stepwise:signed-out";

/** Signs in with the local account; throws ApiError ("Wrong name or password") if wrong. */
export function signIn(name: string, password: string): Promise<{ name: string }> {
  return request("POST", "/api/session", { name, password });
}

export function signOut(): Promise<unknown> {
  return request("DELETE", "/api/session");
}

/** The signed-in name, or null without a session. Never raises the signed-out event. */
export async function currentSession(): Promise<string | null> {
  const response = await fetch("/api/session");
  if (!response.ok) return null;
  const data = (await response.json()) as { name: string };
  return data.name;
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

/** A table typed in the grid (spec 033): a type per column ("auto" infers it). */
export interface GridTable {
  name: string;
  columns: { name: string; type: string }[];
  rows: (string | null)[][];
}

export async function loadGrid(table: GridTable): Promise<LoadResult[]> {
  const data = await post<{ tables: LoadResult[] }>("/api/tables/grid", table);
  return data.tables;
}

/** A model on this computer that can word the purpose naturally (spec 034). */
export interface LlmStatus {
  available: boolean;
  model: string;
  reason?: string;
}

export interface NaturalMeaning {
  /** The model's sentence, or null when it was not used. */
  text: string | null;
  model: string;
  reason?: string;
}

export async function llmStatus(): Promise<LlmStatus> {
  return request<LlmStatus>("GET", "/api/llm");
}

export type Language = "en" | "vi";

export async function naturalMeaning(sql: string, language: Language): Promise<NaturalMeaning> {
  return post<NaturalMeaning>("/api/meaning/natural", { sql, language });
}

export async function listTables(): Promise<TableInfo[]> {
  const data = await request<{ tables: TableInfo[] }>("GET", "/api/tables");
  return data.tables;
}

export async function deleteTable(name: string): Promise<void> {
  await request("DELETE", `/api/tables/${encodeURIComponent(name)}`);
}

/** A table, CTE or subquery the query reads, and the columns it uses (spec 019). */
export interface QueryTable {
  name: string;
  alias: string | null;
  kind: "table" | "cte" | "subquery";
  columns: string[];
}

export async function runQuery(
  sql: string,
  outerRows: Record<number, number> = {},
  rounds: Record<string, number> = {},
  demo = false,
  language: "vi" | "en" = "en",
  /** An exercise's dataset: the steps run on the rows it is graded on. An interview problem
   *  names its case instead, whose own sample tables the steps then run on. */
  dataset?: string | { interview: string },
): Promise<{ steps: Step[]; tables: QueryTable[]; meaning: QueryMeaning | null }> {
  const data = await post<{ steps: Step[]; tables?: QueryTable[]; meaning?: QueryMeaning | null }>(
    "/api/steps",
    {
      sql,
      outer_rows: outerRows,
      rounds,
      demo,
      language,
      ...(typeof dataset === "string" ? { dataset } : (dataset ?? {})),
    },
  );
  return { steps: data.steps, tables: data.tables ?? [], meaning: data.meaning ?? null };
}

export async function runSteps(
  sql: string,
  outerRows: Record<number, number> = {},
  rounds: Record<string, number> = {},
  demo = false,
  language: "vi" | "en" = "en",
  dataset?: string | { interview: string },
): Promise<Step[]> {
  return (await runQuery(sql, outerRows, rounds, demo, language, dataset)).steps;
}

/** Rows one result has and the other lacks (spec 040): how many, and a few of them. */
export interface RowDiff {
  count: number;
  rows: Cell[][];
}

/** A practice answer compared with the exercise's reference query, by DuckDB. */
export interface CheckResult {
  correct: boolean;
  columns: { expected: string[]; got: string[] };
  /** Null when the column counts differ, so rows could not be compared. */
  missing: RowDiff | null;
  extra: RowDiff | null;
  /** Null unless the exercise asks for an order. */
  order_ok: boolean | null;
  expected_rows: number;
  got_rows: number;
}

export async function checkAnswer(
  sql: string,
  reference: string,
  ordered: boolean,
  /** The column names the exercise asks for; leave out to check every name. */
  names?: string[],
): Promise<CheckResult> {
  return post<CheckResult>("/api/check", { sql, reference, ordered, names: names ?? null });
}
