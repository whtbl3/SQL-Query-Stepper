import type { Step } from "./api";
import { stepKeyword } from "./clause";
import { formatCell } from "./format";
import { t } from "./lang";
import type { Trace } from "./trace";

interface Props {
  steps: Step[];
  trace: Trace;
  current: number;
  onSelect?: (index: number) => void;
  onClear: () => void;
}

/** "orders #3 → JOIN #3 → WHERE kept → group Hanoi → result #2": the traced row's way
 *  through the query (spec 025); each stop goes to its step. */
export function TraceTrail({ steps, trace, current, onSelect, onClear }: Props) {
  const stops = [...trace.rows.entries()].sort((a, b) => a[0] - b[0]);
  const where = (i: number, rows: Set<number>) => {
    const step = steps[i];
    const list = [...rows].sort((a, b) => a - b);
    if (step.kind === "group") {
      return list
        .map((g) => formatCell(step.rows[g]?.[0] ?? null))
        .slice(0, 3)
        .join(", ");
    }
    const shown = list
      .slice(0, 3)
      .map((r) => `#${r + 1}`)
      .join(", ");
    return list.length > 3 ? `${shown} +${list.length - 3}` : shown;
  };
  const removed = trace.removed;
  return (
    <nav
      className="trace-trail"
      aria-label={t("Đường đi của dòng đang theo dấu", "The path of the traced row")}
    >
      <span className="trace-title">
        {t("Theo dấu dòng", "Tracing row")} #{trace.origin.row + 1}
      </span>
      <ol>
        {stops.map(([i, rows]) => (
          <li key={i} className={i === current ? "here" : undefined}>
            <button type="button" className="link" onClick={() => onSelect?.(i)}>
              <span className="trace-keyword">{stepKeyword(steps[i])}</span> {where(i, rows)}
            </button>
          </li>
        ))}
        {removed && (
          <li className="trace-end">
            {t("bị loại ở", "removed at")} {stepKeyword(steps[removed.step])}
            {(removed.reason ?? steps[removed.step].reasons[removed.row])
              ? `: ${removed.reason ?? steps[removed.step].reasons[removed.row]}`
              : ""}
          </li>
        )}
      </ol>
      <button
        type="button"
        className="link trace-clear"
        onClick={onClear}
        title={t("Dừng theo dấu (Esc)", "Stop tracing (Esc)")}
      >
        Clear
      </button>
    </nav>
  );
}
