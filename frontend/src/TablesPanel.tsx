import type { TableInfo } from "./api";

interface Props {
  tables: TableInfo[];
  notice: string | null;
  error: string | null;
  onAdd: () => void;
  onView: (name: string) => void;
  onDelete: (name: string) => void;
  /** The loaded tables the last run read, with the aliases it gave them (spec 019). */
  used?: Map<string, string[]>;
  /** The editor's text is no longer the text that ran. */
  stale?: boolean;
}

/** Sidebar: the loaded tables. Adding tables happens in a dialog so this list never moves.
 *  After a run, the tables the query reads come first, under their own heading. */
export function TablesPanel({
  tables,
  notice,
  error,
  onAdd,
  onView,
  onDelete,
  used = new Map(),
  stale = false,
}: Props) {
  const inQuery = tables.filter((t) => used.has(t.name));
  const others = tables.filter((t) => !used.has(t.name));

  const item = (t: TableInfo) => {
    const aliases = (used.get(t.name) ?? []).filter((a) => a && a !== t.name);
    return (
      <li key={t.name} className={used.has(t.name) ? "used" : undefined}>
        <details>
          <summary>
            <span className="table-name">{t.name}</span>
            {aliases.length > 0 && <span className="table-alias">as {aliases.join(", ")}</span>}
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
    );
  };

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
        ) : inQuery.length === 0 ? (
          <ul className="table-tree">{tables.map(item)}</ul>
        ) : (
          <>
            <h3 className="table-section">
              {stale ? "Used by the last run" : "Used by this query"}
            </h3>
            <ul className="table-tree in-query">{inQuery.map(item)}</ul>
            {others.length > 0 && (
              <>
                <h3 className="table-section">Other tables</h3>
                <ul className="table-tree others">{others.map(item)}</ul>
              </>
            )}
          </>
        )}
      </div>
    </aside>
  );
}
