import type { CSSProperties } from "react";
import type { Step } from "./api";
import { clauseOf, stepDetail, stepKeyword } from "./clause";
import { keptCount } from "./stepView";

interface Props {
  steps: Step[];
  /** Indexes (into `steps`) of the steps listed, in order. */
  indexes: number[];
  current: number;
  /** Every listed step is done (a run's closing beat). */
  allDone?: boolean;
  /** No step has run yet (an overview). */
  noneDone?: boolean;
  onSelect?: (index: number) => void;
}

/** A vertical list of steps (spec 016): a circle per step in its clause colour, ticked
 *  when done, the current step stressed, later steps numbered and grey, and under each
 *  its row count and the change from the step before. */
export function StepList({ steps, indexes, current, allDone, noneDone, onSelect }: Props) {
  return (
    <ol className="step-list">
      {indexes.map((i, k) => {
        const step = steps[i];
        const state = noneDone
          ? "later"
          : allDone || i < current
            ? "done"
            : i === current
              ? "current"
              : "later";
        const rows = keptCount(step);
        const change = k > 0 ? rows - keptCount(steps[indexes[k - 1]]) : 0;
        return (
          <li
            key={i}
            className={`step-list-item ${state}`}
            style={{ "--clause": `var(${clauseOf(step.kind).colorVar})` } as CSSProperties}
          >
            <button
              type="button"
              aria-current={state === "current" ? "step" : undefined}
              onClick={onSelect && (() => onSelect(i))}
            >
              <span className="step-list-mark" aria-hidden="true">
                {state === "done" ? (
                  <svg viewBox="0 0 16 16" width="12" height="12" aria-hidden="true">
                    <path
                      d="M3 8.5l3.2 3L13 4.5"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="2"
                    />
                  </svg>
                ) : state === "current" ? (
                  <span className="step-list-dot" />
                ) : (
                  k + 1
                )}
              </span>
              <span className="visually-hidden">{state === "later" ? "not run" : state}: </span>
              <span className="step-list-text">
                <span className="step-list-keyword">{stepKeyword(step)}</span>
                <span className="step-list-detail">{stepDetail(step)}</span>
                <span className="step-list-count" title={`${rows} rows`}>
                  {rows}r
                  {change !== 0 && (
                    <span className={change < 0 ? "fewer" : "more"}>
                      {" "}
                      {change > 0 ? `+${change}` : change}
                    </span>
                  )}
                </span>
              </span>
            </button>
          </li>
        );
      })}
    </ol>
  );
}
