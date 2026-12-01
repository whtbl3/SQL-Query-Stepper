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
  practiceSections,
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
    // Basic and Intermediate include every published lesson in their path.
    const level = (id: string) =>
      contentIndex.lessons
        .filter((l) => l.level_id === id)
        .filter((l) => !supersededPilots.has(l.id))
        .reduce((sum, l) => sum + l.estimated_minutes, 0);
    expect(courseMinutes(basic)).toBe(level("basic"));
    expect(courseMinutes(COURSES[1])).toBe(level("intermediate"));
    const advancedCoreMinutes = contentIndex.lessons
      .filter((lesson) =>
        courseUnits("advanced").some((u) => u.id === (lesson.replaces_legacy_id ?? lesson.id)),
      )
      .reduce((sum, lesson) => sum + lesson.estimated_minutes, 0);
    expect(courseMinutes(COURSES[2])).toBe(advancedCoreMinutes);
    expect(courseMinutes(COURSES[2])).toBeLessThan(level("advanced"));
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
      const units = UNITS.filter((u) => u.course === c.id).filter((u) =>
        /^basic-\d{2}$|^intermediate-\d{2}$|^advanced-\d{2}$/.test(u.id),
      );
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
      expect(units).toHaveLength(i === 0 ? 18 : 17);
      expect(units.every((u) => u.kind === "lesson")).toBe(true);
    }
    // The knowledge map places every Intermediate lesson on a clause.
    const unplaced = COURSES[1].sections
      .flatMap((s) => s.units)
      .filter((u) => !u.clause)
      .map((u) => u.id);
    expect(unplaced).toEqual([]);
    expect(unit("sql-basic-case-when").clause).toBe("select");
    // The legacy units neither path kept are gone from it: their files and progress stay.
    expect(unitById("basic-11")).toBeUndefined();
    expect(unitById("basic-49")).toBeUndefined();
    expect(unitById("intermediate-01")).toBeUndefined();
    expect(new Set(UNITS.map((u) => u.id)).size).toBe(UNITS.length);
  });

  it("keeps the published Advanced chapters in the practice topic picker", () => {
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
    const publishedSections = practiceSections(advanced);
    const legacySections = publishedSections.slice(0, rows.length);
    const units = legacySections.flatMap((s) => s.units);
    expect(units).toHaveLength(titles.length);
    for (const u of units) {
      const replacement = contentIndex.lessons.find((l) => l.replaces_legacy_id === u.id);
      expect(u.title, u.id).toBe(replacement?.title ?? titles[Number(u.id.slice(-2)) - 1]);
    }
    expect(rows.map((r) => r[1])).toEqual(legacySections.map((s) => s.title));
    expect(publishedSections.slice(rows.length).map((s) => s.units.length)).toEqual([7, 6]);
  });

  it("gives a lesson Learn, Quiz and Practice, a chapter quiz a quiz, a practice a practice", () => {
    expect(unit("basic-16").title).toBe("ORDER BY, LIMIT và OFFSET");
    expect(unit("basic-27").steps).toEqual(["learn", "quiz", "practice"]);
    expect(unit("basic-01").steps).toEqual(["learn", "quiz", "practice"]);
    expect(unit("advanced-05")).toMatchObject({
      kind: "quiz",
      steps: ["quiz"],
    });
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

  it("only adds Advanced practice for lessons with an authored graded exercise", () => {
    const reading = contentIndex.lessons.filter(
      (lesson) =>
        lesson.level_id === "advanced" &&
        unit(lesson.replaces_legacy_id ?? lesson.id).kind === "lesson",
    );
    expect(reading).toHaveLength(44);
    expect(reading.filter((lesson) => lesson.exercises.length > 0)).toHaveLength(19);
    for (const lesson of reading) {
      const u = unit(lesson.replaces_legacy_id ?? lesson.id);
      const practice = lesson.exercises.length > 0;
      expect(u.steps).toEqual(practice ? ["learn", "quiz", "practice"] : ["learn", "quiz"]);
      expect(hasContent(u, "learn")).toBe(true);
      expect(hasContent(u, "quiz")).toBe(true);
      expect(hasContent(u, "practice")).toBe(practice);
      expect(lesson.en?.quizzes).toHaveLength(1);
      const progress = u.steps.reduce(
        (state, step) => markDone(state, `${u.id}/${step}`),
        emptyProgress(),
      );
      expect(unitState(u, hasContent, progress), u.id).toBe("done");
    }
  });

  it("opens all 19 supplementary Advanced chapter activities at their original IDs", () => {
    const units = must(COURSES[2].supplement).units.filter((u) => u.kind !== "lesson");
    expect(units).toHaveLength(19);
    for (const u of units) {
      if (u.kind === "lesson") throw new Error(u.id);
      const lesson = must(contentIndex.lessons.find((l) => l.replaces_legacy_id === u.id));
      expect(isLegacy(u.id), u.id).toBe(false);
      expect(u.steps).toEqual([u.kind]);
      expect(hasContent(u, u.kind), u.id).toBe(true);
      expect(lesson.en).toBeDefined();
      const progress = markDone(emptyProgress(), `${u.id}/${u.kind}`);
      expect(unitState(u, hasContent, progress), u.id).toBe("done");
    }
  });

  it("keeps the 18 Advanced lessons on the four-chapter path with prerequisites taught first", () => {
    const course = COURSES[2];
    const core = courseUnits("advanced");
    expect(course.sections.map((section) => section.lessons.length)).toEqual([6, 5, 3, 4]);
    expect(must(course.supplement).units).toHaveLength(45);
    expect(core.every((unit) => unit.kind === "lesson")).toBe(true);
    const taught = new Set(
      contentIndex.lessons
        .filter((lesson) => lesson.level_id !== "advanced" && !supersededPilots.has(lesson.id))
        .map((lesson) => lesson.id),
    );
    for (const unit of core) {
      const lesson = must(
        contentIndex.lessons.find((l) => (l.replaces_legacy_id ?? l.id) === unit.id),
      );
      expect(
        lesson.prerequisites.filter((id) => !taught.has(id)),
        unit.id,
      ).toEqual([]);
      taught.add(lesson.id);
    }
    const visited = visit(emptyProgress(), "advanced-01/learn");
    expect(continueTarget(hasContent, visited, "advanced")?.unit.id).toBe("advanced-02");
    expect(nextUnit("advanced", hasContent, emptyProgress(), "advanced-10")?.id).toBe(
      "advanced-23",
    );
  });

  it("puts clauses on lessons and runs the Stepper only for SELECT", () => {
    for (const lesson of LESSONS) {
      if (lesson.clause && lesson.clause !== "beyond") expect(STATIONS).toContain(lesson.clause);
    }
    for (const u of UNITS.filter((u) => u.kind !== "lesson")) expect(u.clause).toBeUndefined();
    expect(unit("basic-06").clause).toBe("where");
    expect(unit("basic-01").runnable).toBe(false);
    // Advanced reading and scratch-session labs use self-contained examples.
    expect(unit("advanced-41").runnable).toBe(false);
    expect(unit("advanced-07").runnable).toBe(false);
    expect(unit("advanced-48").runnable).toBe(false);
    expect(unit("advanced-06").runnable).toBe(false);
    expect(canBeDone(unit("advanced-06"), hasContent)).toBe(true);
    expect(canBeDone(unit("advanced-05"))).toBe(true);
  });

  it("has lesson files only for units that exist, with only the unit's steps", () => {
    for (const [id, meta] of Object.entries(META)) {
      const u = unitById(id);
      // Legacy Basic/Intermediate files no path keeps (kept on disk) have no unit.
      if (!u && /^(basic|intermediate)-\d\d$/.test(id)) continue;
      expect(u, id).toBeDefined();
      if (contentIndex.lessons.some((l) => l.replaces_legacy_id === id)) continue;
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
  // Test the three-step state machine independently of Advanced's reading-only rollout.
  function unit(id: string): Unit {
    return { ...must(unitById(id)), steps: ["learn", "quiz", "practice"] };
  }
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

  it("advances through core lessons and passes over a finished lesson", () => {
    const p = unit("advanced-29").steps.reduce(
      (progress, step) => markDone(progress, `advanced-29/${step}`),
      emptyProgress(),
    );
    expect(nextUnit("advanced", written, emptyProgress(), "advanced-46")?.id).toBe("advanced-29");
    expect(nextUnit("advanced", hasContent, p, "advanced-46")?.id).toBe("advanced-43");
    expect(nextUnit("basic", written, emptyProgress())?.id).toBe("basic-01");
  });

  it("continues at the step opened last, or the next unit once it is finished", () => {
    expect(continueTarget(written, emptyProgress())).toBeNull();
    let p = visit(emptyProgress(), "advanced-46/learn");
    expect(continueTarget(written, p)).toMatchObject({
      unit: { id: "advanced-46" },
      step: "learn",
    });
    for (const s of ["learn", "quiz", "practice"]) p = markDone(p, `advanced-46/${s}`);
    expect(continueTarget(written, p)).toMatchObject({
      unit: { id: "advanced-29" },
      step: "learn",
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
    expect(courseCounts(COURSES[2], hasContent, p)).toEqual({
      units: 18,
      done: 1,
      withContent: 18,
      lessons: 18,
      quizzes: 0,
      practices: 0,
    });
    expect(sectionCounts(must(sectionOf(unit("advanced-46"))), hasContent, p)).toMatchObject({
      units: 5,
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
