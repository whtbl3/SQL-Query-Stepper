import { describe, expect, it } from "vitest";
import { columnKind, formatCell, isNumericColumn } from "./format";

describe("formatCell", () => {
  it("spells out SQL NULL", () => {
    expect(formatCell(null)).toBe("NULL");
  });

  it("keeps an empty string distinct from NULL", () => {
    expect(formatCell("")).toBe("");
  });

  it("formats numbers and booleans", () => {
    expect(formatCell(42)).toBe("42");
    expect(formatCell(1.5)).toBe("1.5");
    expect(formatCell(true)).toBe("TRUE");
  });
});

describe("isNumericColumn", () => {
  it("uses the column type when known", () => {
    expect(isNumericColumn([], 0, "BIGINT")).toBe(true);
    expect(isNumericColumn([], 0, "DECIMAL(10,2)")).toBe(true);
    expect(isNumericColumn([[1]], 0, "VARCHAR")).toBe(false);
  });

  it("otherwise looks at the values, ignoring NULL", () => {
    expect(isNumericColumn([[1], [null], [2.5]], 0)).toBe(true);
    expect(isNumericColumn([[1], ["x"]], 0)).toBe(false);
    expect(isNumericColumn([[null], [null]], 0)).toBe(false);
  });
});

describe("formatCell with lists", () => {
  it("shows a list from a subquery as [a, b]", () => {
    expect(formatCell([1, null, "x"])).toBe("[1, NULL, x]");
    expect(formatCell([])).toBe("[]");
  });
});

describe("columnKind", () => {
  it("reads the kind from the DuckDB type", () => {
    expect(columnKind([], 0, "BIGINT")).toBe("number");
    expect(columnKind([], 0, "DATE")).toBe("date");
    expect(columnKind([], 0, "TIMESTAMP")).toBe("time");
    expect(columnKind([], 0, "TIME")).toBe("time");
    expect(columnKind([], 0, "BOOLEAN")).toBe("bool");
    expect(columnKind([], 0, "VARCHAR")).toBe("text");
  });

  it("reads the kind from the values, NULLs left out", () => {
    expect(columnKind([[1], [null], [2.5]], 0)).toBe("number");
    expect(columnKind([["2024-01-05"], ["2024-02-01"]], 0)).toBe("date");
    expect(columnKind([["2024-01-05 10:30:00"], ["2024-02-01T08:00:00"]], 0)).toBe("time");
    expect(columnKind([["10:30:00"]], 0)).toBe("time");
    expect(columnKind([[true], [false]], 0)).toBe("bool");
    expect(columnKind([["An"], [null]], 0)).toBe("text");
    expect(columnKind([[[1, 2]]], 0)).toBe("list");
    expect(columnKind([[null]], 0)).toBe("text");
  });
});

describe("formatCell for timestamps", () => {
  it("shows a timestamp with a space between date and time", () => {
    expect(formatCell("2026-10-01T08:30:00")).toBe("2026-10-01 08:30:00");
    expect(formatCell("checkout")).toBe("checkout");
  });
});
