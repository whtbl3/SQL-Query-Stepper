/** How the pipeline fits its width without scrolling (spec 020): which groups fold into
 *  one node, and whether steps must shrink. Widths match the CSS. */
import type { ScopeGroup } from "./stepView";

export const WIDTHS = {
  /** A full step: alone (no groups) and inside a group. */
  step: 118,
  groupedStep: 160,
  /** The current step while the others are shrunk. */
  currentStep: 110,
  /** A step shrunk to its circle, keyword and row change; then to circle and change. */
  compactStep: 64,
  tinyStep: 38,
  /** A folded group's node, and each group's frame (padding, border and gap). */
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

export type Density = "full" | "compact" | "tiny";

/** How much the open steps must shrink to fit `width`: not at all, to circle, keyword and
 *  row change, or to circle and row change; the current step keeps its label. */
export function density(groups: ScopeGroup[], isFolded: boolean[], width: number): Density {
  if (width <= 0) return "full";
  const grouped = groups.length > 1 || groups[0]?.scope !== null;
  const open = groups.reduce((n, g, i) => n + (isFolded[i] ? 0 : g.end - g.start), 0);
  const fixed = groups.reduce(
    (sum, _, i) => sum + (grouped ? WIDTHS.frame : 0) + (isFolded[i] ? WIDTHS.folded : 0),
    0,
  );
  const fits = (each: number, current: number) =>
    fixed + (open > 0 ? current + (open - 1) * each : 0) <= width;
  const full = grouped ? WIDTHS.groupedStep : WIDTHS.step;
  if (fits(full, full)) return "full";
  if (fits(WIDTHS.compactStep, WIDTHS.currentStep)) return "compact";
  // The narrowest the steps go; past it the pipeline scrolls as a last resort.
  return "tiny";
}
