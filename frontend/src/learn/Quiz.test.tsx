import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { contentIndex } from "../content/index";
import { Quiz, nextQuizScore } from "./Quiz";

const shared = {
  done: false,
  onFinish: () => {},
  onSkip: () => {},
  after: { href: "/#/lesson/basic-02/learn", label: "Bài tiếp theo" },
};

describe("shared lesson Quiz", () => {
  it("counts graded answers without treating an unavailable result as correct", () => {
    const first = nextQuizScore(0, 0, { status: "correct", message: "Đúng" });
    const second = nextQuizScore(first.right, first.graded, {
      status: "incorrect",
      message: "Sai",
    });
    expect(second).toEqual({ right: 1, graded: 2 });
    expect(
      nextQuizScore(second.right, second.graded, { status: "unavailable", message: "Chưa chấm" }),
    ).toEqual({ right: 1, graded: 2 });
  });
  it("retains the legacy single-question layout and controls", () => {
    const html = renderToStaticMarkup(
      <Quiz
        {...shared}
        questions={[
          {
            question: "Câu đầu",
            options: [
              { text: "Đúng", correct: true, why: "Giải thích" },
              { text: "Sai", why: "Giải thích" },
            ],
          },
          {
            question: "Câu sau",
            options: [
              { text: "Có", correct: true, why: "Giải thích" },
              { text: "Không", why: "Giải thích" },
            ],
          },
        ]}
      />,
    );
    expect(html).toContain("Question 1/2");
    expect(html).toContain("Câu đầu");
    expect(html).not.toContain("Câu sau");
    expect(html).toContain("Answer");
    expect(html).toContain("Skip quiz");
  });

  it("shows one file question at a time using the same card without exposing private answers", () => {
    const lesson = contentIndex.lessons[0];
    const questions = [
      lesson.quizzes[0],
      { ...lesson.quizzes[0], id: "test-second", prompt: "Câu hỏi tiếp theo" },
    ];
    const html = renderToStaticMarkup(
      <Quiz
        {...shared}
        questions={[]}
        fileQuestions={questions}
        grade={async () => ({ status: "unavailable", message: "Chưa chấm" })}
      />,
    );
    expect(html).toContain("Question 1/2");
    expect(html).toContain(lesson.quizzes[0].prompt);
    expect(html).not.toContain("Câu hỏi tiếp theo");
    expect(html).toContain('class="quiz-card"');
    expect(html).not.toContain("content-quiz");
    expect(html).not.toMatch(/correct_option_ids|reference_sql/);
  });
});
