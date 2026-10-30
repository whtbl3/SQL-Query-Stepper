import { type ChangeEvent, useState } from "react";
import { DataTable } from "./DataTable";
import type { TableInfo } from "./api";
import { fileToTableName } from "./tableName";

const MAX_BYTES = 1_000_000;

const SAMPLE_PASTE = `customers
| customer_id | name  |
|-------------|-------|
| 1           | Alice |
| 2           | Bob   |
| 3           | Carol |
| 4           | Dan   |

orders
| order_id | customer_id | status    |
|----------|-------------|-----------|
| 1        | 1           | Completed |
| 2        | 1           | Cancelled |
| 3        | 2           | Cancelled |
| 4        | 3           | Completed |
| 5        | NULL        | Completed |`;

export interface PendingCsv {
  fileName: string;
  name: string;
  text: string;
}

interface Props {
  tables: TableInfo[];
  notice: string | null;
  error: string | null;
  onLoadMarkdown: (markdown: string, defaultName: string) => Promise<boolean>;
  onLoadCsv: (files: PendingCsv[]) => Promise<boolean>;
  onDelete: (name: string) => void;
  onError: (message: string) => void;
}

export function TablesPanel(props: Props) {
  const { tables, notice, error, onLoadMarkdown, onLoadCsv, onDelete, onError } = props;
  const [markdown, setMarkdown] = useState(SAMPLE_PASTE);
  const [defaultName, setDefaultName] = useState("");
  const [pending, setPending] = useState<PendingCsv[]>([]);
  const [inputKey, setInputKey] = useState(0);

  async function onPickFiles(e: ChangeEvent<HTMLInputElement>) {
    const files = [...(e.target.files ?? [])];
    const tooBig = files.find((f) => f.size > MAX_BYTES);
    if (tooBig) {
      onError(`${tooBig.name} is larger than 1 MB.`);
      return;
    }
    const read = await Promise.all(
      files.map(async (f) => ({
        fileName: f.name,
        name: fileToTableName(f.name),
        text: await f.text(),
      })),
    );
    setPending(read);
  }

  function rename(index: number, name: string) {
    setPending((list) => list.map((p, i) => (i === index ? { ...p, name } : p)));
  }

  async function upload() {
    if (await onLoadCsv(pending)) {
      setPending([]);
      setInputKey((k) => k + 1); // clear the file input
    }
  }

  return (
    <aside className="panel">
      <h2>Tables</h2>

      <label>
        Paste Markdown tables (a name line above each)
        <textarea
          rows={12}
          value={markdown}
          onChange={(e) => setMarkdown(e.target.value)}
          spellCheck={false}
        />
      </label>
      <label>
        Name, if the paste has one table and no name line
        <input value={defaultName} onChange={(e) => setDefaultName(e.target.value)} />
      </label>
      <button type="button" onClick={() => onLoadMarkdown(markdown, defaultName)}>
        Load pasted tables
      </button>

      <label>
        Or upload CSV files
        <input key={inputKey} type="file" accept=".csv,text/csv" multiple onChange={onPickFiles} />
      </label>
      {pending.length > 0 && (
        <div className="pending">
          {pending.map((p, i) => (
            <label key={p.fileName}>
              {p.fileName} → table
              <input value={p.name} onChange={(e) => rename(i, e.target.value)} />
            </label>
          ))}
          <button type="button" onClick={upload}>
            Upload {pending.length} CSV {pending.length === 1 ? "file" : "files"}
          </button>
        </div>
      )}

      {notice && <p className="notice">{notice}</p>}
      {error && <p className="error">{error}</p>}

      {tables.length === 0 ? (
        <p className="muted">No tables loaded yet.</p>
      ) : (
        <ul className="table-list">
          {tables.map((t) => (
            <li key={t.name}>
              <details>
                <summary>
                  <strong>{t.name}</strong>{" "}
                  <span className="muted">
                    {t.columns.map((c, i) => `${c} ${t.types[i]}`).join(", ")} · {t.rows.length}{" "}
                    rows
                  </span>
                </summary>
                <div className="scroll">
                  <DataTable columns={t.columns} types={t.types} rows={t.rows} />
                </div>
              </details>
              <button type="button" className="small" onClick={() => onDelete(t.name)}>
                Delete
              </button>
            </li>
          ))}
        </ul>
      )}
    </aside>
  );
}
