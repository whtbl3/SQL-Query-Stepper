import type { TruthColumn } from "./DataTable";
import type { Cell, CteResult, Step } from "./api";
import { formatCell } from "./format";
import { t } from "./lang";

/** Rows a step holds after it runs: everything except rows it removed (WHERE). */
export function keptCount(step: Step): number {
  return step.row_status.filter((s) => s !== "removed").length;
}

/** Indexes of the rows to show; removed rows are left out when hiding them. */
export function visibleRows(step: Step, hideRemoved: boolean): number[] {
  return step.rows.flatMap((_, i) => (hideRemoved && step.row_status[i] === "removed" ? [] : [i]));
}

/** WHERE, HAVING, QUALIFY, DISTINCT, LIMIT and set operations keep some rows and strike the others through. */
export function filtersRows(step: Step): boolean {
  return ["where", "having", "qualify", "distinct", "limit", "setop"].includes(step.kind);
}

/** Extra columns for the last steps: where each row came from, and for ORDER BY its
 *  previous position, ties, and sort keys that are not selected. */
export function tailColumns(step: Step): { header: string; values: Cell[] }[] {
  const d = step.detail;
  const from = (d?.previous_rows ?? []).map((k) => (k === null ? null : `#${k}`));
  if (step.kind === "select" && d?.previous_rows)
    return [{ header: t("từ", "from"), values: from }];
  if (step.kind === "order" && d?.previous_rows) {
    const was = from.map((k, i) =>
      k !== null && d.ties?.[i] ? t(`${k} · bằng nhau`, `${k} · tie`) : k,
    );
    return [
      { header: t("trước đó", "was"), values: was },
      ...(d.extra ?? []).map((e) => ({
        header: t(
          `${e.header} (khóa sắp xếp, không được chọn)`,
          `${e.header} (sort key, not selected)`,
        ),
        values: e.values,
      })),
    ];
  }
  return [];
}

/** SELECT: the expression under each computed column's header (`← price * 2`). */
export function headerNotes(step: Step): (string | null)[] | undefined {
  if (step.kind === "order") {
    // Name the sort keys under their headers: "↑ sorted by (1st)".
    const cols = step.detail?.sort_columns ?? [];
    if (cols.length === 0) return undefined;
    const several = cols.length > 1;
    return step.columns.map((_, i) => {
      const k = cols.indexOf(i);
      if (k < 0) return null;
      const arrow = step.detail?.sort_desc?.[k]
        ? t("↓ sắp xếp giảm dần", "↓ sorted, descending")
        : t("↑ sắp xếp tăng dần", "↑ sorted, ascending");
      return several
        ? t(
            `${arrow} (khóa ${step.detail?.sort_rank?.[k] ?? k + 1})`,
            `${arrow} (key ${step.detail?.sort_rank?.[k] ?? k + 1})`,
          )
        : arrow;
    });
  }
  if (step.kind === "per_row") {
    const kind = step.detail?.answer_kind;
    const note =
      kind === "exists"
        ? t("các dòng nó trả về", "rows it returns")
        : kind === "scalar"
          ? t("giá trị của nó", "its value")
          : t("các giá trị nó trả về", "the values it returns");
    return step.columns.map((_, i) => (i === step.columns.length - 1 ? note : null));
  }
  const expressions = step.detail?.expressions;
  if (step.kind !== "select" || !expressions) return undefined;
  return expressions.map((e) => (e === null ? null : e.slice(e.indexOf("←"))));
}

/** WHERE/HAVING: one TRUE/FALSE/NULL column per top-level part (if compound), then the result. */
export function truthColumns(step: Step): TruthColumn[] {
  const d = step.detail;
  if (!filtersRows(step) || !d?.results) return [];
  if (d.exact === false) {
    return [{ header: "result", values: d.results.map((v) => (v === true ? true : "unknown")) }];
  }
  const result = { header: "result", values: d.results };
  const parts = d.parts ?? [];
  if (!d.part_values || (parts.length < 2 && d.combinator !== "NOT")) return [result];
  const values = d.part_values;
  return [...parts.map((header, i) => ({ header, values: values.map((row) => row[i]) })), result];
}

/** A calculation shown under its value; the column header already names the aggregate. */
export function calculationNote(column: string, calculation: string | null): string | null {
  if (calculation === null) return null;
  return calculation.startsWith(`${column} `) ? calculation.slice(column.length + 1) : calculation;
}

export interface ScopeGroup {
  /** The CTE these steps build; null for the main query. */
  scope: string | null;
  start: number;
  end: number;
  /** CTEs read by FROM / JOIN steps of this group. */
  reads: string[];
}

/** Consecutive steps that build the same CTE (or the main query), in pipeline order. */
export function scopeGroups(steps: Step[]): ScopeGroup[] {
  const groups: ScopeGroup[] = [];
  steps.forEach((step, i) => {
    const scope = step.scope ?? null;
    let group = groups[groups.length - 1];
    if (!group || group.scope !== scope) {
      group = { scope, start: i, end: i, reads: [] };
      groups.push(group);
    }
    group.end = i + 1;
    const sources = [
      step.detail?.cte_source,
      ...(step.detail?.set_op?.inputs ?? []).map((i) => i.name),
    ];
    for (const source of sources) {
      if (source && !group.reads.includes(source)) group.reads.push(source);
    }
  });
  return groups;
}

/** Index of the step whose rows are the CTE `name`'s table: the last such step before
 *  `before` (a later WITH of the same name inside another CTE does not count). */
export function cteResultStep(steps: Step[], name: string, before: number): number | null {
  for (let i = Math.min(before, steps.length) - 1; i >= 0; i--) {
    if (steps[i].detail?.cte_result?.name === name) return i;
  }
  return null;
}

/** "t and the main query" / "not read by the rest of the query". */
function readersText(readBy: (string | null)[], reads: number): string {
  if (reads === 0)
    return t("không được phần còn lại của câu lệnh đọc", "not read by the rest of the query");
  const names = readBy.map((r) => r ?? t("câu lệnh chính", "the main query"));
  const list =
    names.length > 1
      ? t(
          `${names.slice(0, -1).join(", ")} và ${names.at(-1)}`,
          `${names.slice(0, -1).join(", ")} and ${names.at(-1)}`,
        )
      : names[0];
  return t(
    `được ${list} đọc${reads > names.length ? ` (${reads} lần)` : ""}`,
    `read by ${list}${reads > names.length ? ` (${reads} times)` : ""}`,
  );
}

function valuesText(values: Cell[]): string {
  const shown = [...new Set(values)].map(formatCell);
  return shown.length > 10
    ? t(
        `${shown.slice(0, 9).join(", ")}, … (${shown.length} giá trị)`,
        `${shown.slice(0, 9).join(", ")}, … (${shown.length} values)`,
      )
    : shown.join(", ");
}

/** The sentence over the last step of a CTE or subquery: what the rest of the query gets. */
export function cteResultText(result: CteResult): string {
  const r = result.returns;
  if (r?.kind === "value") {
    return result.rows === 0
      ? t(
          "Truy vấn con này không trả về dòng nào, nên giá trị của nó là NULL.",
          "This subquery returns no row, so its value is NULL.",
        )
      : t(
          `Truy vấn con này trả về một giá trị: ${formatCell(r.value)}. Câu lệnh dùng giá trị này thay cho truy vấn con.`,
          `This subquery returns one value: ${formatCell(r.value)}. The query uses it in place of the subquery.`,
        );
  }
  if (r?.kind === "list") {
    if (r.values.length === 0)
      return t(
        "Truy vấn con này không trả về dòng nào: IN là FALSE và NOT IN là TRUE với mọi dòng.",
        "This subquery returns no rows: IN is FALSE and NOT IN TRUE for every row.",
      );
    const text = t(
      `Truy vấn con này trả về danh sách (${valuesText(r.values)}).`,
      `This subquery returns the list (${valuesText(r.values)}).`,
    );
    return r.has_null
      ? t(
          `${text} Danh sách có NULL: NOT IN không bao giờ là TRUE.`,
          `${text} It contains NULL: NOT IN can never be TRUE.`,
        )
      : text;
  }
  if (r?.kind === "rows") {
    return r.count === 0
      ? t(
          "Truy vấn con này không trả về dòng nào, nên EXISTS là FALSE (và NOT EXISTS là TRUE) với mọi dòng.",
          "This subquery returns no rows, so EXISTS is FALSE (and NOT EXISTS TRUE) for every row.",
        )
      : t(
          `Truy vấn con này trả về ${r.count} dòng, nên EXISTS là TRUE (và NOT EXISTS là FALSE) với mọi dòng.`,
          `This subquery returns ${r.count} ${r.count === 1 ? "row" : "rows"}, so EXISTS is TRUE (and NOT EXISTS FALSE) for every row.`,
        );
  }
  if (result.kind === "query" || result.kind === "set") {
    const what =
      result.kind === "set"
        ? t(`kết quả của ${result.name}`, `the result of ${result.name}`)
        : result.name;
    const by = (result.read_by ?? []).join(t(" và ", " and "));
    return t(
      `Các dòng này là ${what} (${result.columns.join(", ")}): ${result.rows} dòng, được ${by} kết hợp ở một bước sau.`,
      `These rows are ${what} (${result.columns.join(", ")}): ${result.rows} ${result.rows === 1 ? "row" : "rows"}, combined by ${by} in a later step.`,
    );
  }
  const table = `${result.name}${result.columns.length ? ` (${result.columns.join(", ")})` : ""}`;
  const size = t(`${result.rows} dòng`, `${result.rows} ${result.rows === 1 ? "row" : "rows"}`);
  if (result.kind === "from") {
    return t(
      `Các dòng này là truy vấn con ${table}: ${size}, được câu lệnh bao quanh đọc.`,
      `These rows are the subquery ${table}: ${size}, read by the query around it.`,
    );
  }
  return t(
    `Các dòng này là bảng ${table}: ${size}, ${readersText(result.read_by ?? [], result.reads ?? 0)}.`,
    `These rows are the table ${table}: ${size}, ${readersText(result.read_by ?? [], result.reads ?? 0)}.`,
  );
}

/** A per_row step: indexes of the outer columns its subquery reads. */
export function perRowMarks(step: Step): number[] {
  const outer = step.detail?.outer_columns ?? [];
  return step.columns.flatMap((c, i) => (outer.includes(c) ? [i] : []));
}

/** A set operation step: per row, the side it comes from, for the band at the left. */
export function setOpBands(
  step: Step,
): { label: string; band: number; first: boolean }[] | undefined {
  const op = step.detail?.set_op;
  if (!op) return undefined;
  return op.sides.map((side, i) => ({
    label: op.inputs[side]?.name ?? "",
    band: side,
    first: i === 0 || op.sides[i - 1] !== side,
  }));
}

/** A set operation step: the rows (1-based, inclusive) each side fills. */
export function setOpRanges(step: Step): { name: string; from: number; to: number }[] {
  let start = 1;
  return (step.detail?.set_op?.inputs ?? []).map((input) => {
    const range = { name: input.name, from: start, to: start + input.rows - 1 };
    start += input.rows;
    return range;
  });
}
