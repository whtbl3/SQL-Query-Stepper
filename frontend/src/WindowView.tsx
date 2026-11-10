import { useState } from "react";
import { UsesLine } from "./UsesLine";
import type { Cell, Step } from "./api";
import { splitQualified } from "./clause";
import { formatCell, isNumericColumn } from "./format";
import { t } from "./lang";
import { aggregateSymbol } from "./stepSummary";
import { frameState, partitionBands, windowSummary } from "./windowView";

function Value({ value }: { value: Cell }) {
  if (value === null) return <span className="null">NULL</span>;
  return <>{formatCell(value)}</>;
}

/** A window step. Every row of the step before stays (no grouping): rows are only ordered by
 *  partition and window order, and each function over this window adds a column. A band at
 *  the left marks the partitions. Pointing at a row shows its frame; clicking (or Enter) pins
 *  it so its calculations can be read below. Nothing is chosen until the user does so. */
export function WindowView({
  step,
  traced,
  onlyRows = null,
}: {
  step: Step;
  /** Show only these rows (a partition picked in the step's diagram, spec 024). */
  onlyRows?: number[] | null;
  /** Rows related to the traced row (spec 025). */
  traced?: Set<number>;
}) {
  const d = step.detail ?? {};
  const [pinned, setPinned] = useState<number | null>(null);
  const [hovered, setHovered] = useState<number | null>(null);
  const states = frameState(step, pinned, hovered);
  const bands = partitionBands(step);
  const chosen = hovered ?? pinned;
  const added = new Set(d.result_columns ?? []);
  const keys = new Set(d.partition_columns ?? []);
  const firstAdded = Math.min(...(d.result_columns ?? [step.columns.length]));
  const numeric = step.columns.map((_, i) => isNumericColumn(step.rows, i));
  const partitionOf = (r: number) => d.partitions?.find((p) => p.rows.includes(r))?.label ?? "";

  const columnClass = (i: number) =>
    [
      numeric[i] ? "num" : "",
      added.has(i) ? "added" : "",
      i === firstAdded ? "added-first" : "",
      keys.has(i) ? "partition-key" : "",
    ]
      .filter(Boolean)
      .join(" ") || undefined;

  return (
    <div className="window-view">
      <p className="window-summary">{windowSummary(step)}</p>
      <table className="data window-table">
        <thead>
          <tr>
            <th scope="col" className="band">
              <span className="visually-hidden">{t("phân vùng", "partition")}</span>
            </th>
            <th scope="col" className="rownum">
              #
            </th>
            {step.columns.map((c, i) => {
              const { prefix, name } = splitQualified(c, step.source_names);
              return (
                <th
                  // Columns may repeat a name; position is the identity.
                  // biome-ignore lint/suspicious/noArrayIndexKey: see above
                  key={i}
                  scope="col"
                  className={columnClass(i)}
                >
                  {prefix && <span className="alias">{prefix}</span>}
                  {added.has(i) && aggregateSymbol(name) && (
                    <span className="agg-symbol" aria-hidden="true">
                      {aggregateSymbol(name)}
                    </span>
                  )}
                  {name}
                  {added.has(i) && <span className="new-tag">{t("mới", "new")}</span>}
                  {added.has(i) && <UsesLine uses={d.uses?.[i - firstAdded]} />}
                </th>
              );
            })}
          </tr>
        </thead>
        <tbody>
          {step.rows.map((row, r) =>
            onlyRows !== null && !onlyRows.includes(r) ? null : (
              <tr
                // Rows have no stable id; the index is stable per step.
                // biome-ignore lint/suspicious/noArrayIndexKey: see above
                key={r}
                className={
                  [
                    states[r],
                    r === pinned ? "pinned" : "",
                    traced?.has(r) ? "traced" : "",
                    bands[r].first && r > 0 ? "partition-start" : "",
                  ]
                    .filter(Boolean)
                    .join(" ") || undefined
                }
                tabIndex={0}
                aria-selected={r === pinned}
                onMouseEnter={() => setHovered(r)}
                onMouseLeave={() => setHovered(null)}
                onFocus={() => setHovered(r)}
                onBlur={() => setHovered(null)}
                onClick={() => setPinned(r)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" || e.key === " ") {
                    e.preventDefault();
                    setPinned(r);
                  }
                }}
              >
                <td className={`band band-${bands[r].band}`} title={partitionOf(r)}>
                  {bands[r].first ? partitionOf(r).replace(/^.* = /, "") : ""}
                </td>
                <td className="rownum">
                  {traced?.has(r) ? <span className="trace-chip">{r + 1}</span> : r + 1}
                  {d.ties?.[r] && <span className="tie">{t("bằng nhau", "tie")}</span>}
                </td>
                {row.map((cell, c) => (
                  // biome-ignore lint/suspicious/noArrayIndexKey: cells follow column order
                  <td key={c} className={columnClass(c)}>
                    <Value value={cell} />
                  </td>
                ))}
              </tr>
            ),
          )}
        </tbody>
      </table>
      <div className="window-explain" aria-live="polite">
        {chosen !== null ? (
          <>
            <p>
              <strong>Row #{chosen + 1}</strong>
              {hovered === null ? " (pinned)" : ""}
            </p>
            <ul>
              {(d.explanations?.[chosen] ?? [step.reasons[chosen] ?? ""]).map((line) => (
                <li key={line}>{line}</li>
              ))}
            </ul>
          </>
        ) : (
          <p>
            {t(
              "Trỏ vào một dòng để xem frame của nó và cách tính các giá trị; bấm để ghim.",
              "Point at a row to see its frame and how its values were computed; click to pin it.",
            )}
          </p>
        )}
        {d.frame_text && <p className="hint">Frame: {d.frame_text}</p>}
      </div>
    </div>
  );
}
