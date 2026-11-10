import { type CSSProperties, useEffect, useRef, useState } from "react";
import type { Step } from "./api";
import { clauseOf, stepDetail, stepKeyword } from "./clause";
import { ClauseIcon } from "./icons";
import { t } from "./lang";
import { density, folded } from "./pipelineLayout";
import { previousInScope, rowsInOut } from "./stepSummary";
import { type ScopeGroup, cteResultStep, keptCount, scopeGroups } from "./stepView";

interface Props {
  steps: Step[];
  current: number;
  onSelect?: (index: number) => void;
  /** Following a row (spec 025): the steps it passes, and the one that removed it. */
  traceSteps?: Set<number>;
  traceRemoved?: number | null;
}

/** The query's logical steps in order; bar length shows how many rows each step holds.
 *  With CTEs, the steps that build each CTE are grouped under its name, and each group
 *  says which CTEs it reads (a link to the step holding that CTE's table). */
export function Pipeline({ steps, current, onSelect, traceSteps, traceRemoved = null }: Props) {
  const Node = onSelect ? "button" : "span";
  const counts = steps.map(keptCount);
  const groups = scopeGroups(steps);
  const host = useRef<HTMLDivElement>(null);
  // Fitting the width without scrolling (spec 020): groups away from the current step
  // fold into one node, and steps shrink when the open ones still do not fit.
  const [width, setWidth] = useState(0);
  const [opened, setOpened] = useState<Set<number>>(new Set());
  // The current node pops only when the learner moves to another step, never when a
  // pipeline first appears (it would be caught mid-pop, smaller than it is).
  const [stepped, setStepped] = useState(false);
  const shownAt = useRef(current);
  // biome-ignore lint/correctness/useExhaustiveDependencies: a new step list resets it
  useEffect(() => {
    setOpened(new Set());
    setStepped(false);
    shownAt.current = current;
  }, [steps]);
  useEffect(() => {
    if (current !== shownAt.current) setStepped(true);
  }, [current]);
  useEffect(() => {
    const box = host.current;
    if (!box) return;
    const observer = new ResizeObserver(([entry]) => setWidth(entry.contentRect.width));
    observer.observe(box);
    return () => observer.disconnect();
  }, []);
  const isFolded = folded(groups, current, opened);
  const shrink = density(groups, isFolded, width);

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

  // A stepper (spec 018): a circle per step (its clause icon; ticked once passed), joined
  // by a line; under it the keyword, detail, row count and the change in rows.
  const boxes = (group: ScopeGroup) => (
    <ol
      className="pipeline stepper"
      aria-label={groups.length > 1 ? undefined : t("Các bước của câu lệnh", "The query's steps")}
    >
      {steps.slice(group.start, group.end).map((step, k) => {
        const i = group.start + k;
        const clause = clauseOf(step.kind);
        const style = { "--clause": `var(${clause.colorVar})` } as CSSProperties;
        const state = i < current ? "done" : i === current ? "current" : "later";
        const { in: before, out } = rowsInOut(step, previousInScope(steps, i));
        const change = before === null ? 0 : out - before;
        return (
          <li
            key={`${step.kind}-${i}`}
            style={style}
            className={[
              state,
              shrink !== "full" && i !== current ? "compact" : "",
              shrink === "tiny" && i !== current ? "tiny" : "",
              traceSteps?.has(i) ? "traced" : "",
              traceRemoved === i ? "trace-removed" : "",
            ]
              .filter(Boolean)
              .join(" ")}
          >
            <Node
              type={onSelect ? "button" : undefined}
              className="step"
              title={`${stepKeyword(step)} ${stepDetail(step)}`}
              aria-current={i === current ? "step" : undefined}
              onClick={onSelect ? () => onSelect(i) : undefined}
            >
              <span className="step-node" aria-hidden="true">
                <ClauseIcon kind={step.kind} label={step.label} />
                {traceRemoved === i ? (
                  <span className="step-tick trace-cross">
                    <svg viewBox="0 0 12 12" width="9" height="9" aria-hidden="true">
                      <path
                        d="M3 3l6 6M9 3 3 9"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="2"
                      />
                    </svg>
                  </span>
                ) : (
                  state === "done" && (
                    <span className="step-tick">
                      <svg viewBox="0 0 12 12" width="9" height="9" aria-hidden="true">
                        <path
                          d="M2.5 6.2 5 8.5l4.5-5"
                          fill="none"
                          stroke="currentColor"
                          strokeWidth="2"
                        />
                      </svg>
                    </span>
                  )
                )}
              </span>
              <span className="step-keyword">
                <span className="step-order">{i + 1}</span>
                {stepKeyword(step)}
              </span>
              <span className="step-detail">{stepDetail(step)}</span>
              <span className="step-count">
                {counts[i]}
                <span className="rows-word"> {t("dòng", counts[i] === 1 ? "row" : "rows")}</span>
                {change !== 0 && (
                  <span className={change < 0 ? "fewer" : "more"}>
                    {" "}
                    {change > 0 ? `+${change}` : `−${-change}`}
                  </span>
                )}
              </span>
            </Node>
          </li>
        );
      })}
    </ol>
  );

  // A folded group: one node with its size; clicking opens it (the current step stays).
  const foldedNode = (group: ScopeGroup) => {
    const passed = group.end <= current;
    const n = group.end - group.start;
    const rows = counts[group.end - 1];
    return (
      <ol className="pipeline stepper">
        <li className={passed ? "done folded-node" : "later folded-node"}>
          <Node
            type={onSelect ? "button" : undefined}
            className="step"
            title={t(`Hiện ${n} bước của ${group.scope}`, `Show the ${n} steps of ${group.scope}`)}
            onClick={onSelect ? () => setOpened((o) => new Set([...o, group.start])) : undefined}
          >
            <span className="step-node" aria-hidden="true">
              <ClauseIcon kind="nested" />
              {passed && (
                <span className="step-tick">
                  <svg viewBox="0 0 12 12" width="9" height="9" aria-hidden="true">
                    <path
                      d="M2.5 6.2 5 8.5l4.5-5"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="2"
                    />
                  </svg>
                </span>
              )}
            </span>
            <span className="step-keyword">
              {n} {t("bước", n === 1 ? "step" : "steps")}
            </span>
            <span className="step-count">
              {rows} {t("dòng", rows === 1 ? "row" : "rows")}
            </span>
          </Node>
        </li>
      </ol>
    );
  };

  if (groups.length === 1 && groups[0].scope === null) {
    return (
      <div ref={host} className={stepped ? "pipeline-host stepped" : "pipeline-host"}>
        {boxes(groups[0])}
      </div>
    );
  }

  return (
    <div
      ref={host}
      className={stepped ? "pipeline-groups stepped" : "pipeline-groups"}
      aria-label={t("Các bước của câu lệnh", "Query steps")}
    >
      {groups.map((group, gi) => {
        const name = group.scope ?? t("câu lệnh chính", "main query");
        return (
          <section
            key={group.start}
            className={`pipeline-group${group.scope === null ? " main" : ""}${isFolded[gi] ? " folded" : ""}`}
            // Groups share the width by how many steps they show, so no side is left empty.
            style={isFolded[gi] ? undefined : { flexGrow: group.end - group.start }}
            aria-label={group.scope ?? t("Câu lệnh chính", "Main query")}
          >
            <header className="pipeline-group-head">
              <span className="pipeline-group-name">{groupTitle(group, steps)}</span>
              {onSelect &&
                group.reads.map((source) => {
                  const target = cteResultStep(steps, source, group.start);
                  return (
                    <button
                      key={source}
                      type="button"
                      className="reads"
                      title={t(
                        `${name} đọc ${source}: đến bước chứa các dòng của nó`,
                        `${name} reads ${source}: go to the step that holds its rows`,
                      )}
                      disabled={target === null}
                      onClick={() => target !== null && onSelect(target)}
                    >
                      {t("đọc", "reads")} <code>{source}</code>
                      {target !== null && (
                        <span className="reads-step">
                          {" "}
                          ({t("bước", "step")} {target + 1})
                        </span>
                      )}
                    </button>
                  );
                })}
              {/* Last, at the right edge. Only a group that would fold: not the one holding the
                  current step. */}
              {opened.has(group.start) && !(current >= group.start && current < group.end) && (
                <button
                  type="button"
                  className="icon-button fold"
                  aria-label={t(`Thu gọn ${group.scope}`, `Fold ${group.scope}`)}
                  title={t("Thu nhóm này lại thành một nút", "Fold this group back into one node")}
                  onClick={() => setOpened((o) => new Set([...o].filter((s) => s !== group.start)))}
                >
                  <svg viewBox="0 0 20 20" width="14" height="14" aria-hidden="true">
                    <path
                      d="M3 5l4.5 5L3 15 M17 5l-4.5 5 4.5 5"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="1.8"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  </svg>
                </button>
              )}
            </header>
            {isFolded[gi] ? foldedNode(group) : boxes(group)}
          </section>
        );
      })}
    </div>
  );
}

/** "Main query", "WITH big", "subquery p" (in FROM / JOIN), "subquery 1 (WHERE)",
 *  "query 1" (a query of a set operation). */
function groupTitle(group: ScopeGroup, steps: Step[]) {
  if (group.scope === null) return t("Câu lệnh chính", "Main query");
  const iterations = steps.slice(group.start, group.end).find((s) => s.kind === "iterations");
  if (iterations) {
    const last = (iterations.detail?.rounds?.length ?? 1) - 1;
    return (
      <>
        WITH RECURSIVE <code>{group.scope}</code>
        {iterations.detail?.chosen != null &&
          t(
            `, vòng ${iterations.detail.chosen} / ${last}`,
            `, round ${iterations.detail.chosen} of ${last}`,
          )}
      </>
    );
  }
  const first = steps[group.start];
  if (first.kind === "per_row") {
    return t(
      `${group.scope}, một lần mỗi dòng: dòng ngoài ${(first.detail?.chosen ?? 0) + 1} / ${first.rows.length}`,
      `${group.scope}, once per row: outer row ${(first.detail?.chosen ?? 0) + 1} of ${first.rows.length}`,
    );
  }
  const kind = steps[group.end - 1].detail?.cte_result?.kind;
  // Subqueries in expressions and the queries of a set operation are named by number.
  if (kind === "subquery" || kind === "query" || /^query \d+$/.test(group.scope)) {
    return group.scope;
  }
  return (
    <>
      {kind === "from" ? t("truy vấn con", "subquery") : "WITH"} <code>{group.scope}</code>
    </>
  );
}
