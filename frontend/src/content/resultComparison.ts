import type { ExpectedOutput, QueryResult } from "./adapters";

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
    const key = JSON.stringify(row);
    const bucket = buckets.get(key) ?? [];
    bucket.push(i);
    buckets.set(key, bucket);
    expectedRows[i] = "missing";
  });
  actual.rows.forEach((row, i) => {
    const match = buckets.get(JSON.stringify(row))?.pop();
    actualRows[i] = match === undefined ? "extra" : "same";
    if (match !== undefined) expectedRows[match] = "same";
  });
  const missing = expectedRows.filter((kind) => kind === "missing").length;
  const extra = actualRows.filter((kind) => kind === "extra").length;
  let orderMismatch = false;
  if (expected.ordered) {
    actual.rows.forEach((row, i) => {
      if (JSON.stringify(row) === JSON.stringify(expected.rows[i])) return;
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
