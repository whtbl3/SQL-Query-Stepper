import { describe, expect, it } from "vitest";
import { barWidths, clauseOf, stepDetail } from "./clause";

describe("clauseOf", () => {
  it("maps known step kinds to a keyword and colour", () => {
    expect(clauseOf("from")).toEqual({ keyword: "FROM", colorVar: "--clause-from" });
    expect(clauseOf("group").keyword).toBe("GROUP BY");
  });

  it("falls back for unknown kinds", () => {
    expect(clauseOf("qualify")).toEqual({ keyword: "QUALIFY", colorVar: "--clause-other" });
  });
});

describe("stepDetail", () => {
  it("drops the keyword the label starts with", () => {
    expect(stepDetail({ kind: "from", label: "FROM customers" })).toBe("customers");
    expect(stepDetail({ kind: "select", label: "SELECT name, id" })).toBe("name, id");
    expect(stepDetail({ kind: "group", label: "GROUP BY status" })).toBe("status");
  });

  it("keeps labels that don't start with the keyword", () => {
    expect(stepDetail({ kind: "from", label: "orders" })).toBe("orders");
  });
});

describe("barWidths", () => {
  it("scales row counts to the largest step", () => {
    expect(barWidths([4, 2, 0])).toEqual([100, 50, 0]);
  });

  it("keeps a sliver visible for small non-zero counts", () => {
    expect(barWidths([1000, 1])[1]).toBe(3);
  });

  it("handles all-empty steps", () => {
    expect(barWidths([0, 0])).toEqual([0, 0]);
  });
});
