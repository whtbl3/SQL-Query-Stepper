import { describe, expect, it } from "vitest";
import { dayOf, recordDays, streakOf, xpOf } from "./activity";
import { emptyProgress } from "./progress";

describe("activity (spec 043)", () => {
  it("earns 10 XP a lesson step; exercises and skips none; a removed unit none", () => {
    // Chapter quiz and practice units were removed from SQL, so only lesson steps earn XP here.
    const progress = {
      ...emptyProgress(),
      done: ["basic-09/learn", "basic-09/quiz", "basic-09/practice"],
      skipped: ["basic-05/quiz"],
    };
    expect(xpOf(progress)).toBe(10 + 10 + 10);
    // A solved exercise is part of its practice step, not more XP.
    expect(xpOf({ ...progress, done: [...progress.done, "basic-09/practice-1"] })).toBe(30);
    expect(xpOf({ ...emptyProgress(), done: ["advanced-48/practice"] })).toBe(0);
    expect(xpOf(emptyProgress())).toBe(0);
  });

  it("counts the days in a row with a finished step, ending today or yesterday", () => {
    const today = "2026-11-04";
    const three = {
      "a/learn": "2026-11-02",
      "a/quiz": "2026-11-03",
      "b/learn": "2026-11-04",
    };
    expect(streakOf(three, today)).toBe(3);
    // Nothing yet today: the run that ended yesterday still holds.
    expect(streakOf({ "a/learn": "2026-11-02", "a/quiz": "2026-11-03" }, today)).toBe(2);
    // Nothing today or yesterday: the streak is broken.
    expect(streakOf({ "a/learn": "2026-11-02" }, today)).toBe(0);
    // A gap breaks the run: only the days since the gap count.
    expect(streakOf({ "a/learn": "2026-11-01", "b/learn": "2026-11-04" }, today)).toBe(1);
    expect(streakOf({}, today)).toBe(0);
  });

  it("crosses month ends", () => {
    expect(streakOf({ x: "2026-10-31", y: "2026-11-01" }, "2026-11-01")).toBe(2);
  });

  it("dates only the steps newly done; earlier progress keeps its XP and starts no streak", () => {
    const before = { ...emptyProgress(), done: ["basic-04/learn"] };
    const after = {
      ...before,
      done: ["basic-04/learn", "basic-09/learn", "basic-09/practice-1"],
    };
    const days = recordDays({}, before, after, "2026-11-04");
    expect(days).toEqual({ "basic-09/learn": "2026-11-04" });
    expect(streakOf({}, "2026-11-04")).toBe(0);
    expect(xpOf(before)).toBe(10);
    // A step already dated keeps its first day.
    expect(recordDays(days, after, after, "2026-11-05")).toBe(days);
  });

  it("names the local day", () => {
    expect(dayOf(new Date(2026, 10, 4, 23, 30))).toBe("2026-11-04");
    expect(dayOf(new Date(2026, 0, 9, 0, 5))).toBe("2026-01-09");
  });
});
