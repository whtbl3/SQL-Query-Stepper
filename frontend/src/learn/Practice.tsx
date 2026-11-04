import { SqlCode } from "./SqlCode";
import { Check, TextBlock } from "./bits";
import { type Feedback, rowText } from "./feedback";
import type { Exercise } from "./lesson";

export type CheckState =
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

/** A practice step (spec 040, revision 3): one exercise at a time, checked by DuckDB. */
export function Practice({
  exercises,
  index,
  solved,
  check,
  onPick,
  onCheck,
}: {
  exercises: Exercise[];
  index: number;
  solved: number[];
  check: CheckState;
  onPick: (index: number) => void;
  onCheck: () => void;
}) {
  const exercise = exercises[index];
  return (
    <div className="practice">
      {exercises.length > 1 && (
        <nav className="exercise-tabs" aria-label="Exercises">
          {exercises.map((e, i) => (
            <button
              key={e.title}
              type="button"
              className={i === index ? "chosen" : undefined}
              aria-current={i === index ? "true" : undefined}
              onClick={() => onPick(i)}
            >
              Exercise {i + 1}
              {solved.includes(i) && (
                <>
                  <Check />
                  <span className="visually-hidden">solved</span>
                </>
              )}
            </button>
          ))}
        </nav>
      )}
      <h2>{exercise.title}</h2>
      <div className="question task">
        {exercise.task
          .split("\n\n")
          .map((part) =>
            part.startsWith("```sql\n") ? (
              <SqlCode key={part} code={part.slice(7).replace(/\n```$/, "")} />
            ) : (
              <TextBlock key={part} text={part} />
            ),
          )}
      </div>
      <p className="meta">
        Tables: {exercise.tables.join(", ")}. Write your query in the editor on the right
        {exercise.ordered ? "; the order of the rows counts" : ""}.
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
      {check.state === "done" && <FeedbackView feedback={check.feedback} hint={exercise.hint} />}
      {exercise.explain && (check.state === "done" ? check.feedback.correct : false) && (
        <div className="exercise-explain">
          <h3>What the result shows</h3>
          {exercise.explain.split("\n\n").map((part) => (
            <TextBlock key={part} text={part} />
          ))}
        </div>
      )}
      {solved.includes(index) && check.state === "idle" && (
        <p className="meta">You solved this exercise before.</p>
      )}
    </div>
  );
}
