/** Tables typed in a grid (spec 033): the types a column can have, the same inference as
 *  the server (engine.py) so "Auto" shows what the column will become, and the checks the
 *  grid shows before the server sees the table. */

export type ColumnType = "auto" | "integer" | "decimal" | "text" | "date" | "timestamp" | "boolean";

export const TYPE_NAMES: Record<Exclude<ColumnType, "auto">, string> = {
  integer: "Integer",
  decimal: "Decimal",
  text: "Text",
  date: "Date",
  timestamp: "Timestamp",
  boolean: "True/False",
};

const INTEGER = /^-?\d+$/;
const DECIMAL = /^-?(\d+\.?\d*|\.\d+)([eE][-+]?\d+)?$/;
const DATE = /^\d{4}-\d{2}-\d{2}$/;
const TIMESTAMP = /^\d{4}-\d{2}-\d{2}([ T]\d{2}:\d{2}(:\d{2}(\.\d{1,6})?)?(Z|[+-]\d{2}:?\d{2})?)?$/;

function realDate(v: string): boolean {
  const [y, m, d] = v.slice(0, 10).split("-").map(Number);
  const date = new Date(Date.UTC(y, m - 1, d));
  return date.getUTCFullYear() === y && date.getUTCMonth() === m - 1 && date.getUTCDate() === d;
}

const FITS: Record<Exclude<ColumnType, "auto" | "text">, (v: string) => boolean> = {
  integer: (v) => INTEGER.test(v),
  decimal: (v) => DECIMAL.test(v),
  boolean: (v) => ["true", "false"].includes(v.toLowerCase()),
  date: (v) => DATE.test(v) && realDate(v),
  timestamp: (v) => TIMESTAMP.test(v) && realDate(v),
};

const WHAT: Record<Exclude<ColumnType, "auto" | "text">, string> = {
  integer: "an integer",
  decimal: "a decimal number",
  boolean: "true or false",
  date: "a date (YYYY-MM-DD)",
  timestamp: "a timestamp (YYYY-MM-DD HH:MM)",
};

/** The type "Auto" gives a column: the first that fits every value, in the server's order. */
export function inferType(values: (string | null)[]): Exclude<ColumnType, "auto"> {
  const present = values.filter((v): v is string => v !== null);
  if (present.length === 0) return "text";
  for (const type of ["integer", "decimal", "boolean", "date", "timestamp"] as const) {
    if (present.every(FITS[type])) return type;
  }
  return "text";
}

/** What a typed cell holds: empty is NULL, '' an empty text, else the text trimmed. */
export function cellValue(raw: string): string | null {
  const v = raw.trim();
  if (v === "") return null;
  if (v === "''") return "";
  return v;
}

/** Why a cell does not fit its column's chosen type; null when it does (or is NULL). */
export function cellProblem(raw: string, type: ColumnType): string | null {
  const v = cellValue(raw);
  if (v === null || type === "auto" || type === "text") return null;
  return FITS[type](v) ? null : `'${v}' is not ${WHAT[type]}`;
}

export interface Grid {
  name: string;
  columns: { name: string; type: ColumnType }[];
  rows: string[][];
}

const IDENTIFIER = /^[A-Za-z_][A-Za-z0-9_]*$/;

function nameProblem(name: string, what: string): string | null {
  const n = name.trim();
  if (n === "") return `Name this ${what}.`;
  if (!IDENTIFIER.test(n)) return "Use letters, digits and _; start with a letter or _.";
  if (n.toLowerCase() === "__rid") return "This name is reserved.";
  return null;
}

/** Everything to fix before the table can be added: its name, column names, cells (by
 *  "row:column"). */
export function gridProblems(grid: Grid): {
  table: string | null;
  columns: (string | null)[];
  cells: Map<string, string>;
} {
  const seen = grid.columns.map((c) => c.name.trim().toLowerCase());
  const columns = grid.columns.map(
    (c, i) =>
      nameProblem(c.name, "column") ??
      (seen.indexOf(seen[i]) !== i ? "Column names must be different." : null),
  );
  const cells = new Map<string, string>();
  grid.rows.forEach((row, r) => {
    row.forEach((raw, c) => {
      const problem = cellProblem(raw, grid.columns[c]?.type ?? "auto");
      if (problem) cells.set(`${r}:${c}`, problem);
    });
  });
  return { table: nameProblem(grid.name, "table"), columns, cells };
}

/** Cells copied from a spreadsheet (tab between cells, a line per row). */
export function splitPaste(text: string): string[][] {
  const lines = text.replace(/\r\n?/g, "\n").replace(/\n$/, "").split("\n");
  return lines.map((line) => line.split("\t"));
}

/** The payload the server takes: rows without the empty ones at the end. */
export function gridPayload(grid: Grid) {
  const rows = grid.rows.filter((row) => row.some((cell) => cell.trim() !== ""));
  return {
    name: grid.name.trim(),
    columns: grid.columns.map((c) => ({ name: c.name.trim(), type: c.type })),
    rows: rows.map((row) => row.map(cellValue)),
  };
}
