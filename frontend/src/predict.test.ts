import { describe, expect, it } from "vitest";
import type { RowStatus, Step } from "./api";
import { check, questionFor } from "./predict";

const step = (kind: string, rows: number[], extra: Partial<Step> = {}): Step => ({
  kind,
  label: kind.toUpperCase(),
  sql: "",
  columns: ["a"],
  rows: rows.map((v) => [v]),
  row_status: rows.map(() => "kept" as RowStatus),
  reasons: rows.map(() => null),
  source_names: [],
  sources: [],
  detail: null,
  ...extra,
});

const where = step("where", [1, 2, 3], {
  row_status: ["kept", "removed", "kept"],
  reasons: [null, "2 > 2 is FALSE", null],
});
const steps: Step[] = [
  step("from", [1, 2, 3]),
  where,
  step("group", [1, 3]),
  step("order", [3, 1], { detail: { previous_rows: [2, 1] } as Step["detail"] }),
];

describe("questionFor", () => {
  it("asks which rows survive a step that removes rows", () => {
    expect(questionFor(steps, 1)).toEqual({ kind: "keep", rows: [0, 1, 2] });
  });

  it("asks a count for GROUP BY and JOIN", () => {
    expect(questionFor(steps, 2)).toEqual({ kind: "count", what: "groups" });
    expect(questionFor([steps[0], step("join", [1, 2])], 1)).toEqual({
      kind: "count",
      what: "rows",
    });
  });

  it("asks which row comes first for ORDER BY, from the step before", () => {
    expect(questionFor(steps, 3)).toEqual({ kind: "first", previous: 2 });
  });

  it("asks nothing for FROM or SELECT", () => {
    expect(questionFor(steps, 0)).toBeNull();
    expect(questionFor([steps[0], step("select", [1, 2, 3])], 1)).toBeNull();
  });

  it("asks a count instead of ticking when there are too many rows", () => {
    const big = Array.from({ length: 80 }, (_, i) => i);
    expect(questionFor([step("from", big), step("where", big)], 1)).toEqual({
      kind: "count",
      what: "kept",
    });
  });
});

describe("check", () => {
  it("marks the rows guessed wrong", () => {
    const v = check(steps, 1, { kind: "keep", kept: new Set([0, 1, 2]) });
    expect(v.right).toBe(false);
    expect([...v.wrong]).toEqual([1]);
    expect(check(steps, 1, { kind: "keep", kept: new Set([0, 2]) }).right).toBe(true);
  });

  it("compares a count", () => {
    expect(check(steps, 2, { kind: "count", value: 2 }).right).toBe(true);
    const v = check(steps, 2, { kind: "count", value: 3 });
    expect(v.right).toBe(false);
    expect(v.text).toContain("2 groups");
  });

  it("accepts the row that comes first, or one equal to it", () => {
    expect(check(steps, 3, { kind: "first", row: 1 }).right).toBe(true);
    expect(check(steps, 3, { kind: "first", row: 0 }).right).toBe(false);
  });

  it("counts Show me as not right", () => {
    expect(check(steps, 1, { kind: "skip" }).right).toBe(false);
  });
});
