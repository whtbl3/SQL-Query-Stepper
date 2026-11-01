/** How each step kind is named and coloured in the pipeline and result header. */
export interface ClauseStyle {
  keyword: string;
  /** CSS custom property holding the clause colour */
  colorVar: string;
}

const CLAUSES: Record<string, ClauseStyle> = {
  from: { keyword: "FROM", colorVar: "--clause-from" },
  join: { keyword: "JOIN", colorVar: "--clause-join" },
  where: { keyword: "WHERE", colorVar: "--clause-where" },
  group: { keyword: "GROUP BY", colorVar: "--clause-group" },
  having: { keyword: "HAVING", colorVar: "--clause-having" },
  window: { keyword: "WINDOW", colorVar: "--clause-window" },
  qualify: { keyword: "QUALIFY", colorVar: "--clause-window" },
  select: { keyword: "SELECT", colorVar: "--clause-select" },
  distinct: { keyword: "DISTINCT", colorVar: "--clause-select" },
  order: { keyword: "ORDER BY", colorVar: "--clause-order" },
  limit: { keyword: "LIMIT", colorVar: "--clause-limit" },
  cte: { keyword: "WITH", colorVar: "--clause-other" },
  subquery: { keyword: "SUBQUERY", colorVar: "--clause-subquery" },
  per_row: { keyword: "EACH ROW", colorVar: "--clause-subquery" },
  setop: { keyword: "SET OPERATION", colorVar: "--clause-setop" },
  iterations: { keyword: "ITERATIONS", colorVar: "--clause-subquery" },
};

export function clauseOf(kind: string): ClauseStyle {
  return CLAUSES[kind] ?? { keyword: kind.toUpperCase(), colorVar: "--clause-other" };
}

interface StepLike {
  kind: string;
  label: string;
  detail?: { join_type?: string } | null;
}

/** The keyword shown for a step: the clause, or the join type ("LEFT JOIN") for joins. */
export function stepKeyword(step: StepLike): string {
  // Set operations: the label is the operator ("UNION ALL").
  if (step.kind === "setop") return step.label;
  // Aggregates without GROUP BY: all rows are one group; no GROUP BY to name.
  if (step.kind === "group" && step.label.startsWith("AGGREGATE")) return "AGGREGATE";
  return step.detail?.join_type ?? clauseOf(step.kind).keyword;
}

/** The part of a step label after its keyword: "FROM customers" → "customers". */
export function stepDetail(step: StepLike): string {
  const keyword = stepKeyword(step);
  if (step.label === keyword) return "";
  return step.label.startsWith(`${keyword} `) ? step.label.slice(keyword.length + 1) : step.label;
}

/** The source rows a combined row came from: `c #1 + o #2`; padded (NULL) sides are left out. */
export function sourceLabel(names: string[], rows: (number | null)[]): string {
  return names
    .map((name, i) => (rows[i] === null ? null : `${name} #${rows[i]}`))
    .filter((part) => part !== null)
    .join(" + ");
}

/** Split `alias.column` into its alias prefix and column name, for known aliases only. */
export function splitQualified(
  column: string,
  aliases: string[],
): { prefix: string; name: string } {
  const dot = column.indexOf(".");
  if (dot > 0 && aliases.includes(column.slice(0, dot))) {
    return { prefix: column.slice(0, dot + 1), name: column.slice(dot + 1) };
  }
  return { prefix: "", name: column };
}

/** Bar widths in percent of the largest row count; tiny non-zero counts stay visible. */
export function barWidths(counts: number[]): number[] {
  const max = Math.max(0, ...counts);
  if (max === 0) return counts.map(() => 0);
  return counts.map((n) => (n === 0 ? 0 : Math.max(3, Math.round((n / max) * 100))));
}
