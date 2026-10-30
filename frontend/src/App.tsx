import { type CSSProperties, useCallback, useEffect, useRef, useState } from "react";
import { DataTable } from "./DataTable";
import { Pipeline } from "./Pipeline";
import { SqlEditor } from "./SqlEditor";
import { type PendingCsv, TablesPanel } from "./TablesPanel";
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
import { clauseOf, stepDetail } from "./clause";
import {
  type LoadEntry,
  needsRestore,
  readMemory,
  recordDelete,
  recordLoad,
  restore,
  writeMemory,
} from "./storage";
import { type Theme, applyTheme, readTheme } from "./theme";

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

  function onLoadMarkdown(markdown: string, defaultName: string) {
    return load([{ kind: "markdown", text: markdown, name: defaultName.trim() }]);
  }

  function onLoadCsv(files: PendingCsv[]) {
    return load(files.map((f) => ({ kind: "csv" as const, text: f.text, name: f.name.trim() })));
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
      if (target?.closest("input, textarea, .cm-editor, [contenteditable]")) return;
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

  return (
    <div className="app">
      <header className="topbar">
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

      <TablesPanel
        tables={tables}
        notice={notice}
        error={tableError}
        onLoadMarkdown={onLoadMarkdown}
        onLoadCsv={onLoadCsv}
        onDelete={onDelete}
        onError={setTableError}
      />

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
                <span className="result-keyword">{clause.keyword}</span> {stepDetail(step)}
              </h2>
              <code>{step.sql}</code>
              <ul className="legend">
                {statuses.map((s) => (
                  <li key={s} className={`status-${s}`}>
                    {STATUS_TEXT[s]}
                  </li>
                ))}
              </ul>
            </header>
            <div className="result-scroll">
              <DataTable columns={step.columns} rows={step.rows} rowStatus={step.row_status} />
            </div>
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

const STATUS_TEXT: Record<RowStatus, string> = {
  added: "Rows read from the table",
  kept: "Rows kept from the previous step",
  removed: "Rows removed at this step",
  null_extended: "Rows padded with NULL",
};
