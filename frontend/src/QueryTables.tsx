import type { QueryTable } from "./api";
import { chipLabel } from "./queryTables";

interface Props {
  tables: QueryTable[];
  /** The editor's text is no longer the text that ran. */
  stale: boolean;
  /** Open the tables dialog (at one table, or at the first). */
  onOpenTable: (name: string | null) => void;
  onOpenSource: (name: string) => void;
}

/** "Tables in this query" (spec 019): a chip per table, CTE or subquery the last run read;
 *  a table opens its rows with the used columns stressed, a CTE / subquery its step. */
export function QueryTables({ tables, stale, onOpenTable, onOpenSource }: Props) {
  if (tables.length === 0) return null;
  return (
    <div className="query-tables">
      <span className="query-tables-title">Tables in this query</span>
      <ul>
        {tables.map((t) => (
          <li key={`${t.kind}-${t.name}-${t.alias ?? ""}`}>
            <button
              type="button"
              className={`query-table ${t.kind}`}
              title={
                t.kind === "table"
                  ? `Show ${t.name}${t.columns.length ? `; this query reads ${t.columns.join(", ")}` : ""}`
                  : `Go to the step that holds the rows of ${t.name}`
              }
              onClick={() => (t.kind === "table" ? onOpenTable(t.name) : onOpenSource(t.name))}
            >
              {chipLabel(t)}
            </button>
          </li>
        ))}
      </ul>
      {stale && <span className="hint">from the last run</span>}
      {tables.some((t) => t.kind === "table") && (
        <button type="button" className="link view-all" onClick={() => onOpenTable(null)}>
          View tables
        </button>
      )}
    </div>
  );
}
