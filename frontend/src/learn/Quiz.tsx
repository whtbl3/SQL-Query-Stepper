import { type ReactNode, useState } from "react";
import type { GradingFeedback } from "../content/adapters";
import type { Quiz as FileQuestion } from "../content/contract";
import {
  type ChoiceAnswer,
  ChoiceHints,
  ChoiceInput,
  ChoicePrompt,
  answerIsComplete,
  startingAnswer,
  toSubmission,
} from "./Choice";
import { LessonBlocks } from "./LessonBlocks";
import { sqlSpans } from "./SqlCode";
import { Inline, Ticks } from "./bits";
import type { Block, Question } from "./lesson";

export function nextQuizScore(right: number, graded: number, feedback: GradingFeedback) {
  return {
    right: right + (feedback.status === "correct" ? 1 : 0),
    graded: graded + (feedback.status === "unavailable" ? 0 : 1),
  };
}

/** A lesson's quiz (spec 040, revision 3): one question at a time, with See hint, Skip and
 *  Submit; the why of the picked option after each answer; the score at the end. */
export function Quiz({
  questions,
  fileQuestions,
  grade,
  intro,
  done,
  onFinish,
  onSkip,
  after,
  complete = null,
}: {
  questions: Question[];
  /** Public file questions; correct answers stay on the grading service. */
  fileQuestions?: FileQuestion[];
  grade?: (
    question: FileQuestion,
    answer: ReturnType<typeof toSubmission>,
  ) => Promise<GradingFeedback>;
  /** A chapter quiz's opening (spec 047), above its first question. */
  intro?: Block[];
  done: boolean;
  onFinish: (right: number) => void;
  /** Left out where the quiz must be answered before the practice (a file lesson). */
  onSkip?: () => void;
  /** Where to go once the quiz is over (the practice, or the next unit). */
  after: { href: string; label: string };
  /** The unit finished with this quiz: its completion, in place of the way on. */
  complete?: ReactNode;
}) {
  const [index, setIndex] = useState(0);
  const [picked, setPicked] = useState<number | null>(null);
  // A file question's answer: picked options, or pairs (matching).
  const [choice, setChoice] = useState<ChoiceAnswer>(() =>
    fileQuestions?.[0] ? startingAnswer(fileQuestions[0]) : { optionIds: [] },
  );
  // Questions already scored: a retry is for learning, the first answer is the score.
  const [scored, setScored] = useState<ReadonlySet<number>>(new Set());
  const [feedback, setFeedback] = useState<GradingFeedback | null>(null);
  const [graded, setGraded] = useState(0);
  const [busy, setBusy] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [hint, setHint] = useState(false);
  const [right, setRight] = useState(0);
  const [finished, setFinished] = useState(false);
  const count = fileQuestions?.length ?? questions.length;
  const question = questions[index];
  const fileQuestion = fileQuestions?.[index];
  const last = index + 1 === count;

  function restart() {
    setIndex(0);
    setPicked(null);
    setChoice(fileQuestions?.[0] ? startingAnswer(fileQuestions[0]) : { optionIds: [] });
    setScored(new Set());
    setFeedback(null);
    setGraded(0);
    setSubmitted(false);
    setHint(false);
    setRight(0);
    setFinished(false);
  }

  if (finished) {
    return (
      <>
        <div className="quiz-card" aria-live="polite">
          <h2>
            {fileQuestions && graded !== count
              ? `Answered ${count}/${count} questions`
              : `${right}/${count} correct`}
          </h2>
          <p className="meta">
            {fileQuestions && graded !== count
              ? "Not every question could be graded automatically."
              : right === count
                ? "You got every question right."
                : "Read the explanations again, or retake the quiz."}
          </p>
          <div className="quiz-actions">
            {!complete && (
              <a className="btn btn-primary btn-large" href={after.href}>
                {after.label}
              </a>
            )}
            <button type="button" className="btn btn-quiet" onClick={restart}>
              Retake quiz
            </button>
          </div>
        </div>
        {complete}
      </>
    );
  }

  if (fileQuestion) {
    return (
      <form
        className="quiz-card"
        onSubmit={async (event) => {
          event.preventDefault();
          if (busy) return;
          if (submitted) {
            if (last) setFinished(true);
            else {
              const nextQuestion = fileQuestions?.[index + 1];
              setIndex(index + 1);
              setChoice(nextQuestion ? startingAnswer(nextQuestion) : { optionIds: [] });
              setFeedback(null);
              setSubmitted(false);
            }
            return;
          }
          if (!answerIsComplete(choice) || !grade) return;
          setBusy(true);
          let result: GradingFeedback;
          let gradingFailed = false;
          try {
            result = await grade(fileQuestion, toSubmission(choice));
          } catch (error) {
            gradingFailed = true;
            result = {
              status: "unavailable",
              message: `Could not grade the answer: ${String(error)}`,
            };
          }
          setBusy(false);
          setFeedback(
            result.status === "unavailable" && !gradingFailed
              ? { ...result, message: fileQuestion.feedback.pending_message }
              : result,
          );
          setSubmitted(true);
          // Only the first graded answer to a question counts; a retry does not add to it.
          if (scored.has(index) || result.status === "unavailable") return;
          setScored(new Set(scored).add(index));
          const score = nextQuizScore(right, graded, result);
          setGraded(score.graded);
          setRight(score.right);
          if (last && score.graded === count) onFinish(score.right);
        }}
      >
        <div className="quiz-progress">
          <span className="meta">
            Question {index + 1}/{count}
          </span>
          {done && <span className="meta">You finished this quiz.</span>}
        </div>
        <ChoicePrompt activity={fileQuestion} />
        <ChoiceInput
          key={fileQuestion.id}
          activity={fileQuestion}
          answer={choice}
          onChange={setChoice}
          disabled={submitted || busy}
          name={fileQuestion.id}
        />
        {!submitted && (
          <ChoiceHints key={`${fileQuestion.id}-hints`} hints={fileQuestion.hints ?? []} />
        )}
        {feedback && (
          <div
            className={feedback.status === "correct" ? "result-note good" : "result-note bad"}
            aria-live="polite"
          >
            <h3>
              {feedback.status === "correct"
                ? "Correct"
                : feedback.status === "incorrect"
                  ? "Not quite"
                  : "Could not grade automatically"}
            </h3>
            <p>
              <Ticks text={feedback.message} />
            </p>
          </div>
        )}
        <div className="quiz-actions">
          <button
            type="submit"
            className="btn btn-primary"
            disabled={busy || (!submitted && !answerIsComplete(choice))}
          >
            {submitted ? (last ? "See results" : "Next question") : "Answer"}
          </button>
          {/* A wrong answer can be tried again, the choice kept to change. */}
          {submitted && feedback?.status === "incorrect" && (
            <button
              type="button"
              className="btn"
              onClick={() => {
                setSubmitted(false);
                setFeedback(null);
              }}
            >
              Try again
            </button>
          )}
          {onSkip && (
            <button type="button" className="btn btn-quiet push-end" onClick={onSkip}>
              Skip quiz
            </button>
          )}
        </div>
      </form>
    );
  }

  const answer = submitted && picked !== null ? question.options[picked] : null;
  return (
    <>
      {intro && index === 0 && !submitted && (
        <div className="unit-intro">
          <LessonBlocks blocks={intro} />
        </div>
      )}
      <form
        className="quiz-card"
        onSubmit={(e) => {
          e.preventDefault();
          if (submitted) {
            if (last) {
              setFinished(true);
              return;
            }
            setIndex(index + 1);
            setPicked(null);
            setSubmitted(false);
            setHint(false);
            return;
          }
          if (picked === null) return;
          setSubmitted(true);
          const nextRight = right + (question.options[picked].correct ? 1 : 0);
          setRight(nextRight);
          if (last) onFinish(nextRight);
        }}
      >
        <div className="quiz-progress">
          <span className="meta">
            Question {index + 1}/{questions.length}
          </span>
          {done && <span className="meta">You finished this quiz.</span>}
        </div>
        {question.from && <p className="question-from">{question.from}</p>}
        <p className="question">
          <Inline text={question.question} />
        </p>
        {question.text && (
          <p className="question-more">
            <Inline text={question.text} />
          </p>
        )}
        {question.sql && (
          <pre className="quiz-sql">
            <code>{sqlSpans(question.sql)}</code>
          </pre>
        )}
        {question.blocks && <LessonBlocks blocks={question.blocks} />}
        <fieldset className="options" disabled={submitted}>
          <legend className="visually-hidden">Options</legend>
          {question.options.map((option, i) => {
            const mark = submitted
              ? option.correct
                ? " is-right"
                : i === picked
                  ? " is-wrong"
                  : ""
              : "";
            return (
              <label key={option.text} className={`${picked === i ? "chosen" : ""}${mark}`}>
                <input
                  type="radio"
                  name="answer"
                  checked={picked === i}
                  onChange={() => setPicked(i)}
                />
                <span>
                  <Inline text={option.text} />
                </span>
              </label>
            );
          })}
        </fieldset>
        {hint && question.hint && !submitted && (
          <p className="hint-line">
            Hint: <Inline text={question.hint} />
          </p>
        )}
        {answer && (
          <div
            className={answer.correct ? "result-note good" : "result-note bad"}
            aria-live="polite"
          >
            <h3>{answer.correct ? "Correct" : "Not quite"}</h3>
            <p>
              <Inline text={answer.why} />
            </p>
          </div>
        )}
        <div className="quiz-actions">
          <button
            type="submit"
            className="btn btn-primary"
            disabled={!submitted && picked === null}
          >
            {submitted ? (last ? "See results" : "Next question") : "Answer"}
          </button>
          {question.hint && !submitted && (
            <button
              type="button"
              className="btn"
              onClick={() => setHint(!hint)}
              aria-pressed={hint}
            >
              {hint ? "Hide hint" : "Hint"}
            </button>
          )}
          {onSkip && (
            <button type="button" className="btn btn-quiet push-end" onClick={onSkip}>
              Skip quiz
            </button>
          )}
        </div>
      </form>
    </>
  );
}
