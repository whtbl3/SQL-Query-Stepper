import type { CSSProperties } from "react";
import type { Step } from "./api";
import { barWidths, clauseOf, stepDetail, stepKeyword } from "./clause";
import { keptCount } from "./stepView";

interface Props {
  steps: Step[];
  current: number;
  onSelect: (index: number) => void;
}

/** The query's logical steps in order; bar length shows how many rows each step holds. */
export function Pipeline({ steps, current, onSelect }: Props) {
  const counts = steps.map(keptCount);
  const widths = barWidths(counts);
  return (
    <ol className="pipeline" aria-label="Query steps">
      {steps.map((step, i) => {
        const clause = clauseOf(step.kind);
        const style = { "--clause": `var(${clause.colorVar})` } as CSSProperties;
        return (
          <li key={`${step.kind}-${i}`} style={style}>
            <button
              type="button"
              className="step"
              title={`${stepKeyword(step)} ${stepDetail(step)}`}
              aria-current={i === current ? "step" : undefined}
              onClick={() => onSelect(i)}
            >
              <span className="step-order">{i + 1}</span>
              <span className="step-keyword">{stepKeyword(step)}</span>
              <span className="step-detail">{stepDetail(step)}</span>
              <span className="step-bar" aria-hidden="true">
                <span style={{ width: `${widths[i]}%` }} />
              </span>
              <span className="step-count">
                {counts[i]} {counts[i] === 1 ? "row" : "rows"}
              </span>
            </button>
          </li>
        );
      })}
    </ol>
  );
}
