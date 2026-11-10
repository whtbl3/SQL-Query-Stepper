import type { UnmatchedRow } from "./api";
import { splitQualified } from "./clause";
import { formatCell } from "./format";
import { t } from "./lang";

interface Props {
  rows: UnmatchedRow[];
  sourceNames: string[];
}

/** Rows that found no partner in a join step and are not in its table. */
export function UnmatchedList({ rows, sourceNames }: Props) {
  if (rows.length === 0) return null;
  return (
    <section className="unmatched" aria-labelledby="unmatched-heading">
      <h3 id="unmatched-heading">
        {t("Các dòng không có dòng khớp", "Rows without a match")}{" "}
        <span className="count">{rows.length}</span>
      </h3>
      <p className="hint">
        {t(
          "Các dòng này không tìm được dòng khớp, nên phép nối này bỏ chúng.",
          "These rows found no partner, so this join left them out.",
        )}
      </p>
      <ul>
        {rows.map((u) => {
          const label = u.sources.map((s) => `${s.name} #${s.row}`).join(" + ");
          return (
            <li key={`${u.side}-${label}`}>
              <span className="unmatched-source">{label}</span>
              <span className="unmatched-values">
                {u.columns
                  .map(
                    (c, i) => `${splitQualified(c, sourceNames).name} ${formatCell(u.values[i])}`,
                  )
                  .join(", ")}
              </span>
              <span className="unmatched-reason">{u.reason}</span>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
