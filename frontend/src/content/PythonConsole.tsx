import { type KeyboardEvent, useEffect, useRef } from "react";
import type { PythonRun } from "./pythonRunner";

/** A program's run as a terminal shows it (2026-11-13): what it printed, the lines the
 *  learner typed in their own colour, and, while the program waits in input(), a caret at
 *  the end of the last line to type the next one. Enter sends it; Ctrl+D ends the input. */
export function PythonConsole({
  run,
  running,
  onLine,
  onEnd,
}: {
  run: PythonRun | null;
  running: boolean;
  onLine: (line: string) => void;
  onEnd: () => void;
}) {
  const field = useRef<HTMLInputElement>(null);
  const screen = useRef<HTMLDivElement>(null);
  const waiting = run?.status === "input" && !running;
  // biome-ignore lint/correctness/useExhaustiveDependencies: scroll to the end on every new run
  useEffect(() => {
    if (waiting) field.current?.focus({ preventScroll: true });
    screen.current?.scrollTo({ top: screen.current.scrollHeight });
  }, [waiting, run]);
  const key = (event: KeyboardEvent<HTMLInputElement>) => {
    if (event.key === "Enter") {
      event.preventDefault();
      const line = event.currentTarget.value;
      event.currentTarget.value = "";
      onLine(line);
    } else if (event.key === "d" && event.ctrlKey) {
      event.preventDefault();
      onEnd();
    }
  };
  // Printed text, and the typed lines the program echoed between \x02 and \x03.
  // biome-ignore lint/suspicious/noControlCharactersInRegex: \x02 and \x03 mark typed lines
  const parts = (run?.stdout ?? "").split(/(\x02[^\x03]*\x03)/);
  return (
    // biome-ignore lint/a11y/useKeyWithClickEvents: the field inside takes the keys
    <div
      ref={screen}
      className="py-terminal"
      data-status={run?.status ?? "idle"}
      onClick={() => waiting && field.current?.focus()}
    >
      {!run && !running && <p className="py-terminal-hint">Press Run to start your program.</p>}
      {(run || running) && (
        <pre className="py-terminal-text">
          {parts.map((part, i) =>
            part.startsWith("\x02") ? (
              // biome-ignore lint/suspicious/noArrayIndexKey: the transcript is rebuilt each run
              <span key={i} className="py-typed">
                {part.slice(1, -1)}
              </span>
            ) : (
              // biome-ignore lint/suspicious/noArrayIndexKey: the transcript is rebuilt each run
              <span key={i}>{part}</span>
            ),
          )}
          {waiting && (
            <input
              ref={field}
              className="py-terminal-field"
              aria-label="Type a line for input()"
              spellCheck={false}
              autoComplete="off"
              onKeyDown={key}
            />
          )}
          {running && <span className="py-terminal-caret" aria-hidden="true" />}
        </pre>
      )}
      {run?.stderr && <pre className="py-terminal-error">{run.stderr}</pre>}
      {run && run.status !== "input" && !running && (
        <p className={`py-terminal-end is-${run.status}`}>
          {run.status === "ok"
            ? `Program finished${run.exitCode ? ` with exit code ${run.exitCode}` : ""}`
            : run.status === "error"
              ? `Stopped with an error${run.exitCode ? ` (exit code ${run.exitCode})` : ""}`
              : run.status === "timeout"
                ? "Stopped after 10 s: an endless loop?"
                : run.status === "output_limit"
                  ? "Stopped: the program printed too much"
                  : "Python could not start in this browser"}
        </p>
      )}
      {waiting && (
        <p className="py-terminal-end is-input">
          Waiting for input · <kbd>Enter</kbd> sends the line ·{" "}
          <button type="button" className="py-terminal-eof" onClick={onEnd}>
            <kbd>Ctrl</kbd>+<kbd>D</kbd> ends input
          </button>
        </p>
      )}
    </div>
  );
}
