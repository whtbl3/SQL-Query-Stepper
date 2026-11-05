import { useState } from "react";
import { LessonBlocks } from "./LessonBlocks";
import { ResultQuestions } from "./ResultQuestions";
import { SqlCode } from "./SqlCode";
import { Check, Inline, TextBlock } from "./bits";
import { type Feedback, rowText } from "./feedback";
import type { Block, Exercise } from "./lesson";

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

/** An exercise's task: the template's plain text, or the author's blocks (spec 047). */
function Task({ task }: { task: string | Block[] }) {
  if (typeof task !== "string") {
    return (
      <div className="question task">
        <LessonBlocks blocks={task} />
      </div>
    );
  }
  return (
    <div className="question task">
      {task
        .split("\n\n")
        .map((part) =>
          part.startsWith("```sql\n") ? (
            <SqlCode key={part} code={part.slice(7).replace(/\n```$/, "")} />
          ) : (
            <TextBlock key={part} text={part} />
          ),
        )}
    </div>
  );
}

/** A practice step (spec 040, revision 3): one exercise at a time, checked by DuckDB; a
 *  worked example (spec 047) is read, its solution shown, and marked as read. */
export function Practice({
  exercises,
  intro,
  outro,
  index,
  solved,
  check,
  onPick,
  onCheck,
  onRead,
}: {
  exercises: Exercise[];
  intro?: Block[];
  outro?: Block[];
  index: number;
  solved: number[];
  check: CheckState;
  onPick: (index: number) => void;
  onCheck: () => void;
  onRead: () => void;
}) {
  const exercise = exercises[index];
  const [hintFor, setHintFor] = useState<number | null>(null);
  const right = check.state === "done" && check.feedback.correct;
  return (
    <div className="practice">
      {intro && index === 0 && (
        <div className="unit-intro">
          <LessonBlocks blocks={intro} />
        </div>
      )}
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
      {exercise.part && <p className="question-from">{exercise.part}</p>}
      <h2>{exercise.title}</h2>
      <Task task={exercise.task} />
      {exercise.hint && hintFor === index && (
        <p className="hint-line">
          Hint: <Inline text={exercise.hint} />
        </p>
      )}
      {exercise.worked ? (
        <>
          <div className="exercise-explain worked">
            <h3>Solution</h3>
            <LessonBlocks blocks={exercise.solution ?? []} />
          </div>
          <p className="meta">
            Only SELECT queries run here, so read this solution through; it is not checked.
          </p>
          <div className="quiz-actions">
            {solved.includes(index) ? (
              <span className="meta">
                <Check /> Read
              </span>
            ) : (
              <button type="button" className="btn btn-primary" onClick={onRead}>
                Mark as read
              </button>
            )}
          </div>
        </>
      ) : (
        <>
          <p className="meta">
            Tables: {exercise.tables.join(", ")}. Write your query in the editor on the right
            {exercise.ordered ? "; the order of the rows counts" : ""}.
          </p>
          <div className="quiz-actions">
            <button
              type="button"
              className="btn btn-primary"
              onClick={onCheck}
              disabled={check.state === "running"}
            >
              {check.state === "running" ? "Checking…" : "Check my query"}
            </button>
            {exercise.hint && hintFor !== index && !right && (
              <button type="button" className="btn" onClick={() => setHintFor(index)}>
                See hint
              </button>
            )}
          </div>
          {check.state === "error" && (
            <div className="result-note bad" role="alert">
              <h3>Your query did not run</h3>
              <p>{check.message}</p>
              <p className="meta">
                The Stepper shows the same error. Fix the query and check again.
              </p>
            </div>
          )}
          {check.state === "done" && (
            <FeedbackView
              feedback={check.feedback}
              hint={hintFor === index ? undefined : exercise.hint}
            />
          )}
          {exercise.questions && (right || solved.includes(index)) && (
            <ResultQuestions
              key={index}
              questions={exercise.questions}
              done={solved.includes(index)}
              onDone={onRead}
            />
          )}
          {exercise.after && (exercise.questions ? solved.includes(index) : right) && (
            <div className="exercise-explain">
              <h3>About the result</h3>
              <LessonBlocks blocks={exercise.after} />
            </div>
          )}
        </>
      )}
      {outro && index === exercises.length - 1 && solved.includes(index) && (
        <div className="unit-intro unit-outro">
          <LessonBlocks blocks={outro} />
        </div>
      )}
      {!exercise.worked && solved.includes(index) && check.state === "idle" && (
        <p className="meta">You solved this exercise before.</p>
      )}
      {(solved.includes(index) || (right && !exercise.questions)) &&
        index + 1 < exercises.length && (
          <div className="quiz-actions">
            <button type="button" className="btn btn-primary" onClick={() => onPick(index + 1)}>
              Next exercise
            </button>
          </div>
        )}
    </div>
  );
}
