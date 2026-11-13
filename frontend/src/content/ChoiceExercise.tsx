import { useState } from "react";
import {
  type ChoiceAnswer,
  ChoiceHints,
  ChoiceInput,
  ChoicePrompt,
  answerIsComplete,
  startingAnswer,
  toSubmission,
} from "../learn/Choice";
import { PracticeStatusIcon } from "./PracticeStatusIcon";
import type { GradingEngine } from "./adapters";
import type { ChoiceExercise, FileLesson } from "./contract";

const DIFFICULTY = { easy: "Easy", medium: "Medium", hard: "Hard" } as const;
const KIND = {
  multiple_choice: "Pick one answer",
  multiple_select: "Pick several answers",
  matching: "Match the pairs",
} as const;

/** A practice exercise answered by choosing or pairing: the same card, verdict and way on as
 *  an SQL exercise, graded on the server like a quiz question (the answer never ships). */
export function ChoiceExerciseRenderer({
  exercise,
  lesson,
  grading,
  onSolved,
  solved = false,
  hidden = false,
  next,
}: {
  exercise: ChoiceExercise;
  lesson: FileLesson;
  grading: GradingEngine;
  onSolved?: (exerciseId: string) => void;
  solved?: boolean;
  hidden?: boolean;
  next?: { label: string; go: () => void };
}) {
  const [answer, setAnswer] = useState<ChoiceAnswer>(() => startingAnswer(exercise));
  const [status, setStatus] = useState<"correct" | "incorrect" | "unavailable" | "">("");
  const [feedback, setFeedback] = useState("");
  const [checking, setChecking] = useState(false);
  const submitted = status !== "";
  const submit = async () => {
    if (checking || !answerIsComplete(answer)) return;
    setChecking(true);
    try {
      const result = await grading.validateSubmission({
        lessonId: lesson.id,
        activityId: exercise.id,
        ...toSubmission(answer),
      });
      setStatus(result.status);
      setFeedback(result.message);
      if (result.status === "correct") onSolved?.(exercise.id);
    } catch (error) {
      setStatus("unavailable");
      setFeedback(
        `A system error, not yours: ${error instanceof Error ? error.message : String(error)} Try submitting again later.`,
      );
    } finally {
      setChecking(false);
    }
  };
  return (
    <section
      className="exercise choice-exercise"
      aria-labelledby={`${exercise.id}-title`}
      data-content-block="exercise"
      data-exercise-type={exercise.type}
      data-solved={solved || undefined}
      hidden={hidden}
    >
      <form
        className="choice-card"
        onSubmit={(event) => {
          event.preventDefault();
          void submit();
        }}
      >
        <header className="exercise-head">
          <h3 id={`${exercise.id}-title`}>{exercise.title}</h3>
          <p className="exercise-tags">
            <span className="exercise-tag kind">{KIND[exercise.type]}</span>
            <span className={`exercise-tag level-${exercise.difficulty}`}>
              {DIFFICULTY[exercise.difficulty]}
            </span>
            {solved && (
              <span className="exercise-tag done">
                <PracticeStatusIcon /> Done
              </span>
            )}
          </p>
        </header>
        <ChoicePrompt activity={exercise} />
        <ChoiceInput
          activity={exercise}
          answer={answer}
          onChange={(value) => {
            setAnswer(value);
            // A changed answer is a new attempt: the last verdict no longer speaks for it.
            if (status && status !== "correct") {
              setStatus("");
              setFeedback("");
            }
          }}
          disabled={checking || status === "correct"}
          name={exercise.id}
        />
        {status !== "correct" && <ChoiceHints hints={exercise.hints} />}
        {feedback && (
          <output className="exercise-verdict choice-verdict" data-grading-status={status}>
            <strong>
              <span className="exercise-verdict-icon" aria-hidden="true">
                <PracticeStatusIcon state={status || "unavailable"} />
              </span>
              {status === "correct"
                ? "Correct"
                : status === "incorrect"
                  ? "Not quite"
                  : "Not graded"}
            </strong>
            <span>{feedback}</span>
          </output>
        )}
        <div className="choice-actions">
          {status === "correct" || (solved && !submitted) ? (
            next && (
              <button type="button" className="btn btn-primary" onClick={next.go}>
                {next.label}
              </button>
            )
          ) : status === "incorrect" ? (
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => {
                setStatus("");
                setFeedback("");
              }}
            >
              Try again
            </button>
          ) : (
            <button
              type="submit"
              className="btn btn-primary"
              disabled={checking || !answerIsComplete(answer)}
            >
              {checking ? "Checking…" : "Submit"}
            </button>
          )}
        </div>
      </form>
    </section>
  );
}
