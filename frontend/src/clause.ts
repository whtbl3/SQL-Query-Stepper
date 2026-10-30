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
  select: { keyword: "SELECT", colorVar: "--clause-select" },
  distinct: { keyword: "DISTINCT", colorVar: "--clause-select" },
  order: { keyword: "ORDER BY", colorVar: "--clause-order" },
  limit: { keyword: "LIMIT", colorVar: "--clause-limit" },
  cte: { keyword: "WITH", colorVar: "--clause-other" },
  subquery: { keyword: "SUBQUERY", colorVar: "--clause-other" },
};

export function clauseOf(kind: string): ClauseStyle {
  return CLAUSES[kind] ?? { keyword: kind.toUpperCase(), colorVar: "--clause-other" };
}

/** The part of a step label after its keyword: "FROM customers" → "customers". */
export function stepDetail(step: { kind: string; label: string }): string {
  const { keyword } = clauseOf(step.kind);
  return step.label.startsWith(`${keyword} `) ? step.label.slice(keyword.length + 1) : step.label;
}

/** Bar widths in percent of the largest row count; tiny non-zero counts stay visible. */
export function barWidths(counts: number[]): number[] {
  const max = Math.max(0, ...counts);
  if (max === 0) return counts.map(() => 0);
  return counts.map((n) => (n === 0 ? 0 : Math.max(3, Math.round((n / max) * 100))));
}
