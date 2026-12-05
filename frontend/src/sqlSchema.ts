import type { Completion } from "@codemirror/autocomplete";

/** The tables an exercise may use, each with its columns, for the editor's suggestions. */
export type SqlSchema = Record<string, { self: Completion; children: Completion[] }>;

/** Every column of the schema, once, to offer without a table prefix: `SELECT cu` suggests
 *  `customer_id`. Lang-sql lists a table's columns only after `table.`, so these go in as
 *  top-level `tables` completions. A name two tables share keeps the first table's detail. */
export function schemaColumns(schema?: SqlSchema): Completion[] {
  const byName = new Map<string, Completion>();
  for (const table of Object.values(schema ?? {})) {
    for (const column of table.children) {
      if (!byName.has(column.label)) byName.set(column.label, column);
    }
  }
  return [...byName.values()];
}
