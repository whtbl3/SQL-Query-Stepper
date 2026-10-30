import { describe, expect, it } from "vitest";
import type { Step } from "./api";
import { keptCount, visibleRows } from "./stepView";

const where: Step = {
  kind: "where",
  label: "WHERE x > 1",
  sql: "",
  columns: ["x"],
  rows: [[1], [2], [null]],
  row_status: ["removed", "kept", "removed"],
  reasons: ["1 > 1 is FALSE", "2 > 1 is TRUE", "x is NULL, so …"],
  source_names: [],
  sources: [],
  detail: {
    parts: ["x > 1"],
    combinator: null,
    part_values: [[false], [true], [null]],
    results: [false, true, null],
    exact: true,
    notes: [],
  },
};

describe("keptCount", () => {
  it("counts rows that were not removed", () => {
    expect(keptCount(where)).toBe(1);
    expect(keptCount({ ...where, row_status: ["added", "added", "added"] })).toBe(3);
  });
});

describe("visibleRows", () => {
  it("returns every row when not hiding", () => {
    expect(visibleRows(where, false)).toEqual([0, 1, 2]);
  });

  it("drops removed rows when hiding", () => {
    expect(visibleRows(where, true)).toEqual([1]);
  });
});
