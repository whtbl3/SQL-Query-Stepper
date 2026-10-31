import type { Cell } from "./api";

/** Text shown in a table cell; SQL NULL is spelled out so it is never confused with "". */
export function formatCell(value: Cell): string {
  if (value === null) return "NULL";
  if (typeof value === "boolean") return value ? "TRUE" : "FALSE";
  if (Array.isArray(value)) return `[${value.map(formatCell).join(", ")}]`;
  // Timestamps arrive as ISO text ("2026-10-01T08:30:00"); show them as they were written.
  if (typeof value === "string" && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}/.test(value)) {
    return value.replace("T", " ");
  }
  return String(value);
}

const NUMERIC_TYPE =
  /^(TINYINT|SMALLINT|INTEGER|BIGINT|HUGEINT|U\w*INT|FLOAT|REAL|DOUBLE|DECIMAL|NUMERIC)/i;

/** Whether a column holds numbers, so its header and cells align right. */
export function isNumericColumn(rows: Cell[][], index: number, type?: string): boolean {
  if (type) return NUMERIC_TYPE.test(type);
  const values = rows.map((r) => r[index]).filter((v) => v !== null);
  return values.length > 0 && values.every((v) => typeof v === "number");
}

export type ColumnKind = "number" | "text" | "date" | "time" | "bool" | "list";

/** What a column holds, for the icon in its header (spec 023): from its DuckDB type when
 *  known, otherwise from its values. */
export function columnKind(rows: Cell[][], index: number, type?: string): ColumnKind {
  if (type) {
    if (NUMERIC_TYPE.test(type)) return "number";
    if (/^(TIMESTAMP|TIME)/i.test(type)) return "time";
    if (/^DATE/i.test(type)) return "date";
    if (/^BOOL/i.test(type)) return "bool";
    if (/\[\]$|^LIST/i.test(type)) return "list";
    return "text";
  }
  const values = rows.map((r) => r[index]).filter((v) => v !== null);
  if (values.length === 0) return "text";
  if (values.every((v) => typeof v === "number")) return "number";
  if (values.every((v) => typeof v === "boolean")) return "bool";
  if (values.every((v) => Array.isArray(v))) return "list";
  const strings = values.every((v) => typeof v === "string");
  // A time of day, alone or after a date ("2024-01-05 10:30:00", "2024-01-05T10:30").
  const time = /^(\d{4}-\d{2}-\d{2}[ T])?\d{2}:\d{2}/;
  if (strings && values.every((v) => time.test(v as string))) return "time";
  if (strings && values.every((v) => /^\d{4}-\d{2}-\d{2}$/.test(v as string))) return "date";
  return "text";
}
