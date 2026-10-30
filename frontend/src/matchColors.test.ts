import { describe, expect, it } from "vitest";
import { aggregateColor, columnRoles, highlight, matchColor } from "./matchColors";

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

describe("highlight", () => {
  it("leaves every row plain while nothing is hovered", () => {
    expect(highlight(0, null)).toBe("");
    expect(highlight(null, null)).toBe("");
  });

  it("lights up every row of the hovered key group and dims the rest", () => {
    expect(highlight(2, 2)).toBe("highlighted");
    expect(highlight(1, 2)).toBe("dimmed");
    expect(highlight(null, 2)).toBe("dimmed");
  });
});
