import type { Step } from "./api";

/** Per row of a window step: the chosen row ("current"), other rows of its frame
 *  ("in-frame"), or neither. A hovered row wins over the pinned one. */
export function frameState(
  step: Step,
  pinned: number | null,
  hovered: number | null,
): ("current" | "in-frame" | "")[] {
  const chosen = hovered ?? pinned;
  const frame = chosen === null ? [] : (step.detail?.frames?.[chosen] ?? []);
  return step.rows.map((_, r) => (r === chosen ? "current" : frame.includes(r) ? "in-frame" : ""));
}
