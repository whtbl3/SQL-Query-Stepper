import { describe, expect, it } from "vitest";
import type { Step } from "./api";
import { clauseOf } from "./clause";
import { speak } from "./lang";
import { filtersRows } from "./stepView";
import { frameState, partitionBands, windowSummary } from "./windowView";

// These tests read the Vietnamese half of t(vi, en); the app speaks English (spec 056).
speak("vi");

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
    result_columns: [2],
    partition_columns: [],
    partitions: [
      { label: "g = 'a'", rows: [0, 1] },
      { label: "g = 'b'", rows: [2, 3] },
    ],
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

describe("partitionBands", () => {
  it("alternates a band per partition and marks each partition's first row", () => {
    expect(partitionBands(step)).toEqual([
      { band: 0, first: true },
      { band: 0, first: false },
      { band: 1, first: true },
      { band: 1, first: false },
    ]);
  });
});

describe("windowSummary", () => {
  it("says rows are not grouped", () => {
    const byG: Step = {
      ...step,
      columns: ["g", "x", "SUM(x)", "COUNT(*)"],
      detail: { ...step.detail, result_columns: [2, 3], partition_columns: [0] },
    };
    expect(windowSummary(byG)).toBe(
      "4 dòng vào, 4 dòng ra: window thêm 2 cột vào mỗi dòng và không gộp dòng nào. " +
        "2 phân vùng theo g.",
    );
  });

  it("names the single partition when there is no PARTITION BY", () => {
    const whole: Step = {
      ...step,
      detail: { ...step.detail, partitions: [{ label: "all rows", rows: [0, 1, 2, 3] }] },
    };
    expect(windowSummary(whole)).toBe(
      "4 dòng vào, 4 dòng ra: window thêm 1 cột vào mỗi dòng và không gộp dòng nào. " +
        "Mọi dòng thuộc một phân vùng.",
    );
  });
});

describe("windowSummary with uses", () => {
  it("says which query outputs use each new column", () => {
    const linked: Step = {
      ...step,
      columns: ["salary", "AVG(salary)", "COUNT(*)"],
      detail: {
        ...step.detail,
        result_columns: [1, 2],
        partition_columns: [],
        partitions: [{ label: "all rows", rows: [0, 1, 2, 3] }],
        uses: [
          [
            { kind: "column", name: "dept_avg" },
            { kind: "column", name: "diff_from_avg" },
          ],
          [{ kind: "column", name: "dept_headcount" }],
        ],
      },
    };
    expect(windowSummary(linked)).toBe(
      "4 dòng vào, 4 dòng ra: window thêm 2 cột vào mỗi dòng và không gộp dòng nào. " +
        "Mọi dòng thuộc một phân vùng. " +
        "AVG(salary) được dùng bởi dept_avg và diff_from_avg; COUNT(*) được dùng bởi dept_headcount.",
    );
  });
});
