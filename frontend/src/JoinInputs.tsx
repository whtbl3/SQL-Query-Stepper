import { DataTable } from "./DataTable";
import type { Step } from "./api";
import { stepDetail } from "./clause";
import { t } from "./lang";
import { type Hover, emphasis } from "./matchColors";

interface Props {
  /** The join step and the step before it ("rows so far"). */
  step: Step;
  previous: Step;
  hover: Hover;
  onHover: (hover: Hover) => void;
}

/** The two inputs of a join side by side. Pointing at a row lights up every row with the
 *  same key in both inputs and in the result. */
export function JoinInputs({ step, previous, hover, onHover }: Props) {
  const d = step.detail;
  const right = d?.right;
  const match = d?.match;
  if (!right || !match) return null;
  const colorable = d?.colorable !== false;
  const joined = stepDetail(step).split(/ (ON|USING) /)[0];
  const emph = emphasis(hover, step.sources);

  return (
    <div className="join-inputs">
      {colorable && (
        <p className="join-hint">
          {t(
            "Rê chuột vào một dòng để làm sáng các dòng được ghép với nó ở cả ba bảng; bấm vào một dòng của kết quả để giữ chúng sáng.",
            "Point at a row to light up the rows it was paired with, in all three tables; click a row of the result to keep them lit.",
          )}
        </p>
      )}
      <section aria-label={t("Các dòng đến giờ", "Rows so far")}>
        <h3>
          {t("Các dòng đến giờ", "Rows so far")}{" "}
          <span className="count">{previous.rows.length}</span>
        </h3>
        <div className="join-input-scroll">
          <DataTable
            columns={previous.columns}
            rows={previous.rows}
            sourceNames={previous.source_names}
            sources={previous.sources}
            rowGroups={colorable ? match.left : undefined}
            emphasized={emph.active ? (r) => emph.left(previous.sources[r] ?? []) : null}
            keyColumns={d?.key_columns}
            onRowHover={
              colorable
                ? (r) =>
                    onHover(r === null ? null : { side: "left", rids: previous.sources[r] ?? [] })
                : undefined
            }
          />
        </div>
      </section>
      <section aria-label={t(`Bảng được nối ${joined}`, `Joined table ${joined}`)}>
        <h3>
          {joined} <span className="count">{right.rows.length}</span>
        </h3>
        <div className="join-input-scroll">
          <DataTable
            columns={right.columns}
            rows={right.rows}
            sourceNames={step.source_names}
            rowGroups={colorable ? match.right : undefined}
            emphasized={emph.active ? (r) => emph.right(right.rids[r]) : null}
            keyColumns={d?.key_columns}
            onRowHover={
              colorable
                ? (r) => onHover(r === null ? null : { side: "right", rid: right.rids[r] })
                : undefined
            }
          />
        </div>
      </section>
    </div>
  );
}
