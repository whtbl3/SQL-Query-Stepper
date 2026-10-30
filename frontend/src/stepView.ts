import type { TruthColumn } from "./DataTable";
import type { Step } from "./api";

/** Rows a step holds after it runs: everything except rows it removed (WHERE). */
export function keptCount(step: Step): number {
  return step.row_status.filter((s) => s !== "removed").length;
}

/** Indexes of the rows to show; removed rows are left out when hiding them. */
export function visibleRows(step: Step, hideRemoved: boolean): number[] {
  return step.rows.flatMap((_, i) => (hideRemoved && step.row_status[i] === "removed" ? [] : [i]));
}

/** WHERE and HAVING keep some rows and strike the others through. */
export function filtersRows(step: Step): boolean {
  return step.kind === "where" || step.kind === "having";
}

/** WHERE/HAVING: one TRUE/FALSE/NULL column per top-level part (if compound), then the result. */
export function truthColumns(step: Step): TruthColumn[] {
  const d = step.detail;
  if (!filtersRows(step) || !d?.results) return [];
  if (d.exact === false) {
    return [{ header: "result", values: d.results.map((v) => (v === true ? true : "unknown")) }];
  }
  const result = { header: "result", values: d.results };
  const parts = d.parts ?? [];
  if (!d.part_values || (parts.length < 2 && d.combinator !== "NOT")) return [result];
  const values = d.part_values;
  return [...parts.map((header, i) => ({ header, values: values.map((row) => row[i]) })), result];
}

/** A calculation shown under its value; the column header already names the aggregate. */
export function calculationNote(column: string, calculation: string | null): string | null {
  if (calculation === null) return null;
  return calculation.startsWith(`${column} `) ? calculation.slice(column.length + 1) : calculation;
}
