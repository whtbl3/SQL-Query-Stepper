import { type CSSProperties, useRef, useState } from "react";
import { DataTable } from "./DataTable";
import { StepBody } from "./StepBody";
import { StepList } from "./StepList";
import type { Step } from "./api";
import { formatCell } from "./format";
import { perRowMarks } from "./stepView";
import { type Block, type Entry, answeredRows, closingText, rowResults } from "./timeline";

interface Props {
  steps: Step[];
  current: number;
  block: Block;
  /** The current entry of the play order (overview, a row's step, or its closing beat). */
  entry: Entry;
  onSelect: (index: number) => void;
  onChooseOuterRow: (subquery: string, row: number) => void;
}

/** A correlated subquery's block, split in two (spec 016): the outer rows on the left,
 *  with answers filling in as rows are run, and on the right the run for the marked row:
 *  its steps as a vertical list and the current step's table. */
export function CorrelatedView({
  steps,
  current,
  block,
  entry,
  onSelect,
  onChooseOuterRow,
}: Props) {
  const host = useRef<HTMLDivElement>(null);
  const [ratio, setRatio] = useState(0.4);
  const perRow = steps[block.start];
  const d = perRow.detail ?? {};
  const overview = entry.beat === "overview";
  const closing = entry.beat === "answer";
  const row = d.chosen ?? 0;
  const answered = answeredRows(entry, perRow.rows.length);
  const answerColumn = perRow.columns.length - 1;
  const results = rowResults(steps, block);
  const inner = Array.from({ length: block.end - block.start - 1 }, (_, k) => block.start + 1 + k);
  const outerValues = (d.outer_columns ?? [])
    .map((c) => `${c} = ${formatCell(perRow.rows[row]?.[perRow.columns.indexOf(c)] ?? null)}`)
    .join(", ");

  const setFrom = (clientX: number) => {
    const box = host.current?.getBoundingClientRect();
    if (box && box.width > 0) {
      setRatio(Math.min(Math.max((clientX - box.left) / box.width, 0.2), 0.8));
    }
  };

  return (
    <section
      ref={host}
      className="correlated"
      style={{ "--left": `${ratio}fr`, "--right": `${1 - ratio}fr` } as CSSProperties}
      aria-label={`${block.subquery}, once for each outer row`}
    >
      <div className="correlated-outer">
        <header className="correlated-head">
          <h2>Outer rows</h2>
          <p>
            {overview
              ? `${block.subquery} runs once for each of these ${perRow.rows.length} rows (${d.input_count ?? perRow.rows.length} different inputs).`
              : `${answered.filter(Boolean).length} of ${perRow.rows.length} rows run.`}{" "}
            Click a row to see its run.
          </p>
        </header>
        <div className="result-scroll">
          <DataTable
            columns={perRow.columns}
            rows={perRow.rows}
            markedColumns={perRowMarks(perRow)}
            selectedRow={overview ? null : row}
            selectedColumns={[...perRowMarks(perRow), answerColumn]}
            pendingCells={(r, c) => c === answerColumn && !answered[r]}
            checks={
              results
                ? [
                    {
                      header: "result",
                      values: results.values.map((v, r) => (answered[r] ? v : "pending")),
                    },
                  ]
                : []
            }
            reasons={results ? results.reasons.map((why, r) => (answered[r] ? why : null)) : []}
            onRowClick={(r) => onChooseOuterRow(block.subquery, r)}
          />
        </div>
      </div>
      <div
        className="correlated-divider"
        role="separator"
        aria-orientation="vertical"
        aria-label="Resize the two halves"
        aria-valuemin={20}
        aria-valuemax={80}
        aria-valuenow={Math.round(ratio * 100)}
        tabIndex={0}
        onPointerDown={(e) => e.currentTarget.setPointerCapture(e.pointerId)}
        onPointerMove={(e) => e.currentTarget.hasPointerCapture(e.pointerId) && setFrom(e.clientX)}
        onKeyDown={(e) => {
          if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
            e.preventDefault();
            e.stopPropagation();
            const step = e.key === "ArrowLeft" ? -0.05 : 0.05;
            setRatio((v) => Math.min(Math.max(v + step, 0.2), 0.8));
          }
        }}
      />
      <div className="correlated-run">
        <header className="correlated-head">
          <h2>
            {overview ? (
              block.subquery
            ) : (
              <>
                {block.subquery} for row <strong>{row + 1}</strong>
                {outerValues && <span className="correlated-input">: {outerValues}</span>}
              </>
            )}
          </h2>
        </header>
        <StepList
          steps={steps}
          indexes={inner}
          current={current}
          allDone={closing}
          noneDone={overview}
          onSelect={onSelect}
        />
        {closing && (
          <p className="cte-banner correlated-closing">
            {block.subquery} {closingText(perRow, row)}
            {results?.reasons[row] && <>: {results.reasons[row]}</>}
          </p>
        )}
        {overview ? (
          <p className="correlated-hint">
            Press play to run it row by row, or click a row on the left.
          </p>
        ) : (
          <StepBody steps={steps} current={current} onSelect={onSelect} />
        )}
      </div>
    </section>
  );
}
