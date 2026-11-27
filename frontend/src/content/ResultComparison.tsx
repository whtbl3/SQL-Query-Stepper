import { type ReactNode, useId, useMemo, useRef, useState } from "react";
import { KindIcon } from "../KindIcon";
import { type ColumnKind, columnKind } from "../format";
import type { Cell, ExpectedOutput, QueryResult } from "./adapters";
import { type RowDifference, cellText, compareResults } from "./resultComparison";

const ROW_LABEL: Record<RowDifference, string> = {
  same: "",
  extra: "Extra",
  missing: "Missing",
  position: "Out of order",
  unknown: "",
};

/** A column's kind for its header icon, as in the Sandbox grid. A database may send numbers
 *  as text ("75.00"), so text that is all numbers counts as a number. */
function kindOfColumn(rows: Cell[][], index: number): ColumnKind {
  const kind = columnKind(rows, index);
  if (kind !== "text") return kind;
  const values = rows.map((row) => row[index]).filter((value) => value !== null);
  return values.length > 0 &&
    values.every((value) => typeof value === "string" && /^-?\d+(\.\d+)?$/.test(value))
    ? "number"
    : kind;
}

function ResultPane({
  side,
  columns,
  rows,
  differences,
  headers,
  count,
  action,
  expanded = false,
  onExpand,
  title,
}: {
  side: "actual" | "expected";
  /** Another head than "Results" / "Expected output" (an exercise's sample rows). */
  title?: string;
  columns: string[];
  rows: Cell[][];
  differences: RowDifference[];
  headers: boolean[];
  count: string;
  action?: ReactNode;
  expanded?: boolean;
  onExpand?: () => void;
}) {
  const [pageSize, setPageSize] = useState("25");
  const [page, setPage] = useState(0);
  const scroll = useRef<HTMLElement>(null);
  const scrollId = useId();
  const limit = pageSize === "all" ? Math.max(rows.length, 1) : Number(pageSize);
  const pages = Math.max(1, Math.ceil(rows.length / limit));
  const currentPage = Math.min(page, pages - 1);
  const offset = side === "actual" ? currentPage * limit : 0;
  const visibleRows = side === "actual" ? rows.slice(offset, offset + limit) : rows;
  const goTo = (next: number) => {
    setPage(next);
    scroll.current?.scrollTo({ top: 0, left: 0 });
  };
  const label = title ?? (side === "actual" ? "Results" : "Expected output");
  const kinds = useMemo(() => columns.map((_, i) => kindOfColumn(rows, i)), [columns, rows]);
  const showDifferences = differences.some(
    (difference) => !["same", "unknown"].includes(difference),
  );
  return (
    <section className="lesson-result comparison-pane" data-result-side={side} aria-label={label}>
      <header className="result-head">
        <h4>{label}</h4>
        <span className="result-head-end">
          <span className="result-count">{count}</span>
          {action}
          {onExpand && (
            <button
              type="button"
              className="btn btn-quiet btn-small result-expand"
              aria-label={expanded ? "Restore editor" : "Expand results"}
              title={expanded ? "Restore editor (Esc)" : "Expand results"}
              aria-expanded={expanded}
              aria-controls={scrollId}
              onClick={onExpand}
            >
              <svg width="14" height="14" viewBox="0 0 20 20" fill="none" aria-hidden="true">
                <path
                  d={
                    expanded
                      ? "M3 7h4V3m10 10h-4v4M7 7 2 2m11 11 5 5"
                      : "M12 3h5v5M8 17H3v-5M17 3l-6 6M3 17l6-6"
                  }
                  stroke="currentColor"
                  strokeWidth="1.5"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </button>
          )}
        </span>
      </header>
      <section
        className="result-scroll"
        ref={scroll}
        id={scrollId}
        aria-label={`${label} rows`}
        // biome-ignore lint/a11y/noNoninteractiveTabindex: Scrollable result regions need keyboard access.
        tabIndex={0}
      >
        <table className="practice-result-table">
          <caption className="visually-hidden">{label}</caption>
          <thead>
            <tr>
              <th scope="col" className="comparison-row-number" aria-label="Row number">
                #
              </th>
              {columns.map((name, i) => (
                <th
                  scope="col"
                  key={`${i}:${name}`}
                  className={kinds[i] === "number" ? "num" : undefined}
                  data-different={headers[i] || undefined}
                >
                  <span className="col-name">
                    <KindIcon kind={kinds[i]} />
                    {name}
                  </span>
                </th>
              ))}
              {showDifferences && (
                <th scope="col" className="comparison-row-state" aria-label="Comparison" />
              )}
            </tr>
          </thead>
          <tbody>
            {visibleRows.map((row, i) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: result snapshots can contain duplicate rows.
              <tr key={i} data-difference={differences[offset + i]}>
                <th scope="row" className="comparison-row-number">
                  {offset + i + 1}
                </th>
                {row.map((cell, j) => (
                  <td
                    key={`${j}:${String(cell)}`}
                    className={
                      cell === null
                        ? "cell-null"
                        : kinds[j] === "number"
                          ? "num"
                          : typeof cell === "boolean"
                            ? "bool"
                            : undefined
                    }
                  >
                    {cell === null ? <span className="null">NULL</span> : cellText(cell)}
                  </td>
                ))}
                {showDifferences && (
                  <td className="comparison-row-state">{ROW_LABEL[differences[offset + i]]}</td>
                )}
              </tr>
            ))}
          </tbody>
        </table>
        {rows.length === 0 && <p className="comparison-empty">No rows returned.</p>}
      </section>
      {side === "actual" && (
        <footer className="result-pagination">
          <label className="result-page-size">
            <span>Rows</span>
            <select
              aria-label="Rows per page"
              value={pageSize}
              onChange={(event) => {
                setPageSize(event.target.value);
                goTo(0);
              }}
            >
              <option value="25">25</option>
              <option value="50">50</option>
              <option value="100">100</option>
              <option value="all">All returned</option>
            </select>
          </label>
          <span className="result-range" aria-live="polite">
            {rows.length === 0
              ? "0 rows"
              : `${offset + 1}–${offset + visibleRows.length} of ${rows.length}`}
          </span>
          <button
            type="button"
            className="result-page-button"
            aria-label="Previous page"
            title="Previous page"
            disabled={currentPage === 0}
            onClick={() => goTo(currentPage - 1)}
          >
            ‹
          </button>
          <button
            type="button"
            className="result-page-button"
            aria-label="Next page"
            title="Next page"
            disabled={currentPage >= pages - 1}
            onClick={() => goTo(currentPage + 1)}
          >
            ›
          </button>
        </footer>
      )}
    </section>
  );
}

/** Rows shown with an exercise (a table's sample data), in the result table's own look. */
export function SampleRowsTable({
  title,
  columns,
  rows,
}: { title: string; columns: string[]; rows: Cell[][] }) {
  return (
    <div className="exercise-expected">
      <ResultPane
        side="expected"
        title={title}
        columns={columns}
        rows={rows}
        differences={rows.map(() => "unknown")}
        headers={columns.map(() => false)}
        count={`${rows.length} ${rows.length === 1 ? "row" : "rows"}`}
      />
    </div>
  );
}
export function ExpectedOutputTable({
  expected,
  actual,
}: { expected: ExpectedOutput; actual?: QueryResult | null }) {
  const diff = useMemo(
    () => (actual && !actual.error ? compareResults(actual, expected) : null),
    [actual, expected],
  );
  return (
    <div className="exercise-expected" data-expected-output>
      <ResultPane
        side="expected"
        columns={expected.columns}
        rows={expected.rows}
        differences={diff?.expectedRows ?? expected.rows.map(() => "unknown")}
        headers={expected.columns.map((_, i) => diff?.headers[i] ?? false)}
        count={`${expected.row_count} ${expected.row_count === 1 ? "row" : "rows"}${expected.row_count > expected.rows.length ? ` (${expected.rows.length} shown)` : ""}`}
      />
    </div>
  );
}

export function ResultComparison({
  actual,
  expected,
  action,
  stale = false,
}: {
  actual: QueryResult;
  expected?: ExpectedOutput | null;
  action?: ReactNode;
  stale?: boolean;
}) {
  const diff = useMemo(
    () => (expected ? compareResults(actual, expected) : null),
    [actual, expected],
  );
  const [expanded, setExpanded] = useState(false);
  return (
    <div
      className="result-comparison"
      data-expanded={expanded || undefined}
      onKeyDown={(event) => {
        if (event.key === "Escape" && expanded && !(event.target instanceof HTMLSelectElement)) {
          event.preventDefault();
          setExpanded(false);
          event.currentTarget.querySelector<HTMLButtonElement>(".result-expand")?.focus();
        }
      }}
    >
      {stale && (
        <p className="comparison-stale">Previous results. Run your query again to refresh.</p>
      )}
      <ResultPane
        side="actual"
        columns={actual.columns}
        rows={actual.rows}
        differences={diff?.actualRows ?? actual.rows.map(() => "unknown")}
        headers={diff?.headers ?? actual.columns.map(() => false)}
        count={`${actual.rows.length} ${actual.rows.length === 1 ? "row" : "rows"}${actual.truncated ? " (limited)" : ""}`}
        action={action}
        expanded={expanded}
        onExpand={() => setExpanded(!expanded)}
      />
      {actual.truncated && (
        <p className="result-limit-note">
          Result limit reached. Refine your query to see other rows.
        </p>
      )}
    </div>
  );
}
