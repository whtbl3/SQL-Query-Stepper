/** Predict, then reveal (spec 027): one small question per step before its result is
 *  shown, and the check of the answer against what DuckDB computed. */
import type { Step } from "./api";
import { stepKeyword } from "./clause";
import { previousInScope } from "./stepSummary";
import { edges } from "./trace";

/** Past this many rows ticking is a chore: ask how many instead. */
const MAX_TICK = 50;

const KEEPS = ["where", "having", "qualify", "distinct", "limit"];

export type Question =
  /** Tick the rows (of this step, shown without their status) that survive. */
  | { kind: "keep"; rows: number[] }
  | { kind: "count"; what: "groups" | "rows" | "kept" }
  /** Pick the row of the step before that comes first. */
  | { kind: "first"; previous: number };

export type Answer =
  | { kind: "keep"; kept: Set<number> }
  | { kind: "count"; value: number }
  | { kind: "first"; row: number }
  | { kind: "skip" };

export interface Verdict {
  right: boolean;
  /** Rows of the step guessed wrong (keep questions). */
  wrong: Set<number>;
  text: string;
}

function previousIndex(steps: Step[], i: number): number | null {
  const prev = previousInScope(steps, i);
  return prev ? steps.indexOf(prev) : null;
}

export function questionFor(steps: Step[], i: number): Question | null {
  const step = steps[i];
  if (!step) return null;
  if (KEEPS.includes(step.kind)) {
    return step.rows.length > MAX_TICK
      ? { kind: "count", what: "kept" }
      : { kind: "keep", rows: step.rows.map((_, r) => r) };
  }
  if (step.kind === "group") return { kind: "count", what: "groups" };
  if (step.kind === "join") return { kind: "count", what: "rows" };
  if (step.kind === "order") {
    const previous = previousIndex(steps, i);
    if (previous === null || step.rows.length < 2 || steps[previous].rows.length > MAX_TICK)
      return null;
    return { kind: "first", previous };
  }
  return null;
}

const kept = (step: Step) => step.row_status.filter((s) => s !== "removed").length;
const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? "" : "s"}`;

/** The row of the step before that became this step's first row. */
function firstSource(steps: Step[], i: number, previous: number): number | null {
  const link = edges(steps).find(([a, b]) => b.step === i && b.row === 0 && a.step === previous);
  return link ? link[0].row : null;
}

export function check(steps: Step[], i: number, answer: Answer): Verdict {
  const step = steps[i];
  const keyword = stepKeyword(step);
  const question = questionFor(steps, i);
  const none = new Set<number>();
  if (!question) return { right: false, wrong: none, text: "" };

  if (question.kind === "keep") {
    const total = kept(step);
    const summary = `${keyword} keeps ${total} of ${plural(step.rows.length, "row")}`;
    if (answer.kind !== "keep") return { right: false, wrong: none, text: `${summary}.` };
    const wrong = new Set(
      question.rows.filter((r) => (step.row_status[r] !== "removed") !== answer.kept.has(r)),
    );
    return wrong.size === 0
      ? { right: true, wrong, text: `Right: ${summary}.` }
      : {
          right: false,
          wrong,
          text: `${plural(wrong.size, "row")} guessed wrong (marked below): ${summary}.`,
        };
  }

  if (question.kind === "count") {
    const truth = question.what === "kept" ? kept(step) : step.rows.length;
    const said =
      question.what === "groups"
        ? `${keyword} made ${plural(truth, "group")}`
        : question.what === "kept"
          ? `${keyword} keeps ${plural(truth, "row")}`
          : `${keyword} made ${plural(truth, "row")}`;
    if (answer.kind !== "count") return { right: false, wrong: none, text: `${said}.` };
    return answer.value === truth
      ? { right: true, wrong: none, text: `Right: ${said}.` }
      : { right: false, wrong: none, text: `You said ${answer.value}; ${said}.` };
  }

  const prev = steps[question.previous];
  const source = firstSource(steps, i, question.previous);
  const first = source === null ? "" : ` (row #${source + 1} of the step before)`;
  const values = step.rows[0].map((v) => (v === null ? "NULL" : String(v))).join(", ");
  const said = `the first row is ${values}${first}`;
  if (answer.kind !== "first") return { right: false, wrong: none, text: `${keyword}: ${said}.` };
  // Equal rows are interchangeable: picking any copy of the first row is right.
  const right =
    answer.row === source || JSON.stringify(prev.rows[answer.row]) === JSON.stringify(step.rows[0]);
  return right
    ? { right: true, wrong: none, text: `Right: ${said}.` }
    : { right: false, wrong: none, text: `You picked row #${answer.row + 1}; ${said}.` };
}
