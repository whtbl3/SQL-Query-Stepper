/** Run a Python program in the browser (spec 061): one worker with Pyodide, started on
 *  first use, ended and started again when a program runs past its time. Grading never
 *  happens here; the server grades a submission on its private cases. */

export type PythonRunStatus =
  | "ok"
  | "error"
  | "timeout"
  | "output_limit"
  | "unavailable"
  /** An interactive run: the program waits for another line. */
  | "input";

export interface PythonRun {
  status: PythonRunStatus;
  stdout: string;
  stderr: string;
  exitCode: number | null;
}

/** How long a program may run once Python is loaded. */
export const RUN_SECONDS = 10;
/** How long loading Python (about 10 MB, then cached) may take. */
const LOAD_SECONDS = 90;

type Reply =
  | { id: number; ready: true }
  | { id: number; failed: string }
  | { id: number; stdout: string; stderr: string; exitCode: number; status: PythonRunStatus };

let worker: Worker | null = null;
let loaded: Promise<void> | null = null;
let next = 0;
const waiting = new Map<number, (reply: Reply) => void>();

function start(): Worker {
  const created = new Worker(new URL("./python.worker.ts", import.meta.url));
  created.onmessage = (event: MessageEvent<Reply>) => {
    waiting.get(event.data.id)?.(event.data);
    waiting.delete(event.data.id);
  };
  worker = created;
  return created;
}

function ask(
  message: { code?: string; stdin?: string; typed?: string[]; closed?: boolean },
  seconds: number,
): Promise<Reply | null> {
  const target = worker ?? start();
  const id = ++next;
  return new Promise((resolve) => {
    const timer = setTimeout(() => {
      waiting.delete(id);
      // A program that never ends takes the worker with it; the next run starts a new one.
      target.terminate();
      if (worker === target) {
        worker = null;
        loaded = null;
      }
      resolve(null);
    }, seconds * 1000);
    waiting.set(id, (reply) => {
      clearTimeout(timer);
      resolve(reply);
    });
    target.postMessage({ id, ...message });
  });
}

/** Loads Python ahead of the first run (opening a Python practice calls it). */
export function warmPython(): Promise<void> {
  loaded ??= ask({}, LOAD_SECONDS).then((reply) => {
    if (!reply || "failed" in reply) {
      loaded = null;
      throw new Error(reply && "failed" in reply ? reply.failed : "Python took too long to load.");
    }
  });
  return loaded;
}

/** Runs a program interactively: from the start, with the lines typed so far. Its stdout
 *  carries each line read between \x02 and \x03, so the page can show the transcript. */
export function runPythonSession(code: string, typed: string[], closed: boolean) {
  return execute({ code, typed, closed });
}

export function runPython(code: string, stdin: string): Promise<PythonRun> {
  return execute({ code, stdin });
}

async function execute(message: {
  code: string;
  stdin?: string;
  typed?: string[];
  closed?: boolean;
}): Promise<PythonRun> {
  try {
    await warmPython();
  } catch (error) {
    return {
      status: "unavailable",
      stdout: "",
      stderr: error instanceof Error ? error.message : String(error),
      exitCode: null,
    };
  }
  const reply = await ask(message, RUN_SECONDS);
  if (!reply) return { status: "timeout", stdout: "", stderr: "", exitCode: null };
  if ("failed" in reply)
    return { status: "unavailable", stdout: "", stderr: reply.failed, exitCode: null };
  if ("ready" in reply) return { status: "unavailable", stdout: "", stderr: "", exitCode: null };
  return {
    status: reply.status,
    stdout: reply.stdout,
    stderr: reply.stderr,
    exitCode: reply.exitCode,
  };
}
