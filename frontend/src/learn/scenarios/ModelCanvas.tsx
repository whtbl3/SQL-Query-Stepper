import "./mappingCanvas.css";

import {
  type ModelMeasureDraft,
  type RowData,
  type ScenarioModelDraft,
  type ScenarioModelingLabSpec,
  evaluateMeasureFormula,
  measureRows,
} from "./scenarioModelingLab";

const metrics: Record<string, [string, string, string, string]> = {
  units_sold: [
    "Số lượng đặt",
    "Units ordered",
    "Lấy số lượng trên từng dòng hàng, kể cả đơn bị hủy.",
    "Count the units on every line, including cancelled orders.",
  ],
  net_revenue: [
    "Doanh thu thực thu",
    "Net revenue",
    "Đơn hoàn tất lấy số lượng nhân đơn giá lúc mua. Đơn hủy hoặc hoàn tiền ghi 0.",
    "Multiply quantity by the selling price for completed orders. Record zero for cancellations and refunds.",
  ],
  is_pricing_view: [
    "Lượt vào nhóm trang giá",
    "Pricing events",
    "Mỗi sự kiện thuộc nhóm pricing ghi 1. Nhóm khác ghi 0.",
    "Give each pricing event a value of 1 and every other event 0.",
  ],
  upgrade_revenue: [
    "Doanh thu nâng cấp",
    "Upgrade revenue",
    "Gom tiền nâng cấp theo sự kiện trước khi nối. Sự kiện chưa chuyển đổi ghi 0.",
    "Combine upgrade amounts per event before joining. Record zero for events without a conversion.",
  ],
  is_completed: [
    "Số chuyến hoàn tất",
    "Completed trips",
    "Chuyến hoàn tất ghi 1, chuyến bị hủy ghi 0.",
    "Count a completed trip as 1 and a cancellation as 0.",
  ],
  completed_fare: [
    "Cước thực thu",
    "Collected fare",
    "Chỉ lấy tiền của chuyến hoàn tất. Chuyến bị hủy ghi 0.",
    "Keep the fare for completed trips and zero for cancelled trips.",
  ],
  rider_rating: [
    "Điểm khách chấm",
    "Rider rating",
    "Chỉ lấy điểm do khách chấm. Bỏ qua chuyến chưa có điểm khi tính trung bình.",
    "Average only rider scores. Leave unrated trips out of the average.",
  ],
};

function calculation(name: string, row: RowData, vi: boolean) {
  const order = row["oltp_orders.status"];
  const trip = row["oltp_trip_bookings.status"];
  const role = row["oltp_trip_feedback.author_role"];
  switch (name) {
    case "units_sold":
      return `quantity = ${row["oltp_order_items.quantity"]}`;
    case "net_revenue":
      return order === "completed"
        ? `${row["oltp_order_items.quantity"]} × ${row["oltp_order_items.unit_price"]}`
        : order;
    case "is_pricing_view":
      return row["app_page_catalog.category"];
    case "upgrade_revenue":
      return row["app_conversions.amount"] == null
        ? vi
          ? "Chưa nâng cấp"
          : "No upgrade"
        : `amount = ${row["app_conversions.amount"]}`;
    case "is_completed":
      return trip;
    case "completed_fare":
      return trip === "completed" ? `fare = ${row["oltp_trip_bookings.fare"]}` : trip;
    case "rider_rating":
      return role === "rider" ? `rider · ${row["oltp_trip_feedback.score"]}` : (role ?? "—");
  }
}

export function MetricChoices({
  spec,
  draft,
  lang,
  toggle,
  focus,
  setFocus,
}: {
  spec: ScenarioModelingLabSpec;
  draft: ScenarioModelDraft;
  lang: "vi" | "en";
  toggle: (m: ModelMeasureDraft) => void;
  focus: string;
  setFocus: (name: string) => void;
}) {
  const vi = lang === "vi";
  const choices = spec.sampleSolution.measures;
  const selected = choices.find((m) => m.name === focus) ?? choices[0];
  const mapped = draft.measures.find((m) => m.formula === selected.formula);
  const grain = draft.grainCols;
  const grainLabel = grain.map((id) => id.split(".")[1]).join(" / ");
  const avg = selected.additivity === "non_additive";
  let sum = 0;
  let count = 0;
  const samples = measureRows(spec.scenarioId).map((row) => {
    const result = evaluateMeasureFormula(selected.formula, row);
    const value = result.ok ? result.value : null;
    if (value !== null) {
      sum += value;
      count++;
    }
    return {
      row,
      value,
      running: !count ? "—" : Number((avg ? sum / count : sum).toFixed(2)),
    };
  });
  return (
    <div className="mc-measures">
      <h2 className="sc-mod-title">{vi ? "Bạn cần đo gì?" : "What do you want to measure?"}</h2>
      <div className="mc-metrics">
        {choices.map((m) => (
          <button
            type="button"
            key={m.name}
            aria-pressed={selected === m}
            onClick={() => setFocus(m.name)}
          >
            {metrics[m.name][vi ? 0 : 1]}
            {draft.measures.some((item) => item.formula === m.formula) && " ✓"}
          </button>
        ))}
      </div>
      <p>{metrics[selected.name][vi ? 2 : 3]}</p>
      <div className="sc-metric-source">
        <code>{selected.formula}</code> → <code>{mapped?.name || selected.name}</code>
      </div>
      <button type="button" className="btn btn-small" onClick={() => toggle(selected)}>
        {mapped ? (vi ? "Gỡ khỏi fact" : "Remove from fact") : vi ? "Thêm vào fact" : "Add to fact"}{" "}
        · {mapped?.name || selected.name}
      </button>
      <div className="mc-calc">
        <table>
          <thead>
            <tr>
              <th>{grainLabel}</th>
              <th>{vi ? "Cách tính" : "Calculation"}</th>
              <th>{vi ? "Giá trị" : "Value"}</th>
              <th>{avg ? (vi ? "TB lũy kế" : "Run. avg") : vi ? "Cộng dồn" : "Running sum"}</th>
            </tr>
          </thead>
          <tbody>
            {samples.map(({ row, value, running }) => (
              <tr key={String(row[spec.sampleSolution.grainCols[0]])}>
                <td>{grain.map((id) => row[id]).join(" / ")}</td>
                <td>{calculation(selected.name, row, vi)}</td>
                <td>{value ?? "—"}</td>
                <td>{running}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div className="mc-total">
          <span>
            {avg
              ? vi
                ? "Trung bình các điểm có giá trị"
                : "Average of rated trips"
              : vi
                ? "Tổng các dòng"
                : "Sum across rows"}
          </span>
          <strong>
            {avg ? `${sum} ÷ ${count} = ` : ""}
            {samples.at(-1)?.running}
          </strong>
        </div>
      </div>
    </div>
  );
}
