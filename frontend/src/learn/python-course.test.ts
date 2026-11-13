import { describe, expect, it } from "vitest";
import { isPythonExercise } from "../content/contract";
import { pythonIndex, resolveContent } from "../content/index";
import { sectionIntroIn, unitAimIn } from "../content/lang";
import {
  PYTHON_COURSES,
  continueTarget,
  courseById,
  courseFacts,
  courseMinutes,
  courseName,
  levelOf,
  needsSignIn,
  unitById,
} from "./curriculum";
import { hasContent } from "./lesson";
import { emptyProgress } from "./progress";

describe("the Python course (spec 061)", () => {
  it("is three courses whose chapters and lessons follow the learning order", () => {
    expect(PYTHON_COURSES.map((c) => [c.id, c.sections.length])).toEqual([
      ["python-basic", 6],
      ["python-intermediate", 5],
      ["python-advanced", 5],
    ]);
    for (const course of PYTHON_COURSES) {
      const units = course.sections.flatMap((s) => s.units);
      expect(units.map((u) => u.number)).toEqual(units.map((_, i) => i + 1));
      // Each lesson needs the one before it, so the numbered path is the order to learn in.
      for (const [i, unit] of units.entries())
        if (i > 0) expect(resolveContent(unit.id)?.prerequisites).toEqual([units[i - 1].id]);
      // Every lesson but the reading-only orientation has a quiz and a practice.
      for (const unit of units)
        expect(unit.steps.join()).toBe(
          unit.id === "python-basic-orientation" ? "learn,practice" : "learn,quiz,practice",
        );
    }
    expect(unitById("python-basic-variables")?.course).toBe("python-basic");
    expect(courseName(PYTHON_COURSES[2])).toBe("Python Advanced");
    expect(levelOf("python-intermediate")).toBe("intermediate");
  });

  it("introduces every chapter and gives every lesson its aim, in both languages", () => {
    for (const course of PYTHON_COURSES)
      for (const section of course.sections) {
        expect(sectionIntroIn(section, "vi")).toBeTruthy();
        expect(sectionIntroIn(section, "en")).not.toBe(sectionIntroIn(section, "vi"));
        for (const unit of section.units) expect(unitAimIn(unit, "en")).toBeTruthy();
      }
  });

  it("opens like SQL: Basic for everyone, the others after signing in", () => {
    expect(needsSignIn("python-basic")).toBe(false);
    expect(needsSignIn("python-intermediate")).toBe(true);
    expect(needsSignIn("python-advanced")).toBe(true);
  });

  it("counts its lessons, time and programs, and starts at the first lesson", () => {
    const basic = courseById("python-basic");
    if (!basic) throw new Error("no Python Basic");
    expect(courseMinutes(basic)).toBe(491);
    expect(courseFacts(basic)).toEqual({ questions: 17, exercises: 17 });
    expect(continueTarget(hasContent, emptyProgress(), "python-basic")).toMatchObject({
      unit: { id: "python-basic-orientation" },
      step: "learn",
    });
  });

  it("ships no answers: only the public example of each program", () => {
    const text = JSON.stringify(pythonIndex);
    for (const secret of ["expected_stdout", "correct_option_id", "reference_file"])
      expect(text).not.toContain(secret);
    for (const lesson of pythonIndex?.lessons ?? [])
      for (const exercise of lesson.exercises)
        expect(isPythonExercise(exercise) && exercise.public_examples.length).toBe(1);
  });
});
