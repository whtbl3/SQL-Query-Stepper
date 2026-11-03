import type { Cell, Lineage, Step } from "./api";

/** The picture of a SELECT step (spec 041): its input columns, its outputs, and a line from
 *  each column read to each output it feeds. All of it comes from the step's detail. */
export interface ColumnDiagramModel {
  inputs: { name: string; kept: boolean }[];
  outputs: (Lineage & { name: string })[];
  /** [input index, output index] */
  edges: [number, number][];
}

export function columnDiagram(step: Step): ColumnDiagramModel | null {
  const inputs = step.detail?.columns_in;
  const lineage = step.detail?.lineage;
  if (step.kind !== "select" || !inputs || !lineage || lineage.length !== step.columns.length) {
    return null;
  }
  const edges: [number, number][] = lineage.flatMap((l, o) =>
    l.reads.map((i) => [i, o] as [number, number]),
  );
  const read = new Set(edges.map(([i]) => i));
  return {
    inputs: inputs.map((name, i) => ({ name, kept: read.has(i) })),
    outputs: lineage.map((l, o) => ({ ...l, name: step.columns[o] })),
    edges,
  };
}

export type ColumnPoint = { side: "in" | "out"; index: number } | null;

/** The columns lit when a column is pointed at: it, and every column joined to it. */
export function litColumns(
  model: ColumnDiagramModel,
  point: ColumnPoint,
): { inputs: Set<number>; outputs: Set<number> } {
  const inputs = new Set<number>();
  const outputs = new Set<number>();
  if (!point) return { inputs, outputs };
  for (const [i, o] of model.edges) {
    if ((point.side === "in" && i === point.index) || (point.side === "out" && o === point.index)) {
      inputs.add(i);
      outputs.add(o);
    }
  }
  if (point.side === "in") inputs.add(point.index);
  else outputs.add(point.index);
  return { inputs, outputs };
}

const and = (names: string[]) =>
  names.length <= 1 ? (names[0] ?? "") : `${names.slice(0, -1).join(", ")} and ${names.at(-1)}`;

/** One sentence for a screen reader: what SELECT keeps, computes and renames. */
export function columnSummary(model: ColumnDiagramModel): string {
  const kept = model.inputs.filter((c) => c.kept).length;
  const parts = [`${kept} of ${model.inputs.length} columns selected`];
  const computed = model.outputs.filter((o) => o.kind === "computed");
  if (computed.length > 0) {
    const from = computed.map((o) =>
      o.reads.length > 0
        ? `${o.name} from ${and(o.reads.map((i) => model.inputs[i].name))}`
        : o.name,
    );
    parts.push(`${computed.length} computed: ${from.join("; ")}`);
  }
  const renamed = model.outputs.filter((o) => o.kind === "renamed");
  if (renamed.length > 0) {
    parts.push(
      `${renamed.length} renamed: ${renamed.map((o) => `${o.name} from ${model.inputs[o.reads[0]]?.name}`).join("; ")}`,
    );
  }
  const constants = model.outputs.filter((o) => o.kind === "constant");
  if (constants.length > 0) {
    parts.push(
      `${constants.length} ${constants.length === 1 ? "constant" : "constants"}: ${and(constants.map((o) => o.name))}`,
    );
  }
  return `${parts.join(", ")}.`;
}

/** The columns SELECT did not keep, with each row's value from the step before (by the
 *  row it came from), for "Show dropped columns". Nothing is computed here. */
export function droppedColumns(
  step: Step,
  previous: Step | undefined,
): { header: string; values: Cell[]; dropped: true }[] {
  const model = columnDiagram(step);
  const from = step.detail?.previous_rows;
  if (!model || !previous || !from) return [];
  return model.inputs.flatMap((input, i) => {
    if (input.kept) return [];
    const at = previous.columns.indexOf(input.name);
    if (at < 0) return [];
    return [
      {
        header: input.name,
        values: from.map((k) => (k === null ? null : (previous.rows[k - 1]?.[at] ?? null))),
        dropped: true as const,
      },
    ];
  });
}
