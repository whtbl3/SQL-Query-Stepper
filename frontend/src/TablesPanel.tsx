import { type DragEvent, useState } from "react";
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

type Source = "paste" | "csv";

export function TablesPanel(props: Props) {
  const { tables, notice, error, onLoadMarkdown, onLoadCsv, onDelete, onError } = props;
  const [source, setSource] = useState<Source>("paste");
  const [markdown, setMarkdown] = useState(SAMPLE_PASTE);
  const [defaultName, setDefaultName] = useState("");
  const [pending, setPending] = useState<PendingCsv[]>([]);
  const [dragging, setDragging] = useState(false);
  const [inputKey, setInputKey] = useState(0);

  async function pick(files: File[]) {
    const csvFiles = files.filter((f) => /\.csv$/i.test(f.name) || f.type === "text/csv");
    if (csvFiles.length === 0) {
      onError("Choose files ending in .csv.");
      return;
    }
    const tooBig = csvFiles.find((f) => f.size > MAX_BYTES);
    if (tooBig) {
      onError(`${tooBig.name} is larger than 1 MB. Split it or keep only the rows you need.`);
      return;
    }
    const read = await Promise.all(
      csvFiles.map(async (f) => ({
        fileName: f.name,
        name: fileToTableName(f.name),
        text: await f.text(),
      })),
    );
    setPending(read);
  }

  function onDrop(e: DragEvent) {
    e.preventDefault();
    setDragging(false);
    pick([...e.dataTransfer.files]);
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
    <aside className="sidebar">
      <section className="tables" aria-labelledby="tables-heading">
        <h2 id="tables-heading">
          Tables <span className="count">{tables.length}</span>
        </h2>
        {tables.length === 0 ? (
          <p className="hint">No tables yet. Paste Markdown tables or drop CSV files below.</p>
        ) : (
          <ul className="table-tree">
            {tables.map((t) => (
              <li key={t.name}>
                <details>
                  <summary>
                    <span className="table-name">{t.name}</span>
                    <span className="table-rows">{t.rows.length}</span>
                  </summary>
                  <ul className="columns">
                    {t.columns.map((c, i) => (
                      <li key={c}>
                        <span>{c}</span>
                        <span className={`type-tag type-${t.types[i].toLowerCase()}`}>
                          {t.types[i].toLowerCase()}
                        </span>
                      </li>
                    ))}
                  </ul>
                  <div className="preview">
                    <DataTable columns={t.columns} rows={t.rows} />
                  </div>
                </details>
                <button
                  type="button"
                  className="icon-button delete"
                  aria-label={`Delete table ${t.name}`}
                  title={`Delete ${t.name}`}
                  onClick={() => onDelete(t.name)}
                >
                  ×
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="add-data" aria-labelledby="add-heading">
        <h2 id="add-heading">Add tables</h2>
        <div className="segmented">
          <button
            type="button"
            aria-pressed={source === "paste"}
            onClick={() => setSource("paste")}
          >
            Paste Markdown
          </button>
          <button type="button" aria-pressed={source === "csv"} onClick={() => setSource("csv")}>
            Upload CSV
          </button>
        </div>

        {source === "paste" ? (
          <>
            <textarea
              className="paste"
              rows={11}
              value={markdown}
              onChange={(e) => setMarkdown(e.target.value)}
              spellCheck={false}
              aria-label="Markdown tables, each with a name line above it"
            />
            <label className="field">
              <span>Name for a single table without a name line</span>
              <input
                value={defaultName}
                onChange={(e) => setDefaultName(e.target.value)}
                placeholder="e.g. orders"
              />
            </label>
            <button
              type="button"
              className="primary"
              onClick={() => onLoadMarkdown(markdown, defaultName)}
            >
              Load tables
            </button>
          </>
        ) : (
          <>
            <label
              className={dragging ? "dropzone dragging" : "dropzone"}
              onDragOver={(e) => {
                e.preventDefault();
                setDragging(true);
              }}
              onDragLeave={() => setDragging(false)}
              onDrop={onDrop}
            >
              <input
                key={inputKey}
                type="file"
                accept=".csv,text/csv"
                multiple
                onChange={(e) => pick([...(e.target.files ?? [])])}
              />
              <strong>Drop CSV files here</strong>
              <span>or click to choose. Up to 1 MB and 1,000 rows each.</span>
            </label>
            {pending.length > 0 && (
              <div className="pending">
                {pending.map((p, i) => (
                  <label className="field" key={p.fileName}>
                    <span>Table name for {p.fileName}</span>
                    <input value={p.name} onChange={(e) => rename(i, e.target.value)} />
                  </label>
                ))}
                <button type="button" className="primary" onClick={upload}>
                  Upload {pending.length} {pending.length === 1 ? "file" : "files"}
                </button>
              </div>
            )}
          </>
        )}

        {notice && <output className="banner ok">{notice}</output>}
        {error && (
          <p className="banner bad" role="alert">
            {error}
          </p>
        )}
      </section>
    </aside>
  );
}
