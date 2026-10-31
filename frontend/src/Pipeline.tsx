import { type CSSProperties, useEffect, useRef } from "react";
import type { Step } from "./api";
import { barWidths, clauseOf, stepDetail, stepKeyword } from "./clause";
import { type ScopeGroup, cteResultStep, keptCount, scopeGroups } from "./stepView";

interface Props {
  steps: Step[];
  current: number;
  onSelect: (index: number) => void;
}

/** The query's logical steps in order; bar length shows how many rows each step holds.
 *  With CTEs, the steps that build each CTE are grouped under its name, and each group
 *  says which CTEs it reads (a link to the step holding that CTE's table). */
export function Pipeline({ steps, current, onSelect }: Props) {
  const counts = steps.map(keptCount);
  const widths = barWidths(counts);
  const groups = scopeGroups(steps);
  const host = useRef<HTMLDivElement>(null);

  // Keep the current step in view, e.g. while the steps play (spec 014). Only sideways,
  // inside the pipeline: the page itself must not jump while someone reads the table.
  // biome-ignore lint/correctness/useExhaustiveDependencies: runs when the step changes
  useEffect(() => {
    const box = host.current?.querySelector<HTMLElement>('[aria-current="step"]');
    for (
      let el = box?.parentElement;
      box && el && el !== host.current?.parentElement;
      el = el.parentElement
    ) {
      if (el.scrollWidth > el.clientWidth) {
        const left = box.getBoundingClientRect().left - el.getBoundingClientRect().left;
        if (left < 0 || left + box.offsetWidth > el.clientWidth) {
          el.scrollLeft += left - (el.clientWidth - box.offsetWidth) / 2;
        }
        break;
      }
    }
  }, [current]);

  const boxes = (group: ScopeGroup) => (
    <ol className="pipeline" aria-label={groups.length > 1 ? undefined : "Query steps"}>
      {steps.slice(group.start, group.end).map((step, k) => {
        const i = group.start + k;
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

  if (groups.length === 1 && groups[0].scope === null) {
    return (
      <div ref={host} className="pipeline-host">
        {boxes(groups[0])}
      </div>
    );
  }

  return (
    <div ref={host} className="pipeline-groups" aria-label="Query steps">
      {groups.map((group) => {
        const name = group.scope ?? "main query";
        return (
          <section
            key={group.start}
            className={`pipeline-group${group.scope === null ? " main" : ""}`}
            aria-label={group.scope ?? "Main query"}
          >
            <header className="pipeline-group-head">
              <span className="pipeline-group-name">{groupTitle(group, steps)}</span>
              {group.reads.map((source) => {
                const target = cteResultStep(steps, source, group.start);
                return (
                  <button
                    key={source}
                    type="button"
                    className="reads"
                    title={`${name} reads ${source}: go to the step that holds its rows`}
                    disabled={target === null}
                    onClick={() => target !== null && onSelect(target)}
                  >
                    reads <code>{source}</code>
                    {target !== null && <span className="reads-step"> (step {target + 1})</span>}
                  </button>
                );
              })}
            </header>
            {boxes(group)}
          </section>
        );
      })}
    </div>
  );
}

/** "Main query", "WITH big", "subquery p" (in FROM / JOIN), "subquery 1 (WHERE)",
 *  "query 1" (a query of a set operation). */
function groupTitle(group: ScopeGroup, steps: Step[]) {
  if (group.scope === null) return "Main query";
  const first = steps[group.start];
  if (first.kind === "per_row") {
    return `${group.scope}, once per row: outer row ${(first.detail?.chosen ?? 0) + 1} of ${first.rows.length}`;
  }
  const kind = steps[group.end - 1].detail?.cte_result?.kind;
  // Subqueries in expressions and the queries of a set operation are named by number.
  if (kind === "subquery" || kind === "query" || /^query \d+$/.test(group.scope)) {
    return group.scope;
  }
  return (
    <>
      {kind === "from" ? "subquery" : "WITH"} <code>{group.scope}</code>
    </>
  );
}
