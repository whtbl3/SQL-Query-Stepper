import { describe, expect, it } from "vitest";
import {
  COURSES,
  type HasContent,
  LESSONS,
  STATIONS,
  UNITS,
  type Unit,
  continueTarget,
  courseCounts,
  firstOpenStep,
  needsSignIn,
  nextUnit,
  sectionCounts,
  stepState,
  unitById,
  unitState,
} from "./curriculum";
import { CONTENT, hasContent } from "./lesson";
import { emptyProgress, markDone, markSkipped, visit } from "./progress";

function unit(id: string): Unit {
  const found = unitById(id);
  if (!found) throw new Error(id);
  return found;
}

describe("the outline", () => {
  it("has the teaching lessons numbered per course, and a review per chapter", () => {
    const lessons = COURSES.map((c) => c.sections.flatMap((s) => s.lessons).length);
    expect(lessons).toEqual([29, 27, 31]);
    const reviews = COURSES.map((c) => c.sections.filter((s) => s.review).length);
    // Basic's first chapter has no quiz or practice items, so Basic has five reviews.
    expect(reviews).toEqual([5, 6, 8]);
    for (const course of COURSES) {
      const numbers = course.sections.flatMap((s) => s.lessons.map((l) => l.number));
      expect(numbers).toEqual(numbers.map((_, i) => i + 1));
    }
  });

  it("keeps the outline's chapter quiz and practice items in the review", () => {
    const review = COURSES[0].sections[1].review;
    expect(review?.id).toBe("basic-r2");
    expect(review?.steps).toEqual(["quiz", "practice"]);
    expect(review?.items?.map((i) => i.title)).toEqual([
      "Quiz: SELECT & WHERE",
      "Thực hành: Truy vấn đầu tiên",
      "Thực hành: Lọc nhân viên",
      "Thực hành: Tìm sản phẩm",
      "Thực hành: Tìm dữ liệu NULL",
    ]);
    // The first chapter has no quiz or practice items, so no review.
    expect(COURSES[0].sections[0].review).toBeNull();
    expect(unit("advanced-r8").items?.at(-1)?.title).toBe(
      "Dự án cuối: Xây database từ thiết kế đến dashboard",
    );
  });

  it("gives each lesson Learn, Quiz and Practice, but no practice without SQL", () => {
    expect(unit("basic-09").title).toBe("NULL: vì sao `= NULL` không chạy");
    expect(unit("basic-09").steps).toEqual(["learn", "quiz", "practice"]);
    expect(unit("basic-01").steps).toEqual(["learn", "quiz"]);
    expect(new Set(UNITS.map((u) => u.id)).size).toBe(UNITS.length);
  });

  it("puts clauses on lessons and runs the Stepper only for SELECT", () => {
    for (const lesson of LESSONS) {
      if (lesson.clause && lesson.clause !== "beyond") expect(STATIONS).toContain(lesson.clause);
    }
    expect(unit("basic-05").clause).toBe("where");
    expect(unit("basic-01").runnable).toBe(true);
    expect(unit("advanced-14").runnable).toBe(false);
    expect(LESSONS.filter((l) => l.course === "advanced" && l.runnable).length).toBe(4);
  });

  it("has lesson files only for units that exist", () => {
    for (const id of Object.keys(CONTENT)) expect(unitById(id)).toBeDefined();
    expect(hasContent(unit("basic-09"), "practice")).toBe(true);
    expect(hasContent(unit("basic-10"), "learn")).toBe(false);
  });
});

describe("steps and units", () => {
  const written: HasContent = (u) => u.id === "basic-09";

  it("knows each step's state", () => {
    const p = markSkipped(markDone(emptyProgress(), "basic-09/learn"), "basic-09/quiz");
    expect(stepState(unit("basic-09"), "learn", written, p)).toBe("done");
    expect(stepState(unit("basic-09"), "quiz", written, p)).toBe("skipped");
    expect(stepState(unit("basic-09"), "practice", written, p)).toBe("open");
    expect(stepState(unit("basic-10"), "learn", written, p)).toBe("no-content");
    expect(stepState(unit("advanced-14"), "practice", written, p)).toBe("unavailable");
  });

  it("finishes a unit when every available step is done or skipped", () => {
    const u = unit("basic-09");
    expect(unitState(u, written, emptyProgress())).toBe("not-started");
    expect(unitState(unit("basic-10"), written, emptyProgress())).toBe("no-content");
    let p = visit(emptyProgress(), "basic-09/learn");
    expect(unitState(u, written, p)).toBe("in-progress");
    p = markDone(markDone(p, "basic-09/learn"), "basic-09/practice");
    expect(unitState(u, written, p)).toBe("in-progress");
    expect(unitState(u, written, markSkipped(p, "basic-09/quiz"))).toBe("skipped");
    expect(unitState(u, written, markDone(p, "basic-09/quiz"))).toBe("done");
    // Beyond SELECT the practice is not available, so Learn and Quiz finish the lesson.
    const a = markDone(markDone(emptyProgress(), "advanced-14/learn"), "advanced-14/quiz");
    expect(unitState(unit("advanced-14"), written, a)).toBe("done");
  });

  it("opens a unit at its first step not done", () => {
    const p = markDone(emptyProgress(), "basic-09/learn");
    expect(firstOpenStep(unit("basic-09"), written, p)).toBe("quiz");
  });

  it("goes on to the next unit, the chapter review included", () => {
    const all = ["learn", "quiz", "practice"];
    let p = emptyProgress();
    for (const s of all) p = markDone(p, `basic-10/${s}`);
    expect(nextUnit("basic", written, p, "basic-09")?.id).toBe("basic-r2");
    expect(nextUnit("basic", written, emptyProgress())?.id).toBe("basic-01");
  });

  it("continues at the step opened last, or the next unit once it is finished", () => {
    expect(continueTarget(written, emptyProgress())).toBeNull();
    let p = visit(emptyProgress(), "basic-09/quiz");
    expect(continueTarget(written, p)).toMatchObject({ unit: { id: "basic-09" }, step: "quiz" });
    for (const s of ["learn", "quiz", "practice"]) p = markDone(p, `basic-09/${s}`);
    expect(continueTarget(written, p)).toMatchObject({ unit: { id: "basic-10" }, step: "learn" });
    expect(continueTarget(written, p, "intermediate")?.unit.id).toBe("intermediate-01");
  });

  it("counts lessons done in a course and in a chapter", () => {
    let p = emptyProgress();
    for (const s of ["learn", "quiz", "practice"]) p = markDone(p, `basic-09/${s}`);
    expect(courseCounts(COURSES[0], written, p)).toEqual({
      lessons: 29,
      done: 1,
      withContent: 1,
      reviews: 5,
    });
    expect(sectionCounts(COURSES[0].sections[1], written, p)).toMatchObject({
      lessons: 7,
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
