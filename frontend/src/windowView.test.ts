import { describe, expect, it } from "vitest";
import type { Step } from "./api";
import { clauseOf } from "./clause";
import { filtersRows } from "./stepView";
import { frameState } from "./windowView";

const step: Step = {
  kind: "window",
  label: "SUM(x) OVER (PARTITION BY g ORDER BY x)",
  sql: "",
  columns: ["id", "x", "SUM(x)"],
  rows: [
    [4, 5, 5],
    [1, 10, 15],
    [2, 20, 55],
    [3, 20, 55],
  ],
  row_status: ["kept", "kept", "kept", "kept"],
  reasons: ["a", "b", "c", "d"],
  source_names: [],
  sources: [],
  detail: {
    result_column: 2,
    partitions: [{ label: "g = 'a'", rows: [0, 1, 2, 3] }],
    frames: [[0], [0, 1], [0, 1, 2, 3], [0, 1, 2, 3]],
    frame_text: "from the start of the partition to this row, plus the rows tied with it",
    ties: [false, false, true, true],
  },
};

describe("frameState", () => {
  it("highlights nothing until a row is pointed at or pinned", () => {
    expect(frameState(step, null, null)).toEqual(["", "", "", ""]);
  });

  it("marks the chosen row and the rest of its frame", () => {
    expect(frameState(step, 1, null)).toEqual(["in-frame", "current", "", ""]);
  });

  it("prefers the hovered row over the pinned one", () => {
    expect(frameState(step, 0, 2)).toEqual(["in-frame", "in-frame", "current", "in-frame"]);
  });

  it("marks only the chosen row when frames do not apply", () => {
    const ranking = { ...step, detail: { ...step.detail, frames: null } };
    expect(frameState(ranking, 2, null)).toEqual(["", "", "current", ""]);
  });
});

describe("QUALIFY", () => {
  it("filters rows like WHERE and has its own keyword", () => {
    expect(filtersRows({ ...step, kind: "qualify" })).toBe(true);
    expect(clauseOf("qualify").keyword).toBe("QUALIFY");
  });
});
