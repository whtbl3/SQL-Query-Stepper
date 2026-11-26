import type { ReactNode } from "react";
import { PracticeStatusIcon } from "./PracticeStatusIcon";
import "./verdict.css";

export type VerdictStatus = "correct" | "incorrect" | "unavailable";

/** A grade, the same everywhere it is given (lesson SQL and Python, choice questions,
 *  interviews, data modeling): a badge, the mark and the word on one centre line, then,
 *  when there is one, a short reason in the text's own colour. A pass says no more than it
 *  must: what the exercise teaches is in its answer, not repeated here. */
export function Verdict({
  status,
  label,
  detail,
  className,
  children,
}: {
  status: VerdictStatus | "";
  label: ReactNode;
  detail?: ReactNode;
  className?: string;
  children?: ReactNode;
}) {
  return (
    <output
      className={`exercise-verdict${className ? ` ${className}` : ""}`}
      data-grading-status={status || "unavailable"}
    >
      <strong className="exercise-verdict-badge">
        <span className="exercise-verdict-icon" aria-hidden="true">
          <PracticeStatusIcon state={status || "unavailable"} />
        </span>
        {label}
      </strong>
      {detail ? <span className="exercise-verdict-detail">{detail}</span> : null}
      {children}
    </output>
  );
}
