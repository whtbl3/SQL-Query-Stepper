import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { ExerciseDeck, ExerciseRenderer, QueryErrorNote } from "./LessonRenderer";
import { mockGrading, mockRunner } from "./adapters";
import type { SqlExercise } from "./contract";
import { contentIndex } from "./index";

const lesson = contentIndex.lessons.find((item) => item.id === "sql-basic-where");
if (!lesson) throw new Error("Bài 05 is not published");
const exercise = lesson.exercises[0] as SqlExercise;

function render(solved = false) {
  return renderToStaticMarkup(
    <ExerciseRenderer
      exercise={exercise}
      lesson={lesson as never}
      runner={mockRunner}
      grading={mockGrading}
      solved={solved}
    />,
  );
}

describe("Coding Practice of Bài 05", () => {
  it("starts from the runnable customer query and shows no error before anything is run", () => {
    expect(exercise.starter_code).toBe("SELECT customer_id, name, email\nFROM customers;");
    const html = render();
    expect(html).not.toContain('role="alert"');
    expect(html).not.toContain("query-error");
    expect(html).toContain("Bối cảnh:");
    expect(html).toContain("Nhiệm vụ:");
    expect(html).toContain("Hint 1");
    expect(html).toContain("Hint 2");
  });

  it("never asks for ORDER BY, LIMIT or DISTINCT in Bài 05", () => {
    for (const item of lesson.exercises as SqlExercise[]) {
      const text = [item.instructions, item.starter_code, ...item.hints].join(" ");
      expect(text, item.id).not.toMatch(/\b(ORDER BY|LIMIT|OFFSET|DISTINCT)\b/i);
    }
  });

  it("marks a finished exercise", () => {
    expect(render(true)).toContain("Done");
    expect(render(false)).not.toContain("Done");
  });

  it("preserves the approved Practice interface (spec 051)", () => {
    const html = render(true);
    expect(html).toContain('class="practice-status-icon"');
    expect(html).not.toMatch(/[✅❌✓✕]/u);
    expect(html).not.toContain("exercise-view");
    expect(html).not.toContain("data-pane");
    expect(html).toContain('class="exercise-brief"');
    expect(html).toContain('class="exercise-schema"');
    expect(html).toContain('class="exercise-work"');
  });

  it("never ships reference SQL or answers in the page", () => {
    expect(JSON.stringify(contentIndex)).not.toMatch(/reference_sql|expected_output/);
  });
});

describe("query errors say whose fault it is and what to check", () => {
  const html = (error: Parameters<typeof QueryErrorNote>[0]["error"]) =>
    renderToStaticMarkup(<QueryErrorNote error={error} />);

  it("separates the learner's SQL, an unsupported feature and a system fault", () => {
    const sql = html({
      code: "42703",
      kind: "sql",
      message: "Không có cột “price” trong bảng.",
      hint: "Cột giá của bảng products tên là unit_price, không phải price.",
      detail: 'column "price" does not exist',
    });
    expect(sql).toContain("An error in your SQL");
    expect(sql).toContain("What to check: Cột giá của bảng products tên là unit_price");
    expect(sql).toContain("column &quot;price&quot; does not exist");
    expect(html({ code: "QUERY_REJECTED", kind: "unsupported", message: "x" })).toContain(
      "does not support this statement yet",
    );
    const system = html({ code: "RUNNER_UNAVAILABLE", kind: "system", message: "x" });
    expect(system).toContain("A system error, not an error in your SQL");
    expect(system).not.toContain("An error in your SQL");
  });
});

describe("practice is one exercise at a time", () => {
  const deck = (solved: string[]) =>
    renderToStaticMarkup(
      <ExerciseDeck
        exercises={lesson.exercises}
        lesson={lesson as never}
        runner={mockRunner}
        grading={mockGrading}
        solved={new Set(solved)}
        onward={{ href: "#/next", label: "Bài tiếp theo" }}
      />,
    );

  it("opens the first unsolved exercise without a navigation strip or progress counter", () => {
    const html = deck([lesson.exercises[0].id]);
    expect(html).not.toContain("All steps done");
    expect(html).not.toContain("exercise-deck-head");
    const panels = html.match(/<div class="exercise-panel"[^>]*>/g) ?? [];
    expect(panels).toHaveLength(lesson.exercises.length);
    expect(panels[0]).toContain("hidden");
    expect(panels[1]).not.toContain("hidden");
    for (const panel of panels.slice(2)) expect(panel).toContain("hidden");
    expect(html.match(/<section[^>]*data-content-block="exercise"[^>]*hidden=""/g)).toHaveLength(
      lesson.exercises.length - 1,
    );
    expect(html).not.toContain("Practice complete");
  });

  it("shows the summary and the way on once every exercise is right", () => {
    const html = deck(lesson.exercises.map((e) => e.id));
    expect(html).toContain("Practice complete");
    expect(html).toContain('href="#/next"');
    expect(html).toContain("Review the exercises");
  });
});
