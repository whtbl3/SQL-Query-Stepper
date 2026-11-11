import { describe, expect, it, vi } from "vitest";
import {
  emptyProgress,
  loadProgress,
  markDone,
  markSkipped,
  parseProgress,
  visit,
} from "./progress";

describe("progress", () => {
  it("reads old progress for draft preview without writing its migration", () => {
    const old = JSON.stringify({
      done: ["basic-05/learn"],
      skipped: [],
      last: "basic-05/learn",
    });
    const setItem = vi.fn();
    vi.stubGlobal("localStorage", { getItem: () => old, setItem });
    try {
      expect(loadProgress(true).done).toEqual(["basic-06/learn"]);
      expect(setItem).not.toHaveBeenCalled();
    } finally {
      vi.unstubAllGlobals();
    }
  });
  it("reads nothing, broken text or an earlier build's shape as no progress", () => {
    expect(parseProgress(null)).toEqual(emptyProgress());
    expect(parseProgress("{nope")).toEqual(emptyProgress());
    expect(parseProgress('{"done": ["basic-09"], "last": "basic-09"}')).toEqual(emptyProgress());
  });

  it("keeps step keys once each; done wins over skipped", () => {
    const read = parseProgress(
      '{"v": 2, "done": ["basic-09/learn", 3, "basic-09/learn"], "skipped": ["basic-09/learn", "basic-09/quiz"], "last": "basic-09/quiz"}',
    );
    expect(read).toEqual({
      done: ["basic-09/learn"],
      skipped: ["basic-09/quiz"],
      last: "basic-09/quiz",
    });
  });

  it("moves progress saved before spec 045 to the units it was made on, once", () => {
    const old = JSON.stringify({
      done: ["basic-05/learn", "basic-r2/practice", "basic-r2/practice-2", "intermediate-r1/quiz"],
      skipped: ["basic-10/quiz", "basic-r3/quiz"],
      last: "basic-09/practice",
    });
    const moved = parseProgress(old);
    expect(moved).toEqual({
      done: [
        "basic-06/learn",
        "basic-12/practice",
        "basic-13/practice",
        "basic-14/practice",
        "basic-15/practice",
        "basic-13/practice-1",
      ],
      skipped: ["basic-05/quiz", "basic-21/quiz"],
      last: "basic-10/practice",
    });
    // Stored again in the new numbering, it is read as it is.
    expect(parseProgress(JSON.stringify({ v: 2, ...moved }))).toEqual(moved);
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
