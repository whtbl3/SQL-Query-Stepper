import { useMemo, useRef, useState } from "react";
import { ReadOnlyCodeEditor } from "../../ReadOnlyCodeEditor";
import { type CanvasApi, type PlacedTable, SchemaCanvas, layout } from "../modeling/SchemaCanvas";
import { generateSqlDdl } from "../modeling/ddl";
import { columnOrigin } from "./columnOrigin";
import { sourceDiagram } from "./scenarioModelingDesign";
import {
  SCENARIO_MODELING_LABS,
  type ScenarioModelDraft,
  measureRows,
  previewCanvasTables,
} from "./scenarioModelingLab";
import type { EndToEndScenario } from "./scenariosData";

const processes: Record<string, number[][]> = {
  "ecommerce-platform": [[1, 0], [1, 2], [0, 3], []],
  "clickstream-analytics": [[0, 1], [1], [], [2]],
  "ride-hailing": [[0, 1], [], [1], []],
};
export function processSources(scenario: EndToEndScenario, index: number) {
  return (processes[scenario.id][index] ?? []).map((i) => scenario.sourceTables[i]);
}

export type Inspect = { table: string; column: string; source: boolean };
type Tab = "er" | "source" | "ddl";
export function ModelDiagram({
  scenario,
  draft,
  lang,
  step,
  creating,
  tab,
  setTab,
  selected,
  select,
  expand,
  add,
  activeFeed,
}: {
  scenario: EndToEndScenario;
  draft: ScenarioModelDraft;
  lang: "vi" | "en";
  step: string;
  creating: boolean;
  tab: Tab;
  setTab: (tab: Tab) => void;
  selected: Inspect | null;
  select: (s: Inspect | null) => void;
  expand: () => void;
  add: () => void;
  activeFeed?: string;
}) {
  const vi = lang === "vi";
  const api = useRef<CanvasApi | null>(null);
  const [open, setOpen] = useState(true);
  const spec = SCENARIO_MODELING_LABS[scenario.id];
  const model = useMemo(
    () =>
      previewCanvasTables(spec, draft).filter(
        (t, i) => i !== 0 || creating || t.columns.length > 0,
      ),
    [spec, draft, creating],
  );
  const process = step === "process";
  const source = tab === "source" || (tab === "er" && process);
  const raw = useMemo(() => {
    const relevant =
      process && tab === "er" ? processSources(scenario, draft.processPick ?? 0) : [];
    return sourceDiagram(scenario.id, relevant.length ? relevant : scenario.sourceTables);
  }, [scenario, tab, draft.processPick, process]);
  const [all, setAll] = useState(false);
  const target = activeFeed && draft.dimensions.find((d) => d.feedId === activeFeed);
  const showGrain = step === "grain" && !source && !all;
  const orderLines =
    showGrain &&
    scenario.id === "ecommerce-platform" &&
    spec.grainStep.evaluateGrain(draft.grainCols, false, draft.factName).ok;
  const exampleSources = orderLines
    ? [...draft.grainCols, ...(draft.includeProductSku ? ["master_products.product_sku"] : [])]
    : [];
  const focus = target && ["dimensions", "keys", "relationships", "history"].includes(step);
  const tables = source ? raw : model;
  // The small pane shows the current fact and the dimension being designed. Users
  // can switch to the whole model or maximize without changing the draft.
  const visible = useMemo(() => {
    if (showGrain) return tables.slice(0, 1);
    if (source || all || !focus || !target) return tables;
    const i = draft.dimensions.indexOf(target);
    return tables.filter((_, n) => n === 0 || n === i + 1);
  }, [showGrain, source, all, focus, target, tables, draft.dimensions]);
  const positions = useRef(new Map<string, PlacedTable[]>());
  const graphKey =
    (source ? "raw" : "model") + visible.map((t) => `${t.name}:${t.columns.length}`).join("|");
  const placed = useMemo(() => {
    const points = layout(visible, true);
    if (points.length === 2 && points[0].x === points[1].x) {
      points[1] = { ...points[1], x: 420, y: 0 };
    }
    if (!source && points.length > 2 && points.every((t) => t.x === 0)) {
      for (const [i, t] of points.entries()) {
        t.x = (i % 2) * 420;
        t.y = i < 2 ? 0 : (points[i - 2].y ?? 0) + 98 + points[i - 2].columns.length * 32;
      }
    }
    const saved = positions.current.get(graphKey);
    return points.map((t, i) => (saved?.[i] ? { ...t, x: saved[i].x, y: saved[i].y } : t));
  }, [visible, graphKey, source]);
  const match =
    selected &&
    selected.source === source &&
    visible.some(
      (t) => t.name === selected.table && t.columns.some((c) => c.name === selected.column),
    )
      ? selected
      : null;
  const origin =
    match && columnOrigin(scenario, source ? null : draft, match.table, match.column, lang);
  return (
    <div className={`sc-mod-canvas-wrap${open ? "" : " is-collapsed"}`}>
      <div className="sc-mod-canvas-bar">
        <div className="sc-mod-canvas-tabs" role="tablist" aria-label="Schema">
          {(
            [
              [
                "er",
                process
                  ? vi
                    ? "ER Canvas · Nghiệp vụ"
                    : "ER Canvas · Process"
                  : `ER Canvas (${model.length})`,
              ],
              ["source", vi ? "ERD nguồn" : "Source ERD"],
              ["ddl", "SQL DDL"],
            ] as const
          ).map(([k, title]) => (
            <button
              key={k}
              type="button"
              role="tab"
              aria-selected={tab === k}
              onClick={() => {
                setTab(k);
                select(null);
                setOpen(true);
              }}
            >
              {title}
            </button>
          ))}
        </div>
        <div className="sc-mod-util">
          {tab === "er" &&
            ((focus && tables.length > 2) || (step === "grain" && tables.length > 1)) && (
              <button className="sc-link-btn" type="button" onClick={() => setAll(!all)}>
                {all ? (vi ? "Bảng đang chọn" : "Focus table") : vi ? "Tất cả bảng" : "All tables"}
              </button>
            )}
          {tab !== "ddl" && placed.length > 1 && open && (
            <button type="button" className="sc-link-btn" onClick={() => api.current?.fitView()}>
              {vi ? "Vừa khung" : "Fit"}
            </button>
          )}
          <button type="button" className="sc-link-btn" onClick={expand}>
            {vi ? "Phóng to" : "Expand"}
          </button>
          <button type="button" className="sc-link-btn" onClick={() => setOpen(!open)}>
            {open ? (vi ? "Thu gọn" : "Collapse diagram") : vi ? "Mở sơ đồ" : "Show diagram"}
          </button>
        </div>
      </div>
      {open && (
        <>
          <div className="sc-mod-canvas-body">
            {tab === "ddl" ? (
              <div className="sc-mod-ddl-scroll">
                <ReadOnlyCodeEditor
                  language="sql"
                  code={generateSqlDdl(model.filter((t) => t.columns.length > 0))}
                />
              </div>
            ) : (
              <>
                <SchemaCanvas
                  key={graphKey}
                  tables={placed}
                  readOnly
                  fitOnMeasure
                  api={api}
                  onChange={(ts) => positions.current.set(graphKey, ts)}
                  onInspectColumn={(table, column) =>
                    select(
                      match?.table === table && match.column === column
                        ? null
                        : { table, column, source },
                    )
                  }
                  selectedColumn={match ? `${match.table}.${match.column}` : undefined}
                />
                {orderLines && (
                  <div className="grain-example">
                    <table>
                      <caption>
                        {vi ? "Đơn 1001 · Hai dòng hàng" : "Order 1001 · Two order lines"}
                      </caption>
                      <thead>
                        <tr>
                          {exampleSources.map((id) => {
                            const column = id.split(".")[1];
                            return (
                              <th key={id} scope="col" data-active={match?.column === column}>
                                <button
                                  type="button"
                                  onClick={() =>
                                    select({ table: model[0].name, column, source: false })
                                  }
                                >
                                  {column}
                                </button>
                              </th>
                            );
                          })}
                        </tr>
                      </thead>
                      <tbody>
                        {measureRows(scenario.id)
                          .filter((row) => row["oltp_order_items.order_id"] === 1001)
                          .map((row) => (
                            <tr key={String(row["oltp_order_items.order_item_id"])}>
                              {exampleSources.map((id) => (
                                <td key={id} data-active={match?.column === id.split(".")[1]}>
                                  {row[id]}
                                </td>
                              ))}
                            </tr>
                          ))}
                      </tbody>
                    </table>
                  </div>
                )}
                {!tables.length && (
                  <div className="er-empty">
                    <button type="button" className="er-small primary big" onClick={add}>
                      Add table
                    </button>
                  </div>
                )}
              </>
            )}
          </div>
          {tab !== "ddl" && tables.length > 0 && (
            <div className="sc-origin" aria-live="polite">
              {match && origin ? (
                <>
                  <button
                    type="button"
                    className="sc-link-btn"
                    aria-label={vi ? "Đóng" : "Close"}
                    onClick={() => select(null)}
                  >
                    ×
                  </button>
                  <strong>{origin.role}</strong> <code>{origin.source}</code>
                  {origin.sample && <span> · {origin.sample}</span>}
                  <p>{origin.explanation}</p>
                </>
              ) : showGrain && draft.grainCols.length === 0 ? (
                vi ? (
                  "Chọn grain bên dưới để thêm các cột đầu tiên."
                ) : (
                  "Choose the grain below to add the first columns."
                )
              ) : orderLines ? (
                <>
                  <strong>{vi ? "Khóa chính" : "Primary key"}</strong>
                  <code>{draft.grainCols.map((id) => id.split(".")[1]).join(" + ")}</code>
                  {draft.grainCols.length === 2
                    ? vi
                      ? " · Mã đơn lặp lại. Số dòng phân biệt hai mặt hàng trong đơn 1001."
                      : " · The order ID repeats. The line number distinguishes the two lines of order 1001."
                    : vi
                      ? " · Mỗi dòng hàng đã có mã riêng trong oltp_order_items."
                      : " · Each line already has its own ID in oltp_order_items."}
                </>
              ) : vi ? (
                "Chọn tên cột trên sơ đồ để xem nguồn, vai trò và giá trị mẫu."
              ) : (
                "Select a column name to see its origin, role and sample value."
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}
