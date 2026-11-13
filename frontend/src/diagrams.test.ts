import { describe, expect, it } from "vitest";
import type { RowStatus, Step } from "./api";
import { diagramFor, inVenn } from "./diagrams";
import { speak } from "./lang";

// These tests read the Vietnamese half of t(vi, en); the app speaks English (spec 056).
speak("vi");

const base = (kind: string, extra: Partial<Step>): Step => ({
  kind,
  label: kind.toUpperCase(),
  sql: "",
  columns: ["a"],
  rows: [],
  row_status: [],
  reasons: [],
  source_names: [],
  sources: [],
  detail: null,
  ...extra,
});

describe("join Venn", () => {
  // customers c (1, 2, 3) LEFT JOIN orders o: c#1 matches o#1 and o#2; c#3 and o#3 do not.
  const join = base("join", {
    rows: [[1], [1], [2], [3]],
    row_status: ["matched", "matched", "matched", "null_extended"] as RowStatus[],
    source_names: ["c", "o"],
    sources: [
      [1, 1],
      [1, 2],
      [2, 4],
      [3, null],
    ],
    detail: {
      join_type: "LEFT JOIN",
      match: { left: [0, 1, null], right: [0, 0, null, 1], result: [0, 0, 1, null] },
      right: { columns: ["id"], rows: [[1], [2], [3], [4]], rids: [1, 2, 3, 4] },
    },
  });

  it("puts matched pairs in the middle and rows without a match on their side", () => {
    const d = diagramFor(join);
    if (d?.kind !== "venn") throw new Error("not a venn");
    const [left, both, right] = d.regions;
    expect(both.chips.map((c) => c.label)).toEqual(["c#1+o#1", "c#1+o#2", "c#2+o#4"]);
    expect(left.chips.map((c) => c.label)).toEqual(["c#3"]);
    expect(right.chips.map((c) => c.label)).toEqual(["o#3"]);
    expect([left.kept, both.kept, right.kept]).toEqual([true, true, false]);
    // LEFT JOIN keeps c#3 padded: it filters to that result row.
    expect(left.rows).toEqual([3]);
    expect(both.rows).toEqual([0, 1, 2]);
  });
});

describe("sieve", () => {
  it("sorts rows into TRUE, FALSE and NULL", () => {
    const where = base("where", {
      rows: [[1], [2], [null]],
      row_status: ["kept", "removed", "removed"] as RowStatus[],
      reasons: ["", "", ""],
      detail: { results: [true, false, null] },
    });
    const d = diagramFor(where);
    expect(d?.regions.map((r) => [r.label, r.rows])).toEqual([
      ["TRUE", [0]],
      ["FALSE", [1]],
      ["NULL", [2]],
    ]);
    expect(d?.caption).toBe("3 dòng: 1 TRUE, 1 FALSE, 1 NULL. Chỉ TRUE được đi tiếp.");
  });
});

describe("baskets and lanes", () => {
  it("makes a basket per group with its member rows", () => {
    const group = base("group", {
      rows: [["Hanoi", 2]],
      detail: {
        keys: ["city"],
        members: [
          [
            { row: 1, values: ["Hanoi"] },
            { row: 3, values: ["Hanoi"] },
          ],
        ],
        calculations: [[null, "COUNT(*) = 2 rows"]],
      },
    });
    const d = diagramFor(group);
    expect(d?.regions[0]).toMatchObject({ label: "Hanoi", note: "COUNT(*) = 2 rows", rows: [0] });
    expect(d?.regions[0].chips.map((c) => c.label)).toEqual(["#1", "#3"]);
  });

  it("makes a lane per partition with each row's new value", () => {
    const window = base("window", {
      columns: ["name", "rank"],
      rows: [
        ["An", 1],
        ["Binh", 2],
        ["Chi", 1],
      ],
      detail: {
        result_columns: [1],
        partitions: [
          { label: "dept = 'a'", rows: [0, 1] },
          { label: "dept = 'b'", rows: [2] },
        ],
      },
    });
    expect(diagramFor(window)?.regions.map((r) => r.chips.map((c) => c.label))).toEqual([
      ["1", "2"],
      ["1"],
    ]);
  });
});

describe("set operation and IN Venns", () => {
  it("places rows by whether the other side has them", () => {
    const setop = base("setop", {
      rows: [[1], [2], [1], [3]],
      row_status: ["kept", "removed", "removed", "removed"] as RowStatus[],
      detail: {
        set_op: {
          operator: "INTERSECT",
          name: "",
          inputs: [
            { name: "query 1", rows: 2 },
            { name: "query 2", rows: 2 },
          ],
          sides: [0, 0, 1, 1],
          other: [true, false, true, false],
        },
      },
    });
    const d = diagramFor(setop);
    if (d?.kind !== "venn") throw new Error("not a venn");
    expect(d.regions.map((r) => r.rows)).toEqual([[1], [0, 2], [3]]);
    expect(d.regions.map((r) => r.kept)).toEqual([false, true, false]);
  });

  it("shows why NOT IN keeps nothing when the subquery has a NULL", () => {
    const where = base("where", {
      rows: [[1], [4]],
      row_status: ["removed", "removed"] as RowStatus[],
      reasons: ["", ""],
      detail: {
        results: [false, null],
        in_subquery: {
          part: 0,
          subquery: "subquery 1",
          negated: true,
          values: [1, 2, null],
          has_null: true,
          left: [1, 4],
        },
      },
    });
    const d = inVenn(where);
    if (d?.kind !== "venn") throw new Error("not a venn");
    expect(d.regions[1].rows).toEqual([0]);
    expect(d.regions[0].rows).toEqual([1]);
    expect(d.regions[2].chips.map((c) => c.label)).toEqual(["2", "NULL"]);
    expect(d.caption).toContain("có NULL");
  });
});

describe("condition Venn (spec 049)", () => {
  // WHERE department_id = 2 AND salary > 3000, four rows: each vế's TRUE/FALSE/NULL from DuckDB.
  const where = (combinator: "AND" | "OR") =>
    base("where", {
      rows: [[1], [2], [3], [4]],
      row_status: ["removed", "kept", "removed", "removed"] as RowStatus[],
      reasons: ["", "", "", ""],
      detail: {
        parts: ["department_id = 2", "salary > 3000"],
        combinator,
        part_values: [
          [false, true],
          [true, true],
          [true, false],
          [null, false],
        ],
        results: [false, true, false, null],
        exact: true,
      },
    });

  it("draws the rows of each vế as a circle; AND keeps the middle", () => {
    const d = diagramFor(where("AND"));
    if (d?.kind !== "venn") throw new Error("not a venn");
    expect([d.left, d.right]).toEqual(["department_id = 2", "salary > 3000"]);
    expect(d.regions.map((r) => r.rows)).toEqual([[2], [1], [0]]);
    expect(d.regions.map((r) => r.kept)).toEqual([false, true, false]);
    expect(d.outside?.rows).toEqual([3]);
    expect(d.caption).toContain("AND chỉ giữ phần chung");
  });

  it("OR keeps both circles, and never the rows outside", () => {
    const d = diagramFor(where("OR"));
    if (d?.kind !== "venn") throw new Error("not a venn");
    expect(d.regions.map((r) => r.kept)).toEqual([true, true, true]);
    expect(d.outside?.kept).toBe(false);
  });

  it("keeps the sieve for one condition or more than two", () => {
    const one = where("AND");
    one.detail = { ...one.detail, combinator: null, parts: ["a > 1"], part_values: null };
    expect(diagramFor(one)?.kind).toBe("sieve");
  });
});
