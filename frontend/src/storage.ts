/**
 * The browser remembers what was loaded so tables survive a server restart (spec 001).
 * Memory is a log of loads in order; each entry lists the tables it still provides.
 * Restoring replays the log, so a later load of the same name wins, as it did originally.
 */

export interface LoadEntry {
  kind: "markdown" | "csv" | "grid";
  /** The Markdown or CSV text; for a grid table (spec 033), its JSON. */
  text: string;
  /** default_name for Markdown, table name for CSV and grid */
  name: string;
  /** tables this load still provides (not replaced or deleted since) */
  tables: string[];
}

export interface Memory {
  log: LoadEntry[];
}

export interface RestoreApi {
  /** Re-send one load; returns the names of the tables it created. */
  load: (entry: LoadEntry) => Promise<string[]>;
  remove: (name: string) => Promise<void>;
}

const KEY = "sqlstepper.tables.v1";

export function emptyMemory(): Memory {
  return { log: [] };
}

function withoutTables(mem: Memory, names: string[]): Memory {
  const drop = new Set(names.map((n) => n.toLowerCase()));
  const log = mem.log
    .map((e) => ({ ...e, tables: e.tables.filter((t) => !drop.has(t.toLowerCase())) }))
    .filter((e) => e.tables.length > 0);
  return { log };
}

export function recordLoad(mem: Memory, entry: LoadEntry): Memory {
  const rest = withoutTables(mem, entry.tables);
  return { log: [...rest.log, entry] };
}

export function recordDelete(mem: Memory, name: string): Memory {
  return withoutTables(mem, [name]);
}

export function currentTables(mem: Memory): string[] {
  return mem.log.flatMap((e) => e.tables);
}

export function needsRestore(mem: Memory, serverTables: string[]): boolean {
  const onServer = new Set(serverTables.map((n) => n.toLowerCase()));
  return currentTables(mem).some((t) => !onServer.has(t.toLowerCase()));
}

export async function restore(mem: Memory, api: RestoreApi): Promise<void> {
  const keep = new Set(currentTables(mem).map((n) => n.toLowerCase()));
  const created: string[] = [];
  for (const entry of mem.log) {
    created.push(...(await api.load(entry)));
  }
  // An entry may also recreate tables that were deleted after it was loaded.
  const extra = [...new Set(created.map((n) => n.toLowerCase()))].filter((n) => !keep.has(n));
  for (const name of extra) {
    await api.remove(name);
  }
}

export function readMemory(): Memory {
  try {
    const raw = localStorage.getItem(KEY);
    const parsed = raw ? (JSON.parse(raw) as Memory) : null;
    return parsed && Array.isArray(parsed.log) ? parsed : emptyMemory();
  } catch {
    return emptyMemory();
  }
}

export function writeMemory(mem: Memory): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(mem));
  } catch {
    // Storage full or blocked: tables still work, they just won't survive a restart.
  }
}

const SAMPLES_KEY = "sqlstepper.samples-offered";

/** Whether this browser's Sandbox was already given the sample tables once (2026-11-13: each
 *  browser has its own Sandbox on the server, and a first visit starts empty). */
export function samplesOffered(): boolean {
  try {
    return localStorage.getItem(SAMPLES_KEY) === "yes";
  } catch {
    return false;
  }
}

export function markSamplesOffered(): void {
  try {
    localStorage.setItem(SAMPLES_KEY, "yes");
  } catch {
    // Not remembered: the samples may be offered again on the next visit.
  }
}
