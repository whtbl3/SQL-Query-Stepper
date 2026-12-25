import {
  type CSSProperties,
  Fragment,
  type ReactNode,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import { Dialog } from "../Dialog";
import { ReadOnlyCodeEditor } from "../ReadOnlyCodeEditor";
import { SqlEditor, type SqlSchema } from "../SqlEditor";
import { Celebrate } from "../learn/Celebrate";
import { PythonCode } from "../learn/PythonCode";
import { SqlCode } from "../learn/SqlCode";
import { ChoiceExerciseRenderer } from "./ChoiceExercise";
import {
  DatabaseArchitectureDiagram,
  databaseArchitectureImage,
} from "./DatabaseArchitectureDiagram";
import { ChainDiagram, RefsDiagram } from "./Diagrams";
import { ExerciseSteps } from "./ExerciseSteps";
import { Instructions } from "./Instructions";
import { JoinExplorer, joinExplorerImage } from "./JoinExplorer";
import { PracticeStatusIcon } from "./PracticeStatusIcon";
import { PythonExerciseRenderer } from "./PythonExercise";
import { ResetButton } from "./ResetButton";
import { ExpectedOutputTable, ResultComparison } from "./ResultComparison";
import { Verdict } from "./Verdict";
import { WindowFrameExplorer, windowFrameExplorerImage } from "./WindowFrameExplorer";
import {
  type ExecutionStatus,
  type ExpectedOutput,
  type GradingEngine,
  type QueryError,
  type QueryResult,
  type Solution,
  type SqlRunner,
  mockGrading,
  postgresRunner,
} from "./adapters";
import {
  type Exercise,
  type FileLesson,
  type MarkdownNode,
  type SqlExercise,
  isPythonExercise,
  isSqlExercise,
} from "./contract";
import { datasets } from "./datasets";
import { describedIn } from "./lang";
import "./practice-editor.css";

const ERROR_TITLE = {
  sql: "An error in your SQL",
  unsupported: "The practice runner does not support this statement yet",
  system: "A system error, not an error in your SQL",
} as const;
export function QueryErrorNote({ error }: { error: QueryError }) {
  const kind = error.kind ?? "sql";
  return (
    <div role="alert" className="query-error" data-error-kind={kind}>
      <p className="error-title">{ERROR_TITLE[kind]}</p>
      <p>{error.message}</p>
      {error.hint && <p>What to check: {error.hint}</p>}
      {error.detail && (
        <details className="error-original">
          <summary>Original message</summary>
          <p className="error-original-text">{error.detail}</p>
        </details>
      )}
    </div>
  );
}
function Cell({ value }: { value: unknown }) {
  return value === null ? <td className="cell-null">NULL</td> : <td>{String(value)}</td>;
}
/** A result grid that never runs down the page: a short preview, or a scroll box with a fixed head. */
function ResultGrid({
  columns,
  rows,
  preview,
}: {
  columns: string[];
  rows: QueryResult["rows"];
  preview?: number;
}) {
  const [open, setOpen] = useState(false);
  const limited = preview !== undefined && !open && rows.length > preview;
  const shown = limited ? rows.slice(0, preview) : rows;
  return (
    <>
      <div className="result-scroll">
        <table>
          <thead>
            <tr>
              {columns.map((c, j) => (
                // biome-ignore lint/suspicious/noArrayIndexKey: columns may repeat names in SQL results
                <th key={j}>{c}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {shown.map((row, i) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: immutable result snapshot; duplicate rows are valid SQL output
              <tr key={i}>
                {row.map((cell, j) => (
                  // biome-ignore lint/suspicious/noArrayIndexKey: columns may repeat names in SQL results
                  <Cell key={j} value={cell} />
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {preview !== undefined && rows.length > preview && (
        <button type="button" className="result-more" onClick={() => setOpen(!open)}>
          {open ? "Show less" : `Show ${rows.length - preview} more rows`}
        </button>
      )}
    </>
  );
}
function rowCountLabel(result: QueryResult) {
  return `${result.rows.length} ${result.rows.length === 1 ? "row" : "rows"}${result.truncated ? " (limited)" : ""}`;
}
function QueryOutput({
  result,
  preview,
  action,
}: {
  result: QueryResult | null;
  preview?: number;
  /** A control in the result's head (an exercise's "Xem từng bước"). */
  action?: ReactNode;
}) {
  if (!result) return null;
  if (result.error) return <QueryErrorNote error={result.error} />;
  return (
    <div className="lesson-result" aria-live="polite">
      <p className="result-head">
        <span>{result.engine === "mock" ? "Preview results (mock)" : "Results"}</span>
        <span className="result-head-end">
          <span className="result-count">{rowCountLabel(result)}</span>
          {action}
        </span>
      </p>
      <ResultGrid columns={result.columns} rows={result.rows} preview={preview} />
    </div>
  );
}
function useQuery(runner: SqlRunner, lesson: FileLesson) {
  const [status, setStatus] = useState<ExecutionStatus>("idle");
  const [result, setResult] = useState<QueryResult | null>(null);
  const active = useRef<AbortController | null>(null);
  useEffect(() => () => active.current?.abort(), []);
  const run = async (sql: string, exercise?: SqlExercise) => {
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
        error: {
          code: "EXECUTION_ERROR",
          kind: "system",
          message: "Could not reach the server to run the query.",
          hint: "Check that the Chalkline server and PostgreSQL are running, then try again.",
          detail: error instanceof Error ? error.message : String(error),
        },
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
              ? "Running…"
              : runner.engine === "mock"
                ? "Run preview (mock)"
                : "Run SQL"}
          </button>
        </figcaption>
      )}
      <QueryOutput result={query.result} preview={5} />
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
  const relationships = schema.relationships.filter((r) => names.has(r.from) && names.has(r.to));
  return (
    <section className="schema-viewer" aria-label="Related schema">
      <p className="meta">Database · {schema.display_name}</p>
      {visible.map((table) => (
        <article key={table.name} className="schema-table">
          <header>
            <h3>
              <code>{table.name}</code>
            </h3>
            <p>{describedIn(table, lesson)}</p>
          </header>
          <div className="lesson-table">
            <table>
              <thead>
                <tr>
                  <th scope="col">Column</th>
                  <th scope="col">Type</th>
                  <th scope="col">Key</th>
                  <th scope="col">Description</th>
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
                      {column.primary_key && <span className="schema-key">PK</span>}
                      {column.foreign_key && <span className="schema-key">FK</span>}
                    </td>
                    <td>{describedIn(column, lesson)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </article>
      ))}
      {relationships.length > 0 && (
        <div className="schema-relations">
          <p className="meta">Relationships between the tables</p>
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
/** The tables an exercise may read, each with its columns: name, type, key and meaning. */
function ExerciseSchema({
  datasetId,
  tables,
  lesson,
}: {
  datasetId: string;
  tables: string[];
  /** Whose language the descriptions follow (spec 060). */
  lesson: Pick<FileLesson, "read_in">;
}) {
  const schema = datasets[datasetId];
  const known = (schema?.tables ?? []).filter((t) => tables.includes(t.name));
  if (known.length === 0)
    return (
      <p className="exercise-tables">
        <span>Tables used:</span>
        {tables.map((t) => (
          <code key={t}>{t}</code>
        ))}
      </p>
    );
  return (
    <div className="exercise-schema">
      {known.map((table) => (
        <details key={table.name} open={known.length === 1}>
          <summary>
            <span>Table</span> <code>{table.name}</code>
            {table.description && (
              <span className="exercise-schema-desc">{describedIn(table, lesson)}</span>
            )}
          </summary>
          <div className="result-scroll">
            <table>
              <thead>
                <tr>
                  <th scope="col">Column</th>
                  <th scope="col">Type</th>
                </tr>
              </thead>
              <tbody>
                {table.columns.map((column) => (
                  <tr key={column.name}>
                    {/* The description sits under the name, so a narrow brief does not
                        squeeze it into one word per line. */}
                    <td>
                      <code>{column.name}</code>
                      {column.primary_key && <span className="schema-key">PK</span>}
                      {column.foreign_key && <span className="schema-key">FK</span>}
                      {column.description && (
                        <span className="exercise-schema-note">{describedIn(column, lesson)}</span>
                      )}
                    </td>
                    <td className="exercise-schema-type">{column.type}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </details>
      ))}
    </div>
  );
}
/** `name` in backticks as code, the rest as text. */
function withCode(text: string) {
  return text.split(/(`[^`]+`)/).map((part, i) =>
    // biome-ignore lint/suspicious/noArrayIndexKey: a fixed split of one sentence
    part.startsWith("`") ? <code key={i}>{part.slice(1, -1)}</code> : part,
  );
}
/** What the answer does, clause by clause in run order, and what its output holds. */
function AnswerExplanation({ explanation }: { explanation: NonNullable<Solution["explanation"]> }) {
  return (
    <div className="answer-explain">
      <p className="answer-explain-head">Explanation</p>
      {explanation.summary && <p>{withCode(explanation.summary)}</p>}
      {explanation.steps.length > 0 && (
        <ol>
          {explanation.steps.map((step) => (
            <li key={step.clause}>
              <span className="answer-clause">{step.clause}</span>
              <span>{withCode(step.text)}</span>
            </li>
          ))}
        </ol>
      )}
      {explanation.output && (
        <p className="answer-output">
          <strong>Output:</strong> {withCode(explanation.output)}
        </p>
      )}
    </div>
  );
}
const ENGINE_NAME: Record<string, string> = {
  postgresql: "PostgreSQL",
  duckdb: "DuckDB",
  spark: "Spark",
  mock: "Mock",
};
/** Which engine runs the query, so a course on another engine (Spark…) says so too; the dot
 *  pulses while the engine is a live one, and rests for the UI's mock. */
export function EngineBadge({ engine }: { engine: string }) {
  const live = engine !== "mock";
  return (
    <span
      className={live ? "engine-badge live" : "engine-badge"}
      title={live ? `The query runs on ${ENGINE_NAME[engine] ?? engine}` : "UI preview"}
    >
      <span className="engine-dot" aria-hidden="true" />
      {ENGINE_NAME[engine] ?? engine}
    </span>
  );
}
const EDITOR_SHARE_KEY = "chalkline.exercise-editor-share";
const BRIEF_SHARE_KEY = "chalkline.exercise-brief-share";
function readBriefShare(): number {
  try {
    const stored = Number.parseFloat(localStorage.getItem(BRIEF_SHARE_KEY) ?? "");
    return stored >= 0.2 && stored <= 0.6 ? stored : 0.3;
  } catch {
    return 0.3;
  }
}
function readEditorShare(): number {
  try {
    const stored = Number.parseFloat(localStorage.getItem(EDITOR_SHARE_KEY) ?? "");
    return stored >= 0.2 && stored <= 0.8 ? stored : 0.6;
  } catch {
    return 0.6;
  }
}
const DIFFICULTY = { easy: "Easy", medium: "Medium", hard: "Hard" } as const;
export function ExerciseRenderer({
  exercise,
  lesson,
  runner,
  grading,
  onSolved,
  onGraded,
  solved = false,
  hidden = false,
  next,
  briefShare: sharedBriefShare,
  onResizeBrief,
}: {
  exercise: SqlExercise;
  lesson: FileLesson;
  runner: SqlRunner;
  grading: GradingEngine;
  onSolved?: (exerciseId: string) => void;
  /** Each graded submission, right or wrong; a system fault is not counted. */
  onGraded?: (correct: boolean) => void;
  solved?: boolean;
  hidden?: boolean;
  /** Where the learner goes once this one is right: the next exercise of the set. */
  next?: { label: string; go: () => void };
  briefShare?: number;
  onResizeBrief?: (share: number) => void;
}) {
  const [expected, setExpected] = useState<ExpectedOutput | null>(null);
  useEffect(() => {
    let live = true;
    void grading.expectedOutput?.(lesson.id, exercise.id).then((value) => {
      if (live) setExpected(value);
    });
    return () => {
      live = false;
    };
  }, [grading, lesson.id, exercise.id]);
  const [sql, setSql] = useState(exercise.starter_code);
  const readIn = lesson.read_in;
  const editorSchema = useMemo<SqlSchema>(
    () =>
      Object.fromEntries(
        exercise.allowed_tables.map((name) => {
          const table = datasets[exercise.dataset_id]?.tables.find((item) => item.name === name);
          return [
            name,
            {
              self: {
                label: name,
                type: "class",
                detail: "Table",
                info: describedIn(table, { read_in: readIn }),
              },
              children: (table?.columns ?? []).map((column) => ({
                label: column.name,
                type: "property",
                detail: column.type,
                info: describedIn(column, { read_in: readIn }),
              })),
            },
          ];
        }),
      ),
    [exercise.allowed_tables, exercise.dataset_id, readIn],
  );
  const [feedback, setFeedback] = useState("");
  const [status, setStatus] = useState<"correct" | "incorrect" | "unavailable" | "">("");
  const [checking, setChecking] = useState(false);
  const latestSql = useRef(sql);
  latestSql.current = sql;
  const editSql = (value: string) => {
    latestSql.current = value;
    setSql(value);
    setStatus("");
    setFeedback("");
  };
  // The answer, fetched only when asked for.
  const [answer, setAnswer] = useState<
    | { state: "loading" }
    | ({ state: "shown" } & Solution)
    | { state: "error"; message: string }
    | null
  >(null);
  const showAnswer = async () => {
    if (!grading.solution) return;
    setAnswer({ state: "loading" });
    try {
      setAnswer({
        state: "shown",
        ...(await grading.solution(lesson.id, exercise.id)),
      });
    } catch (error) {
      setAnswer({
        state: "error",
        message: error instanceof Error ? error.message : String(error),
      });
    }
  };
  const query = useQuery(runner, lesson);
  // The query that last ran, and whether its steps are open (a large dialog over the page).
  const [stepsOpen, setStepsOpen] = useState(false);
  // The editor's share of the workbench's height, dragged on the bar under it and remembered.
  const [editorShare, setEditorShare] = useState(readEditorShare);
  const [localBriefShare, setLocalBriefShare] = useState(readBriefShare);
  const briefShare = sharedBriefShare ?? localBriefShare;
  const exerciseRef = useRef<HTMLElement>(null);
  const resizeWidth = (share: number) => {
    const next = Math.min(0.6, Math.max(0.2, share));
    setLocalBriefShare(next);
    onResizeBrief?.(next);
    try {
      localStorage.setItem(BRIEF_SHARE_KEY, String(next));
    } catch {
      // Resizing still works when browser storage is unavailable.
    }
  };
  const workRef = useRef<HTMLDivElement>(null);
  const formatToolbarRef = useRef<HTMLDivElement>(null);
  const resize = (share: number) => {
    const next = Math.min(0.8, Math.max(0.2, share));
    setEditorShare(next);
    try {
      localStorage.setItem(EDITOR_SHARE_KEY, String(next));
    } catch {
      // Not remembered; the bar still moves for this visit.
    }
  };
  const [ranSql, setRanSql] = useState<string | null>(null);
  const run = () => {
    if (query.status === "running" || checking) return;
    if (status !== "correct") {
      setStatus("");
      setFeedback("");
    }
    setRanSql(sql);
    void query.run(sql, exercise);
  };
  /** Submitting also runs the query, so its output shows beside the verdict. */
  const submit = async () => {
    if (checking || query.status === "running") return;
    run();
    setChecking(true);
    setFeedback("");
    setStatus("");
    try {
      const result = await grading.validateSubmission({
        lessonId: lesson.id,
        activityId: exercise.id,
        sql,
      });
      // A verdict belongs to the submitted text, even if typing continues while grading.
      if (latestSql.current !== sql) return;
      setFeedback(result.status === "correct" ? "Matches expected output." : result.message);
      setStatus(result.status);
      if (result.status !== "unavailable") onGraded?.(result.status === "correct");
      if (result.status === "correct") onSolved?.(exercise.id);
    } catch (error) {
      // The server could not grade (database, connection): not a wrong answer, not their SQL.
      if (latestSql.current !== sql) return;
      setStatus("unavailable");
      setFeedback(
        `A system error, not an error in your SQL: ${error instanceof Error ? error.message : String(error)} Try submitting again later.`,
      );
    } finally {
      setChecking(false);
    }
  };
  return (
    <section
      className="exercise"
      ref={exerciseRef}
      style={{ "--brief-share": `${briefShare * 100}%` } as CSSProperties}
      aria-labelledby={`${exercise.id}-title`}
      data-content-block="exercise"
      data-solved={solved || undefined}
      hidden={hidden}
    >
      <header className="exercise-layout-bar">
        <div className="exercise-head">
          <h3 id={`${exercise.id}-title`}>{exercise.title}</h3>
          <p className="exercise-tags">
            <span className={`exercise-tag level-${exercise.difficulty}`}>
              {DIFFICULTY[exercise.difficulty]}
            </span>
            {solved && (
              <span className="exercise-tag done">
                <PracticeStatusIcon /> Done
              </span>
            )}
          </p>
        </div>
        <div className="exercise-editor-tools">
          <EngineBadge engine={runner.engine} />
          <ResetButton code={sql} starter={exercise.starter_code} onReset={editSql} />
          <div className="exercise-format-controls" ref={formatToolbarRef} />
        </div>
      </header>
      <div className="exercise-brief">
        <div className="exercise-task-panel">
          <Instructions
            text={exercise.instructions}
            names={
              new Set(
                (datasets[exercise.dataset_id]?.tables ?? [])
                  .filter((t) => exercise.allowed_tables.includes(t.name))
                  .flatMap((t) => [t.name, ...t.columns.map((c) => c.name)]),
              )
            }
          />
          <ExerciseSchema
            datasetId={exercise.dataset_id}
            tables={exercise.allowed_tables}
            lesson={lesson}
          />
          {expected && <ExpectedOutputTable expected={expected} actual={query.result} />}
          {exercise.hints.length > 0 && (
            <div className="exercise-hints">
              {exercise.hints.map((hint, index) => (
                <details key={hint}>
                  <summary>{exercise.hints.length > 1 ? `Hint ${index + 1}` : "Hint"}</summary>
                  <p>{hint}</p>
                </details>
              ))}
            </div>
          )}
          {grading.solution && (
            <div className="exercise-answer">
              {answer?.state === "shown" ? (
                <>
                  <p className="exercise-answer-head">
                    <span>Answer</span>
                    <button
                      type="button"
                      className="btn btn-quiet btn-small"
                      onClick={() => editSql(answer.sql)}
                    >
                      Use in editor
                    </button>
                  </p>
                  <ReadOnlyCodeEditor code={answer.sql} language="sql" autoFormat />
                  {answer.explanation && <AnswerExplanation explanation={answer.explanation} />}
                </>
              ) : (
                <button
                  type="button"
                  className="btn btn-quiet btn-small"
                  disabled={answer?.state === "loading"}
                  onClick={() => void showAnswer()}
                >
                  {answer?.state === "loading" ? "Loading answer…" : "Show answer"}
                </button>
              )}
              {answer?.state === "error" && <p className="meta">{answer.message}</p>}
            </div>
          )}
        </div>
      </div>
      <div
        className="exercise-width-split"
        role="separator"
        aria-orientation="vertical"
        aria-label="Resize problem and editor"
        aria-valuemin={20}
        aria-valuemax={60}
        aria-valuenow={Math.round(briefShare * 100)}
        tabIndex={0}
        onPointerDown={(e) => {
          // No focus(): a focus set from a pointer showed the keyboard ring (2026-12-02).
          e.preventDefault();
          e.currentTarget.setPointerCapture(e.pointerId);
          e.currentTarget.dataset.dragging = "true";
        }}
        onLostPointerCapture={(e) => delete e.currentTarget.dataset.dragging}
        onPointerMove={(e) => {
          const box = exerciseRef.current?.getBoundingClientRect();
          if (!box || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
          resizeWidth((e.clientX - box.left) / box.width);
        }}
        onKeyDown={(e) => {
          if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
            e.preventDefault();
            resizeWidth(briefShare + (e.key === "ArrowLeft" ? -0.025 : 0.025));
          } else if (e.key === "Home" || e.key === "End") {
            e.preventDefault();
            resizeWidth(e.key === "Home" ? 0.2 : 0.6);
          }
        }}
      />
      <div
        className="exercise-work"
        ref={workRef}
        style={{ "--editor-share": `${editorShare * 100}%` } as CSSProperties}
      >
        <div className="exercise-editor" aria-label={`SQL editor: ${exercise.title}`}>
          <SqlEditor
            initialValue={sql}
            value={sql}
            schema={editorSchema}
            formatToolbarRef={formatToolbarRef}
            onChange={editSql}
            onRun={() => {
              run();
            }}
          />
          <div className="exercise-toolbar">
            {/* The verdict sits on the bar, beside the submit that gave it; the result below
                keeps its room. */}
            {feedback && (
              <Verdict
                status={status}
                label={
                  status === "correct"
                    ? "Passed"
                    : status === "incorrect"
                      ? "Not quite"
                      : "Unable to grade"
                }
                detail={
                  <>
                    {feedback}
                    {status === "incorrect" && " Update your query and submit again."}
                  </>
                }
              />
            )}
            {/* Right: nothing is left to run or send, only the way on. An edit brings them back. */}
            {status !== "correct" && (
              <>
                <button
                  type="button"
                  className="btn btn-small"
                  disabled={query.status === "running"}
                  onClick={run}
                >
                  {query.status === "running"
                    ? "Running…"
                    : runner.engine === "mock"
                      ? "Run preview"
                      : "Run SQL"}
                </button>
                <button
                  type="button"
                  className="btn btn-primary btn-small"
                  disabled={checking || query.status === "running"}
                  onClick={() => void submit()}
                >
                  {checking ? "Submitting…" : `Submit${runner.engine === "mock" ? " (mock)" : ""}`}
                </button>
              </>
            )}
            {/* Right now, or solved before (looked at again): the way on. */}
            {next && (status === "correct" || solved) && (
              <button type="button" className="btn btn-primary btn-small" onClick={next.go}>
                {next.label}
              </button>
            )}
          </div>
        </div>
        {/* Drag (or arrow keys) to share the height between the query and its result. */}
        <div
          className="exercise-split"
          role="separator"
          aria-orientation="horizontal"
          aria-label="Resize editor and results"
          aria-valuemin={20}
          aria-valuemax={80}
          aria-valuenow={Math.round(editorShare * 100)}
          tabIndex={0}
          onPointerDown={(e) => e.currentTarget.setPointerCapture(e.pointerId)}
          onPointerMove={(e) => {
            const box = workRef.current?.getBoundingClientRect();
            if (!box || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
            resize((e.clientY - box.top) / box.height);
          }}
          onKeyDown={(e) => {
            if (e.key === "ArrowUp" || e.key === "ArrowDown") {
              e.preventDefault();
              resize(editorShare + (e.key === "ArrowUp" ? -0.05 : 0.05));
            }
          }}
        />
        <div className="exercise-console">
          {query.result && !query.result.error && runner.engine !== "mock" ? (
            <ResultComparison
              actual={query.result}
              expected={expected}
              stale={ranSql !== sql}
              action={
                <button
                  type="button"
                  className="btn btn-quiet btn-small"
                  onClick={() => setStepsOpen(true)}
                >
                  View steps
                </button>
              }
            />
          ) : query.result ? (
            <QueryOutput
              result={query.result}
              action={
                runner.engine !== "mock" && !query.result.error && ranSql !== null ? (
                  <button
                    type="button"
                    className="btn btn-quiet btn-small"
                    onClick={() => setStepsOpen(true)}
                  >
                    View steps
                  </button>
                ) : undefined
              }
            />
          ) : (
            <p className="exercise-empty">
              {query.status === "running"
                ? "Running your query…"
                : "Run your query to see results here."}
            </p>
          )}
        </div>
        {ranSql !== null && (
          <Dialog
            open={stepsOpen}
            wide
            title={
              <>
                Query steps: {exercise.title} <EngineBadge engine="duckdb" />
              </>
            }
            onClose={() => setStepsOpen(false)}
          >
            {stepsOpen && (
              <ExerciseSteps sql={ranSql} datasetId={exercise.dataset_id} schema={editorSchema} />
            )}
          </Dialog>
        )}
      </div>
    </section>
  );
}
/** Practice is one exercise at a time, in order: a wrong answer is fixed and sent again
 *  (no way on), a right one opens the next, and the last one the
 *  summary with the way on to the next lesson. */
const isChoice = (exercise: Exercise) => !isSqlExercise(exercise) && !isPythonExercise(exercise);

export function ExerciseDeck({
  exercises,
  lesson,
  runner,
  grading,
  onSolved,
  solved,
  onward,
  revisit,
  completedCourse,
}: {
  exercises: Exercise[];
  lesson: FileLesson;
  runner: SqlRunner;
  grading: GradingEngine;
  onSolved?: (exerciseId: string) => void;
  solved?: ReadonlySet<string>;
  onward?: { href: string; label: string };
  revisit?: { href: string; label: string }[];
  completedCourse?: string;
}) {
  const firstOpen = () => {
    const first = exercises.findIndex((e) => !solved?.has(e.id));
    return first < 0 ? exercises.length : first;
  };
  const [at, setAt] = useState(firstOpen);
  const [briefShare, setBriefShare] = useState(readBriefShare);
  const [tries, setTries] = useState({ right: 0, all: 0 });
  // Solved in this visit, so continuing opens the next exercise immediately.
  const [mine, setMine] = useState<ReadonlySet<string>>(new Set());
  const isDone = (e: Exercise) => mine.has(e.id) || Boolean(solved?.has(e.id));
  const finished = at >= exercises.length;
  const solve = (id: string) => {
    setMine((prev) => new Set(prev).add(id));
    onSolved?.(id);
  };
  const count = (right: boolean) =>
    setTries((t) => ({ right: t.right + (right ? 1 : 0), all: t.all + 1 }));
  const nextOf = (i: number) => ({
    label: !isChoice(exercises[i])
      ? i + 1 < exercises.length
        ? "Next"
        : "View summary"
      : i + 1 < exercises.length
        ? "Continue →"
        : "See results →",
    go: () => setAt(i + 1),
  });
  return (
    <div className="exercise-deck">
      {exercises.map((e, i) => (
        <div key={e.id} className="exercise-panel" hidden={i !== at}>
          {isSqlExercise(e) ? (
            <ExerciseRenderer
              exercise={e}
              lesson={lesson}
              runner={runner}
              grading={grading}
              onSolved={solve}
              onGraded={count}
              solved={isDone(e)}
              hidden={i !== at}
              next={nextOf(i)}
              briefShare={briefShare}
              onResizeBrief={setBriefShare}
            />
          ) : isPythonExercise(e) ? (
            // A Python program (spec 061): run in the browser, graded on the server.
            <PythonExerciseRenderer
              exercise={e}
              lesson={lesson}
              onSolved={solve}
              onGraded={count}
              solved={isDone(e)}
              hidden={i !== at}
              next={nextOf(i)}
              briefShare={briefShare}
              onResizeBrief={setBriefShare}
            />
          ) : (
            // Choosing or pairing: graded on the server like a quiz question.
            <ChoiceExerciseRenderer
              exercise={e}
              lesson={lesson}
              grading={grading}
              onSolved={(id) => {
                count(true);
                solve(id);
              }}
              solved={isDone(e)}
              hidden={i !== at}
              next={nextOf(i)}
            />
          )}
        </div>
      ))}
      {finished && (
        <PracticeComplete
          count={exercises.length}
          tries={tries}
          onward={onward}
          revisit={revisit}
          completedCourse={completedCourse}
          onReview={() => setAt(0)}
        />
      )}
    </div>
  );
}
function PracticeComplete({
  count,
  tries,
  onward,
  revisit = [],
  completedCourse,
  onReview,
}: {
  count: number;
  tries: { right: number; all: number };
  onward?: { href: string; label: string };
  revisit?: { href: string; label: string }[];
  completedCourse?: string;
  onReview: () => void;
}) {
  return (
    <section className="practice-complete" aria-live="polite">
      <div className="practice-complete-mark" aria-hidden="true">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M5 12.5l4.5 4.5L19 7.5" />
        </svg>
        <Celebrate size={completedCourse ? "large" : undefined} />
      </div>
      <h2>{completedCourse ? `${completedCourse} complete` : "Practice complete"}</h2>
      <p>
        {completedCourse
          ? "All required lessons are complete."
          : "Well done. Keep a steady pace each day and you will improve fast."}
      </p>
      <dl className="practice-stats">
        <div>
          <dt>Exercises</dt>
          <dd>{count}</dd>
        </div>
        {tries.all > 0 && (
          <>
            <div>
              <dt>Accuracy</dt>
              <dd>{Math.round((tries.right / tries.all) * 100)}%</dd>
            </div>
            <div>
              <dt>Submissions</dt>
              <dd>{tries.all}</dd>
            </div>
          </>
        )}
      </dl>
      <div className="practice-complete-actions">
        {onward && (
          <a className="btn btn-primary btn-large" href={onward.href}>
            {onward.label}
          </a>
        )}
        <div className="practice-complete-more">
          {revisit.map((link) => (
            <a key={link.href} className="btn btn-quiet" href={link.href}>
              {link.label}
            </a>
          ))}
          <button type="button" className="btn btn-quiet" onClick={onReview}>
            Review the exercises
          </button>
        </div>
      </div>
    </section>
  );
}
/** React elements only: no HTML renderer, eval, dynamic component names or innerHTML. */
export function MarkdownRenderer({
  nodes,
  lesson,
  runner,
  grading,
  onSolved,
  solved,
}: {
  nodes: MarkdownNode[];
  lesson: FileLesson;
  runner: SqlRunner;
  grading: GradingEngine;
  onSolved?: (exerciseId: string) => void;
  solved?: ReadonlySet<string>;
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
      case "paragraph": {
        const image = node.children?.length === 1 ? node.children[0] : undefined;
        if (image?.type === "image" && image.attrs?.url === databaseArchitectureImage) {
          return (
            <DatabaseArchitectureDiagram
              key={key}
              lang={lesson.read_in ?? "vi"}
              description={plainText(image.children ?? [])}
            />
          );
        }
        if (image?.type === "image" && image.attrs?.url === joinExplorerImage) {
          return (
            <JoinExplorer
              key={lesson.id}
              lang={lesson.read_in ?? "vi"}
              description={plainText(image.children ?? [])}
              initial={
                lesson.id === "sql-intermediate-left-join"
                  ? "LEFT"
                  : lesson.id === "sql-intermediate-right-full-join"
                    ? "RIGHT"
                    : "INNER"
              }
            />
          );
        }
        if (image?.type === "image" && image.attrs?.url === windowFrameExplorerImage) {
          return (
            <WindowFrameExplorer
              key={key}
              lang={lesson.read_in ?? "vi"}
              description={plainText(image.children ?? [])}
            />
          );
        }
        return <p key={key}>{children}</p>;
      }
      case "block_text":
        return <Fragment key={key}>{children}</Fragment>;
      case "heading": {
        const Heading = `h${attrs?.level ?? 2}` as "h1" | "h2" | "h3" | "h4" | "h5" | "h6";
        const section = nodes.filter((item) => item.type === "heading").indexOf(node) + 1;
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
            decoding="async"
            style={{ maxWidth: "100%" }}
          />
        );
      case "block_code":
        if (attrs?.info === "python") return <PythonCode key={key} code={node.raw ?? ""} />;
        if (attrs?.info === "refs") return <RefsDiagram key={key} source={node.raw ?? ""} />;
        if (attrs?.info === "chain") return <ChainDiagram key={key} source={node.raw ?? ""} />;
        return attrs?.info?.split(" ")[0] === "sql" ? (
          <SQLCodeBlock
            key={key}
            sql={node.raw ?? ""}
            runnable={attrs.info === "sql runnable"}
            lesson={lesson}
            runner={runner}
          />
        ) : (
          // A plain block: in a lesson it is nearly always what the program above printed.
          <pre key={key} className="text-block">
            <code>{node.raw?.replace(/\n$/, "")}</code>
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
        if (isPythonExercise(exercise))
          return <PythonExerciseRenderer key={key} exercise={exercise} lesson={lesson} />;
        if (!isSqlExercise(exercise))
          return (
            <ChoiceExerciseRenderer
              key={key}
              exercise={exercise}
              lesson={lesson}
              grading={grading}
              onSolved={onSolved}
              solved={solved?.has(exercise.id)}
            />
          );
        return (
          <ExerciseRenderer
            key={key}
            exercise={exercise}
            lesson={lesson}
            runner={runner}
            grading={grading}
            onSolved={onSolved}
            solved={solved?.has(exercise.id)}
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
  return nodes.map((node) => node.raw ?? plainText(node.children ?? [])).join("");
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
  if (mode === "practice") {
    // exercises.json is the ordered manifest, as quizzes.json is: an exercise the Markdown
    // does not mark is still practised, after the marked ones.
    const marked = lesson.blocks.filter((block) => block.type === "exercise");
    const seen = new Set(marked.map((block) => block.id));
    const unmarked = lesson.exercises
      .filter((exercise) => !seen.has(exercise.id))
      .map((exercise): MarkdownNode => ({ type: "exercise", id: exercise.id }));
    return [...marked, ...unmarked];
  }
  const learn = lesson.blocks
    .slice(0, headingAt >= 0 ? headingAt : undefined)
    .filter((block) => block.type !== "quiz" && block.type !== "exercise");
  // The lesson's own "# Lesson NN. Title" repeats the page title above it (2026-11-13).
  const at = learn.findIndex((block) => block.type !== "blank_line");
  const first = learn[at];
  return first?.type === "heading" && (first.attrs?.level ?? 2) === 1
    ? learn.filter((_, index) => index !== at)
    : learn;
}

export function LessonRenderer({
  lesson,
  mode = "learn",
  runner = postgresRunner,
  grading = mockGrading,
  onSolved,
  solved,
  onward,
  revisit,
  completedCourse,
}: {
  lesson: FileLesson;
  mode?: "learn" | "practice";
  runner?: SqlRunner;
  grading?: GradingEngine;
  onSolved?: (exerciseId: string) => void;
  solved?: ReadonlySet<string>;
  /** Practice's way on once every exercise is right: the next lesson. */
  onward?: { href: string; label: string };
  /** Once the practice is done: back to the lesson's reading or its quiz. */
  revisit?: { href: string; label: string }[];
  completedCourse?: string;
}) {
  const nodes = lessonBlocksForMode(lesson, mode);
  return (
    <div className="learn-body" data-content-system="v1" data-mode={mode}>
      {mode === "learn" && runner.engine === "mock" && (
        <p className="lesson-note">
          Architecture pilot · Planned SQL dialect: PostgreSQL · Mock adapter: SQL is not run or
          graded.
        </p>
      )}
      {mode === "practice" && nodes.length > 0 ? (
        <ExerciseDeck
          exercises={nodes.flatMap((n) => lesson.exercises.filter((e) => e.id === n.id))}
          lesson={lesson}
          runner={runner}
          grading={grading}
          onSolved={onSolved}
          solved={solved}
          onward={onward}
          revisit={revisit}
          completedCourse={completedCourse}
        />
      ) : (
        <MarkdownRenderer
          nodes={nodes}
          lesson={lesson}
          runner={runner}
          grading={grading}
          onSolved={onSolved}
          solved={solved}
        />
      )}
      {mode === "practice" && nodes.length === 0 && <p>This lesson has no practice yet.</p>}
    </div>
  );
}
