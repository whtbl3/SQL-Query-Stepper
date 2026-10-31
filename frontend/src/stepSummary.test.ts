import { describe, expect, it } from "vitest";
import type { RowStatus, Step } from "./api";
import {
  aggregateSymbol,
  previousInScope,
  rowsInOut,
  stepSummary,
  vennRegion,
} from "./stepSummary";

const step = (kind: string, label: string, n: number, extra: Partial<Step> = {}): Step => ({
  kind,
  label,
  sql: "",
  columns: ["a", "b"],
  rows: Array.from({ length: n }, (_, i) => [i, i]),
  row_status: Array.from({ length: n }, () => "kept" as RowStatus),
  reasons: [],
  source_names: [],
  sources: [],
  detail: null,
  ...extra,
});

const statuses = (...s: RowStatus[]) => ({ row_status: s });

describe("aggregateSymbol", () => {
  it("gives the math symbol of an aggregate", () => {
    expect(aggregateSymbol("SUM(amount)")).toBe("Σ");
    expect(aggregateSymbol("avg(o2.amount)")).toBe("x̄");
    expect(aggregateSymbol("COUNT(*)")).toBe("#");
    expect(aggregateSymbol("count_star()")).toBe("#");
    expect(aggregateSymbol("MIN(x)")).toBe("↓");
    expect(aggregateSymbol("max(x)")).toBe("↑");
    expect(aggregateSymbol("STRING_AGG(name, ',')")).toBeNull();
  });
});

describe("vennRegion", () => {
  it("says which part of the Venn diagram an operator keeps", () => {
    expect(vennRegion("UNION ALL")).toBe("both");
    expect(vennRegion("INTERSECT")).toBe("overlap");
    expect(vennRegion("EXCEPT ALL")).toBe("left");
  });
});

describe("rowsInOut", () => {
  const from = step("from", "FROM orders", 6);
  it("compares a filter step's kept rows with all its rows", () => {
    const where = step("where", "WHERE x > 1", 3, statuses("kept", "removed", "kept"));
    expect(rowsInOut(where, from)).toEqual({ in: 3, out: 2 });
  });

  it("compares other steps with the step before", () => {
    expect(rowsInOut(step("group", "GROUP BY a", 2), from)).toEqual({ in: 6, out: 2 });
    expect(rowsInOut(from, undefined)).toEqual({ in: null, out: 6 });
    expect(rowsInOut(step("from", "FROM payments", 4), from)).toEqual({ in: null, out: 4 });
  });

  it("counts both sides of a set operation", () => {
    const setop = step("setop", "UNION", 3, statuses("kept", "kept", "removed"));
    expect(rowsInOut(setop, from)).toEqual({ in: 3, out: 2 });
  });
});

describe("stepSummary", () => {
  const from = step("from", "FROM orders AS o", 6);

  it("says what each kind of step did, with its own numbers", () => {
    expect(stepSummary(from, undefined)).toBe("Read 6 rows from orders AS o.");
    const where = step(
      "where",
      "WHERE amount > 10",
      6,
      statuses("kept", "removed", "kept", "removed", "removed", "kept"),
    );
    expect(stepSummary(where, from)).toBe("Kept 3 of 6 rows: those where amount > 10 is TRUE.");
    const having = step("having", "HAVING COUNT(*) > 1", 2, statuses("kept", "removed"));
    expect(stepSummary(having, from)).toBe("Kept 1 of 2 groups: those where COUNT(*) > 1 is TRUE.");
    expect(stepSummary(step("group", "GROUP BY a", 4), from)).toBe("Made 4 groups from 6 rows.");
    expect(stepSummary(step("group", "no GROUP BY: all rows form one group", 1), from)).toBe(
      "All 6 rows form one group.",
    );
    expect(stepSummary(step("select", "SELECT a, b", 6), from)).toBe(
      "Computed 2 columns for each of the 6 rows.",
    );
    const distinct = step(
      "distinct",
      "DISTINCT",
      6,
      statuses("kept", "removed", "kept", "kept", "removed", "kept"),
    );
    expect(stepSummary(distinct, from)).toBe("Removed 2 duplicate rows; 4 remain.");
    expect(stepSummary(step("order", "ORDER BY amount DESC", 6), from)).toBe(
      "Sorted the 6 rows by amount DESC.",
    );
    const limit = step(
      "limit",
      "LIMIT 2",
      6,
      statuses("kept", "kept", "removed", "removed", "removed", "removed"),
    );
    expect(stepSummary(limit, from)).toBe("Kept 2 of 6 rows.");
  });

  it("describes joins, windows, subqueries and set operations", () => {
    const join = step("join", "LEFT JOIN payments p ON …", 5, {
      ...statuses("matched", "matched", "matched", "null_extended", "null_extended"),
      detail: { join_type: "LEFT JOIN" },
    });
    expect(stepSummary(join, from)).toBe(
      "LEFT JOIN made 5 rows; 2 found no match and are padded with NULL.",
    );
    const window = step("window", "OVER (PARTITION BY a)", 6, { detail: { result_columns: [2] } });
    expect(stepSummary(window, from)).toBe("Added 1 column; all 6 rows stay.");
    const perRow = step("per_row", "EACH ROW subquery 1", 6, {
      detail: { subquery: "subquery 1", input_count: 3 },
    });
    expect(stepSummary(perRow, from)).toBe(
      "Runs subquery 1 once for each of the 6 rows (3 different inputs).",
    );
    const union = step("setop", "UNION", 9, {
      row_status: [...Array(5).fill("kept"), ...Array(4).fill("removed")],
    });
    expect(stepSummary(union, from)).toBe("Kept 5 of the 9 rows of both sides.");
  });
});

describe("previousInScope", () => {
  it("skips the steps of another query shown in between", () => {
    const steps = [
      step("from", "FROM orders", 6),
      { ...step("per_row", "EACH ROW subquery 1", 6), scope: "subquery 1 (SELECT)" },
      { ...step("from", "FROM payments", 4), scope: "subquery 1 (SELECT)" },
      step("select", "SELECT a", 6),
    ];
    expect(previousInScope(steps, 3)).toBe(steps[0]);
    expect(previousInScope(steps, 2)).toBe(steps[1]);
    expect(previousInScope(steps, 0)).toBeUndefined();
  });
});
