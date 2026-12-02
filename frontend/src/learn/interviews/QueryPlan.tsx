import { useEffect, useState } from "react";

/** One node of an engine's plan, as the server returns it for every SQL engine. */
export type PlanNode = {
  name: string;
  detail: string[];
  estimated: number | null;
  actual: number | null;
  cost: number | null;
  children: PlanNode[];
};
type Plan = { engine: string; label: string; nodes: PlanNode[] };

const NOTES: Record<string, string> = {
  postgres:
    "EXPLAIN ANALYZE on the sample data: each step shows the planner's estimate and the rows it really produced.",
  sqlite: "EXPLAIN QUERY PLAN: SQLite names the steps only, without row counts.",
  duckdb: "EXPLAIN: each step shows DuckDB's estimated rows.",
  pyspark:
    "explain() on Sail: the physical plan Spark Connect runs for your DataFrame, operator by operator.",
};
/** What the plan shows, for the Query plan button's tooltip (2026-12-02: not in the dialog). */
export function planHint(engine: string) {
  return `${NOTES[engine] ?? "The engine's own query plan."} Read it from the innermost step up: those run first and feed the step above.`;
}

/** The engine's own query plan for the SQL that ran (2026-12-02), read inner steps first. */
export function QueryPlan({ problem, sql, engine }: { problem: string; sql: string; engine: string }) {
  const [plan, setPlan] = useState<Plan | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    const abort = new AbortController();
    setPlan(null);
    setError("");
    fetch(`/api/interviews/${problem}/plan`, {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ sql, engine }),
      signal: abort.signal,
    })
      .then(async (response) => {
        const value = await response.json();
        if (!response.ok) {
          const detail = value.detail;
          throw new Error(
            typeof detail === "string" ? detail : (detail?.message ?? "No plan for this query."),
          );
        }
        setPlan(value as Plan);
      })
      .catch((reason) => {
        if (!abort.signal.aborted) setError(reason instanceof Error ? reason.message : String(reason));
      });
    return () => abort.abort();
  }, [problem, sql, engine]);

  if (error) return <p className="iv-plan-error">{error}</p>;
  if (!plan) return <p className="meta">Reading the plan…</p>;
  return (
    <div className="iv-plan">
      <ul className="iv-plan-tree" aria-label={`${plan.label} query plan`}>
        {plan.nodes.map((node, index) => (
          // biome-ignore lint/suspicious/noArrayIndexKey: a plan never reorders.
          <Node key={index} node={node} />
        ))}
      </ul>
    </div>
  );
}

function Node({ node }: { node: PlanNode }) {
  const off =
    node.estimated !== null && node.actual !== null && node.estimated !== node.actual;
  return (
    <li>
      <div className="iv-plan-node">
        <div className="iv-plan-head">
          <strong>{node.name}</strong>
          <span className="iv-plan-stats">
            {node.actual !== null && (
              <span>
                {node.actual} {node.actual === 1 ? "row" : "rows"}
              </span>
            )}
            {node.estimated !== null && (
              <span className={off ? "iv-plan-off" : undefined}>
                est. {node.estimated}
              </span>
            )}
            {node.cost !== null && <span>cost {node.cost}</span>}
          </span>
        </div>
        {node.detail.length > 0 && (
          <ul className="iv-plan-detail">
            {node.detail.map((line) => (
              <li key={line}>{line}</li>
            ))}
          </ul>
        )}
      </div>
      {node.children.length > 0 && (
        <ul>
          {node.children.map((child, index) => (
            // biome-ignore lint/suspicious/noArrayIndexKey: a plan never reorders.
            <Node key={index} node={child} />
          ))}
        </ul>
      )}
    </li>
  );
}
