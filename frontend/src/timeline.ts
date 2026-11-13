/** The order steps play in (spec 015): every step once, except a correlated subquery's
 *  steps (its EACH ROW step and the steps after it with the same scope), which repeat
 *  once per outer row. The server gives the steps for one choice of outer rows at a time;
 *  an entry names the row its block needs. */
import type { Cell, Step } from "./api";
import { clauseOf } from "./clause";
import { t as say } from "./lang";

export interface Block {
  subquery: string;
  /** The subquery's number, the key of `outer_rows` (0 for a recursive CTE's block). */
  n: number;
  /** A recursive CTE's block (spec 021): its name, the key of `rounds`. */
  cte?: string;
  start: number;
  end: number;
  /** The rows (outer rows, or rounds) the block repeats for: from `first`, `rows` of them. */
  first: number;
  rows: number;
  /** The outer row (or round) whose steps are shown now. */
  chosen: number;
}

export function blocks(steps: Step[]): Block[] {
  const found: Block[] = [];
  steps.forEach((step, i) => {
    if (step.kind !== "per_row" && step.kind !== "iterations") return;
    let end = i + 1;
    while (end < steps.length && steps[end].scope === step.scope) end++;
    if (step.kind === "iterations") {
      // A recursive CTE: its rounds 1 … last (round 0 is the starting part).
      const last = (step.detail?.rounds?.length ?? 1) - 1;
      found.push({
        subquery: "",
        n: 0,
        cte: step.detail?.cte ?? "",
        start: i,
        end,
        first: 1,
        rows: Math.max(last, 0),
        chosen: step.detail?.chosen ?? 1,
      });
      return;
    }
    const subquery = step.detail?.subquery ?? "";
    found.push({
      subquery,
      n: Number(subquery.replace(/^subquery /, "")),
      start: i,
      end,
      first: 0,
      rows: step.rows.length,
      chosen: step.detail?.chosen ?? 0,
    });
  });
  return found;
}

export interface Entry {
  step: number;
  /** Inside a correlated subquery's block: its number and the outer row; inside a
   *  recursive CTE's block: its name and the round. */
  subquery?: number;
  cte?: string;
  row?: number;
}

/** Which block an entry is in, if any. */
export function blockOf(e: Entry | undefined): string | undefined {
  if (e?.subquery !== undefined) return `subquery ${e.subquery}`;
  if (e?.cte !== undefined) return `cte ${e.cte}`;
  return undefined;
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
    const id = block.cte !== undefined ? { cte: block.cte } : { subquery: block.n };
    for (let row = block.first; row < block.first + Math.max(block.rows, 1); row++) {
      for (let s = block.start; s < block.end; s++) {
        entries.push({ step: s, ...id, row });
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
  const n = blockOf(entries[t]);
  if (n === undefined) return null;
  let i = t;
  while (i < entries.length && blockOf(entries[i]) === n) i++;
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
    const row =
      e.cte !== undefined
        ? say(`, vòng ${e.row}`, `, round ${e.row}`)
        : e.row !== undefined
          ? say(`, dòng ngoài ${e.row + 1}`, `, outer row ${e.row + 1}`)
          : "";
    return say(
      `Bước ${e.step + 1}: ${step.label}${scope}${row}`,
      `Step ${e.step + 1}: ${step.label}${scope}${row}`,
    );
  };
  const collapse = entries.length > MAX_SEGMENTS;
  const segs: BarSegment[] = [];
  entries.forEach((e, t) => {
    const prev = entries[t - 1];
    const newRow = prev !== undefined && (prev.row !== e.row || blockOf(prev) !== blockOf(e));
    if (collapse && blockOf(e) !== undefined && !newRow && segs.length > 0) {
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
        collapse && e.cte !== undefined
          ? say(`${e.cte}, vòng ${e.row}`, `${e.cte}, round ${e.row}`)
          : collapse && e.subquery !== undefined
            ? say(
                `truy vấn con ${e.subquery}, dòng ngoài ${(e.row ?? 0) + 1}`,
                `subquery ${e.subquery}, outer row ${(e.row ?? 0) + 1}`,
              )
            : label(e),
      groupStart: newGroup || newRow,
    });
  });
  return segs;
}
