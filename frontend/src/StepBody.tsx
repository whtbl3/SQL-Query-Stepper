import { type CSSProperties, type ReactNode, useEffect, useState } from "react";
import { CteView } from "./CteView";
import { DataTable } from "./DataTable";
import { GroupOutline } from "./GroupOutline";
import { JoinInputs } from "./JoinInputs";
import { UnmatchedList } from "./UnmatchedList";
import { WindowView } from "./WindowView";
import type { RowStatus, Step } from "./api";
import { clauseOf, stepDetail, stepKeyword } from "./clause";
import { type Hover, emphasis } from "./matchColors";
import { filtersRows, headerNotes, tailColumns, truthColumns, visibleRows } from "./stepView";

interface Props {
  steps: Step[];
  current: number;
  footer?: ReactNode;
}

/** One step of a pipeline: its header, its table (or outline / window view / CTE view),
 *  notes and rows without a match. Used for the main query and inside CTE steps. */
export function StepBody({ steps, current, footer }: Props) {
  const step = steps[current];
  const [hideRemoved, setHideRemoved] = useState(false);
  const [hover, setHover] = useState<Hover>(null);
  // A hovered row belongs to one step; forget it when the step changes.
  // biome-ignore lint/correctness/useExhaustiveDependencies: reset on step change only
  useEffect(() => setHover(null), [current, steps]);
  if (!step) return null;
  const clause = clauseOf(step.kind);
  const statuses = [...new Set(step.row_status)];

  return (
    <section
      className="result"
      style={{ "--clause": `var(${clause.colorVar})` } as CSSProperties}
      aria-label={`Step ${current + 1}: ${step.label}`}
    >
      <header className="result-head">
        <h2>
          <span className="result-keyword">{stepKeyword(step)}</span> {stepDetail(step)}
        </h2>
        {step.sql && <code>{step.sql}</code>}
        {filtersRows(step) && (
          <label className="switch">
            <input
              type="checkbox"
              checked={hideRemoved}
              onChange={(e) => setHideRemoved(e.target.checked)}
            />
            Hide removed rows
          </label>
        )}
        {!["window", "group", "cte"].includes(step.kind) && (
          <ul className="legend">
            {statuses.map((s) => (
              <li key={s} className={`status-${s}`}>
                {STATUS_TEXT[s]}
              </li>
            ))}
          </ul>
        )}
      </header>
      {step.kind === "join" && steps[current - 1] && (
        <JoinInputs step={step} previous={steps[current - 1]} hover={hover} onHover={setHover} />
      )}
      {step.kind === "cte" ? (
        <CteView key={current} step={step} />
      ) : (
        <div className="result-scroll">
          {step.kind === "group" ? (
            <GroupOutline key={current} step={step} />
          ) : step.kind === "window" ? (
            <WindowView key={current} step={step} />
          ) : (
            <DataTable
              columns={step.columns}
              rows={step.rows}
              rowStatus={step.row_status}
              sourceNames={step.source_names}
              sources={step.sources}
              reasons={step.reasons}
              checks={truthColumns(step)}
              rowIndexes={visibleRows(step, hideRemoved && filtersRows(step))}
              {...joinColoring(step, hover, setHover)}
              extraColumns={tailColumns(step)}
              headerNotes={headerNotes(step)}
              markedColumns={step.detail?.sort_columns}
            />
          )}
        </div>
      )}
      {step.detail?.notes?.map((note) => (
        <p key={note} className="result-note">
          Note: {note}
        </p>
      ))}
      <UnmatchedList rows={step.detail?.unmatched ?? []} sourceNames={step.source_names} />
      {footer}
    </section>
  );
}

/** Join steps: result rows light up with the pointed-at row's pairs, and can be pointed at. */
function joinColoring(step: Step, hover: Hover, setHover: (hover: Hover) => void) {
  const match = step.detail?.match;
  if (step.kind !== "join" || !match || step.detail?.colorable === false) return {};
  const emph = emphasis(hover, step.sources);
  return {
    rowGroups: match.result,
    emphasized: emph.active ? (r: number) => emph.result(step.sources[r] ?? []) : null,
    keyColumns: step.detail?.key_columns,
    onRowHover: (r: number | null) =>
      setHover(r === null ? null : { side: "result", rids: step.sources[r] ?? [] }),
  };
}

const STATUS_TEXT: Record<RowStatus, string> = {
  added: "Rows read from the table",
  kept: "Rows kept from the previous step",
  removed: "Rows removed at this step",
  matched: "Rows that found a match",
  null_extended: "Rows with no match, padded with NULL",
};
