import type { Highlight } from "./api";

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
