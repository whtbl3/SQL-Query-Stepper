import { describe, expect, it } from "vitest";
import type { Step } from "./api";
import {
  afterBlock,
  answeredRows,
  barSegments,
  blocks,
  closingText,
  positionOf,
  rowResults,
  sameInputAs,
  timeline,
} from "./timeline";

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
      { subquery: "subquery 1", n: 1, start: 1, end: 4, rows: 3, chosen: 0 },
    ]);
  });
});

describe("timeline", () => {
  const entries = timeline(steps);

  it("plays a block as an overview, then each outer row's steps and a closing beat", () => {
    expect(entries.map((e) => [e.step, e.row ?? null, e.beat ?? null])).toEqual([
      [0, null, null],
      [1, null, "overview"],
      [2, 0, null],
      [3, 0, null],
      [3, 0, "answer"],
      [2, 1, null],
      [3, 1, null],
      [3, 1, "answer"],
      [2, 2, null],
      [3, 2, null],
      [3, 2, "answer"],
      [4, null, null],
      [5, null, null],
    ]);
    expect(entries[5].subquery).toBe(1);
  });

  it("finds the entry of the shown step, row and beat", () => {
    expect(positionOf(entries, steps, 0)).toBe(0);
    expect(positionOf(entries, steps, 1)).toBe(1);
    expect(positionOf(entries, steps, 2)).toBe(2);
    expect(positionOf(entries, steps, 3, true)).toBe(4);
    const row2 = steps.map((s, i) => (i === 1 ? { ...s, detail: { ...s.detail, chosen: 1 } } : s));
    expect(positionOf(entries, row2, 3)).toBe(6);
    expect(positionOf(entries, row2, 3, true)).toBe(7);
    expect(positionOf(entries, steps, 5)).toBe(12);
  });

  it("skips the remaining rows to the step after the subquery", () => {
    expect(afterBlock(entries, 6)).toBe(11);
    expect(afterBlock(entries, 1)).toBe(11);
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
    expect(order.slice(11)).toEqual([
      [4, 2, null],
      [5, 2, 0],
      [5, 2, 0],
      [5, 2, 1],
      [5, 2, 1],
      [6, null, null],
    ]);
  });
});

describe("answeredRows", () => {
  it("answers rows before the marked one, and the marked one on its closing beat", () => {
    expect(answeredRows({ step: 1, subquery: 1, beat: "overview" }, 3)).toEqual([
      false,
      false,
      false,
    ]);
    expect(answeredRows({ step: 2, subquery: 1, row: 1 }, 3)).toEqual([true, false, false]);
    expect(answeredRows({ step: 3, subquery: 1, row: 1, beat: "answer" }, 3)).toEqual([
      true,
      true,
      false,
    ]);
    expect(answeredRows({ step: 4 }, 3)).toEqual([true, true, true]);
  });
});

describe("the outer rows' results and closing text", () => {
  const where = {
    ...step("where"),
    columns: ["customer_id"],
    rows: [[1], [2], [1]],
    reasons: ["2 > 1 is TRUE", "1 > 2 is FALSE", "2 > 1 is TRUE"],
    detail: { results: [true, false, true] },
  };
  const withWhere = [...steps.slice(0, 4), where, step("select")];

  it("takes each row's result from the step after the block", () => {
    expect(rowResults(withWhere, blocks(withWhere)[0])).toEqual({
      values: [true, false, true],
      reasons: ["2 > 1 is TRUE", "1 > 2 is FALSE", "2 > 1 is TRUE"],
    });
  });

  it("leaves results out when the rows do not line up or the clause is SELECT", () => {
    const short = [...steps.slice(0, 4), { ...where, rows: [[1]] }, step("select")];
    expect(rowResults(short, blocks(short)[0])).toBeNull();
    expect(rowResults(steps, blocks(steps)[0])).toBeNull();
  });

  it("says what a run returns to its row", () => {
    const s = { ...steps[1], detail: { ...steps[1].detail, answer_kind: "scalar" } };
    expect(closingText(s, 1)).toBe("returns 1 to row 2");
    const exists = {
      ...s,
      rows: [
        [1, 0],
        [2, 1],
        [3, 2],
      ],
      detail: { ...s.detail, answer_kind: "exists" },
    };
    expect(closingText(exists, 0)).toBe("returns no rows to row 1");
    expect(closingText(exists, 2)).toBe("returns 2 rows to row 3");
    const list = { ...s, rows: [[1, [3, null]]], detail: { ...s.detail, answer_kind: "list" } };
    expect(closingText(list, 0)).toBe("returns (3, NULL) to row 1");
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
    expect(segs).toHaveLength(13);
    expect(segs[1].label).toBe("Step 2: PER_ROW (subquery 1 (WHERE)), overview");
    expect(segs[4]).toMatchObject({
      label: "subquery 1 returns to outer row 1",
      groupStart: false,
    });
    expect(segs[5]).toMatchObject({
      from: 5,
      groupStart: true,
      label: "Step 3: FROM (subquery 1 (WHERE)), outer row 2",
      colorVar: "--clause-from",
    });
    expect(segs[11].groupStart).toBe(true);
  });

  it("collapses each outer row into one segment when the timeline is long", () => {
    const many = steps.map((s, i) =>
      i === 1 ? { ...s, rows: Array.from({ length: 200 }, (_, r) => [r, r]) } : s,
    );
    const entries = timeline(many);
    expect(entries).toHaveLength(604);
    const segs = barSegments(entries, many);
    expect(segs).toHaveLength(204);
    expect(segs[3]).toMatchObject({ from: 5, to: 8, label: "subquery 1, outer row 2" });
  });
});
