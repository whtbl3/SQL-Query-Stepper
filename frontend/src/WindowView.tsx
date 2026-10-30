import { Fragment, useState } from "react";
import type { Cell, Step } from "./api";
import { splitQualified } from "./clause";
import { formatCell, isNumericColumn } from "./format";
import { frameState } from "./windowView";

function Value({ value }: { value: Cell }) {
  if (value === null) return <span className="null">NULL</span>;
  return <>{formatCell(value)}</>;
}

/** A window step: partitions with their rows in window order and the function's value.
 *  Pointing at a row shows its frame; clicking (or Enter) pins it so its calculation can be
 *  read below the table. Nothing is chosen until the user points at or clicks a row. */
export function WindowView({ step }: { step: Step }) {
  const d = step.detail ?? {};
  // Nothing is chosen until the user points at or clicks a row (spec 007, user review).
  const [pinned, setPinned] = useState<number | null>(null);
  const [hovered, setHovered] = useState<number | null>(null);
  const states = frameState(step, pinned, hovered);
  const chosen = hovered ?? pinned;
  const resultColumn = d.result_column ?? step.columns.length - 1;
  const numeric = step.columns.map((_, i) => isNumericColumn(step.rows, i));
  const partitions = d.partitions ?? [{ label: "all rows", rows: step.rows.map((_, i) => i) }];
  const width = step.columns.length + 1;

  return (
    <div className="window-view">
      <table className="data window-table">
        <thead>
          <tr>
            <th scope="col" className="rownum">
              #
            </th>
            {step.columns.map((c, i) => {
              const { prefix, name } = splitQualified(c, step.source_names);
              const classes = [numeric[i] ? "num" : "", i === resultColumn ? "result-col" : ""];
              return (
                <th
                  // Columns may repeat a name; position is the identity.
                  // biome-ignore lint/suspicious/noArrayIndexKey: see above
                  key={i}
                  scope="col"
                  className={classes.filter(Boolean).join(" ") || undefined}
                >
                  {prefix && <span className="alias">{prefix}</span>}
                  {name}
                </th>
              );
            })}
          </tr>
        </thead>
        <tbody>
          {partitions.map((p) => (
            <Fragment key={p.label}>
              <tr className="partition-head">
                <th scope="rowgroup" colSpan={width}>
                  {p.label}{" "}
                  <span className="group-size">
                    {p.rows.length} {p.rows.length === 1 ? "row" : "rows"}
                  </span>
                </th>
              </tr>
              {p.rows.map((r) => (
                <tr
                  key={r}
                  className={
                    [states[r], r === pinned ? "pinned" : ""].filter(Boolean).join(" ") || undefined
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
                  <td className="rownum">
                    {r + 1}
                    {d.ties?.[r] && <span className="tie">tie</span>}
                  </td>
                  {step.rows[r].map((cell, c) => (
                    <td
                      // biome-ignore lint/suspicious/noArrayIndexKey: cells follow column order
                      key={c}
                      className={
                        [numeric[c] ? "num" : "", c === resultColumn ? "result-col" : ""]
                          .filter(Boolean)
                          .join(" ") || undefined
                      }
                    >
                      <Value value={cell} />
                    </td>
                  ))}
                </tr>
              ))}
            </Fragment>
          ))}
        </tbody>
      </table>
      <div className="window-explain" aria-live="polite">
        {chosen !== null ? (
          <p>
            <strong>Row #{chosen + 1}</strong>
            {hovered === null ? " (pinned)" : ""}: {step.reasons[chosen]}
          </p>
        ) : (
          <p>Point at a row to see its frame and how its value was computed; click to pin it.</p>
        )}
        {d.frame_text && <p className="hint">Frame: {d.frame_text}</p>}
        {d.shared_with && d.shared_with.length > 0 && (
          <p className="hint">Same window as: {d.shared_with.join(", ")}</p>
        )}
      </div>
    </div>
  );
}
