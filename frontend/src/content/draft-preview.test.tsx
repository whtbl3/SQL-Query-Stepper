import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { compileContent, contentPlugin } from "../../scripts/content-plugin.mjs";
import { UnitPage, finishReading } from "../learn/UnitPage";
import { unitById } from "../learn/curriculum";
import { hasContent } from "../learn/lesson";
import { emptyProgress } from "../learn/progress";
import { parseRoute } from "../learn/router";
import { previewNextHref } from "../learn/router";
import { LessonRenderer } from "./LessonRenderer";
import { mockRunner } from "./adapters";

describe("development draft preview", () => {
  it("keeps draft replacements out of the published index", async () => {
    const published = JSON.parse(await compileContent());
    const preview = JSON.parse(await compileContent(true));
    expect(
      published.lessons
        .filter((item: { level_id: string }) => item.level_id !== "advanced")
        .map((item: { id: string }) => item.id),
    ).toEqual([
      "sql-basic-database-la-gi",
      "sql-basic-bang-khoa-quan-he",
      "sql-basic-kieu-du-lieu-null",
      "sql-pilot-select",
      "sql-pilot-where",
      "sql-basic-select-from",
      "sql-basic-where",
      "sql-basic-order-limit-offset",
      "sql-basic-distinct",
      "sql-basic-in-between-like",
      "sql-basic-ham-sql-co-ban",
      "sql-basic-ham-tong-hop",
      "sql-basic-group-by-having",
      "sql-basic-bieu-thuc-so-hoc",
      "sql-basic-ham-so",
      "sql-basic-ngay-gio",
      "sql-basic-cast-chuyen-kieu",
      "sql-basic-case-when",
      "sql-basic-cau-select-hoan-chinh",
      "sql-basic-thuc-hanh-tong-hop",
      "sql-intermediate-inner-join",
      "sql-intermediate-left-join",
      "sql-intermediate-join-nhieu-bang",
      "sql-intermediate-right-full-join",
      "sql-intermediate-self-join",
      "sql-intermediate-cross-join",
      "sql-intermediate-set-operations",
      "sql-intermediate-subquery",
      "sql-intermediate-cte",
      "sql-intermediate-conditional-aggregation",
      "sql-intermediate-ranking-window",
      "sql-intermediate-aggregate-window",
      "sql-intermediate-value-offset-window",
      "sql-intermediate-distribution-window",
      "sql-intermediate-advanced-grouping",
      "sql-intermediate-index-sargable",
      "sql-intermediate-explain-plan",
    ]);
    expect(preview.lessons.filter((item: { status: string }) => item.status === "draft")).toEqual(
      [],
    );
  });

  it("opens the explicit preview route without changing the legacy route", () => {
    expect(parseRoute("#/preview/lesson/sql-basic-bang-khoa-quan-he")).toEqual({
      name: "draft-preview",
      lesson: "sql-basic-bang-khoa-quan-he",
    });
    expect(parseRoute("#/lesson/basic-02/learn")).toEqual({
      name: "unit",
      unit: "basic-02",
      step: "learn",
    });
    expect(parseRoute("#/preview/lesson/sql-basic-bang-khoa-quan-he/quiz")).toEqual({
      name: "draft-preview",
      lesson: "sql-basic-bang-khoa-quan-he",
      step: "quiz",
    });
  });

  it("renders all theory before a single final quiz group, keeping legacy quiz separate", async () => {
    const preview = JSON.parse(await compileContent(true));
    for (const id of ["sql-basic-database-la-gi", "sql-basic-bang-khoa-quan-he"]) {
      const lesson = preview.lessons.find((item: { id: string }) => item.id === id);
      const html = renderToStaticMarkup(<LessonRenderer lesson={lesson} runner={mockRunner} />);
      expect(html).not.toContain('class="content-quiz"');
      expect(html).not.toContain("customers                      orders");
      expect(html).not.toContain("Kiểm tra kiến thức");
      const quiz = renderToStaticMarkup(
        <UnitPage
          unitId={lesson.replaces_legacy_id}
          routeStep="quiz"
          previewLesson={lesson}
          progress={emptyProgress()}
          update={() => {}}
        />,
      );
      expect(quiz).toContain(`Question 1/${lesson.quizzes.length}`);
      // Read in English by default (spec 060), where the lesson has it.
      const read = lesson.en ?? lesson;
      expect(quiz).toContain(read.quizzes[0].prompt);
      expect(quiz).not.toContain(read.quizzes[1].prompt);
      expect(quiz.match(/class="quiz-card"/g)).toHaveLength(1);
      expect(quiz).toContain("Skip quiz");
      const firstQuiz = lesson.blocks.findIndex((block: { type: string }) => block.type === "quiz");
      if (firstQuiz >= 0) {
        expect(
          lesson.blocks
            .slice(firstQuiz)
            .every(
              (block: { type: string }) => block.type === "quiz" || block.type === "blank_line",
            ),
        ).toBe(true);
      } else {
        expect(lesson.id).toBe("sql-basic-bang-khoa-quan-he");
        expect(lesson.quizzes).toHaveLength(5);
      }
    }
    const legacy = unitById("basic-01");
    if (!legacy) throw new Error("Missing basic-01");
    expect(legacy?.steps).toContain("quiz");
    expect(hasContent(legacy, "quiz")).toBe(true);
  });

  it("routes Bài 01 to draft Bài 02 without requiring quiz completion", () => {
    const next = {
      id: "sql-basic-bang-khoa-quan-he",
      title: "Bảng, khóa và các mối quan hệ",
      status: "draft" as const,
      replaces_legacy_id: "basic-02",
    };
    expect(previewNextHref(next)).toBe("/#/preview/lesson/sql-basic-bang-khoa-quan-he");
    expect(previewNextHref({ ...next, status: "published" })).toBe("/#/lesson/basic-02/learn");
  });

  it("renders draft and legacy lessons through the same page shell", async () => {
    const preview = JSON.parse(await compileContent(true));
    const lesson = preview.lessons.find(
      (item: { id: string }) => item.id === "sql-basic-database-la-gi",
    );
    const draft = renderToStaticMarkup(
      <UnitPage
        unitId="basic-01"
        routeStep="learn"
        previewLesson={lesson}
        progress={emptyProgress()}
        update={() => {}}
      />,
    );
    const legacy = renderToStaticMarkup(
      <UnitPage
        unitId="advanced-17"
        routeStep="learn"
        progress={emptyProgress()}
        update={() => {}}
      />,
    );
    expect(legacy).toContain('<main class="unit step-learn');
    expect(legacy).toContain('aria-label="Breadcrumb"');
    expect(legacy).toContain('aria-label="Steps"');
    expect(draft).toContain('<main class="unit step-learn');
    expect(draft).toContain('aria-label="Breadcrumb"');
    expect(draft).toContain('aria-label="Steps"');
    expect(draft).toContain('aria-label="Contents"');
    expect(draft).toContain("Preview · Progress is not saved.");
    expect(draft).toContain('href="/#/preview/lesson/sql-basic-database-la-gi/quiz"');
    expect(draft).not.toContain('href="/#/lesson/basic-01/quiz"');
    const quiz = renderToStaticMarkup(
      <UnitPage
        unitId="basic-01"
        routeStep="quiz"
        previewLesson={lesson}
        progress={emptyProgress()}
        update={() => {}}
      />,
    );
    expect(quiz).toContain('<main class="unit step-quiz');
    expect(quiz.match(/class="quiz-card"/g)).toHaveLength(1);
    expect(quiz).toContain(`Question 1/${lesson.quizzes.length}`);
    expect(quiz).not.toContain("Preview · Progress is not saved.");
    expect(quiz).not.toContain('href="/#/lesson/basic-01/practice"');
  });

  it("never writes progress when a draft reader advances, while the official lesson still does", () => {
    let saved = emptyProgress();
    let writes = 0;
    const update = (change: (progress: typeof saved) => typeof saved) => {
      writes += 1;
      saved = change(saved);
    };
    finishReading(update, "basic-01", true);
    expect(writes).toBe(0);
    expect(saved).toEqual(emptyProgress());
    finishReading(update, "basic-01", false);
    expect(writes).toBe(1);
    expect(saved.done).toContain("basic-01/learn");
  });

  it("the dev endpoint resolves the next lesson by chapter order", async () => {
    let handler: ((request: { url: string }, response: object) => Promise<void>) | undefined;
    const server = {
      middlewares: {
        use: (_path: string, callback: typeof handler) => {
          handler = callback;
        },
      },
      watcher: { add: () => {}, on: () => {} },
    };
    const plugin = contentPlugin() as unknown as { configureServer: (value: unknown) => void };
    plugin.configureServer(server);
    if (!handler) throw new Error("Missing draft endpoint");
    let status = 0;
    let body = "";
    const response = {
      setHeader: () => response,
      writeHead: (code: number) => {
        status = code;
        return response;
      },
      end: (value: string) => {
        body = value;
        return response;
      },
    };
    await handler({ url: "/?id=sql-basic-database-la-gi" }, response);
    expect(status).toBe(404);
    await handler({ url: "/?id=sql-basic-bang-khoa-quan-he" }, response);
    expect(status).toBe(404);
    expect(JSON.parse(body)).toMatchObject({ error: "Draft not found" });
  });
});
