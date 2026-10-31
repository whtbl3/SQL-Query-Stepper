import { describe, expect, it } from "vitest";
import { aggregateColor, columnRoles, emphasis, matchColor, traceHover } from "./matchColors";

describe("matchColor", () => {
  it("cycles through the palette and leaves unmatched rows uncoloured", () => {
    expect(matchColor(0)).toBe("var(--match-0)");
    expect(matchColor(9)).toBe("var(--match-1)");
    expect(matchColor(null)).toBe(null);
  });

  it("has a separate palette for aggregates", () => {
    expect(aggregateColor(7)).toBe("var(--agg-1)");
  });
});

describe("columnRoles", () => {
  it("marks key columns and the column each aggregate reads", () => {
    const roles = columnRoles(
      ["o.order_id", "o.customer_id", "p.amount"],
      ["o.customer_id"],
      [[], ["p.amount"]],
    );
    expect(roles).toEqual([{ role: null }, { role: "key" }, { role: "aggregate", aggregate: 1 }]);
  });
});

describe("emphasis", () => {
  // Result rows of customers c JOIN orders o: Alice (c1) with o1 and o2, Bob (c2) with o3.
  const result = [
    [1, 1],
    [1, 2],
    [2, 3],
  ];

  it("emphasises nothing without a hovered row", () => {
    const e = emphasis(null, result);
    expect(e.active).toBe(false);
  });

  it("hovering a left row shows its pairs", () => {
    const e = emphasis({ side: "left", rids: [1] }, result);
    expect(e.left([1])).toBe(true);
    expect(e.left([2])).toBe(false);
    expect([1, 2, 3].map(e.right)).toEqual([true, true, false]);
    expect(result.map(e.result)).toEqual([true, true, false]);
  });

  it("hovering a right row shows the left rows it paired with", () => {
    const e = emphasis({ side: "right", rid: 3 }, result);
    expect(e.left([2])).toBe(true);
    expect(e.left([1])).toBe(false);
    expect(result.map(e.result)).toEqual([false, false, true]);
  });

  it("hovering a result row shows exactly its two sources", () => {
    const e = emphasis({ side: "result", rids: [1, 2] }, result);
    expect(e.left([1])).toBe(true);
    expect([1, 2, 3].map(e.right)).toEqual([false, true, false]);
    expect(result.map(e.result)).toEqual([false, true, false]);
  });
});

describe("traceHover", () => {
  const join = {
    kind: "join",
    sources: [
      [1, 1],
      [2, 1],
      [3, 2],
      [3, 4],
    ],
  };

  it("is one pair when one row of the join is traced", () => {
    expect(traceHover(join, new Set([1]))).toEqual({ side: "result", rids: [2, 1] });
  });

  it("is the shared left row when it paired several times", () => {
    expect(traceHover(join, new Set([2, 3]))).toEqual({ side: "left", rids: [3] });
  });

  it("is the shared right row when several left rows paired with it", () => {
    expect(traceHover(join, new Set([0, 1]))).toEqual({ side: "right", rid: 1 });
  });

  it("is nothing outside a join or without a trace", () => {
    expect(traceHover({ kind: "where", sources: [[1]] }, new Set([0]))).toBeNull();
    expect(traceHover(join, undefined)).toBeNull();
  });
});
