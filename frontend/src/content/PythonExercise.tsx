import { type CSSProperties, useEffect, useRef, useState } from "react";
import { LoadingScreen } from "../LoadingScreen";
import { PythonEditor } from "../PythonEditor";
import { PythonCode } from "../learn/PythonCode";
import { Inline } from "../learn/bits";
import { PracticeStatusIcon } from "./PracticeStatusIcon";
import { PythonConsole } from "./PythonConsole";
import { ResetButton } from "./ResetButton";
import { Verdict } from "./Verdict";
import { type PythonGrade, type PythonSolution, getPythonSolution, gradePython } from "./adapters";
import type { FileLesson, PythonExercise } from "./contract";
import { type PythonRun, runPython, runPythonSession, warmPython } from "./pythonRunner";

const DIFFICULTY = { easy: "Easy", medium: "Medium", hard: "Hard" } as const;

/** Text that may end without a newline, shown so that the difference is visible. */
function Shown({ text, empty = "(nothing)" }: { text: string; empty?: string }) {
  return <pre className="python-output">{text === "" ? <em>{empty}</em> : text}</pre>;
}

/** Output as a judge reads it: no trailing spaces on a line, no blank lines at the end. */
const tidy = (text: string) =>
  text
    .split("\n")
    .map((line) => line.trimEnd())
    .join("\n")
    .trimEnd();

/** Run on the example (2026-11-15): the program gets the example's input as Submit gives
 *  it, nothing to type, and its output sits over the expected one. */
function ExampleRun({
  example,
  run,
  running,
}: {
  example: { stdin: string; stdout: string };
  run: PythonRun | null;
  running: boolean;
}) {
  const same = run?.status === "ok" && tidy(run.stdout) === tidy(example.stdout);
  return (
    <div className="py-example-run python-io">
      <p className="meta">Input</p>
      <Shown text={example.stdin} empty="(no input)" />
      {running && <p className="py-terminal-hint">Running on the example…</p>}
      {!run && !running && (
        <p className="py-terminal-hint">Press Run to run your program on this input.</p>
      )}
      {run && !running && (
        <>
          <p className="meta">Output</p>
          <Shown text={run.stdout} />
          {run.stderr && <pre className="python-output python-stderr">{run.stderr}</pre>}
          <p className="meta">Expected</p>
          <Shown text={example.stdout} />
          <p className={`py-example-verdict ${same ? "is-same" : "is-different"}`}>
            {run.status === "timeout"
              ? "Stopped after 10 s: an endless loop?"
              : run.status === "unavailable"
                ? "Python could not start in this browser."
                : run.status === "error"
                  ? "Stopped with an error."
                  : run.status === "output_limit"
                    ? "Stopped: the program printed too much."
                    : same
                      ? "Matches the expected output. Submit to run the hidden tests."
                      : "Differs from the expected output."}
          </p>
        </>
      )}
    </div>
  );
}

/** What Submit gave: the verdict, a chip per test, and the chosen test's input and output. */
function GradeResult({ grade }: { grade: PythonGrade }) {
  const firstFailed = grade.cases.findIndex((report) => !report.passed);
  const [at, setAt] = useState(firstFailed < 0 ? 0 : firstFailed);
  const passed = grade.cases.filter((report) => report.passed).length;
  const shown = grade.cases[at];
  let hidden = 0;
  const labels = grade.cases.map((report) => {
    if (report.public) return "Example";
    hidden += 1;
    return `Hidden test ${hidden}`;
  });
  return (
    <div className="python-grade">
      <p className={`python-result-head is-${grade.status}`}>
        {grade.status === "correct"
          ? "Accepted"
          : grade.status === "incorrect"
            ? "Wrong answer"
            : "Could not grade"}
        {grade.cases.length > 0 && (
          <span className="python-result-count">
            {passed}/{grade.cases.length} tests passed
          </span>
        )}
      </p>
      {grade.cases.length > 0 && (
        <ul className="python-cases" aria-label="Tests">
          {grade.cases.map((report, index) => (
            <li
              // biome-ignore lint/suspicious/noArrayIndexKey: the cases never reorder
              key={index}
              className={`python-case ${report.passed ? "is-passed" : "is-failed"}`}
            >
              <button type="button" aria-pressed={index === at} onClick={() => setAt(index)}>
                <span className="python-case-mark" aria-hidden="true">
                  <PracticeStatusIcon state={report.passed ? "correct" : "incorrect"} />
                </span>
                {labels[index]}
              </button>
            </li>
          ))}
        </ul>
      )}
      {shown &&
        (shown.public ? (
          <div className="python-io">
            {shown.stdin !== undefined && (
              <>
                <p className="meta">Input</p>
                <Shown text={shown.stdin} />
              </>
            )}
            <p className="meta">Output</p>
            <Shown text={shown.stdout ?? ""} />
            {shown.expected !== undefined && (
              <>
                <p className="meta">Expected</p>
                <Shown text={shown.expected} />
              </>
            )}
            {shown.stderr && <pre className="python-output python-stderr">{shown.stderr}</pre>}
          </div>
        ) : (
          <p className="python-hidden-note">
            {shown.passed
              ? "This hidden test passed. Its input stays hidden, so a program cannot be written to the tests."
              : `This hidden test ${shown.reason ?? "failed"}. Its input stays hidden: check the cases the brief describes, such as other numbers or empty input.`}
          </p>
        ))}
      {grade.message && grade.status !== "correct" && grade.cases.length === 0 && (
        <p className="python-hidden-note">{grade.message}</p>
      )}
    </div>
  );
}

/** A Python practice exercise (spec 061): write a program, Run it here (Pyodide, in the
 *  browser) on any input, Submit it to be graded on the server on the example and on
 *  hidden tests. */
export function PythonExerciseRenderer({
  exercise,
  lesson,
  onSolved,
  onGraded,
  solved = false,
  hidden = false,
  next,
  briefShare = 0.34,
  onResizeBrief,
  grade: gradeWith,
  solution: solutionWith,
}: {
  exercise: PythonExercise;
  /** Only its ID and reading language are used: an interview problem passes its own. */
  lesson: Pick<FileLesson, "id" | "read_in">;
  onSolved?: (exerciseId: string) => void;
  onGraded?: (correct: boolean) => void;
  solved?: boolean;
  hidden?: boolean;
  next?: { label: string; go: () => void };
  briefShare?: number;
  onResizeBrief?: (share: number) => void;
  /** Grades somewhere else than a lesson's exercise (an interview problem). */
  grade?: (code: string) => Promise<PythonGrade>;
  /** Fetches the reference program from somewhere else than a lesson's exercise. */
  solution?: () => Promise<PythonSolution>;
}) {
  const [code, setCode] = useState(exercise.starter_code);
  const [loading, setLoading] = useState(() => !hidden);
  const [running, setRunning] = useState(false);
  const [run, setRun] = useState<PythonRun | null>(null);
  const [checking, setChecking] = useState(false);
  const [grade, setGrade] = useState<PythonGrade | null>(null);
  const [problem, setProblem] = useState("");
  const [answerOpen, setAnswerOpen] = useState(false);
  const [answer, setAnswer] = useState<{
    lessonId: string;
    exerciseId: string;
    lang: "vi" | "en";
    value: PythonSolution;
  } | null>(null);
  const [answerLoading, setAnswerLoading] = useState(false);
  const [answerProblem, setAnswerProblem] = useState("");
  // The console: an interactive terminal for Run, and the tests once something is submitted.
  const [tab, setTab] = useState<"console" | "tests">("console");
  // An interactive Run: the lines typed so far, given again each time the program restarts.
  const [typed, setTyped] = useState<string[]>([]);
  // Run gives the example's input by default; "Custom input" is the interactive terminal.
  const [custom, setCustom] = useState(false);
  const [exampleRun, setExampleRun] = useState<PythonRun | null>(null);
  const latest = useRef(code);
  latest.current = code;
  const exerciseRef = useRef<HTMLElement>(null);
  const example = exercise.public_examples[0];
  const answerLang = lesson.read_in === "en" ? "en" : "vi";

  // Python (about 10 MB the first time, then cached) starts loading as the practice opens.
  useEffect(() => {
    if (hidden) return;
    let live = true;
    setLoading(true);
    warmPython()
      .catch(() => undefined)
      .finally(() => live && setLoading(false));
    return () => {
      live = false;
    };
  }, [hidden]);

  useEffect(() => {
    if (
      !answerOpen ||
      (answer?.lessonId === lesson.id &&
        answer.exerciseId === exercise.id &&
        answer.lang === answerLang)
    )
      return;
    let live = true;
    setAnswerLoading(true);
    setAnswerProblem("");
    (
      solutionWith?.() ??
      getPythonSolution({ lessonId: lesson.id, exerciseId: exercise.id, lang: answerLang })
    )
      .then((value) => {
        if (live)
          setAnswer({ lessonId: lesson.id, exerciseId: exercise.id, lang: answerLang, value });
      })
      .catch((error) => {
        if (live) setAnswerProblem(error instanceof Error ? error.message : String(error));
      })
      .finally(() => {
        if (live) setAnswerLoading(false);
      });
    return () => {
      live = false;
    };
  }, [answerOpen, answerLang, answer, lesson.id, exercise.id, solutionWith]);

  const edit = (value: string) => {
    latest.current = value;
    setCode(value);
    if (grade?.status !== "correct") setGrade(null);
    setProblem("");
  };
  const onExample = Boolean(example) && !custom;
  const execute = async (lines: string[] = [], closed = false) => {
    if (running) return;
    setRunning(true);
    setTab("console");
    try {
      if (example && !custom) {
        setExampleRun(await runPython(code, example.stdin));
      } else {
        setTyped(lines);
        setRun(await runPythonSession(code, lines, closed));
      }
    } finally {
      setRunning(false);
    }
  };
  const submit = async () => {
    if (checking) return;
    setChecking(true);
    setTab("tests");
    setGrade(null);
    setProblem("");
    const sent = code;
    try {
      const result = gradeWith
        ? await gradeWith(code)
        : await gradePython({ lessonId: lesson.id, exerciseId: exercise.id, code });
      if (latest.current !== sent) return;
      setGrade(result);
      if (result.status !== "unavailable") onGraded?.(result.status === "correct");
      if (result.status === "correct") onSolved?.(exercise.id);
    } catch (error) {
      if (latest.current !== sent) return;
      setProblem(
        `A system error, not an error in your program: ${error instanceof Error ? error.message : String(error)} Try submitting again later.`,
      );
    } finally {
      setChecking(false);
    }
  };
  const resizeWidth = (share: number) => onResizeBrief?.(Math.min(0.6, Math.max(0.2, share)));
  const status = grade?.status ?? (problem ? "unavailable" : "");

  if (
    !hidden &&
    (loading ||
      answerLoading ||
      running ||
      checking ||
      (answerOpen &&
        !(
          answer?.lessonId === lesson.id &&
          answer.exerciseId === exercise.id &&
          answer.lang === answerLang
        ) &&
        !answerProblem))
  )
    return <LoadingScreen />;

  return (
    <section
      className="exercise python-exercise"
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
          <span
            className="engine-badge live"
            title="Run happens in your browser; Submit is graded on the server"
          >
            <span className="engine-dot" aria-hidden="true" />
            Python 3.12
          </span>
          {/* Reset sits here, beside the engine, as in every workspace (2026-11-27). */}
          <ResetButton code={code} starter={exercise.starter_code} onReset={edit} />
        </div>
      </header>
      <div className="exercise-brief">
        <div className="exercise-task-panel">
          {/* A blank line starts a new paragraph (interview problems have several). */}
          {exercise.instructions.split(/\n\s*\n/).map((paragraph) => (
            <p key={paragraph} className="python-brief">
              <Inline text={paragraph} />
            </p>
          ))}
          <div className="python-example">
            <div>
              <p className="meta">Example input</p>
              <Shown text={example.stdin} empty="(no input)" />
            </div>
            <div>
              <p className="meta">Expected output</p>
              <Shown text={example.stdout} />
            </div>
          </div>
          <p className="meta">
            Submit checks this example and hidden tests with other input. Read input with{" "}
            <code>input()</code> and print exactly what is asked, line by line.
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
            <button
              type="button"
              className="btn btn-quiet btn-small"
              aria-expanded={answerOpen}
              aria-controls={`${exercise.id}-answer`}
              onClick={() => setAnswerOpen((open) => !open)}
            >
              {answerOpen ? "Hide answer" : "Show answer"}
            </button>
            <div id={`${exercise.id}-answer`} className="python-answer-body" hidden={!answerOpen}>
              {answerProblem && (
                <p className="meta" role="alert">
                  {answerProblem}
                </p>
              )}
              {answer?.lessonId === lesson.id &&
                answer.exerciseId === exercise.id &&
                answer.lang === answerLang && (
                  // As a SQL exercise shows its answer (.exercise-answer): coloured, usable.
                  <div className="exercise-answer">
                    <p className="exercise-answer-head">
                      <span>Answer</span>
                      <button
                        type="button"
                        className="btn btn-quiet btn-small"
                        onClick={() => edit(answer.value.code)}
                      >
                        Use in editor
                      </button>
                    </p>
                    <PythonCode code={answer.value.code} />
                    <p className="python-answer-explanation">
                      <Inline text={answer.value.explanation} />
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
        aria-valuenow={Math.round(briefShare * 100)}
        tabIndex={0}
        onPointerDown={(e) => {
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
          }
        }}
      />
      <div className="exercise-work">
        <div className="exercise-editor" aria-label={`Python editor: ${exercise.title}`}>
          <PythonEditor
            value={code}
            onChange={edit}
            onRun={() => void execute()}
            label={`Python code: ${exercise.title}`}
          />
          <div className="exercise-toolbar">
            {(grade || problem) && (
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
                  // A pass: how many tests, no more; the explanation is in the answer.
                  status === "correct" ? (
                    grade?.cases.length ? (
                      `All ${grade.cases.length} tests passed.`
                    ) : null
                  ) : (
                    <>
                      {problem || <Inline text={grade?.message ?? ""} />}
                      {status === "incorrect" && " Fix your program and submit again."}
                    </>
                  )
                }
              />
            )}
            {status !== "correct" && (
              <>
                <button
                  type="button"
                  className="btn btn-small"
                  disabled={running}
                  onClick={() => void execute()}
                  title="Ctrl+Enter"
                >
                  Run
                </button>
                <button
                  type="button"
                  className="btn btn-primary btn-small"
                  disabled={checking}
                  onClick={() => void submit()}
                >
                  Submit
                </button>
              </>
            )}
            {next && (status === "correct" || solved) && (
              <button type="button" className="btn btn-primary btn-small" onClick={next.go}>
                {next.label}
              </button>
            )}
          </div>
        </div>
        <div className="exercise-console python-console python-panel">
          <div className="py-strip" role="tablist" aria-label="Console">
            <button
              type="button"
              role="tab"
              aria-selected={tab === "console"}
              className="py-strip-tab"
              onClick={() => setTab("console")}
            >
              Console
            </button>
            {(grade || checking) && (
              <button
                type="button"
                role="tab"
                aria-selected={tab === "tests"}
                className="py-strip-tab"
                data-status={grade?.status}
                onClick={() => setTab("tests")}
              >
                <span className="py-strip-dot" aria-hidden="true" />
                {checking ? "Judging…" : "Tests"}
              </button>
            )}
            <span className="py-strip-note">
              Python 3.12 in your browser
            </span>
          </div>
          {tab === "console" ? (
            <div
              className="python-run"
              data-run-status={(onExample ? exampleRun : run)?.status ?? "idle"}
            >
              {example && (
                <fieldset className="py-input-mode">
                  <legend className="visually-hidden">Input for Run</legend>
                  <button type="button" aria-pressed={!custom} onClick={() => setCustom(false)}>
                    Example input
                  </button>
                  <button type="button" aria-pressed={custom} onClick={() => setCustom(true)}>
                    Custom input
                  </button>
                </fieldset>
              )}
              {onExample && example ? (
                <ExampleRun example={example} run={exampleRun} running={running} />
              ) : (
                <PythonConsole
                  run={run}
                  running={running}
                  onLine={(line) => void execute([...typed, line], false)}
                  onEnd={() => void execute(typed, true)}
                />
              )}
            </div>
          ) : (
            <div className="py-tests" role="tabpanel" aria-label="Tests">
              {grade ? (
                <GradeResult grade={grade} />
              ) : (
                <p className="py-terminal-hint">Checking your program on the tests…</p>
              )}
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
