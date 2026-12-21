import { type CSSProperties, useEffect, useRef, useState } from "react";
import { PythonEditor } from "../../PythonEditor";
import { ReadOnlyCodeEditor } from "../../ReadOnlyCodeEditor";
import { PracticeStatusIcon } from "../../content/PracticeStatusIcon";
import { ResetButton } from "../../content/ResetButton";
import { Verdict } from "../../content/Verdict";
import type { PythonSolution } from "../../content/adapters";
import type { PythonExercise } from "../../content/contract";
import { Celebrate } from "../Celebrate";
import { ChalkGate } from "../ChalkGate";
import { ChalkIcon } from "../Dashboard";
import { Inline } from "../bits";
import { type Earned, announceEarned, earnedText } from "../rewards";
import { RunProgress } from "./RunProgress";

/** A Python interview problem as LeetCode and HackerRank show one (2026-11-27): write the
 *  function; Run checks it on the cases the brief shows, Submit on every case, both on the
 *  server. No input to type, no console: the cases are the input. */

export interface FunctionSpec {
  name: string;
  params: string[];
  signature: string;
}
export interface FunctionExample {
  args: Record<string, string>;
  expected: string;
}
export interface CaseReport {
  case: number;
  shown: boolean;
  passed: boolean;
  args?: Record<string, string> | null;
  output?: string | null;
  expected?: string;
  stdout?: string;
  error?: string;
}
export interface FunctionResult {
  status: "correct" | "incorrect" | "unavailable";
  verdict?: string;
  message: string;
  submitted?: boolean;
  /** Spec 065: the first accepted submit's XP and chalk; false when it earned nothing. */
  earned?: Earned;
  passed?: number;
  total?: number;
  cases: CaseReport[];
}

const DIFFICULTY = { easy: "Easy", medium: "Medium", hard: "Hard" } as const;

function Value({ text }: { text: string | null | undefined }) {
  return <pre className="pyf-value">{text ?? "(none)"}</pre>;
}

function Args({ args }: { args: Record<string, string> }) {
  return (
    <>
      {Object.entries(args).map(([name, value]) => (
        <div key={name} className="pyf-arg">
          <p className="meta">{name} =</p>
          <Value text={value} />
        </div>
      ))}
    </>
  );
}

/** The chosen case of a run: its input, what the function returned, what was expected. */
function CaseView({ report }: { report: CaseReport }) {
  return (
    <div className="pyf-case">
      {report.error && <pre className="pyf-error">{report.error}</pre>}
      {report.args && <Args args={report.args} />}
      {!report.error && (
        <div className="pyf-arg">
          <p className="meta">Output</p>
          <Value text={report.output} />
        </div>
      )}
      {report.expected !== undefined && (
        <div className="pyf-arg">
          <p className="meta">Expected</p>
          <Value text={report.expected} />
        </div>
      )}
      {report.stdout ? (
        <div className="pyf-arg">
          <p className="meta">Stdout</p>
          <pre className="pyf-value pyf-stdout">{report.stdout}</pre>
        </div>
      ) : null}
    </div>
  );
}

function ResultView({
  result,
  item,
  onResubmit,
}: {
  result: FunctionResult;
  item: string;
  onResubmit: () => void;
}) {
  const firstFailed = result.cases.findIndex((report) => !report.passed);
  const [at, setAt] = useState(firstFailed < 0 ? 0 : firstFailed);
  const shown = result.cases[at];
  const shownCount = result.cases.filter((report) => report.shown).length;
  const ok = result.status === "correct";
  return (
    <div className="pyf-result">
      {result.submitted && ok ? (
        <p className="meta">
          Every test case passed, including the hidden ones.
          {result.earned && (
            <span className="chalk-earned">
              {" "}
              <ChalkIcon size={14} /> {earnedText(result.earned)}
            </span>
          )}
        </p>
      ) : (
        <>
          <div className="pyf-case-tabs" role="tablist" aria-label="Test cases">
            {result.cases.map((report, index) =>
              report.shown || !report.passed ? (
                <button
                  key={report.case}
                  type="button"
                  role="tab"
                  aria-selected={index === at}
                  className={report.passed ? "is-passed" : "is-failed"}
                  onClick={() => setAt(index)}
                >
                  <span className="pyf-case-mark" aria-hidden="true">
                    <PracticeStatusIcon state={report.passed ? "correct" : "incorrect"} />
                  </span>
                  {report.shown ? `Case ${report.case}` : `Hidden ${report.case - shownCount}`}
                </button>
              ) : null,
            )}
          </div>
          {shown &&
            // A hidden case opened with chalk (spec 065) carries its input like a shown one.
            (shown.shown || shown.args !== undefined ? (
              <CaseView report={shown} />
            ) : (
              <div className="pyf-case">
                {shown.error && <pre className="pyf-error">{shown.error}</pre>}
                <p className="iv-hidden-note">
                  This hidden test failed. Its input stays hidden, as in an interview: think of the
                  cases the examples do not show (empty input, one element, duplicates, negative
                  numbers, a large input) and check your function against them.
                </p>
                <ChalkGate
                  item={item}
                  what="hidden"
                  label="Show the hidden tests"
                  onOpen={onResubmit}
                />
              </div>
            ))}
        </>
      )}
    </div>
  );
}

export function PythonFunctionWorkspace({
  exercise,
  fn,
  examples,
  solved,
  onSolved,
  run: runWith,
  submit: submitWith,
  solution: solutionWith,
  next,
  item,
  levelLabel,
}: {
  exercise: PythonExercise;
  fn: FunctionSpec;
  examples: FunctionExample[];
  solved: boolean;
  onSolved: () => void;
  run: (code: string) => Promise<FunctionResult>;
  submit: (code: string) => Promise<FunctionResult>;
  solution: () => Promise<PythonSolution>;
  next?: { label: string; go: () => void };
  /** The problem id, for chalk (spec 065). */
  item: string;
  /** The tag's word when it is not Easy/Medium/Hard (the Data Engineer track's levels). */
  levelLabel?: string;
}) {
  const [code, setCode] = useState(exercise.starter_code);
  const [busy, setBusy] = useState<"" | "run" | "submit">("");
  const [result, setResult] = useState<FunctionResult | null>(null);
  const [problem, setProblem] = useState("");
  const [caseAt, setCaseAt] = useState(0);
  const [share, setShare] = useState(0.4);
  const [answerOpen, setAnswerOpen] = useState(false);
  const [answer, setAnswer] = useState<PythonSolution | null>(null);
  const [answerProblem, setAnswerProblem] = useState("");
  const [celebrate, setCelebrate] = useState(0);
  const latest = useRef(code);
  latest.current = code;
  const box = useRef<HTMLElement>(null);
  const work = useRef<HTMLDivElement>(null);
  const [editorShare, setEditorShare] = useState(0.6);
  const resizeHeight = (value: number) => setEditorShare(Math.min(0.8, Math.max(0.2, value)));

  useEffect(() => {
    if (!answerOpen || answer) return;
    let live = true;
    setAnswerProblem("");
    solutionWith().then(
      (value) => live && setAnswer(value),
      (error: unknown) =>
        live && setAnswerProblem(error instanceof Error ? error.message : String(error)),
    );
    return () => {
      live = false;
    };
  }, [answerOpen, answer, solutionWith]);

  const edit = (value: string) => {
    latest.current = value;
    setCode(value);
    setProblem("");
  };
  const go = async (kind: "run" | "submit") => {
    if (busy) return;
    setBusy(kind);
    setResult(null);
    setProblem("");
    const sent = code;
    try {
      const value = await (kind === "run" ? runWith : submitWith)(sent);
      if (latest.current !== sent) return;
      setResult(value);
      announceEarned(value.earned);
      if (kind === "submit" && value.status === "correct") {
        onSolved();
        setCelebrate((n) => n + 1);
      }
    } catch (error) {
      if (latest.current !== sent) return;
      setProblem(
        `A system error, not an error in your code: ${error instanceof Error ? error.message : String(error)} Try again in a moment.`,
      );
    } finally {
      setBusy("");
    }
  };
  const resize = (value: number) => setShare(Math.min(0.6, Math.max(0.2, value)));
  const accepted = result?.submitted && result.status === "correct";

  return (
    <section
      className="exercise python-exercise pyf"
      ref={box}
      style={{ "--brief-share": `${share * 100}%` } as CSSProperties}
      aria-labelledby={`${exercise.id}-title`}
      data-solved={solved || undefined}
    >
      <header className="exercise-layout-bar">
        <div className="exercise-head">
          <h3 id={`${exercise.id}-title`}>{exercise.title}</h3>
          <p className="exercise-tags">
            <span className={`exercise-tag level-${exercise.difficulty}`}>
              {levelLabel ?? DIFFICULTY[exercise.difficulty]}
            </span>
            {solved && (
              <span className="exercise-tag done">
                <PracticeStatusIcon /> Solved
              </span>
            )}
          </p>
        </div>
        <div className="exercise-editor-tools">
          <span className="engine-badge live" title="Run and Submit run on the server">
            <span className="engine-dot" aria-hidden="true" />
            Python 3.12
          </span>
          <ResetButton code={code} starter={exercise.starter_code} onReset={edit} />
        </div>
      </header>
      <div className="exercise-brief">
        <div className="exercise-task-panel">
          {exercise.instructions.split(/\n\s*\n/).map((paragraph) => (
            <p key={paragraph} className="python-brief">
              <Inline text={paragraph} />
            </p>
          ))}
          {examples.map((example, index) => (
            <div key={JSON.stringify(example.args)} className="pyf-example">
              <p className="pyf-example-title">Example {index + 1}</p>
              <pre className="pyf-example-body">
                <strong>Input: </strong>
                {Object.entries(example.args)
                  .map(([name, value]) => `${name} = ${value}`)
                  .join(", ")}
                {"\n"}
                <strong>Output: </strong>
                {example.expected}
              </pre>
            </div>
          ))}
          <p className="meta">
            Write the function <code>{fn.name}</code>; it is called with each test case and what it
            returns is checked. <code>print()</code> is fine for debugging: it shows under Stdout.
          </p>
          {exercise.hints.length > 0 && (
            <div className="exercise-hints">
              {exercise.hints.map((hint, index) => (
                <details key={hint}>
                  <summary>{exercise.hints.length > 1 ? `Hint ${index + 1}` : "Hint"}</summary>
                  <p>
                    <Inline text={hint} />
                  </p>
                </details>
              ))}
            </div>
          )}
          <div className="python-answer">
            {answerOpen ? (
              <button
                type="button"
                className="btn btn-quiet btn-small"
                aria-expanded={answerOpen}
                aria-controls={`${exercise.id}-answer`}
                onClick={() => setAnswerOpen(false)}
              >
                Hide answer
              </button>
            ) : (
              <ChalkGate
                item={item}
                what="solution"
                label="Show answer"
                onOpen={() => setAnswerOpen(true)}
              />
            )}
            <div id={`${exercise.id}-answer`} className="python-answer-body" hidden={!answerOpen}>
              {!answer && !answerProblem && <p className="meta">Loading answer…</p>}
              {answerProblem && (
                <p className="meta" role="alert">
                  {answerProblem}
                </p>
              )}
              {answer && (
                <div className="exercise-answer">
                  <p className="exercise-answer-head">
                    <span>Answer</span>
                    <button
                      type="button"
                      className="btn btn-quiet btn-small"
                      onClick={() => edit(answer.code)}
                    >
                      Use in editor
                    </button>
                  </p>
                  <ReadOnlyCodeEditor code={answer.code} language="python" />
                  <p className="python-answer-explanation">
                    <Inline text={answer.explanation} />
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
      <div
        className="exercise-width-split"
        role="separator"
        aria-orientation="vertical"
        aria-label="Resize problem and editor"
        aria-valuemin={20}
        aria-valuemax={60}
        aria-valuenow={Math.round(share * 100)}
        tabIndex={0}
        onPointerDown={(e) => {
          e.preventDefault();
          e.currentTarget.setPointerCapture(e.pointerId);
          e.currentTarget.dataset.dragging = "true";
        }}
        onLostPointerCapture={(e) => delete e.currentTarget.dataset.dragging}
        onPointerMove={(e) => {
          const rect = box.current?.getBoundingClientRect();
          if (!rect || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
          resize((e.clientX - rect.left) / rect.width);
        }}
        onKeyDown={(e) => {
          if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
            e.preventDefault();
            resize(share + (e.key === "ArrowLeft" ? -0.025 : 0.025));
          }
        }}
      />
      <div
        className="exercise-work"
        ref={work}
        style={{ "--editor-share": `${editorShare * 100}%` } as CSSProperties}
      >
        <div className="exercise-editor" aria-label={`Python editor: ${exercise.title}`}>
          <PythonEditor
            value={code}
            onChange={edit}
            onRun={() => void go("run")}
            label={`Python code: ${exercise.title}`}
          />
          <div className="exercise-toolbar">
            {(result || problem) && !busy && (
              <Verdict
                key={celebrate}
                className="iv-verdict"
                status={result?.status ?? "unavailable"}
                label={
                  result?.status === "correct"
                    ? "Passed"
                    : result?.status === "incorrect"
                      ? "Not quite"
                      : "Unable to run"
                }
                detail={
                  result?.total
                    ? `${result.passed ?? 0}/${result.total} test cases passed`
                    : undefined
                }
              >
                {celebrate > 0 && accepted && <Celebrate />}
              </Verdict>
            )}
            <button
              type="button"
              className="btn btn-small"
              disabled={Boolean(busy)}
              onClick={() => void go("run")}
              title="Ctrl+Enter"
            >
              {busy === "run" ? "Running…" : "Run"}
            </button>
            <button
              type="button"
              className="btn btn-primary btn-small"
              disabled={Boolean(busy)}
              onClick={() => void go("submit")}
            >
              {busy === "submit" ? "Submitting…" : "Submit"}
            </button>
            {next && (accepted || solved) && (
              <button type="button" className="btn btn-primary btn-small" onClick={next.go}>
                {next.label}
              </button>
            )}
          </div>
        </div>
        {/* The editor and the results split as on a SQL problem: a handle between them. */}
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
            const rect = work.current?.getBoundingClientRect();
            if (!rect || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
            resizeHeight((e.clientY - rect.top) / rect.height);
          }}
          onKeyDown={(e) => {
            if (e.key === "ArrowUp" || e.key === "ArrowDown") {
              e.preventDefault();
              resizeHeight(editorShare + (e.key === "ArrowUp" ? -0.05 : 0.05));
            }
          }}
        />
        <div className="exercise-console" data-busy={busy ? "" : undefined}>
          {busy && (
            <RunProgress
              key={busy}
              label={
                busy === "submit"
                  ? "Submitting: running every test case…"
                  : "Running the example cases…"
              }
            />
          )}
          <div className="result-comparison">
            <section
              className="lesson-result comparison-pane"
              aria-label={result ? "Results" : "Test cases"}
            >
              <header className="result-head">
                <h4>{result ? "Results" : "Test cases"}</h4>
                <span className="result-head-end">
                  <span className="result-count">
                    {result
                      ? result.status === "correct"
                        ? result.submitted
                          ? "Accepted"
                          : `${result.cases.length} cases`
                        : (result.verdict ?? "")
                      : `${examples.length} cases`}
                  </span>
                  {result && (
                    <button
                      type="button"
                      className="btn btn-quiet btn-small"
                      onClick={() => {
                        setResult(null);
                        setProblem("");
                      }}
                    >
                      Test cases
                    </button>
                  )}
                </span>
              </header>
              <section className="result-scroll pyf-panel" aria-label="Cases">
                {problem ? (
                  <p className="pyf-error" role="alert">
                    {problem}
                  </p>
                ) : result ? (
                  <ResultView
                    key={JSON.stringify(result)}
                    result={result}
                    item={item}
                    onResubmit={() => void go("submit")}
                  />
                ) : (
                  <>
                    <div className="pyf-case-tabs" role="tablist" aria-label="Cases">
                      {examples.map((example, index) => (
                        <button
                          key={JSON.stringify(example.args)}
                          type="button"
                          role="tab"
                          aria-selected={index === caseAt}
                          onClick={() => setCaseAt(index)}
                        >
                          Case {index + 1}
                        </button>
                      ))}
                    </div>
                    {examples[caseAt] && (
                      <div className="pyf-case">
                        <Args args={examples[caseAt].args} />
                      </div>
                    )}
                  </>
                )}
              </section>
            </section>
          </div>
        </div>
      </div>
    </section>
  );
}
