import { describe, expect, it } from "vitest";
import { editorMarks, toUtf16 } from "./highlight";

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
