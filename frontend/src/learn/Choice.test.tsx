import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { ChoiceExerciseRenderer } from "../content/ChoiceExercise";
import { mockGrading } from "../content/adapters";
import type { ChoiceExercise, FileLesson } from "../content/contract";
import { ChoiceHints, ChoiceInput, answerIsComplete, startingAnswer, toSubmission } from "./Choice";

const options = [
  { id: "a", text: "A" },
  { id: "b", text: "B" },
  { id: "c", text: "C" },
];
const matching = {
  type: "matching",
  prompt: "Ghép?",
  options: [],
  left: [
    { id: "l1", text: "SELECT" },
    { id: "l2", text: "WHERE" },
  ],
  right: [
    { id: "r1", text: "chọn cột" },
    { id: "r2", text: "lọc dòng" },
    { id: "r3", text: "sắp xếp" },
  ],
};
const input = (activity: Parameters<typeof ChoiceInput>[0]["activity"]) =>
  renderToStaticMarkup(
    <ChoiceInput
      activity={activity}
      answer={startingAnswer(activity)}
      onChange={() => {}}
      disabled={false}
      name="q"
    />,
  );

describe("choice inputs", () => {
  it("one answer is a radio group, several are checkboxes", () => {
    const single = input({ type: "multiple_choice", prompt: "?", options });
    expect(single.match(/type="radio"/g)).toHaveLength(3);
    const many = input({ type: "multiple_select", prompt: "?", options });
    expect(many.match(/type="checkbox"/g)).toHaveLength(3);
    expect(many).toContain("Pick every correct option.");
  });

  it("matching keeps the left column and puts the right one in order, a spare item last", () => {
    const html = input(matching);
    expect(html).toContain("SELECT");
    expect(html.match(/class="matching-row"/g)).toHaveLength(2);
    expect(html.match(/class="matching-row spare"/g)).toHaveLength(1);
    expect(html).toContain('draggable="true"');
    expect(html).toContain("Move “chọn cột” down");
  });

  it("an answer is sent as options picked or as each pair", () => {
    expect(answerIsComplete({ optionIds: [] })).toBe(false);
    expect(toSubmission({ optionIds: ["a"] })).toEqual({ optionIds: ["a"] });
    // The right column as authored, paired in order with the left one.
    expect(toSubmission(startingAnswer(matching))).toEqual({ matches: { l1: "r1", l2: "r2" } });
    expect(answerIsComplete(startingAnswer(matching))).toBe(true);
  });

  it("hints are a button until asked for", () => {
    const html = renderToStaticMarkup(<ChoiceHints hints={["Một", "Hai"]} />);
    expect(html).toContain("Show hint");
    expect(html).not.toContain("Một");
    expect(renderToStaticMarkup(<ChoiceHints hints={[]} />)).toBe("");
  });
});

describe("a choice exercise in the practice", () => {
  const exercise: ChoiceExercise = {
    id: "ex-match",
    title: "Ghép mệnh đề",
    difficulty: "easy",
    hints: ["WHERE lọc dòng."],
    ...matching,
    type: "matching",
  } as ChoiceExercise;
  const lesson = { id: "sql-test" } as FileLesson;

  it("is an exercise card with its kind, its inputs and a submit, never an answer", () => {
    const html = renderToStaticMarkup(
      <ChoiceExerciseRenderer exercise={exercise} lesson={lesson} grading={mockGrading} />,
    );
    expect(html).toContain('data-content-block="exercise"');
    expect(html).toContain('data-exercise-type="matching"');
    expect(html).toContain("Match the pairs");
    expect(html).toContain("Submit");
    expect(html).toContain("Show hint");
    expect(html).not.toMatch(/correct|explanation/);
  });

  it("a solved one offers the way on", () => {
    const html = renderToStaticMarkup(
      <ChoiceExerciseRenderer
        exercise={exercise}
        lesson={lesson}
        grading={mockGrading}
        solved
        next={{ label: "Tiếp tục →", go: () => {} }}
      />,
    );
    expect(html).toContain("Done");
    expect(html).toContain("Tiếp tục →");
  });
});
