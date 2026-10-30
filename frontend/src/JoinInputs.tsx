import { DataTable } from "./DataTable";
import type { Step } from "./api";
import { stepDetail } from "./clause";
import { type Hover, emphasis, matchColor } from "./matchColors";

interface Props {
  /** The join step and the step before it ("rows so far"). */
  step: Step;
  previous: Step;
  hover: Hover;
  onHover: (hover: Hover) => void;
}

/** The two inputs of a join side by side; rows that matched each other share a colour. */
export function JoinInputs({ step, previous, hover, onHover }: Props) {
  const d = step.detail;
  const right = d?.right;
  const match = d?.match;
  if (!right || !match) return null;
  const colorable = d?.colorable !== false;
  const emph = emphasis(hover, step.sources);
  const joined = stepDetail(step).split(/ (ON|USING) /)[0];

  return (
    <div className="join-inputs">
      <section aria-label="Rows so far">
        <h3>
          Rows so far <span className="count">{previous.rows.length}</span>
        </h3>
        <div className="join-input-scroll">
          <DataTable
            columns={previous.columns}
            rows={previous.rows}
            sourceNames={previous.source_names}
            sources={previous.sources}
            rowColors={colorable ? match.left.map(matchColor) : undefined}
            keyColumns={d?.key_columns}
            emphasized={emph.active ? (r) => emph.left(previous.sources[r] ?? []) : null}
            onRowHover={(r) =>
              onHover(r === null ? null : { side: "left", rids: previous.sources[r] ?? [] })
            }
          />
        </div>
      </section>
      <section aria-label={`Joined table ${joined}`}>
        <h3>
          {joined} <span className="count">{right.rows.length}</span>
        </h3>
        <div className="join-input-scroll">
          <DataTable
            columns={right.columns}
            rows={right.rows}
            sourceNames={step.source_names}
            rowColors={colorable ? match.right.map(matchColor) : undefined}
            keyColumns={d?.key_columns}
            emphasized={emph.active ? (r) => emph.right(right.rids[r]) : null}
            onRowHover={(r) => onHover(r === null ? null : { side: "right", rid: right.rids[r] })}
          />
        </div>
      </section>
    </div>
  );
}
