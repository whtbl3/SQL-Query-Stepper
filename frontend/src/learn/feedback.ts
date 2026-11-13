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
          ? "The query returns no rows, as asked."
          : `The query returns the ${rows(result.got_rows)} expected.`,
      ],
      samples: [],
    };
  }

  const lines: string[] = [];
  const samples: Feedback["samples"] = [];
  if (!missing || !extra) {
    lines.push(
      `Your query returns ${columns.got.length} columns (${list(columns.got)}); the expected result has ${columns.expected.length} (${list(columns.expected)}).`,
    );
    return { correct: false, title: "Different column count", lines, samples };
  }

  const sameNames =
    columns.got.map((c) => c.toLowerCase()).join("\n") ===
    columns.expected.map((c) => c.toLowerCase()).join("\n");
  if (!sameNames) {
    lines.push(`Column names: yours are ${list(columns.got)}; expected ${list(columns.expected)}.`);
  }
  if (result.got_rows === 0 && result.expected_rows > 0) {
    lines.push(`The query returns no rows; expected ${rows(result.expected_rows)}.`);
  } else {
    if (missing.count > 0) {
      lines.push(`${rows(missing.count)} missing from the expected result.`);
      samples.push({
        label: "Missing rows, for example",
        columns: columns.expected,
        rows: missing.rows,
      });
    }
    if (extra.count > 0) {
      lines.push(`${rows(extra.count)} not in the expected result.`);
      samples.push({
        label: "Extra rows, for example",
        columns: columns.got,
        rows: extra.rows,
      });
    }
  }
  if (missing.count === 0 && extra.count === 0 && result.order_ok === false) {
    lines.push("The rows are right, but not in the order asked for.");
  }
  if (
    missing.count === 0 &&
    extra.count === 0 &&
    sameNames === false &&
    result.order_ok !== false
  ) {
    lines.push("The rows match.");
  }
  const title =
    missing.count === 0 && extra.count === 0
      ? result.order_ok === false
        ? "Wrong order"
        : "Different column names"
      : "Different rows";
  return { correct: false, title, lines, samples };
}

/** One example row, as the step tables write values. */
export function rowText(row: Cell[]): string {
  return row.map(formatCell).join(" | ");
}
