import { type ReactNode, useState } from "react";
import type { GradingFeedback } from "../content/adapters";
import type { Quiz as FileQuestion } from "../content/contract";
import { LessonBlocks } from "./LessonBlocks";
import { sqlSpans } from "./SqlCode";
import { Inline } from "./bits";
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
  grade?: (question: FileQuestion, optionIds: string[]) => Promise<GradingFeedback>;
  /** A chapter quiz's opening (spec 047), above its first question. */
  intro?: Block[];
  done: boolean;
  onFinish: (right: number) => void;
  onSkip: () => void;
  /** Where to go once the quiz is over (the practice, or the next unit). */
  after: { href: string; label: string };
  /** The unit finished with this quiz: its completion, in place of the way on. */
  complete?: ReactNode;
}) {
  const [index, setIndex] = useState(0);
  const [picked, setPicked] = useState<number | null>(null);
  const [selected, setSelected] = useState<string[]>([]);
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
    setSelected([]);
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
              ? `Đã trả lời ${count}/${count} câu`
              : `Đúng ${right}/${count} câu`}
          </h2>
          <p className="meta">
            {fileQuestions && graded !== count
              ? "Chưa có kết quả chấm tự động cho tất cả câu hỏi."
              : right === count
                ? "Bạn trả lời đúng tất cả."
                : "Đọc lại lời giải thích, hoặc làm lại quiz."}
          </p>
          <div className="quiz-actions">
            {!complete && (
              <a className="btn btn-primary btn-large" href={after.href}>
                {after.label}
              </a>
            )}
            <button type="button" className="btn btn-quiet" onClick={restart}>
              Làm lại quiz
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
              setIndex(index + 1);
              setSelected([]);
              setFeedback(null);
              setSubmitted(false);
            }
            return;
          }
          if (!selected.length || !grade) return;
          setBusy(true);
          let result: GradingFeedback;
          let gradingFailed = false;
          try {
            result = await grade(fileQuestion, selected);
          } catch (error) {
            gradingFailed = true;
            result = {
              status: "unavailable",
              message: `Không thể chấm câu trả lời: ${String(error)}`,
            };
          }
          setBusy(false);
          setFeedback(
            result.status === "unavailable" && !gradingFailed
              ? { ...result, message: fileQuestion.feedback.pending_message }
              : result,
          );
          setSubmitted(true);
          const score = nextQuizScore(right, graded, result);
          setGraded(score.graded);
          setRight(score.right);
          if (last && score.graded === count) onFinish(score.right);
        }}
      >
        <div className="quiz-progress">
          <span className="meta">
            Câu {index + 1}/{count}
          </span>
          {done && <span className="meta">Bạn đã làm xong quiz này.</span>}
        </div>
        <p className="question">{fileQuestion.prompt}</p>
        {fileQuestion.sql && (
          <pre className="quiz-sql">
            <code>{sqlSpans(fileQuestion.sql)}</code>
          </pre>
        )}
        <fieldset className="options" disabled={submitted || busy}>
          <legend className="visually-hidden">Các phương án</legend>
          {fileQuestion.options.map((option) => (
            <label key={option.id} className={selected.includes(option.id) ? "chosen" : ""}>
              <input
                type={fileQuestion.type === "multiple_select" ? "checkbox" : "radio"}
                name="answer"
                checked={selected.includes(option.id)}
                onChange={(event) =>
                  setSelected(
                    fileQuestion.type === "multiple_select"
                      ? event.target.checked
                        ? [...selected, option.id]
                        : selected.filter((id) => id !== option.id)
                      : [option.id],
                  )
                }
              />
              <span>{option.text}</span>
            </label>
          ))}
        </fieldset>
        {feedback && (
          <div
            className={feedback.status === "correct" ? "result-note good" : "result-note bad"}
            aria-live="polite"
          >
            <h3>
              {feedback.status === "correct"
                ? "Đúng rồi"
                : feedback.status === "incorrect"
                  ? "Chưa đúng"
                  : "Chưa thể chấm tự động"}
            </h3>
            <p>{feedback.message}</p>
          </div>
        )}
        <div className="quiz-actions">
          <button
            type="submit"
            className="btn btn-primary"
            disabled={busy || (!submitted && !selected.length)}
          >
            {submitted ? (last ? "Xem kết quả" : "Câu tiếp theo") : "Trả lời"}
          </button>
          <button type="button" className="btn btn-quiet push-end" onClick={onSkip}>
            Bỏ qua quiz
          </button>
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
            Câu {index + 1}/{questions.length}
          </span>
          {done && <span className="meta">Bạn đã làm xong quiz này.</span>}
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
          <legend className="visually-hidden">Các phương án</legend>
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
            Gợi ý: <Inline text={question.hint} />
          </p>
        )}
        {answer && (
          <div
            className={answer.correct ? "result-note good" : "result-note bad"}
            aria-live="polite"
          >
            <h3>{answer.correct ? "Đúng rồi" : "Chưa đúng"}</h3>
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
            {submitted ? (last ? "Xem kết quả" : "Câu tiếp theo") : "Trả lời"}
          </button>
          {question.hint && !submitted && (
            <button
              type="button"
              className="btn"
              onClick={() => setHint(!hint)}
              aria-pressed={hint}
            >
              {hint ? "Ẩn gợi ý" : "Gợi ý"}
            </button>
          )}
          <button type="button" className="btn btn-quiet push-end" onClick={onSkip}>
            Bỏ qua quiz
          </button>
        </div>
      </form>
    </>
  );
}
