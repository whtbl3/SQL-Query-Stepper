/** Which step a place in the SQL belongs to (spec 013): the step whose own part (its
 *  `highlight.main`, spec 012) holds it, the smallest part winning when parts nest
 *  (a window function inside the SELECT list, a subquery's WHERE inside the WHERE). */
import type { Step } from "./api";

/** An editor offset (UTF-16 units) as the server counts it (code points). */
export function codePoints(text: string, utf16: number): number {
  return Array.from(text.slice(0, utf16)).length;
}

export function stepAtOffset(
  steps: Step[],
  offset: number,
): { index: number; span: number[] } | null {
  let best: { index: number; span: number[] } | null = null;
  steps.forEach((step, index) => {
    for (const span of step.highlight?.main ?? []) {
      const [start, end] = span;
      if (offset < start || offset >= end) continue;
      if (best === null || end - start < best.span[1] - best.span[0]) best = { index, span };
    }
  });
  return best;
}
