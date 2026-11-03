import type { Cell, CheckResult } from "../api";
import { formatCell } from "../format";

/** What a checked answer tells the learner (spec 040). Every count and row in it comes
 *  from DuckDB's comparison; nothing here is computed from the data. */
export interface Feedback {
  correct: boolean;
  title: string;
  lines: string[];
  /** Example rows that differ, with the columns they are in. */
  samples: { label: string; columns: string[]; rows: Cell[][] }[];
}

const rows = (n: number) => `${n} ${n === 1 ? "row" : "rows"}`;
const list = (names: string[]) => (names.length === 0 ? "none" : names.join(", "));

export function feedbackFor(result: CheckResult): Feedback {
  const { columns, missing, extra } = result;
  if (result.correct) {
    return {
      correct: true,
      title: "Correct",
      lines: [
        result.got_rows === 0
          ? "Your query returns no rows, and none are expected."
          : `Your query returns the expected ${rows(result.got_rows)}.`,
      ],
      samples: [],
    };
  }

  const lines: string[] = [];
  const samples: Feedback["samples"] = [];
  if (!missing || !extra) {
    lines.push(
      `Your query returns ${columns.got.length} ${columns.got.length === 1 ? "column" : "columns"} (${list(columns.got)}); the answer has ${columns.expected.length} (${list(columns.expected)}).`,
    );
    return { correct: false, title: "Other columns", lines, samples };
  }

  const sameNames =
    columns.got.map((c) => c.toLowerCase()).join("\n") ===
    columns.expected.map((c) => c.toLowerCase()).join("\n");
  if (!sameNames) {
    lines.push(`Column names: yours are ${list(columns.got)}; expected ${list(columns.expected)}.`);
  }
  if (result.got_rows === 0 && result.expected_rows > 0) {
    lines.push(`Your query returns no rows; ${rows(result.expected_rows)} are expected.`);
  } else {
    if (missing.count > 0) {
      lines.push(
        `${rows(missing.count)} of the answer ${missing.count === 1 ? "is" : "are"} missing from yours.`,
      );
      samples.push({
        label: "Missing, for example",
        columns: columns.expected,
        rows: missing.rows,
      });
    }
    if (extra.count > 0) {
      lines.push(
        `${rows(extra.count)} in yours ${extra.count === 1 ? "is" : "are"} not in the answer.`,
      );
      samples.push({ label: "Not expected, for example", columns: columns.got, rows: extra.rows });
    }
  }
  if (missing.count === 0 && extra.count === 0 && result.order_ok === false) {
    lines.push("The rows are right, but not in the order the task asks for.");
  }
  if (
    missing.count === 0 &&
    extra.count === 0 &&
    sameNames === false &&
    result.order_ok !== false
  ) {
    lines.push("The rows themselves match.");
  }
  const title =
    missing.count === 0 && extra.count === 0
      ? result.order_ok === false
        ? "Wrong order"
        : "Other column names"
      : "Other rows";
  return { correct: false, title, lines, samples };
}

/** One example row, as the step tables write values. */
export function rowText(row: Cell[]): string {
  return row.map(formatCell).join(" | ");
}
