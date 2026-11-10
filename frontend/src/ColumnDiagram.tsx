import { useState } from "react";
import type { Step } from "./api";
import { type ColumnPoint, columnDiagram, columnSummary, litColumns } from "./columnDiagram";
import { t } from "./lang";

const ROW = 34;
const GAP = 120;

/** The SELECT step as a picture (spec 041): the columns it receives on the left, the ones
 *  it returns on the right, a line from each column read to each output it feeds. */
export function ColumnDiagram({
  step,
  onLight,
}: {
  step: Step;
  /** The output columns to light in the table below (or none). */
  onLight: (outputs: number[]) => void;
}) {
  const [pointed, setPointed] = useState<ColumnPoint>(null);
  const [pinned, setPinned] = useState<ColumnPoint>(null);
  const model = columnDiagram(step);
  if (!model) return null;
  const active = pointed ?? pinned;
  const lit = litColumns(model, active);
  const rows = Math.max(model.inputs.length, model.outputs.length);
  const height = rows * ROW;
  const y = (i: number) => i * ROW + ROW / 2;

  function point(p: ColumnPoint) {
    setPointed(p);
    const shown = p ?? pinned;
    onLight(shown ? [...litColumns(model as NonNullable<typeof model>, shown).outputs] : []);
  }
  function pin(p: NonNullable<ColumnPoint>) {
    const same = pinned?.side === p.side && pinned.index === p.index;
    const next = same ? null : p;
    setPinned(next);
    onLight(next ? [...litColumns(model as NonNullable<typeof model>, next).outputs] : []);
  }
  const cls = (side: "in" | "out", i: number, base: string) =>
    [
      base,
      (side === "in" ? lit.inputs : lit.outputs).has(i) ? "lit" : "",
      active && !(side === "in" ? lit.inputs : lit.outputs).has(i) ? "dim" : "",
      pinned?.side === side && pinned.index === i ? "pinned" : "",
    ]
      .filter(Boolean)
      .join(" ");

  return (
    <figure className="column-diagram" aria-label={columnSummary(model)}>
      <figcaption className="visually-hidden">{columnSummary(model)}</figcaption>
      <div className="column-diagram-scroll">
        <div className="column-diagram-head" aria-hidden="true">
          <span>{t("Cột đầu vào", "Columns in")}</span>
          <span />
          <span>{t("SELECT trả về", "SELECT returns")}</span>
        </div>
        <div className="column-diagram-grid" style={{ height }}>
          <ol className="column-side inputs" aria-label={t("Cột đầu vào", "Columns in")}>
            {model.inputs.map((c, i) => (
              <li key={`${c.name}-${i}`} style={{ height: ROW }}>
                <button
                  type="button"
                  className={cls("in", i, c.kept ? "col-chip kept" : "col-chip dropped")}
                  onMouseEnter={() => point({ side: "in", index: i })}
                  onMouseLeave={() => point(null)}
                  onFocus={() => point({ side: "in", index: i })}
                  onBlur={() => point(null)}
                  onClick={() => pin({ side: "in", index: i })}
                  aria-pressed={pinned?.side === "in" && pinned.index === i}
                >
                  <span className="col-chip-name">{c.name}</span>
                  {!c.kept && (
                    <span className="col-chip-note">{t("không được chọn", "not selected")}</span>
                  )}
                </button>
              </li>
            ))}
          </ol>
          <svg
            className="column-lines"
            width={GAP}
            height={height}
            viewBox={`0 0 ${GAP} ${height}`}
            aria-hidden="true"
          >
            {model.edges.map(([i, o]) => {
              const on = lit.inputs.has(i) && lit.outputs.has(o);
              return (
                <path
                  key={`${i}-${o}`}
                  className={`column-line${model.outputs[o].kind === "computed" ? " computed" : ""}${on ? " lit" : ""}${active && !on ? " dim" : ""}`}
                  d={`M0 ${y(i)} C ${GAP / 2} ${y(i)}, ${GAP / 2} ${y(o)}, ${GAP} ${y(o)}`}
                />
              );
            })}
          </svg>
          <ol className="column-side outputs" aria-label={t("Cột đầu ra", "Columns out")}>
            {model.outputs.map((c, o) => (
              <li key={`${c.name}-${o}`} style={{ height: ROW }}>
                <button
                  type="button"
                  className={cls("out", o, `col-chip out kind-${c.kind}`)}
                  onMouseEnter={() => point({ side: "out", index: o })}
                  onMouseLeave={() => point(null)}
                  onFocus={() => point({ side: "out", index: o })}
                  onBlur={() => point(null)}
                  onClick={() => pin({ side: "out", index: o })}
                  aria-pressed={pinned?.side === "out" && pinned.index === o}
                >
                  <span className="col-chip-name">{c.name}</span>
                  {c.kind === "computed" && <code className="col-chip-note">← {c.expression}</code>}
                  {c.kind === "renamed" && (
                    <span className="col-chip-note">
                      renamed from {model.inputs[c.reads[0]]?.name}
                    </span>
                  )}
                  {c.kind === "constant" && (
                    <code className="col-chip-note">← {c.expression}, reads no column</code>
                  )}
                </button>
              </li>
            ))}
          </ol>
        </div>
      </div>
    </figure>
  );
}
