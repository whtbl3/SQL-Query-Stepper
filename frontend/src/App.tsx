import { useCallback, useEffect, useRef, useState } from "react";
import { DataTable } from "./DataTable";
import { type PendingCsv, TablesPanel } from "./TablesPanel";
import {
  ApiError,
  type LoadResult,
  type Step,
  type TableInfo,
  deleteTable,
  listTables,
  loadCsv,
  loadMarkdown,
  runSteps,
} from "./api";
import {
  type LoadEntry,
  needsRestore,
  readMemory,
  recordDelete,
  recordLoad,
  restore,
  writeMemory,
} from "./storage";

function errorText(e: unknown): string {
  if (e instanceof ApiError) return `${e.kind}: ${e.message}`;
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
  const [queryError, setQueryError] = useState<string | null>(null);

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
    await ensureTables();
    try {
      setSteps(await runSteps(sql));
      setCurrent(0);
    } catch (e) {
      setSteps([]);
      setQueryError(errorText(e));
    }
  }

  const step = steps[current];

  return (
    <div className="layout">
      <TablesPanel
        tables={tables}
        notice={notice}
        error={tableError}
        onLoadMarkdown={onLoadMarkdown}
        onLoadCsv={onLoadCsv}
        onDelete={onDelete}
        onError={setTableError}
      />

      <main className="main">
        <h1>SQL Query Stepper</h1>
        <textarea
          className="sql"
          rows={4}
          value={sql}
          onChange={(e) => setSql(e.target.value)}
          spellCheck={false}
        />
        <button type="button" onClick={onRun}>
          Run
        </button>

        {queryError && <p className="error">{queryError}</p>}

        {steps.length > 0 && (
          <nav className="steps">
            {steps.map((s, i) => (
              <button
                type="button"
                key={`${s.kind}-${i}`}
                className={i === current ? "active" : ""}
                onClick={() => setCurrent(i)}
              >
                {i + 1}. {s.label}
              </button>
            ))}
          </nav>
        )}

        {step && (
          <section>
            <code className="muted">{step.sql}</code>
            <DataTable columns={step.columns} rows={step.rows} rowStatus={step.row_status} />
            <p className="muted">{step.rows.length} rows</p>
          </section>
        )}
      </main>
    </div>
  );
}
