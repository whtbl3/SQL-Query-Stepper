import { type CSSProperties, useState } from "react";
import { UsesLine } from "./UsesLine";
import type { Cell, Step } from "./api";
import { splitQualified } from "./clause";
import { formatCell, isNumericColumn } from "./format";
import { groupOutline } from "./groupOutline";
import { t } from "./lang";
import { aggregateColor, columnRoles } from "./matchColors";
import { aggregateSymbol } from "./stepSummary";

interface Props {
  step: Step;
  /** Show only this group (picked in the step's diagram, spec 024). */
  onlyGroup?: number | null;
  /** Groups related to the traced row (spec 025). */
  traced?: Set<number>;
}

function Value({ value }: { value: Cell }) {
  if (value === null) return <span className="null">NULL</span>;
  return <>{formatCell(value)}</>;
}

/** The GROUP BY step as grouped rows, like a spreadsheet outline: each group's row with its
 *  aggregates, followed by the rows that make it up. */
export function GroupOutline({ step, onlyGroup = null, traced }: Props) {
  const d = step.detail ?? {};
  const memberColumns = d.member_columns ?? [];
  const aggregates = d.aggregates ?? [];
  const uses = d.aggregate_uses ?? [];
  const groupCount = step.rows.length;
  const [closed, setClosed] = useState<Set<number>>(new Set());

  const toggle = (g: number) =>
    setClosed((current) => {
      const next = new Set(current);
      if (next.has(g)) next.delete(g);
      else next.add(g);
      return next;
    });
  const allClosed = closed.size === groupCount && groupCount > 0;
  const rows = groupOutline(step, (g) => !closed.has(g)).filter(
    (r) => onlyGroup === null || r.group === onlyGroup,
  );
  const memberValues = (d.members ?? []).flat().map((m) => m.values);
  const numeric = memberColumns.map((_, i) => isNumericColumn(memberValues, i));
  const aliases = memberColumns.flatMap((c) => {
    const dot = c.indexOf(".");
    return dot > 0 ? [c.slice(0, dot)] : [];
  });
  // Headers only: key columns get the GROUP BY colour and each aggregate shares its colour
  // with the member column it reads (spec 005). Body cells stay neutral to keep them readable.
  const roles = columnRoles(memberColumns, d.key_columns ?? [], d.aggregate_columns ?? []);
  const memberTint = (i: number, extra?: string) => {
    const role = roles[i];
    const color =
      role.role === "key"
        ? "var(--clause-group)"
        : role.role === "aggregate"
          ? aggregateColor(role.aggregate)
          : null;
    return {
      className:
        [extra, color ? `tinted col-${role.role}` : ""].filter(Boolean).join(" ") || undefined,
      style: color ? ({ "--col-color": color } as CSSProperties) : undefined,
    };
  };
  const aggregateTint = (j: number, extra: string) => ({
    className: `${extra} tinted col-aggregate`,
    style: { "--col-color": aggregateColor(j) } as CSSProperties,
  });

  return (
    <div className="outline">
      <div className="outline-bar">
        <button
          type="button"
          aria-pressed={allClosed}
          onClick={() => setClosed(new Set(step.rows.map((_, g) => g)))}
        >
          {t("Chỉ các nhóm", "Groups only")}
        </button>
        <button type="button" aria-pressed={closed.size === 0} onClick={() => setClosed(new Set())}>
          {t("Nhóm và dòng", "Groups and rows")}
        </button>
      </div>
      <table className="data outline-table">
        <thead>
          <tr>
            <th scope="col">{t("nhóm", "group")}</th>
            <th scope="col" className="rownum">
              #
            </th>
            {memberColumns.map((c, i) => {
              const { prefix, name } = splitQualified(c, aliases);
              return (
                // biome-ignore lint/suspicious/noArrayIndexKey: columns may repeat a name
                <th key={i} scope="col" {...memberTint(i, numeric[i] ? "num" : undefined)}>
                  {prefix && <span className="alias">{prefix}</span>}
                  {name}
                </th>
              );
            })}
            {aggregates.map((a, j) => (
              <th key={a} scope="col" {...aggregateTint(j, "num aggregate")}>
                {aggregateSymbol(a) && (
                  <span className="agg-symbol" aria-hidden="true">
                    {aggregateSymbol(a)}
                  </span>
                )}
                {a}
                <UsesLine uses={uses[j]} />
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r) =>
            r.kind === "group" ? (
              <tr
                key={`g${r.group}`}
                data-group={r.group}
                className={traced?.has(r.group) ? "group-head traced" : "group-head"}
              >
                <th scope="row" className="group-label">
                  <button
                    type="button"
                    className="expand"
                    aria-expanded={!closed.has(r.group)}
                    onClick={() => toggle(r.group)}
                  >
                    {r.label === "all rows" ? t("Toàn bộ dòng", "All rows") : r.label}
                  </button>
                  <span className="group-size">
                    {r.size} {t("dòng", r.size === 1 ? "row" : "rows")}
                  </span>
                </th>
                <td className="rownum" />
                {memberColumns.map((c) => (
                  <td key={c} />
                ))}
                {r.aggregates.map((a, j) => (
                  <td key={aggregates[j]} className="num aggregate">
                    <Value value={a.value} />
                    {a.note && <span className="cell-note">{a.note}</span>}
                  </td>
                ))}
              </tr>
            ) : (
              <tr key={`m${r.group}-${r.row}`} className="group-member" data-group={r.group}>
                <td className="group-identity">
                  {t("Nhóm", "Group")} {r.group + 1}
                </td>
                <td className="rownum">{r.row}</td>
                {r.values.map((v, i) => (
                  // biome-ignore lint/suspicious/noArrayIndexKey: cells follow column order
                  <td key={i} className={numeric[i] ? "num" : undefined}>
                    <Value value={v} />
                  </td>
                ))}
                {r.contributions.map((c, j) => (
                  <td key={aggregates[j]} className="num aggregate contribution">
                    {c.filteredOut ? (
                      <span className="filtered-out">{t("bị lọc bỏ", "filtered out")}</span>
                    ) : (
                      <Value value={c.value} />
                    )}
                  </td>
                ))}
              </tr>
            ),
          )}
        </tbody>
      </table>
    </div>
  );
}
