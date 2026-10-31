/** Following one row through the query (spec 025): which rows of every step it came from
 *  and which it turned into. Links come from the step data DuckDB produced: positions in
 *  the step before (`previous_rows`), group members, source row ids, a CTE's or a
 *  subquery's table read by a later FROM / JOIN, and the sides of a set operation. */
import type { Step } from "./api";
import { previousInScope } from "./stepSummary";
import { cteResultStep } from "./stepView";

export interface Node {
  step: number;
  row: number;
}

type Edge = [Node, Node]; // earlier → later

const keep = (s: Step) => s.row_status.flatMap((st, i) => (st === "removed" ? [] : [i]));

function previousIndex(steps: Step[], i: number): number | null {
  const prev = previousInScope(steps, i);
  return prev ? steps.indexOf(prev) : null;
}

/** Every link between a row of one step and a row of a later step. */
export function edges(steps: Step[]): Edge[] {
  const out: Edge[] = [];
  steps.forEach((step, i) => {
    const d = step.detail ?? {};
    const j = previousIndex(steps, i);
    const prev = j === null ? null : steps[j];
    const link = (p: number, r: number) => {
      if (j !== null && p >= 0 && p < (prev?.rows.length ?? 0))
        out.push([
          { step: j, row: p },
          { step: i, row: r },
        ]);
    };

    // A CTE's or a subquery's table, read by this FROM / JOIN (its rows by their row id).
    if (d.cte_source && (step.kind === "from" || step.kind === "join")) {
      const source = cteResultStep(steps, d.cte_source, i);
      if (source !== null) {
        const kept = keep(steps[source]);
        step.sources.forEach((ids, r) => {
          const rid = step.kind === "from" ? ids[0] : ids.at(-1);
          if (rid !== null && rid !== undefined && kept[rid - 1] !== undefined) {
            out.push([
              { step: source, row: kept[rid - 1] },
              { step: i, row: r },
            ]);
          }
        });
      }
    }

    // A set operation: each row comes from one side's result.
    if (d.set_op) {
      const op = d.set_op;
      op.inputs.forEach((input, side) => {
        const source = cteResultStep(steps, input.name, i);
        if (source === null) return;
        const kept = keep(steps[source]);
        const offset = side === 0 ? 0 : (op.inputs[0]?.rows ?? 0);
        op.sides.forEach((s, r) => {
          if (s !== side) return;
          const row = kept[r - offset];
          if (row !== undefined)
            out.push([
              { step: source, row },
              { step: i, row: r },
            ]);
        });
      });
      return;
    }

    if (prev === null) return;
    if (d.previous_rows) {
      d.previous_rows.forEach((p, r) => p !== null && link(p - 1, r));
      return;
    }
    if (d.members) {
      d.members.forEach((members, g) => {
        for (const m of members) link(m.row - 1, g);
      });
      return;
    }
    // Same source rows (FROM, JOIN, WHERE, QUALIFY, window): a row of the step before is
    // a prefix of this row's source ids (a JOIN adds one).
    if (step.sources.length > 0 && prev.sources.length > 0) {
      const byKey = new Map<string, number[]>();
      prev.sources.forEach((ids, p) => {
        const key = JSON.stringify(ids);
        byKey.set(key, [...(byKey.get(key) ?? []), p]);
      });
      const width = prev.sources[0]?.length ?? 0;
      step.sources.forEach((ids, r) => {
        for (const p of byKey.get(JSON.stringify(ids.slice(0, width))) ?? []) link(p, r);
      });
      return;
    }
    // Otherwise the step lists the kept rows of the step before, in order (HAVING over
    // groups, EACH ROW over the rows so far).
    const kept = keep(prev);
    if (step.rows.length === kept.length) kept.forEach((p, r) => link(p, r));
    else if (step.rows.length === prev.rows.length) step.rows.forEach((_, r) => link(r, r));
  });
  return out;
}

export interface Trace {
  origin: Node;
  /** Per step, the rows related to the traced row. */
  rows: Map<number, Set<number>>;
  /** The step where the traced row's line ends removed, with the row there (-1 when the
   *  step does not list it, e.g. a JOIN that found no match) and why. */
  removed: (Node & { reason?: string }) | null;
}

/** The rows the traced row came from (earlier steps) and turned into (later steps). */
export function traceRow(steps: Step[], origin: Node, links: Edge[] = edges(steps)): Trace {
  const forward = new Map<string, Node[]>();
  const backward = new Map<string, Node[]>();
  const key = (n: Node) => `${n.step}:${n.row}`;
  for (const [a, b] of links) {
    forward.set(key(a), [...(forward.get(key(a)) ?? []), b]);
    backward.set(key(b), [...(backward.get(key(b)) ?? []), a]);
  }
  const rows = new Map<number, Set<number>>();
  const add = (n: Node) => {
    const set = rows.get(n.step) ?? new Set<number>();
    const fresh = !set.has(n.row);
    set.add(n.row);
    rows.set(n.step, set);
    return fresh;
  };
  add(origin);
  const walk = (start: Node, next: Map<string, Node[]>) => {
    const queue = [start];
    while (queue.length > 0) {
      const n = queue.shift() as Node;
      for (const m of next.get(key(n)) ?? []) if (add(m)) queue.push(m);
    }
  };
  walk(origin, backward);
  walk(origin, forward);

  // Where the line ends: a related row that is removed and goes no further.
  let removed: Trace["removed"] = null;
  for (const [step, set] of [...rows.entries()].sort((a, b) => a[0] - b[0])) {
    if (step < origin.step) continue;
    for (const row of set) {
      if (
        steps[step]?.row_status[row] === "removed" &&
        !(forward.get(key({ step, row })) ?? []).length
      ) {
        removed ??= { step, row };
      }
    }
  }
  // Only a dead end if nothing related reaches a later step.
  if (removed) {
    const later = [...rows.keys()].some((s) => s > (removed as Node).step);
    if (later) removed = null;
  }
  // A line that stops at a step whose next step does not list it at all: a JOIN dropped
  // it (no match), with the reason the JOIN gives for that row.
  let dropped: Trace["removed"] = null;
  if (!removed) {
    const reached = Math.max(...rows.keys());
    const next = steps.findIndex(
      (_, j) => j > reached && previousIndex(steps, j) === reached && !rows.has(j),
    );
    if (next >= 0 && reached >= origin.step) {
      const ids = [...(rows.get(reached) ?? [])].map((r) => steps[reached].sources[r] ?? []);
      const why = (steps[next].detail?.unmatched ?? []).find(
        (u) => u.side === "left" && ids.some((id) => u.sources.every((s, k) => id[k] === s.row)),
      );
      dropped = { step: next, row: -1, reason: why?.reason };
    }
  }
  return { origin, rows, removed: removed ?? dropped };
}
