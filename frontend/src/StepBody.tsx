import { type CSSProperties, type ReactNode, useEffect, useState } from "react";
import { DataTable } from "./DataTable";
import { GroupOutline } from "./GroupOutline";
import { JoinInputs } from "./JoinInputs";
import { UnmatchedList } from "./UnmatchedList";
import { WindowView } from "./WindowView";
import type { RowStatus, Step } from "./api";
import { clauseOf, stepDetail, stepKeyword } from "./clause";
import { type Hover, emphasis } from "./matchColors";
import {
  cteResultStep,
  filtersRows,
  headerNotes,
  tailColumns,
  truthColumns,
  visibleRows,
} from "./stepView";

interface Props {
  steps: Step[];
  current: number;
  footer?: ReactNode;
  /** Move to another step (links from a CTE to the steps that build or read it). */
  onSelect?: (index: number) => void;
}

/** One step of the pipeline: its header, its table (or outline / window view), notes and
 *  rows without a match. */
export function StepBody({ steps, current, footer, onSelect }: Props) {
  const step = steps[current];
  const [hideRemoved, setHideRemoved] = useState(false);
  const [hover, setHover] = useState<Hover>(null);
  // A hovered row belongs to one step; forget it when the step changes.
  // biome-ignore lint/correctness/useExhaustiveDependencies: reset on step change only
  useEffect(() => setHover(null), [current, steps]);
  if (!step) return null;
  const clause = clauseOf(step.kind);
  const statuses = [...new Set(step.row_status)];
  const source = step.detail?.cte_source;
  const sourceStep = source ? cteResultStep(steps, source, current) : null;
  const result = step.detail?.cte_result;
  const statusText = (s: RowStatus) =>
    s === "added" && source ? `Rows of ${source}, the result of WITH ${source}` : STATUS_TEXT[s];

  return (
    <section
      className="result"
      style={{ "--clause": `var(${clause.colorVar})` } as CSSProperties}
      aria-label={`Step ${current + 1}: ${step.label}`}
    >
      <header className="result-head">
        <h2>
          <span className="result-keyword">{stepKeyword(step)}</span> {stepDetail(step)}
          {source && <span className="cte-tag">CTE</span>}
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
        {!["window", "group"].includes(step.kind) && (
          <ul className="legend">
            {statuses.map((s) => (
              <li key={s} className={`status-${s}`}>
                {statusText(s)}
              </li>
            ))}
          </ul>
        )}
      </header>
      {step.kind === "join" && steps[current - 1] && (
        <JoinInputs step={step} previous={steps[current - 1]} hover={hover} onHover={setHover} />
      )}
      {source && sourceStep !== null && (
        <p className="cte-banner">
          <code>{source}</code> is not a loaded table: its rows were made by the steps of WITH{" "}
          {source}.{" "}
          {onSelect && (
            <button type="button" className="link" onClick={() => onSelect(sourceStep)}>
              Go to step {sourceStep + 1}
            </button>
          )}
        </p>
      )}
      {result && (
        <p className="cte-banner">
          The {filtersRows(step) ? "kept rows" : "rows"} of this step are the table{" "}
          <code>{result.name}</code>
          {result.columns.length > 0 && <> ({result.columns.join(", ")})</>}: {result.rows}{" "}
          {result.rows === 1 ? "row" : "rows"}, {readersText(result.read_by, result.reads)}.
        </p>
      )}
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
      {[...(step.detail?.notes ?? []), ...(result?.notes ?? [])].map((note) => (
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

/** "read by totals and the main query (2 times)" / "not read by the rest of the query". */
function readersText(readBy: (string | null)[], reads: number): string {
  if (reads === 0) return "not read by the rest of the query";
  const names = readBy.map((r) => r ?? "the main query");
  const list = names.length > 1 ? `${names.slice(0, -1).join(", ")} and ${names.at(-1)}` : names[0];
  return `read by ${list}${reads > names.length ? ` (${reads} times)` : ""}`;
}

const STATUS_TEXT: Record<RowStatus, string> = {
  added: "Rows read from the table",
  kept: "Rows kept from the previous step",
  removed: "Rows removed at this step",
  matched: "Rows that found a match",
  null_extended: "Rows with no match, padded with NULL",
};
