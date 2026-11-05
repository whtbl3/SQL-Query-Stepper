import { useState } from "react";
import { LessonBlocks } from "./LessonBlocks";
import { SqlCode } from "./SqlCode";
import { Check, Inline, LessonTable, TextBlock } from "./bits";
import course from "./course-data.json";
import { type Feedback, rowText } from "./feedback";
import type { Block, Exercise } from "./lesson";

export type CheckState =
  | { state: "idle" }
  | { state: "running" }
  | { state: "error"; message: string }
  | { state: "done"; feedback: Feedback };

type Column = { name: string; type: string; description?: string };
const SCHEMAS = new Map(
  (course.tables as { name: string; columns: Column[] }[]).map((t) => [t.name, t.columns]),
);
const TYPE_NAMES: Record<string, string> = { integer: "INTEGER", text: "TEXT", date: "DATE" };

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
        <p className="meta">Chạy câu lệnh trong Stepper để xem các dòng khác nhau ở bước nào.</p>
      )}
      {!feedback.correct && hint && (
        <p className="hint-line">
          Gợi ý: <Inline text={hint} />
        </p>
      )}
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

/** The result the exercise wants (spec 048): its columns and first rows, from DuckDB. */
function ExpectedResult({ preview }: { preview: NonNullable<Exercise["preview"]> }) {
  const more = preview.total - preview.rows.length;
  return (
    <section className="expected" aria-label="Kết quả cần có">
      <h3>Kết quả cần có</h3>
      <LessonTable rows={[preview.columns, ...preview.rows]} />
      <p className="table-more">
        {preview.total === 0
          ? "Không có dòng nào."
          : more > 0
            ? `… và ${more} dòng nữa, tổng cộng ${preview.total} dòng`
            : `${preview.total} dòng`}
      </p>
    </section>
  );
}

/** The tables an exercise reads, as a schema: column, type, description (spec 048). */
function Schemas({ tables }: { tables: string[] }) {
  const known = tables.filter((t) => SCHEMAS.has(t));
  if (known.length === 0) return null;
  return (
    <section className="schemas" aria-label="Bảng dùng">
      {known.map((name) => (
        <div key={name} className="schema">
          <p className="schema-name">
            Bảng <code>{name}</code>
          </p>
          <LessonTable
            rows={[
              ["Cột", "Kiểu", "Mô tả"],
              ...(SCHEMAS.get(name) ?? []).map((c) => [
                `\`${c.name}\``,
                TYPE_NAMES[c.type] ?? c.type.toUpperCase(),
                c.description ?? "",
              ]),
            ]}
          />
        </div>
      ))}
    </section>
  );
}

/** A practice step (spec 040, revision 3; spec 048): one exercise at a time, its query the
 *  answer, checked by DuckDB; the solution hidden until solved or asked for. */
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
  const [shownFor, setShownFor] = useState<number | null>(null);
  const right = check.state === "done" && check.feedback.correct;
  const done = solved.includes(index) || right;
  const showSolution = done || shownFor === index;
  return (
    <div className="practice">
      {intro && index === 0 && (
        <div className="unit-intro">
          <LessonBlocks blocks={intro} />
        </div>
      )}
      {exercises.length > 1 && (
        <nav className="exercise-tabs" aria-label="Các bài tập">
          {exercises.map((e, i) => (
            <button
              key={e.title}
              type="button"
              className={i === index ? "chosen" : undefined}
              aria-current={i === index ? "true" : undefined}
              onClick={() => onPick(i)}
            >
              Bài {i + 1}
              {solved.includes(i) && (
                <>
                  <Check />
                  <span className="visually-hidden">đã xong</span>
                </>
              )}
            </button>
          ))}
        </nav>
      )}
      {exercise.part && <p className="question-from">{exercise.part}</p>}
      <h2>{exercise.title}</h2>
      <Task task={exercise.task} />
      {exercise.worked ? (
        <>
          <div className="exercise-explain worked">
            <h3>Lời giải</h3>
            <LessonBlocks blocks={exercise.solution ?? []} />
          </div>
          <div className="quiz-actions">
            {solved.includes(index) ? (
              <span className="meta">
                <Check /> Đã đọc
              </span>
            ) : (
              <button type="button" className="btn btn-primary" onClick={onRead}>
                Đánh dấu đã đọc
              </button>
            )}
          </div>
        </>
      ) : (
        <>
          {exercise.preview && <ExpectedResult preview={exercise.preview} />}
          <Schemas tables={exercise.tables} />
          {exercise.hint && hintFor === index && (
            <p className="hint-line">
              Gợi ý: <Inline text={exercise.hint} />
            </p>
          )}
          <div className="quiz-actions">
            <button
              type="button"
              className="btn btn-primary"
              onClick={onCheck}
              disabled={check.state === "running"}
            >
              {check.state === "running" ? "Đang kiểm tra…" : "Kiểm tra câu lệnh"}
            </button>
            {exercise.hint && hintFor !== index && !done && (
              <button type="button" className="btn" onClick={() => setHintFor(index)}>
                Gợi ý
              </button>
            )}
            {!showSolution && (
              <button type="button" className="btn btn-quiet" onClick={() => setShownFor(index)}>
                Xem lời giải
              </button>
            )}
          </div>
          {check.state === "error" && (
            <div className="result-note bad" role="alert">
              <h3>Câu lệnh chưa chạy được</h3>
              <p>{check.message}</p>
              <p className="meta">Stepper cũng báo lỗi này. Sửa câu lệnh rồi kiểm tra lại.</p>
            </div>
          )}
          {check.state === "done" && (
            <FeedbackView
              feedback={check.feedback}
              hint={hintFor === index ? undefined : exercise.hint}
            />
          )}
          {!right && solved.includes(index) && check.state === "idle" && (
            <p className="meta">Bạn đã làm xong bài này.</p>
          )}
          {showSolution && exercise.reference && (
            <div className="exercise-explain">
              <h3>Lời giải</h3>
              <SqlCode code={exercise.reference} />
              {exercise.after && <LessonBlocks blocks={exercise.after} />}
            </div>
          )}
        </>
      )}
      {outro && index === exercises.length - 1 && solved.includes(index) && (
        <div className="unit-intro unit-outro">
          <LessonBlocks blocks={outro} />
        </div>
      )}
      {done && index + 1 < exercises.length && (
        <div className="quiz-actions">
          <button type="button" className="btn btn-primary" onClick={() => onPick(index + 1)}>
            Bài tiếp theo
          </button>
        </div>
      )}
    </div>
  );
}
