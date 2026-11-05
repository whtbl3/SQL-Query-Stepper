import { describe, expect, it } from "vitest";
import { sameAnswer } from "./ResultQuestions";

describe("a typed answer about a result", () => {
  it("matches whatever the case and spaces, and numbers by value", () => {
    expect(sameAnswer(" 20 ", "20")).toBe(true);
    expect(sameAnswer("20.0", "20")).toBe(true);
    expect(sameAnswer("1,190", "1190")).toBe(true);
    expect(sameAnswer("Phụ kiện  tân tiến", "Phụ kiện Tân Tiến")).toBe(true);
    expect(sameAnswer("19", "20")).toBe(false);
    expect(sameAnswer("comment", "`comment`")).toBe(true);
  });
});
