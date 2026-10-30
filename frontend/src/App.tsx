import { useState } from "react";
import { ApiError, type Step, loadTable, runSteps } from "./api";
import { formatCell } from "./format";

const SAMPLE_TABLE = `| customer_id | name  |
|-------------|-------|
| 1           | Alice |
| 2           | Bob   |
| 3           | Carol |
| 4           | Dan   |`;

function errorText(e: unknown): string {
  if (e instanceof ApiError) return `${e.kind}: ${e.message}`;
  return e instanceof Error ? e.message : String(e);
}

export function App() {
  const [tableName, setTableName] = useState("customers");
  const [markdown, setMarkdown] = useState(SAMPLE_TABLE);
  const [loaded, setLoaded] = useState<string[]>([]);
  const [sql, setSql] = useState("SELECT name FROM customers");
  const [steps, setSteps] = useState<Step[]>([]);
  const [current, setCurrent] = useState(0);
  const [error, setError] = useState<string | null>(null);

  async function onLoad() {
    setError(null);
    try {
      const result = await loadTable(tableName.trim(), markdown);
      setLoaded((names) => [...names.filter((n) => n !== result.name), result.name]);
    } catch (e) {
      setError(errorText(e));
    }
  }

  async function onRun() {
    setError(null);
    try {
      setSteps(await runSteps(sql));
      setCurrent(0);
    } catch (e) {
      setSteps([]);
      setError(errorText(e));
    }
  }

  const step = steps[current];

  return (
    <div className="layout">
      <aside className="panel">
        <h2>Tables</h2>
        <label>
          Name
          <input value={tableName} onChange={(e) => setTableName(e.target.value)} />
        </label>
        <label>
          Markdown table
          <textarea
            rows={10}
            value={markdown}
            onChange={(e) => setMarkdown(e.target.value)}
            spellCheck={false}
          />
        </label>
        <button type="button" onClick={onLoad}>
          Load table
        </button>
        {loaded.length > 0 && <p className="muted">Loaded: {loaded.join(", ")}</p>}
      </aside>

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

        {error && <p className="error">{error}</p>}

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
            <table>
              <thead>
                <tr>
                  {step.columns.map((c) => (
                    <th key={c}>{c}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {step.rows.map((row, r) => (
                  // Rows have no stable id in the API yet; order is stable per step.
                  // biome-ignore lint/suspicious/noArrayIndexKey: see above
                  <tr key={r} className={step.row_status[r]}>
                    {row.map((cell, c) => (
                      <td key={step.columns[c]} className={cell === null ? "null" : ""}>
                        {formatCell(cell)}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
            <p className="muted">{step.rows.length} rows</p>
          </section>
        )}
      </main>
    </div>
  );
}
