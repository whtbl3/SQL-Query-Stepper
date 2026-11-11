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
  stepState,
  unitById,
  unitState,
} from "./curriculum";
import { META, hasContent, isLegacy } from "./lesson";
import { emptyProgress, markDone, markSkipped, visit } from "./progress";

function unit(id: string): Unit {
  const found = unitById(id);
  if (!found) throw new Error(id);
  return found;
}

describe("estimated learning time", () => {
  it("sums published file lessons and withholds incomplete chapter/course totals", () => {
    const basic = COURSES[0];
    const pilot = basic.sections.find((section) => section.id === "sql-select-where-pilot");
    expect(pilot).toBeDefined();
    expect(sectionMinutes(pilot!)).toBe(11);
    expect(sectionMinutes(basic.sections[0])).toBeNull();
    expect(courseMinutes(basic)).toBeNull();
    expect(courseMinutes(COURSES[1])).toBeNull();
    expect(courseMinutes({ ...basic, sections: [pilot!] })).toBe(11);
  });
});

describe("the outline (spec 045)", () => {
  it("preserves the legacy fifty unit numbers and appends file-backed units", () => {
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
    expect(kinds).toEqual([
      [29, 5, 16],
      [27, 6, 17],
      [31, 8, 11],
    ]);
    expect(new Set(UNITS.map((u) => u.id)).size).toBe(UNITS.length);
  });

  it("matches the author's syllabus, titles as written without its marks", () => {
    const blocks = syllabus.split(/^## KHÓA \d · /m).slice(1, 4);
    COURSES.forEach((course, i) => {
      const block = blocks[i].split("\n---")[0];
      const rows = [...block.matchAll(/^### \d+\. (.+?)(?: \*\(.*\)\*)?\n(.+)$/gm)];
      const legacySections = course.sections.filter(
        (s) => !contentIndex.chapters.some((c) => c.id === s.id),
      );
      expect(rows.map((r) => r[1])).toEqual(legacySections.map((s) => s.title));
      const titles = rows.flatMap((r) =>
        r[2].split(" · ").map((part: string) =>
          part
            .replace(/\.$/, "")
            .replace(/^\d\d (✅|↪️|🆕) /u, "")
            .replace(/ \*\((có phần )?khái niệm\)\*$/, ""),
        ),
      );
      if (course.id === "basic") titles[1] = "Bảng, khóa và các mối quan hệ";
      expect(titles).toEqual(legacySections.flatMap((s) => s.units.map((u) => u.title)));
    });
  });

  it("gives a lesson Learn, Quiz and Practice, a chapter quiz a quiz, a practice a practice", () => {
    expect(unit("basic-16").title).toBe("ORDER BY");
    expect(unit("basic-17").steps).toEqual(["learn", "quiz", "practice"]);
    expect(unit("basic-01").steps).toEqual(["learn", "quiz", "practice"]);
    expect(unit("basic-11")).toMatchObject({ kind: "quiz", steps: ["quiz"] });
    expect(unit("basic-12")).toMatchObject({
      kind: "practice",
      steps: ["practice"],
    });
    expect(unit("intermediate-46").kind).toBe("quiz");
    expect(unit("intermediate-50").kind).toBe("practice");
    expect(unit("advanced-50").kind).toBe("practice");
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
      expect(u).toBeDefined();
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
  const written: HasContent = (u) => u.id === "basic-10";

  it("knows each step's state", () => {
    const p = markSkipped(markDone(emptyProgress(), "basic-10/learn"), "basic-10/quiz");
    expect(stepState(unit("basic-10"), "learn", written, p)).toBe("done");
    expect(stepState(unit("basic-10"), "quiz", written, p)).toBe("skipped");
    expect(stepState(unit("basic-10"), "practice", written, p)).toBe("open");
    expect(stepState(unit("basic-17"), "learn", written, p)).toBe("no-content");
    expect(stepState(unit("advanced-07"), "practice", written, p)).toBe("unavailable");
  });

  it("finishes a unit when every available step is done or skipped", () => {
    const u = unit("basic-10");
    expect(unitState(u, written, emptyProgress())).toBe("not-started");
    expect(unitState(unit("basic-17"), written, emptyProgress())).toBe("no-content");
    let p = visit(emptyProgress(), "basic-10/learn");
    expect(unitState(u, written, p)).toBe("in-progress");
    p = markDone(markDone(p, "basic-10/learn"), "basic-10/practice");
    expect(unitState(u, written, p)).toBe("in-progress");
    expect(unitState(u, written, markSkipped(p, "basic-10/quiz"))).toBe("skipped");
    expect(unitState(u, written, markDone(p, "basic-10/quiz"))).toBe("done");
    // Beyond SELECT the practice is not available, so Learn and Quiz finish the lesson.
    const a = markDone(markDone(emptyProgress(), "advanced-07/learn"), "advanced-07/quiz");
    expect(unitState(unit("advanced-07"), written, a)).toBe("done");
  });

  it("opens a unit at its first step not done", () => {
    const p = markDone(emptyProgress(), "basic-10/learn");
    expect(firstOpenStep(unit("basic-10"), written, p)).toBe("quiz");
  });

  it("goes on to the next unit, chapter quizzes included, passing over what cannot be done", () => {
    let p = emptyProgress();
    p = markDone(p, "basic-11/quiz");
    expect(nextUnit("basic", written, emptyProgress(), "basic-10")?.id).toBe("basic-11");
    expect(nextUnit("basic", written, p, "basic-10")?.id).toBe("basic-12");
    expect(nextUnit("basic", written, emptyProgress())?.id).toBe("basic-01");
    expect(nextUnit("advanced", written, emptyProgress(), "advanced-05")?.id).toBe("advanced-07");
  });

  it("continues at the step opened last, or the next unit once it is finished", () => {
    expect(continueTarget(written, emptyProgress())).toBeNull();
    let p = visit(emptyProgress(), "basic-10/quiz");
    expect(continueTarget(written, p)).toMatchObject({
      unit: { id: "basic-10" },
      step: "quiz",
    });
    for (const s of ["learn", "quiz", "practice"]) p = markDone(p, `basic-10/${s}`);
    expect(continueTarget(written, p)).toMatchObject({
      unit: { id: "basic-11" },
      step: "quiz",
    });
    expect(continueTarget(written, p, "intermediate")?.unit.id).toBe("intermediate-01");
  });

  it("counts units done in a course and in a chapter", () => {
    let p = emptyProgress();
    for (const s of ["learn", "quiz", "practice"]) p = markDone(p, `basic-10/${s}`);
    expect(courseCounts(COURSES[0], written, p)).toEqual({
      units:
        50 +
        contentIndex.lessons.filter((l) => l.level_id === "basic" && !l.replaces_legacy_id).length,
      done: 1,
      withContent: 1,
      lessons:
        29 +
        contentIndex.lessons.filter((l) => l.level_id === "basic" && !l.replaces_legacy_id).length,
      quizzes: 5,
      practices: 16,
    });
    expect(sectionCounts(COURSES[0].sections[1], written, p)).toMatchObject({
      units: 12,
      done: 1,
    });
    // Nine Advanced practices beyond SELECT cannot be done here, so they are not counted.
    expect(courseCounts(COURSES[2], written, p).units).toBe(41);
  });
});

describe("who may open a course (spec 043)", () => {
  it("opens Basic to everyone and asks a sign-in for Intermediate and Advanced", () => {
    expect(needsSignIn("basic")).toBe(false);
    expect(needsSignIn("intermediate")).toBe(true);
    expect(needsSignIn("advanced")).toBe(true);
  });
});
