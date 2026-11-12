import { describe, expect, it } from "vitest";
import syllabus from "../../../docs/syllabus.md?raw";
import { contentIndex } from "../content/index";
import {
  COURSES,
  type HasContent,
  LESSONS,
  STATIONS,
  UNITS,
  type Unit,
  canBeDone,
  continueTarget,
  courseCounts,
  courseMinutes,
  courseUnits,
  firstOpenStep,
  needsSignIn,
  nextUnit,
  sectionCounts,
  sectionMinutes,
  sectionOf,
  stepState,
  unitById,
  unitState,
} from "./curriculum";
import { META, hasContent, isLegacy } from "./lesson";
import { emptyProgress, markDone, markSkipped, visit } from "./progress";

/** The value, or a failed test when it is missing. */
function must<T>(value: T | null | undefined): T {
  if (value === null || value === undefined) throw new Error("missing test fixture");
  return value;
}

function unit(id: string): Unit {
  const found = unitById(id);
  if (!found) throw new Error(id);
  return found;
}

const supersededPilots = new Set(contentIndex.lessons.flatMap((l) => l.supersedes_pilot_ids));

describe("estimated learning time", () => {
  it("sums published file lessons and withholds incomplete chapter/course totals", () => {
    const basic = COURSES[0];
    const core = basic.sections.find((section) => section.id === "sql-co-ban-cot-loi");
    expect(core).toBeDefined();
    const total = (chapter: string) =>
      contentIndex.lessons
        .filter((l) => l.chapter_id === chapter)
        .reduce((sum, l) => sum + l.estimated_minutes, 0);
    expect(sectionMinutes(must(core))).toBe(total("sql-co-ban-cot-loi"));
    expect(sectionMinutes(basic.sections[0])).toBe(total("sql-du-lieu-database"));
    // Basic and Intermediate are file lessons only, so their totals are known; Advanced's
    // legacy units still being rewritten keep its total unknown.
    const level = (id: string) =>
      contentIndex.lessons
        .filter((l) => l.level_id === id)
        .filter((l) => !supersededPilots.has(l.id))
        .reduce((sum, l) => sum + l.estimated_minutes, 0);
    expect(courseMinutes(basic)).toBe(level("basic"));
    expect(courseMinutes(COURSES[1])).toBe(level("intermediate"));
    expect(courseMinutes(COURSES[2])).toBeNull();
    expect(courseMinutes({ ...basic, sections: [basic.sections[0], must(core)] })).toBe(
      total("sql-du-lieu-database") + total("sql-co-ban-cot-loi"),
    );
  });
});

describe("the outline (spec 045)", () => {
  it("numbers units by position and keeps legacy IDs, minus the lessons a replacement merged", () => {
    for (const course of COURSES) {
      const numbers = course.sections.flatMap((s) => s.units.map((u) => u.number));
      expect(numbers).toEqual(
        Array.from({ length: course.sections.flatMap((s) => s.units).length }, (_, i) => i + 1),
      );
    }
    const kinds = COURSES.map((c) => {
      const units = c.sections
        .flatMap((s) => s.units)
        .filter((u) => /^basic-\d{2}$|^intermediate-\d{2}$|^advanced-\d{2}$/.test(u.id));
      return ["lesson", "quiz", "practice"].map((k) => units.filter((u) => u.kind === k).length);
    });
    // Basic keeps legacy IDs only for its 17 replacements (basic-50, once a practice, is Bài
    // 18); Intermediate has none; Advanced is its legacy outline.
    expect(kinds).toEqual([
      [17, 0, 0],
      [0, 0, 0],
      [31, 8, 11],
    ]);
    expect(new Set(UNITS.map((u) => u.id)).size).toBe(UNITS.length);
  });

  it("puts only the file lessons, Bài 01-18, on the Basic and Intermediate paths", () => {
    for (const [i, level] of (["basic", "intermediate"] as const).entries()) {
      const lessons = contentIndex.lessons
        .filter((l) => l.level_id === level && !supersededPilots.has(l.id))
        .map((l) => l.replaces_legacy_id ?? l.id);
      const units = COURSES[i].sections.flatMap((s) => s.units);
      expect(units.map((u) => u.id)).toEqual(lessons);
      expect(units).toHaveLength(18);
      expect(units.every((u) => u.kind === "lesson")).toBe(true);
    }
    // The knowledge map has every Intermediate lesson but the closing practice on a clause.
    const unplaced = COURSES[1].sections
      .flatMap((s) => s.units)
      .filter((u) => !u.clause)
      .map((u) => u.id);
    expect(unplaced).toEqual(["sql-intermediate-thuc-hanh-tong-hop"]);
    expect(unit("sql-basic-case-when").clause).toBe("select");
    // The legacy units neither path kept are gone from it: their files and progress stay.
    expect(unitById("basic-11")).toBeUndefined();
    expect(unitById("basic-49")).toBeUndefined();
    expect(unitById("intermediate-01")).toBeUndefined();
    expect(new Set(UNITS.map((u) => u.id)).size).toBe(UNITS.length);
  });

  it("keeps Advanced as the author's syllabus, titles as written without its marks", () => {
    const block = syllabus.split(/^## KHÓA \d · /m)[3].split("\n---")[0];
    const rows = [...block.matchAll(/^### \d+\. (.+?)(?: \*\(.*\)\*)?\n(.+)$/gm)];
    const titles = rows.flatMap((r) =>
      r[2].split(" · ").map((part: string) =>
        part
          .replace(/\.$/, "")
          .replace(/^\d\d (✅|↪️|🆕) /u, "")
          .replace(/ \*\((có phần )?khái niệm\)\*$/, ""),
      ),
    );
    const advanced = COURSES[2];
    const units = advanced.sections.flatMap((s) => s.units);
    expect(units).toHaveLength(titles.length);
    for (const u of units) expect(u.title, u.id).toBe(titles[Number(u.id.slice(-2)) - 1]);
    expect(rows.map((r) => r[1])).toEqual(advanced.sections.map((s) => s.title));
  });

  it("gives a lesson Learn, Quiz and Practice, a chapter quiz a quiz, a practice a practice", () => {
    expect(unit("basic-16").title).toBe("ORDER BY, LIMIT và OFFSET");
    expect(unit("basic-27").steps).toEqual(["learn", "quiz", "practice"]);
    expect(unit("basic-01").steps).toEqual(["learn", "quiz", "practice"]);
    expect(unit("advanced-05")).toMatchObject({ kind: "quiz", steps: ["quiz"] });
    expect(unit("advanced-48")).toMatchObject({
      kind: "practice",
      steps: ["practice"],
    });
    expect(unit("advanced-47").kind).toBe("quiz");
    expect(unit("advanced-50").kind).toBe("practice");
  });

  it("keeps a chapter's new lessons in its order beside replacements, and lets a lesson take a practice's place", () => {
    // Bài 18 takes legacy practice basic-50's ID (and progress) as a full lesson.
    expect(unit("basic-50")).toMatchObject({
      kind: "lesson",
      steps: ["learn", "quiz", "practice"],
      section: "sql-hoan-thien-sql-basic",
    });
    // Bài 16 has no legacy ID: it sits first in its chapter, not after the syllabus.
    const chapter = COURSES[0].sections.filter((s) => s.id === "sql-hoan-thien-sql-basic");
    expect(chapter).toHaveLength(1);
    expect(chapter[0].units.map((u) => u.id)).toEqual([
      "sql-basic-case-when",
      "basic-45",
      "basic-50",
    ]);
    expect(unit("sql-basic-case-when").number).toBe(16);
  });

  it("puts clauses on lessons and runs the Stepper only for SELECT", () => {
    for (const lesson of LESSONS) {
      if (lesson.clause && lesson.clause !== "beyond") expect(STATIONS).toContain(lesson.clause);
    }
    for (const u of UNITS.filter((u) => u.kind !== "lesson")) expect(u.clause).toBeUndefined();
    expect(unit("basic-06").clause).toBe("where");
    expect(unit("basic-01").runnable).toBe(false);
    expect(unit("advanced-41").runnable).toBe(true);
    expect(unit("advanced-07").runnable).toBe(false);
    expect(unit("advanced-48").runnable).toBe(true);
    expect(unit("advanced-06").runnable).toBe(false);
    expect(canBeDone(unit("advanced-06"))).toBe(false);
    expect(canBeDone(unit("advanced-05"))).toBe(true);
  });

  it("has lesson files only for units that exist, with only the unit's steps", () => {
    for (const [id, meta] of Object.entries(META)) {
      const u = unitById(id);
      // Legacy Basic/Intermediate files no path keeps (kept on disk) have no unit.
      if (!u && /^(basic|intermediate)-\d\d$/.test(id)) continue;
      expect(u, id).toBeDefined();
      for (const step of meta.has) expect(u?.steps, `${id} ${step}`).toContain(step);
    }
    expect(hasContent(unit("basic-04"), "learn")).toBe(true);
    // Every unit of the three courses is written (spec 047), or marked as being rewritten
    // on the English data (spec 048): each has a step with content, or says so.
    for (const course of ["basic", "intermediate", "advanced"] as const) {
      for (const u of courseUnits(course)) {
        expect(u.steps.some((st) => hasContent(u, st)) || isLegacy(u.id), u.id).toBe(true);
      }
    }
    // The pilot chapter is rewritten (spec 048).
    expect(isLegacy("basic-06")).toBe(false);
    expect(isLegacy("basic-49")).toBe(true);
  });
});

describe("steps and units", () => {
  const written: HasContent = (u) => u.id === "advanced-46";

  it("knows each step's state", () => {
    const p = markSkipped(markDone(emptyProgress(), "advanced-46/learn"), "advanced-46/quiz");
    expect(stepState(unit("advanced-46"), "learn", written, p)).toBe("done");
    expect(stepState(unit("advanced-46"), "quiz", written, p)).toBe("skipped");
    expect(stepState(unit("advanced-46"), "practice", written, p)).toBe("open");
    expect(stepState(unit("basic-27"), "learn", written, p)).toBe("no-content");
    expect(stepState(unit("advanced-07"), "practice", written, p)).toBe("unavailable");
  });

  it("finishes a unit when every available step is done or skipped", () => {
    const u = unit("advanced-46");
    expect(unitState(u, written, emptyProgress())).toBe("not-started");
    expect(unitState(unit("basic-27"), written, emptyProgress())).toBe("no-content");
    let p = visit(emptyProgress(), "advanced-46/learn");
    expect(unitState(u, written, p)).toBe("in-progress");
    p = markDone(markDone(p, "advanced-46/learn"), "advanced-46/practice");
    expect(unitState(u, written, p)).toBe("in-progress");
    expect(unitState(u, written, markSkipped(p, "advanced-46/quiz"))).toBe("skipped");
    expect(unitState(u, written, markDone(p, "advanced-46/quiz"))).toBe("done");
    // Beyond SELECT the practice is not available, so Learn and Quiz finish the lesson.
    const a = markDone(markDone(emptyProgress(), "advanced-07/learn"), "advanced-07/quiz");
    expect(unitState(unit("advanced-07"), written, a)).toBe("done");
  });

  it("opens a unit at its first step not done", () => {
    const p = markDone(emptyProgress(), "advanced-46/learn");
    expect(firstOpenStep(unit("advanced-46"), written, p)).toBe("quiz");
  });

  it("goes on to the next unit, chapter quizzes included, passing over what cannot be done", () => {
    let p = emptyProgress();
    p = markDone(p, "advanced-47/quiz");
    expect(nextUnit("advanced", written, emptyProgress(), "advanced-46")?.id).toBe("advanced-47");
    expect(nextUnit("advanced", written, p, "advanced-46")?.id).toBe("advanced-48");
    expect(nextUnit("basic", written, emptyProgress())?.id).toBe("basic-01");
    expect(nextUnit("advanced", written, emptyProgress(), "advanced-05")?.id).toBe("advanced-07");
  });

  it("continues at the step opened last, or the next unit once it is finished", () => {
    expect(continueTarget(written, emptyProgress())).toBeNull();
    let p = visit(emptyProgress(), "advanced-46/quiz");
    expect(continueTarget(written, p)).toMatchObject({
      unit: { id: "advanced-46" },
      step: "quiz",
    });
    for (const s of ["learn", "quiz", "practice"]) p = markDone(p, `advanced-46/${s}`);
    expect(continueTarget(written, p)).toMatchObject({
      unit: { id: "advanced-47" },
      step: "quiz",
    });
    expect(continueTarget(written, p, "intermediate")?.unit.id).toBe("sql-intermediate-inner-join");
  });

  it("counts units done in a course and in a chapter", () => {
    let p = emptyProgress();
    for (const s of ["learn", "quiz", "practice"]) p = markDone(p, `advanced-46/${s}`);
    // Basic is its 18 lessons, no chapter quiz or practice of its own.
    expect(courseCounts(COURSES[0], written, p)).toEqual({
      units: 18,
      done: 0,
      withContent: 0,
      lessons: 18,
      quizzes: 0,
      practices: 0,
    });
    // Nine Advanced practices beyond SELECT cannot be done here, so they are not counted.
    expect(courseCounts(COURSES[2], written, p)).toEqual({
      units: 41,
      done: 1,
      withContent: 1,
      lessons: 31,
      quizzes: 8,
      practices: 11,
    });
    expect(sectionCounts(must(sectionOf(unit("advanced-46"))), written, p)).toMatchObject({
      units: 9,
      done: 1,
    });
  });
});

describe("who may open a course (spec 043)", () => {
  it("opens Basic to everyone and asks a sign-in for Intermediate and Advanced", () => {
    expect(needsSignIn("basic")).toBe(false);
    expect(needsSignIn("intermediate")).toBe(true);
    expect(needsSignIn("advanced")).toBe(true);
  });
});
