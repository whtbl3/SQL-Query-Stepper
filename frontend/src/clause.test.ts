import { describe, expect, it } from "vitest";
import {
  barWidths,
  clauseOf,
  sourceLabel,
  splitQualified,
  stepDetail,
  stepKeyword,
} from "./clause";

describe("clauseOf", () => {
  it("maps known step kinds to a keyword and colour", () => {
    expect(clauseOf("from")).toEqual({ keyword: "FROM", colorVar: "--clause-from" });
    expect(clauseOf("group").keyword).toBe("GROUP BY");
  });

  it("falls back for unknown kinds", () => {
    expect(clauseOf("pivot")).toEqual({ keyword: "PIVOT", colorVar: "--clause-other" });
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

describe("join steps", () => {
  const left = {
    kind: "join",
    label: "LEFT JOIN orders o ON c.id = o.id",
    detail: { join_type: "LEFT JOIN" },
  };

  it("use the join type as keyword and the rest as detail", () => {
    expect(stepKeyword(left)).toBe("LEFT JOIN");
    expect(stepDetail(left)).toBe("orders o ON c.id = o.id");
  });

  it("fall back to JOIN without detail", () => {
    expect(stepKeyword({ kind: "join", label: "JOIN orders" })).toBe("JOIN");
  });
});

describe("set operation steps", () => {
  it("use the operator as keyword, with no detail, and their own colour", () => {
    const step = { kind: "setop", label: "EXCEPT ALL" };
    expect(stepKeyword(step)).toBe("EXCEPT ALL");
    expect(stepDetail(step)).toBe("");
    expect(clauseOf("setop").colorVar).toBe("--clause-setop");
  });
});

describe("sourceLabel", () => {
  it("names the source rows of a combined row, skipping padded sides", () => {
    expect(sourceLabel(["c", "o"], [1, 2])).toBe("c #1 + o #2");
    expect(sourceLabel(["c", "o"], [4, null])).toBe("c #4");
  });
});

describe("splitQualified", () => {
  it("splits alias.column for known aliases only", () => {
    expect(splitQualified("c.name", ["c", "o"])).toEqual({ prefix: "c.", name: "name" });
    expect(splitQualified("price.total", ["c"])).toEqual({ prefix: "", name: "price.total" });
    expect(splitQualified("name", [])).toEqual({ prefix: "", name: "name" });
  });
});
