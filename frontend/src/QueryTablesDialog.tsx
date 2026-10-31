import { useEffect, useState } from "react";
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

/** The loaded tables the last run read (spec 019), one at a time with a tab per table;
 *  each column is tagged "used" or "not used" by the query, and unused ones are faint. */
export function QueryTablesDialog({ at, queryTables, tables, onClose }: Props) {
  const used = usedColumnsByTable(queryTables);
  const shown = [...used.keys()]
    .map((name) => tables.find((t) => t.name === name))
    .filter((t): t is TableInfo => t !== undefined);
  const [active, setActive] = useState<string | null>(null);

  // Opened from a table's chip: that table; from "View tables": the first.
  useEffect(() => {
    if (at !== null) setActive(at || null);
  }, [at]);

  const table = shown.find((t) => t.name === active) ?? shown[0];
  const columns = table ? (used.get(table.name) ?? []) : [];
  const marked = table ? usedIndexes(table.columns, columns) : [];
  const aliases = (name: string) =>
    queryTables.filter((q) => q.kind === "table" && q.name === name && q.alias).map((q) => q.alias);

  return (
    <Dialog open={at !== null} wide flush title="Tables in this query" onClose={onClose}>
      <div className="table-tabs" role="tablist" aria-label="Tables in this query">
        {shown.map((t) => (
          <button
            key={t.name}
            type="button"
            role="tab"
            aria-selected={t === table}
            className="table-tab"
            onClick={() => setActive(t.name)}
          >
            {t.name}
            {aliases(t.name).length > 0 && (
              <span className="alias"> {aliases(t.name).join(", ")}</span>
            )}
            <span className="count">{t.rows.length}</span>
          </button>
        ))}
      </div>
      {table && (
        <div role="tabpanel">
          <p className="dialog-note">
            {columns.length === 0
              ? "This query reads no column of this table by name."
              : marked.length === table.columns.length
                ? `This query reads every column of ${table.name}.`
                : `This query reads ${columns.join(", ")} from ${table.name}; the other columns are faded.`}
          </p>
          <DataTable
            columns={table.columns}
            types={table.types}
            rows={table.rows}
            columnTags={table.columns.map((_, i) =>
              marked.includes(i)
                ? { text: "used", tone: "used" }
                : { text: "not used", tone: "unused" },
            )}
            dimmedColumns={table.columns.flatMap((_, i) => (marked.includes(i) ? [] : [i]))}
          />
        </div>
      )}
    </Dialog>
  );
}
