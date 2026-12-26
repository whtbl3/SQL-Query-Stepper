import type { Table } from "../modeling/grade";
import type { HistoryPolicy } from "./scenarioModelingLab";
import type { BiText, DesignDecision, SampleTable } from "./scenariosData";

interface DimensionSource {
  source: string;
  columns?: Record<string, string>;
  lookup: string[];
  change?: { column: string; before: string; after: string };
}

interface ModelingDesign {
  dimensions: Record<string, DimensionSource>;
  sourceKeys: Record<string, string>;
  sourceLinks: Record<string, string>;
  otherFact: {
    source: string;
    key: string;
    measure: string;
    name: string;
    type: string;
    risk: BiText;
  };
  historySubject: BiText;
  eventTime: string;
}

export const MODELING_DESIGNS: Record<string, ModelingDesign> = {
  "ecommerce-platform": {
    eventTime: "oltp_orders.order_ts",
    sourceKeys: {
      oltp_orders: "order_id",
      oltp_order_items: "order_item_id",
      master_products: "product_id",
      master_customers: "customer_id",
    },
    sourceLinks: {
      "oltp_order_items.order_id": "oltp_orders.order_id",
      "oltp_order_items.product_id": "master_products.product_id",
      "oltp_orders.customer_id": "master_customers.customer_id",
    },
    dimensions: {
      "sf-products": {
        source: "master_products",
        lookup: ["oltp_order_items.product_id = master_products.product_id"],
        change: { column: "category", before: "Electronics", after: "Gaming Gear" },
      },
      "sf-customers": {
        source: "master_customers",
        lookup: ["oltp_orders.customer_id = master_customers.customer_id"],
        change: { column: "city", before: "Hanoi", after: "Da Nang" },
      },
      "sf-dates": {
        source: "oltp_orders",
        columns: {
          date_id: "YYYYMMDD(oltp_orders.order_ts)",
          full_date: "DATE(oltp_orders.order_ts)",
          year_month: "YEAR_MONTH(oltp_orders.order_ts)",
          quarter: "QUARTER(oltp_orders.order_ts)",
          is_weekend: "IS_WEEKEND(oltp_orders.order_ts)",
        },
        lookup: ["YYYYMMDD(oltp_orders.order_ts) = date_id"],
      },
    },
    otherFact: {
      source: "oltp_orders",
      key: "order_id",
      measure: "shipping_fee",
      name: "fact_order_shipping",
      type: "DECIMAL",
      risk: {
        vi: "Đơn 1001 có hai dòng hàng. Phí giao hàng 20 sẽ thành 40 nếu cộng từ fact dòng hàng.",
        en: "Order 1001 has two items. Summing its 20 shipping fee at item grain would yield 40.",
      },
    },
    historySubject: {
      vi: "danh mục sản phẩm và thành phố khách hàng",
      en: "product category and customer city",
    },
  },
  "clickstream-analytics": {
    eventTime: "raw_clickstream_events.event_ts",
    sourceKeys: { app_page_catalog: "page_id", app_conversions: "conversion_id" },
    sourceLinks: { "raw_clickstream_events.page_url": "app_page_catalog.url" },
    dimensions: {
      "cw-pages": {
        source: "app_page_catalog",
        lookup: ["raw_clickstream_events.page_url = app_page_catalog.url"],
        change: { column: "category", before: "pricing", after: "enterprise" },
      },
      "cw-users": {
        source: "raw_clickstream_events",
        columns: { user_id: "raw_clickstream_events.user_id (latest known per anonymous_id)" },
        lookup: ["raw_clickstream_events.anonymous_id = anonymous_id"],
      },
    },
    otherFact: {
      source: "app_conversions",
      key: "conversion_id",
      measure: "amount",
      name: "fact_conversions",
      type: "DECIMAL",
      risk: {
        vi: "Sự kiện 103 có hai lần chuyển đổi. Nối trực tiếp sẽ nhân đôi dòng sự kiện và làm sai số đếm.",
        en: "Event 103 has two conversions. A direct join duplicates the event and inflates event counts.",
      },
    },
    historySubject: { vi: "phân nhóm URL", en: "URL categories" },
  },
  "ride-hailing": {
    eventTime: "booking_time",
    sourceKeys: {
      oltp_trip_bookings: "trip_id",
      master_accounts: "account_id",
      oltp_trip_feedback: "feedback_id",
    },
    sourceLinks: {
      "oltp_trip_bookings.driver_id": "master_accounts.account_id",
      "oltp_trip_bookings.rider_id": "master_accounts.account_id",
      "oltp_trip_feedback.trip_id": "oltp_trip_bookings.trip_id",
    },
    dimensions: {
      "vr-drivers": {
        source: "master_accounts",
        columns: { driver_id: "master_accounts.account_id" },
        lookup: ["oltp_trip_bookings.driver_id = master_accounts.account_id [role = 'driver']"],
        change: { column: "vehicle_type", before: "Bike", after: "Sedan" },
      },
      "vr-riders": {
        source: "master_accounts",
        columns: { rider_id: "master_accounts.account_id" },
        lookup: ["oltp_trip_bookings.rider_id = master_accounts.account_id [role = 'rider']"],
      },
      "vr-locations": {
        source: "oltp_trip_bookings",
        columns: {
          location_id: "key(oltp_trip_bookings.city, zone_name)",
          zone_name: "oltp_trip_bookings.pickup_zone ∪ oltp_trip_bookings.dropoff_zone",
        },
        lookup: [
          "oltp_trip_bookings.(city, pickup_zone) = (city, zone_name)",
          "oltp_trip_bookings.(city, dropoff_zone) = (city, zone_name)",
        ],
      },
      "vr-mixed-trap": {
        source: "master_accounts",
        lookup: ["oltp_trip_bookings.driver_id = master_accounts.account_id"],
      },
    },
    otherFact: {
      source: "oltp_trip_feedback",
      key: "feedback_id",
      measure: "score",
      name: "fact_trip_feedback",
      type: "INT",
      risk: {
        vi: "Chuyến 101 có hai phản hồi. Nối trực tiếp sẽ nhân đôi dòng chuyến và tiền cước.",
        en: "Trip 101 has two feedback rows. A direct join duplicates the trip and its fare.",
      },
    },
    historySubject: { vi: "loại xe tài xế sử dụng", en: "the driver's vehicle type" },
  },
};

export const HISTORY_POLICIES: HistoryPolicy[] = ["scd2", "scd1", "static"];
export const HISTORY_LABELS: Record<HistoryPolicy, BiText> = {
  scd2: { vi: "SCD Type 2 · Giữ phiên bản", en: "SCD Type 2 · Version rows" },
  scd1: { vi: "SCD Type 1 · Ghi đè", en: "SCD Type 1 · Overwrite" },
  static: { vi: "Giữ nguyên giá trị đầu tiên", en: "Keep the initial value" },
};

const HISTORY_REASON: Record<HistoryPolicy, BiText> = {
  scd2: {
    vi: "Cấp surrogate key mới cho mỗi phiên bản. Fact tra đúng phiên bản theo thời điểm sự kiện.",
    en: "Give each version a new surrogate key. Resolve fact keys as of the event time.",
  },
  scd1: {
    vi: "Ghi đè khiến báo cáo cũ đọc thuộc tính mới.",
    en: "Overwriting makes historical reports read the new attribute.",
  },
  static: {
    vi: "Giữ giá trị ban đầu khiến ngay cả giao dịch mới cũng dùng thuộc tính cũ.",
    en: "Keeping the initial value makes new events use stale attributes.",
  },
};

export function historyDecision(scenarioId: string): DesignDecision {
  const subject = MODELING_DESIGNS[scenarioId].historySubject;
  return {
    id: `${scenarioId}-warehouse-history`,
    stepLabel: { vi: "Lịch sử dữ liệu", en: "Warehouse history" },
    prompt: {
      vi: `Khi ${subject.vi} thay đổi, báo cáo đã chốt phải giữ phân nhóm cũ, còn giao dịch mới dùng phân nhóm mới. Warehouse nên lưu thay đổi này thế nào?`,
      en: `When ${subject.en} change, closed reports must retain their old classification and new events must use the new one. How should the warehouse store this change?`,
    },
    options: HISTORY_POLICIES.map((policy) => ({
      text: HISTORY_LABELS[policy],
      why: HISTORY_REASON[policy],
    })),
    correct: 0,
    explanation: HISTORY_REASON.scd2,
    tradeoff: {
      vi: "Cần lưu ngày hiệu lực và bảo đảm mỗi thời điểm chỉ khớp một phiên bản cho mỗi khóa nghiệp vụ.",
      en: "Store validity intervals and ensure that only one version matches each business key at any given time.",
    },
  };
}

export function sourceDiagram(scenarioId: string, sources: SampleTable[]): Table[] {
  const { sourceKeys, sourceLinks } = MODELING_DESIGNS[scenarioId];
  return sources.map(({ name, columns, rows }) => ({
    name,
    columns: columns.map((column, i) => {
      const value = rows.find((row) => row[i] != null)?.[i];
      return {
        name: column,
        type: typeof value === "number" ? (Number.isInteger(value) ? "BIGINT" : "DECIMAL") : "TEXT",
        pk: sourceKeys[name] === column,
        ref: sourceLinks[`${name}.${column}`],
      };
    }),
  }));
}

export function dimensionColumnSource(feed: DimensionSource, column: string): string {
  return feed.columns?.[column] ?? `${feed.source}.${column}`;
}
