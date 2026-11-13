import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { UnitPage } from "../learn/UnitPage";
import { COURSES, courseById, unitById } from "../learn/curriculum";
import { hasContent } from "../learn/lesson";
import { emptyProgress } from "../learn/progress";
import { parseRoute, unitHref } from "../learn/router";
import { LessonRenderer, SchemaViewer } from "./LessonRenderer";
import { mockGrading, mockRunner } from "./adapters";
import { contentIndex, exercisesFor, quizzesFor, resolveContent } from "./index";

/** The value, or a failed test when it is missing. */
function must<T>(value: T | null | undefined): T {
  if (value === null || value === undefined) throw new Error("missing test fixture");
  return value;
}

const pilot = must(contentIndex.lessons.find((lesson) => lesson.id === "sql-pilot-select"));
// Bài 04, which supersedes the first pilot, drives the unit-level assertions below.
const sample = must(contentIndex.lessons.find((lesson) => lesson.id === "sql-basic-select-from"));
const superseded = new Set(contentIndex.lessons.flatMap((lesson) => lesson.supersedes_pilot_ids));
// The pilots are superseded by Bài 04/05; their content still renders, but they are no unit.

describe("file-based Learning integration", () => {
  it("discovers lessons as ordinary Learning units with stable routes", () => {
    for (const lesson of contentIndex.lessons.filter((item) => !superseded.has(item.id))) {
      const unit = unitById(lesson.replaces_legacy_id ?? lesson.id);
      expect(unit).toMatchObject({
        course: lesson.level_id,
        steps: ["learn", "quiz", "practice"],
      });
      if (!lesson.replaces_legacy_id) expect(unit?.section).toBe(lesson.chapter_id);
      expect(unit && hasContent(unit, "learn")).toBe(true);
      expect(
        parseRoute(unitHref({ id: lesson.replaces_legacy_id ?? lesson.id }).split("#")[1]),
      ).toMatchObject({
        name: "unit",
        unit: lesson.replaces_legacy_id ?? lesson.id,
      });
      expect(resolveContent(lesson.slug)).toBe(lesson);
      expect(exercisesFor(lesson.id)).toBe(lesson.exercises);
      expect(quizzesFor(lesson.id)).toBe(lesson.quizzes);
    }
  });
  it("renders file content inside the existing UnitPage layout", () => {
    const html = renderToStaticMarkup(
      <UnitPage unitId="basic-04" routeStep="learn" progress={emptyProgress()} update={() => {}} />,
    );
    expect(html).toContain('class="unit step-learn');
    expect(html).toContain('data-content-system="v1"');
    expect(html).toContain("Done reading");
    expect(html).not.toContain("Lesson not found");
  });
  it("keeps legacy curriculum IDs, orders Bài 01 → 11 and lists no pilot twice", () => {
    expect(COURSES).toHaveLength(3);
    expect(courseById("basic")?.sections[0].units[0].id).toBe("basic-01");
    expect(unitById("basic-50")).toBeDefined();
    const basic = must(courseById("basic"));
    const order = basic.sections
      .filter((s) => s.id === "basic-s1" || s.id === "sql-co-ban-cot-loi")
      .flatMap((s) => s.lessons.map((l) => l.id));
    expect(order).toEqual([
      "basic-01",
      "basic-02",
      "basic-03",
      "basic-04",
      "basic-06",
      "basic-16",
      "basic-20",
      "basic-09",
      "basic-25",
      "basic-32",
      "basic-41",
    ]);
    expect(order.map((id) => resolveContent(id)?.order).slice(0, 3)).toEqual([1, 2, 3]);
    const ids = basic.sections.flatMap((s) => s.units.map((u) => u.id));
    for (const id of superseded) expect(ids).not.toContain(id);
    expect(new Set(ids).size).toBe(ids.length);
    // Overlapped legacy lessons stay (written content, own progress), after the new path.
    expect(ids).toContain("basic-05");
    expect(ids.indexOf("basic-05")).toBeGreaterThan(ids.indexOf("basic-41"));
    expect(unitById("basic-02")?.title).toBe("Bảng, khóa và các mối quan hệ");
    for (const [legacy, file] of [
      ["basic-01", "sql-basic-database-la-gi"],
      ["basic-02", "sql-basic-bang-khoa-quan-he"],
    ]) {
      expect(resolveContent(legacy)?.id).toBe(file);
      expect(
        COURSES[0].sections.flatMap((item) => item.units).filter((unit) => unit.id === legacy),
      ).toHaveLength(1);
    }
  });
  it("uses the shared Learn, Quiz and Practice steps without duplicate activities", () => {
    const learn = renderToStaticMarkup(
      <LessonRenderer lesson={pilot} mode="learn" runner={mockRunner} />,
    );
    const quiz = renderToStaticMarkup(
      <UnitPage unitId="basic-04" routeStep="quiz" progress={emptyProgress()} update={() => {}} />,
    );
    const practice = renderToStaticMarkup(
      <LessonRenderer lesson={pilot} mode="practice" runner={mockRunner} />,
    );
    expect(learn).toContain("<strong>nội dung pilot</strong>");
    expect(learn).toContain("sx-keyword");
    expect(learn).toContain("<table>");
    expect(learn).not.toContain('data-content-block="quiz"');
    expect(learn).not.toContain('data-content-block="exercise"');
    expect(quiz).toContain(`Question 1/${sample.quizzes.length}`);
    // Read in English by default (spec 060), where the lesson has it.
    expect(quiz).toContain((sample.en ?? sample).quizzes[0].prompt);
    expect(quiz).toContain('class="quiz-card"');
    expect(quiz).not.toContain('class="content-quiz"');
    expect(quiz).toContain("Skip quiz");
    expect(practice.match(/data-content-block="exercise"/g)).toHaveLength(pilot.exercises.length);
    expect(quiz).not.toMatch(/reference_sql|correct_option_ids|CHALKLINE_PRIVATE/);
  });
  it("only shows contextual tables and relationships whose endpoints are visible", () => {
    const lesson = must(contentIndex.lessons.find((item) => item.id === "sql-pilot-where"));
    const html = renderToStaticMarkup(
      <SchemaViewer lesson={lesson} tables={["orders", "customers"]} />,
    );
    expect(html).toContain("<code>orders</code>");
    expect(html).not.toContain("<code>customers</code>");
    expect(html).not.toContain("→");
  });
  it("never marks a mock submission correct and supports execution errors", async () => {
    expect(
      (
        await mockGrading.validateSubmission({
          lessonId: pilot.id,
          activityId: pilot.quizzes[0].id,
          optionIds: ["columns"],
        })
      ).status,
    ).toBe("unavailable");
    const result = await mockRunner.execute({
      sql: "SELECT 1",
      datasetId: pilot.dataset_id,
      allowedTables: [],
      mode: "read_only",
    });
    expect(result.engine).toBe("mock");
    expect(result.rows[0][0]).toContain("was not run");
    expect(
      (
        await mockRunner.execute({
          sql: "",
          datasetId: pilot.dataset_id,
          allowedTables: [],
          mode: "read_only",
        })
      ).error?.code,
    ).toBe("EMPTY_QUERY");
    expect(
      (
        await mockRunner.execute({
          sql: "CREATE TABLE x(a int)",
          datasetId: pilot.dataset_id,
          allowedTables: [],
          mode: "isolated_workspace",
        })
      ).error?.code,
    ).toBe("WORKSPACE_UNAVAILABLE");
    await expect(mockRunner.resetWorkspace("test")).rejects.toThrow("has no workspace");
  });
});
