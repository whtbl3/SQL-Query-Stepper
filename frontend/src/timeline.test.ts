import { describe, expect, it } from "vitest";
import type { Step } from "./api";
import { speak } from "./lang";
import { afterBlock, barSegments, blocks, positionOf, sameInputAs, timeline } from "./timeline";

// These tests read the Vietnamese half of t(vi, en); the app speaks English (spec 056).
speak("vi");

const step = (kind: string, scope: string | null = null, detail: Step["detail"] = null): Step => ({
  kind,
  label: kind.toUpperCase(),
  sql: "",
  columns: ["customer_id", "subquery 1"],
  rows: [],
  row_status: [],
  reasons: [],
  source_names: [],
  sources: [],
  detail,
  scope,
});

const perRow = (chosen: number, rows: (number | null)[][], name = "subquery 1") => ({
  ...step("per_row", `${name} (WHERE)`, {
    subquery: name,
    chosen,
    outer_columns: ["customer_id"],
  }),
  rows,
});

// FROM, then subquery 1 for 3 outer rows (EACH ROW + FROM + WHERE), then WHERE, SELECT.
const steps = [
  step("from"),
  perRow(0, [
    [1, 2],
    [2, 1],
    [1, 2],
  ]),
  step("from", "subquery 1 (WHERE)"),
  step("where", "subquery 1 (WHERE)"),
  step("where"),
  step("select"),
];

describe("blocks", () => {
  it("finds each correlated subquery's steps and its outer rows", () => {
    expect(blocks(steps)).toEqual([
      { subquery: "subquery 1", n: 1, start: 1, end: 4, first: 0, rows: 3, chosen: 0 },
    ]);
  });
});

describe("timeline", () => {
  const entries = timeline(steps);

  it("repeats a subquery's steps once per outer row", () => {
    expect(entries.map((e) => [e.step, e.row ?? null])).toEqual([
      [0, null],
      [1, 0],
      [2, 0],
      [3, 0],
      [1, 1],
      [2, 1],
      [3, 1],
      [1, 2],
      [2, 2],
      [3, 2],
      [4, null],
      [5, null],
    ]);
    expect(entries[4].subquery).toBe(1);
  });

  it("finds the entry of the shown step and row", () => {
    expect(positionOf(entries, steps, 0)).toBe(0);
    expect(positionOf(entries, steps, 2)).toBe(2);
    const row2 = steps.map((s, i) => (i === 1 ? { ...s, detail: { ...s.detail, chosen: 1 } } : s));
    expect(positionOf(entries, row2, 3)).toBe(6);
    expect(positionOf(entries, steps, 5)).toBe(11);
  });

  it("skips the remaining rows to the step after the subquery", () => {
    expect(afterBlock(entries, 5)).toBe(10);
    expect(afterBlock(entries, 0)).toBeNull();
  });

  it("plays two correlated subqueries row by row", () => {
    const two = [
      ...steps.slice(0, 4),
      perRow(0, [[1], [2]], "subquery 2"),
      step("from", "subquery 2 (SELECT)"),
      step("select"),
    ];
    two[4] = { ...two[4], scope: "subquery 2 (SELECT)" };
    const order = timeline(two).map((e) => [e.step, e.subquery ?? null, e.row ?? null]);
    expect(order.slice(10)).toEqual([
      [4, 2, 0],
      [5, 2, 0],
      [4, 2, 1],
      [5, 2, 1],
      [6, null, null],
    ]);
  });
});

describe("sameInputAs", () => {
  it("finds an earlier row with the same outer values", () => {
    expect(sameInputAs(steps[1], 2)).toBe(0);
    expect(sameInputAs(steps[1], 1)).toBeNull();
    expect(sameInputAs(steps[1], 0)).toBeNull();
  });
});

describe("barSegments", () => {
  it("has one segment per entry, with a divider per group and per outer row", () => {
    const segs = barSegments(timeline(steps), steps);
    expect(segs).toHaveLength(12);
    expect(segs[4]).toMatchObject({
      from: 4,
      to: 5,
      groupStart: true,
      label: "Bước 2: PER_ROW (subquery 1 (WHERE)), dòng ngoài 2",
      colorVar: "--clause-subquery",
    });
    expect(segs[5].groupStart).toBe(false);
    expect(segs[10].groupStart).toBe(true);
  });

  it("collapses each outer row into one segment when the timeline is long", () => {
    const many = steps.map((s, i) =>
      i === 1 ? { ...s, rows: Array.from({ length: 200 }, (_, r) => [r, r]) } : s,
    );
    const entries = timeline(many);
    expect(entries).toHaveLength(603);
    const segs = barSegments(entries, many);
    expect(segs).toHaveLength(203);
    expect(segs[2]).toMatchObject({ from: 4, to: 7, label: "truy vấn con 1, dòng ngoài 2" });
  });
});

describe("recursive CTE blocks", () => {
  const anchor = { ...step("select", "t"), rows: [[1]] };
  const iterations: Step = {
    ...step("iterations", "t"),
    detail: {
      cte: "t",
      chosen: 1,
      rounds: [
        { round: 0, read: 0, added: 1, dropped: 0 },
        { round: 1, read: 1, added: 1, dropped: 0 },
        { round: 2, read: 1, added: 0, dropped: 0 },
      ],
    },
  };
  const rsteps = [
    anchor,
    iterations,
    step("from", "t"),
    step("select", "t"),
    step("from"),
    step("select"),
  ];

  it("plays the recursive part once per round, from round 1", () => {
    const order = timeline(rsteps).map((e) => [e.step, e.cte ?? null, e.row ?? null]);
    expect(order).toEqual([
      [0, null, null],
      [1, "t", 1],
      [2, "t", 1],
      [3, "t", 1],
      [1, "t", 2],
      [2, "t", 2],
      [3, "t", 2],
      [4, null, null],
      [5, null, null],
    ]);
    expect(afterBlock(timeline(rsteps), 2)).toBe(7);
  });
});
