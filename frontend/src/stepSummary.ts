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

function rows(n: number, word = "dòng"): string {
  return `${n} ${word}`;
}

/** One plain sentence with the step's own numbers (in Vietnamese, spec 049). */
export function stepSummary(step: Step, previous: Step | undefined): string {
  const { in: before, out } = rowsInOut(step, previous);
  const detail = stepDetail(step);
  const all = before ?? out;
  switch (step.kind) {
    case "from":
      return `Đọc ${rows(out)} từ ${detail}.`;
    case "join": {
      const padded = step.row_status.filter((s) => s === "null_extended").length;
      const made = `${stepKeyword(step)} tạo ra ${rows(out)}`;
      return padded > 0
        ? `${made}; ${padded} dòng không tìm thấy dòng khớp nên được điền NULL.`
        : `${made}.`;
    }
    case "where":
    case "qualify":
      return `Giữ ${out} trong ${rows(all)}: những dòng có ${detail} là TRUE.`;
    case "having":
      return `Giữ ${out} trong ${rows(all, "nhóm")}: những nhóm có ${detail} là TRUE.`;
    case "group":
      return step.label.startsWith("AGGREGATE")
        ? `Cả ${rows(all)} gộp thành một nhóm.`
        : `Tạo ${rows(out, "nhóm")} từ ${rows(all)}.`;
    case "window": {
      const added = step.detail?.result_columns?.length ?? 1;
      return `Thêm ${rows(added, "cột")}; cả ${rows(out)} vẫn giữ nguyên.`;
    }
    case "select":
      return `Tính ${rows(step.columns.length, "cột")} cho mỗi dòng trong ${rows(out)}.`;
    case "distinct":
      return `Bỏ ${rows(all - out, "dòng trùng")}; còn ${out} dòng.`;
    case "order":
      return `Sắp xếp ${rows(out)} theo ${detail}.`;
    case "limit":
      return `Giữ ${out} trong ${rows(all)}.`;
    case "per_row": {
      const inputs = step.detail?.input_count;
      const runs = `Chạy ${step.detail?.subquery ?? "truy vấn con"} một lần cho mỗi dòng trong ${rows(step.rows.length)}`;
      return inputs !== undefined ? `${runs} (${inputs} đầu vào khác nhau).` : `${runs}.`;
    }
    case "iterations": {
      const k = step.detail?.chosen;
      const rounds = step.detail?.rounds ?? [];
      if (k == null) return `Phần khởi đầu tìm được ${rows(out)}; không còn gì để đệ quy.`;
      const input = rounds[k - 1]?.added ?? 0;
      const found = rounds.filter((r) => r.round < k).reduce((n, r) => n + r.added, 0);
      return `Vòng ${k} chạy phần đệ quy trên ${rows(input)} mà vòng ${k - 1} thêm vào; đến giờ đã tìm được ${rows(found)}.`;
    }
    case "setop":
      return out === all
        ? `Giữ cả ${rows(all)} của hai vế.`
        : `Giữ ${out} trong ${rows(all)} của hai vế.`;
    default:
      return "";
  }
}
