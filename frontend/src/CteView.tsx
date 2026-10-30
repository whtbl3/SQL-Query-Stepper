import { useState } from "react";
import { DataTable } from "./DataTable";
import { Pipeline } from "./Pipeline";
import { StepBody } from "./StepBody";
import type { Step } from "./api";

/** A CTE step: the table the CTE produced under its name, and its own steps, which open
 *  as a small pipeline inside (spec 008). */
export function CteView({ step }: { step: Step }) {
  const d = step.detail ?? {};
  const name = d.name ?? "";
  const reads = d.reads ?? 0;
  const own = d.steps ?? [];
  const [open, setOpen] = useState(false);
  const [current, setCurrent] = useState(Math.max(own.length - 1, 0));

  return (
    <div className="cte-view">
      <p className="cte-summary">
        <code>{name}</code>: {step.rows.length} {step.rows.length === 1 ? "row" : "rows"},{" "}
        {reads === 0 ? "not read" : `read ${reads} ${reads === 1 ? "time" : "times"}`} by the rest
        of the query.
      </p>
      <div className="result-scroll">
        <DataTable columns={step.columns} rows={step.rows} />
      </div>
      <div className="cte-steps">
        <button
          type="button"
          className="link"
          aria-expanded={open}
          onClick={() => setOpen((o) => !o)}
        >
          {open ? "Hide" : "Show"} the steps of <code>{name}</code> ({own.length})
        </button>
        {open && own.length > 0 && (
          <div className="cte-nested">
            <Pipeline steps={own} current={current} onSelect={setCurrent} />
            <StepBody steps={own} current={current} />
          </div>
        )}
      </div>
    </div>
  );
}
