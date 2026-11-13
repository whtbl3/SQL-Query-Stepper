import { type CSSProperties, type ReactNode, useEffect, useRef, useState } from "react";
import { ColumnDiagram } from "./ColumnDiagram";
import { DataTable } from "./DataTable";
import { GroupOutline } from "./GroupOutline";
import { IterationsView } from "./IterationsView";
import { JoinInputs } from "./JoinInputs";
import { StepDiagram } from "./StepDiagram";
import { TraceTrail } from "./TraceTrail";
import { UnmatchedList } from "./UnmatchedList";
import { WindowView } from "./WindowView";
import type { RowStatus, Step } from "./api";
import { clauseOf, stepDetail, stepKeyword } from "./clause";
import { columnDiagram, droppedColumns } from "./columnDiagram";
import { type Region, diagramFor, inVenn } from "./diagrams";
import { formatCell } from "./format";
import { ClauseIcon } from "./icons";
import { t } from "./lang";
import { type Hover, emphasis, traceHover } from "./matchColors";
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
import { readDiagrams, readDroppedColumns, writeDiagrams, writeDroppedColumns } from "./theme";
import { sameInputAs } from "./timeline";
import type { Trace, Node as TraceNode } from "./trace";

interface Props {
  steps: Step[];
  current: number;
  readOnly?: boolean;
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
  /** "closed": the step diagrams start hidden whatever was remembered (Home's preview);
   *  the reader can still open them, and that choice is not remembered either. */
  diagramsAt?: "remembered" | "closed";
}

/** One step of the pipeline: its header, its table (or outline / window view), notes and
 *  rows without a match. */
export function StepBody({
  steps,
  current,
  readOnly = false,
  footer,
  onSelect,
  onChooseOuterRow,
  onChooseRound,
  trace = null,
  onTrace,
  diagramsAt = "remembered",
}: Props) {
  const step = steps[current];
  const [hideRemoved, setHideRemoved] = useState(false);
  const [hover, setHover] = useState<Hover>(null);
  // Step diagrams (spec 024): shown unless hidden; a picked part filters the table.
  const [showDiagrams, setDiagramsOn] = useState(
    () => diagramsAt === "remembered" && readDiagrams(),
  );
  const diagramsOn = !readOnly && showDiagrams;
  const [picked, setPicked] = useState<{ key: string; region: Region } | null>(null);
  // SELECT (spec 041): output columns lit from the column diagram, and dropped columns shown.
  const [litCols, setLitCols] = useState<number[]>([]);
  const [showDropped, setShowDropped] = useState(readDroppedColumns);
  // biome-ignore lint/correctness/useExhaustiveDependencies: a new step starts unfiltered
  useEffect(() => {
    setPicked(null);
  }, [current, steps]);
  // Whether the step's table is wider than its box (spec 023).
  const scroller = useRef<HTMLDivElement>(null);
  const [wide, setWide] = useState(false);
  // biome-ignore lint/correctness/useExhaustiveDependencies: re-measure for a new step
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
  }, [current, steps]);
  // Which way the view slides in (spec 022): forward to a later step, back to an earlier.
  const last = useRef(current);
  const direction = useRef<"forward" | "back">("forward");
  if (last.current !== current) {
    direction.current = current > last.current ? "forward" : "back";
    last.current = current;
  }
  // A hovered row belongs to one step; forget it when the step changes.
  // biome-ignore lint/correctness/useExhaustiveDependencies: reset on step change only
  useEffect(() => {
    setHover(null);
  }, [current, steps]);
  // A traced row lights its pairs in the join's inputs as pointing at it would (spec 025);
  // pointing at another row still wins while the pointer is there.
  const shown = hover ?? traceHover(step, trace?.rows.get(current));
  if (!step) return null;
  const diagrams = [diagramFor(step), inVenn(step)].filter((d) => d !== null);
  const columns = columnDiagram(step);
  const hasDiagram = diagrams.length > 0 || columns !== null;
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
      ? t(
          `Các dòng của ${source}, kết quả của ${madeBy}`,
          `Rows of ${source}, the result of ${madeBy}`,
        )
      : step.kind === "setop"
        ? SET_OP_STATUS_TEXT()[s]
        : step.kind === "iterations"
          ? ITERATION_STATUS_TEXT()[s]
          : STATUS_TEXT()[s];

  return (
    <section
      key={current}
      className={`result enter-${direction.current}`}
      style={{ "--clause": `var(${clause.colorVar})` } as CSSProperties}
      aria-label={t(`Bước ${current + 1}: ${step.label}`, `Step ${current + 1}: ${step.label}`)}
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
        {!readOnly && filtersRows(step) && (
          <label className="switch">
            <input
              type="checkbox"
              checked={hideRemoved}
              onChange={(e) => setHideRemoved(e.target.checked)}
            />
            {t("Ẩn các dòng bị loại", "Hide removed rows")}
          </label>
        )}
        {!readOnly && columns?.inputs.some((c) => !c.kept) && (
          <label className="switch">
            <input
              type="checkbox"
              checked={showDropped}
              onChange={(e) => {
                writeDroppedColumns(e.target.checked);
                setShowDropped(e.target.checked);
              }}
            />
            {t("Hiện các cột bị bỏ", "Show dropped columns")}
          </label>
        )}
        {!readOnly && hasDiagram && (
          <button
            type="button"
            className={diagramsOn ? "diagram-toggle on" : "diagram-toggle"}
            aria-pressed={diagramsOn}
            onClick={() => {
              if (diagramsAt === "remembered") writeDiagrams(!diagramsOn);
              setDiagramsOn(!diagramsOn);
              setPicked(null);
            }}
          >
            {t("Sơ đồ", "Diagram")}
          </button>
        )}
        {step.kind === "group" && step.detail?.members?.length ? (
          <ul className="legend group-legend">
            <li>{t("Cùng nhóm: nhãn và dải tím", "Same group: the tag and the purple band")}</li>
          </ul>
        ) : null}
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
      {!readOnly && step.kind === "join" && steps[current - 1] && (
        <JoinInputs step={step} previous={steps[current - 1]} hover={shown} onHover={setHover} />
      )}
      {source && sourceStep !== null && (
        <p className="cte-banner">
          <code>{source}</code>{" "}
          {t(
            `lấy dữ liệu từ các bước của ${madeBy}.`,
            `gets its rows from the steps of ${madeBy}.`,
          )}{" "}
          {onSelect && (
            <button type="button" className="link" onClick={() => onSelect(sourceStep)}>
              {t(`Đến bước ${sourceStep + 1}`, `Go to step ${sourceStep + 1}`)}
            </button>
          )}
        </p>
      )}
      {result && <p className="cte-banner">{cteResultText(result)}</p>}
      {step.detail?.set_op && <SetOpBanner steps={steps} current={current} onSelect={onSelect} />}
      {step.kind === "per_row" && (
        <p className="cte-banner">
          {t("Các bước tiếp theo chạy", "The next steps run")} {step.detail?.subquery}{" "}
          {t("cho dòng", "for row")} <strong>{(step.detail?.chosen ?? 0) + 1}</strong> (
          {chosenValues(step)}).
          {sameInput !== null &&
            t(
              ` Cùng đầu vào với dòng ${sameInput + 1}, nên cùng kết quả.`,
              ` Same input as row ${sameInput + 1}, so the same answer.`,
            )}
          {onChooseOuterRow &&
            t(" Bấm dòng khác để theo dõi dòng đó.", " Click another row to follow it instead.")}
        </p>
      )}
      {diagramsOn && columns && (
        <ColumnDiagram key={`${current}-${step.sql}`} step={step} onLight={setLitCols} />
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
            ? t(
                `“${picked.region.label}”: các dòng này không có trong kết quả của bước này${step.kind === "join" ? " (xem phần Các dòng không có dòng khớp bên dưới)" : ""}.`,
                `“${picked.region.label}”: these rows are not in this step's result${step.kind === "join" ? " (see Rows without a match below)" : ""}.`,
              )
            : t(
                `Đang hiện ${picked.region.rows.length} ${step.kind === "group" ? "nhóm" : "dòng"} của “${picked.region.label}”.`,
                `Showing the ${picked.region.rows.length} ${step.kind === "group" ? "group" : picked.region.rows.length === 1 ? "row" : "rows"} of “${picked.region.label}”.`,
              )}{" "}
          <button type="button" className="link" onClick={() => setPicked(null)}>
            {t("Hiện tất cả", "Show all")}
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
        {step.kind === "iterations" && !readOnly ? (
          <IterationsView step={step} onChooseRound={onChooseRound} />
        ) : step.kind === "group" && !readOnly ? (
          <GroupOutline
            key={current}
            step={step}
            onlyGroup={only ? (only[0] ?? null) : null}
            traced={trace?.rows.get(current)}
          />
        ) : step.kind === "window" && !readOnly ? (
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
            {...(!readOnly ? joinColoring(step, shown, setHover) : {})}
            extraColumns={[
              ...tailColumns(step),
              ...(!readOnly && showDropped ? droppedColumns(step, previous ?? undefined) : []),
            ]}
            litColumns={columns && diagramsOn ? litCols : []}
            headerNotes={headerNotes(step)}
            markedColumns={step.kind === "per_row" ? perRowMarks(step) : step.detail?.sort_columns}
            selectedRow={step.kind === "per_row" ? (step.detail?.chosen ?? 0) : null}
            selectedColumns={
              step.kind === "per_row" ? [...perRowMarks(step), step.columns.length - 1] : []
            }
            bands={setOpBands(step)}
            moveFrom={step.kind === "order" ? step.detail?.previous_rows : undefined}
            traced={trace?.rows.get(current)}
            traceOrigin={trace?.origin.step === current ? trace.origin.row : null}
            onTrace={onTrace ? (r) => onTrace({ step: current, row: r }) : undefined}
            fill={!readOnly}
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
      {!readOnly && (
        <UnmatchedList rows={step.detail?.unmatched ?? []} sourceNames={step.source_names} />
      )}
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
      {out} {t("dòng", out === 1 ? "row" : "rows")}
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
    t(`${rows} dòng`, `${rows} ${rows === 1 ? "row" : "rows"}`),
    t(`${columns} cột`, `${columns} ${columns === 1 ? "column" : "columns"}`),
    removed > 0 ? t(`${removed} bị loại`, `${removed} removed`) : "",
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
const ITERATION_STATUS_TEXT = (): Record<RowStatus, string> => ({
  added: t("Các dòng phép đệ quy tìm được", "Rows the recursion found"),
  kept: t("Các dòng phép đệ quy tìm được", "Rows the recursion found"),
  removed: t("Các dòng bị bỏ vì đã tìm thấy trước đó", "Rows dropped as already found"),
  matched: t("Các dòng phép đệ quy tìm được", "Rows the recursion found"),
  null_extended: t("Các dòng phép đệ quy tìm được", "Rows the recursion found"),
});

// A combine step reads two sides: its rows are not "from the previous step".
const SET_OP_STATUS_TEXT = (): Record<RowStatus, string> => ({
  added: t("Các dòng của hai vế", "Rows of both sides"),
  kept: t("Các dòng trong kết quả", "Rows in the result"),
  removed: t("Các dòng bị bỏ khỏi kết quả", "Rows left out of the result"),
  matched: t("Các dòng trong kết quả", "Rows in the result"),
  null_extended: t("Các dòng trong kết quả", "Rows in the result"),
});

const STATUS_TEXT = (): Record<RowStatus, string> => ({
  added: t("Các dòng đọc từ bảng", "Rows read from the table"),
  kept: t("Các dòng giữ lại từ bước trước", "Rows kept from the previous step"),
  removed: t("Các dòng bị loại ở bước này", "Rows removed at this step"),
  matched: t("Các dòng tìm thấy dòng khớp", "Rows that found a match"),
  null_extended: t(
    "Các dòng không có dòng khớp, được điền NULL",
    "Rows with no match, padded with NULL",
  ),
});
