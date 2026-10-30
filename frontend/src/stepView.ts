import type { TruthColumn } from "./DataTable";
import type { Cell, Step } from "./api";

/** Rows a step holds after it runs: everything except rows it removed (WHERE). */
export function keptCount(step: Step): number {
  return step.row_status.filter((s) => s !== "removed").length;
}

/** Indexes of the rows to show; removed rows are left out when hiding them. */
export function visibleRows(step: Step, hideRemoved: boolean): number[] {
  return step.rows.flatMap((_, i) => (hideRemoved && step.row_status[i] === "removed" ? [] : [i]));
}

/** WHERE, HAVING, QUALIFY, DISTINCT and LIMIT keep some rows and strike the others through. */
export function filtersRows(step: Step): boolean {
  return ["where", "having", "qualify", "distinct", "limit"].includes(step.kind);
}

/** Extra columns for the last steps: where each row came from, and for ORDER BY its
 *  previous position, ties, and sort keys that are not selected. */
export function tailColumns(step: Step): { header: string; values: Cell[] }[] {
  const d = step.detail;
  const from = (d?.previous_rows ?? []).map((k) => (k === null ? null : `#${k}`));
  if (step.kind === "select" && d?.previous_rows) return [{ header: "from", values: from }];
  if (step.kind === "order" && d?.previous_rows) {
    const was = from.map((k, i) => (k !== null && d.ties?.[i] ? `${k} · tie` : k));
    return [
      { header: "was", values: was },
      ...(d.extra ?? []).map((e) => ({
        header: `${e.header} (sort key, not selected)`,
        values: e.values,
      })),
    ];
  }
  return [];
}

/** SELECT: the expression under each computed column's header (`← price * 2`). */
export function headerNotes(step: Step): (string | null)[] | undefined {
  const expressions = step.detail?.expressions;
  if (step.kind !== "select" || !expressions) return undefined;
  return expressions.map((e) => (e === null ? null : e.slice(e.indexOf("←"))));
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

export interface ScopeGroup {
  /** The CTE these steps build; null for the main query. */
  scope: string | null;
  start: number;
  end: number;
  /** CTEs read by FROM / JOIN steps of this group. */
  reads: string[];
}

/** Consecutive steps that build the same CTE (or the main query), in pipeline order. */
export function scopeGroups(steps: Step[]): ScopeGroup[] {
  const groups: ScopeGroup[] = [];
  steps.forEach((step, i) => {
    const scope = step.scope ?? null;
    let group = groups[groups.length - 1];
    if (!group || group.scope !== scope) {
      group = { scope, start: i, end: i, reads: [] };
      groups.push(group);
    }
    group.end = i + 1;
    const source = step.detail?.cte_source;
    if (source && !group.reads.includes(source)) group.reads.push(source);
  });
  return groups;
}

/** Index of the step whose rows are the CTE `name`'s table: the last such step before
 *  `before` (a later WITH of the same name inside another CTE does not count). */
export function cteResultStep(steps: Step[], name: string, before: number): number | null {
  for (let i = Math.min(before, steps.length) - 1; i >= 0; i--) {
    if (steps[i].detail?.cte_result?.name === name) return i;
  }
  return null;
}
