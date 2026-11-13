import { parseProgress } from "./progress";

/** Progress kept with a Google account (spec 059).
 *
 *  The browser stays where progress is read and written; for a personal account, the same
 *  keys are also kept on the server. On sign-in the two are merged (every step done in
 *  either, the earliest day each was done, every interview passed), and from then on each
 *  change is sent, a moment later, to the account. */

export const PROGRESS_KEY = "sqlstepper.progress";
export const DAYS_KEY = "sqlstepper.days";
export const PASSED_KEY = "chalkline.interviews.passed";
const KEYS = [PROGRESS_KEY, DAYS_KEY, PASSED_KEY] as const;

/** Sent on window once the account's progress is merged in, so screens read it again. */
export const PROGRESS_SYNCED = "chalkline:progress-synced";

export type Stored = Partial<Record<(typeof KEYS)[number], string | null>>;

function json(text: string | null | undefined): unknown {
  if (!text) return null;
  try {
    return JSON.parse(text);
  } catch {
    return null;
  }
}

function days(text: string | null | undefined): Record<string, string> {
  const value = json(text);
  if (!value || typeof value !== "object" || Array.isArray(value)) return {};
  return Object.fromEntries(
    Object.entries(value).filter(
      (e): e is [string, string] => typeof e[1] === "string" && /^\d{4}-\d\d-\d\d$/.test(e[1]),
    ),
  );
}

function names(text: string | null | undefined): string[] {
  const value = json(text);
  return Array.isArray(value) ? value.filter((v): v is string => typeof v === "string") : [];
}

/** This browser's progress and the account's, as one. Where both name the step opened
 *  last, this browser's wins: it is where the learner is now. */
export function mergeStored(local: Stored, remote: Stored): Record<string, string> {
  const here = parseProgress(local[PROGRESS_KEY] ?? null);
  const there = parseProgress(remote[PROGRESS_KEY] ?? null);
  const done = [...new Set([...there.done, ...here.done])];
  const skipped = [...new Set([...there.skipped, ...here.skipped])].filter(
    (k) => !done.includes(k),
  );
  const dated = days(remote[DAYS_KEY]);
  for (const [key, day] of Object.entries(days(local[DAYS_KEY]))) {
    if (!dated[key] || day < dated[key]) dated[key] = day;
  }
  return {
    [PROGRESS_KEY]: JSON.stringify({ v: 2, done, skipped, last: here.last ?? there.last }),
    [DAYS_KEY]: JSON.stringify(dated),
    [PASSED_KEY]: JSON.stringify([
      ...new Set([...names(remote[PASSED_KEY]), ...names(local[PASSED_KEY])]),
    ]),
  };
}

function readLocal(): Stored {
  const stored: Stored = {};
  try {
    for (const key of KEYS) stored[key] = localStorage.getItem(key);
  } catch {
    // No storage: nothing here to merge.
  }
  return stored;
}

function present(stored: Stored): Record<string, string> {
  return Object.fromEntries(
    Object.entries(stored).filter((e): e is [string, string] => typeof e[1] === "string"),
  );
}

let signedIn = false;

/** Whether someone is signed in, so progress may be kept (2026-11-13: only then). */
export function setKeepsProgress(value: boolean): void {
  signedIn = value;
}
export function keepsProgress(): boolean {
  return signedIn;
}

let syncing = false;
let timer: ReturnType<typeof setTimeout> | null = null;

function send(keepalive = false): Promise<unknown> {
  if (timer) clearTimeout(timer);
  timer = null;
  if (!syncing) return Promise.resolve();
  return fetch("/api/progress", {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ data: present(readLocal()) }),
    keepalive,
  }).catch(() => {
    // Offline: the browser still has it, and the next change sends it all again.
  });
}

/** Called after progress is written in this browser; sends it soon if an account keeps it. */
export function progressChanged(): void {
  if (!syncing) return;
  if (timer) clearTimeout(timer);
  timer = setTimeout(() => send(), 1500);
}

function flush(): void {
  if (timer) send(true);
}

/** Merges the account's progress into this browser's, then keeps the account up to date. */
export async function startSync(): Promise<void> {
  if (syncing) return;
  const response = await fetch("/api/progress");
  if (!response.ok) return;
  const { data } = (await response.json()) as { data: Stored };
  const merged = mergeStored(readLocal(), data ?? {});
  try {
    for (const [key, value] of Object.entries(merged)) localStorage.setItem(key, value);
  } catch {
    // Not kept in this browser; the account still has it.
  }
  syncing = true;
  window.addEventListener("pagehide", flush);
  send();
  window.dispatchEvent(new Event(PROGRESS_SYNCED));
}

/** On sign-out: what is still waiting is sent first (before the session closes), then
 *  nothing more. */
export async function stopSync(): Promise<void> {
  if (timer) await send();
  syncing = false;
  window.removeEventListener("pagehide", flush);
}
