// Runs learners' Python in the browser (spec 061): Pyodide (CPython 3.12 in WebAssembly),
// in this worker so a program that never ends can be stopped by ending the worker.
import prelude from "./python-prelude.py?raw";

const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";

interface Pyodide {
  runPython(code: string): unknown;
  globals: { get(name: string): (...args: unknown[]) => { toJs(): unknown[]; destroy(): void } };
}
declare function loadPyodide(options: { indexURL: string }): Promise<Pyodide>;
declare function importScripts(...urls: string[]): void;
// The worker's scope (the project's types are the page's, not a worker's).
const scope = globalThis as unknown as {
  postMessage(message: unknown): void;
  onmessage:
    | ((
        event: MessageEvent<{
          id: number;
          code?: string;
          stdin?: string;
          typed?: string[];
          closed?: boolean;
        }>,
      ) => void)
    | null;
};

let ready: Promise<Pyodide> | null = null;

function boot(): Promise<Pyodide> {
  importScripts(`${PYODIDE_URL}pyodide.js`);
  return loadPyodide({ indexURL: PYODIDE_URL }).then((pyodide) => {
    pyodide.runPython(prelude);
    return pyodide;
  });
}

scope.onmessage = async (event) => {
  const { id, code, stdin, typed, closed } = event.data;
  try {
    ready ??= boot();
    const pyodide = await ready;
    if (code === undefined) {
      scope.postMessage({ id, ready: true });
      return;
    }
    // An interactive Run gives the lines typed so far; a plain one, its whole input.
    const result = typed
      ? pyodide.globals.get("chalkline_session")(code, JSON.stringify(typed), closed ?? false)
      : pyodide.globals.get("chalkline_run")(code, stdin ?? "");
    const [stdout, stderr, exitCode, status] = result.toJs() as [string, string, number, string];
    result.destroy();
    scope.postMessage({ id, stdout, stderr, exitCode, status });
  } catch (error) {
    ready = null;
    scope.postMessage({ id, failed: error instanceof Error ? error.message : String(error) });
  }
};
