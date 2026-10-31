/** The loaded tables a query reads (spec 019), for the tables panel. */
import type { QueryTable } from "./api";

/** Per loaded table the query reads, the aliases it gives it (each table once). */
export function usedAliases(tables: QueryTable[]): Map<string, string[]> {
  const out = new Map<string, string[]>();
  for (const t of tables) {
    if (t.kind !== "table") continue;
    const have = out.get(t.name) ?? [];
    if (t.alias && !have.includes(t.alias)) have.push(t.alias);
    out.set(t.name, have);
  }
  return out;
}
