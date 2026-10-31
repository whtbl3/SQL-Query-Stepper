/** The order steps play in (spec 015): every step once, except a correlated subquery's
 *  steps (its EACH ROW step and the steps after it with the same scope), which repeat
 *  once per outer row. The server gives the steps for one choice of outer rows at a time;
 *  an entry names the row its block needs. */
import type { Cell, Step } from "./api";
import { clauseOf } from "./clause";

export interface Block {
  subquery: string;
  /** The subquery's number, the key of `outer_rows`. */
  n: number;
  start: number;
  end: number;
  rows: number;
  /** The outer row whose steps are shown now. */
  chosen: number;
}

export function blocks(steps: Step[]): Block[] {
  const found: Block[] = [];
  steps.forEach((step, i) => {
    if (step.kind !== "per_row") return;
    let end = i + 1;
    while (end < steps.length && steps[end].scope === step.scope) end++;
    const subquery = step.detail?.subquery ?? "";
    found.push({
      subquery,
      n: Number(subquery.replace(/^subquery /, "")),
      start: i,
      end,
      rows: step.rows.length,
      chosen: step.detail?.chosen ?? 0,
    });
  });
  return found;
}

export interface Entry {
  step: number;
  /** Inside a correlated subquery's block: its number and the outer row. */
  subquery?: number;
  row?: number;
}

export function timeline(steps: Step[]): Entry[] {
  const entries: Entry[] = [];
  let i = 0;
  const byStart = new Map(blocks(steps).map((b) => [b.start, b]));
  while (i < steps.length) {
    const block = byStart.get(i);
    if (!block) {
      entries.push({ step: i });
      i++;
      continue;
    }
    for (let row = 0; row < Math.max(block.rows, 1); row++) {
      for (let s = block.start; s < block.end; s++) {
        entries.push({ step: s, subquery: block.n, row });
      }
    }
    i = block.end;
  }
  return entries;
}

/** The entry for step `current` as shown: in a block, for the row its steps are for. */
export function positionOf(entries: Entry[], steps: Step[], current: number): number {
  const block = blocks(steps).find((b) => current >= b.start && current < b.end);
  const at = entries.findIndex(
    (e) => e.step === current && (block === undefined || e.row === block.chosen),
  );
  return Math.max(at, 0);
}

/** "Skip rows": the first entry after the block entry `t` is in; null outside a block. */
export function afterBlock(entries: Entry[], t: number): number | null {
  const n = entries[t]?.subquery;
  if (n === undefined) return null;
  let i = t;
  while (i < entries.length && entries[i].subquery === n) i++;
  return i < entries.length ? i : entries.length - 1;
}

/** A per_row step: the first earlier row with the same outer values as `row`. */
export function sameInputAs(step: Step, row: number): number | null {
  const outer = step.detail?.outer_columns ?? [];
  const at = outer.map((c) => step.columns.indexOf(c));
  const key = (r: Cell[]) => JSON.stringify(at.map((c) => r[c] ?? null));
  const mine = step.rows[row];
  if (!mine) return null;
  const found = step.rows.findIndex((r, i) => i < row && key(r) === key(mine));
  return found >= 0 ? found : null;
}

export interface BarSegment {
  /** The entries [from, to) this segment stands for; a click goes to `from`. */
  from: number;
  to: number;
  colorVar: string;
  label: string;
  /** The step's kind and label, for its icon. */
  kind: string;
  stepLabel: string;
  /** A divider before it: a new group or a new outer row. */
  groupStart: boolean;
}

/** Past this many entries, each outer row of a block is drawn as one segment. */
export const MAX_SEGMENTS = 400;

export function barSegments(entries: Entry[], steps: Step[]): BarSegment[] {
  const label = (e: Entry) => {
    const step = steps[e.step];
    const scope = step.scope ? ` (${step.scope})` : "";
    const row = e.row !== undefined ? `, outer row ${e.row + 1}` : "";
    return `Step ${e.step + 1}: ${step.label}${scope}${row}`;
  };
  const collapse = entries.length > MAX_SEGMENTS;
  const segs: BarSegment[] = [];
  entries.forEach((e, t) => {
    const prev = entries[t - 1];
    const newRow = prev !== undefined && (prev.row !== e.row || prev.subquery !== e.subquery);
    if (collapse && e.subquery !== undefined && !newRow && segs.length > 0) {
      segs[segs.length - 1].to = t + 1;
      return;
    }
    const step = steps[e.step];
    const newGroup =
      prev !== undefined && (steps[prev.step].scope ?? null) !== (step.scope ?? null);
    segs.push({
      from: t,
      to: t + 1,
      colorVar: clauseOf(step.kind).colorVar,
      kind: step.kind,
      stepLabel: step.label,
      label:
        collapse && e.subquery !== undefined
          ? `subquery ${e.subquery}, outer row ${(e.row ?? 0) + 1}`
          : label(e),
      groupStart: newGroup || newRow,
    });
  });
  return segs;
}
