/** Labels for the tables a query reads (spec 019). */
import type { QueryTable } from "./api";

/** "customers c", "big_orders b · CTE", "t · subquery". */
export function chipLabel(t: QueryTable): string {
  const name = t.alias ? `${t.name} ${t.alias}` : t.name;
  return t.kind === "table" ? name : `${name} · ${t.kind === "cte" ? "CTE" : "subquery"}`;
}

/** Indexes of `used` among a table's `columns` (case-insensitive). */
export function usedIndexes(columns: string[], used: string[]): number[] {
  const wanted = new Set(used.map((c) => c.toLowerCase()));
  return columns.flatMap((c, i) => (wanted.has(c.toLowerCase()) ? [i] : []));
}

/** Per loaded table the query reads, all the columns it uses (through any alias). */
export function usedColumnsByTable(tables: QueryTable[]): Map<string, string[]> {
  const out = new Map<string, string[]>();
  for (const t of tables) {
    if (t.kind !== "table") continue;
    const have = out.get(t.name) ?? [];
    out.set(t.name, [...have, ...t.columns.filter((c) => !have.includes(c))]);
  }
  return out;
}
