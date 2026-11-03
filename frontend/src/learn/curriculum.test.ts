import { describe, expect, it } from "vitest";
import {
  COURSES,
  LESSONS,
  STATIONS,
  continueTarget,
  courseCounts,
  isRunnable,
  lessonById,
  lessonState,
  nextLesson,
  sectionCounts,
} from "./curriculum";
import { CONTENT, hasContent } from "./lesson";
import { emptyProgress, markDone, visit } from "./progress";

describe("the outline", () => {
  it("has three courses of 50 lessons numbered 1 to 50", () => {
    expect(COURSES.map((c) => c.title)).toEqual(["Basic", "Intermediate", "Advanced"]);
    for (const course of COURSES) {
      const numbers = course.sections.flatMap((s) => s.lessons.map((l) => l.number));
      expect(numbers).toEqual(Array.from({ length: 50 }, (_, i) => i + 1));
    }
  });

  it("has the outline's sections and their sizes", () => {
    const sizes = COURSES.map((c) => c.sections.map((s) => s.lessons.length));
    expect(sizes).toEqual([
      [3, 12, 9, 7, 9, 10],
      [14, 5, 11, 7, 7, 6],
      [6, 9, 4, 6, 6, 5, 5, 9],
    ]);
  });

  it("has unique ids and types from the titles", () => {
    expect(new Set(LESSONS.map((l) => l.id)).size).toBe(150);
    expect(lessonById("basic-11")?.kind).toBe("quiz");
    expect(lessonById("basic-15")?.kind).toBe("practice");
    expect(lessonById("advanced-50")?.kind).toBe("practice");
    expect(lessonById("basic-09")?.title).toBe("NULL: vì sao `= NULL` không chạy");
  });

  it("puts a clause only on teaching lessons", () => {
    for (const lesson of LESSONS) {
      if (lesson.kind !== "lesson") expect(lesson.clause).toBeUndefined();
      if (lesson.clause && lesson.clause !== "beyond") expect(STATIONS).toContain(lesson.clause);
    }
    expect(lessonById("basic-05")?.clause).toBe("where");
    expect(lessonById("intermediate-38")?.clause).toBe("window");
  });

  it("runs the Stepper only for SELECT lessons", () => {
    expect(isRunnable(lessonById("basic-01") ?? LESSONS[0])).toBe(true);
    expect(isRunnable(lessonById("advanced-21") ?? LESSONS[0])).toBe(false);
    expect(isRunnable(lessonById("advanced-44") ?? LESSONS[0])).toBe(true);
  });

  it("every lesson file belongs to a lesson of its kind", () => {
    for (const [id, content] of Object.entries(CONTENT)) {
      expect(lessonById(id)?.kind).toBe(content.kind);
    }
  });
});

describe("states, next and continue", () => {
  const content = (id: string) => id === "basic-09" || id === "basic-15";
  const lesson = (id: string) => {
    const found = lessonById(id);
    if (!found) throw new Error(id);
    return found;
  };

  it("goes from no content or not started to in progress and done", () => {
    expect(lessonState(lesson("basic-01"), content, emptyProgress())).toBe("no-content");
    expect(lessonState(lesson("basic-09"), content, emptyProgress())).toBe("not-started");
    expect(lessonState(lesson("basic-09"), content, visit(emptyProgress(), "basic-09"))).toBe(
      "in-progress",
    );
    expect(lessonState(lesson("basic-09"), content, markDone(emptyProgress(), "basic-09"))).toBe(
      "done",
    );
  });

  it("finds the next lesson not done", () => {
    expect(nextLesson("basic", emptyProgress())?.id).toBe("basic-01");
    let p = markDone(emptyProgress(), "basic-10");
    expect(nextLesson("basic", p, "basic-09")?.id).toBe("basic-11");
    p = markDone(p, "basic-50");
    expect(nextLesson("basic", p, "basic-49")?.id).toBe("basic-01");
  });

  it("continues the lesson opened last, or the one after it once done", () => {
    expect(continueTarget(emptyProgress())).toBeNull();
    let p = visit(emptyProgress(), "basic-09");
    expect(continueTarget(p)?.id).toBe("basic-09");
    p = markDone(p, "basic-09");
    expect(continueTarget(p)?.id).toBe("basic-10");
    // Inside another course, that course's own first open lesson.
    expect(continueTarget(p, "intermediate")?.id).toBe("intermediate-01");
  });

  it("counts lessons, done and written ones", () => {
    const p = markDone(markDone(emptyProgress(), "basic-09"), "basic-15");
    expect(courseCounts(COURSES[0], content, p)).toEqual({ lessons: 50, done: 2, withContent: 2 });
    expect(sectionCounts(COURSES[0].sections[1], content, p)).toEqual({
      lessons: 12,
      done: 2,
      withContent: 2,
    });
    expect(hasContent("basic-09")).toBe(true);
  });
});
