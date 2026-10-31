/** Words and numbers for a step's header and the pipeline (spec 018): what a step did,
 *  rows in and out, aggregate symbols and which part of a Venn diagram a set operation
 *  keeps. Everything is read from the step data DuckDB produced. */
import type { Step } from "./api";
import { stepDetail, stepKeyword } from "./clause";
import { keptCount } from "./stepView";

const SYMBOLS: [RegExp, string][] = [
  [/^sum\b/i, "Σ"],
  [/^avg\b/i, "x̄"],
  [/^count(_star)?\b/i, "#"],
  [/^min\b/i, "↓"],
  [/^max\b/i, "↑"],
];

/** Σ SUM, x̄ AVG, # COUNT, ↓ MIN, ↑ MAX; null for other functions. */
export function aggregateSymbol(name: string): string | null {
  return SYMBOLS.find(([re]) => re.test(name.trim()))?.[1] ?? null;
}

/** The part of a Venn diagram a set operation keeps. */
export function vennRegion(operator: string): "both" | "overlap" | "left" {
  if (operator.startsWith("INTERSECT")) return "overlap";
  if (operator.startsWith("EXCEPT")) return "left";
  return "both";
}

/** Steps that list every row they read and mark the ones they drop. */
const LISTS_ALL = ["where", "having", "qualify", "distinct", "limit", "setop", "iterations"];

/** Rows a step reads and rows it passes on; `in` is null when it reads a table (FROM)
 *  or has no step before it. */
export function rowsInOut(
  step: Step,
  previous: Step | undefined,
): { in: number | null; out: number } {
  const out = keptCount(step);
  if (LISTS_ALL.includes(step.kind)) return { in: step.rows.length, out };
  // FROM reads a table, not the step before.
  if (step.kind === "from") return { in: null, out };
  return { in: previous ? keptCount(previous) : null, out };
}

/** The step before step `i` in the same query (CTE, subquery, part), skipping the steps
 *  of other queries shown in between (a correlated subquery before its clause). */
export function previousInScope(steps: Step[], i: number): Step | undefined {
  const scope = steps[i]?.scope ?? null;
  for (let j = i - 1; j >= 0; j--) {
    if ((steps[j].scope ?? null) === scope) return steps[j];
  }
  return undefined;
}

function rows(n: number, word = "row"): string {
  return `${n} ${n === 1 ? word : `${word}s`}`;
}

/** One plain sentence with the step's own numbers. */
export function stepSummary(step: Step, previous: Step | undefined): string {
  const { in: before, out } = rowsInOut(step, previous);
  const detail = stepDetail(step);
  const all = before ?? out;
  switch (step.kind) {
    case "from":
      return `Read ${rows(out)} from ${detail}.`;
    case "join": {
      const padded = step.row_status.filter((s) => s === "null_extended").length;
      const made = `${stepKeyword(step)} made ${rows(out)}`;
      return padded > 0
        ? `${made}; ${padded} found no match and ${padded === 1 ? "is" : "are"} padded with NULL.`
        : `${made}.`;
    }
    case "where":
    case "qualify":
      return `Kept ${out} of ${rows(all)}: those where ${detail} is TRUE.`;
    case "having":
      return `Kept ${out} of ${rows(all, "group")}: those where ${detail} is TRUE.`;
    case "group":
      return step.label.startsWith("no GROUP BY")
        ? `All ${rows(all)} form one group.`
        : `Made ${rows(out, "group")} from ${rows(all)}.`;
    case "window": {
      const added = step.detail?.result_columns?.length ?? 1;
      return `Added ${rows(added, "column")}; all ${rows(out)} stay.`;
    }
    case "select":
      return `Computed ${rows(step.columns.length, "column")} for each of the ${rows(out)}.`;
    case "distinct":
      return `Removed ${rows(all - out, "duplicate row")}; ${out} remain.`;
    case "order":
      return `Sorted the ${rows(out)} by ${detail}.`;
    case "limit":
      return `Kept ${out} of ${rows(all)}.`;
    case "per_row": {
      const inputs = step.detail?.input_count;
      const runs = `Runs ${step.detail?.subquery ?? "the subquery"} once for each of the ${rows(step.rows.length)}`;
      return inputs !== undefined ? `${runs} (${inputs} different inputs).` : `${runs}.`;
    }
    case "iterations": {
      const k = step.detail?.chosen;
      const rounds = step.detail?.rounds ?? [];
      if (k == null) return `The starting part found ${rows(out)}; nothing to recurse on.`;
      const input = rounds[k - 1]?.added ?? 0;
      const found = rounds.filter((r) => r.round < k).reduce((n, r) => n + r.added, 0);
      return `Round ${k} runs the recursive part on the ${rows(input)} round ${k - 1} added; ${rows(found)} found so far.`;
    }
    case "setop":
      return out === all
        ? `Kept all ${rows(all)} of both sides.`
        : `Kept ${out} of the ${rows(all)} of both sides.`;
    default:
      return "";
  }
}
