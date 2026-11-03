import { describe, expect, it } from "vitest";
import { emptyProgress, markDone, parseProgress, visit } from "./progress";

describe("progress", () => {
  it("reads nothing, broken text or a wrong shape as no progress", () => {
    expect(parseProgress(null)).toEqual(emptyProgress());
    expect(parseProgress("{nope")).toEqual(emptyProgress());
    expect(parseProgress('{"done": 3, "last": {"topic": 1}}')).toEqual(emptyProgress());
  });

  it("keeps only whole part numbers", () => {
    const read = parseProgress(
      '{"done": {"a": [0, "x", 2.5, 1]}, "last": {"topic": "a", "part": 1}}',
    );
    expect(read).toEqual({ done: { a: [0, 1] }, last: { topic: "a", part: 1 } });
  });

  it("marks a part done once, in order", () => {
    let p = markDone(emptyProgress(), "a", 2);
    p = markDone(p, "a", 0);
    expect(p.done.a).toEqual([0, 2]);
    expect(markDone(p, "a", 2)).toBe(p);
  });

  it("remembers the part opened last", () => {
    const p = visit(emptyProgress(), "a", 1);
    expect(p.last).toEqual({ topic: "a", part: 1 });
    expect(visit(p, "a", 1)).toBe(p);
  });
});
