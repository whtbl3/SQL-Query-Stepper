import { Fragment, type ReactNode, useEffect, useRef, useState } from "react";
import { SqlEditor } from "../SqlEditor";
import { SqlCode } from "../learn/SqlCode";
import {
  type ExecutionStatus,
  type GradingEngine,
  type QueryResult,
  type SqlRunner,
  mockGrading,
  postgresRunner,
} from "./adapters";
import type { Exercise, FileLesson, MarkdownNode } from "./contract";
import { datasets } from "./datasets";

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
        mode:
          exercise?.type === "sql_workspace"
            ? "isolated_workspace"
            : "read_only",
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
export function SchemaViewer({
  lesson,
  tables,
}: {
  lesson: FileLesson;
  tables: string[];
}) {
  const schema = datasets[lesson.dataset_id];
  const visible = schema.tables.filter(
    (t) => tables.includes(t.name) && lesson.tables_used.includes(t.name),
  );
  const names = new Set(visible.map((t) => t.name));
  const relationships = schema.relationships.filter(
    (r) => names.has(r.from) && names.has(r.to),
  );
  return (
    <section className="schema-viewer" aria-label="Schema liên quan">
      <p className="meta">Database · {schema.display_name}</p>
      {visible.map((table) => (
        <article key={table.name} className="schema-table">
          <header>
            <h3>
              <code>{table.name}</code>
            </h3>
            <p>{table.description}</p>
          </header>
          <div className="lesson-table">
            <table>
              <thead>
                <tr>
                  <th scope="col">Cột</th>
                  <th scope="col">Kiểu</th>
                  <th scope="col">Khóa</th>
                  <th scope="col">Ý nghĩa</th>
                </tr>
              </thead>
              <tbody>
                {table.columns.map((column) => (
                  <tr key={column.name}>
                    <td>
                      <code>{column.name}</code>
                    </td>
                    <td>{column.type}</td>
                    <td>
                      {column.primary_key && (
                        <span className="schema-key">PK</span>
                      )}
                      {column.foreign_key && (
                        <span className="schema-key">FK</span>
                      )}
                    </td>
                    <td>{column.description}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </article>
      ))}
      {relationships.length > 0 && (
        <div className="schema-relations">
          <p className="meta">Quan hệ giữa các bảng</p>
          <ul>
            {relationships.map((r) => (
              <li key={r.label}>
                <code>{r.label}</code>
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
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
        (
          await grading.validateSubmission({
            lessonId: lesson.id,
            activityId: exercise.id,
            sql,
          })
        ).message,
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
        {exercise.difficulty} · {exercise.dataset_id} ·{" "}
        {exercise.allowed_tables.join(", ")}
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
        const Heading = `h${attrs?.level ?? 2}` as
          "h1" | "h2" | "h3" | "h4" | "h5" | "h6";
        const section =
          nodes.filter((item) => item.type === "heading").indexOf(node) + 1;
        return (
          <Heading
            key={key}
            id={section > 0 ? `sec-${section}` : undefined}
            className="learn-heading"
          >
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
        return (
          <SchemaViewer key={key} lesson={lesson} tables={node.tables ?? []} />
        );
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
      case "quiz":
        // Quiz markers establish authored order; UnitPage renders the shared Quiz step.
        return null;
      default:
        throw new Error(`Unsupported content block: ${node.type}`);
    }
  };
  return <>{nodes.map(render)}</>;
}
export function plainText(nodes: MarkdownNode[]): string {
  return nodes
    .map((node) => node.raw ?? plainText(node.children ?? []))
    .join("");
}
export function lessonBlocksForMode(
  lesson: FileLesson,
  mode: "learn" | "practice",
): MarkdownNode[] {
  const quizAt = lesson.blocks.findIndex((block) => block.type === "quiz");
  const headingAt =
    quizAt < 0
      ? -1
      : lesson.blocks.findIndex(
          (block, index) =>
            index < quizAt &&
            block.type === "heading" &&
            /^Kiểm tra(?:\s|$)/.test(plainText(block.children ?? []).trim()),
        );
  if (mode === "practice")
    return lesson.blocks.filter((block) => block.type === "exercise");
  return lesson.blocks
    .slice(0, headingAt >= 0 ? headingAt : undefined)
    .filter((block) => block.type !== "quiz" && block.type !== "exercise");
}

export function LessonRenderer({
  lesson,
  mode = "learn",
  runner = postgresRunner,
  grading = mockGrading,
}: {
  lesson: FileLesson;
  mode?: "learn" | "practice";
  runner?: SqlRunner;
  grading?: GradingEngine;
}) {
  const nodes = lessonBlocksForMode(lesson, mode);
  return (
    <div className="learn-body" data-content-system="v1">
      {mode === "learn" && <p>{lesson.description}</p>}
      {mode === "practice" && <h2 className="learn-heading">Thực hành</h2>}
      {mode === "learn" && runner.engine === "mock" && (
        <p className="lesson-note">
          Pilot kiến trúc · SQL dialect dự kiến: PostgreSQL · Mock adapter: chưa
          thực thi SQL hoặc chấm điểm.
        </p>
      )}
      <MarkdownRenderer
        nodes={nodes}
        lesson={lesson}
        runner={runner}
        grading={grading}
      />
      {mode === "practice" && nodes.length === 0 && (
        <p>Bài học này chưa có phần thực hành.</p>
      )}
    </div>
  );
}
