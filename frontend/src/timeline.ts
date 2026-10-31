/** The order steps play in (specs 015, 016): every step once, except a correlated
 *  subquery's block (its EACH ROW step and the steps after it with the same scope): an
 *  overview (the EACH ROW step), then for each outer row its own steps and a closing beat
 *  ("returns 50 to row 3"). The server gives the steps for one choice of outer rows at a
 *  time; an entry names the row its block needs. */
import type { Cell, Step } from "./api";
import { clauseOf } from "./clause";
import { formatCell } from "./format";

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
  /** The block's overview (no row yet), or a row's closing beat. */
  beat?: "overview" | "answer";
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
    entries.push({ step: block.start, subquery: block.n, beat: "overview" });
    for (let row = 0; row < block.rows; row++) {
      for (let s = block.start + 1; s < block.end; s++) {
        entries.push({ step: s, subquery: block.n, row });
      }
      entries.push({ step: block.end - 1, subquery: block.n, row, beat: "answer" });
    }
    i = block.end;
  }
  return entries;
}

/** The entry for step `current` as shown: in a block, for the row its steps are for, on
 *  its closing beat when `answer`. */
export function positionOf(
  entries: Entry[],
  steps: Step[],
  current: number,
  answer = false,
): number {
  const block = blocks(steps).find((b) => current >= b.start && current < b.end);
  const at = entries.findIndex(
    (e) =>
      e.step === current &&
      (block === undefined ||
        e.beat === "overview" ||
        (e.row === block.chosen && (e.beat === "answer") === answer)),
  );
  return Math.max(at, 0);
}

/** Which outer rows have their answer at `entry`: none on the overview, the rows before
 *  the running one, the running one too on its closing beat, all outside the block. */
export function answeredRows(entry: Entry, rows: number): boolean[] {
  return Array.from({ length: rows }, (_, r) => {
    if (entry.beat === "overview") return false;
    if (entry.row === undefined) return true;
    return r < entry.row || (r === entry.row && entry.beat === "answer");
  });
}

/** Each outer row's result in the clause using the subquery (WHERE / HAVING), from the
 *  step after the block; null when there is none or its rows do not line up. */
export function rowResults(
  steps: Step[],
  block: Block,
): { values: (boolean | null)[]; reasons: (string | null)[] } | null {
  const after = steps[block.end];
  const perRow = steps[block.start];
  const values = after?.detail?.results;
  if (!after || !["where", "having"].includes(after.kind) || !values) return null;
  if (after.rows.length !== perRow.rows.length) return null;
  return { values, reasons: after.reasons };
}

/** What a run returns to its outer row: "returns 50 to row 3". */
export function closingText(perRow: Step, row: number): string {
  const answer = perRow.rows[row]?.at(-1) ?? null;
  const to = `to row ${row + 1}`;
  if (perRow.detail?.answer_kind === "exists") {
    const n = Number(answer ?? 0);
    return `returns ${n === 0 ? "no rows" : n === 1 ? "1 row" : `${n} rows`} ${to}`;
  }
  if (Array.isArray(answer)) return `returns (${answer.map(formatCell).join(", ")}) ${to}`;
  return `returns ${formatCell(answer)} ${to}`;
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
  /** A divider before it: a new group or a new outer row. */
  groupStart: boolean;
}

/** Past this many entries, each outer row of a block is drawn as one segment. */
export const MAX_SEGMENTS = 400;

export function barSegments(entries: Entry[], steps: Step[]): BarSegment[] {
  const label = (e: Entry) => {
    const step = steps[e.step];
    const scope = step.scope ? ` (${step.scope})` : "";
    if (e.beat === "answer")
      return `subquery ${e.subquery} returns to outer row ${(e.row ?? 0) + 1}`;
    const row =
      e.beat === "overview" ? ", overview" : e.row !== undefined ? `, outer row ${e.row + 1}` : "";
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
      label:
        collapse && e.subquery !== undefined
          ? `subquery ${e.subquery}, outer row ${(e.row ?? 0) + 1}`
          : label(e),
      groupStart: newGroup || newRow,
    });
  });
  return segs;
}
