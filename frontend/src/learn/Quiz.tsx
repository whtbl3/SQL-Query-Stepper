import { type ReactNode, useState } from "react";
import { LessonBlocks } from "./LessonBlocks";
import { sqlSpans } from "./SqlCode";
import { Inline } from "./bits";
import type { Block, Question } from "./lesson";

/** A lesson's quiz (spec 040, revision 3): one question at a time, with See hint, Skip and
 *  Submit; the why of the picked option after each answer; the score at the end. */
export function Quiz({
  questions,
  intro,
  done,
  onFinish,
  onSkip,
  after,
  complete = null,
}: {
  questions: Question[];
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
  const [submitted, setSubmitted] = useState(false);
  const [hint, setHint] = useState(false);
  const [right, setRight] = useState(0);
  const [finished, setFinished] = useState(false);
  const question = questions[index];
  const last = index + 1 === questions.length;

  function restart() {
    setIndex(0);
    setPicked(null);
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
            Đúng {right}/{questions.length} câu
          </h2>
          <p className="meta">
            {right === questions.length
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
