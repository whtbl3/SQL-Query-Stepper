import { MODELING_DESIGNS, dimensionColumnSource } from "./scenarioModelingDesign";
import {
  SCENARIO_MODELING_LABS,
  type ScenarioModelDraft,
  cleanTableName,
  evaluateMeasureFormula,
  measureRows,
  previewCanvasTables,
} from "./scenarioModelingLab";
import type { EndToEndScenario } from "./scenariosData";

export interface ColumnOrigin {
  source: string;
  role: string;
  explanation: string;
  sample?: string;
}

const notes: Record<string, [string, string]> = {
  order_item_id: [
    "Mã dòng hàng duy nhất trong hệ thống bán hàng. Một đơn có thể có nhiều mã dòng.",
    "Identifies a single sales line. One order can have many line IDs.",
  ],
  shipping_fee: [
    "Phí giao hàng tính một lần cho mỗi đơn. Nếu lặp trên từng dòng hàng, tổng phí sẽ tăng sai.",
    "Shipping is charged once per order. Repeating it on every sales line overstates shipping totals.",
  ],
  category: [
    "Nhóm dùng để phân tích tại thời điểm giao dịch. Lưu phiên bản khi danh mục thay đổi để bảo toàn báo cáo cũ.",
    "Group by the category in effect at event time. Version category changes to preserve historical reports.",
  ],
  city: ["Dùng thành phố để nhóm kết quả theo địa lý.", "Group results geographically by city."],
  vehicle_type: [
    "Loại xe có thể đổi theo thời gian. Giữ phiên bản để ghi nhận đúng xe của tài xế khi đặt chuyến.",
    "Vehicle type can change. Preserve versions to report the driver’s vehicle at booking time.",
  ],
  user_id: [
    "Tài khoản xác định sau khi đăng nhập. Giữ anonymous_id để tra cả các sự kiện trước đó.",
    "Account known after login. Retain anonymous_id to connect earlier events.",
  ],
  order_id: [
    "Mã đơn lặp lại trên từng dòng hàng. Đơn 1001 có hai dòng nên chỉ dùng mã đơn sẽ gộp mất chi tiết.",
    "An order ID repeats on its lines. Grouping by order alone would merge the two lines of order 1001.",
  ],
  line_no: [
    "Số thứ tự dòng bắt đầu lại trong mỗi đơn. Ghép với order_id để phân biệt từng dòng hàng.",
    "Line numbers restart in each order. Pair with order_id to identify a single line.",
  ],
  product_sku: [
    "SKU nhận diện mặt hàng trong danh mục. Một SKU có thể xuất hiện ở nhiều dòng, kể cả trong cùng một đơn.",
    "The SKU identifies an item in the catalog. The same SKU can appear on multiple lines, even within one order.",
  ],
  product_id: [
    "Mã sản phẩm dùng để tra SKU và danh mục. Nhiều dòng hàng có thể trỏ đến cùng sản phẩm.",
    "Use the product ID to look up SKU and category. Multiple order lines can reference one product.",
  ],
  customer_id: [
    "Tra người đặt đơn để nhóm doanh thu theo khách hàng hoặc thành phố.",
    "Identify the buyer to group revenue by customer or city.",
  ],
  list_price: [
    "Giá niêm yết có thể đổi. Dùng unit_price trên dòng hàng để tính doanh thu lúc bán.",
    "The list price can change. Use the line’s unit_price to calculate revenue at sale time.",
  ],
  quantity: [
    "Số đơn vị trên dòng hàng. Nhân với đơn giá để tính thành tiền.",
    "Units on the order line. Multiply by the transaction price to calculate the line amount.",
  ],
  unit_price: [
    "Đơn giá tại lúc bán, giữ nguyên khi giá niêm yết thay đổi.",
    "The unit price at sale time stays fixed when the catalog price changes.",
  ],
  order_ts: [
    "Thời điểm đặt đơn để xác định ngày báo cáo và tra phiên bản dimension.",
    "Use the order timestamp for the reporting date and the dimension version.",
  ],
  updated_at: [
    "Thời điểm cập nhật gần nhất, dùng để nhận biết cả các đơn hoàn tiền trễ.",
    "The latest change timestamp captures late refunds as well as new orders.",
  ],
  event_id: [
    "Mã của một sự kiện. Khi SDK gửi lại, giữ một dòng cho cùng event_id.",
    "Identifies one event. Retain one copy of each event_id when the SDK retries.",
  ],
  anonymous_id: [
    "Nối các tương tác của cùng khách trước khi biết user_id.",
    "Links a visitor’s events before user_id becomes known.",
  ],
  trigger_event_id: [
    "Nhiều chuyển đổi có thể phát sinh từ cùng một sự kiện.",
    "More than one conversion can originate from the same event.",
  ],
  trip_id: [
    "Một chuyến có thể có nhiều phản hồi. Chỉ ghi cước một lần cho mỗi chuyến.",
    "A trip can have multiple feedback entries. Record its fare once per trip.",
  ],
  score: [
    "Lọc author_role = 'rider' khi tính điểm tài xế. Bỏ qua điểm còn thiếu.",
    "Filter on author_role = 'rider' for driver ratings. Exclude missing scores.",
  ],
  valid_from: [
    "Thời điểm bắt đầu hiệu lực, bao gồm cả mốc này.",
    "This version applies starting at this instant, inclusive.",
  ],
  valid_to: [
    "Thời điểm kết thúc hiệu lực. Giao dịch tại đúng mốc này dùng phiên bản tiếp theo.",
    "This version expires at this instant. Events on the boundary use the next version.",
  ],
  is_current: [
    "Đánh dấu phiên bản hiện hành. Báo cáo lịch sử cần tra theo thời điểm giao dịch.",
    "Marks the current version. Historical reporting requires an event-time lookup.",
  ],
};

function sample(scenario: EndToEndScenario, source: string, feedId?: string) {
  const [name, field] = source.split(".");
  const table = scenario.sourceTables.find((t) => t.name === name);
  if (!table) return;
  const index = table.columns.indexOf(field);
  const role = feedId === "vr-drivers" ? "driver" : feedId === "vr-riders" ? "rider" : null;
  const value = table.rows.find(
    (row) => row[index] != null && (!role || row[table.columns.indexOf("role")] === role),
  )?.[index];
  return value == null ? undefined : String(value);
}

/** Resolve the displayed column, including renamed tables. A null draft inspects the raw ERD. */
export function columnOrigin(
  scenario: EndToEndScenario,
  draft: ScenarioModelDraft | null,
  tableName: string,
  columnName: string,
  lang: "vi" | "en",
): ColumnOrigin {
  const design = MODELING_DESIGNS[scenario.id];
  const spec = SCENARIO_MODELING_LABS[scenario.id];
  const t = (vi: string, en: string) => (lang === "vi" ? vi : en);
  const note = notes[columnName]?.[lang === "vi" ? 0 : 1];
  const qualified = `${tableName}.${columnName}`;
  const pk = t("PK · Khóa chính", "PK · Primary key");
  const fk = t("FK · Khóa ngoại", "FK · Foreign key");
  const measure = t("Số đo", "Measure");
  const attribute = t("Thuộc tính", "Attribute");
  const other = design.otherFact;

  if (!draft) {
    const link = design.sourceLinks[qualified];
    const table = scenario.sourceTables.find((s) => s.name === tableName);
    const key = design.sourceKeys[tableName] === columnName;
    const detail =
      note ??
      (qualified === `${other.source}.${other.measure}`
        ? other.risk[lang]
        : (table?.role[lang] ?? ""));
    return {
      source: qualified,
      role: key ? pk : link ? fk : attribute,
      explanation: link ? `${t("Nối với", "Joins to")} ${link}. ${detail}` : detail,
      sample: sample(scenario, qualified),
    };
  }
  const tables = previewCanvasTables(spec, draft);
  const position = tables.findIndex((table) => table.name === tableName);
  const table = tables[position];
  const column = table?.columns.find((c) => c.name === columnName);
  const dims = draft.dimensions.filter((dim) => design.dimensions[dim.feedId]);

  if (position === 0) {
    if (column?.ref) {
      const ref = column.ref;
      const index = tables.findIndex((tab) => ref.startsWith(`${tab.name}.`));
      const dim = dims[index - 1];
      if (dim) {
        const feed = design.dimensions[dim.feedId];
        const lookup = feed.lookup[columnName.startsWith("dropoff_") ? 1 : 0] ?? feed.lookup[0];
        const asOf = dim.lookup === "as-of" || (dim.lookup === undefined && dim.history === "scd2");
        const temporal = asOf
          ? dim.history === "scd2"
            ? ` ${t("Chọn phiên bản thỏa", "Match the version where")} valid_from ≤ ${design.eventTime} < valid_to.`
            : t(
                "Ở bước 8, chọn SCD Type 2 để thêm valid_from và valid_to cho phép tra theo thời điểm.",
                "Choose SCD Type 2 in step 8 to add valid_from and valid_to for the as-of lookup.",
              )
          : "";
        return {
          source: `${lookup} → ${ref}`,
          role: column.pk ? "PK + FK" : fk,
          explanation:
            t(
              `Mỗi dòng fact phải trỏ tới đúng một dòng trong ${tables[index].name}.`,
              `Each fact row must reference exactly one row in ${tables[index].name}.`,
            ) + temporal,
        };
      }
    }
    const grain = draft.grainCols.find((id) => id.endsWith(`.${columnName}`));
    if (grain) {
      const keys = draft.grainCols.map((id) => id.split(".").at(-1));
      const compound = keys.length > 1;
      return {
        source: grain,
        role: compound ? t("PK · Khóa ghép", "PK · Composite key") : pk,
        explanation: [
          compound ? `(${keys.join(", ")})` : "",
          note ?? spec.grainStep.availableColumns.find((col) => col.id === grain)?.note[lang],
        ]
          .filter(Boolean)
          .join(" "),
        sample: sample(scenario, grain),
      };
    }
    const item = draft.measures.find(
      (m) => m.formula.trim() && cleanTableName(m.name, "measure") === columnName,
    );
    if (item) {
      const result = evaluateMeasureFormula(item.formula, measureRows(scenario.id)[0]);
      return {
        source: item.formula,
        role: measure,
        explanation: !result.ok
          ? result.error[lang]
          : item.additivity === "additive"
            ? t(
                "Tính trên từng dòng fact rồi cộng các giá trị trong nhóm.",
                "Calculate each fact row, then sum the values in each group.",
              )
            : item.additivity === "semi_additive"
              ? t(
                  "Chỉ cộng theo các chiều phù hợp với số đo.",
                  "Sum only across dimensions for which this measure is additive.",
                )
              : t(
                  "Tính lại ở cấp báo cáo. Với điểm đánh giá, lấy trung bình các điểm có giá trị.",
                  "Recalculate at report grain. For ratings, average the non-null scores.",
                ),
        sample: result.ok ? String(result.value ?? "NULL") : undefined,
      };
    }
    if (columnName === "product_sku" && design.dimensions["sf-products"]) {
      const source = "master_products.product_sku";
      return {
        source,
        role: t("Mã hàng · SKU", "Product code · SKU"),
        explanation: `${design.dimensions["sf-products"].lookup[0]}. ${note}`,
        sample: sample(scenario, source),
      };
    }
    if (columnName === "order_id") {
      const source = "oltp_order_items.order_id";
      return {
        source,
        role: t("Mã đơn hàng", "Order identifier"),
        explanation: note,
        sample: sample(scenario, source),
      };
    }
  }
  if (tableName === other.name || (position === 0 && columnName === other.measure)) {
    const source = `${other.source}.${columnName}`;
    return {
      source,
      role: column?.pk ? pk : columnName === other.measure ? measure : attribute,
      explanation: other.risk[lang],
      sample: sample(scenario, source),
    };
  }
  const dim = dims[position - 1];
  if (dim) {
    const from = design.dimensions[dim.feedId];
    const feed = spec.dimensionStep.feeds.find((f) => f.id === dim.feedId);
    const key = feed?.columns.find((c) => c.pk)?.name ?? feed?.fkName ?? columnName;
    const generated = t("Kho dữ liệu tự sinh", "Generated by the warehouse");
    if (column?.pk && dim.useSurrogateKey) {
      return {
        source: `${generated} · ${dimensionColumnSource(from, key)}`,
        role: t("PK · Khóa thay thế", "PK · Surrogate key"),
        explanation:
          dim.history === "scd2"
            ? t(
                `Cùng ${key} có thể có nhiều phiên bản. Mỗi phiên bản nhận một ${columnName} riêng để fact giữ đúng lịch sử.`,
                `A single ${key} can have multiple versions. Assign each version a distinct ${columnName} to preserve fact history.`,
              )
            : t(
                `Mỗi dòng nhận một mã riêng. Giữ ${key} để đối chiếu với nguồn.`,
                `Assign a key to each row. Retain ${key} for source lookups.`,
              ),
      };
    }
    if (["valid_from", "valid_to", "is_current"].includes(columnName))
      return { source: generated, role: "SCD Type 2", explanation: note };
    const source = dimensionColumnSource(from, columnName);
    const business = columnName === key;
    const description = feed?.description[lang].replaceAll("`", "") ?? "";
    return {
      source,
      role: business
        ? column?.pk
          ? pk
          : t("BK · Khóa nghiệp vụ", "BK · Business key")
        : attribute,
      explanation: business
        ? t(
            `Định danh nghiệp vụ dùng khi nạp dữ liệu. ${from.lookup[0]}.`,
            `Business identifier used during loading. ${from.lookup[0]}.`,
          )
        : (note ?? description),
      sample: sample(scenario, source, dim.feedId),
    };
  }
  return { source: qualified, role: attribute, explanation: note ?? "" };
}
