import { Fragment, type ReactNode, useState } from "react";
import type { Cell, RowStatus } from "./api";
import { sourceLabel, splitQualified } from "./clause";
import { formatCell, isNumericColumn } from "./format";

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
  /** Per row, per column: small text under the value (e.g. how an aggregate was computed). */
  cellNotes?: (string | null)[][];
  /** Per row: content shown under the row when it is expanded (e.g. a group's members). */
  details?: ReactNode[];
}

/** A column of condition results; "unknown" means "not TRUE" when FALSE/NULL is unknown. */
export interface TruthColumn {
  header: string;
  values: (boolean | null | "unknown")[];
}

function Truth({ value }: { value: boolean | null | "unknown" }) {
  if (value === "unknown") return <span className="truth truth-unknown">not TRUE</span>;
  const text = value === null ? "NULL" : value ? "TRUE" : "FALSE";
  return <span className={`truth truth-${text.toLowerCase()}`}>{text}</span>;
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
  cellNotes,
  details,
}: Props) {
  const shown = rowIndexes ?? rows.map((_, i) => i);
  const [open, setOpen] = useState<Set<number>>(new Set());
  const toggle = (r: number) =>
    setOpen((current) => {
      const next = new Set(current);
      if (next.has(r)) next.delete(r);
      else next.add(r);
      return next;
    });

  // Numeric columns align right as a whole (header and NULLs too), so digits line up.
  const numeric = columns.map((_, i) => isNumericColumn(rows, i, types?.[i]));
  const cellClass = (value: Cell, column: number) =>
    numeric[column] ? "num" : typeof value === "boolean" ? "bool" : undefined;
  const showFrom = sourceNames.length > 1 && sources !== undefined;
  const showWhy = reasons?.some((r) => r !== null) ?? false;
  const width = 1 + columns.length + (showFrom ? 1 : 0) + checks.length + (showWhy ? 1 : 0);

  return (
    <table className="data">
      <thead>
        <tr>
          <th className="rownum" scope="col">
            #
          </th>
          {columns.map((c, i) => {
            const { prefix, name } = splitQualified(c, sourceNames);
            return (
              // Columns may repeat a name (SELECT a, a); position is the identity.
              // biome-ignore lint/suspicious/noArrayIndexKey: see above
              <th key={i} scope="col" className={numeric[i] ? "num" : undefined}>
                {prefix && <span className="alias">{prefix}</span>}
                {name}
                {types && <span className="type">{types[i]}</span>}
              </th>
            );
          })}
          {showFrom && (
            <th scope="col" className="from">
              from
            </th>
          )}
          {checks.map((c) => (
            <th key={c.header} scope="col" className="check">
              {c.header}
            </th>
          ))}
          {showWhy && (
            <th scope="col" className="why">
              why
            </th>
          )}
        </tr>
      </thead>
      <tbody>
        {shown.map((r) => (
          // Rows have no stable id in the API yet; the index is stable per step.
          <Fragment key={r}>
            <tr className={rowStatus ? `status-${rowStatus[r]}` : undefined}>
              <td className="rownum">
                {details ? (
                  <button
                    type="button"
                    className="expand"
                    aria-expanded={open.has(r)}
                    aria-label={`${open.has(r) ? "Hide" : "Show"} the rows of group ${r + 1}`}
                    onClick={() => toggle(r)}
                  >
                    {r + 1}
                  </button>
                ) : (
                  r + 1
                )}
              </td>
              {rows[r].map((cell, c) => (
                // biome-ignore lint/suspicious/noArrayIndexKey: cells follow column order
                <td key={c} className={cellClass(cell, c)}>
                  <CellView value={cell} />
                  {cellNotes?.[r]?.[c] && <span className="cell-note">{cellNotes[r][c]}</span>}
                </td>
              ))}
              {showFrom && <td className="from">{sourceLabel(sourceNames, sources[r] ?? [])}</td>}
              {checks.map((c) => (
                <td key={c.header} className="check">
                  <Truth value={c.values[r]} />
                </td>
              ))}
              {showWhy && <td className="why">{reasons?.[r]}</td>}
            </tr>
            {details && open.has(r) && (
              <tr className="detail-row">
                <td colSpan={width}>{details[r]}</td>
              </tr>
            )}
          </Fragment>
        ))}
      </tbody>
    </table>
  );
}
