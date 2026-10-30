import { type CSSProperties, useCallback, useEffect, useRef, useState } from "react";
import { AddTablesForm, type PendingCsv } from "./AddTablesForm";
import { DataTable } from "./DataTable";
import { Dialog } from "./Dialog";
import { GroupOutline } from "./GroupOutline";
import { JoinInputs } from "./JoinInputs";
import { Pipeline } from "./Pipeline";
import { SqlEditor } from "./SqlEditor";
import { TablesPanel } from "./TablesPanel";
import { UnmatchedList } from "./UnmatchedList";
import { WindowView } from "./WindowView";
import {
  ApiError,
  type LoadResult,
  type RowStatus,
  type Step,
  type TableInfo,
  deleteTable,
  listTables,
  loadCsv,
  loadMarkdown,
  runSteps,
} from "./api";
import { clauseOf, stepDetail, stepKeyword } from "./clause";
import { type Hover, emphasis } from "./matchColors";
import { filtersRows, headerNotes, tailColumns, truthColumns, visibleRows } from "./stepView";
import {
  type LoadEntry,
  needsRestore,
  readMemory,
  recordDelete,
  recordLoad,
  restore,
  writeMemory,
} from "./storage";
import { type Theme, applyTheme, readSidebarOpen, readTheme, writeSidebarOpen } from "./theme";

function errorText(e: unknown): string {
  return e instanceof Error ? e.message : String(e);
}

function describe(results: LoadResult[]): string {
  return results
    .map((r) => `${r.replaced ? "Replaced" : "Loaded"} ${r.name} (${r.row_count} rows)`)
    .join(", ");
}

function sendLoad(entry: LoadEntry): Promise<LoadResult[]> {
  return entry.kind === "markdown"
    ? loadMarkdown(entry.text, entry.name)
    : loadCsv(entry.name, entry.text);
}

export function App() {
  const memory = useRef(readMemory());
  const restoring = useRef<Promise<void> | null>(null);
  const [tables, setTables] = useState<TableInfo[]>([]);
  const [notice, setNotice] = useState<string | null>(null);
  const [tableError, setTableError] = useState<string | null>(null);
  const [sql, setSql] = useState("SELECT name FROM customers");
  const [steps, setSteps] = useState<Step[]>([]);
  const [current, setCurrent] = useState(0);
  const [queryError, setQueryError] = useState<{ kind: string; message: string } | null>(null);
  const [running, setRunning] = useState(false);
  const [theme, setTheme] = useState<Theme>(readTheme);
  const [sidebarOpen, setSidebarOpen] = useState(readSidebarOpen);
  const [addOpen, setAddOpen] = useState(false);
  const [viewing, setViewing] = useState<string | null>(null);
  const [hideRemoved, setHideRemoved] = useState(false);
  const [hover, setHover] = useState<Hover>(null);
  // A hovered row belongs to one step; forget it when the step changes.
  // biome-ignore lint/correctness/useExhaustiveDependencies: reset on step change only
  useEffect(() => setHover(null), [current, steps]);

  useEffect(() => applyTheme(theme), [theme]);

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

  function openAdd() {
    setTableError(null);
    setAddOpen(true);
  }

  function toggleSidebar() {
    setSidebarOpen((open) => {
      writeSidebarOpen(!open);
      return !open;
    });
  }

  async function onDelete(name: string) {
    setNotice(null);
    setTableError(null);
    try {
      await deleteTable(name);
      remember(recordDelete(memory.current, name));
      setNotice(`Deleted ${name}`);
    } catch (e) {
      setTableError(errorText(e));
    }
    setTables(await listTables());
  }

  async function onRun() {
    setQueryError(null);
    setRunning(true);
    await ensureTables();
    try {
      setSteps(await runSteps(sql));
      setCurrent(0);
    } catch (e) {
      setSteps([]);
      setQueryError({
        kind: e instanceof ApiError ? e.kind : "error",
        message: errorText(e),
      });
    } finally {
      setRunning(false);
    }
  }

  // ←/→ move between steps, unless the user is typing somewhere.
  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      const target = e.target as HTMLElement | null;
      if (target?.closest("input, textarea, dialog, .cm-editor, [contenteditable]")) return;
      if (e.key === "ArrowRight") setCurrent((i) => Math.min(i + 1, Math.max(steps.length - 1, 0)));
      if (e.key === "ArrowLeft") setCurrent((i) => Math.max(i - 1, 0));
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [steps.length]);

  const step = steps[current];
  const clause = step ? clauseOf(step.kind) : null;
  const statuses = step ? [...new Set(step.row_status)] : [];
  const nextTheme = theme === "dark" ? "light" : "dark";
  const viewed = tables.find((t) => t.name === viewing);

  return (
    <div className={sidebarOpen ? "app" : "app sidebar-closed"}>
      <header className="topbar">
        <button
          type="button"
          className="icon-button"
          aria-label={sidebarOpen ? "Hide tables panel" : "Show tables panel"}
          aria-expanded={sidebarOpen}
          aria-controls="tables-panel"
          title={sidebarOpen ? "Hide tables panel" : "Show tables panel"}
          onClick={toggleSidebar}
        >
          <svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true">
            <rect x="2.5" y="3.5" width="15" height="13" rx="2" fill="none" stroke="currentColor" />
            <rect
              x="2.5"
              y="3.5"
              width="5.5"
              height="13"
              rx="2"
              fill="currentColor"
              opacity={sidebarOpen ? 0.6 : 0.15}
            />
          </svg>
        </button>
        <div className="brand">
          <svg className="mark" viewBox="0 0 20 20" aria-hidden="true">
            <rect x="2" y="3" width="16" height="3" rx="1.5" fill="var(--clause-from)" />
            <rect x="2" y="8.5" width="11" height="3" rx="1.5" fill="var(--clause-where)" />
            <rect x="2" y="14" width="6" height="3" rx="1.5" fill="var(--clause-select)" />
          </svg>
          <h1>SQL Query Stepper</h1>
        </div>
        <span className="engine" title="Every step is computed by DuckDB">
          DuckDB
        </span>
        <button
          type="button"
          className="icon-button theme-toggle"
          aria-label={`Switch to ${nextTheme} theme`}
          title={`Switch to ${nextTheme} theme`}
          onClick={() => setTheme(nextTheme)}
        >
          {theme === "dark" ? "☀" : "☾"}
        </button>
      </header>

      {sidebarOpen && (
        <TablesPanel
          tables={tables}
          notice={notice}
          error={addOpen ? null : tableError}
          onAdd={openAdd}
          onView={setViewing}
          onDelete={onDelete}
        />
      )}

      <Dialog open={addOpen} title="Add tables" onClose={() => setAddOpen(false)}>
        <AddTablesForm
          error={tableError}
          onLoadMarkdown={onLoadMarkdown}
          onLoadCsv={onLoadCsv}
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

      <main className="workspace">
        <section className="editor" aria-label="Query">
          <SqlEditor initialValue={sql} onChange={setSql} onRun={onRun} />
          <div className="editor-bar">
            <span className="hint">
              <kbd>Ctrl</kbd> <kbd>Enter</kbd> runs the query
            </span>
            <button type="button" className="primary run" onClick={onRun} disabled={running}>
              {running ? "Running…" : "Run query"}
            </button>
          </div>
        </section>

        {queryError && (
          <div className="query-error" role="alert">
            <span className="kind">{queryError.kind.replace("_", " ")}</span>
            <p>{queryError.message}</p>
          </div>
        )}

        {steps.length > 0 && <Pipeline steps={steps} current={current} onSelect={setCurrent} />}

        {step && clause ? (
          <section
            className="result"
            style={{ "--clause": `var(${clause.colorVar})` } as CSSProperties}
            aria-label={`Step ${current + 1}: ${step.label}`}
          >
            <header className="result-head">
              <h2>
                <span className="result-keyword">{stepKeyword(step)}</span> {stepDetail(step)}
              </h2>
              {step.sql && <code>{step.sql}</code>}
              {filtersRows(step) && (
                <label className="switch">
                  <input
                    type="checkbox"
                    checked={hideRemoved}
                    onChange={(e) => setHideRemoved(e.target.checked)}
                  />
                  Hide removed rows
                </label>
              )}
              {step.kind !== "window" && step.kind !== "group" && (
                <ul className="legend">
                  {statuses.map((s) => (
                    <li key={s} className={`status-${s}`}>
                      {STATUS_TEXT[s]}
                    </li>
                  ))}
                </ul>
              )}
            </header>
            {step.kind === "join" && steps[current - 1] && (
              <JoinInputs
                step={step}
                previous={steps[current - 1]}
                hover={hover}
                onHover={setHover}
              />
            )}
            <div className="result-scroll">
              {step.kind === "group" ? (
                <GroupOutline key={current} step={step} />
              ) : step.kind === "window" ? (
                <WindowView key={current} step={step} />
              ) : (
                <DataTable
                  columns={step.columns}
                  rows={step.rows}
                  rowStatus={step.row_status}
                  sourceNames={step.source_names}
                  sources={step.sources}
                  reasons={step.reasons}
                  checks={truthColumns(step)}
                  rowIndexes={visibleRows(step, hideRemoved && filtersRows(step))}
                  {...joinColoring(step, hover, setHover)}
                  extraColumns={tailColumns(step)}
                  headerNotes={headerNotes(step)}
                  markedColumns={step.detail?.sort_columns}
                />
              )}
            </div>
            {step.detail?.notes?.map((note) => (
              <p key={note} className="result-note">
                Note: {note}
              </p>
            ))}
            <UnmatchedList rows={step.detail?.unmatched ?? []} sourceNames={step.source_names} />
            <p className="result-foot">
              Step {current + 1} of {steps.length}. Use ← and → to move between steps.
            </p>
          </section>
        ) : (
          !queryError && (
            <div className="empty">
              <p>Load tables on the left, write a SELECT above, then run it.</p>
              <p className="hint">
                Each logical step of the query will show up here as its own table.
              </p>
            </div>
          )
        )}
      </main>
    </div>
  );
}

/** Join steps: result rows light up with the pointed-at row's pairs, and can be pointed at. */
function joinColoring(step: Step, hover: Hover, setHover: (hover: Hover) => void) {
  const match = step.detail?.match;
  if (step.kind !== "join" || !match || step.detail?.colorable === false) return {};
  const emph = emphasis(hover, step.sources);
  return {
    rowGroups: match.result,
    emphasized: emph.active ? (r: number) => emph.result(step.sources[r] ?? []) : null,
    keyColumns: step.detail?.key_columns,
    onRowHover: (r: number | null) =>
      setHover(r === null ? null : { side: "result", rids: step.sources[r] ?? [] }),
  };
}

const STATUS_TEXT: Record<RowStatus, string> = {
  added: "Rows read from the table",
  kept: "Rows kept from the previous step",
  removed: "Rows removed at this step",
  matched: "Rows that found a match",
  null_extended: "Rows with no match, padded with NULL",
};
