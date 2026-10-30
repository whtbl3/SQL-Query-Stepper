import type { Cell } from "./api";

/** Text shown in a table cell; SQL NULL is spelled out so it is never confused with "". */
export function formatCell(value: Cell): string {
  if (value === null) return "NULL";
  if (typeof value === "boolean") return value ? "TRUE" : "FALSE";
  return String(value);
}
