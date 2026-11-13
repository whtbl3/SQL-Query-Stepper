import { useEffect, useMemo, useState } from "react";
import { ExamplesMenu, type SampleExample } from "../Examples";
import { Pipeline } from "../Pipeline";
import { PlayerBar } from "../PlayerBar";
import { SqlEditor } from "../SqlEditor";
import { StepBody } from "../StepBody";
import { type Step, runSteps } from "../api";
import { clauseOf } from "../clause";
import { speak } from "../lang";
import { SPEEDS, type Speed, play } from "../playback";
import { keptCount } from "../stepView";
import { useMedia } from "../theme";
import "./code-surface.css";
import "./home-sandbox.css";

const STARTER: SampleExample = {
  title: "WHERE",
  description: "Customers who live in Hanoi",
  sql: "SELECT name, city\nFROM customers\nWHERE city = 'Hanoi';",
  icon: "where",
};
const runs = new Map<string, Promise<Step[]>>();

function loadExample(sql: string): Promise<Step[]> {
  const cached = runs.get(sql);
  if (cached) return cached;
  const run = runSteps(sql, {}, {}, true, "en").catch((error: unknown) => {
    runs.delete(sql);
    throw error;
  });
  runs.set(sql, run);
  return run;
}

function SandboxPlayback({ sql }: { sql: string }) {
  const reducedMotion = useMedia("(prefers-reduced-motion: reduce)");
  const [steps, setSteps] = useState<Step[] | null>(null);
  // The step the reader is on; null until the run starts or a step is picked.
  const [index, setIndex] = useState<number | null>(null);
  // Counts the tries: "Try again" asks the server again after a run that failed.
  const [attempt, setAttempt] = useState(0);

  // biome-ignore lint/correctness/useExhaustiveDependencies: a new attempt runs it again
  useEffect(() => {
    let active = true;
    loadExample(sql).then(
      (result) => {
        if (active) setSteps(result);
      },
      () => {
        if (active) setSteps([]);
      },
    );
    return () => {
      active = false;
    };
  }, [sql, attempt]);

  // The run plays by itself until its last step, or until the reader takes over: picking a
  // step (in the pipeline, on the bar, or from a link in the step) stops it there.
  const [playing, setPlaying] = useState(!reducedMotion);
  const [speed, setSpeed] = useState<Speed>("normal");
  const last = (steps?.length ?? 1) - 1;
  const current = Math.min(index ?? (reducedMotion ? last : 0), last);
  const step = steps?.[current];
  const finished = steps !== null && current === last;
  // One entry per step: the preview shows a subquery's block for the row the server chose.
  const entries = useMemo(() => (steps ?? []).map((_, i) => ({ step: i })), [steps]);
  useEffect(() => {
    if (!steps?.length || !playing) return;
    if (finished) {
      setPlaying(false);
      return;
    }
    const timer = window.setTimeout(() => setIndex(current + 1), SPEEDS[speed]);
    return () => window.clearTimeout(timer);
  }, [steps, playing, finished, current, speed]);
  const go = (to: number) => {
    setPlaying(false);
    setIndex(to);
  };

  return (
    <>
      <div className="editor home-sandbox-query">
        <SqlEditor
          initialValue={sql}
          readOnly
          highlight={step?.highlight}
          colorVar={step ? clauseOf(step.kind).colorVar : undefined}
        />
      </div>
      {step && steps ? (
        <>
          <div className="home-sandbox-track">
            <Pipeline steps={steps} current={current} onSelect={go} />
            <PlayerBar
              steps={steps}
              entries={entries}
              position={current}
              playing={playing}
              speed={speed}
              onGo={go}
              onPlayPause={() => {
                if (!playing) setIndex(play(current, steps.length));
                setPlaying(!playing);
              }}
              onSpeed={setSpeed}
            />
          </div>
          <div className="home-sandbox-output">
            <StepBody steps={steps} current={current} onSelect={go} diagramsAt="closed" />
          </div>
          {finished && (
            <output className="visually-hidden">
              Finished: {keptCount(step)} {keptCount(step) === 1 ? "row" : "rows"}.
            </output>
          )}
        </>
      ) : steps ? (
        <div className="home-sandbox-message failed" role="alert">
          <p>This example did not run. Try again, or pick another one from Examples.</p>
          <button
            type="button"
            className="btn btn-quiet"
            onClick={() => {
              setSteps(null);
              setAttempt(attempt + 1);
            }}
          >
            Try again
          </button>
        </div>
      ) : (
        <output className="home-sandbox-message">Running the example…</output>
      )}
    </>
  );
}

/** Home's preview of the Sandbox: one example played step by step. It is in English, the
 *  only English part of the app, so it says so before its Stepper parts render. */
export function HomeSandbox() {
  speak("en");
  const [{ sql, run }, setExample] = useState({ sql: STARTER.sql, run: 0 });
  return (
    <section className="home-sandbox" aria-label="Sandbox">
      <header className="home-sandbox-head">
        <ExamplesMenu
          label="Examples"
          starter={STARTER}
          current={sql}
          onPick={(next) => setExample(({ run }) => ({ sql: next, run: run + 1 }))}
        />
      </header>
      <SandboxPlayback key={run} sql={sql} />
    </section>
  );
}
