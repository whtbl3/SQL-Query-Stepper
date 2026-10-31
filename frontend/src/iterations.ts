/** What the iterations step of a recursive CTE shows on a round (spec 021): it grows
 *  round by round instead of giving every round's rows away at once. */
import type { Step } from "./api";

export interface RoundGroup {
  round: number;
  /** "starting part", "from round 0's 1 row". */
  source: string;
  /** Indexes of the step's rows in this round. */
  rows: number[];
  /** These rows are what the round being run reads. */
  input: boolean;
}

/** Rounds before `chosen` with their rows; the rounds from `chosen` on have not run yet.
 *  No chosen round (nothing to recurse on): every round. */
export function roundGroups(step: Step): RoundGroup[] {
  const of = step.detail?.round_of_row ?? [];
  const rounds = step.detail?.rounds ?? [];
  const chosen = step.detail?.chosen ?? null;
  return rounds
    .filter((r) => chosen === null || r.round < chosen)
    .map((r) => ({
      round: r.round,
      source:
        r.round === 0
          ? "starting part"
          : `from round ${r.round - 1}'s ${r.read} ${r.read === 1 ? "row" : "rows"}`,
      rows: of.flatMap((k, i) => (k === r.round ? [i] : [])),
      input: chosen !== null && r.round === chosen - 1,
    }));
}

/** The strip of rounds: each round's state and what it shows (rows added once run). */
export function roundStrip(
  step: Step,
): { round: number; state: "done" | "current" | "later"; text: string }[] {
  const chosen = step.detail?.chosen ?? null;
  return (step.detail?.rounds ?? []).map((r) => {
    const state =
      chosen === null || r.round < chosen ? "done" : r.round === chosen ? "current" : "later";
    const text =
      state !== "done"
        ? state === "current"
          ? "running"
          : "···"
        : r.added === 0 && r.round > 0
          ? "stop"
          : `${r.added} ${r.added === 1 ? "row" : "rows"}`;
    return { round: r.round, state, text };
  });
}
