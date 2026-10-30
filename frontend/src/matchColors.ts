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

/** The row being pointed at in a join step: a row of either input, or of the result. */
export type Hover =
  | { side: "left"; rids: (number | null)[] }
  | { side: "right"; rid: number }
  | { side: "result"; rids: (number | null)[] }
  | null;

type Rids = (number | null)[];

const same = (a: Rids, b: Rids) => a.length === b.length && a.every((v, i) => v === b[i]);
const leftPart = (r: Rids) => r.slice(0, -1);
const rightPart = (r: Rids) => r[r.length - 1];

/** Which rows to emphasise while a row is hovered: that row and the rows it paired with,
 *  read from the result's source rows (so many-to-many joins stay precise). */
export function emphasis(hover: Hover, resultSources: Rids[]) {
  const none = () => false;
  if (hover === null) return { active: false, left: none, right: none, result: none };

  if (hover.side === "left") {
    const mine = resultSources.filter((r) => same(leftPart(r), hover.rids));
    return {
      active: true,
      left: (rids: Rids) => same(rids, hover.rids),
      right: (rid: number) => mine.some((r) => rightPart(r) === rid),
      result: (rids: Rids) => same(leftPart(rids), hover.rids),
    };
  }
  if (hover.side === "right") {
    const mine = resultSources.filter((r) => rightPart(r) === hover.rid);
    return {
      active: true,
      left: (rids: Rids) => mine.some((r) => same(leftPart(r), rids)),
      right: (rid: number) => rid === hover.rid,
      result: (rids: Rids) => rightPart(rids) === hover.rid,
    };
  }
  return {
    active: true,
    left: (rids: Rids) => same(rids, leftPart(hover.rids)),
    right: (rid: number) => rid === rightPart(hover.rids),
    result: (rids: Rids) => same(rids, hover.rids),
  };
}
