import { type CSSProperties, useLayoutEffect, useRef, useState } from "react";
import type { Cell, RowStatus } from "./api";
import { sourceLabel, splitQualified } from "./clause";
import { type ColumnKind, columnKind, formatCell, isNumericColumn } from "./format";
import { t } from "./lang";
import { matchColor } from "./matchColors";
import { motionOn } from "./theme";

interface Props {
  columns: string[];
  rows: Cell[][];
  types?: string[];
  rowStatus?: RowStatus[];
  /** Join queries: source aliases, and per row its source row numbers ("from" column). */
  sourceNames?: string[];
  sources?: (number | null)[][];
  /** Per row, why it is in this step ("why" column, shown when any row has one). */
  reasons?: (string | null)[];
  /** TRUE/FALSE/NULL columns (WHERE parts and result), shown before "why". */
  checks?: TruthColumn[];
  /** Rows to show, by index; row numbers stay those of the full step. */
  rowIndexes?: number[];
  /** Join steps: each row's match group, which gives a lit-up row its colour. */
  rowGroups?: (number | null)[];
  /** While a row is pointed at: which rows light up (it and its pairs); the rest dim. */
  emphasized?: ((r: number) => boolean) | null;
  /** Columns the join compares; their cells stand out in lit-up rows. */
  keyColumns?: string[];
  /** Called with the row index when a row is pointed at or focused, null when left. */
  onRowHover?: (r: number | null) => void;
  /** Extra columns after the data (e.g. "from #k", "was #k · tie"). */
  extraColumns?: { header: string; values: Cell[]; dropped?: boolean }[];
  /** SELECT (spec 041): data columns lit from the column diagram. */
  litColumns?: number[];
  /** Small text under a column's header (e.g. "← price * 2"). */
  headerNotes?: (string | null)[];
  /** Columns marked in the header as sort keys. */
  markedColumns?: number[];
  /** Rows can be chosen (correlated subqueries: the outer row whose steps are shown). */
  onRowClick?: (r: number) => void;
  selectedRow?: number | null;
  /** Cells of the selected row to stress (a subquery's outer inputs and its answer). */
  selectedColumns?: number[];
  /** Step tables (spec 023): columns share the whole width, like a workbench's grid, and
   *  can be resized by dragging a header's right edge. */
  fill?: boolean;
  /** Following a row (spec 025): the rows related to it, the traced row itself, and how
   *  to start tracing a row (its number becomes a button). */
  traced?: Set<number>;
  traceOrigin?: number | null;
  onTrace?: (r: number) => void;
  /** ORDER BY (spec 022): each row's position in the step before; rows move from there. */
  moveFrom?: (number | null)[];
  /** Set operations: per row, the side it comes from, drawn as a band at the left. */
  bands?: { label: string; band: number; first: boolean }[];
}

/** A column of condition results; "unknown" means "not TRUE" when FALSE/NULL is unknown. */
export interface TruthColumn {
  header: string;
  values: (boolean | null | "unknown")[];
}

function Truth({ value }: { value: boolean | null | "unknown" }) {
  if (value === "unknown")
    return <span className="truth truth-unknown">{t("không TRUE", "not TRUE")}</span>;
  const text = value === null ? "NULL" : value ? "TRUE" : "FALSE";
  return <span className={`truth truth-${text.toLowerCase()}`}>{text}</span>;
}

const KIND_TITLE: Record<ColumnKind, string> = {
  number: "number",
  text: "text",
  date: "date",
  time: "date and time",
  bool: "true / false",
  list: "list",
};

/** A column's kind as a small icon before its name (spec 023). */
function KindIcon({ kind }: { kind: ColumnKind }) {
  // Letters where they read well; drawn icons for a date (calendar), a timestamp (clock)
  // and true / false ("1|0").
  const glyph =
    kind === "date" ? (
      <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
        <path
          d="M2.5 4h11v9.5h-11z M2.5 7h11 M5.5 2.5v3 M10.5 2.5v3"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    ) : kind === "time" ? (
      <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
        <circle cx="8" cy="8" r="5.6" fill="none" stroke="currentColor" strokeWidth="1.5" />
        <path
          d="M8 5v3.2l2.2 1.4"
          fill="none"
          stroke="currentColor"
          strokeWidth="1.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    ) : (
      { number: "#", text: "A", bool: "1|0", list: "[]" }[kind]
    );
  return (
    <span className={`col-kind kind-${kind}`} title={KIND_TITLE[kind]} aria-hidden="true">
      {glyph}
    </span>
  );
}

function CellView({ value }: { value: Cell }) {
  if (value === null) return <span className="null">NULL</span>;
  return <>{formatCell(value)}</>;
}

export function DataTable({
  columns,
  rows,
  types,
  rowStatus,
  sourceNames = [],
  sources,
  reasons,
  checks = [],
  rowIndexes,
  rowGroups,
  emphasized = null,
  keyColumns = [],
  onRowHover,
  extraColumns = [],
  headerNotes,
  markedColumns = [],
  onRowClick,
  selectedRow = null,
  selectedColumns = [],
  litColumns = [],
  bands,
  moveFrom,
  fill = false,
  traced,
  traceOrigin = null,
  onTrace,
}: Props) {
  const body = useRef<HTMLTableSectionElement>(null);
  // Column widths set by dragging a header's right edge (step tables); a double click on
  // the edge gives the column its natural width back.
  const [widths, setWidths] = useState<Record<number, number>>({});
  const drag = useRef<{ column: number; x: number; width: number } | null>(null);
  const sized = (i: number): CSSProperties | undefined =>
    widths[i] ? { width: widths[i], minWidth: widths[i], maxWidth: widths[i] } : undefined;
  // Sorted rows move from their old place to their new one: small tables only, and not
  // when the system asks for reduced motion (transform only, so no layout work).
  useLayoutEffect(() => {
    const tbody = body.current;
    if (!moveFrom || !tbody || rows.length > 100) return;
    if (!motionOn()) return;
    if (
      tbody.closest(".learning-workspace") &&
      matchMedia("(prefers-reduced-motion: reduce)").matches
    )
      return;
    const trs = Array.from(tbody.rows);
    const height = trs[0]?.getBoundingClientRect().height ?? 0;
    trs.forEach((tr, i) => {
      const from = moveFrom[i];
      const dy = from == null ? 0 : (from - 1 - i) * height;
      if (dy !== 0) {
        tr.animate([{ transform: `translateY(${dy}px)` }, { transform: "none" }], {
          duration: 200,
          easing: "cubic-bezier(0.2, 0.7, 0.2, 1)",
        });
      }
    });
  }, [moveFrom, rows]);
  const shown = rowIndexes ?? rows.map((_, i) => i);
  const lit = (r: number) => (emphasized ? (emphasized(r) ? "highlighted" : "dimmed") : "");
  const rowClass = (r: number) =>
    [rowStatus ? `status-${rowStatus[r]}` : "", lit(r) || ""].filter(Boolean).join(" ") ||
    undefined;
  const rowStyle = (r: number, k: number) => {
    const color = lit(r) === "highlighted" ? matchColor(rowGroups?.[r]) : null;
    // Each row's place in the entrance cascade (spec 022): the first rows one after another.
    return { "--i": Math.min(k, 14), ...(color ? { "--row-color": color } : {}) } as CSSProperties;
  };

  // Numeric columns align right as a whole (header and NULLs too), so digits line up.
  const numeric = columns.map((_, i) => isNumericColumn(rows, i, types?.[i]));
  const cellClass = (value: Cell, column: number) =>
    numeric[column] ? "num" : typeof value === "boolean" ? "bool" : undefined;
  const bodyCellClass = (value: Cell, r: number, c: number) =>
    [
      cellClass(value, c),
      r === selectedRow && selectedColumns.includes(c) ? "io" : "",
      litColumns.includes(c) ? "col-lit" : "",
    ]
      .filter(Boolean)
      .join(" ") || undefined;
  // A resized column clips its long values with an ellipsis.
  const dataCellClass = (value: Cell, r: number, c: number) =>
    widths[c] ? `${bodyCellClass(value, r, c) ?? ""} clipped`.trim() : bodyCellClass(value, r, c);
  const showFrom = sourceNames.length > 1 && sources !== undefined;
  const showWhy = reasons?.some((r) => r !== null) ?? false;

  return (
    <table className="data">
      <thead>
        <tr>
          {bands && (
            <th scope="col" className="band">
              {t("vế", "side")}
            </th>
          )}
          <th className="rownum" scope="col">
            #
          </th>
          {columns.map((c, i) => {
            const { prefix, name } = splitQualified(c, sourceNames);
            return (
              <th
                // Columns may repeat a name (SELECT a, a); position is the identity.
                // biome-ignore lint/suspicious/noArrayIndexKey: see above
                key={i}
                scope="col"
                style={sized(i)}
                className={
                  [
                    numeric[i] ? "num" : "",
                    markedColumns.includes(i) ? "sort-key" : "",
                    litColumns.includes(i) ? "col-lit" : "",
                  ]
                    .filter(Boolean)
                    .join(" ") || undefined
                }
              >
                <span className="col-name">
                  <KindIcon kind={columnKind(rows, i, types?.[i])} />
                  {prefix && <span className="alias">{prefix}</span>}
                  {name}
                </span>
                {fill && (
                  <span
                    className="col-resize"
                    aria-hidden="true"
                    title={t(
                      "Kéo để đổi độ rộng; bấm đúp để vừa nội dung",
                      "Drag to resize; double-click to fit",
                    )}
                    onPointerDown={(e) => {
                      e.preventDefault();
                      e.currentTarget.setPointerCapture(e.pointerId);
                      const th = e.currentTarget.parentElement as HTMLElement;
                      drag.current = { column: i, x: e.clientX, width: th.offsetWidth };
                    }}
                    onPointerMove={(e) => {
                      const d = drag.current;
                      if (!d || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
                      const width = Math.max(48, Math.round(d.width + e.clientX - d.x));
                      setWidths((w) => ({ ...w, [d.column]: width }));
                    }}
                    onPointerUp={() => {
                      drag.current = null;
                    }}
                    onDoubleClick={() =>
                      setWidths((w) => {
                        const { [i]: _, ...rest } = w;
                        return rest;
                      })
                    }
                  />
                )}
                {types && <span className="type">{types[i]}</span>}
                {headerNotes?.[i] && <span className="type">{headerNotes[i]}</span>}
              </th>
            );
          })}
          {showFrom && (
            <th scope="col" className="from">
              {t("nguồn", "from")}
            </th>
          )}
          {extraColumns.map((e) => (
            <th key={e.header} scope="col" className={e.dropped ? "extra dropped" : "extra"}>
              {e.header}
              {e.dropped && <span className="type">{t("không được chọn", "not selected")}</span>}
            </th>
          ))}
          {checks.map((c) => (
            <th key={c.header} scope="col" className="check">
              {c.header}
            </th>
          ))}
          {showWhy && (
            <th scope="col" className="why">
              {t("lý do", "why")}
            </th>
          )}
        </tr>
      </thead>
      <tbody ref={body}>
        {shown.map((r, k) => (
          // Rows have no stable id in the API yet; the index is stable per step.
          <tr
            key={r}
            className={
              [
                rowClass(r),
                r === selectedRow ? "chosen" : "",
                bands?.[r].first && r > 0 ? "side-start" : "",
                traced?.has(r) ? "traced" : "",
                r === traceOrigin ? "trace-origin" : "",
                onTrace && !onRowClick ? "traceable" : "",
              ]
                .filter(Boolean)
                .join(" ") || undefined
            }
            style={rowStyle(r, k)}
            aria-selected={onRowClick ? r === selectedRow : undefined}
            // A click follows the row (spec 025), unless the table's rows already choose
            // something (an EACH ROW step's outer row); selecting text is not a click.
            onClick={
              onRowClick
                ? () => onRowClick(r)
                : onTrace &&
                  (() => {
                    if (!window.getSelection()?.toString()) onTrace(r);
                  })
            }
            onKeyDown={
              (onRowClick || onTrace) &&
              ((e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  (onRowClick ?? onTrace)?.(r);
                }
                if (onTrace && (e.key === "t" || e.key === "T")) {
                  e.preventDefault();
                  onTrace(r);
                }
              })
            }
            // Rows can be focused so keyboard users get the same highlight as on hover.
            tabIndex={onRowHover || onRowClick || onTrace ? 0 : undefined}
            onMouseEnter={onRowHover && (() => onRowHover(r))}
            onMouseLeave={onRowHover && (() => onRowHover(null))}
            onFocus={onRowHover && (() => onRowHover(r))}
            onBlur={onRowHover && (() => onRowHover(null))}
          >
            {bands && (
              <td className={`band band-${bands[r].band}`} title={bands[r].label}>
                {bands[r].first ? bands[r].label : ""}
              </td>
            )}
            <td className="rownum">
              {/* The traced row's number as a chip, like the step numbers (spec 025). */}
              {traced?.has(r) ? <span className="trace-chip">{r + 1}</span> : r + 1}
            </td>
            {rows[r].map((cell, c) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: cells follow column order
              <td key={c} className={dataCellClass(cell, r, c)} style={sized(c)}>
                {lit(r) === "highlighted" && keyColumns.includes(columns[c]) ? (
                  <span className="key-hit">
                    <CellView value={cell} />
                  </span>
                ) : (
                  <CellView value={cell} />
                )}
              </td>
            ))}
            {showFrom && <td className="from">{sourceLabel(sourceNames, sources[r] ?? [])}</td>}
            {extraColumns.map((e) => (
              <td key={e.header} className={e.dropped ? "extra dropped" : "extra"}>
                <CellView value={e.values[r] ?? null} />
              </td>
            ))}
            {checks.map((c) => (
              <td key={c.header} className="check">
                <Truth value={c.values[r]} />
              </td>
            ))}
            {showWhy && <td className="why">{reasons?.[r]}</td>}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
