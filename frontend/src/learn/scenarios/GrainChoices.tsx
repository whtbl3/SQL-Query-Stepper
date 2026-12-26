import { columnOrigin } from "./columnOrigin";
import {
  SCENARIO_MODELING_LABS,
  type ScenarioModelDraft,
  cleanTableName,
} from "./scenarioModelingLab";
import type { EndToEndScenario } from "./scenariosData";

type GrainOption = { label: [string, string]; columns: string[] };
const orderLine = ["oltp_order_items.order_id", "oltp_order_items.line_no"];
const itemId = ["oltp_order_items.order_item_id"];
const choices: Record<string, GrainOption[]> = {
  "ecommerce-platform": [
    { label: ["Một dòng hàng trong đơn", "One row per order line"], columns: orderLine },
    { label: ["Một đơn hàng", "One row per order"], columns: ["oltp_orders.order_id"] },
    { label: ["Một sản phẩm", "One row per product"], columns: ["oltp_order_items.product_id"] },
  ],
  "clickstream-analytics": [
    { label: ["Một sự kiện", "One row per event"], columns: ["raw_clickstream_events.event_id"] },
    {
      label: ["Một khách truy cập", "One row per visitor"],
      columns: ["raw_clickstream_events.anonymous_id"],
    },
    {
      label: ["Một lượt chuyển đổi", "One row per conversion"],
      columns: ["app_conversions.conversion_id"],
    },
  ],
  "ride-hailing": [
    { label: ["Một chuyến xe", "One row per trip"], columns: ["oltp_trip_bookings.trip_id"] },
    { label: ["Một tài xế", "One row per driver"], columns: ["oltp_trip_bookings.driver_id"] },
    {
      label: ["Một lượt đánh giá", "One row per rating"],
      columns: ["oltp_trip_feedback.feedback_id"],
    },
  ],
};

export function GrainChoices({
  scenario,
  draft,
  lang,
  change,
  inspect,
}: {
  scenario: EndToEndScenario;
  draft: ScenarioModelDraft;
  lang: "vi" | "en";
  change: (cols: string[], sku: boolean) => void;
  inspect: (table: string, column: string) => void;
}) {
  const vi = lang === "vi";
  const ecommerce = scenario.id === "ecommerce-platform";
  const same = (cols: string[]) =>
    cols.length === draft.grainCols.length && cols.every((k) => draft.grainCols.includes(k));
  const line = ecommerce && (same(orderLine) || same(itemId));
  const prompt = {
    "ecommerce-platform": vi
      ? "Để tính doanh thu theo sản phẩm, mỗi dòng fact cần ghi nhận gì?"
      : "To report revenue by product, what should one fact row represent?",
    "ride-hailing": vi
      ? "Để tính đúng tiền cước mỗi chuyến, một dòng fact cần ghi nhận gì?"
      : "To count each fare once, what should one fact row represent?",
    "clickstream-analytics": vi
      ? "Để đếm lượt tương tác trên trang, mỗi dòng fact cần ghi nhận gì?"
      : "To count page interactions, what should one fact row represent?",
  }[scenario.id];
  const table = cleanTableName(
    draft.factName,
    SCENARIO_MODELING_LABS[scenario.id].grainStep.defaultFactPlaceholder,
  );
  const mapped = [
    ...draft.grainCols.map((id) => id.split(".")[1]),
    ...(draft.includeProductSku ? ["product_sku"] : []),
  ];
  return (
    <>
      <fieldset className="grain-options">
        <legend>{prompt}</legend>
        {choices[scenario.id].map(({ label, columns }) => (
          <label key={label[1]}>
            <input
              type="radio"
              name="grain"
              checked={same(columns) || (columns === orderLine && line)}
              onChange={() => change(columns, columns === orderLine)}
            />
            {label[vi ? 0 : 1]}
          </label>
        ))}
      </fieldset>
      {line && (
        <>
          <fieldset className="grain-options">
            <legend>{vi ? "Khóa chính của dòng hàng" : "Order line primary key"}</legend>
            {[orderLine, itemId].map((cols) => (
              <label key={cols[0]}>
                <input
                  type="radio"
                  name="line-key"
                  checked={same(cols)}
                  onChange={() => change(cols, !!draft.includeProductSku)}
                />
                <code>{cols.map((c) => c.split(".")[1]).join(" + ")}</code>
              </label>
            ))}
          </fieldset>
          <label className="grain-sku">
            <input
              type="checkbox"
              checked={!!draft.includeProductSku}
              onChange={(e) => change(draft.grainCols, e.target.checked)}
            />
            {vi ? "Giữ" : "Keep"} <code>product_sku</code>{" "}
            {vi
              ? "từ master_products để tra mã hàng. SKU có thể lặp trong một đơn."
              : "from master_products for reference. A SKU can repeat within an order."}
          </label>
        </>
      )}
      {mapped.length > 0 && (
        <div className="grain-fields">
          {mapped.map((column) => {
            const origin = columnOrigin(scenario, draft, table, column, lang);
            return (
              <button key={column} type="button" onClick={() => inspect(table, column)}>
                <span>
                  <code>{column}</code> <small>{origin.role}</small>
                </span>
                <span>
                  <code>{origin.source}</code>
                  {origin.explanation}
                </span>
              </button>
            );
          })}
        </div>
      )}
    </>
  );
}
