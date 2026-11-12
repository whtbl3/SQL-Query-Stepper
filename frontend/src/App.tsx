import { type CSSProperties, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { AddTablesForm, type PendingCsv } from "./AddTablesForm";
import { DataTable } from "./DataTable";
import { Dialog } from "./Dialog";
import { ErrorNote } from "./ErrorNote";
import { ExampleList, ExamplesMenu } from "./Examples";
import { Meaning } from "./Meaning";
import { Pipeline } from "./Pipeline";
import { PlayerBar } from "./PlayerBar";
import { SqlEditor } from "./SqlEditor";
import { StepBody } from "./StepBody";
import { TablesPanel } from "./TablesPanel";
import {
  ApiError,
  type GridTable,
  type Language,
  type LlmStatus,
  type LoadResult,
  type NaturalMeaning,
  type QueryMeaning,
  type QueryTable,
  type Step,
  type TableInfo,
  deleteTable,
  listTables,
  llmStatus,
  loadCsv,
  loadGrid,
  loadMarkdown,
  naturalMeaning,
  runQuery,
  runSteps,
} from "./api";
import { clauseOf } from "./clause";
import { orderBadges } from "./highlight";
import course from "./learn/course-data.json";
import { SPEEDS, type Speed, play, readSpeed, tick, writeSpeed } from "./playback";
import { usedAliases } from "./queryTables";
import { sampleShape } from "./sampleTables";
import samples from "./samples.json";

// The course's own tables (spec 047): what every lesson runs on, typed as the seed says.
const COURSE_TABLES = course.tables as GridTable[];
import { speak } from "./lang";
import { stepAtOffset } from "./sqlTarget";
import { visibleRows } from "./stepView";
import {
  type LoadEntry,
  needsRestore,
  readMemory,
  recordDelete,
  recordLoad,
  restore,
  writeMemory,
} from "./storage";
import {
  applyMotion,
  clampEditorHeight,
  clampEditorShare,
  readEditorHeight,
  readEditorShare,
  readMotion,
  readNatural,
  readNaturalLanguage,
  readOrderBadges,
  readSidebarOpen,
  useMedia,
  writeEditorHeight,
  writeEditorShare,
  writeNaturalLanguage,
  writeOrderBadges,
  writeSidebarOpen,
} from "./theme";
import { afterBlock, blocks, positionOf, timeline } from "./timeline";
import { type Node as TraceNode, edges, traceRow } from "./trace";

function errorText(e: unknown): string {
  return e instanceof Error ? e.message : String(e);
}

function describe(results: LoadResult[]): string {
  return results
    .map((r) => `${r.replaced ? "Replaced" : "Loaded"} ${r.name} (${r.row_count} rows)`)
    .join(", ");
}

function sendLoad(entry: LoadEntry): Promise<LoadResult[]> {
  if (entry.kind === "grid") return loadGrid(JSON.parse(entry.text) as GridTable);
  return entry.kind === "markdown"
    ? loadMarkdown(entry.text, entry.name)
    : loadCsv(entry.name, entry.text);
}

/** What a lesson asks of an embedded Stepper (spec 040): show this query, and run it. */
export interface StepperRequest {
  sql: string;
  run: boolean;
  /** A new number makes the same request again. */
  nonce: number;
}

/** The outcome of a run, for a lesson beside the Stepper. */
export interface StepperRan {
  sql: string;
  ok: boolean;
  /** Rows in the last step's table; null when the run failed. */
  rows: number | null;
  error: { kind: string; message: string } | null;
}

export interface StepperProps {
  /** Inside a lesson: the tables panel starts closed and nothing is remembered about it. */
  embedded?: boolean;
  request?: StepperRequest | null;
  onSqlChange?: (sql: string) => void;
  onRunningChange?: (running: boolean) => void;
  onRan?: (ran: StepperRan) => void;
  /** Beside a lesson (spec 049): false shows a run's result only, with a way to open the
   *  steps; true or left out shows the steps, as the Sandbox always does. */
  stepsOpen?: boolean;
  onOpenSteps?: () => void;
  /** False beside an exercise, whose own note shows the error (spec 049). */
  showErrors?: boolean;
}

/** A run's result alone (spec 049): the last step's rows, and the way into the steps. */
function RunOutput({ step, onOpen }: { step: Step; onOpen?: () => void }) {
  const shown = visibleRows(step, true);
  return (
    <section className="run-output" aria-label="Result">
      <div className="run-output-head">
        <h3>Result</h3>
        <span className="hint">
          {shown.length} {shown.length === 1 ? "row" : "rows"}
        </span>
        <button type="button" className="primary" onClick={onOpen}>
          Show steps
        </button>
      </div>
      <DataTable columns={step.columns} rows={step.rows} rowIndexes={shown} />
    </section>
  );
}

/** The Sandbox, on its own or beside a lesson. */
export function Stepper({
  embedded = false,
  request = null,
  onSqlChange,
  onRunningChange,
  onRan,
  stepsOpen = true,
  onOpenSteps,
  showErrors = true,
}: StepperProps = {}) {
  // The Stepper speaks English, in the Sandbox and beside a lesson alike.
  speak("en");
  const Workspace = embedded ? "div" : "main";
  const outputOnly = embedded && !stepsOpen;
  const memory = useRef(readMemory());
  const restoring = useRef<Promise<void> | null>(null);
  const [tables, setTables] = useState<TableInfo[]>([]);
  const [notice, setNotice] = useState<string | null>(null);
  const [tableError, setTableError] = useState<string | null>(null);
  const [sql, setSql] = useState(request?.sql ?? "SELECT name FROM customers");
  const [steps, setSteps] = useState<Step[]>([]);
  // The run order sticks to the top of its pane; the step table's column heads stick just
  // under it, so the pane learns the track's height (gate 56: the second sticky is offset).
  const trackObserver = useRef<ResizeObserver | null>(null);
  const trackRef = useCallback((track: HTMLDivElement | null) => {
    trackObserver.current?.disconnect();
    trackObserver.current = null;
    const pane = track?.parentElement;
    if (!track || !pane) return;
    const measure = () => {
      const pad = Number.parseFloat(getComputedStyle(track).paddingTop) || 0;
      pane.style.setProperty("--track-h", `${track.offsetHeight - pad}px`);
    };
    measure();
    if (typeof ResizeObserver === "undefined") return;
    trackObserver.current = new ResizeObserver(measure);
    trackObserver.current.observe(track);
  }, []);
  const [current, setCurrent] = useState(0);
  // Correlated subqueries (spec 010): the query that ran and, per subquery, the chosen row.
  const [ranSql, setRanSql] = useState("");
  // Playing the steps like a recording (spec 014).
  const [playing, setPlaying] = useState(false);
  // Following one row through the query (spec 025).
  const [traceOrigin, setTraceOrigin] = useState<TraceNode | null>(null);
  const [speed, setSpeed] = useState<Speed>(readSpeed);
  // Motion on or off (spec 022); the system decides until the user chooses.
  const [motion, setMotion] = useState(readMotion);
  const [showOrder, setShowOrder] = useState(readOrderBadges);
  // biome-ignore lint/correctness/useExhaustiveDependencies: applied once, then on toggle
  useEffect(() => {
    applyMotion(motion, false);
  }, []);
  function toggleMotion() {
    applyMotion(!motion, true);
    setMotion(!motion);
  }
  // The same switch in the sandbox's top bar and, beside a lesson, at the end of the player.
  const motionButton = (
    <button
      type="button"
      className={motion ? "icon-button motion-toggle on" : "icon-button motion-toggle"}
      aria-pressed={motion}
      aria-label="Motion between steps"
      title={motion ? "Motion is on: click to turn it off" : "Motion is off: click to turn it on"}
      onClick={toggleMotion}
    >
      <svg viewBox="0 0 20 20" width="16" height="16" aria-hidden="true">
        <path
          d="M3 13h4M2 9.5h6M4 6h3M11 10a4 4 0 1 0 8 0a4 4 0 1 0-8 0"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.6"
          strokeLinecap="round"
        />
      </svg>
    </button>
  );

  // The editor's share of the work area when it sits on the right (spec 017).
  const [editorShare, setEditorShare] = useState(readEditorShare);
  // The editor's share of the right pane's height, the meaning below it (spec 037).
  const [editorHeight, setEditorHeight] = useState(readEditorHeight);
  const editorPane = useRef<HTMLDivElement>(null);
  const workspace = useRef<HTMLElement | null>(null);
  const workspaceRef = useCallback((element: HTMLElement | null) => {
    workspace.current = element;
  }, []);
  const [outerRows, setOuterRows] = useState<Record<number, number>>({});
  // Per recursive CTE, the round whose steps are shown (spec 021).
  const [rounds, setRounds] = useState<Record<string, number>>({});
  const [queryError, setQueryError] = useState<{ kind: string; message: string } | null>(null);
  const [running, setRunning] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(() => (embedded ? false : readSidebarOpen()));
  const [addOpen, setAddOpen] = useState(false);
  const [viewing, setViewing] = useState<string | null>(null);
  // The tables the last run read (spec 019); a table opened from them stresses the
  // columns the query uses.
  const [queryTables, setQueryTables] = useState<QueryTable[]>([]);
  // What the query means (spec 028), and the step whose sentence is pointed at.
  const [meaning, setMeaning] = useState<QueryMeaning | null>(null);
  const [pointedStep, setPointedStep] = useState<number | null>(null);
  // The purpose worded by a local model (spec 034): asked once per query that ran.
  const [llm, setLlm] = useState<LlmStatus | null>(null);
  const [naturalOn, setNaturalOn] = useState(readNatural);
  const [naturalLanguage, setNaturalLanguage] = useState(readNaturalLanguage);
  const [natural, setNatural] = useState<{
    key: string;
    result: NaturalMeaning | "pending";
  } | null>(null);
  // One answer per query that ran and language (spec 035).
  const naturalKey = `${naturalLanguage}\n${ranSql}`;
  useEffect(() => {
    if (!embedded) return;
    llmStatus()
      .then(setLlm)
      .catch(() => setLlm(null));
  }, [embedded]);
  useEffect(() => {
    if (!embedded || !llm?.available || !naturalOn || !meaning || !ranSql) return;
    if (natural?.key === naturalKey) return;
    const asked = naturalKey;
    setNatural({ key: asked, result: "pending" });
    naturalMeaning(ranSql, naturalLanguage)
      .then((result) => setNatural((was) => (was?.key === asked ? { key: asked, result } : was)))
      .catch((e) => {
        // The model is for signed-in learners only (spec 043).
        const reason = e instanceof ApiError && e.kind === "auth" ? "sign in" : "not reachable";
        setNatural((was) =>
          was?.key === asked
            ? { key: asked, result: { text: null, model: llm.model, reason } }
            : was,
        );
      });
  }, [embedded, llm, naturalOn, meaning, ranSql, naturalLanguage, naturalKey, natural?.key]);

  /** Bring back remembered tables if the server lost them (e.g. it restarted). */
  const ensureTables = useCallback(async () => {
    restoring.current ??= (async () => {
      try {
        const onServer = await listTables();
        if (
          needsRestore(
            memory.current,
            onServer.map((t) => t.name),
          )
        ) {
          await restore(memory.current, {
            load: async (entry) => (await sendLoad(entry)).map((r) => r.name),
            remove: deleteTable,
          });
          setNotice("Restored remembered tables after a server restart.");
        }
        setTables(await listTables());
      } catch (e) {
        setTableError(`Could not restore remembered tables: ${errorText(e)}`);
      } finally {
        restoring.current = null;
      }
    })();
    return restoring.current;
  }, []);

  useEffect(() => {
    ensureTables();
  }, [ensureTables]);

  function remember(next: typeof memory.current) {
    memory.current = next;
    writeMemory(next);
  }

  /** Load several entries in order; stops at the first error. Returns true if all loaded. */
  async function load(entries: Omit<LoadEntry, "tables">[]): Promise<boolean> {
    setNotice(null);
    setTableError(null);
    const loaded: LoadResult[] = [];
    try {
      for (const entry of entries) {
        const results = await sendLoad({ ...entry, tables: [] });
        remember(recordLoad(memory.current, { ...entry, tables: results.map((r) => r.name) }));
        loaded.push(...results);
      }
      return true;
    } catch (e) {
      setTableError(errorText(e));
      return false;
    } finally {
      if (loaded.length > 0) setNotice(describe(loaded));
      setTables(await listTables());
    }
  }

  async function loadAndClose(entries: Omit<LoadEntry, "tables">[]) {
    const ok = await load(entries);
    if (ok) setAddOpen(false);
    return ok;
  }

  function onLoadMarkdown(markdown: string, defaultName: string) {
    return loadAndClose([{ kind: "markdown", text: markdown, name: defaultName.trim() }]);
  }

  function onLoadCsv(files: PendingCsv[]) {
    return loadAndClose(
      files.map((f) => ({ kind: "csv" as const, text: f.text, name: f.name.trim() })),
    );
  }

  function onLoadGrid(table: GridTable) {
    return loadAndClose([{ kind: "grid", text: JSON.stringify(table), name: table.name }]);
  }

  function openAdd() {
    setTableError(null);
    setAddOpen(true);
  }

  // Below 1280 px the tables panel is a drawer over the page, closed until asked for
  // (spec 032); wider, it is a column whose open / closed state is remembered.
  const compact = useMedia("(max-width: 1279px)");
  const [drawerOpen, setDrawerOpen] = useState(false);
  const panelOpen = compact ? drawerOpen : sidebarOpen;
  function toggleSidebar() {
    if (compact) {
      setDrawerOpen((open) => !open);
      return;
    }
    setSidebarOpen((open) => {
      if (!embedded) writeSidebarOpen(!open);
      return !open;
    });
  }

  // Deleting waits a few seconds so it can be undone: the table leaves the list at once
  // and is removed from the server when the time is up (or when a query runs).
  const UNDO_MS = 6000;
  // Several deletes can wait at once, each with its own time and Undo.
  const [pendingDeletes, setPendingDeletes] = useState<string[]>([]);
  const pendingTimers = useRef(new Map<string, number>());

  async function deleteNow(name: string) {
    try {
      await deleteTable(name);
      remember(recordDelete(memory.current, name));
    } catch (e) {
      setTableError(errorText(e));
    }
    setTables(await listTables());
  }

  function forget(names: string[]) {
    for (const name of names) {
      const timer = pendingTimers.current.get(name);
      if (timer !== undefined) window.clearTimeout(timer);
      pendingTimers.current.delete(name);
    }
    setPendingDeletes((list) => list.filter((n) => !names.includes(n)));
  }

  /** Carry out every delete still waiting for its undo time (before a query runs). */
  async function commitPendingDelete() {
    const names = [...pendingTimers.current.keys()];
    forget(names);
    for (const name of names) await deleteNow(name);
  }

  function onDelete(name: string) {
    setNotice(null);
    setTableError(null);
    if (pendingTimers.current.has(name)) return;
    setPendingDeletes((list) => [...list, name]);
    pendingTimers.current.set(
      name,
      window.setTimeout(() => {
        forget([name]);
        deleteNow(name);
      }, UNDO_MS),
    );
  }

  function undoDelete(names: string[]) {
    forget(names);
  }

  /** Show a correlated subquery's steps for another outer row; stay on its answers. */
  async function chooseOuterRow(subquery: string, row: number) {
    const n = Number(subquery.replace(/^subquery /, ""));
    const next = { ...outerRows, [n]: row };
    try {
      setPlaying(false);
      const fresh = await stepsFor({ outerRows: next, rounds });
      setOuterRows(next);
      setSteps(fresh);
      const at = fresh.findIndex((s) => s.kind === "per_row" && s.detail?.subquery === subquery);
      if (at >= 0) setCurrent(at);
    } catch (e) {
      setQueryError({ kind: e instanceof ApiError ? e.kind : "error", message: errorText(e) });
    }
  }

  /** Show a recursive CTE's steps for another round (from the iterations step's strip). */
  async function chooseRound(cte: string, round: number) {
    const next = { ...rounds, [cte]: round };
    try {
      setPlaying(false);
      const fresh = await stepsFor({ outerRows, rounds: next });
      setRounds(next);
      setSteps(fresh);
      const at = fresh.findIndex((s) => s.kind === "iterations" && s.detail?.cte === cte);
      // Stay on the iterations step: it now shows that round's rows and input.
      if (at >= 0) setCurrent(at);
    } catch (e) {
      setQueryError({ kind: e instanceof ApiError ? e.kind : "error", message: errorText(e) });
    }
  }

  // Each run, and each reset, gets a number: a run that ends after a newer one began (or
  // after the next exercise cleared the Stepper) is dropped, so an old result never comes back.
  const runId = useRef(0);
  async function onRun(query: string = sql) {
    const id = ++runId.current;
    setPlaying(false);
    setTraceOrigin(null);
    // A table waiting to be deleted is gone for the query too.
    await commitPendingDelete();
    setQueryError(null);
    setRunning(true);
    await ensureTables();
    try {
      const {
        steps: fresh,
        tables: read,
        meaning: said,
      } = await runQuery(query, {}, {}, false, "en");
      if (id !== runId.current) return;
      setMeaning(said);
      setPointedStep(null);
      setQueryTables(read);
      fetched.current = new Map([
        [JSON.stringify({ outerRows: {}, rounds: {} }), Promise.resolve(fresh)],
      ]);
      setSteps(fresh);
      setRanSql(query);
      setOuterRows({});
      setRounds({});
      setCurrent(0);
      onRan?.({ sql: query, ok: true, rows: fresh.at(-1)?.rows.length ?? 0, error: null });
    } catch (e) {
      if (id !== runId.current) return;
      const error = { kind: e instanceof ApiError ? e.kind : "error", message: errorText(e) };
      setSteps([]);
      setQueryTables([]);
      setMeaning(null);
      setQueryError(error);
      onRan?.({ sql: query, ok: false, rows: null, error });
    } finally {
      if (id === runId.current) setRunning(false);
    }
  }

  // The sample shop and its example queries (spec 018). A sample table that is missing,
  // or was changed (other columns or another number of rows), is loaded again as it was,
  // so the examples always run on the data they were written for (spec 039).
  const missingSamples = samples.tables.filter((t) => {
    const have = tables.find((loaded) => loaded.name === t.name);
    if (!have) return true;
    const sample = sampleShape(t.markdown);
    return (
      have.rows.length !== sample.rows || have.columns.join("\n") !== sample.columns.join("\n")
    );
  });

  /** Load the sample tables that are missing or changed, as the samples have them. */
  async function loadSamples(): Promise<boolean> {
    if (missingSamples.length === 0) return true;
    const ok = await load(
      missingSamples.map((t) => ({ kind: "markdown" as const, text: t.markdown, name: t.name })),
    );
    setTables(await listTables());
    return ok;
  }

  async function tryExample(query: string) {
    if (!(await loadSamples())) return;
    setSql(query);
    await onRun(query);
  }

  // The course's tables, missing or changed (a sample of the same name replaced them).
  const missingCourse = COURSE_TABLES.filter((t) => {
    const have = tables.find((loaded) => loaded.name === t.name);
    if (!have) return true;
    return (
      have.rows.length !== t.rows.length ||
      have.columns.join("\n") !== t.columns.map((c) => c.name).join("\n")
    );
  });

  /** Load the course's tables that are missing or changed, typed as the seed declares. */
  async function loadCourse(): Promise<boolean> {
    if (missingCourse.length === 0) return true;
    const ok = await load(
      missingCourse.map((t) => ({ kind: "grid" as const, text: JSON.stringify(t), name: t.name })),
    );
    setTables(await listTables());
    return ok;
  }

  // A lesson's request: show its query on the course's tables, and run it when asked.
  // biome-ignore lint/correctness/useExhaustiveDependencies: only a new request counts
  useEffect(() => {
    if (!request) return;
    const loadSet = embedded ? loadCourse : loadSamples;
    if (request.run) {
      loadSet().then((ok) => {
        if (!ok) return;
        setSql(request.sql);
        onRun(request.sql);
      });
    } else {
      // A new query to write (the next exercise): what the last one showed goes away, and a
      // run still on its way is dropped.
      runId.current += 1;
      setRunning(false);
      setSql(request.sql);
      setPlaying(false);
      setSteps([]);
      setQueryTables([]);
      setMeaning(null);
      setQueryError(null);
      setRanSql("");
      setCurrent(0);
      loadSet();
    }
  }, [request?.nonce]);

  // biome-ignore lint/correctness/useExhaustiveDependencies: the callback is the lesson's
  useEffect(() => {
    onSqlChange?.(sql);
  }, [sql]);
  // biome-ignore lint/correctness/useExhaustiveDependencies: the callback is the lesson's
  useEffect(() => {
    onRunningChange?.(running);
  }, [running]);

  function onEdit(next: string) {
    setSql(next);
    setPlaying(false);
  }

  // The play order: a correlated subquery's steps once per outer row (spec 015).
  const entries = useMemo(() => timeline(steps), [steps]);
  const position = positionOf(entries, steps, current);

  // Step lists fetched for other outer rows or rounds during this run, by choice.
  type Choice = { outerRows: Record<number, number>; rounds: Record<string, number> };
  const fetched = useRef(new Map<string, Promise<Step[]>>());
  function stepsFor(choice: Choice): Promise<Step[]> {
    const key = JSON.stringify(choice);
    let found = fetched.current.get(key);
    if (!found) {
      found = runSteps(ranSql, choice.outerRows, choice.rounds, false, "en");
      // A failed fetch is not kept: the next try asks again.
      found.catch(() => fetched.current.delete(key));
      fetched.current.set(key, found);
    }
    return found;
  }

  /** The choice an entry needs, or null when the steps shown already fit it. */
  function rowsFor(t: number): Choice | null {
    const entry = entries[t];
    if (entry === undefined || entry.row === undefined) return null;
    const block = blocks(steps).find((b) =>
      entry.cte !== undefined ? b.cte === entry.cte : b.n === entry.subquery,
    );
    if (!block || block.chosen === entry.row) return null;
    if (entry.cte !== undefined) {
      return { outerRows, rounds: { ...rounds, [entry.cte]: entry.row } };
    }
    return { outerRows: { ...outerRows, [entry.subquery ?? 0]: entry.row }, rounds };
  }

  /** Go to entry `t` of the play order, fetching another row's or round's steps if needed. */
  async function goTo(t: number) {
    const entry = entries[t];
    if (!entry) return;
    const choice = rowsFor(t);
    if (choice === null) {
      setCurrent(entry.step);
      return;
    }
    try {
      const fresh = await stepsFor(choice);
      setOuterRows(choice.outerRows);
      setRounds(choice.rounds);
      setSteps(fresh);
      setCurrent(entry.step);
    } catch (e) {
      setPlaying(false);
      setQueryError({ kind: e instanceof ApiError ? e.kind : "error", message: errorText(e) });
    }
  }

  function playPause() {
    if (playing) setPlaying(false);
    else if (entries.length > 0) {
      const from = play(position, entries.length);
      if (from !== position) goTo(from);
      setPlaying(true);
    }
  }

  function resizeEditorHeight(share: number) {
    const next = clampEditorHeight(share);
    setEditorHeight(next);
    writeEditorHeight(next);
  }

  function resizeEditor(share: number) {
    const next = clampEditorShare(share);
    setEditorShare(next);
    writeEditorShare(next);
  }

  function chooseSpeed(next: Speed) {
    setSpeed(next);
    writeSpeed(next);
  }

  // The key handler below is set up once; it calls the latest functions.
  const latest = useRef({ playPause, goTo, position, last: entries.length - 1 });
  latest.current = { playPause, goTo, position, last: entries.length - 1 };

  // While playing, each step stays SPEEDS[speed] ms; any move restarts the wait. The next
  // outer row's steps are fetched ahead, so the switch does not wait for the server.
  // biome-ignore lint/correctness/useExhaustiveDependencies: goTo and stepsFor read this render
  useEffect(() => {
    if (!playing) return;
    const next = tick(position, entries.length);
    const ahead = rowsFor(next.current);
    if (ahead) stepsFor(ahead).catch(() => {});
    const timer = window.setTimeout(() => {
      goTo(next.current);
      if (!next.playing) setPlaying(false);
    }, SPEEDS[speed]);
    return () => window.clearTimeout(timer);
  }, [playing, position, speed, entries]);

  // ←/→, Home/End move along the play order and Space plays, unless the user is typing.
  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      const target = e.target as HTMLElement | null;
      if (target?.closest("input, textarea, dialog, .cm-editor, [contenteditable]")) return;
      // A focused divider uses ← / → to resize.
      if (target?.closest("[role=separator]")) return;
      const { goTo, position, last } = latest.current;
      if (e.key === "Escape") {
        setTraceOrigin(null);
        setDrawerOpen(false);
      }
      if (["ArrowRight", "ArrowLeft", "Home", "End"].includes(e.key) && last >= 0) {
        e.preventDefault();
      }
      if (e.key === "ArrowRight") goTo(Math.min(position + 1, last));
      if (e.key === "ArrowLeft") goTo(Math.max(position - 1, 0));
      if (e.key === "Home") goTo(0);
      if (e.key === "End") goTo(last);
      // A focused button or slider handles Space itself.
      if (e.key === " " && !target?.closest("button, [role=slider]")) {
        e.preventDefault();
        latest.current.playPause();
      }
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const step = steps[current];
  const traceLinks = useMemo(() => edges(steps), [steps]);
  const trace = useMemo(
    () =>
      traceOrigin && traceOrigin.step < steps.length
        ? traceRow(steps, traceOrigin, traceLinks)
        : null,
    [steps, traceLinks, traceOrigin],
  );

  const badges = useMemo(
    () => (showOrder && sql === ranSql ? orderBadges(ranSql, steps) : undefined),
    [showOrder, sql, ranSql, steps],
  );

  // The editor lights the step whose sentence is pointed at, else the current one.
  const shownStep = (pointedStep !== null ? steps[pointedStep] : undefined) ?? step;

  function pickStep(offset: number) {
    const found = stepAtOffset(steps, offset);
    if (!found) return null;
    return { label: `Step ${found.index + 1}: ${steps[found.index].label}`, span: found.span };
  }

  function pickClick(offset: number) {
    const found = stepAtOffset(steps, offset);
    if (found) setCurrent(found.index);
  }
  const viewed = tables.find((t) => t.name === viewing);
  const showMeaning = embedded && steps.length > 0 && !outputOnly;
  const showEditorLower = showMeaning || (queryError !== null && !embedded);

  return (
    <div
      className={
        compact
          ? `app sidebar-closed${drawerOpen ? " drawer-open" : ""}${embedded ? " embedded" : ""}`
          : `app${sidebarOpen ? "" : " sidebar-closed"}${embedded ? " embedded" : ""}`
      }
    >
      {/* Beside a lesson the page's own bar is the only bar (spec 040): no second header. */}
      {!embedded && (
        <header className="topbar">
          <button
            type="button"
            className="icon-button"
            aria-label={panelOpen ? "Hide tables panel" : "Show tables panel"}
            aria-expanded={panelOpen}
            aria-controls="tables-panel"
            title={panelOpen ? "Hide tables panel" : "Show tables panel"}
            onClick={toggleSidebar}
          >
            <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true">
              <rect
                x="2.5"
                y="3.5"
                width="15"
                height="13"
                rx="2"
                fill="none"
                stroke="currentColor"
              />
              <rect
                x="2.5"
                y="3.5"
                width="5.5"
                height="13"
                rx="2"
                fill="currentColor"
                opacity={panelOpen ? 0.6 : 0.15}
              />
            </svg>
          </button>
          <div className="brand">
            <svg className="mark" viewBox="0 0 20 20" aria-hidden="true">
              <rect x="2" y="3" width="16" height="3" rx="1.5" fill="var(--clause-from)" />
              <rect x="2" y="8.5" width="11" height="3" rx="1.5" fill="var(--clause-where)" />
              <rect x="2" y="14" width="6" height="3" rx="1.5" fill="var(--clause-select)" />
            </svg>
            <h1>Sandbox</h1>
          </div>
          {!embedded && (
            <a className="topbar-link" href="/" target="_top" title="Chalkline's courses">
              Courses
            </a>
          )}
          <span className="engine" title="Every step is computed by DuckDB">
            DuckDB
          </span>
          {motionButton}
        </header>
      )}

      {compact && drawerOpen && (
        // A click beside the drawer closes it (Escape and the top-bar button do too).
        // biome-ignore lint/a11y/useKeyWithClickEvents: see above
        <div className="drawer-backdrop" aria-hidden="true" onClick={() => setDrawerOpen(false)} />
      )}
      {panelOpen && (
        <TablesPanel
          tables={tables.filter((t) => !pendingDeletes.includes(t.name))}
          notice={notice}
          error={addOpen ? null : tableError}
          onAdd={openAdd}
          onView={setViewing}
          used={usedAliases(queryTables)}
          stale={sql !== ranSql}
          onDelete={onDelete}
        />
      )}

      <Dialog open={addOpen} title="Add tables" wide onClose={() => setAddOpen(false)}>
        <AddTablesForm
          error={tableError}
          onLoadMarkdown={onLoadMarkdown}
          onLoadCsv={onLoadCsv}
          onLoadGrid={onLoadGrid}
          onError={setTableError}
        />
      </Dialog>

      <Dialog
        open={viewed !== undefined}
        wide
        flush
        title={
          viewed && (
            <>
              <span className="table-name">{viewed.name}</span>{" "}
              <span className="count">
                {viewed.rows.length} {viewed.rows.length === 1 ? "row" : "rows"}
              </span>
            </>
          )
        }
        onClose={() => setViewing(null)}
      >
        {viewed && <DataTable columns={viewed.columns} types={viewed.types} rows={viewed.rows} />}
      </Dialog>

      <Workspace
        ref={workspaceRef}
        className="workspace"
        style={
          {
            "--steps-share": `${1 - editorShare}fr`,
            "--editor-share": `${editorShare}fr`,
          } as CSSProperties
        }
      >
        {/* First in the page, so it stacks on top on narrow screens; on the right when wide. */}
        <div
          // With the result alone (spec 049) nothing sits beside the editor: it takes the row.
          className={showEditorLower ? "editor-pane" : "editor-pane solo"}
          ref={editorPane}
          style={{ "--editor-height": editorHeight } as CSSProperties}
        >
          <section className="editor" aria-label="Query">
            <SqlEditor
              initialValue={sql}
              value={sql}
              onChange={onEdit}
              onRun={onRun}
              // Spans point into the text that ran; after an edit they would point astray.
              highlight={shownStep && sql === ranSql ? shownStep.highlight : null}
              colorVar={shownStep ? clauseOf(shownStep.kind).colorVar : undefined}
              // Clicking a part of the query goes to its step (spec 013), while the text ran.
              pick={sql === ranSql ? pickStep : undefined}
              onPick={sql === ranSql ? pickClick : undefined}
              // Execution order badges (spec 026), while the text is the one that ran.
              badges={badges}
              current={current}
              onBadge={setCurrent}
            />
            <div className="editor-bar">
              <span className="hint">
                <kbd>Ctrl</kbd> <kbd>Enter</kbd> to run
              </span>
              <button
                type="button"
                className={
                  showOrder ? "diagram-toggle order-toggle on" : "diagram-toggle order-toggle"
                }
                aria-pressed={showOrder}
                title="Number each clause in the order it runs"
                onClick={() => {
                  writeOrderBadges(!showOrder);
                  setShowOrder(!showOrder);
                }}
              >
                Order
              </button>
              {!embedded && <ExamplesMenu onPick={tryExample} current={sql} />}
              <button
                type="button"
                className="primary run"
                onClick={() => onRun()}
                disabled={running}
              >
                {running ? "Running…" : "Run query"}
              </button>
            </div>
          </section>

          {showEditorLower && (
            // Drag up or down to share the pane between the editor and the meaning.
            <div
              className="pane-split"
              role="separator"
              aria-orientation="horizontal"
              aria-label="Resize the editor and the meaning"
              aria-valuemin={20}
              aria-valuemax={85}
              aria-valuenow={Math.round(editorHeight * 100)}
              tabIndex={0}
              onPointerDown={(e) => e.currentTarget.setPointerCapture(e.pointerId)}
              onPointerMove={(e) => {
                const box = editorPane.current?.getBoundingClientRect();
                if (!box || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
                resizeEditorHeight((e.clientY - box.top) / box.height);
              }}
              onKeyDown={(e) => {
                if (e.key === "ArrowUp") resizeEditorHeight(editorHeight - 0.05);
                if (e.key === "ArrowDown") resizeEditorHeight(editorHeight + 0.05);
              }}
            />
          )}
          {showEditorLower && (
            <div className="editor-lower">
              {showMeaning && !queryError && (
                <Meaning
                  meaning={meaning}
                  steps={steps}
                  current={current}
                  stale={sql !== ranSql}
                  onSelect={setCurrent}
                  onPoint={setPointedStep}
                  natural={
                    llm?.available
                      ? {
                          model: llm.model,
                          on: naturalOn,
                          onToggle: () => setNaturalOn(!naturalOn),
                          result: natural?.key === naturalKey ? natural.result : null,
                          language: naturalLanguage,
                          onLanguage: (language: Language) => {
                            writeNaturalLanguage(language);
                            setNaturalLanguage(language);
                          },
                        }
                      : null
                  }
                />
              )}
              {queryError && !embedded && (
                <ErrorNote kind={queryError.kind} message={queryError.message} />
              )}
            </div>
          )}
        </div>
        <div
          className="pane-divider"
          role="separator"
          aria-orientation="vertical"
          aria-label="Resize the editor"
          aria-valuemin={25}
          aria-valuemax={60}
          aria-valuenow={Math.round(editorShare * 100)}
          tabIndex={0}
          onPointerDown={(e) => e.currentTarget.setPointerCapture(e.pointerId)}
          onPointerMove={(e) => {
            const box = workspace.current?.getBoundingClientRect();
            if (!box || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
            resizeEditor((box.right - e.clientX) / box.width);
          }}
          onKeyDown={(e) => {
            if (e.key === "ArrowLeft") resizeEditor(editorShare + 0.05);
            if (e.key === "ArrowRight") resizeEditor(editorShare - 0.05);
          }}
        />
        <div className="steps-pane">
          {/* The run order and the player stay in view while the step's table scrolls. */}
          {/* Beside a lesson the error sits right under the query, across the pane. */}
          {queryError && embedded && showErrors && (
            <ErrorNote kind={queryError.kind} message={queryError.message} />
          )}
          {outputOnly && steps.length > 0 && !queryError && (
            <RunOutput step={steps[steps.length - 1]} onOpen={onOpenSteps} />
          )}
          {steps.length > 0 && !outputOnly && (
            <div className="steps-track" ref={trackRef}>
              <Pipeline
                steps={steps}
                current={current}
                onSelect={setCurrent}
                traceSteps={trace ? new Set(trace.rows.keys()) : undefined}
                traceRemoved={trace?.removed?.step ?? null}
              />
              <PlayerBar
                steps={steps}
                entries={entries}
                position={position}
                playing={playing}
                speed={speed}
                onGo={goTo}
                onPlayPause={playPause}
                onSpeed={chooseSpeed}
                learning={embedded}
                trailing={embedded ? motionButton : undefined}
                onSkipRows={
                  afterBlock(entries, position) !== null
                    ? () => goTo(afterBlock(entries, position) ?? position)
                    : undefined
                }
              />
            </div>
          )}

          {outputOnly && steps.length > 0 ? null : step ? (
            <StepBody
              steps={steps}
              current={current}
              onSelect={setCurrent}
              onChooseOuterRow={chooseOuterRow}
              onChooseRound={chooseRound}
              trace={trace}
              onTrace={(node) =>
                setTraceOrigin((was) =>
                  node && was && was.step === node.step && was.row === node.row ? null : node,
                )
              }
            />
          ) : (
            !queryError &&
            (embedded ? (
              <div className="empty embedded-empty">
                <p className="hint">
                  Run a query to see its result here; press "Show steps" to walk through each
                  clause. The lesson's examples load the course tables themselves.
                </p>
              </div>
            ) : (
              <div className="empty welcome">
                <h2>Watch a SELECT run, one clause at a time</h2>
                <p className="hint">
                  Load your own tables on the left, or the sample shop. Then pick an example or
                  write a query in the editor.
                </p>
                <div className="welcome-load">
                  <button
                    type="button"
                    className="primary"
                    onClick={loadSamples}
                    disabled={missingSamples.length === 0}
                  >
                    {missingSamples.length === 0 ? "Sample tables loaded" : "Load sample tables"}
                  </button>
                  <span className="hint">{samples.tables.map((t) => t.name).join(", ")}</span>
                </div>
                <div className="welcome-load">
                  <button type="button" onClick={loadCourse} disabled={missingCourse.length === 0}>
                    {missingCourse.length === 0 ? "Course data loaded" : "Load the course data"}
                  </button>
                  <span className="hint">
                    The tables the lessons use: {COURSE_TABLES.map((t) => t.name).join(", ")}
                  </span>
                </div>
                <ExampleList onPick={tryExample} />
              </div>
            ))
          )}
        </div>
      </Workspace>

      {pendingDeletes.length > 0 && (
        // The newest three deletes have their own notice; older ones share a line.
        <div className="toasts">
          {pendingDeletes.length > 3 && (
            <output className="toast toast-more">
              <span>
                Deleted {pendingDeletes.length - 3} more{" "}
                {pendingDeletes.length - 3 === 1 ? "table" : "tables"}
              </span>
              <button
                type="button"
                className="link"
                onClick={() => undoDelete(pendingDeletes.slice(0, -3))}
              >
                Undo
              </button>
            </output>
          )}
          {pendingDeletes.slice(-3).map((name) => (
            <output className="toast" key={name}>
              <span>
                Deleted <strong>{name}</strong>
              </span>
              <button type="button" className="link" onClick={() => undoDelete([name])}>
                Undo
              </button>
              <span
                className="toast-timer"
                style={{ "--undo-ms": `${UNDO_MS}ms` } as CSSProperties}
              />
            </output>
          ))}
        </div>
      )}
    </div>
  );
}
