import { Fragment, type ReactNode, useEffect, useRef, useState } from "react";
import { SqlEditor } from "../SqlEditor";
import { SqlCode } from "../learn/SqlCode";
import { unitHref } from "../learn/router";
import {
  type ExecutionStatus,
  type GradingEngine,
  type QueryResult,
  type SqlRunner,
  mockGrading,
  postgresRunner,
} from "./adapters";
import type { Exercise, FileLesson, MarkdownNode, Quiz } from "./contract";
import { datasets } from "./datasets";
import { contentIndex } from "./index";

function QueryOutput({ result }: { result: QueryResult | null }) {
  if (!result) return null;
  if (result.error) return <p role="alert">{result.error.message}</p>;
  return (
    <div className="lesson-result" aria-live="polite">
      <p className="meta">
        {result.engine === "mock"
          ? "Kết quả mô phỏng UI — không thực thi PostgreSQL"
          : "Kết quả PostgreSQL"}
      </p>
      <table>
        <thead>
          <tr>
            {result.columns.map((c) => (
              <th key={c}>{c}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {result.rows.map((row, i) => (
            // biome-ignore lint/suspicious/noArrayIndexKey: immutable result snapshot; duplicate rows are valid SQL output
            <tr key={i}>
              {row.map((cell, j) => (
                // biome-ignore lint/suspicious/noArrayIndexKey: columns may repeat names in SQL results
                <td key={j}>{cell === null ? "NULL" : String(cell)}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {result.truncated && <p>Đã giới hạn số dòng kết quả.</p>}
    </div>
  );
}
function useQuery(runner: SqlRunner, lesson: FileLesson) {
  const [status, setStatus] = useState<ExecutionStatus>("idle");
  const [result, setResult] = useState<QueryResult | null>(null);
  const active = useRef<AbortController | null>(null);
  useEffect(() => () => active.current?.abort(), []);
  const run = async (sql: string, exercise?: Exercise) => {
    active.current?.abort();
    const controller = new AbortController();
    active.current = controller;
    setStatus("running");
    setResult(null);
    try {
      const output = await runner.execute({
        sql,
        signal: controller.signal,
        lessonId: lesson.id,
        exerciseId: exercise?.id,
        datasetId: exercise?.dataset_id ?? lesson.dataset_id,
        allowedTables: exercise?.allowed_tables ?? lesson.tables_used,
        mode: exercise?.type === "sql_workspace" ? "isolated_workspace" : "read_only",
      });
      if (controller.signal.aborted) return;
      setResult(output);
      setStatus(output.error ? "error" : "success");
    } catch (error) {
      if (controller.signal.aborted) return;
      setStatus("error");
      setResult({
        engine: runner.engine,
        columns: [],
        rows: [],
        truncated: false,
        error: { code: "EXECUTION_ERROR", message: String(error) },
      });
    }
  };
  return { status, result, run };
}
export function SQLCodeBlock({
  sql,
  runnable,
  lesson,
  runner,
}: {
  sql: string;
  runnable: boolean;
  lesson: FileLesson;
  runner: SqlRunner;
}) {
  const query = useQuery(runner, lesson);
  return (
    <figure className="sql-block">
      <SqlCode code={sql} />
      {runnable && (
        <figcaption>
          <button
            type="button"
            className="btn btn-small"
            disabled={query.status === "running"}
            onClick={() => void query.run(sql)}
          >
            {query.status === "running"
              ? "Đang chạy…"
              : runner.engine === "mock"
                ? "Chạy mô phỏng (mock)"
                : "Chạy SQL"}
          </button>
        </figcaption>
      )}
      <QueryOutput result={query.result} />
    </figure>
  );
}
export function SchemaViewer({ lesson, tables }: { lesson: FileLesson; tables: string[] }) {
  const schema = datasets[lesson.dataset_id];
  const visible = schema.tables.filter(
    (t) => tables.includes(t.name) && lesson.tables_used.includes(t.name),
  );
  const names = new Set(visible.map((t) => t.name));
  return (
    <aside className="lesson-note" aria-label="Schema liên quan">
      <p className="meta">Database · {schema.display_name}</p>
      {visible.map((table) => (
        <div key={table.name}>
          <strong>{table.name}</strong>
          <p>{table.description}</p>
          <ul>
            {table.columns.map((column) => (
              <li key={column.name}>
                <code>{column.name}</code> <span>{column.type}</span>
                {column.primary_key && <span> · PK</span>}
                {column.foreign_key && <span> · FK</span>}
                <p>{column.description}</p>
              </li>
            ))}
          </ul>
        </div>
      ))}
      {schema.relationships
        .filter((r) => names.has(r.from) && names.has(r.to))
        .map((r) => (
          <p key={r.label}>
            <code>{r.label}</code>
          </p>
        ))}
    </aside>
  );
}
export function ExerciseRenderer({
  exercise,
  lesson,
  runner,
  grading,
}: {
  exercise: Exercise;
  lesson: FileLesson;
  runner: SqlRunner;
  grading: GradingEngine;
}) {
  const [sql, setSql] = useState(exercise.starter_code);
  const [feedback, setFeedback] = useState("");
  const [checking, setChecking] = useState(false);
  const query = useQuery(runner, lesson);
  const submit = async () => {
    setChecking(true);
    setFeedback("");
    try {
      setFeedback(
        (await grading.validateSubmission({ lessonId: lesson.id, activityId: exercise.id, sql }))
          .message,
      );
    } catch (error) {
      setFeedback(`Không thể chấm bài: ${String(error)}`);
    } finally {
      setChecking(false);
    }
  };
  return (
    <section
      className="lesson-note"
      aria-labelledby={`${exercise.id}-title`}
      data-content-block="exercise"
    >
      <h3 id={`${exercise.id}-title`}>{exercise.title}</h3>
      <p>{exercise.instructions}</p>
      <p className="meta">
        {exercise.difficulty} · {exercise.dataset_id} · {exercise.allowed_tables.join(", ")}
      </p>
      <div aria-label={`SQL editor: ${exercise.title}`}>
        <SqlEditor
          initialValue={sql}
          value={sql}
          onChange={setSql}
          onRun={() => {
            if (query.status !== "running") void query.run(sql, exercise);
          }}
        />
      </div>
      <div className="quiz-actions">
        <button
          type="button"
          className="btn btn-small"
          disabled={query.status === "running"}
          onClick={() => void query.run(sql, exercise)}
        >
          {query.status === "running"
            ? "Đang chạy…"
            : runner.engine === "mock"
              ? "Chạy mô phỏng (mock)"
              : "Chạy SQL"}
        </button>
        <button
          type="button"
          className="btn btn-primary btn-small"
          disabled={checking}
          onClick={() => void submit()}
        >
          Gửi bài{runner.engine === "mock" ? " (mock)" : " (chưa chấm tự động)"}
        </button>
      </div>
      {exercise.hints.map((hint) => (
        <details key={hint}>
          <summary>Gợi ý</summary>
          <p>{hint}</p>
        </details>
      ))}
      <QueryOutput result={query.result} />
      {feedback && <output>{feedback}</output>}
    </section>
  );
}
export function QuizRenderer({
  quiz,
  lesson,
  grading,
}: { quiz: Quiz; lesson: FileLesson; grading: GradingEngine }) {
  const [selected, setSelected] = useState<string[]>([]);
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const submit = async () => {
    setBusy(true);
    setMessage("");
    try {
      const feedback = await grading.validateSubmission({
        lessonId: lesson.id,
        activityId: quiz.id,
        optionIds: selected,
      });
      setMessage(
        feedback.status === "unavailable" ? quiz.feedback.pending_message : feedback.message,
      );
    } catch (error) {
      setMessage(`Không thể chấm câu trả lời: ${String(error)}`);
    } finally {
      setBusy(false);
    }
  };
  return (
    <section className="lesson-note" data-content-block="quiz">
      <fieldset>
        <legend>{quiz.prompt}</legend>
        {quiz.sql && <SqlCode code={quiz.sql} />}
        {quiz.options.map((option) => (
          <label key={option.id} style={{ display: "block" }}>
            <input
              type={quiz.type === "multiple_select" ? "checkbox" : "radio"}
              name={quiz.id}
              value={option.id}
              checked={selected.includes(option.id)}
              onChange={(event) => {
                setMessage("");
                setSelected(
                  quiz.type !== "multiple_select"
                    ? [option.id]
                    : event.target.checked
                      ? [...selected, option.id]
                      : selected.filter((id) => id !== option.id),
                );
              }}
            />{" "}
            {option.text}
          </label>
        ))}
      </fieldset>
      <button
        type="button"
        className="btn btn-small"
        disabled={!selected.length || busy}
        onClick={() => void submit()}
      >
        Gửi câu trả lời
      </button>
      {message && <output>{message}</output>}
    </section>
  );
}
/** React elements only: no HTML renderer, eval, dynamic component names or innerHTML. */
export function MarkdownRenderer({
  nodes,
  lesson,
  runner,
  grading,
}: {
  nodes: MarkdownNode[];
  lesson: FileLesson;
  runner: SqlRunner;
  grading: GradingEngine;
}) {
  const render = (node: MarkdownNode, key: number): ReactNode => {
    const children = node.children?.map(render);
    const attrs = node.attrs;
    switch (node.type) {
      case "text":
        return node.raw;
      case "blank_line":
        return null;
      case "softbreak":
        return "\n";
      case "linebreak":
        return <br key={key} />;
      case "paragraph":
        return <p key={key}>{children}</p>;
      case "block_text":
        return <Fragment key={key}>{children}</Fragment>;
      case "heading": {
        const Heading = `h${attrs?.level ?? 2}` as "h1" | "h2" | "h3" | "h4" | "h5" | "h6";
        return (
          <Heading key={key} className="learn-heading">
            {children}
          </Heading>
        );
      }
      case "codespan":
        return <code key={key}>{node.raw}</code>;
      case "strong":
        return <strong key={key}>{children}</strong>;
      case "emphasis":
        return <em key={key}>{children}</em>;
      case "strikethrough":
        return <del key={key}>{children}</del>;
      case "thematic_break":
        return <hr key={key} />;
      case "block_quote":
        return (
          <aside key={key} className="lesson-note">
            {children}
          </aside>
        );
      case "list":
        return attrs?.ordered ? (
          <ol key={key} start={attrs.start}>
            {children}
          </ol>
        ) : (
          <ul key={key}>{children}</ul>
        );
      case "list_item":
        return <li key={key}>{children}</li>;
      case "link":
        return (
          <a key={key} href={attrs?.url} title={attrs?.title}>
            {children}
          </a>
        );
      case "image":
        return (
          <img
            key={key}
            src={attrs?.url}
            title={attrs?.title}
            alt={plainText(node.children ?? [])}
            loading="lazy"
            style={{ maxWidth: "100%" }}
          />
        );
      case "block_code":
        return attrs?.info?.split(" ")[0] === "sql" ? (
          <SQLCodeBlock
            key={key}
            sql={node.raw ?? ""}
            runnable={attrs.info === "sql runnable"}
            lesson={lesson}
            runner={runner}
          />
        ) : (
          <pre key={key}>
            <code>{node.raw}</code>
          </pre>
        );
      case "table":
        return (
          <div key={key} className="lesson-result">
            <table>{children}</table>
          </div>
        );
      case "table_head":
        return (
          <thead key={key}>
            <tr>{children}</tr>
          </thead>
        );
      case "table_body":
        return <tbody key={key}>{children}</tbody>;
      case "table_row":
        return <tr key={key}>{children}</tr>;
      case "table_cell":
        return attrs?.head ? (
          <th key={key} style={{ textAlign: attrs.align ?? undefined }}>
            {children}
          </th>
        ) : (
          <td key={key} style={{ textAlign: attrs?.align ?? undefined }}>
            {children}
          </td>
        );
      case "schema":
        return <SchemaViewer key={key} lesson={lesson} tables={node.tables ?? []} />;
      case "exercise": {
        const exercise = lesson.exercises.find((e) => e.id === node.id);
        if (!exercise) throw new Error(`Missing exercise ${node.id}`);
        return (
          <ExerciseRenderer
            key={key}
            exercise={exercise}
            lesson={lesson}
            runner={runner}
            grading={grading}
          />
        );
      }
      case "quiz": {
        const quiz = lesson.quizzes.find((q) => q.id === node.id);
        if (!quiz) throw new Error(`Missing quiz ${node.id}`);
        return <QuizRenderer key={key} quiz={quiz} lesson={lesson} grading={grading} />;
      }
      default:
        throw new Error(`Unsupported content block: ${node.type}`);
    }
  };
  return <>{nodes.map(render)}</>;
}
function plainText(nodes: MarkdownNode[]): string {
  return nodes.map((node) => node.raw ?? plainText(node.children ?? [])).join("");
}
export function LessonNavigation({ lesson }: { lesson: FileLesson }) {
  const lessons = contentIndex.lessons.filter((l) => l.level_id === lesson.level_id);
  const at = lessons.findIndex((l) => l.id === lesson.id);
  return (
    <nav className="quiz-actions" aria-label="Điều hướng bài học">
      {lessons[at - 1] && (
        <a className="btn" href={unitHref(lessons[at - 1])}>
          Bài trước
        </a>
      )}
      {lessons[at + 1] && (
        <a className="btn" href={unitHref(lessons[at + 1])}>
          Bài tiếp theo
        </a>
      )}
    </nav>
  );
}
export function LessonRenderer({
  lesson,
  runner = postgresRunner,
  grading = mockGrading,
}: {
  lesson: FileLesson;
  runner?: SqlRunner;
  grading?: GradingEngine;
}) {
  return (
    <div className="learn-body" data-content-system="v1">
      <p>{lesson.description}</p>
      {runner.engine === "mock" && (
        <p className="lesson-note">
          Pilot kiến trúc · SQL dialect dự kiến: PostgreSQL · Mock adapter: chưa thực thi SQL hoặc
          chấm điểm.
        </p>
      )}
      {runner.engine === "postgresql" && (
        <p className="lesson-note">PostgreSQL · Chỉ đọc · Chưa chấm tự động.</p>
      )}
      <MarkdownRenderer nodes={lesson.blocks} lesson={lesson} runner={runner} grading={grading} />
      <LessonNavigation lesson={lesson} />
    </div>
  );
}
