/** A diagram for each step (spec 024), drawn from the step's own data: what DuckDB
 *  returned (match groups, condition results, group members, partitions, set operation
 *  sides). These functions only sort rows into the parts of a picture. */
import type { Cell, Step } from "./api";
import { sourceLabel } from "./clause";
import { formatCell } from "./format";
import { speaking, t } from "./lang";

export interface Chip {
  label: string;
  title: string;
  tone?: "kept" | "removed" | "null";
  /** The table row it stands for, when the step's table has one. */
  row: number | null;
}

export interface Region {
  id: string;
  label: string;
  note?: string;
  chips: Chip[];
  /** Kept by the step (shaded), or left out. */
  kept: boolean;
  /** The rows of the step's table this part filters to (for baskets: the group index). */
  rows: number[];
}

export type Diagram =
  | {
      kind: "venn";
      left: string;
      right: string;
      regions: [Region, Region, Region];
      /** A condition Venn (spec 049): the rows in neither circle. */
      outside?: Region;
      caption: string;
    }
  | { kind: "sieve"; regions: Region[]; caption: string }
  | { kind: "baskets"; regions: Region[]; caption: string }
  | { kind: "lanes"; regions: Region[]; caption: string };

/** Chips shown in one part before it shows "+N more". */
export const MAX_CHIPS = 40;

/** "3 dòng" / "3 rows": Vietnamese has no plural; English adds its s. */
function rows(n: number, word = t("dòng", "row")): string {
  return speaking() === "en" && n !== 1 ? `${n} ${word}s` : `${n} ${word}`;
}

function short(values: Cell[]): string {
  const text = values.map(formatCell).join(", ");
  return text.length > 14 ? `${text.slice(0, 13)}…` : text;
}

/** The join type as one word: inner, left, right, full or cross. */
function joinKind(step: Step): "inner" | "left" | "right" | "full" | "cross" {
  const t = (step.detail?.join_type ?? step.label).toUpperCase();
  if (t.startsWith("LEFT")) return "left";
  if (t.startsWith("RIGHT")) return "right";
  if (t.startsWith("FULL")) return "full";
  if (t.startsWith("CROSS") || t === ",") return "cross";
  return "inner";
}

function joinVenn(step: Step): Diagram | null {
  const d = step.detail;
  const match = d?.match;
  const right = d?.right;
  if (!match || !right) return null;
  const names = step.source_names;
  const rightName = names.at(-1) ?? t("bên phải", "right");
  const leftName =
    names.length > 2 ? t("các dòng đến giờ", "rows so far") : (names[0] ?? t("bên trái", "left"));
  const kind = joinKind(step);
  const last = names.length - 1;

  const leftOnly: Chip[] = match.left.flatMap((g, i) =>
    g === null
      ? [
          {
            label: names.length > 2 ? `#${i + 1}` : `${leftName}#${i + 1}`,
            title: t(
              `${leftName} dòng ${i + 1}: không có dòng khớp`,
              `${leftName} row ${i + 1}: no match`,
            ),
            row: null,
          },
        ]
      : [],
  );
  const rightOnly: Chip[] = match.right.flatMap((g, j) =>
    g === null
      ? [
          {
            label: `${rightName}#${right.rids[j]}`,
            title: t(
              `${rightName} dòng ${right.rids[j]}: ${short(right.rows[j])}: không có dòng khớp`,
              `${rightName} row ${right.rids[j]}: ${short(right.rows[j])}: no match`,
            ),
            row: null,
          },
        ]
      : [],
  );
  const pairs: number[] = [];
  const leftPadded: number[] = [];
  const rightPadded: number[] = [];
  step.row_status.forEach((s, r) => {
    const src = step.sources[r] ?? [];
    if (s !== "null_extended") pairs.push(r);
    else if (src[last] === null) leftPadded.push(r);
    else rightPadded.push(r);
  });
  // Rows without a match that stay (LEFT / RIGHT / FULL) are in the table, padded.
  leftPadded.forEach((r, k) => {
    if (leftOnly[k]) leftOnly[k].row = r;
  });
  rightPadded.forEach((r, k) => {
    if (rightOnly[k]) rightOnly[k].row = r;
  });
  const both: Chip[] = pairs.map((r) => ({
    label: sourceLabel(names, step.sources[r] ?? []).replace(/ /g, ""),
    title: t(
      `khớp: ${sourceLabel(names, step.sources[r] ?? [])}`,
      `matched: ${sourceLabel(names, step.sources[r] ?? [])}`,
    ),
    row: r,
  }));
  const keepsLeft = kind === "left" || kind === "full";
  const keepsRight = kind === "right" || kind === "full";
  const caption =
    kind === "cross"
      ? t(
          `CROSS JOIN ghép mỗi dòng với mọi dòng: ${rows(pairs.length, "cặp")}.`,
          `CROSS JOIN pairs every row with every row: ${rows(pairs.length, "pair")}.`,
        )
      : `${t(
          `${rows(both.length, "cặp khớp")}; ${leftOnly.length} dòng bên trái và ${rightOnly.length} dòng bên phải không tìm thấy dòng khớp`,
          `${rows(both.length, "matched pair")}; ${leftOnly.length} on the left and ${rightOnly.length} on the right found no match`,
        )}${keepsLeft || keepsRight ? "" : t(" nên bị bỏ", " and are left out")}.`;
  return {
    kind: "venn",
    left: leftName,
    right: rightName,
    caption,
    regions: [
      {
        id: "left",
        label: t(`chỉ ${leftName}`, `only ${leftName}`),
        note: keepsLeft ? t("giữ, điền NULL", "kept, padded with NULL") : t("bị bỏ", "left out"),
        chips: leftOnly,
        kept: keepsLeft,
        rows: leftPadded,
      },
      { id: "both", label: t("khớp", "matched"), chips: both, kept: true, rows: pairs },
      {
        id: "right",
        label: t(`chỉ ${rightName}`, `only ${rightName}`),
        note: keepsRight ? t("giữ, điền NULL", "kept, padded with NULL") : t("bị bỏ", "left out"),
        chips: rightOnly,
        kept: keepsRight,
        rows: rightPadded,
      },
    ],
  };
}

/** `a AND b` / `a OR b` as two circles (spec 049): the rows where each vế is TRUE, as DuckDB
 *  computed every vế; AND keeps the middle, OR both circles, never the rows outside. */
function conditionVenn(step: Step): Diagram | null {
  const d = step.detail;
  const values = d?.part_values as (boolean | null)[][] | null | undefined;
  const parts = d?.parts as string[] | undefined;
  const combinator = d?.combinator;
  if (!values || !parts || parts.length !== 2 || d?.exact === false) return null;
  if (combinator !== "AND" && combinator !== "OR") return null;
  const pick = (test: (a: boolean, b: boolean) => boolean) =>
    values.flatMap((v, r) => (test(v[0] === true, v[1] === true) ? [r] : []));
  const chip = (r: number): Chip => ({
    label: `#${r + 1}`,
    title: step.reasons[r] ?? "",
    tone: step.row_status[r] === "removed" ? "removed" : "kept",
    row: r,
  });
  const region = (id: string, label: string, rows: number[], kept: boolean): Region => ({
    id,
    label,
    chips: rows.map(chip),
    kept,
    rows,
  });
  const short = (s: string) => (s.length > 26 ? `${s.slice(0, 25)}…` : s);
  const and = combinator === "AND";
  const onlyA = pick((a, b) => a && !b);
  const both = pick((a, b) => a && b);
  const onlyB = pick((a, b) => !a && b);
  const neither = pick((a, b) => !a && !b);
  const kept = and ? both.length : onlyA.length + both.length + onlyB.length;
  return {
    kind: "venn",
    left: short(parts[0]),
    right: short(parts[1]),
    regions: [
      region("left", t(`chỉ ${short(parts[0])}`, `only ${short(parts[0])}`), onlyA, !and),
      region("both", t("cả hai vế", "both sides"), both, true),
      region("right", t(`chỉ ${short(parts[1])}`, `only ${short(parts[1])}`), onlyB, !and),
    ],
    outside: region("outside", t("không vế nào TRUE", "neither side TRUE"), neither, false),
    caption: `${
      and
        ? t(
            `AND chỉ giữ phần chung: ${kept} dòng có cả hai vế là TRUE.`,
            `AND keeps only the overlap: ${rows(kept)} where both sides are TRUE.`,
          )
        : t(
            `OR giữ cả hai vòng: ${kept} dòng có ít nhất một vế là TRUE.`,
            `OR keeps both circles: ${rows(kept)} where at least one side is TRUE.`,
          )
    } ${t(
      `${neither.length} dòng không có vế nào là TRUE (FALSE hoặc NULL) bị loại.`,
      `${rows(neither.length)} where neither side is TRUE (FALSE or NULL) ${neither.length === 1 ? "is" : "are"} removed.`,
    )}`,
  };
}

function sieve(step: Step): Diagram | null {
  const results = step.detail?.results;
  if (!results) return null;
  const exact = step.detail?.exact !== false;
  const chip = (r: number, tone: Chip["tone"]): Chip => ({
    label: `#${r + 1}`,
    title: step.reasons[r] ?? "",
    tone,
    row: r,
  });
  const pick = (test: (v: boolean | null) => boolean) =>
    results.flatMap((v, r) => (test(v) ? [r] : []));
  const truthy = pick((v) => v === true);
  const regions: Region[] = [
    {
      id: "true",
      label: "TRUE",
      note: t("được giữ", "passes"),
      chips: truthy.map((r) => chip(r, "kept")),
      kept: true,
      rows: truthy,
    },
  ];
  if (exact) {
    const falsy = pick((v) => v === false);
    const nulls = pick((v) => v === null);
    regions.push(
      {
        id: "false",
        label: "FALSE",
        note: t("bị loại", "removed"),
        chips: falsy.map((r) => chip(r, "removed")),
        kept: false,
        rows: falsy,
      },
      {
        id: "null",
        label: "NULL",
        note: t("cũng bị loại", "removed too"),
        chips: nulls.map((r) => chip(r, "null")),
        kept: false,
        rows: nulls,
      },
    );
  } else {
    const rest = pick((v) => v !== true);
    regions.push({
      id: "not-true",
      label: t("FALSE hoặc NULL", "FALSE or NULL"),
      note: t("bị loại", "removed"),
      chips: rest.map((r) => chip(r, "removed")),
      kept: false,
      rows: rest,
    });
  }
  const counts = regions.map((g) => `${g.rows.length} ${g.label}`).join(", ");
  return {
    kind: "sieve",
    regions,
    caption: t(
      `${rows(results.length)}: ${counts}. Chỉ TRUE được đi tiếp.`,
      `${rows(results.length)}: ${counts}. Only TRUE goes on.`,
    ),
  };
}

function baskets(step: Step): Diagram | null {
  const d = step.detail;
  if (!d?.members) return null;
  const keys = d.keys ?? [];
  const regions: Region[] = step.rows.map((row, g) => {
    const label =
      keys.length === 0
        ? t("mọi dòng", "all rows")
        : keys.map((_, i) => formatCell(row[i])).join(", ");
    const calcs = (d.calculations?.[g] ?? []).filter((c): c is string => c !== null);
    return {
      id: `group-${g}`,
      label,
      note: calcs.join(" · ") || undefined,
      chips: (d.members?.[g] ?? []).map((m) => ({
        label: `#${m.row}`,
        title: t(`dòng ${m.row}: ${short(m.values)}`, `row ${m.row}: ${short(m.values)}`),
        row: null,
      })),
      kept: true,
      rows: [g],
    };
  });
  const sizes = (d.members ?? []).reduce((n, m) => n + m.length, 0);
  return {
    kind: "baskets",
    regions,
    caption: t(
      `${rows(sizes)} chia vào ${rows(regions.length, "nhóm")}; mỗi nhóm thành một dòng.`,
      `${rows(sizes)} fall into ${rows(regions.length, "group")}; each group becomes one row.`,
    ),
  };
}

function setOpVenn(step: Step): Diagram | null {
  const op = step.detail?.set_op;
  if (!op?.other) return null;
  const operator = op.operator;
  const chip = (r: number): Chip => ({
    label: short(step.rows[r]),
    title: `row ${r + 1} (${op.inputs[op.sides[r]]?.name}): ${step.reasons[r] ?? step.row_status[r]}`,
    tone: step.row_status[r] === "removed" ? "removed" : "kept",
    row: r,
  });
  const pick = (test: (side: number, other: boolean) => boolean) =>
    op.sides.flatMap((side, r) => (test(side, op.other?.[r] ?? false) ? [r] : []));
  const leftOnly = pick((s, o) => s === 0 && !o);
  const both = pick((_, o) => o);
  const rightOnly = pick((s, o) => s === 1 && !o);
  const keeps = operator.startsWith("INTERSECT")
    ? [false, true, false]
    : operator.startsWith("EXCEPT")
      ? [true, false, false]
      : [true, true, true];
  const [left, right] = [
    op.inputs[0]?.name ?? t("bên trái", "left"),
    op.inputs[1]?.name ?? t("bên phải", "right"),
  ];
  return {
    kind: "venn",
    left,
    right,
    caption: t(
      `${operator} giữ phần tô màu: ${rows(step.row_status.filter((s) => s === "kept").length)} trong kết quả.`,
      `${operator} keeps the shaded part: ${rows(step.row_status.filter((s) => s === "kept").length)} in the result.`,
    ),
    regions: [
      {
        id: "left",
        label: t(`chỉ ${left}`, `only ${left}`),
        chips: leftOnly.map(chip),
        kept: keeps[0],
        rows: leftOnly,
      },
      {
        id: "both",
        label: t("có ở cả hai", "in both"),
        chips: both.map(chip),
        kept: keeps[1],
        rows: both,
      },
      {
        id: "right",
        label: t(`chỉ ${right}`, `only ${right}`),
        chips: rightOnly.map(chip),
        kept: keeps[2],
        rows: rightOnly,
      },
    ],
  };
}

function lanes(step: Step): Diagram | null {
  const d = step.detail;
  if (!d?.partitions) return null;
  const result = d.result_columns?.[0];
  const regions: Region[] = d.partitions.map((p, k) => ({
    id: `lane-${k}`,
    label: p.label,
    chips: p.rows.map((r) => ({
      label: result !== undefined ? formatCell(step.rows[r]?.[result] ?? null) : `#${r + 1}`,
      title: t(
        `dòng ${r + 1}: ${short(step.rows[r] ?? [])}`,
        `row ${r + 1}: ${short(step.rows[r] ?? [])}`,
      ),
      row: r,
    })),
    kept: true,
    rows: p.rows,
  }));
  return {
    kind: "lanes",
    regions,
    caption: `${t(
      `${rows(step.rows.length)} trong ${rows(regions.length, "phân vùng")}: mọi dòng ở lại và nhận`,
      `${rows(step.rows.length)} in ${rows(regions.length, "partition")}: every row stays and gets`,
    )} ${result !== undefined ? step.columns[result] : t("một giá trị mới", "a new value")}.`,
  };
}

/** The IN Venn of a WHERE over `x [NOT] IN (subquery)`: the outer values, the subquery's
 *  values, which rows fall in both. */
export function inVenn(step: Step): Diagram | null {
  const d = step.detail?.in_subquery;
  if (!d) return null;
  const inside = new Set(d.values.filter((v) => v !== null).map((v) => JSON.stringify(v)));
  const outerRows = d.left.map((v, r) => ({ v, r }));
  const isIn = ({ v }: { v: Cell }) => v !== null && inside.has(JSON.stringify(v));
  const matched = outerRows.filter(isIn);
  const outside = outerRows.filter((x) => !isIn(x));
  const outerSet = new Set(d.left.filter((v) => v !== null).map((v) => JSON.stringify(v)));
  const onlySub = [...new Set(d.values.map((v) => JSON.stringify(v)))]
    .map((s) => JSON.parse(s) as Cell)
    .filter((v) => v === null || !outerSet.has(JSON.stringify(v)));
  const chip = ({ v, r }: { v: Cell; r: number }): Chip => ({
    label: formatCell(v),
    title: step.reasons[r] ?? "",
    tone: v === null ? "null" : step.row_status[r] === "removed" ? "removed" : "kept",
    row: r,
  });
  return {
    kind: "venn",
    left: t("các dòng", "rows"),
    right: d.subquery,
    caption:
      d.has_null && d.negated
        ? t(
            `${d.subquery} có NULL, nên NOT IN không bao giờ là TRUE: không dòng nào qua.`,
            `${d.subquery} contains NULL, so NOT IN is never TRUE: no row passes.`,
          )
        : t(
            `${rows(matched.length)} có trong ${d.subquery}, ${outside.length} dòng không có; ${d.negated ? "NOT IN giữ những dòng không có" : "IN giữ những dòng có"}.`,
            `${rows(matched.length)} found in ${d.subquery}, ${outside.length} not; ${d.negated ? "NOT IN keeps the ones not found" : "IN keeps the ones found"}.`,
          ),
    regions: [
      {
        id: "left",
        label: t("không có trong đó", "not in it"),
        chips: outside.map(chip),
        kept: d.negated && !d.has_null,
        rows: outside.map((x) => x.r),
      },
      {
        id: "both",
        label: t("có ở cả hai", "in both"),
        chips: matched.map(chip),
        kept: !d.negated,
        rows: matched.map((x) => x.r),
      },
      {
        id: "right",
        label: t(`chỉ có trong ${d.subquery}`, `only in ${d.subquery}`),
        chips: onlySub.map((v) => ({
          label: formatCell(v),
          title:
            v === null
              ? t(
                  "một NULL trong các giá trị của truy vấn con",
                  "a NULL among the subquery's values",
                )
              : t("không dòng nào có giá trị này", "no row has this value"),
          tone: v === null ? "null" : undefined,
          row: null,
        })),
        kept: false,
        rows: [],
      },
    ],
  };
}

/** The step's diagram, or null for steps without one (FROM, SELECT, ORDER BY, …). */
export function diagramFor(step: Step): Diagram | null {
  switch (step.kind) {
    case "join":
      return joinVenn(step);
    case "where":
    case "having":
    case "qualify":
      return conditionVenn(step) ?? sieve(step);
    case "group":
      return baskets(step);
    case "setop":
      return setOpVenn(step);
    case "window":
      return lanes(step);
    default:
      return null;
  }
}
