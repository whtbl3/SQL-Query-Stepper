import type { ExpectedOutput, QueryResult } from "./adapters";

type Cell = QueryResult["rows"][number][number];

/** A cell as the server compares it (interview_engines.value_key, 2026-11-27): numbers to six
 *  decimal places, digits as text equal to the number, a midnight timestamp equal to its
 *  date. 221429.35999999987 and 221429.36 are one value here, as they are when graded. */
export function cellKey(value: Cell): string {
  if (value === null || value === undefined) return "\u0000null";
  if (typeof value === "boolean") return String(Number(value));
  if (typeof value === "number" || (typeof value === "string" && /^-?\d+(\.\d+)?$/.test(value))) {
    const number = Number(value);
    return Number.isFinite(number) ? String(Number(number.toFixed(6)) + 0) : String(value);
  }
  if (typeof value === "string" && /^\d{4}-\d\d-\d\d[ T]00:00(:00)?$/.test(value))
    return value.slice(0, 10);
  return String(value);
}

/** A cell as shown: a float's binary noise (0.1 + 0.2 = 0.30000000000000004) is cut at 15
 *  significant digits, which every double holds exactly; other values print as they are. */
export function cellText(value: Cell): string {
  if (typeof value === "number" && Number.isFinite(value) && !Number.isInteger(value))
    return String(Number(value.toPrecision(15)));
  return String(value);
}

/** A row as the displayed comparison keys it: types kept apart (`"1"` is not `1`, as lessons
 *  grade), but a float compared to six decimal places, so binary noise is not a difference. */
const rowKey = (row: Cell[]) =>
  JSON.stringify(
    row.map((v) => (typeof v === "number" && Number.isFinite(v) ? Number(v.toFixed(6)) + 0 : v)),
  );

export type RowDifference = "same" | "extra" | "missing" | "position" | "unknown";

/** Compare displayed snapshots, never replace the server's grading. Duplicate rows
 * count separately; a truncated preview cannot establish missing or extra rows. */
export function compareResults(actual: QueryResult, expected: ExpectedOutput) {
  const complete = !actual.truncated && expected.rows.length === expected.row_count;
  const sameWidth = actual.columns.length === expected.columns.length;
  const headers = actual.columns.map(
    (name, i) => name.toLowerCase() !== expected.columns[i]?.toLowerCase(),
  );
  const actualRows: RowDifference[] = actual.rows.map(() => "unknown");
  const expectedRows: RowDifference[] = expected.rows.map(() => "unknown");
  if (!complete || !sameWidth)
    return {
      complete,
      sameWidth,
      headers,
      actualRows,
      expectedRows,
      missing: 0,
      extra: 0,
      orderMismatch: false,
    };

  const buckets = new Map<string, number[]>();
  expected.rows.forEach((row, i) => {
    const key = rowKey(row);
    const bucket = buckets.get(key) ?? [];
    bucket.push(i);
    buckets.set(key, bucket);
    expectedRows[i] = "missing";
  });
  actual.rows.forEach((row, i) => {
    const match = buckets.get(rowKey(row))?.pop();
    actualRows[i] = match === undefined ? "extra" : "same";
    if (match !== undefined) expectedRows[match] = "same";
  });
  const missing = expectedRows.filter((kind) => kind === "missing").length;
  const extra = actualRows.filter((kind) => kind === "extra").length;
  let orderMismatch = false;
  if (expected.ordered) {
    actual.rows.forEach((row, i) => {
      if (expected.rows[i] && rowKey(row) === rowKey(expected.rows[i])) return;
      orderMismatch = true;
      if (actualRows[i] === "same") actualRows[i] = "position";
      if (expectedRows[i] === "same") expectedRows[i] = "position";
    });
  }
  return {
    complete,
    sameWidth,
    headers,
    actualRows,
    expectedRows,
    missing,
    extra,
    orderMismatch,
  };
}
