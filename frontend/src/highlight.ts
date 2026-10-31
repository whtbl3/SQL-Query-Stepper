import type { Highlight, Step } from "./api";
import { clauseOf } from "./clause";

/** A [start, end) span in code points (as the server counts) → UTF-16 units (as the
 *  editor counts), clipped to the text. */
export function toUtf16(text: string, [start, end]: number[]): number[] {
  const points = Array.from(text);
  const units = (n: number) =>
    points.slice(0, Math.min(n, points.length)).reduce((sum, ch) => sum + ch.length, 0);
  return [units(start), units(end)];
}

export interface Mark {
  from: number;
  to: number;
  className: string;
}

/** The editor marks for a step's highlight: its query as context, the parts it reads,
 *  and its own part, in that order (later marks are drawn on top). */
export function editorMarks(text: string, highlight: Highlight | null | undefined): Mark[] {
  if (!highlight) return [];
  const parts = [
    ["context", highlight.context],
    ["reads", highlight.reads],
    ["main", highlight.main],
  ] as const;
  return parts.flatMap(([name, spans]) =>
    spans
      .map((span) => toUtf16(text, span))
      .filter(([from, to]) => to > from)
      .map(([from, to]) => ({ from, to, className: `cm-step-${name}` })),
  );
}

export interface Badge {
  /** Editor offset (UTF-16 units) of the step's part. */
  at: number;
  /** The steps starting there (indexes; shown as their pipeline numbers). */
  steps: number[];
  colorVar: string;
}

/** Execution order in the editor (spec 026): a badge at the start of each step's own
 *  part with its number; steps starting at the same place share one badge. */
export function orderBadges(text: string, steps: Pick<Step, "kind" | "highlight">[]): Badge[] {
  const byPlace = new Map<number, Badge>();
  steps.forEach((step, index) => {
    const span = step.highlight?.main?.[0];
    if (!span) return;
    const [at] = toUtf16(text, span);
    const badge = byPlace.get(at);
    if (badge) badge.steps.push(index);
    else byPlace.set(at, { at, steps: [index], colorVar: clauseOf(step.kind).colorVar });
  });
  return [...byPlace.values()].sort((a, b) => a.at - b.at);
}
