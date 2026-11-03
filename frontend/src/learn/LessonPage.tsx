import { useCallback, useEffect, useRef, useState } from "react";
import { Stepper, type StepperRan, type StepperRequest } from "../App";
import { checkAnswer } from "../api";
import { clauseOf } from "../clause";
import { Check, Title } from "./bits";
import { courseById, courseLessons, isRunnable, lessonById, sectionOf } from "./curriculum";
import { type Feedback, feedbackFor, rowText } from "./feedback";
import {
  CONTENT,
  KIND_NAMES,
  type LessonContent,
  type PracticeContent,
  type Question,
  type QuizContent,
} from "./lesson";
import { type Progress, markDone, visit } from "./progress";
import { courseHref, hrefOf, lessonHref } from "./router";

type Update = (change: (p: Progress) => Progress) => void;
type Run = ((sql: string) => void) | undefined;

function SqlBlock({ sql, caption, onRun }: { sql: string; caption?: string; onRun: Run }) {
  return (
    <figure className="sql-block">
      <pre>
        <code>{sql}</code>
      </pre>
      {(caption || onRun) && (
        <figcaption>
          {caption && <span>{caption}</span>}
          {onRun && (
            <button type="button" className="btn btn-small" onClick={() => onRun(sql)}>
              Run in Stepper
            </button>
          )}
        </figcaption>
      )}
    </figure>
  );
}

/** One multiple-choice question; `onCorrect` fires when it is answered right. */
function QuestionCard({
  question,
  name,
  onRun,
  onCorrect,
}: { question: Question; name: string; onRun: Run; onCorrect?: () => void }) {
  const [picked, setPicked] = useState<number | null>(null);
  const [checked, setChecked] = useState<number | null>(null);
  const answer = checked !== null ? question.options[checked] : null;
  return (
    <form
      className="question-card"
      onSubmit={(e) => {
        e.preventDefault();
        if (picked === null) return;
        setChecked(picked);
        if (question.options[picked].correct) onCorrect?.();
      }}
    >
      <p className="question">{question.question}</p>
      {question.sql && <SqlBlock sql={question.sql} onRun={onRun} />}
      <fieldset className="options">
        <legend className="visually-hidden">Answers</legend>
        {question.options.map((option, i) => (
          <label key={option.text} className={picked === i ? "chosen" : undefined}>
            <input
              type="radio"
              name={name}
              checked={picked === i}
              onChange={() => {
                setPicked(i);
                setChecked(null);
              }}
            />
            <span>{option.text}</span>
          </label>
        ))}
      </fieldset>
      <button type="submit" className="btn btn-primary" disabled={picked === null}>
        Check answer
      </button>
      {answer && (
        <div className={answer.correct ? "result-note good" : "result-note bad"} aria-live="polite">
          <h3>{answer.correct ? "Correct" : "Not quite"}</h3>
          <p>{answer.why}</p>
          {!answer.correct && <p className="meta">Pick another answer and check again.</p>}
        </div>
      )}
    </form>
  );
}

function LessonBody({ content, onRun }: { content: LessonContent; onRun: Run }) {
  return (
    <div className="lesson-body">
      {content.blocks.map((block, i) =>
        "sql" in block ? (
          <SqlBlock key={block.sql} sql={block.sql} caption={block.caption} onRun={onRun} />
        ) : "check" in block ? (
          <div key={block.check.question} className="self-check">
            <h2>Check yourself</h2>
            <QuestionCard question={block.check} name={`check-${i}`} onRun={onRun} />
          </div>
        ) : (
          <p key={block.text}>{block.text}</p>
        ),
      )}
    </div>
  );
}

function QuizBody({
  content,
  done,
  onRun,
  onDone,
}: { content: QuizContent; done: boolean; onRun: Run; onDone: () => void }) {
  const [right, setRight] = useState<Set<number>>(new Set());
  return (
    <div className="lesson-body">
      {done && <p className="meta">You finished this quiz before.</p>}
      {content.questions.map((q, i) => (
        <QuestionCard
          key={q.question}
          question={q}
          name={`quiz-${i}`}
          onRun={onRun}
          onCorrect={() =>
            setRight((was) => {
              const next = new Set(was).add(i);
              if (next.size === content.questions.length) onDone();
              return next;
            })
          }
        />
      ))}
      <p className="meta">
        {right.size} of {content.questions.length} answered correctly
      </p>
    </div>
  );
}

type CheckState =
  | { state: "idle" }
  | { state: "running" }
  | { state: "error"; message: string }
  | { state: "done"; feedback: Feedback };

function FeedbackView({ feedback, hint }: { feedback: Feedback; hint?: string }) {
  return (
    <div className={feedback.correct ? "result-note good" : "result-note bad"} aria-live="polite">
      <h3>{feedback.title}</h3>
      {feedback.lines.map((line) => (
        <p key={line}>{line}</p>
      ))}
      {feedback.samples.map((sample) => (
        <div key={sample.label} className="sample">
          <p className="meta">
            {sample.label} ({sample.columns.join(", ")}):
          </p>
          <ul>
            {sample.rows.map((row) => (
              <li key={rowText(row)}>
                <code>{rowText(row)}</code>
              </li>
            ))}
          </ul>
        </div>
      ))}
      {!feedback.correct && (
        <p className="meta">Step through your query in the Stepper to see where its rows differ.</p>
      )}
      {!feedback.correct && hint && <p className="hint-line">Hint: {hint}</p>}
    </div>
  );
}

function PracticeBody({
  content,
  done,
  check,
  onCheck,
}: { content: PracticeContent; done: boolean; check: CheckState; onCheck: () => void }) {
  return (
    <div className="lesson-body">
      <p className="question">{content.task}</p>
      <p className="meta">
        Tables: {content.tables.join(", ")}. Write your query in the editor on the right
        {content.ordered ? "; the order of the rows counts" : ""}.
      </p>
      <button
        type="button"
        className="btn btn-primary"
        onClick={onCheck}
        disabled={check.state === "running"}
      >
        {check.state === "running" ? "Checking…" : "Check my query"}
      </button>
      {check.state === "error" && (
        <div className="result-note bad" role="alert">
          <h3>Your query did not run</h3>
          <p>{check.message}</p>
          <p className="meta">The Stepper shows the same error. Fix the query and check again.</p>
        </div>
      )}
      {check.state === "done" && <FeedbackView feedback={check.feedback} hint={content.hint} />}
      {done && check.state === "idle" && <p className="meta">You solved this before.</p>}
    </div>
  );
}

/** A lesson (spec 040): the lesson on the left, the Stepper beside it. */
export function LessonPage({
  lessonId,
  progress,
  update,
}: { lessonId: string; progress: Progress; update: Update }) {
  const lesson = lessonById(lessonId);
  const content = CONTENT[lessonId];
  const done = progress.done.includes(lessonId);

  const [request, setRequest] = useState<StepperRequest | null>(null);
  const nonce = useRef(0);
  const sql = useRef("");
  const [check, setCheck] = useState<CheckState>({ state: "idle" });
  const awaiting = useRef<PracticeContent | null>(null);

  const ask = useCallback((query: string, run: boolean) => {
    nonce.current += 1;
    setRequest({ sql: query, run, nonce: nonce.current });
  }, []);

  useEffect(() => {
    if (lesson) update((p) => visit(p, lesson.id));
  }, [lesson, update]);

  // A practice lesson opens with its starting query in the editor; nothing runs yet.
  useEffect(() => {
    setCheck({ state: "idle" });
    awaiting.current = null;
    if (content?.kind === "practice") ask(content.starter ?? "", false);
  }, [content, ask]);

  const onRan = useCallback(
    (ran: StepperRan) => {
      const exercise = awaiting.current;
      if (!exercise) return;
      awaiting.current = null;
      if (!ran.ok) {
        setCheck({ state: "error", message: ran.error?.message ?? "" });
        return;
      }
      checkAnswer(ran.sql, exercise.reference, exercise.ordered ?? false)
        .then((result) => {
          setCheck({ state: "done", feedback: feedbackFor(result) });
          if (result.correct) update((p) => markDone(p, lessonId));
        })
        .catch((e: unknown) =>
          setCheck({ state: "error", message: e instanceof Error ? e.message : String(e) }),
        );
    },
    [lessonId, update],
  );

  if (!lesson) {
    return (
      <main className="ui page">
        <h1>No such lesson</h1>
        <p>
          <a href={hrefOf({ name: "home" })}>All courses</a>
        </p>
      </main>
    );
  }

  const course = courseById(lesson.course);
  const section = sectionOf(lesson);
  const lessons = courseLessons(lesson.course);
  const at = lessons.findIndex((l) => l.id === lesson.id);
  const previous = at > 0 ? lessons[at - 1] : null;
  const next = at + 1 < lessons.length ? lessons[at + 1] : null;
  const runs = isRunnable(lesson);
  const run: Run = runs ? (query) => ask(query, true) : undefined;
  const finish = () => update((p) => markDone(p, lesson.id));

  return (
    <main className={runs ? "lesson" : "lesson solo"}>
      <article className="lesson-column ui" aria-labelledby="lesson-title">
        <header className="lesson-head">
          <nav className="crumbs" aria-label="Breadcrumb">
            <a href={courseHref(lesson.course)}>{course?.title}</a>
            <span aria-hidden="true">/</span>
            <span>{section?.title}</span>
          </nav>
          <h1 id="lesson-title">
            <Title text={lesson.title} />
          </h1>
          <div className="lesson-meta">
            <span className={`kind-tag kind-${lesson.kind}`}>{KIND_NAMES[lesson.kind]}</span>
            <span className="meta">
              {lesson.number} of {lessons.length}
            </span>
            {lesson.clause && lesson.clause !== "beyond" && (
              <code
                className="clause-tag"
                style={{ color: `var(${clauseOf(lesson.clause).colorVar})` }}
              >
                {clauseOf(lesson.clause).keyword}
              </code>
            )}
            {done && (
              <span className="state done">
                <Check /> Done
              </span>
            )}
          </div>
        </header>

        {!content ? (
          <div className="empty-note">
            <h2>No content yet</h2>
            <p>This lesson is in the outline, but it has not been written yet.</p>
            {runs ? (
              <p className="meta">You can still run your own queries in the Stepper.</p>
            ) : lesson.kind === "practice" ? (
              <p className="meta">Practice is not available yet: only SELECT queries run here.</p>
            ) : null}
          </div>
        ) : content.kind === "lesson" ? (
          <LessonBody content={content} onRun={run} />
        ) : content.kind === "quiz" ? (
          <QuizBody key={lesson.id} content={content} done={done} onRun={run} onDone={finish} />
        ) : (
          <PracticeBody
            content={content}
            done={done}
            check={check}
            onCheck={() => {
              awaiting.current = content;
              setCheck({ state: "running" });
              ask(sql.current, true);
            }}
          />
        )}

        <nav className="lesson-nav" aria-label="Lessons">
          {previous ? (
            <a className="btn btn-quiet" href={lessonHref(previous.id)}>
              Previous
            </a>
          ) : (
            <span />
          )}
          {content?.kind === "lesson" && !done && (
            <button type="button" className="btn" onClick={finish}>
              Mark as done
            </button>
          )}
          {next ? (
            <a
              className="btn btn-primary"
              href={lessonHref(next.id)}
              onClick={() => {
                if (content?.kind === "lesson") finish();
              }}
            >
              <span className="btn-label">
                Next: <Title text={next.title} />
              </span>
            </a>
          ) : (
            <a className="btn btn-primary" href={courseHref(lesson.course)}>
              Back to the course
            </a>
          )}
        </nav>
      </article>

      {runs && (
        <div className="lesson-stepper">
          <Stepper
            embedded
            request={request}
            onSqlChange={(value) => {
              sql.current = value;
            }}
            onRan={onRan}
          />
        </div>
      )}
    </main>
  );
}
