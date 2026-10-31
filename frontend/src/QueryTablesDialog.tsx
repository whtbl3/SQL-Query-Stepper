import { useEffect } from "react";
import { DataTable } from "./DataTable";
import { Dialog } from "./Dialog";
import type { QueryTable, TableInfo } from "./api";
import { usedColumnsByTable, usedIndexes } from "./queryTables";

interface Props {
  /** null: closed; "": open at the first table; a name: open at that table. */
  at: string | null;
  queryTables: QueryTable[];
  tables: TableInfo[];
  onClose: () => void;
}

/** Every loaded table the last run read, one after another, with the columns the query
 *  uses stressed and the rest faint (spec 019). */
export function QueryTablesDialog({ at, queryTables, tables, onClose }: Props) {
  const used = usedColumnsByTable(queryTables);
  const shown = [...used.keys()]
    .map((name) => tables.find((t) => t.name === name))
    .filter((t): t is TableInfo => t !== undefined);

  // Opened from one table's chip: bring that table into view.
  useEffect(() => {
    if (at) document.getElementById(`query-table-${at}`)?.scrollIntoView({ block: "start" });
  }, [at]);

  return (
    <Dialog open={at !== null} wide flush title="Tables in this query" onClose={onClose}>
      {shown.map((t) => {
        const columns = used.get(t.name) ?? [];
        const marked = usedIndexes(t.columns, columns);
        const aliases = queryTables
          .filter((q) => q.kind === "table" && q.name === t.name && q.alias)
          .map((q) => q.alias);
        return (
          <section key={t.name} id={`query-table-${t.name}`} className="query-table-section">
            <h3>
              {t.name}
              {aliases.length > 0 && <span className="count">as {aliases.join(", ")}</span>}
              <span className="count">
                {t.rows.length} {t.rows.length === 1 ? "row" : "rows"}
              </span>
            </h3>
            {columns.length > 0 && (
              <p className="dialog-note">
                This query reads <strong>{columns.join(", ")}</strong>; the other columns are faint.
              </p>
            )}
            <DataTable
              columns={t.columns}
              types={t.types}
              rows={t.rows}
              markedColumns={marked}
              dimmedColumns={
                columns.length > 0
                  ? t.columns.flatMap((_, i) => (marked.includes(i) ? [] : [i]))
                  : []
              }
            />
          </section>
        );
      })}
    </Dialog>
  );
}
