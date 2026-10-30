import type { TableInfo } from "./api";

interface Props {
  tables: TableInfo[];
  notice: string | null;
  error: string | null;
  onAdd: () => void;
  onView: (name: string) => void;
  onDelete: (name: string) => void;
}

/** Sidebar: the loaded tables. Adding tables happens in a dialog so this list never moves. */
export function TablesPanel({ tables, notice, error, onAdd, onView, onDelete }: Props) {
  return (
    <aside className="sidebar" id="tables-panel" aria-labelledby="tables-heading">
      <div className="sidebar-head">
        <h2 id="tables-heading">
          Tables <span className="count">{tables.length}</span>
        </h2>
        <button type="button" className="primary small" onClick={onAdd}>
          + Add tables
        </button>
      </div>

      {notice && <output className="banner ok">{notice}</output>}
      {error && (
        <p className="banner bad" role="alert">
          {error}
        </p>
      )}

      <div className="sidebar-scroll">
        {tables.length === 0 ? (
          <div className="sidebar-empty">
            <p>No tables yet.</p>
            <p className="hint">Paste Markdown tables or upload CSV files to start.</p>
          </div>
        ) : (
          <ul className="table-tree">
            {tables.map((t) => (
              <li key={t.name}>
                <details>
                  <summary>
                    <span className="table-name">{t.name}</span>
                    <span className="table-rows">
                      {t.rows.length} {t.rows.length === 1 ? "row" : "rows"}
                    </span>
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
                  <div className="table-actions">
                    <button type="button" className="link" onClick={() => onView(t.name)}>
                      View rows
                    </button>
                    <button type="button" className="link danger" onClick={() => onDelete(t.name)}>
                      Delete
                    </button>
                  </div>
                </details>
              </li>
            ))}
          </ul>
        )}
      </div>
    </aside>
  );
}
