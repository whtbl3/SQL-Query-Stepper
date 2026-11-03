import { useCallback, useEffect, useRef, useState } from "react";
import { Stepper, type StepperRan, type StepperRequest } from "../App";
import { checkAnswer } from "../api";
import { hasPractice, topicById } from "./curriculum";
import { type Feedback, feedbackFor, rowText } from "./feedback";
import { LESSONS, PART_NAMES, type PracticePart, type QuizPart, type TheoryPart } from "./lesson";
import { type Progress, markDone, visit } from "./progress";
import { hrefOf } from "./router";

type Update = (change: (p: Progress) => Progress) => void;

function Tick() {
  return (
    <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
      <path d="M3 8.5l3 3 7-7" fill="none" stroke="currentColor" strokeWidth="2" />
    </svg>
  );
}

function SqlBlock({
  sql,
  caption,
  onRun,
}: { sql: string; caption?: string; onRun?: (sql: string) => void }) {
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

function Theory({ part, onRun }: { part: TheoryPart; onRun?: (sql: string) => void }) {
  return (
    <div className="part-body">
      {part.blocks.map((block) =>
        "sql" in block ? (
          <SqlBlock key={block.sql} sql={block.sql} caption={block.caption} onRun={onRun} />
        ) : (
          <p key={block.text}>{block.text}</p>
        ),
      )}
    </div>
  );
}

function Quiz({
  part,
  done,
  onCorrect,
  onRun,
}: {
  part: QuizPart;
  done: boolean;
  onCorrect: () => void;
  onRun?: (sql: string) => void;
}) {
  const [picked, setPicked] = useState<number | null>(null);
  const [checked, setChecked] = useState<number | null>(null);
  const answer = checked !== null ? part.options[checked] : null;
  return (
    <form
      className="part-body"
      onSubmit={(e) => {
        e.preventDefault();
        if (picked === null) return;
        setChecked(picked);
        if (part.options[picked].correct) onCorrect();
      }}
    >
      <p className="question">{part.question}</p>
      {part.sql && <SqlBlock sql={part.sql} onRun={onRun} />}
      <fieldset className="options">
        <legend className="visually-hidden">Answers</legend>
        {part.options.map((option, i) => (
          <label key={option.text} className={picked === i ? "chosen" : undefined}>
            <input
              type="radio"
              name="quiz"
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
          {!answer.correct && <p className="muted">Pick another answer and check again.</p>}
        </div>
      )}
      {done && !answer && <p className="muted">You answered this correctly before.</p>}
    </form>
  );
}

type CheckState =
  | { state: "idle" }
  | { state: "running" }
  | { state: "error"; kind: string; message: string }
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
          <p className="muted">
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
        <p className="muted">
          Step through your query in the Stepper to see where its rows differ.
        </p>
      )}
      {!feedback.correct && hint && <p className="hint-line">Hint: {hint}</p>}
    </div>
  );
}

function Practice({
  part,
  done,
  check,
  onCheck,
}: {
  part: PracticePart;
  done: boolean;
  check: CheckState;
  onCheck: () => void;
}) {
  return (
    <div className="part-body">
      <p className="question">{part.task}</p>
      <p className="muted">
        Tables: {part.tables.join(", ")}. Write your query in the editor on the right
        {part.ordered ? "; the order of the rows counts" : ""}.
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
          <p className="muted">The Stepper shows the same error. Fix the query and check again.</p>
        </div>
      )}
      {check.state === "done" && <FeedbackView feedback={check.feedback} hint={part.hint} />}
      {done && check.state === "idle" && <p className="muted">You solved this before.</p>}
    </div>
  );
}

/** A lesson (spec 040): its parts on the left, the Stepper beside them. */
export function LessonPage({
  topicId,
  part,
  progress,
  update,
}: {
  topicId: string;
  part: number;
  progress: Progress;
  update: Update;
}) {
  const topic = topicById(topicId);
  const lesson = LESSONS[topicId];
  const current = lesson?.parts[part];
  const done = progress.done[topicId] ?? [];

  const [request, setRequest] = useState<StepperRequest | null>(null);
  const nonce = useRef(0);
  const sql = useRef("");
  const [check, setCheck] = useState<CheckState>({ state: "idle" });
  const awaiting = useRef<PracticePart | null>(null);

  const ask = useCallback((query: string, run: boolean) => {
    nonce.current += 1;
    setRequest({ sql: query, run, nonce: nonce.current });
  }, []);

  useEffect(() => {
    if (lesson && current) update((p) => visit(p, topicId, part));
  }, [lesson, current, topicId, part, update]);

  // A practice part opens with its starting query in the editor; nothing runs yet.
  useEffect(() => {
    setCheck({ state: "idle" });
    awaiting.current = null;
    if (current?.kind === "practice") ask(current.starter ?? "", false);
  }, [current, ask]);

  const onRan = useCallback(
    (ran: StepperRan) => {
      const exercise = awaiting.current;
      if (!exercise) return;
      awaiting.current = null;
      if (!ran.ok) {
        setCheck({
          state: "error",
          kind: ran.error?.kind ?? "error",
          message: ran.error?.message ?? "",
        });
        return;
      }
      checkAnswer(ran.sql, exercise.reference, exercise.ordered ?? false)
        .then((result) => {
          setCheck({ state: "done", feedback: feedbackFor(result) });
          if (result.correct) update((p) => markDone(p, topicId, part));
        })
        .catch((e: unknown) =>
          setCheck({
            state: "error",
            kind: "error",
            message: e instanceof Error ? e.message : String(e),
          }),
        );
    },
    [part, topicId, update],
  );

  if (!topic) {
    return (
      <main className="lesson-missing wf">
        <h1>No such topic</h1>
        <p>
          <a href={hrefOf({ name: "map", topic: null })}>Back to the knowledge map</a>
        </p>
      </main>
    );
  }

  if (!lesson || !current) {
    return (
      <main className="lesson-missing wf">
        <p className="muted">{topic.title}</p>
        <h1>No content yet</h1>
        <p>This topic is on the map, but its lesson has not been written yet.</p>
        <p>
          <a href={hrefOf({ name: "map", topic: topic.id })}>Back to the knowledge map</a>
        </p>
      </main>
    );
  }

  const runs = hasPractice(topic);
  const run = runs ? (query: string) => ask(query, true) : undefined;
  const next = part + 1 < lesson.parts.length ? part + 1 : null;

  return (
    <main className={runs ? "lesson" : "lesson solo"}>
      <article className="lesson-column wf" aria-labelledby="lesson-title">
        <a className="back" href={hrefOf({ name: "map", topic: topic.id })}>
          Knowledge map
        </a>
        <h1 id="lesson-title">{topic.title}</h1>
        <ol className="part-strip" aria-label="Parts">
          {lesson.parts.map((p, i) => (
            <li key={p.title}>
              <a
                href={hrefOf({ name: "lesson", topic: topic.id, part: i })}
                aria-current={i === part ? "step" : undefined}
                className={done.includes(i) ? "done" : undefined}
              >
                <span>
                  {i + 1} {PART_NAMES[p.kind]}
                </span>
                {done.includes(i) && (
                  <>
                    <Tick />
                    <span className="visually-hidden">done</span>
                  </>
                )}
              </a>
            </li>
          ))}
        </ol>

        <section className={`part part-${current.kind}`} aria-labelledby="part-title">
          <h2 id="part-title">{current.title}</h2>
          {current.kind === "theory" && <Theory part={current} onRun={run} />}
          {current.kind === "quiz" && (
            <Quiz
              key={`${topic.id}-${part}`}
              part={current}
              done={done.includes(part)}
              onRun={run}
              onCorrect={() => update((p) => markDone(p, topic.id, part))}
            />
          )}
          {current.kind === "practice" && (
            <Practice
              part={current}
              done={done.includes(part)}
              check={check}
              onCheck={() => {
                awaiting.current = current;
                setCheck({ state: "running" });
                ask(sql.current, true);
              }}
            />
          )}
        </section>

        <nav className="part-nav" aria-label="Lesson parts">
          {part > 0 && (
            <a className="btn" href={hrefOf({ name: "lesson", topic: topic.id, part: part - 1 })}>
              Previous part
            </a>
          )}
          {next !== null ? (
            <a
              className="btn btn-primary"
              href={hrefOf({ name: "lesson", topic: topic.id, part: next })}
              onClick={() => {
                if (current.kind === "theory") update((p) => markDone(p, topic.id, part));
              }}
            >
              Next: {PART_NAMES[lesson.parts[next].kind]}
            </a>
          ) : (
            <a
              className="btn"
              href={hrefOf({ name: "map", topic: topic.id })}
              onClick={() => {
                if (current.kind === "theory") update((p) => markDone(p, topic.id, part));
              }}
            >
              Back to the map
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
