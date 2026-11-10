import type { Step } from "./api";
import { formatCell, isNumericColumn } from "./format";
import { roundGroups, roundStrip } from "./iterations";
import { t } from "./lang";

interface Props {
  step: Step;
  onChooseRound?: (cte: string, round: number) => void;
}

/** A recursive CTE's iterations step (spec 021): a strip of rounds, then the rows found so
 *  far grouped by round, the round being run's input stressed, later rounds not run yet. */
export function IterationsView({ step, onChooseRound }: Props) {
  const cte = step.detail?.cte ?? "";
  const chosen = step.detail?.chosen ?? null;
  const columns = step.columns.slice(1); // the first column is the round
  const numeric = columns.map((_, i) => isNumericColumn(step.rows, i + 1));
  const groups = roundGroups(step);
  const strip = roundStrip(step);
  const later = (step.detail?.rounds ?? []).filter((r) => chosen !== null && r.round > chosen);

  return (
    <div className="iterations">
      <ol className="round-strip" aria-label={t("Các vòng", "Rounds")}>
        {strip.map((r) => (
          <li key={r.round} className={r.state}>
            <button
              type="button"
              disabled={r.round === 0 || !onChooseRound}
              aria-current={r.state === "current" ? "step" : undefined}
              title={
                r.round === 0
                  ? t("Vòng 0 là phần khởi đầu", "Round 0 is the starting part")
                  : t(`Đến vòng ${r.round}`, `Go to round ${r.round}`)
              }
              onClick={() => onChooseRound?.(cte, r.round)}
            >
              <span className="round-dot">{r.round}</span>
              <span className="round-text">{r.text}</span>
            </button>
          </li>
        ))}
      </ol>
      <table className="data iterations-table">
        <thead>
          <tr>
            <th scope="col" className="rownum">
              #
            </th>
            {columns.map((c, i) => (
              // biome-ignore lint/suspicious/noArrayIndexKey: columns may repeat a name
              <th key={i} scope="col" className={numeric[i] ? "num" : undefined}>
                {c}
              </th>
            ))}
            <th scope="col" className="why">
              why
            </th>
          </tr>
        </thead>
        {groups.map((g) => (
          <tbody key={g.round} className={g.input ? "round-group input" : "round-group"}>
            <tr className="round-head">
              <th scope="rowgroup" colSpan={columns.length + 2}>
                {t("vòng", "round")} {g.round} <span className="round-source">· {g.source}</span>
                {g.input && (
                  <span className="input-tag">
                    {t(`đầu vào của vòng ${chosen}`, `input of round ${chosen}`)}
                  </span>
                )}
              </th>
            </tr>
            {g.rows.map((r) => (
              <tr key={r} className={`status-${step.row_status[r]}`}>
                <td className="rownum">{r + 1}</td>
                {step.rows[r].slice(1).map((cell, c) => (
                  // biome-ignore lint/suspicious/noArrayIndexKey: cells follow column order
                  <td key={c} className={numeric[c] ? "num" : undefined}>
                    {cell === null ? <span className="null">NULL</span> : formatCell(cell)}
                  </td>
                ))}
                <td className="why">{step.reasons[r]}</td>
              </tr>
            ))}
          </tbody>
        ))}
        {chosen !== null && (
          <tbody className="round-group round-later">
            <tr className="round-head">
              <th scope="rowgroup" colSpan={columns.length + 2}>
                {t("vòng", "round")} {chosen}{" "}
                <span className="round-source">
                  {t(
                    "· đang chạy trên các dòng ở trên; các bước của nó ở sau",
                    "\u00b7 running now on the rows above; its steps follow",
                  )}
                </span>
              </th>
            </tr>
            {later.length > 0 && (
              <tr className="round-head">
                <th scope="rowgroup" colSpan={columns.length + 2}>
                  {later.length === 1
                    ? t(`vòng ${later[0].round}`, `round ${later[0].round}`)
                    : t(
                        `các vòng ${later[0].round}–${later.at(-1)?.round}`,
                        `rounds ${later[0].round}–${later.at(-1)?.round}`,
                      )}{" "}
                  <span className="round-source">· {t("chưa chạy", "not run yet")}</span>
                </th>
              </tr>
            )}
          </tbody>
        )}
      </table>
    </div>
  );
}
