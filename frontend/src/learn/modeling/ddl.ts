import type { Table } from "./grade";

const SQL_TYPE_MAP: Record<string, string> = {
  STRING: "TEXT",
  TEXT: "TEXT",
  VARCHAR: "VARCHAR(255)",
  INT: "INTEGER",
  INTEGER: "INTEGER",
  BIGINT: "BIGINT",
  DOUBLE: "DOUBLE PRECISION",
  FLOAT: "DOUBLE PRECISION",
  DECIMAL: "NUMERIC(12, 2)",
  NUMERIC: "NUMERIC(12, 2)",
  DATE: "DATE",
  TIMESTAMP: "TIMESTAMPTZ",
  DATETIME: "TIMESTAMPTZ",
  BOOLEAN: "BOOLEAN",
  BOOL: "BOOLEAN",
};

const refTable = (ref: string) => ref.split(".")[0]?.trim().toLowerCase() ?? "";
const refColumn = (ref: string) => ref.split(".")[1]?.trim() ?? "";

/** Orders tables topologically so referenced tables (dimensions/hubs) appear before facts/links. */
function topoOrder(tables: Table[]): Table[] {
  const byName = new Map(tables.map((t) => [t.name.toLowerCase(), t]));
  const state = new Map<string, "visiting" | "done">();
  const out: Table[] = [];

  const visit = (t: Table) => {
    const key = t.name.toLowerCase();
    if (state.has(key)) return;
    state.set(key, "visiting");
    for (const col of t.columns) {
      if (!col.ref) continue;
      const target = byName.get(refTable(col.ref));
      if (target && target !== t) visit(target);
    }
    state.set(key, "done");
    out.push(t);
  };

  for (const t of tables) visit(t);
  return out;
}

/** Generates executable PostgreSQL / Warehouse CREATE TABLE DDL from a canvas schema. */
export function generateSqlDdl(tables: Table[]): string {
  if (tables.length === 0) {
    return "-- Add tables on the canvas to preview SQL DDL.";
  }
  const ordered = topoOrder(tables);
  const tableMap = new Map(tables.map((t) => [t.name.toLowerCase(), t]));

  return ordered
    .map((table) => {
      const pks = table.columns.filter((c) => c.pk).map((c) => c.name);
      const compositePk = pks.length > 1;
      const lines = table.columns.map((c) => {
        const sqlType = SQL_TYPE_MAP[c.type.toUpperCase()] ?? c.type.toUpperCase();
        const parts = [`  ${c.name} ${sqlType}`];
        if (!compositePk && c.pk) parts.push("PRIMARY KEY");
        if (c.notNull && !c.pk) parts.push("NOT NULL");
        if (c.ref) {
          const target = tableMap.get(refTable(c.ref));
          const targetName = target?.name ?? c.ref.split(".")[0];
          const targetCol = refColumn(c.ref) || target?.columns.find((x) => x.pk)?.name || "id";
          parts.push(`REFERENCES ${targetName}(${targetCol})`);
        }
        return parts.join(" ");
      });
      if (compositePk) {
        lines.push(`  PRIMARY KEY (${pks.join(", ")})`);
      }
      return `CREATE TABLE ${table.name} (\n${lines.join(",\n")}\n);`;
    })
    .join("\n\n");
}
