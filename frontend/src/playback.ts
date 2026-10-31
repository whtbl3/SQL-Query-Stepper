/** Playing the steps like a recording (spec 014): which step comes next, how fast, and
 *  how the progress bar is drawn. The timer itself lives in App. */
import type { Step } from "./api";
import { clauseOf } from "./clause";

export type Speed = "fast" | "normal" | "slow";

/** Milliseconds each step stays before the next one. */
export const SPEEDS: Record<Speed, number> = { fast: 1500, normal: 3000, slow: 5000 };

const SPEED_KEY = "sqlstepper.speed";

export function readSpeed(): Speed {
  try {
    const stored = localStorage.getItem(SPEED_KEY);
    return stored && Object.hasOwn(SPEEDS, stored) ? (stored as Speed) : "fast";
  } catch {
    return "fast";
  }
}

export function writeSpeed(speed: Speed): void {
  try {
    localStorage.setItem(SPEED_KEY, speed);
  } catch {
    // Not remembered; the speed still applies for this visit.
  }
}

/** The step playing starts from: the current one, or step 1 when at the last. */
export function play(current: number, count: number): number {
  return current >= count - 1 ? 0 : current;
}

/** One tick of the timer: the next step; playing stops once the last step is reached. */
export function tick(current: number, count: number): { current: number; playing: boolean } {
  const next = Math.min(current + 1, count - 1);
  return { current: next, playing: next < count - 1 };
}

/** The step at `fraction` (0 to 1) of the progress bar's width. */
export function stepAt(fraction: number, count: number): number {
  return Math.min(Math.max(Math.floor(fraction * count), 0), count - 1);
}

export interface Segment {
  colorVar: string;
  label: string;
  /** The first step of a group (CTE, subquery, query k, or the main query after one). */
  groupStart: boolean;
}

export function segments(steps: Step[]): Segment[] {
  return steps.map((step, i) => ({
    colorVar: clauseOf(step.kind).colorVar,
    label: `Step ${i + 1}: ${step.label}${step.scope ? ` (${step.scope})` : ""}`,
    groupStart: i > 0 && (steps[i - 1].scope ?? null) !== (step.scope ?? null),
  }));
}

/** What a screen reader hears when the current step changes. */
export function announcement(step: Step, index: number, count: number): string {
  return `Step ${index + 1} of ${count}: ${step.label}${step.scope ? `, in ${step.scope}` : ""}`;
}
