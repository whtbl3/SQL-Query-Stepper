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

const pilot = contentIndex.lessons.find((lesson) => lesson.id === "sql-pilot-select")!;

describe("file-based Learning integration", () => {
  it("discovers lessons as ordinary Learning units with stable routes", () => {
    for (const lesson of contentIndex.lessons) {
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
      <UnitPage unitId={pilot.id} routeStep="learn" progress={emptyProgress()} update={() => {}} />,
    );
    expect(html).toContain('class="unit step-learn');
    expect(html).toContain('data-content-system="v1"');
    expect(html).toContain("Đã đọc bài học");
    expect(html).not.toContain("Không có bài này");
  });
  it("keeps legacy curriculum IDs and appends ordered file chapters", () => {
    expect(COURSES).toHaveLength(3);
    expect(courseById("basic")?.sections[0].units[0].id).toBe("basic-01");
    expect(unitById("basic-50")).toBeDefined();
    const section = courseById("basic")?.sections.find((s) => s.id === pilot.chapter_id);
    expect(section?.lessons.map((l) => l.id)).toEqual(
      contentIndex.lessons.filter((l) => l.chapter_id === pilot.chapter_id).map((l) => l.id),
    );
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
      <UnitPage unitId={pilot.id} routeStep="quiz" progress={emptyProgress()} update={() => {}} />,
    );
    const practice = renderToStaticMarkup(
      <LessonRenderer lesson={pilot} mode="practice" runner={mockRunner} />,
    );
    expect(learn).toContain("<strong>nội dung pilot</strong>");
    expect(learn).toContain("sx-keyword");
    expect(learn).toContain("<table>");
    expect(learn).not.toContain('data-content-block="quiz"');
    expect(learn).not.toContain('data-content-block="exercise"');
    expect(quiz).toContain(`Câu 1/${pilot.quizzes.length}`);
    expect(quiz).toContain(pilot.quizzes[0].prompt);
    expect(quiz).toContain('class="quiz-card"');
    expect(quiz).not.toContain('class="content-quiz"');
    expect(quiz).toContain("Bỏ qua quiz");
    expect(practice.match(/data-content-block="exercise"/g)).toHaveLength(pilot.exercises.length);
    expect(quiz).not.toMatch(/reference_sql|correct_option_ids|CHALKLINE_PRIVATE/);
  });
  it("only shows contextual tables and relationships whose endpoints are visible", () => {
    const lesson = contentIndex.lessons.find((item) => item.id === "sql-pilot-where")!;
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
    expect(result.rows[0][0]).toContain("chưa được thực thi");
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
    await expect(mockRunner.resetWorkspace("test")).rejects.toThrow("không có workspace");
  });
});
