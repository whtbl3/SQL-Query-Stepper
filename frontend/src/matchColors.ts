/** Colours that show which rows a join paired, and which columns GROUP BY reads. */

const MATCH_HUES = 8;
const AGGREGATE_HUES = 6;

/** CSS colour of a join match group; null for rows that matched nothing. */
export function matchColor(group: number | null | undefined): string | null {
  return group === null || group === undefined ? null : `var(--match-${group % MATCH_HUES})`;
}

/** CSS colour of the j-th aggregate in a GROUP BY step. */
export function aggregateColor(j: number): string {
  return `var(--agg-${j % AGGREGATE_HUES})`;
}

export type ColumnRole =
  | { role: null }
  | { role: "key" }
  | { role: "aggregate"; aggregate: number };

/** For each member column: a grouping key, the input of an aggregate, or neither. */
export function columnRoles(
  memberColumns: string[],
  keyColumns: string[],
  aggregateColumns: string[][],
): ColumnRole[] {
  return memberColumns.map((column) => {
    if (keyColumns.includes(column)) return { role: "key" };
    const j = aggregateColumns.findIndex((cols) => cols.includes(column));
    return j >= 0 ? { role: "aggregate", aggregate: j } : { role: null };
  });
}

/** The key group being pointed at in a join step (rows DuckDB matched to each other). */
export type Hover = { group: number } | null;

/** How a row looks while a group is hovered: lit up if it belongs to it, dimmed if not. */
export function highlight(
  rowGroup: number | null,
  hover: number | null,
): "" | "highlighted" | "dimmed" {
  if (hover === null) return "";
  return rowGroup === hover ? "highlighted" : "dimmed";
}
