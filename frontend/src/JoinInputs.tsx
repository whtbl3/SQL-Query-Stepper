import { DataTable } from "./DataTable";
import type { Step } from "./api";
import { stepDetail } from "./clause";
import type { Hover } from "./matchColors";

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
  const hoverGroup = hover?.group ?? null;
  const pointAt = (group: number | null | undefined) =>
    onHover(group === null || group === undefined ? null : { group });

  return (
    <div className="join-inputs">
      {colorable && (
        <p className="join-hint">
          Point at a row to light up the rows it matches in all three tables.
        </p>
      )}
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
            rowGroups={colorable ? match.left : undefined}
            hoverGroup={hoverGroup}
            keyColumns={d?.key_columns}
            onRowHover={colorable ? (r) => pointAt(r === null ? null : match.left[r]) : undefined}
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
            rowGroups={colorable ? match.right : undefined}
            hoverGroup={hoverGroup}
            keyColumns={d?.key_columns}
            onRowHover={colorable ? (r) => pointAt(r === null ? null : match.right[r]) : undefined}
          />
        </div>
      </section>
    </div>
  );
}
