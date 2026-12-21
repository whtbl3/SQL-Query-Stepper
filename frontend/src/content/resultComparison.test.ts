import { describe, expect, it } from "vitest";
import type { Cell, ExpectedOutput, QueryResult } from "./adapters";
import { cellKey, cellText, compareResults } from "./resultComparison";

const actual = (rows: Cell[][], extra: Partial<QueryResult> = {}): QueryResult => ({
  columns: ["id"],
  rows,
  engine: "postgresql",
  truncated: false,
  ...extra,
});
const expected = (rows: Cell[][], extra: Partial<ExpectedOutput> = {}): ExpectedOutput => ({
  columns: ["id"],
  rows,
  row_count: rows.length,
  ordered: false,
  ...extra,
});

describe("displayed SQL result comparison", () => {
  it("ignores row order unless requested and counts duplicate rows separately", () => {
    const diff = compareResults(actual([[2], [1], [1]]), expected([[1], [2]]));
    expect(diff.extra).toBe(1);
    expect(diff.missing).toBe(0);
    expect(diff.actualRows).toEqual(["same", "same", "extra"]);
    expect(diff.orderMismatch).toBe(false);
  });
  it("shows both missing and extra rows without confusing NULL, empty strings and types", () => {
    const diff = compareResults(actual([[null], [""], ["1"]]), expected([[null], [""], [1]]));
    expect(diff.actualRows).toEqual(["same", "same", "extra"]);
    expect(diff.expectedRows).toEqual(["same", "same", "missing"]);
  });
  it("marks positions when the same rows occur in a required but different order", () => {
    const diff = compareResults(actual([[2], [1]]), expected([[1], [2]], { ordered: true }));
    expect(diff.orderMismatch).toBe(true);
    expect(diff.actualRows).toEqual(["position", "position"]);
    expect(diff.missing + diff.extra).toBe(0);
  });
  it("does not infer differences from a partial expected or actual result", () => {
    for (const diff of [
      compareResults(actual([[1], [2]]), expected([[1]], { row_count: 20 })),
      compareResults(actual([[1]], { truncated: true }), expected([[1], [2]])),
    ]) {
      expect(diff.complete).toBe(false);
      expect(diff.actualRows.every((row) => row === "unknown")).toBe(true);
      expect(diff.missing + diff.extra).toBe(0);
    }
  });
  it("compares headers separately and avoids misleading row matches across different column counts", () => {
    expect(
      compareResults(actual([[1]], { columns: ["renamed"] }), expected([[1]])).headers,
    ).toEqual([true]);
    const diff = compareResults(actual([[1, 2]], { columns: ["id", "extra"] }), expected([[1]]));
    expect(diff.sameWidth).toBe(false);
    expect(diff.actualRows).toEqual(["unknown"]);
  });
  it("handles two empty results without marking missing rows", () => {
    const diff = compareResults(actual([]), expected([]));
    expect(diff.complete).toBe(true);
    expect(diff.actualRows).toEqual([]);
    expect(diff.missing + diff.extra).toBe(0);
  });
});

describe("values as the grader compares them (2026-11-27)", () => {
  it("treats float noise as the same number, and shows it without the noise", () => {
    expect(cellKey(221429.35999999987)).toBe(cellKey(221429.36));
    expect(cellKey("333")).toBe(cellKey(333));
    expect(cellKey(1.23456)).not.toBe(cellKey(1.23));
    expect(cellText(221429.35999999987)).toBe("221429.36");
    expect(cellText(0.1 + 0.2)).toBe("0.3");
    expect(cellText(7)).toBe("7");
  });

  it("does not mark rows that differ only by float noise", () => {
    const actual = { columns: ["m", "loss"], rows: [["A", 221429.35999999987]], truncated: false };
    const expected = {
      columns: ["m", "loss"],
      rows: [["A", 221429.36]],
      row_count: 1,
      ordered: true,
    };
    const diff = compareResults(actual as never, expected as never);
    expect(diff.actualRows).toEqual(["same"]);
  });
});
