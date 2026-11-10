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

const pilot = contentIndex.lessons[0];

describe("file-based Learning integration", () => {
  it("discovers lessons as ordinary Learning units with stable routes", () => {
    for (const lesson of contentIndex.lessons) {
      const unit = unitById(lesson.id);
      expect(unit).toMatchObject({
        course: lesson.level_id,
        section: lesson.chapter_id,
        steps: ["learn"],
      });
      expect(unit && hasContent(unit, "learn")).toBe(true);
      expect(parseRoute(unitHref(lesson).split("#")[1])).toMatchObject({
        name: "unit",
        unit: lesson.id,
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
    expect(html).toContain('class="unit step-learn"');
    expect(html).toContain('data-content-system="v1"');
    expect(html).toContain("Đã đọc bài học");
    expect(html).not.toContain("Không có bài này");
  });
  it("keeps legacy curriculum IDs and appends ordered file chapters", () => {
    expect(COURSES).toHaveLength(3);
    expect(courseById("basic")?.sections[0].units[0].id).toBe("basic-01");
    expect(unitById("basic-50")).toBeDefined();
    const section = courseById("basic")?.sections.find((s) => s.id === pilot.chapter_id);
    expect(section?.lessons.map((l) => l.id)).toEqual(contentIndex.lessons.map((l) => l.id));
  });
  it("renders Markdown, syntax-highlighted SQL, and activities in authored order", () => {
    const html = renderToStaticMarkup(<LessonRenderer lesson={pilot} runner={mockRunner} />);
    expect(html).toContain("<strong>nội dung pilot</strong>");
    expect(html).toContain("sx-keyword");
    expect(html).toContain("<table>");
    expect(html.indexOf('data-content-block="exercise"')).toBeGreaterThan(
      html.indexOf("Chọn dữ liệu cần xem"),
    );
    expect(html.indexOf('data-content-block="quiz"')).toBeGreaterThan(
      html.indexOf('data-content-block="exercise"'),
    );
    expect(html).toContain("chưa thực thi SQL hoặc chấm điểm");
    expect(html).not.toMatch(/reference_sql|correct_option_ids|CHALKLINE_PRIVATE/);
  });
  it("only shows contextual tables and relationships whose endpoints are visible", () => {
    const lesson = contentIndex.lessons[1];
    const html = renderToStaticMarkup(
      <SchemaViewer lesson={lesson} tables={["orders", "customers"]} />,
    );
    expect(html).toContain("<strong>orders</strong>");
    expect(html).not.toContain("<strong>customers</strong>");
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
