import { describe, expect, it } from "vitest";
import { editorMarks, orderBadges, toUtf16 } from "./highlight";

describe("toUtf16", () => {
  it("keeps offsets in plain text", () => {
    expect(toUtf16("SELECT a", [3, 5])).toEqual([3, 5]);
  });

  it("counts characters outside the basic plane as two units", () => {
    // "😀" is one code point, two UTF-16 units.
    expect(toUtf16("'😀' x", [4, 5])).toEqual([5, 6]);
  });

  it("clips spans to the text", () => {
    expect(toUtf16("abc", [1, 10])).toEqual([1, 3]);
  });
});

describe("editorMarks", () => {
  it("lists context, then reads, then main marks, each with its class", () => {
    const marks = editorMarks("SELECT a FROM t WHERE a > 1", {
      main: [[16, 27]],
      reads: [[7, 8]],
      context: [[0, 27]],
    });
    expect(marks).toEqual([
      { from: 0, to: 27, className: "cm-step-context" },
      { from: 7, to: 8, className: "cm-step-reads" },
      { from: 16, to: 27, className: "cm-step-main" },
    ]);
  });

  it("drops empty spans and gives nothing without a highlight", () => {
    expect(editorMarks("abc", { main: [[2, 2]], reads: [], context: [] })).toEqual([]);
    expect(editorMarks("abc", null)).toEqual([]);
  });
});

describe("orderBadges", () => {
  const at = (kind: string, main: number[][]) => ({
    kind,
    highlight: { main, reads: [], context: [] },
  });
  const text = "SELECT a FROM t WHERE a > 1";

  it("puts each step's number at the start of its part, in the step's colour", () => {
    const badges = orderBadges(text, [
      at("from", [[9, 15]]),
      at("where", [[16, 27]]),
      at("select", [[0, 8]]),
    ]);
    expect(badges).toEqual([
      { at: 0, steps: [2], colorVar: "--clause-select" },
      { at: 9, steps: [0], colorVar: "--clause-from" },
      { at: 16, steps: [1], colorVar: "--clause-where" },
    ]);
  });

  it("joins steps that start at the same place, and skips steps without a part", () => {
    const badges = orderBadges(text, [
      at("from", [[9, 15]]),
      { kind: "per_row", highlight: null },
      at("where", [[16, 27]]),
      at("where", [[16, 20]]),
    ]);
    expect(badges.map((b) => [b.at, b.steps])).toEqual([
      [9, [0]],
      [16, [2, 3]],
    ]);
  });

  it("counts offsets as the editor does", () => {
    expect(orderBadges("'😀' FROM t", [at("from", [[4, 11]])])[0].at).toBe(5);
  });
});
