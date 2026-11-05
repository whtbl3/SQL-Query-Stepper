/** A diagram for each step (spec 024), drawn from the step's own data: what DuckDB
 *  returned (match groups, condition results, group members, partitions, set operation
 *  sides). These functions only sort rows into the parts of a picture. */
import type { Cell, Step } from "./api";
import { sourceLabel } from "./clause";
import { formatCell } from "./format";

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
      caption: string;
    }
  | { kind: "sieve"; regions: Region[]; caption: string }
  | { kind: "baskets"; regions: Region[]; caption: string }
  | { kind: "lanes"; regions: Region[]; caption: string };

/** Chips shown in one part before it shows "+N more". */
export const MAX_CHIPS = 40;

function rows(n: number, word = "dòng"): string {
  return `${n} ${word}`;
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
  const rightName = names.at(-1) ?? "bên phải";
  const leftName = names.length > 2 ? "các dòng đến giờ" : (names[0] ?? "bên trái");
  const kind = joinKind(step);
  const last = names.length - 1;

  const leftOnly: Chip[] = match.left.flatMap((g, i) =>
    g === null
      ? [
          {
            label: names.length > 2 ? `#${i + 1}` : `${leftName}#${i + 1}`,
            title: `${leftName} dòng ${i + 1}: không có dòng khớp`,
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
            title: `${rightName} dòng ${right.rids[j]}: ${short(right.rows[j])}: không có dòng khớp`,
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
    title: `khớp: ${sourceLabel(names, step.sources[r] ?? [])}`,
    row: r,
  }));
  const keepsLeft = kind === "left" || kind === "full";
  const keepsRight = kind === "right" || kind === "full";
  const caption =
    kind === "cross"
      ? `CROSS JOIN ghép mỗi dòng với mọi dòng: ${rows(pairs.length, "cặp")}.`
      : `${rows(both.length, "cặp khớp")}; ${leftOnly.length} dòng bên trái và ${rightOnly.length} dòng bên phải không tìm thấy dòng khớp${
          keepsLeft || keepsRight ? "" : " nên bị bỏ"
        }.`;
  return {
    kind: "venn",
    left: leftName,
    right: rightName,
    caption,
    regions: [
      {
        id: "left",
        label: `chỉ ${leftName}`,
        note: keepsLeft ? "giữ, điền NULL" : "bị bỏ",
        chips: leftOnly,
        kept: keepsLeft,
        rows: leftPadded,
      },
      { id: "both", label: "khớp", chips: both, kept: true, rows: pairs },
      {
        id: "right",
        label: `chỉ ${rightName}`,
        note: keepsRight ? "giữ, điền NULL" : "bị bỏ",
        chips: rightOnly,
        kept: keepsRight,
        rows: rightPadded,
      },
    ],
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
      note: "được giữ",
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
        note: "bị loại",
        chips: falsy.map((r) => chip(r, "removed")),
        kept: false,
        rows: falsy,
      },
      {
        id: "null",
        label: "NULL",
        note: "cũng bị loại",
        chips: nulls.map((r) => chip(r, "null")),
        kept: false,
        rows: nulls,
      },
    );
  } else {
    const rest = pick((v) => v !== true);
    regions.push({
      id: "not-true",
      label: "FALSE hoặc NULL",
      note: "bị loại",
      chips: rest.map((r) => chip(r, "removed")),
      kept: false,
      rows: rest,
    });
  }
  const counts = regions.map((g) => `${g.rows.length} ${g.label}`).join(", ");
  return {
    kind: "sieve",
    regions,
    caption: `${rows(results.length)}: ${counts}. Chỉ TRUE được đi tiếp.`,
  };
}

function baskets(step: Step): Diagram | null {
  const d = step.detail;
  if (!d?.members) return null;
  const keys = d.keys ?? [];
  const regions: Region[] = step.rows.map((row, g) => {
    const label =
      keys.length === 0 ? "mọi dòng" : keys.map((_, i) => formatCell(row[i])).join(", ");
    const calcs = (d.calculations?.[g] ?? []).filter((c): c is string => c !== null);
    return {
      id: `group-${g}`,
      label,
      note: calcs.join(" · ") || undefined,
      chips: (d.members?.[g] ?? []).map((m) => ({
        label: `#${m.row}`,
        title: `dòng ${m.row}: ${short(m.values)}`,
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
    caption: `${rows(sizes)} chia vào ${rows(regions.length, "nhóm")}; mỗi nhóm thành một dòng.`,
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
  const [left, right] = [op.inputs[0]?.name ?? "bên trái", op.inputs[1]?.name ?? "bên phải"];
  return {
    kind: "venn",
    left,
    right,
    caption: `${operator} giữ phần tô màu: ${rows(step.row_status.filter((s) => s === "kept").length)} trong kết quả.`,
    regions: [
      {
        id: "left",
        label: `chỉ ${left}`,
        chips: leftOnly.map(chip),
        kept: keeps[0],
        rows: leftOnly,
      },
      { id: "both", label: "có ở cả hai", chips: both.map(chip), kept: keeps[1], rows: both },
      {
        id: "right",
        label: `chỉ ${right}`,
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
      title: `dòng ${r + 1}: ${short(step.rows[r] ?? [])}`,
      row: r,
    })),
    kept: true,
    rows: p.rows,
  }));
  return {
    kind: "lanes",
    regions,
    caption: `${rows(step.rows.length)} trong ${rows(regions.length, "phân vùng")}: mọi dòng ở lại và nhận ${
      result !== undefined ? step.columns[result] : "một giá trị mới"
    }.`,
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
    left: "các dòng",
    right: d.subquery,
    caption:
      d.has_null && d.negated
        ? `${d.subquery} có NULL, nên NOT IN không bao giờ là TRUE: không dòng nào qua.`
        : `${rows(matched.length)} có trong ${d.subquery}, ${outside.length} dòng không có; ${d.negated ? "NOT IN giữ những dòng không có" : "IN giữ những dòng có"}.`,
    regions: [
      {
        id: "left",
        label: "không có trong đó",
        chips: outside.map(chip),
        kept: d.negated && !d.has_null,
        rows: outside.map((x) => x.r),
      },
      {
        id: "both",
        label: "có ở cả hai",
        chips: matched.map(chip),
        kept: !d.negated,
        rows: matched.map((x) => x.r),
      },
      {
        id: "right",
        label: `chỉ có trong ${d.subquery}`,
        chips: onlySub.map((v) => ({
          label: formatCell(v),
          title:
            v === null
              ? "một NULL trong các giá trị của truy vấn con"
              : "không dòng nào có giá trị này",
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
      return sieve(step);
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
