import { describe, expect, it } from "vitest";
import { DAYS_KEY, PASSED_KEY, PROGRESS_KEY, mergeStored } from "./cloud";

const progress = (done: string[], skipped: string[] = [], last: string | null = null) =>
  JSON.stringify({ v: 2, done, skipped, last });

describe("mergeStored (spec 059)", () => {
  it("keeps every step done in either, and drops a skip done elsewhere", () => {
    const merged = mergeStored(
      { [PROGRESS_KEY]: progress(["basic-01/learn"], ["basic-02/quiz"], "basic-02/quiz") },
      { [PROGRESS_KEY]: progress(["basic-02/quiz", "basic-03/learn"], [], "basic-03/learn") },
    );
    expect(JSON.parse(merged[PROGRESS_KEY])).toEqual({
      v: 2,
      done: ["basic-02/quiz", "basic-03/learn", "basic-01/learn"],
      skipped: [],
      last: "basic-02/quiz",
    });
  });

  it("falls back to the account's last step and keeps the earliest day", () => {
    const merged = mergeStored(
      { [DAYS_KEY]: JSON.stringify({ "a/learn": "2026-11-10", "b/learn": "2026-11-12" }) },
      {
        [PROGRESS_KEY]: progress([], [], "a/learn"),
        [DAYS_KEY]: JSON.stringify({ "a/learn": "2026-11-11", "c/learn": "bad" }),
      },
    );
    expect(JSON.parse(merged[PROGRESS_KEY]).last).toBe("a/learn");
    expect(JSON.parse(merged[DAYS_KEY])).toEqual({
      "a/learn": "2026-11-10",
      "b/learn": "2026-11-12",
    });
  });

  it("joins the interviews passed and survives broken values", () => {
    const merged = mergeStored(
      { [PASSED_KEY]: JSON.stringify(["x", "y"]), [PROGRESS_KEY]: "{not json" },
      { [PASSED_KEY]: JSON.stringify(["y", "z", 3]) },
    );
    expect(JSON.parse(merged[PASSED_KEY])).toEqual(["y", "z", "x"]);
    expect(JSON.parse(merged[PROGRESS_KEY])).toEqual({ v: 2, done: [], skipped: [], last: null });
  });
});
