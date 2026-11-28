import { describe, expect, it } from "vitest";
import { bestStreak, countDays, heat } from "./Dashboard";
import { dayOf } from "./activity";
import { type Rewards, isOpen, levelOf } from "./rewards";

describe("the dashboard's figures (spec 065)", () => {
  it("counts lesson steps and server events per local day, not the welcome chalk", () => {
    const at = new Date(2026, 10, 20, 15, 0).getTime() / 1000;
    const counts = countDays({ "basic-01/learn": "2026-11-20", "basic-01/quiz": "2026-11-21" }, [
      { kind: "sql-interview", item: "a", at, xp: 20, chalk: 2 },
      { kind: "welcome", item: "welcome", at, xp: 0, chalk: 5 },
    ]);
    expect(Object.fromEntries(counts)).toEqual({ "2026-11-20": 2, "2026-11-21": 1 });
    expect(dayOf(new Date(at * 1000))).toBe("2026-11-20");
  });

  it("finds the longest run of days, across a month end", () => {
    expect(bestStreak(["2026-10-30", "2026-10-31", "2026-11-01", "2026-11-03"])).toBe(3);
    expect(bestStreak([])).toBe(0);
  });

  it("shades a day in five steps", () => {
    expect([0, 1, 2, 3, 5, 6, 9, 10, 40].map(heat)).toEqual([0, 1, 1, 2, 2, 3, 3, 4, 4]);
  });

  it("puts level n at 25·(n−1)² XP", () => {
    expect(levelOf(0)).toEqual({ level: 1, from: 0, to: 25 });
    expect(levelOf(410)).toEqual({ level: 5, from: 400, to: 625 });
    expect(levelOf(625).level).toBe(6);
  });

  it("opens a problem that was solved or unlocked, and everything for a free account", () => {
    const base = {
      free: false,
      events: [{ kind: "sql-interview", item: "solved", at: 0, xp: 20, chalk: 2 }],
      unlocks: [{ item: "bought", what: "hidden", cost: 3, at: 0 }],
    } as unknown as Rewards;
    expect(isOpen(base, "solved", "solution")).toBe(true);
    expect(isOpen(base, "bought", "hidden")).toBe(true);
    expect(isOpen(base, "bought", "solution")).toBe(false);
    expect(isOpen({ ...base, free: true }, "other", "solution")).toBe(true);
    expect(isOpen(null, "solved", "solution")).toBe(false);
  });
});

describe("the skills chart (spec 065)", () => {
  const empty = { done: [], skipped: [], last: null };
  it("rates a new learner 0 everywhere", async () => {
    const { skillsOf, overall } = await import("./SkillRadar");
    const skills = skillsOf(empty, null, new Set(), "2026-11-28");
    expect(skills.map((s) => s.value)).toEqual([0, 0, 0, 0, 0, 0]);
    expect(overall(skills)).toBe(0);
  });
  it("weights hard problems and lifts early solves with a square root", async () => {
    const { skillsOf } = await import("./SkillRadar");
    const counts = (solved: Record<string, number>) =>
      ({
        interviews: {
          sql: { total: { Easy: 10, Medium: 10, Hard: 10 }, solved },
          python: { total: { Easy: 0, Medium: 0, Hard: 0 }, solved: {} },
        },
      }) as unknown as Rewards;
    const sql = (solved: Record<string, number>) =>
      skillsOf(empty, counts(solved), new Set(), "2026-11-28").find((s) => s.id === "sql-problems")
        ?.value;
    // 1 of 60 weighted points: sqrt(1/60) of 99.
    expect(sql({ Easy: 1 })).toBe(13);
    expect(sql({ Hard: 1 })).toBeGreaterThan(sql({ Easy: 1 }) ?? 0);
    expect(sql({ Easy: 10, Medium: 10, Hard: 10 })).toBe(99);
  });
  it("counts active days in the last four weeks, 20 for full marks", async () => {
    const { skillsOf } = await import("./SkillRadar");
    const days = new Set(["2026-11-28", "2026-11-27", "2026-10-01"]);
    const consistency = skillsOf(empty, null, days, "2026-11-28").find(
      (s) => s.id === "consistency",
    );
    expect(consistency?.value).toBe(Math.round((2 / 20) * 99));
  });
});
