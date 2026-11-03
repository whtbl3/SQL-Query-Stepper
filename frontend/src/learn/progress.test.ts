import { describe, expect, it } from "vitest";
import { emptyProgress, markDone, parseProgress, visit } from "./progress";

describe("progress", () => {
  it("reads nothing, broken text or another shape as no progress", () => {
    expect(parseProgress(null)).toEqual(emptyProgress());
    expect(parseProgress("{nope")).toEqual(emptyProgress());
    // The first build stored parts per topic.
    expect(
      parseProgress('{"done": {"where-null": [0]}, "last": {"topic": "where-null", "part": 0}}'),
    ).toEqual(emptyProgress());
  });

  it("keeps lesson ids once each", () => {
    expect(parseProgress('{"done": ["basic-01", 3, "basic-01"], "last": "basic-02"}')).toEqual({
      done: ["basic-01"],
      last: "basic-02",
    });
  });

  it("marks a lesson done once and remembers the one opened last", () => {
    const p = markDone(emptyProgress(), "basic-09");
    expect(p.done).toEqual(["basic-09"]);
    expect(markDone(p, "basic-09")).toBe(p);
    const v = visit(p, "basic-10");
    expect(v.last).toBe("basic-10");
    expect(visit(v, "basic-10")).toBe(v);
  });
});
