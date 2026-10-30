import { describe, expect, it } from "vitest";
import { formatCell } from "./format";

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
