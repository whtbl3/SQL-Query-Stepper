import type { AggregateUse, Cell, Step } from "./api";
import { formatCell } from "./format";
import { calculationNote } from "./stepView";

/** A group's row: its key values as a label, and each aggregate with its calculation. */
export interface GroupRow {
  kind: "group";
  group: number;
  label: string;
  size: number;
  aggregates: { value: Cell; note: string | null }[];
}

/** A row of the previous step inside a group, and what it passes to each aggregate. */
export interface MemberRow {
  kind: "member";
  group: number;
  row: number;
  values: Cell[];
  /** Per aggregate: the value this row passed in (1 for COUNT(*)), or that FILTER left it out. */
  contributions: { value: Cell; filteredOut: boolean }[];
}

export type OutlineRow = GroupRow | MemberRow;

/** The GROUP BY step as an outline, like grouped rows in a spreadsheet: each group's row,
 *  then (when open) the rows it was built from. */
export function groupOutline(step: Step, isOpen: (group: number) => boolean): OutlineRow[] {
  const d = step.detail ?? {};
  const keys = d.keys ?? [];
  const aggregates = d.aggregates ?? [];

  return step.rows.flatMap((row, g): OutlineRow[] => {
    const members = d.members?.[g] ?? [];
    const label =
      keys.length === 0
        ? "all rows"
        : keys.map((k, i) => `${k} = ${formatCell(row[i])}`).join(", ");
    const head: GroupRow = {
      kind: "group",
      group: g,
      label,
      size: members.length,
      aggregates: aggregates.map((name, j) => ({
        value: row[keys.length + j],
        note: calculationNote(name, d.calculations?.[g]?.[j] ?? null),
      })),
    };
    if (!isOpen(g)) return [head];
    return [
      head,
      ...members.map(
        (m, i): MemberRow => ({
          kind: "member",
          group: g,
          row: m.row,
          values: m.values,
          contributions: aggregates.map((_, j) => {
            const passed = d.passed?.[g]?.[j];
            return {
              value: d.inputs?.[g]?.[j]?.[i] ?? null,
              filteredOut: passed ? passed[i] !== true : false,
            };
          }),
        }),
      ),
    ];
  });
}

/** "→ deliveries (column)" for an output column, "HAVING" for a clause. */
export function describeUse(use: AggregateUse): string {
  return use.kind === "column" ? `→ ${use.name} (column)` : use.name;
}
