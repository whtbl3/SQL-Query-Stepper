/** How the pipeline fits its width without scrolling (spec 020): which groups fold into
 *  one node, and whether steps must shrink. Widths match the CSS. */
import type { ScopeGroup } from "./stepView";

export const WIDTHS = {
  /** A full step: alone (no groups) and inside a group. */
  step: 118,
  groupedStep: 160,
  /** A step shrunk to its circle, keyword and row change. */
  compactStep: 64,
  /** A folded group's node, and each group's frame (padding and gap). */
  folded: 170,
  frame: 30,
};

/** Groups shown as one node: not the main query, not the group holding the current step,
 *  not a group the user opened (by its first step's index). */
export function folded(groups: ScopeGroup[], current: number, opened: Set<number>): boolean[] {
  return groups.map(
    (g) => g.scope !== null && !(current >= g.start && current < g.end) && !opened.has(g.start),
  );
}

/** Whether the open steps must shrink to fit `width`. */
export function compact(groups: ScopeGroup[], isFolded: boolean[], width: number): boolean {
  if (width <= 0) return false;
  const grouped = groups.length > 1 || groups[0]?.scope !== null;
  const stepWidth = grouped ? WIDTHS.groupedStep : WIDTHS.step;
  const needed = groups.reduce(
    (sum, g, i) =>
      sum +
      (grouped ? WIDTHS.frame : 0) +
      (isFolded[i] ? WIDTHS.folded : (g.end - g.start) * stepWidth),
    0,
  );
  return needed > width;
}
