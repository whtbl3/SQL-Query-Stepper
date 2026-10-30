import type { Cell, Step } from "./api";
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
  /** undefined where the aggregate has no per-row input (COUNT(*), FILTER). */
  contributions: (Cell | undefined)[];
}

export type OutlineRow = GroupRow | MemberRow;

/** The GROUP BY step as an outline, like grouped rows in a spreadsheet: each group's row,
 *  then (when open) the rows it was built from. */
export function groupOutline(step: Step, isOpen: (group: number) => boolean): OutlineRow[] {
  const d = step.detail ?? {};
  const keys = d.keys ?? [];
  const aggregates = d.aggregates ?? [];
  const perRow = d.inputs_per_row ?? aggregates.map(() => false);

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
          contributions: aggregates.map((_, j) =>
            perRow[j] ? (d.inputs?.[g]?.[j]?.[i] ?? null) : undefined,
          ),
        }),
      ),
    ];
  });
}
