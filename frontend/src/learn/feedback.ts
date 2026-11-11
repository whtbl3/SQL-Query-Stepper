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

const rows = (n: number) => `${n} dòng`;
const list = (names: string[]) => (names.length === 0 ? "không có" : names.join(", "));

export function feedbackFor(result: CheckResult): Feedback {
  const { columns, missing, extra } = result;
  if (result.correct) {
    return {
      correct: true,
      title: "Đúng rồi",
      lines: [
        result.got_rows === 0
          ? "Câu lệnh không trả về dòng nào, đúng như yêu cầu."
          : `Câu lệnh trả về đúng ${rows(result.got_rows)} cần có.`,
      ],
      samples: [],
    };
  }

  const lines: string[] = [];
  const samples: Feedback["samples"] = [];
  if (!missing || !extra) {
    lines.push(
      `Câu lệnh của bạn trả về ${columns.got.length} cột (${list(columns.got)}); kết quả cần có ${columns.expected.length} cột (${list(columns.expected)}).`,
    );
    return { correct: false, title: "Khác số cột", lines, samples };
  }

  const sameNames =
    columns.got.map((c) => c.toLowerCase()).join("\n") ===
    columns.expected.map((c) => c.toLowerCase()).join("\n");
  if (!sameNames) {
    lines.push(`Tên cột: của bạn là ${list(columns.got)}; cần là ${list(columns.expected)}.`);
  }
  if (result.got_rows === 0 && result.expected_rows > 0) {
    lines.push(`Câu lệnh không trả về dòng nào; cần có ${rows(result.expected_rows)}.`);
  } else {
    if (missing.count > 0) {
      lines.push(`Thiếu ${rows(missing.count)} so với kết quả cần có.`);
      samples.push({
        label: "Dòng bị thiếu, ví dụ",
        columns: columns.expected,
        rows: missing.rows,
      });
    }
    if (extra.count > 0) {
      lines.push(`Thừa ${rows(extra.count)} không có trong kết quả cần có.`);
      samples.push({
        label: "Dòng thừa, ví dụ",
        columns: columns.got,
        rows: extra.rows,
      });
    }
  }
  if (missing.count === 0 && extra.count === 0 && result.order_ok === false) {
    lines.push("Các dòng đã đúng, nhưng chưa đúng thứ tự đề yêu cầu.");
  }
  if (
    missing.count === 0 &&
    extra.count === 0 &&
    sameNames === false &&
    result.order_ok !== false
  ) {
    lines.push("Các dòng thì đã khớp.");
  }
  const title =
    missing.count === 0 && extra.count === 0
      ? result.order_ok === false
        ? "Sai thứ tự"
        : "Khác tên cột"
      : "Khác dòng";
  return { correct: false, title, lines, samples };
}

/** One example row, as the step tables write values. */
export function rowText(row: Cell[]): string {
  return row.map(formatCell).join(" | ");
}
