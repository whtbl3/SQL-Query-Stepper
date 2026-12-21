import { useEffect, useMemo, useState } from "react";
import { LoadingScreen } from "../LoadingScreen";
import { ErrorNote } from "../ErrorNote";
import { Pipeline } from "../Pipeline";
import { PlayerBar } from "../PlayerBar";
import { SqlEditor, type SqlSchema } from "../SqlEditor";
import { StepBody } from "../StepBody";
import { ApiError, type Step, runSteps } from "../api";
import { clauseOf } from "../clause";
import { speak } from "../lang";
import { SPEEDS, type Speed, play } from "../playback";
import { type Node as TraceNode, edges, traceRow } from "../trace";

/** An exercise's query step by step, as the Sandbox shows it (the query with the step's part
 *  lit, the run order, the player, the step's rows), on the very rows the exercise is graded
 *  on: its dataset copied from PostgreSQL into the Stepper. */
export function ExerciseSteps({
  sql,
  datasetId,
  schema,
}: { sql: string; datasetId: string | { interview: string }; schema?: SqlSchema }) {
  speak("en");
  const datasetKey = typeof datasetId === "string" ? datasetId : `interview:${datasetId.interview}`;
  const [state, setState] = useState<
    | { kind: "loading" }
    | { kind: "done"; steps: Step[] }
    | { kind: "error"; errorKind: string; message: string }
  >({ kind: "loading" });
  const [current, setCurrent] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState<Speed>("normal");
  const [traceOrigin, setTraceOrigin] = useState<TraceNode | null>(null);
  useEffect(() => {
    let live = true;
    setState({ kind: "loading" });
    setCurrent(0);
    setPlaying(false);
    setTraceOrigin(null);
    // An interview's source is an object made fresh on each render: rebuilt from its key.
    const source = datasetKey.startsWith("interview:")
      ? { interview: datasetKey.slice("interview:".length) }
      : datasetKey;
    runSteps(sql, {}, {}, false, "en", source).then(
      (steps) => {
        if (live) setState({ kind: "done", steps });
      },
      (error: unknown) => {
        if (!live) return;
        setState({
          kind: "error",
          errorKind: error instanceof ApiError ? error.kind : "error",
          message: error instanceof Error ? error.message : String(error),
        });
      },
    );
    return () => {
      live = false;
    };
  }, [sql, datasetKey]);

  const steps = state.kind === "done" ? state.steps : [];
  const last = Math.max(steps.length - 1, 0);
  const entries = useMemo(() => steps.map((_, i) => ({ step: i })), [steps]);
  const links = useMemo(() => edges(steps), [steps]);
  const trace = useMemo(
    () =>
      traceOrigin && traceOrigin.step < steps.length ? traceRow(steps, traceOrigin, links) : null,
    [steps, traceOrigin, links],
  );
  const traceSteps = useMemo(() => (trace ? new Set(trace.rows.keys()) : undefined), [trace]);
  // Playing moves on by itself, as the Sandbox does, and stops at the last step.
  useEffect(() => {
    if (!playing || steps.length === 0) return;
    if (current >= last) {
      setPlaying(false);
      return;
    }
    const timer = window.setTimeout(() => setCurrent(current + 1), SPEEDS[speed]);
    return () => window.clearTimeout(timer);
  }, [playing, current, last, speed, steps.length]);
  const go = (to: number) => {
    setPlaying(false);
    setCurrent(Math.max(0, Math.min(to, last)));
  };

  if (state.kind === "loading") return <LoadingScreen />;
  if (state.kind === "error")
    return <ErrorNote kind={state.errorKind} message={state.message} className="steps-error" />;
  if (steps.length === 0)
    return <p className="exercise-empty">This query has no execution steps.</p>;
  const step = steps[current];
  return (
    <div className="exercise-steps">
      <details className="exercise-steps-sql">
        <summary>Executed SQL</summary>
        <div className="editor exercise-steps-query">
          <SqlEditor
            initialValue={sql}
            value={sql}
            readOnly
            schema={schema}
            highlight={step?.highlight}
            colorVar={step ? clauseOf(step.kind).colorVar : undefined}
          />
        </div>
      </details>
      {!trace && (
        <p className="exercise-steps-guide">
          Select a row to trace it through the query and see why it was removed.
        </p>
      )}
      <div className="exercise-steps-track">
        <Pipeline
          steps={steps}
          current={current}
          onSelect={go}
          traceSteps={traceSteps}
          traceRemoved={trace?.removed?.step}
        />
        <PlayerBar
          steps={steps}
          entries={entries}
          position={current}
          playing={playing}
          speed={speed}
          onGo={go}
          onPlayPause={() => {
            if (!playing) setCurrent(play(current, steps.length));
            setPlaying(!playing);
          }}
          onSpeed={setSpeed}
        />
      </div>
      <div className="exercise-steps-body">
        <StepBody
          steps={steps}
          current={current}
          onSelect={go}
          diagramsAt="closed"
          trace={trace}
          onTrace={(node) =>
            setTraceOrigin((previous) =>
              previous?.step === node?.step && previous?.row === node?.row ? null : node,
            )
          }
        />
      </div>
    </div>
  );
}
