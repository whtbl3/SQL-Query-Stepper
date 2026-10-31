import { type CSSProperties, type ReactNode, useEffect, useRef, useState } from "react";
import { DataTable } from "./DataTable";
import { GroupOutline } from "./GroupOutline";
import { IterationsView } from "./IterationsView";
import { JoinInputs } from "./JoinInputs";
import { PredictCard, PredictVerdict } from "./Predict";
import { StepDiagram } from "./StepDiagram";
import { TraceTrail } from "./TraceTrail";
import { UnmatchedList } from "./UnmatchedList";
import { WindowView } from "./WindowView";
import type { RowStatus, Step } from "./api";
import { clauseOf, stepDetail, stepKeyword } from "./clause";
import { type Region, diagramFor, inVenn } from "./diagrams";
import { formatCell } from "./format";
import { ClauseIcon } from "./icons";
import { type Hover, emphasis, traceHover } from "./matchColors";
import type { Answer, Question, Verdict } from "./predict";
import { previousInScope, rowsInOut, stepSummary } from "./stepSummary";
import {
  cteResultStep,
  cteResultText,
  filtersRows,
  headerNotes,
  perRowMarks,
  setOpBands,
  setOpRanges,
  tailColumns,
  truthColumns,
  visibleRows,
} from "./stepView";
import { readDiagrams, writeDiagrams } from "./theme";
import { sameInputAs } from "./timeline";
import type { Trace, Node as TraceNode } from "./trace";

interface Props {
  steps: Step[];
  current: number;
  footer?: ReactNode;
  /** Move to another step (links from a CTE to the steps that build or read it). */
  onSelect?: (index: number) => void;
  /** Correlated subqueries: show the steps of `subquery` for outer row `row`. */
  onChooseOuterRow?: (subquery: string, row: number) => void;
  /** Recursive CTEs: show the recursive part's steps for round `round` of `cte`. */
  onChooseRound?: (cte: string, round: number) => void;
  /** Following one row (spec 025): the trace, and how to start or clear one. */
  trace?: Trace | null;
  onTrace?: (node: TraceNode | null) => void;
  /** Predict mode (spec 027): the step's question, the verdict once answered. */
  predict?: { question: Question; verdict: Verdict | null; onAnswer: (a: Answer) => void } | null;
}

/** One step of the pipeline: its header, its table (or outline / window view), notes and
 *  rows without a match. */
export function StepBody({
  steps,
  current,
  footer,
  onSelect,
  onChooseOuterRow,
  onChooseRound,
  trace = null,
  onTrace,
  predict = null,
}: Props) {
  const step = steps[current];
  const [hideRemoved, setHideRemoved] = useState(false);
  const [hover, setHover] = useState<Hover>(null);
  // Step diagrams (spec 024): shown unless hidden; a picked part filters the table.
  const [diagramsOn, setDiagramsOn] = useState(readDiagrams);
  const [picked, setPicked] = useState<{ key: string; region: Region } | null>(null);
  // biome-ignore lint/correctness/useExhaustiveDependencies: a new step starts unfiltered
  useEffect(() => setPicked(null), [current, steps]);
  // Predict mode (spec 027): the step's table is not there until the question is answered.
  const asking = predict !== null && !predict.verdict;
  // Whether the step's table is wider than its box (spec 023).
  const scroller = useRef<HTMLDivElement>(null);
  const [wide, setWide] = useState(false);
  // biome-ignore lint/correctness/useExhaustiveDependencies: re-measure for a new step, or once revealed
  useEffect(() => {
    const box = scroller.current;
    if (!box) return;
    const measure = () => {
      const table = box.firstElementChild as HTMLElement | null;
      setWide(table !== null && table.scrollWidth > box.clientWidth + 1);
      // The empty grid below a short table (spec 023) starts right under its last row and
      // repeats its row height.
      const row = table?.querySelector("tbody tr") as HTMLElement | null;
      if (table && row) {
        box.style.setProperty("--grid-top", `${table.offsetHeight}px`);
        box.style.setProperty("--row-h", `${row.offsetHeight}px`);
      }
    };
    measure();
    // The table settles after fonts and the entrance motion: watch it as well as its box.
    const observer = new ResizeObserver(measure);
    observer.observe(box);
    if (box.firstElementChild) observer.observe(box.firstElementChild);
    return () => observer.disconnect();
  }, [current, steps, asking]);
  // Which way the view slides in (spec 022): forward to a later step, back to an earlier.
  const last = useRef(current);
  const direction = useRef<"forward" | "back">("forward");
  if (last.current !== current) {
    direction.current = current > last.current ? "forward" : "back";
    last.current = current;
  }
  // A hovered row belongs to one step; forget it when the step changes.
  // biome-ignore lint/correctness/useExhaustiveDependencies: reset on step change only
  useEffect(() => setHover(null), [current, steps]);
  // A traced row lights its pairs in the join's inputs as pointing at it would (spec 025);
  // pointing at another row still wins while the pointer is there.
  const shown = hover ?? traceHover(step, trace?.rows.get(current));
  if (!step) return null;
  const diagrams = [diagramFor(step), inVenn(step)].filter((d) => d !== null);
  const only = picked?.region.rows ?? null;
  const clause = clauseOf(step.kind);
  const previous = previousInScope(steps, current);
  const summary = stepSummary(step, previous);
  const sameInput = step.kind === "per_row" ? sameInputAs(step, step.detail?.chosen ?? 0) : null;
  const statuses = [...new Set(step.row_status)];
  const source = step.detail?.cte_source;
  const sourceStep = source ? cteResultStep(steps, source, current) : null;
  const result = step.detail?.cte_result;
  const sourceKind = sourceStep !== null ? steps[sourceStep].detail?.cte_result?.kind : undefined;
  const madeBy = sourceKind === "from" ? "its subquery" : `WITH ${source}`;
  const statusText = (s: RowStatus) =>
    s === "added" && source
      ? `Rows of ${source}, the result of ${madeBy}`
      : step.kind === "setop"
        ? SET_OP_STATUS_TEXT[s]
        : step.kind === "iterations"
          ? ITERATION_STATUS_TEXT[s]
          : STATUS_TEXT[s];

  // Predict mode: until answered, only the step's clause and its question; nothing that
  // gives the answer away (counts, statuses, diagrams).
  if (predict && !predict.verdict) {
    return (
      <section
        key={current}
        className={`result enter-${direction.current}`}
        style={{ "--clause": `var(${clause.colorVar})` } as CSSProperties}
        aria-label={`Step ${current + 1}: ${step.label}, predict`}
      >
        <header className="result-head">
          <h2>
            <span className="result-badge">
              <ClauseIcon kind={step.kind} label={step.label} />
              {stepKeyword(step)}
            </span>{" "}
            {stepDetail(step)}
          </h2>
          {step.sql && <code>{step.sql}</code>}
        </header>
        <PredictCard
          key={current}
          steps={steps}
          current={current}
          question={predict.question}
          onAnswer={predict.onAnswer}
        />
        {footer}
      </section>
    );
  }

  return (
    <section
      key={current}
      className={`result enter-${direction.current}`}
      style={{ "--clause": `var(${clause.colorVar})` } as CSSProperties}
      aria-label={`Step ${current + 1}: ${step.label}`}
    >
      <header className="result-head">
        <h2>
          <span className="result-badge">
            <ClauseIcon kind={step.kind} label={step.label} />
            {stepKeyword(step)}
          </span>{" "}
          {stepDetail(step)}
          {source && <span className="cte-tag">{sourceKind === "from" ? "subquery" : "CTE"}</span>}
        </h2>
        <p className="result-summary">
          <RowsChip step={step} previous={previous} />
          {summary}
        </p>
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
        {diagrams.length > 0 && (
          <button
            type="button"
            className={diagramsOn ? "diagram-toggle on" : "diagram-toggle"}
            aria-pressed={diagramsOn}
            onClick={() => {
              writeDiagrams(!diagramsOn);
              setDiagramsOn(!diagramsOn);
              setPicked(null);
            }}
          >
            Diagram
          </button>
        )}
        {!["window", "group", "per_row"].includes(step.kind) && (
          <ul className="legend">
            {statuses.map((s) => (
              <li key={s} className={`status-${s}`}>
                {statusText(s)}
              </li>
            ))}
          </ul>
        )}
      </header>
      {predict?.verdict && <PredictVerdict verdict={predict.verdict} />}
      {step.kind === "join" && steps[current - 1] && (
        <JoinInputs step={step} previous={steps[current - 1]} hover={shown} onHover={setHover} />
      )}
      {source && sourceStep !== null && (
        <p className="cte-banner">
          <code>{source}</code> is not a loaded table: its rows were made by the steps of {madeBy}.{" "}
          {onSelect && (
            <button type="button" className="link" onClick={() => onSelect(sourceStep)}>
              Go to step {sourceStep + 1}
            </button>
          )}
        </p>
      )}
      {result && <p className="cte-banner">{cteResultText(result)}</p>}
      {step.detail?.set_op && <SetOpBanner steps={steps} current={current} onSelect={onSelect} />}
      {step.kind === "per_row" && (
        <p className="cte-banner">
          The next steps run {step.detail?.subquery} for row{" "}
          <strong>{(step.detail?.chosen ?? 0) + 1}</strong> ({chosenValues(step)}).
          {sameInput !== null && ` Same input as row ${sameInput + 1}, so the same answer.`}
          {onChooseOuterRow && " Click another row to follow it instead."}
        </p>
      )}
      {diagramsOn && diagrams.length > 0 && (
        <div className="diagrams">
          {diagrams.map((d, k) => (
            <StepDiagram
              // Two diagrams at most (a sieve and an IN Venn), in a fixed order.
              // biome-ignore lint/suspicious/noArrayIndexKey: see above
              key={k}
              diagram={d}
              selected={picked?.key.startsWith(`${k}:`) ? picked.region.id : null}
              onSelect={(region) => setPicked(region ? { key: `${k}:${region.id}`, region } : null)}
              frames={step.detail?.frames}
            />
          ))}
        </div>
      )}
      {picked && (
        <p className="filter-bar">
          {picked.region.rows.length === 0
            ? `“${picked.region.label}”: these rows are not in this step's result${step.kind === "join" ? " (see Rows without a match below)" : ""}.`
            : `Showing the ${picked.region.rows.length} ${step.kind === "group" ? "group" : picked.region.rows.length === 1 ? "row" : "rows"} of “${picked.region.label}”.`}{" "}
          <button type="button" className="link" onClick={() => setPicked(null)}>
            Show all
          </button>
        </p>
      )}
      {trace && (
        <TraceTrail
          steps={steps}
          trace={trace}
          current={current}
          onSelect={onSelect}
          onClear={() => onTrace?.(null)}
        />
      )}
      <p className="grid-bar">{gridText(step)}</p>
      {/* Rows move one by one only in small tables, so motion never costs a large one.
          A table wider than its box scrolls inside it; otherwise the pane scrolls and the
          header stays in view (spec 023). */}
      <div
        ref={scroller}
        className={[
          "result-scroll",
          step.rows.length <= 200 ? "animate-rows" : "",
          wide ? "wide" : "",
          // Plain step tables continue as an empty grid down to the bottom of the pane.
          isGrid(step) ? "fill-grid" : "",
        ]
          .filter(Boolean)
          .join(" ")}
      >
        {step.kind === "iterations" ? (
          <IterationsView step={step} onChooseRound={onChooseRound} />
        ) : step.kind === "group" ? (
          <GroupOutline
            key={current}
            step={step}
            onlyGroup={only ? (only[0] ?? null) : null}
            traced={trace?.rows.get(current)}
          />
        ) : step.kind === "window" ? (
          <WindowView key={current} step={step} onlyRows={only} traced={trace?.rows.get(current)} />
        ) : (
          <DataTable
            columns={step.columns}
            rows={step.rows}
            rowStatus={step.kind === "per_row" ? undefined : step.row_status}
            sourceNames={step.source_names}
            sources={step.sources}
            reasons={step.reasons}
            checks={truthColumns(step)}
            rowIndexes={visibleRows(step, hideRemoved && filtersRows(step)).filter(
              (r) => only === null || only.includes(r),
            )}
            {...joinColoring(step, shown, setHover)}
            extraColumns={tailColumns(step)}
            headerNotes={headerNotes(step)}
            markedColumns={step.kind === "per_row" ? perRowMarks(step) : step.detail?.sort_columns}
            selectedRow={step.kind === "per_row" ? (step.detail?.chosen ?? 0) : null}
            selectedColumns={
              step.kind === "per_row" ? [...perRowMarks(step), step.columns.length - 1] : []
            }
            bands={setOpBands(step)}
            moveFrom={step.kind === "order" ? step.detail?.previous_rows : undefined}
            traced={trace?.rows.get(current)}
            wrongRows={predict?.verdict?.wrong}
            traceOrigin={trace?.origin.step === current ? trace.origin.row : null}
            onTrace={onTrace ? (r) => onTrace({ step: current, row: r }) : undefined}
            fill
            onRowClick={
              step.kind === "per_row" && onChooseOuterRow
                ? (r) => onChooseOuterRow(step.detail?.subquery ?? "", r)
                : step.kind === "iterations" && onChooseRound
                  ? (r) => {
                      const round = step.detail?.round_of_row?.[r] ?? 0;
                      // Round 0 is the starting part: it has no recursive run of its own.
                      if (round >= 1) onChooseRound(step.detail?.cte ?? "", round);
                    }
                  : undefined
            }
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

/** "6 → 3 rows (−3)": rows the step reads and passes on. */
function RowsChip({ step, previous }: { step: Step; previous: Step | undefined }) {
  const { in: before, out } = rowsInOut(step, previous);
  const change = before === null ? 0 : out - before;
  return (
    <span className="result-rows">
      {before !== null && <>{before} → </>}
      {out} {out === 1 ? "row" : "rows"}
      {change !== 0 && (
        <span className={change < 0 ? "fewer" : "more"}>
          {" "}
          ({change > 0 ? `+${change}` : `−${-change}`})
        </span>
      )}
    </span>
  );
}

/** Steps shown as a plain table (not the group, window or iterations views). */
function isGrid(step: Step): boolean {
  return !["group", "window", "iterations"].includes(step.kind);
}

/** "11 rows · 4 columns · 3 removed": the size of the step's table (spec 023). */
function gridText(step: Step): string {
  const removed = step.row_status.filter((s) => s === "removed").length;
  const rows = step.rows.length;
  const columns = step.columns.length;
  return [
    `${rows} ${rows === 1 ? "row" : "rows"}`,
    `${columns} ${columns === 1 ? "column" : "columns"}`,
    removed > 0 ? `${removed} removed` : "",
  ]
    .filter(Boolean)
    .join(" · ");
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

/** A set operation step: which rows come from which side, with links to the steps that
 *  made each side's rows. */
function SetOpBanner({ steps, current, onSelect }: Omit<Props, "footer" | "onChooseOuterRow">) {
  const step = steps[current];
  const ranges = setOpRanges(step);
  return (
    <p className="cte-banner">
      {step.label} combines{" "}
      {ranges.map((r, i) => {
        const target = cteResultStep(steps, r.name, current);
        return (
          <span key={r.name}>
            {i > 0 && " with "}
            <strong>{r.name}</strong> ({r.to < r.from ? "no rows" : `rows ${r.from}–${r.to}`}
            {target !== null && onSelect && (
              <>
                ,{" "}
                <button type="button" className="link" onClick={() => onSelect(target)}>
                  step {target + 1}
                </button>
              </>
            )}
            )
          </span>
        );
      })}
      . Columns are matched by position.
    </p>
  );
}

/** "customer_id = 102": the outer values of the chosen row of a per_row step. */
function chosenValues(step: Step): string {
  const row = step.rows[step.detail?.chosen ?? 0] ?? [];
  return (step.detail?.outer_columns ?? [])
    .map((c) => `${c} = ${formatCell(row[step.columns.indexOf(c)] ?? null)}`)
    .join(", ");
}

// The rows every round produced: kept ones are the CTE's table.
const ITERATION_STATUS_TEXT: Record<RowStatus, string> = {
  added: "Rows the recursion found",
  kept: "Rows the recursion found",
  removed: "Rows dropped as already found",
  matched: "Rows the recursion found",
  null_extended: "Rows the recursion found",
};

// A combine step reads two sides: its rows are not "from the previous step".
const SET_OP_STATUS_TEXT: Record<RowStatus, string> = {
  added: "Rows of both sides",
  kept: "Rows in the result",
  removed: "Rows left out of the result",
  matched: "Rows in the result",
  null_extended: "Rows in the result",
};

const STATUS_TEXT: Record<RowStatus, string> = {
  added: "Rows read from the table",
  kept: "Rows kept from the previous step",
  removed: "Rows removed at this step",
  matched: "Rows that found a match",
  null_extended: "Rows with no match, padded with NULL",
};
