import { Check } from "./bits";
import {
  type HasContent,
  type StepId,
  type Unit,
  stepState,
} from "./curriculum";
import { STEP_NAMES } from "./lesson";
import type { Progress } from "./progress";
import { unitHref } from "./router";

const STATE_WORDS = {
  done: "Xong",
  skipped: "Bỏ qua",
  "no-content": "Chưa có",
  unavailable: "Chưa có",
  open: "",
} as const;

/** Where the learner is in a lesson or review, and what is done (spec 040, revision 3). */
export function StepBar({
  unit,
  current,
  hasContent,
  progress,
  hrefForStep,
}: {
  unit: Unit;
  current: StepId;
  hasContent: HasContent;
  progress: Progress;
  hrefForStep?: (step: StepId) => string;
}) {
  return (
    <ol className="step-bar" aria-label="Các bước">
      {unit.steps
        .filter((step) => step !== "practice" || hasContent(unit, "practice"))
        .map((step, i) => {
          const state = stepState(unit, step, hasContent, progress);
          return (
            <li
              key={step}
              className={`step-item is-${state}${step === current ? " is-current" : ""}`}
            >
              <a
                href={hrefForStep?.(step) ?? unitHref(unit, step)}
                aria-current={step === current ? "step" : undefined}
              >
                <span className="step-no">
                  {state === "done" ? <Check /> : i + 1}
                </span>
                <span className="step-text">
                  <span className="step-name">{STEP_NAMES[step]}</span>
                  {STATE_WORDS[state] && (
                    <span className="step-state">{STATE_WORDS[state]}</span>
                  )}
                </span>
              </a>
            </li>
          );
        })}
    </ol>
  );
}
