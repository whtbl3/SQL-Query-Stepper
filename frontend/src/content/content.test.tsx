import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { UnitPage } from "../learn/UnitPage";
import {
  COURSES,
  type Unit,
  courseById,
  courseCounts,
  stepKey,
  unitById,
} from "../learn/curriculum";
import { fileExerciseKey } from "../learn/exerciseKeys";
import { hasContent } from "../learn/lesson";
import { type Progress, emptyProgress, markDone, markSkipped } from "../learn/progress";
import { parseRoute, unitHref } from "../learn/router";
import { LessonRenderer, SchemaViewer, plainText } from "./LessonRenderer";
import { mockGrading, mockRunner } from "./adapters";
import { contentIndex, exercisesFor, quizzesFor, resolveContent } from "./index";
import { localizeLesson, unitTitleIn } from "./lang";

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
      const unit = must(unitById(lesson.replaces_legacy_id ?? lesson.id));
      expect(unit).toMatchObject({
        course: lesson.level_id,
        steps:
          unit.kind !== "lesson"
            ? [unit.kind]
            : lesson.level_id === "advanced"
              ? [
                  "learn",
                  ...(lesson.quizzes.length ? ["quiz"] : []),
                  ...(lesson.exercises.length ? ["practice"] : []),
                ]
              : ["learn", "quiz", "practice"],
      });
      if (!lesson.replaces_legacy_id && lesson.level_id !== "advanced") {
        expect(unit.section).toBe(lesson.chapter_id);
      }
      expect(hasContent(unit, unit.kind === "lesson" ? "learn" : unit.kind)).toBe(true);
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
  it("renders the database architecture with the language of the lesson", () => {
    const lesson = must(resolveContent("basic-01"));
    for (const [lang, responsibility] of [
      ["vi", "Kiểm tra ràng buộc"],
      ["en", "Constraint Checking"],
    ] as const) {
      const html = renderToStaticMarkup(<LessonRenderer lesson={localizeLesson(lesson, lang)} />);
      expect(html).toContain('<figure class="database-architecture"');
      expect(html).toContain(responsibility);
      expect(html).toContain("<li>customers</li><li>orders</li><li>products</li>");
      expect(html).not.toContain('<img src="/images/lessons/sql-basic-database-request-flow.svg"');
    }
  });
  it("renders an Advanced chapter lab as a guided walkthrough", () => {
    const html = renderToStaticMarkup(
      <UnitPage
        unitId="advanced-06"
        routeStep="practice"
        progress={emptyProgress()}
        update={() => {}}
      />,
    );
    expect(html).toContain("Design a store schema");
    expect(html).toContain("two item lines and three units");
    expect(html).toContain("Finish this lab");
    expect(html).toContain('href="/#/lesson/advanced-07"');
    expect(html).not.toContain("No practice yet");
  });

  it("finds the combined Advanced topics by title in both languages", () => {
    for (const [id, vi, en] of [
      [
        "advanced-02",
        "CREATE TABLE, ràng buộc, ALTER và DROP",
        "CREATE TABLE, Constraints, ALTER, and DROP",
      ],
      ["advanced-08", "INSERT và UPDATE", "INSERT and UPDATE"],
      [
        "advanced-10",
        "UPDATE qua JOIN, DELETE và TRUNCATE",
        "UPDATE with JOIN, DELETE, and TRUNCATE",
      ],
      [
        "advanced-23",
        "Transaction cơ bản với BEGIN, COMMIT và ROLLBACK",
        "Transaction Basics with BEGIN, COMMIT, and ROLLBACK",
      ],
      ["advanced-46", "Top N theo nhóm và Pivot", "Top N per Group and Pivot"],
      [
        "sql-advanced-calendar-metrics",
        "Calendar Spine và chỉ số chuỗi thời gian",
        "Calendar Spine and Time Series Metrics",
      ],
    ]) {
      const unit = must(unitById(id));
      const lesson = must(resolveContent(id));
      expect(unitTitleIn(unit, "vi")).toBe(vi);
      expect(unitTitleIn(unit, "en")).toBe(en);
      for (const [lang, title] of [
        ["vi", vi],
        ["en", en],
      ] as const) {
        const heading = must(
          localizeLesson(lesson, lang).blocks.find((block) => block.type === "heading"),
        );
        expect(plainText(heading.children ?? [])).toBe(title);
      }
    }
  });

  it("keeps the monthly revenue capstone at the existing optional practice route", () => {
    const unit = must(unitById("advanced-50"));
    const lesson = must(resolveContent(unit.id));
    expect(unit.steps).toEqual(["practice"]);
    expect(must(courseById("advanced")?.supplement).units).toContain(unit);
    expect(unitHref(unit, "practice")).toBe("/#/lesson/advanced-50/practice");
    for (const [lang, heading] of [
      ["vi", "Báo cáo doanh thu từng khách theo tháng"],
      ["en", "Report monthly revenue per customer"],
    ] as const) {
      const html = renderToStaticMarkup(<LessonRenderer lesson={localizeLesson(lesson, lang)} />);
      expect(html).toContain(heading);
      expect(html).toContain("completed_revenue");
      expect(html).toContain("revenue_change");
    }
  });

  it("uses only the required Advanced units to announce course completion", () => {
    const course = must(courseById("advanced"));
    const required = course.sections.flatMap((section) => section.units);
    const optional = must(course.supplement).units;
    const complete = (progress: Progress, unit: Unit) => {
      let next = progress;
      for (const exercise of must(resolveContent(unit.id)).exercises) {
        next = markDone(next, fileExerciseKey(unit.id, exercise.id));
      }
      for (const step of unit.steps) {
        next =
          step === "quiz"
            ? markSkipped(next, stepKey(unit.id, step))
            : markDone(next, stepKey(unit.id, step));
      }
      return next;
    };
    const renderPractice = (id: string, progress: Progress) =>
      renderToStaticMarkup(
        <UnitPage unitId={id} routeStep="practice" progress={progress} update={() => {}} />,
      );

    const optionalDone = optional.reduce(complete, emptyProgress());
    expect(courseCounts(course, hasContent, optionalDone)).toMatchObject({ done: 0, units: 18 });
    expect(renderPractice("advanced-03", optionalDone)).toContain("<h2>Practice complete</h2>");
    expect(renderPractice("advanced-50", optionalDone)).not.toContain("SQL Advanced complete");

    const coreDone = required.reduce(complete, emptyProgress());
    expect(courseCounts(course, hasContent, coreDone)).toMatchObject({ done: 18, units: 18 });
    expect(renderPractice("sql-advanced-rfm", coreDone)).toContain(
      "<h2>SQL Advanced complete</h2>",
    );
    expect(renderPractice("advanced-08", coreDone)).toContain(
      'href="/#/course/advanced">Back to the course</a>',
    );

    const incomplete = required
      .filter((unit) => unit.id !== "advanced-02")
      .reduce(complete, optionalDone);
    expect(courseCounts(course, hasContent, incomplete)).toMatchObject({ done: 17, units: 18 });
    expect(renderPractice("sql-advanced-rfm", incomplete)).toContain("<h2>Practice complete</h2>");
    expect(renderPractice("advanced-03", optional.reduce(complete, coreDone))).not.toContain(
      "SQL Advanced complete",
    );
  });
  it("shows the cohort scenario and its matrix before the SQL walkthrough", () => {
    const html = renderToStaticMarkup(
      <UnitPage
        unitId="sql-advanced-cohort-retention"
        routeStep="learn"
        progress={emptyProgress()}
        update={() => {}}
      />,
    );
    const scenario = html.indexOf("Each user belongs to a single cohort");
    const matrix = html.indexOf("/images/lessons/sql-advanced-cohort-retention.svg");
    const walkthrough = html.lastIndexOf("Count the denominator before joining events");
    expect(scenario).toBeGreaterThan(-1);
    expect(matrix).toBeGreaterThan(scenario);
    expect(walkthrough).toBeGreaterThan(matrix);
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
