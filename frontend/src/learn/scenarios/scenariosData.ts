import { hrefOf } from "../router";
import type { UnifiedKind } from "../unifiedProgress";

export interface ScenarioTask {
  kind: UnifiedKind;
  id: string;
  title: { vi: string; en: string };
  note: { vi: string; en: string };
  href: string;
  badge?: string;
}

export interface ScenarioStage {
  id: "design" | "modeling" | "coding" | "qa";
  label: { vi: string; en: string };
  summary: { vi: string; en: string };
  tasks: ScenarioTask[];
}

export interface EndToEndScenario {
  id: string;
  domain: { vi: string; en: string };
  level: "Middle" | "Senior";
  minutes: number;
  title: { vi: string; en: string };
  summary: { vi: string; en: string };
  stack: string[];
  stages: ScenarioStage[];
}

export const END_TO_END_SCENARIOS: EndToEndScenario[] = [
  {
    id: "ecommerce-platform",
    domain: { vi: "E-Commerce", en: "E-Commerce" },
    level: "Senior",
    minutes: 60,
    title: {
      vi: "Nền tảng đơn hàng & doanh thu E-Commerce",
      en: "E-Commerce Order & Revenue Platform",
    },
    summary: {
      vi: "Đi trọn vòng phỏng vấn cho sàn thương mại điện tử: từ pipeline CDC 500 GB/ngày đến Star Schema, truy vấn chống fanout doanh thu và câu hỏi đối soát.",
      en: "Complete interview loop for an e-commerce platform: 500 GB/day CDC pipeline, Star Schema modeling, fanout-safe revenue SQL, and reconciliation Q&A.",
    },
    stack: ["PostgreSQL", "CDC", "Iceberg", "Star Schema", "SQL"],
    stages: [
      {
        id: "design",
        label: { vi: "1. System Design", en: "1. System Design" },
        summary: {
          vi: "Chốt kiến trúc ingestion, idempotency và độ trễ dashboard theo giờ.",
          en: "Design ingestion, idempotent writes, and hourly revenue dashboard freshness.",
        },
        tasks: [
          {
            kind: "system",
            id: "sys-cs-case-orders",
            title: {
              vi: "Dashboard doanh thu cập nhật mỗi giờ",
              en: "Hourly revenue dashboard pipeline",
            },
            note: { vi: "Case thiết kế rẽ nhánh · Senior", en: "Branching design case · Senior" },
            href: hrefOf({
              name: "system",
              section: "roadmap",
              item: "cases",
              tab: "cases",
              q: "sys-cs-case-orders",
            }),
            badge: "Case",
          },
          {
            kind: "system",
            id: "sys-idem-order-pipeline",
            title: {
              vi: "Pipeline đơn hàng từ CDC, 500 GB mỗi ngày",
              en: "Idempotent 500 GB/day CDC order pipeline",
            },
            note: { vi: "Pattern Idempotency · Senior", en: "Idempotency case · Senior" },
            href: hrefOf({
              name: "system",
              section: "pattern",
              item: "idempotency",
              tab: "cases",
              q: "sys-idem-order-pipeline",
            }),
            badge: "Case",
          },
        ],
      },
      {
        id: "modeling",
        label: { vi: "2. Data Modeling", en: "2. Data Modeling" },
        summary: {
          vi: "Thiết kế Star Schema chốt grain dòng hàng và vòng đời đơn hàng.",
          en: "Model the order-line grain Star Schema and full order lifecycle events.",
        },
        tasks: [
          {
            kind: "modeling",
            id: "ecommerce-star",
            title: { vi: "E-Commerce Star Schema", en: "E-Commerce Star Schema" },
            note: {
              vi: "Vẽ ERD / Fact & Dimension tự chấm",
              en: "Interactive Star Schema diagram",
            },
            href: hrefOf({ name: "practice", area: "modeling", item: "ecommerce-star" }),
            badge: "Star Schema",
          },
          {
            kind: "modeling",
            id: "event-order-lifecycle",
            title: { vi: "Order Lifecycle Events", en: "Order Lifecycle Events" },
            note: {
              vi: "Theo dõi trạng thái tạo → thanh toán → hoàn tiền",
              en: "Track placed → paid → refunded states",
            },
            href: hrefOf({ name: "practice", area: "modeling", item: "event-order-lifecycle" }),
            badge: "Event Model",
          },
        ],
      },
      {
        id: "coding",
        label: { vi: "3. SQL / PySpark", en: "3. SQL / PySpark" },
        summary: {
          vi: "Viết query tính doanh thu sạch, xếp hạng sản phẩm và tránh bẫy join fanout.",
          en: "Write revenue aggregation, product ranking, and fanout-safe reconciliation queries.",
        },
        tasks: [
          {
            kind: "interview",
            id: "paid-revenue",
            title: { vi: "Doanh thu đơn đã thanh toán", en: "Revenue from paid orders" },
            note: { vi: "Aggregation · Easy", en: "Aggregation · Easy" },
            href: hrefOf({ name: "practice", area: "interviews", item: "paid-revenue" }),
            badge: "SQL",
          },
          {
            kind: "interview",
            id: "qa-top-selling-product",
            title: { vi: "Sản phẩm dẫn đầu năm 2025", en: "Top-selling product of the year" },
            note: { vi: "Amazon · Medium", en: "Amazon · Medium" },
            href: hrefOf({ name: "practice", area: "interviews", item: "qa-top-selling-product" }),
            badge: "SQL",
          },
          {
            kind: "interview",
            id: "qa-join-fanout",
            title: {
              vi: "Đối chiếu tiền hàng và tiền thanh toán",
              en: "Order vs payment reconciliation (join fanout)",
            },
            note: { vi: "Booking.com · Medium", en: "Booking.com · Medium" },
            href: hrefOf({ name: "practice", area: "interviews", item: "qa-join-fanout" }),
            badge: "SQL",
          },
        ],
      },
      {
        id: "qa",
        label: { vi: "4. DE Q&A", en: "4. DE Q&A" },
        summary: {
          vi: "Chốt phản xạ trả lời phỏng vấn về grain đơn hàng, SCD và đối soát dữ liệu.",
          en: "Practice concise verbal answers on order grain, SCD history, and pipeline reconciliation.",
        },
        tasks: [
          {
            kind: "qa",
            id: "ecommerce-grain",
            title: {
              vi: "Thiết kế bảng đơn hàng để tính doanh thu theo sản phẩm",
              en: "Designing order tables for product-level revenue",
            },
            note: { vi: "Microsoft · Modeling", en: "Microsoft · Modeling" },
            href: hrefOf({ name: "practice", area: "interview-reports" }),
            badge: "Q&A",
          },
          {
            kind: "qa",
            id: "star-schema-scd",
            title: {
              vi: "Mô hình sao + SCD để phân tích lịch sử khi dữ liệu lớn",
              en: "Star schema & SCD for historical analytics at scale",
            },
            note: { vi: "Google · Modeling", en: "Google · Modeling" },
            href: hrefOf({ name: "practice", area: "interview-reports" }),
            badge: "Q&A",
          },
          {
            kind: "qa",
            id: "reconciliation",
            title: {
              vi: "Chứng minh pipeline đã nạp đúng và đủ dữ liệu",
              en: "Proving a pipeline loaded complete and accurate data",
            },
            note: { vi: "Microsoft · Data Quality", en: "Microsoft · Data Quality" },
            href: hrefOf({
              name: "system",
              section: "pattern",
              item: "data-quality",
              tab: "interview",
              q: "reconciliation",
            }),
            badge: "Q&A",
          },
        ],
      },
    ],
  },
  {
    id: "clickstream-analytics",
    domain: { vi: "Clickstream", en: "Clickstream" },
    level: "Senior",
    minutes: 55,
    title: {
      vi: "Clickstream thời gian thực & phân tích phiên người dùng",
      en: "Real-Time Clickstream & Session Analytics",
    },
    summary: {
      vi: "Xây hệ thống thu thập sự kiện web/app hàng triệu người dùng: cân bằng Kafka/Flink và batch hằng đêm, thiết kế event model, chia session và retention.",
      en: "End-to-end clickstream loop: near-real-time Kafka/Flink & nightly Spark architecture, event modeling, deduplication & sessionization SQL, and streaming Q&A.",
    },
    stack: ["Kafka", "Flink", "Spark", "Event Model", "Window SQL"],
    stages: [
      {
        id: "design",
        label: { vi: "1. System Design", en: "1. System Design" },
        summary: {
          vi: "Chọn kiến trúc streaming 15 phút và tối ưu job batch clickstream hằng đêm.",
          en: "Balance 15-minute session freshness with reliable nightly clickstream batch jobs.",
        },
        tasks: [
          {
            kind: "system",
            id: "sys-cs-case-clickstream",
            title: {
              vi: "Bảng session cập nhật trong 15 phút",
              en: "Session table updated within 15 minutes",
            },
            note: { vi: "Case thiết kế · Senior", en: "Design case · Senior" },
            href: hrefOf({
              name: "system",
              section: "roadmap",
              item: "cases",
              tab: "cases",
              q: "sys-cs-case-clickstream",
            }),
            badge: "Case",
          },
          {
            kind: "system",
            id: "sys-bt-case-clickstream",
            title: {
              vi: "Thiết kế job clickstream hằng đêm",
              en: "Nightly clickstream batch job design",
            },
            note: { vi: "Batch · Senior", en: "Batch · Senior" },
            href: hrefOf({
              name: "system",
              section: "roadmap",
              item: "batch",
              tab: "cases",
              q: "sys-bt-case-clickstream",
            }),
            badge: "Case",
          },
        ],
      },
      {
        id: "modeling",
        label: { vi: "2. Data Modeling", en: "2. Data Modeling" },
        summary: {
          vi: "Thiết kế lược đồ sự kiện mở rộng được và bảng hoạt động người dùng.",
          en: "Design extensible event-tracking and daily user-activity schemas.",
        },
        tasks: [
          {
            kind: "modeling",
            id: "event-tracking",
            title: { vi: "Event Tracking Schema", en: "Event Tracking Schema" },
            note: { vi: "Mô hình hóa luồng click/view", en: "Model raw click & page-view events" },
            href: hrefOf({ name: "practice", area: "modeling", item: "event-tracking" }),
            badge: "Event Model",
          },
          {
            kind: "modeling",
            id: "event-user-activity",
            title: { vi: "User Activity Analytics", en: "User Activity Analytics" },
            note: { vi: "Phục vụ DAU, session & retention", en: "Serve DAU, session & retention" },
            href: hrefOf({ name: "practice", area: "modeling", item: "event-user-activity" }),
            badge: "Analytics",
          },
        ],
      },
      {
        id: "coding",
        label: { vi: "3. SQL / PySpark", en: "3. SQL / PySpark" },
        summary: {
          vi: "Khử trùng sự kiện gửi lặp, chia phiên theo khoảng nghỉ 30 phút và tính D1 retention.",
          en: "Deduplicate retried events, sessionize by inactivity gap, and compute next-day retention.",
        },
        tasks: [
          {
            kind: "interview",
            id: "deduplicate-events",
            title: { vi: "Khử trùng theo khóa nghiệp vụ", en: "Deduplicate business events" },
            note: { vi: "Data quality · Easy", en: "Data quality · Easy" },
            href: hrefOf({ name: "practice", area: "interviews", item: "deduplicate-events" }),
            badge: "SQL",
          },
          {
            kind: "interview",
            id: "activity-sessions",
            title: { vi: "Chia phiên theo khoảng nghỉ", en: "Sessionize activity gaps" },
            note: { vi: "Window functions · Hard", en: "Window functions · Hard" },
            href: hrefOf({ name: "practice", area: "interviews", item: "activity-sessions" }),
            badge: "SQL",
          },
          {
            kind: "interview",
            id: "day-one-retention",
            title: { vi: "Retention đúng ngày kế tiếp", en: "Exact next-day retention" },
            note: { vi: "Product analytics · Medium", en: "Product analytics · Medium" },
            href: hrefOf({ name: "practice", area: "interviews", item: "day-one-retention" }),
            badge: "SQL",
          },
        ],
      },
      {
        id: "qa",
        label: { vi: "4. DE Q&A", en: "4. DE Q&A" },
        summary: {
          vi: "Trả lời trực diện về kiến trúc clickstream, batch vs event ingestion và Spark join.",
          en: "Nail verbal questions on clickstream scale, batch vs event ingestion, and Spark joins.",
        },
        tasks: [
          {
            kind: "qa",
            id: "clickstream",
            title: {
              vi: "Thiết kế pipeline clickstream thời gian thực cho hàng triệu người dùng",
              en: "Real-time clickstream pipeline for millions of users",
            },
            note: { vi: "Google · Kafka / Flink", en: "Google · Kafka / Flink" },
            href: hrefOf({
              name: "system",
              section: "tool",
              item: "kafka",
              tab: "interview",
              q: "clickstream",
            }),
            badge: "Q&A",
          },
          {
            kind: "qa",
            id: "batch-event-ingestion",
            title: {
              vi: "Khi nào dùng nạp theo lô, khi nào nạp tăng dần theo sự kiện",
              en: "When to use batch vs incremental event ingestion",
            },
            note: { vi: "Amazon · Design", en: "Amazon · Design" },
            href: hrefOf({
              name: "system",
              section: "tool",
              item: "cdc",
              tab: "interview",
              q: "batch-event-ingestion",
            }),
            badge: "Q&A",
          },
          {
            kind: "qa",
            id: "spark-join",
            title: {
              vi: "Chọn chiến lược join nào trong Spark?",
              en: "Choosing the right join strategy in Spark",
            },
            note: { vi: "Amazon · Spark", en: "Amazon · Spark" },
            href: hrefOf({
              name: "system",
              section: "tool",
              item: "spark",
              tab: "interview",
              q: "spark-join",
            }),
            badge: "Q&A",
          },
        ],
      },
    ],
  },
  {
    id: "ride-hailing",
    domain: { vi: "Ride-Hailing", en: "Ride-Hailing" },
    level: "Middle",
    minutes: 50,
    title: {
      vi: "Hệ thống gọi xe & giám sát chuyến đi (Ride-Hailing)",
      en: "Ride-Hailing Trips & Driver Telemetry",
    },
    summary: {
      vi: "Kết hợp giám sát SLA/skew vận hành, mô hình hóa chuyến đi & lịch sử tài xế SCD, xử lý dữ liệu chuyến đi bằng SQL + PySpark UDF.",
      en: "Full interview loop for ride-hailing: operational observability & skew handling, trip + driver SCD modeling, SQL & PySpark UDF coding, and orchestration Q&A.",
    },
    stack: ["Observability", "PySpark", "Airflow", "SCD Type 2", "Window SQL"],
    stages: [
      {
        id: "design",
        label: { vi: "1. System Design", en: "1. System Design" },
        summary: {
          vi: "Giám sát độ trễ giao hàng/chuyến đi và xử lý khóa lệch (hot key) làm chậm job.",
          en: "Monitor delivery/trip SLAs and diagnose skewed keys stalling distributed jobs.",
        },
        tasks: [
          {
            kind: "system",
            id: "sys-obs-case",
            title: {
              vi: "Thiết kế giám sát hệ thống giao hàng",
              en: "Observability design for a dispatch/delivery platform",
            },
            note: { vi: "Observability · Senior", en: "Observability · Senior" },
            href: hrefOf({
              name: "system",
              section: "pattern",
              item: "observability",
              tab: "cases",
              q: "sys-obs-case",
            }),
            badge: "Case",
          },
          {
            kind: "system",
            id: "sys-dv-da-skew",
            title: {
              vi: "Một khóa làm chậm toàn bộ job tổng hợp",
              en: "Single hot key stalling distributed aggregation",
            },
            note: { vi: "Data Value · Senior", en: "Data Value · Senior" },
            href: hrefOf({
              name: "system",
              section: "pattern",
              item: "data-value",
              tab: "questions",
              q: "sys-dv-da-skew",
            }),
            badge: "Scenario",
          },
        ],
      },
      {
        id: "modeling",
        label: { vi: "2. Data Modeling", en: "2. Data Modeling" },
        summary: {
          vi: "Mô hình hóa chuyến đi, tài xế, khách hàng và lịch sử thay đổi hồ sơ tài xế.",
          en: "Model trips, riders, drivers, and historical driver profile changes with SCD.",
        },
        tasks: [
          {
            kind: "modeling",
            id: "ride-sharing",
            title: { vi: "Ride-Sharing Core Schema", en: "Ride-Sharing Core Schema" },
            note: { vi: "Chuyến đi, cước phí & vị trí", en: "Trips, fares & dispatch entities" },
            href: hrefOf({ name: "practice", area: "modeling", item: "ride-sharing" }),
            badge: "Schema",
          },
          {
            kind: "modeling",
            id: "scd-driver-versions",
            title: { vi: "Driver SCD Versions", en: "Driver SCD Versions" },
            note: { vi: "Lưu lịch sử hạng xe & khu vực", en: "Version driver tiers & regions" },
            href: hrefOf({ name: "practice", area: "modeling", item: "scd-driver-versions" }),
            badge: "SCD",
          },
        ],
      },
      {
        id: "coding",
        label: { vi: "3. SQL / PySpark", en: "3. SQL / PySpark" },
        summary: {
          vi: "Tìm chuyến dài nhất, so sánh quãng đường liền kề và phân loại chuyến đi bằng PySpark.",
          en: "Find longest trips per vehicle, delta vs previous trip, and classify durations in PySpark.",
        },
        tasks: [
          {
            kind: "interview",
            id: "qa-longest-trip",
            title: { vi: "Chuyến dài nhất của mỗi xe", en: "Longest trip per vehicle" },
            note: { vi: "NielsenIQ · Window SQL", en: "NielsenIQ · Window SQL" },
            href: hrefOf({ name: "practice", area: "interviews", item: "qa-longest-trip" }),
            badge: "SQL",
          },
          {
            kind: "interview",
            id: "qa-trip-distance-change",
            title: {
              vi: "Chênh lệch quãng đường giữa hai chuyến",
              en: "Trip distance change vs previous trip",
            },
            note: { vi: "NielsenIQ · LAG/LEAD", en: "NielsenIQ · LAG/LEAD" },
            href: hrefOf({
              name: "practice",
              area: "interviews",
              item: "qa-trip-distance-change",
            }),
            badge: "SQL",
          },
          {
            kind: "interview",
            id: "qa-trip-duration-udf",
            title: { vi: "Phân loại thời lượng chuyến đi", en: "Trip duration bands (PySpark)" },
            note: { vi: "NielsenIQ · PySpark UDF", en: "NielsenIQ · PySpark UDF" },
            href: hrefOf({
              name: "practice",
              area: "interviews",
              item: "qa-trip-duration-udf",
              engine: "pyspark",
            }),
            badge: "PySpark",
          },
        ],
      },
      {
        id: "qa",
        label: { vi: "4. DE Q&A", en: "4. DE Q&A" },
        summary: {
          vi: "Phân tích trade-off PySpark UDF vs native expression, surrogate key và phục hồi scheduler.",
          en: "Discuss PySpark UDF overhead, surrogate keys, and fault-tolerant task schedulers.",
        },
        tasks: [
          {
            kind: "qa",
            id: "trip-duration-udf",
            title: {
              vi: "Viết UDF PySpark phân loại thời lượng chuyến đi & khi nào tránh UDF",
              en: "PySpark UDF vs built-in expressions for trip duration bands",
            },
            note: { vi: "NielsenIQ · Spark", en: "NielsenIQ · Spark" },
            href: hrefOf({
              name: "system",
              section: "tool",
              item: "spark",
              tab: "interview",
              q: "trip-duration-udf",
            }),
            badge: "Q&A",
          },
          {
            kind: "qa",
            id: "dimensional-keys",
            title: {
              vi: "Vì sao mô hình chiều dùng surrogate key thay cho natural key?",
              en: "Why dimensional models use surrogate keys",
            },
            note: { vi: "Amazon · Modeling", en: "Amazon · Modeling" },
            href: hrefOf({ name: "practice", area: "interview-reports" }),
            badge: "Q&A",
          },
          {
            kind: "qa",
            id: "distributed-scheduler",
            title: {
              vi: "Bộ lập lịch phân tán phục hồi khi worker chết giữa tác vụ",
              en: "Distributed scheduler recovery after worker failure",
            },
            note: { vi: "LinkedIn · Airflow", en: "LinkedIn · Airflow" },
            href: hrefOf({
              name: "system",
              section: "tool",
              item: "airflow",
              tab: "interview",
              q: "distributed-scheduler",
            }),
            badge: "Q&A",
          },
        ],
      },
    ],
  },
  {
    id: "cdc-lakehouse",
    domain: { vi: "CDC & Lakehouse", en: "CDC & Lakehouse" },
    level: "Senior",
    minutes: 55,
    title: {
      vi: "CDC PostgreSQL lên Lakehouse & cảnh báo tồn kho",
      en: "PostgreSQL CDC to Lakehouse & Stock Alerts",
    },
    summary: {
      vi: "Đưa dữ liệu giao dịch từ OLTP lên Iceberg dưới 5 phút kết hợp cảnh báo bán quá nhanh, snapshot tồn kho, xử lý thanh toán lặp và so sánh kiến trúc Lakehouse.",
      en: "Sub-5-minute PostgreSQL CDC to Iceberg with flash-sale stock alerts, inventory snapshots, payment-retry SQL, and lakehouse architecture Q&A.",
    },
    stack: ["Debezium CDC", "Iceberg", "S3", "Snapshots", "Idempotent SQL"],
    stages: [
      {
        id: "design",
        label: { vi: "1. System Design", en: "1. System Design" },
        summary: {
          vi: "Thiết kế luồng CDC dưới 5 phút và cảnh báo tồn kho trong đợt flash sale.",
          en: "Design sub-5-minute CDC replication to Iceberg and real-time stock depletion alerts.",
        },
        tasks: [
          {
            kind: "system",
            id: "sys-cs-case-cdc",
            title: {
              vi: "Đưa PostgreSQL lên Iceberg trễ dưới 5 phút",
              en: "Stream PostgreSQL to Iceberg under 5 minutes",
            },
            note: { vi: "Case thiết kế · Senior", en: "Design case · Senior" },
            href: hrefOf({
              name: "system",
              section: "roadmap",
              item: "cases",
              tab: "cases",
              q: "sys-cs-case-cdc",
            }),
            badge: "Case",
          },
          {
            kind: "system",
            id: "sys-cs-case-stock",
            title: {
              vi: "Cảnh báo bán quá nhanh trong đợt giảm giá",
              en: "Flash-sale rapid inventory depletion alerts",
            },
            note: { vi: "Streaming · Senior", en: "Streaming · Senior" },
            href: hrefOf({
              name: "system",
              section: "roadmap",
              item: "cases",
              tab: "cases",
              q: "sys-cs-case-stock",
            }),
            badge: "Case",
          },
        ],
      },
      {
        id: "modeling",
        label: { vi: "2. Data Modeling", en: "2. Data Modeling" },
        summary: {
          vi: "Thiết kế bảng snapshot tồn kho định kỳ và sổ cái thanh toán bất biến.",
          en: "Model periodic inventory snapshots and immutable payment ledgers.",
        },
        tasks: [
          {
            kind: "modeling",
            id: "dim-inventory-snapshots",
            title: { vi: "Periodic Inventory Snapshots", en: "Periodic Inventory Snapshots" },
            note: { vi: "Semi-additive fact tồn kho", en: "Semi-additive inventory fact table" },
            href: hrefOf({ name: "practice", area: "modeling", item: "dim-inventory-snapshots" }),
            badge: "Snapshot",
          },
          {
            kind: "modeling",
            id: "event-payment-ledger",
            title: { vi: "Payment Ledger Events", en: "Payment Ledger Events" },
            note: { vi: "Sổ cái giao dịch chống ghi đè", en: "Append-only payment ledger" },
            href: hrefOf({ name: "practice", area: "modeling", item: "event-payment-ledger" }),
            badge: "Ledger",
          },
        ],
      },
      {
        id: "coding",
        label: { vi: "3. SQL / PySpark", en: "3. SQL / PySpark" },
        summary: {
          vi: "Phát hiện thanh toán lặp, tính doanh thu tích lũy và lấy bản ghi trạng thái mới nhất.",
          en: "Detect duplicate payment retries, compute cumulative revenue, and fetch latest state.",
        },
        tasks: [
          {
            kind: "interview",
            id: "payment-retries",
            title: { vi: "Thanh toán có thể bị lặp", en: "Potential payment retries" },
            note: { vi: "Data quality · Medium", en: "Data quality · Medium" },
            href: hrefOf({ name: "practice", area: "interviews", item: "payment-retries" }),
            badge: "SQL",
          },
          {
            kind: "interview",
            id: "running-revenue",
            title: { vi: "Doanh thu tích lũy từng ngày", en: "Daily cumulative revenue" },
            note: { vi: "Window SQL · Easy", en: "Window SQL · Easy" },
            href: hrefOf({ name: "practice", area: "interviews", item: "running-revenue" }),
            badge: "SQL",
          },
          {
            kind: "interview",
            id: "latest-order",
            title: { vi: "Đơn gần nhất của từng khách", en: "Latest order per customer" },
            note: { vi: "ROW_NUMBER · Easy", en: "ROW_NUMBER · Easy" },
            href: hrefOf({ name: "practice", area: "interviews", item: "latest-order" }),
            badge: "SQL",
          },
        ],
      },
      {
        id: "qa",
        label: { vi: "4. DE Q&A", en: "4. DE Q&A" },
        summary: {
          vi: "Bảo vệ lựa chọn Warehouse vs Lakehouse, phục vụ batch + stream chung nguồn và nạp S3 → Oracle.",
          en: "Defend Lakehouse choices, dual batch/stream serving, and idempotent S3-to-Oracle loads.",
        },
        tasks: [
          {
            kind: "qa",
            id: "warehouse-lake-lakehouse",
            title: {
              vi: "Khi nào chọn Warehouse, Data Lake hoặc Lakehouse?",
              en: "Warehouse vs Data Lake vs Lakehouse",
            },
            note: { vi: "Amazon · Lakehouse", en: "Amazon · Lakehouse" },
            href: hrefOf({
              name: "system",
              section: "tool",
              item: "lakehouse",
              tab: "interview",
              q: "warehouse-lake-lakehouse",
            }),
            badge: "Q&A",
          },
          {
            kind: "qa",
            id: "hotel-batch-stream",
            title: {
              vi: "Phục vụ truy vấn theo lô và gần thời gian thực từ cùng nguồn",
              en: "Serving batch and near-real-time queries from one source",
            },
            note: { vi: "Booking.com · CDC", en: "Booking.com · CDC" },
            href: hrefOf({
              name: "system",
              section: "tool",
              item: "cdc",
              tab: "interview",
              q: "hotel-batch-stream",
            }),
            badge: "Q&A",
          },
          {
            kind: "qa",
            id: "s3-oracle",
            title: {
              vi: "Nạp tăng dần từ S3 vào Oracle mỗi ngày mà vẫn chạy lại được",
              en: "Idempotent daily incremental load from S3 to Oracle",
            },
            note: { vi: "Microsoft · S3 / Oracle", en: "Microsoft · S3 / Oracle" },
            href: hrefOf({
              name: "system",
              section: "tool",
              item: "s3",
              tab: "interview",
              q: "s3-oracle",
            }),
            badge: "Q&A",
          },
        ],
      },
    ],
  },
];
