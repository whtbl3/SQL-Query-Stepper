import { describe, expect, it } from "vitest";
import { emptyProgress, markDone, markSkipped, parseProgress, visit } from "./progress";

describe("progress", () => {
  it("reads nothing, broken text or an earlier build's shape as no progress", () => {
    expect(parseProgress(null)).toEqual(emptyProgress());
    expect(parseProgress("{nope")).toEqual(emptyProgress());
    expect(parseProgress('{"done": ["basic-09"], "last": "basic-09"}')).toEqual(emptyProgress());
  });

  it("keeps step keys once each; done wins over skipped", () => {
    const read = parseProgress(
      '{"done": ["basic-09/learn", 3, "basic-09/learn"], "skipped": ["basic-09/learn", "basic-09/quiz"], "last": "basic-09/quiz"}',
    );
    expect(read).toEqual({
      done: ["basic-09/learn"],
      skipped: ["basic-09/quiz"],
      last: "basic-09/quiz",
    });
  });

  it("marks a step done or skipped once; doing a skipped step makes it done", () => {
    let p = markSkipped(emptyProgress(), "basic-09/quiz");
    expect(p.skipped).toEqual(["basic-09/quiz"]);
    expect(markSkipped(p, "basic-09/quiz")).toBe(p);
    p = markDone(p, "basic-09/quiz");
    expect(p).toMatchObject({ done: ["basic-09/quiz"], skipped: [] });
    expect(markSkipped(p, "basic-09/quiz")).toBe(p);
  });

  it("remembers the step opened last", () => {
    const p = visit(emptyProgress(), "basic-09/practice");
    expect(p.last).toBe("basic-09/practice");
    expect(visit(p, "basic-09/practice")).toBe(p);
  });
});
