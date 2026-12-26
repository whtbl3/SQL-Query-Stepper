import { hrefOf } from "../router";
import { historyDecision } from "./scenarioModelingDesign";

export interface BiText {
  vi: string;
  en: string;
}

export interface SampleTable {
  name: string;
  role: BiText;
  columns: string[];
  rows: (string | number | boolean | null)[][];
}

export interface DesignDecisionOption {
  text: BiText;
  why: BiText;
}

export interface DesignDecision {
  id: string;
  stepLabel: BiText;
  prompt: BiText;
  options: DesignDecisionOption[];
  correct: number;
  explanation: BiText;
  tradeoff: BiText;
}

export interface ModelingPreflightQuestion {
  id: string;
  label: BiText;
  prompt: BiText;
  options: {
    text: BiText;
    why: BiText;
  }[];
  correct: number;
}

export interface QaDefenseOption {
  text: BiText;
  valid: boolean;
  why: BiText;
}

export interface QaEvidence {
  kicker: BiText;
  metrics?: { label: BiText; value: string }[];
  sqlSnippet?: string;
  tables?: SampleTable[];
}

export interface ScenarioModelingTask {
  slug: string;
  title: BiText;
  note: BiText;
  href: string;
  /** Target warehouse tables used by downstream SQL problems. */
  entities: string[];
  /** Business questions the learner's self-designed model must answer (no schema spoilers). */
  businessQuestions: { vi: string[]; en: string[] };
  /** Real-world data constraints observable in sourceTables (no schema spoilers). */
  constraints: { vi: string[]; en: string[] };
  /** Legacy preflight metadata retained for backwards compatibility with data tests. */
  preflight: [ModelingPreflightQuestion, ModelingPreflightQuestion];
}

export interface ScenarioQueryTask {
  id: string;
  title: BiText;
  note: BiText;
  href: string;
  tablesUsed: string[];
  badge: string;
}

export interface ScenarioQaItem {
  id: string;
  stageRef: BiText;
  question: BiText;
  answer: { vi: string[]; en: string[] };
  keyPoints: { vi: string[]; en: string[] };
  /** Concrete post-go-live telemetry, SQL snippet, or OLTP-vs-dashboard table diff evidence. */
  evidence?: QaEvidence;
  /** 4 concrete production defense claims (2 valid + 2 traps) for auto-graded Stage 4. */
  defenseOptions: QaDefenseOption[];
}

export interface EndToEndScenario {
  id: string;
  company: string;
  domain: BiText;
  level: "Middle" | "Senior";
  minutes: number;
  title: BiText;
  summary: BiText;
  stack: string[];
  /** One unified business requirement + SLA + scale shared across all 4 stages. */
  requirement: {
    context: BiText;
    metrics: { label: BiText; value: string }[];
    goals: { vi: string[]; en: string[] };
  };
  /** Raw OLTP / Master Data tables shown upfront (never spoiling the target Star/Event schema). */
  sourceTables: SampleTable[];
  /** Stage 1: Pipeline and warehouse design decisions tailored strictly to this scenario. */
  designDecisions: DesignDecision[];
  deepDesignLink?: { href: string; label: BiText };
  /** Stage 2: Decision-driven interactive Data Modeling workbench. */
  modeling: ScenarioModelingTask;
  /** Stage 3: Dedicated SQL/PySpark problems running on the modeled tables. */
  queries: ScenarioQueryTask[];
  /** Stage 4: 3 post-go-live Bar-Raiser production defense curveballs. */
  qa: ScenarioQaItem[];
}

const SCENARIOS: EndToEndScenario[] = [
  {
    id: "ecommerce-platform",
    company: "ShopFlow",
    domain: { vi: "E-Commerce", en: "E-Commerce" },
    level: "Senior",
    minutes: 55,
    title: {
      vi: "ShopFlow: Nền tảng đơn hàng & doanh thu E-Commerce",
      en: "ShopFlow: E-Commerce Order & Revenue Platform",
    },
    summary: {
      vi: "Một bài toán xuyên suốt 4 chặng cho sàn bán lẻ ShopFlow: bắt đầu từ dữ liệu OLTP & Master Data thô → quyết định pipeline và lịch sử → tự thiết kế Grain, SCD & công thức Fact → viết SQL trên Star Schema → Phản biện sự cố.",
      en: "One cohesive 4-stage loop for ShopFlow retail: raw OLTP & Master Data → pipeline and history decisions → live Grain, SCD & Fact formula modeling → Star Schema SQL → post-go-live defense.",
    },
    stack: ["PostgreSQL CDC", "Iceberg", "Star Schema", "SQL / PySpark"],
    requirement: {
      context: {
        vi: "ShopFlow vận hành sàn thương mại điện tử với PostgreSQL OLTP ghi nhận ~2 triệu dòng đơn hàng mỗi ngày (500 GB/ngày tính cả log cập nhật trạng thái). Ban giám đốc cần dashboard doanh thu ròng theo danh mục sản phẩm và xếp hạng khách hàng VIP cập nhật mỗi giờ, tuyệt đối không bị nhân đôi khi job chạy lại hoặc lệch lịch sử khi đổi giá/danh mục.",
        en: "ShopFlow runs an e-commerce store on OLTP PostgreSQL generating ~2M order lines/day (500 GB/day including status updates). Leadership needs hourly net-revenue-by-category and VIP customer ranking dashboards that stay exact across retries, refunds, and master-data changes.",
      },
      metrics: [
        { label: { vi: "Khối lượng", en: "Volume" }, value: "500 GB / day" },
        { label: { vi: "SLA độ tươi", en: "Freshness SLA" }, value: "≤ 60 min" },
        { label: { vi: "Độ chính xác", en: "Accuracy" }, value: "Idempotent (0 dupes)" },
      ],
      goals: {
        vi: [
          "Đưa thay đổi trạng thái đơn (`completed`, `cancelled`, `refunded`) từ OLTP lên Lakehouse mỗi giờ không ảnh hưởng DB bán hàng.",
          "Tự thiết kế mô hình phân tích (Grain, Dim/Fact, SCD2 & công thức tính doanh thu thực thu) từ 4 bảng nguồn OLTP & Master Data thô.",
          "Viết query doanh thu ròng theo danh mục từng tháng và xếp hạng khách chi tiêu theo thành phố trên mô hình kho dữ liệu.",
        ],
        en: [
          "Replicate order state changes (`completed`, `cancelled`, `refunded`) hourly from OLTP to the Lakehouse without straining production.",
          "Independently design the analytical model (Grain, Dim/Fact, SCD2 & net revenue formula) from the 4 raw OLTP & Master Data tables.",
          "Write monthly net revenue by category and per-city VIP ranking queries on the analytical warehouse tables.",
        ],
      },
    },
    sourceTables: [
      {
        name: "oltp_orders",
        role: {
          vi: "Bảng giao dịch OLTP (1 dòng = 1 đơn hàng, phí ship tính ở cấp đơn)",
          en: "OLTP header table (1 row = 1 order; shipping_fee is order-level)",
        },
        columns: ["order_id", "customer_id", "order_ts", "status", "shipping_fee", "updated_at"],
        rows: [
          [1001, 1, "2025-01-10 09:15:00", "completed", 20, "2025-01-10 09:18:00"],
          [1003, 2, "2025-01-18 14:20:00", "completed", 15, "2025-01-18 14:25:00"],
          [1004, 2, "2025-01-18 15:00:00", "refunded", 15, "2025-01-22 10:10:00"],
          [1005, 3, "2025-02-05 11:05:00", "completed", 25, "2025-02-05 11:07:00"],
          [1006, 3, "2025-02-05 16:40:00", "cancelled", 0, "2025-02-05 16:42:00"],
        ],
      },
      {
        name: "oltp_order_items",
        role: {
          vi: "Mỗi đơn có nhiều dòng. Số dòng line_no cố định trong từng đơn, cùng một sản phẩm có thể xuất hiện trên nhiều dòng.",
          en: "Order lines have stable line numbers within each order. The same product may appear on several lines.",
        },
        columns: ["order_item_id", "order_id", "line_no", "product_id", "quantity", "unit_price"],
        rows: [
          [501, 1001, 1, 10, 2, 35],
          [502, 1001, 2, 11, 1, 90],
          [503, 1003, 1, 12, 3, 40],
          [504, 1004, 1, 11, 1, 90],
          [505, 1005, 1, 10, 4, 35],
          [506, 1006, 1, 13, 2, 15],
        ],
      },
      {
        name: "master_products",
        role: {
          vi: "Mỗi sản phẩm có một mã SKU ổn định. Giá niêm yết và danh mục có thể thay đổi.",
          en: "Each product has a stable SKU. Its list price and category can change.",
        },
        columns: ["product_id", "product_sku", "product_name", "category", "list_price"],
        rows: [
          [10, "MOUSE-10", "Wireless Mouse", "Electronics", 35],
          [11, "KEYBOARD-11", "Mechanical Keyboard", "Electronics", 90],
          [12, "MAT-12", "Standing Desk Mat", "Office", 40],
          [13, "MUG-13", "Ceramic Mug", "Home", 15],
        ],
      },
      {
        name: "master_customers",
        role: {
          vi: "Master Data khách hàng (thành phố có thể thay đổi)",
          en: "Customer master data (mutable city)",
        },
        columns: ["customer_id", "name", "email", "city"],
        rows: [
          [1, "An", "an@shopflow.vn", "Hanoi"],
          [2, "Binh", "binh@shopflow.vn", "Hanoi"],
          [3, "Chi", "chi@shopflow.vn", "Hanoi"],
          [4, "Dung", "dung@shopflow.vn", "HCMC"],
          [5, "Giang", "giang@shopflow.vn", "HCMC"],
        ],
      },
    ],
    designDecisions: [
      {
        id: "ecom-ingestion",
        stepLabel: {
          vi: "Quyết định 1 · Ingestion & Bắt thay đổi",
          en: "Decision 1 · Ingestion & Change Capture",
        },
        prompt: {
          vi: "Nhìn vào đơn `order_id = 1004` trong `oltp_orders`: đặt ngày `2025-01-18` nhưng `updated_at` sang `refunded` vào `2025-01-22`. Chọn cơ chế kéo dữ liệu mỗi giờ để không sót đơn hoàn tiền và không đè tải primary PostgreSQL?",
          en: "Look at `order_id = 1004` in `oltp_orders`: placed on `2025-01-18`, refunded on `2025-01-22`. Which hourly ingestion pattern captures every refund without overloading primary PostgreSQL?",
        },
        options: [
          {
            text: {
              vi: "Quét incremental theo `order_ts` trực tiếp trên primary PostgreSQL:\n`SELECT * FROM oltp_orders WHERE order_ts >= NOW() - INTERVAL '1 hour'`",
              en: "Incremental poll on `order_ts` against primary PostgreSQL:\n`SELECT * FROM oltp_orders WHERE order_ts >= NOW() - INTERVAL '1 hour'`",
            },
            why: {
              vi: "Bỏ sót hoàn toàn đơn `1004`: đặt ngày `2025-01-18` nhưng hoàn tiền ngày `2025-01-22` (4 ngày sau). Ngoài ra query định kỳ còn tạo tải đọc liên tục lên primary DB.",
              en: "Completely misses `order_id = 1004`: placed Jan 18, refunded Jan 22 (4 days later). It also adds polling load onto primary PostgreSQL.",
            },
          },
          {
            text: {
              vi: "Dùng log-based CDC (Debezium đọc WAL) đẩy sự kiện insert/update sang Kafka/object storage rồi ghi micro-batch mỗi giờ vào bảng Iceberg staging.",
              en: "Use log-based CDC (Debezium reading WAL) to capture every insert/update, landing hourly micro-batches into an Iceberg staging table.",
            },
            why: {
              vi: "Bắt trọn mọi sự kiện chuyển trạng thái (`1004: completed → refunded`) trực tiếp từ WAL mà gần như không chạy thêm query `SELECT` nào lên DB bán hàng.",
              en: "Captures every state transition (`1004: completed → refunded`) directly from WAL with minimal OLTP query overhead.",
            },
          },
          {
            text: {
              vi: "Full dump toàn bộ bảng `oltp_orders` và `oltp_order_items` (500 GB) mỗi giờ qua `pg_dump`.",
              en: "Full dump all 500 GB of `oltp_orders` and `oltp_order_items` every hour via `pg_dump`.",
            },
            why: {
              vi: "Không khả thi với SLA 60 phút: dump 500 GB mỗi giờ gây nghẽn băng thông ổ đĩa, lock/bloat và chi phí mạng khổng lồ dù 99% đơn hàng cũ không đổi.",
              en: "Breaks the 60-minute SLA: dumping 500 GB/hour saturates disk I/O and network even though 99% of historical orders are unchanged.",
            },
          },
        ],
        correct: 1,
        explanation: {
          vi: "Lọc theo `order_ts` sẽ bỏ sót đơn `1004` hoàn tiền sau 4 ngày. Log-based CDC đọc WAL bắt trọn mọi `INSERT`/`UPDATE`/`DELETE` mà gần như không ảnh hưởng OLTP.",
          en: "Filtering on `order_ts` misses order `1004` refunded 4 days later. Log-based CDC reads WAL to capture every change without straining OLTP.",
        },
        tradeoff: {
          vi: "Cần cảnh báo độ trễ replication slot WAL (`pg_replication_slots`) để tránh đầy ổ đĩa PostgreSQL nếu connector dừng quá lâu.",
          en: "Trade-off: monitor PostgreSQL WAL replication slots so a stalled connector never fills disk.",
        },
      },
      {
        id: "ecom-storage",
        stepLabel: {
          vi: "Quyết định 2 · Partition & Bố cục lưu trữ",
          en: "Decision 2 · Storage Layout & Partitioning",
        },
        prompt: {
          vi: "Bảng `fact_orders` trên Iceberg lưu 500 GB/ngày (~2 triệu dòng/ngày). Dashboard BI luôn lọc theo khoảng ngày/tháng và `category`. Chọn chiến lược partition nào?",
          en: "ShopFlow's Iceberg `fact_orders` stores 500 GB/day (~2M rows/day). Dashboards almost always filter by date range and `category`. Which partitioning layout fits best?",
        },
        options: [
          {
            text: {
              vi: "Hidden partition theo `days(order_ts)` trên Iceberg, kết hợp sort/Z-order file Parquet theo `(category, customer_id)` để đẩy thống kê min/max khi lọc.",
              en: "Use Iceberg hidden partitioning by `days(order_ts)` and sort Parquet files by `(category, customer_id)` for fast min/max skipping.",
            },
            why: {
              vi: "Cân bằng chuẩn giữa kích thước file (128–512 MB/file) và khả năng cắt giảm partition khi quét theo tháng/ngày hoặc cập nhật `MERGE` đơn cũ.",
              en: "Balances healthy Parquet file sizes (128–512 MB) with strong partition pruning on date ranges and targeted `MERGE` updates.",
            },
          },
          {
            text: {
              vi: "Partition thẳng theo `order_id` hoặc `customer_id` để tìm từng đơn nhanh hơn.",
              en: "Partition directly by `order_id` or `customer_id` for faster single-order lookups.",
            },
            why: {
              vi: "Bùng nổ cardinality: hàng triệu thư mục/file nhỏ vài KB trên S3 làm bước Iceberg planning và metadata treo cứng khi chạy báo cáo tháng.",
              en: "Cardinality explosion: millions of tiny KB-sized files stall Iceberg query planning on monthly scans.",
            },
          },
          {
            text: {
              vi: "Partition lồng 3 cấp `year / month / day / hour / status` để thư mục cực mịn.",
              en: "Over-partition by `year / month / day / hour / status` for ultra-fine folders.",
            },
            why: {
              vi: "Mỗi giờ chia nhỏ thành nhiều trạng thái tạo ra hàng loạt file nhỏ (đặc biệt nhánh `cancelled`/`refunded`), làm chậm quét toàn bảng.",
              en: "Tiny `cancelled`/`refunded` slices per hour produce massive small-file overhead and slow downstream BI scans.",
            },
          },
        ],
        correct: 0,
        explanation: {
          vi: "Hidden partitioning theo ngày giữ số partition hợp lý (~365/năm) trong khi sort order `(category, customer_id)` tận dụng Parquet column statistics để bỏ qua block không liên quan.",
          en: "Daily hidden partitioning keeps metadata compact (~365/year) while clustering on `(category, customer_id)` accelerates selective BI filters.",
        },
        tradeoff: {
          vi: "Cần job compaction định kỳ (`rewrite_data_files`) gom các micro-batch mỗi giờ thành file 256–512 MB cho gọn.",
          en: "Schedule periodic `rewrite_data_files` compaction to merge hourly micro-batches into 256–512 MB files.",
        },
      },
      {
        id: "ecom-idempotency",
        stepLabel: {
          vi: "Quyết định 3 · Ghi Idempotent & Xử lý Retry",
          en: "Decision 3 · Idempotent Writes & Late Refunds",
        },
        prompt: {
          vi: "Job Spark cập nhật `fact_orders` trên Iceberg mỗi giờ. Nếu Airflow retry job sau lỗi mạng và batch CDC chứa cả bản cập nhật `1004: refunded` của ngày cũ, cách ghi nào không nhân đôi doanh thu?",
          en: "Your hourly Spark job updates `fact_orders` on Iceberg. If Airflow retries after a transient error while CDC carries `1004: refunded` from an older day, which write pattern stays exact?",
        },
        options: [
          {
            text: {
              vi: "Dùng `mode('append')` vì định dạng Iceberg đã hỗ trợ giao dịch ACID.",
              en: "Use `mode('append')` because Iceberg already provides ACID transactions.",
            },
            why: {
              vi: "ACID chỉ ngăn file ghi dở dang chứ không chống trùng khóa: chạy lại 1 giờ là đơn `1001` (160) bị cộng lặp thành 320, còn đơn `1004` tồn tại song song cả `completed` lẫn `refunded`.",
              en: "ACID prevents partial writes, not duplicate rows: a retry doubles `order_id = 1001` (160 → 320) and leaves both `completed` and `refunded` rows for `1004`.",
            },
          },
          {
            text: {
              vi: "Khử trùng batch CDC theo khóa grain (`order_item_id`, lấy bản `updated_at` mới nhất), rồi chạy `MERGE INTO fact_orders` có kèm biên `order_date` bị ảnh hưởng.",
              en: "Deduplicate the CDC batch by grain key (`order_item_id`, latest `updated_at`), then run a partition-pruned `MERGE INTO fact_orders` bounded by affected `order_date`.",
            },
            why: {
              vi: "Khử trùng chặn lặp trong cùng batch, còn `MERGE INTO` có điều kiện ngày vừa ghi idempotent khi retry vừa cập nhật đúng đơn `1004` về `refunded` mà không quét toàn bộ lịch sử.",
              en: "Batch deduplication handles duplicates in transit, and bounded `MERGE INTO` guarantees idempotent retries and updates `1004` without scanning full history.",
            },
          },
          {
            text: {
              vi: "Xóa trắng toàn bộ `fact_orders` rồi tính lại toàn bộ lịch sử 3 năm mỗi giờ.",
              en: "Truncate all of `fact_orders` and recompute 3 years of history every hour.",
            },
            why: {
              vi: "Với 500 GB/ngày, tính lại 3 năm (~540 TB) mỗi giờ vượt xa SLA 60 phút và đốt sạch chi phí compute.",
              en: "Recomputing ~540 TB every hour destroys the 60-minute SLA and burns huge compute budgets.",
            },
          },
        ],
        correct: 1,
        explanation: {
          vi: "ACID không thay thế được idempotency ở tầng dữ liệu. `MERGE INTO` trên batch đã khử trùng theo `updated_at` là cách chuẩn để vừa chống lặp khi retry vừa cập nhật đơn hoàn tiền trễ.",
          en: "ACID never substitutes for logical idempotency. Deduplicated, partition-pruned `MERGE INTO` prevents retry duplicates while updating late refunds cleanly.",
        },
        tradeoff: {
          vi: "Phải trích min/max `order_date` từ chính micro-batch CDC để truyền vào mệnh đề `ON`, đảm bảo Iceberg cắt partition chính xác.",
          en: "Extract affected `order_date` bounds from the incoming CDC batch for `MERGE ON` pruning.",
        },
      },
      {
        id: "ecom-quality",
        stepLabel: {
          vi: "Quyết định 4 · Cổng kiểm định WAP & Đối soát",
          en: "Decision 4 · Pre-Publish WAP Quality Gate",
        },
        prompt: {
          vi: "Trước khi mở snapshot mới cho dashboard lãnh đạo mỗi giờ, cổng kiểm định (audit gate) nào bắt được cả lỗi trùng khóa lẫn sai số doanh thu ngầm?",
          en: "Before publishing each hourly Iceberg snapshot to leadership dashboards, which audit gate catches both duplicate keys and silent revenue corruption?",
        },
        options: [
          {
            text: {
              vi: "Write-Audit-Publish (WAP) trên branch Iceberg: neo cùng mốc watermark `updated_at <= T`, kiểm tra `COUNT(*) = COUNT(DISTINCT order_item_id)`, không null FK và đối soát `SUM(net_amount)` theo `status` khớp OLTP rồi mới publish.",
              en: "Write-Audit-Publish (WAP) on an Iceberg branch: pin both sides to `updated_at <= T`, verify unique `order_item_id`, non-null FKs, and matching `SUM(net_amount)` by `status` before fast-forwarding.",
            },
            why: {
              vi: "Chặn lỗi ngay trước khi BI nhìn thấy: bắt được cả lỗi fanout (sai `DISTINCT`), mất FK lẫn lỗi sai công thức giá/hoàn tiền.",
              en: "Blocks bad commits before BI sees them — catching join fanout, broken FKs, and silent price/refund math bugs.",
            },
          },
          {
            text: {
              vi: "Publish thẳng vào bảng production và đặt alert kiểm tra `COUNT(*) > 0` sau khi chạy xong.",
              en: "Publish straight to production and alert only if `COUNT(*) = 0`.",
            },
            why: {
              vi: "Bỏ lọt 100% lỗi sai nghiêm trọng: bảng bị nhân đôi doanh thu từ 420 lên 840 hoặc thiếu đơn hoàn tiền `1004` vẫn có `COUNT(*) > 0`.",
              en: "Misses every real corruption: a doubled revenue table (420 → 840) or missing refund `1004` still passes `COUNT(*) > 0`.",
            },
          },
          {
            text: {
              vi: "So sánh `COUNT(*)` live trên PostgreSQL lúc hiện tại với Iceberg snapshot của 40 phút trước.",
              en: "Compare live PostgreSQL `COUNT(*)` right now against the Iceberg snapshot from 40 minutes ago.",
            },
            why: {
              vi: "Lệch mốc thời gian (moving target): đơn mới đổ vào OLTP liên tục khiến alert kêu giả suốt ngày, dẫn tới đội trực lờ đi cảnh báo thật.",
              en: "Moving-target bug: incoming OLTP orders constantly shift the count, causing alert fatigue and ignored real incidents.",
            },
          },
        ],
        correct: 0,
        explanation: {
          vi: "WAP tận dụng snapshot/branch của Iceberg để biến kiểm soát chất lượng thành cổng chặn tự động, không bao giờ để dashboard hiển thị số liệu chưa đối soát.",
          en: "WAP turns Iceberg branching into an automated circuit breaker so unverified data never reaches executive dashboards.",
        },
        tradeoff: {
          vi: "Thêm khoảng 1–2 phút cho bước audit mỗi giờ nhưng loại bỏ hoàn toàn sự cố họp ban giám đốc vì số liệu doanh thu bị lệch.",
          en: "Adds ~1–2 minutes of audit latency per run to eliminate executive dashboard incidents.",
        },
      },
    ],
    deepDesignLink: {
      href: hrefOf({
        name: "system",
        section: "roadmap",
        item: "cases",
        tab: "cases",
        q: "sys-cs-case-orders",
      }),
      label: {
        vi: "Mở thêm case thiết kế rẽ nhánh (Order Pipeline)",
        en: "Open deep-dive branching case (Order Pipeline)",
      },
    },
    modeling: {
      slug: "ecommerce-star",
      title: {
        vi: "Tự thiết kế mô hình phân tích cho ShopFlow",
        en: "Design ShopFlow's Analytical Schema from Scratch",
      },
      note: {
        vi: "Chọn quy trình, grain và số đo, rồi ánh xạ dữ liệu nguồn vào fact và dimension. Kiểm tra khóa, lịch sử và dữ liệu thiếu trước khi chạy thử.",
        en: "Choose the process, grain and measures, then map source data to facts and dimensions. Check keys, history and missing values before running the model.",
      },
      href: hrefOf({ name: "practice", area: "modeling", item: "ecommerce-star" }),
      entities: ["fact_orders", "dim_products", "dim_customers", "dim_dates"],
      businessQuestions: {
        vi: [
          "Doanh thu ròng theo từng danh mục sản phẩm qua từng tháng/quý (loại đơn hủy/hoàn tiền)?",
          "Top khách hàng chi tiêu cao nhất tại từng thành phố?",
          "Số lượng bán ra và doanh thu thực thu giữ nguyên ngay cả khi `master_products` đổi giá niêm yết & danh mục sau này?",
        ],
        en: [
          "Net revenue by product category per month/quarter (excluding cancelled/refunded)?",
          "Top spending customers per city?",
          "Units sold and transacted revenue stay immutable even after `master_products` changes price & category later?",
        ],
      },
      constraints: {
        vi: [
          "Một đơn hàng (`oltp_orders`) có thể chứa nhiều mặt hàng (`oltp_order_items`), nhưng `shipping_fee` nằm ở cấp đơn hàng.",
          "Giá niêm yết, danh mục trong `master_products` và thành phố trong `master_customers` thay đổi theo thời gian — báo cáo tháng 1 không được bị sửa lại.",
          "BI cần cắt lớp nhanh theo ngày, tháng, quý mà không tính lại hàm ngày giờ trên hàng trăm triệu dòng.",
        ],
        en: [
          "One order (`oltp_orders`) holds multiple items (`oltp_order_items`), while `shipping_fee` lives at order level.",
          "Prices/categories in `master_products` and cities in `master_customers` change over time — closed January reports must never shift.",
          "BI slices frequently by day, month, and quarter without running date functions over huge fact tables.",
        ],
      },
      preflight: [
        {
          id: "ecom-pf-grain",
          label: { vi: "Bước 1 · Chốt Grain", en: "Step 1 · Declare Grain" },
          prompt: {
            vi: "Để trả lời cả doanh thu theo danh mục sản phẩm lẫn xếp hạng khách VIP, 1 dòng của bảng Fact nên đại diện cho gì?",
            en: "To support both category revenue and VIP customer ranking, what should one Fact row represent?",
          },
          options: [
            {
              text: { vi: "1 dòng = 1 đơn hàng (`order_id`)", en: "1 row = 1 order (`order_id`)" },
              why: {
                vi: "Một đơn (như 1001) gồm nhiều sản phẩm khác nhau — gộp ở cấp đơn sẽ không cắt được theo danh mục `category`.",
                en: "One order (like 1001) holds multiple items across categories; order grain loses product-level slicing.",
              },
            },
            {
              text: {
                vi: "1 dòng = 1 dòng hàng trong đơn (`order_item_id` hoặc `order_id` + `line_no`)",
                en: "1 row = 1 order line item (`order_item_id` or `order_id` + `line_no`)",
              },
              why: {
                vi: "Chuẩn xác: atomic grain giữ trọn `product_id`, `customer_id`, `date_id`, `quantity` và `line_amount`, tổng hợp được lên mọi chiều.",
                en: "Correct: atomic grain preserves `product_id`, `customer_id`, `date_id`, `quantity`, and transacted amount for any rollup.",
              },
            },
            {
              text: {
                vi: "1 dòng = tổng doanh thu theo danh mục mỗi ngày",
                en: "1 row = daily total revenue per category",
              },
              why: {
                vi: "Mất hoàn toàn `customer_id`, không thể xếp hạng Top khách hàng chi tiêu theo thành phố.",
                en: "Drops `customer_id` entirely, making per-city VIP customer ranking impossible.",
              },
            },
          ],
          correct: 1,
        },
        {
          id: "ecom-pf-history",
          label: {
            vi: "Bước 2 · Lịch sử giá & danh mục",
            en: "Step 2 · Historical Price & Category",
          },
          prompt: {
            vi: "Khi `master_products` đổi `list_price` hoặc `category` giữa quý, cách thiết kế nào bảo vệ số liệu lịch sử?",
            en: "When `master_products` changes `list_price` or `category` mid-quarter, which design keeps historical revenue exact?",
          },
          options: [
            {
              text: {
                vi: "Chỉ lưu `quantity` trên Fact và luôn nhân với `dim_products.list_price` lúc BI truy vấn",
                en: "Store only `quantity` on the Fact and multiply by `dim_products.list_price` at query time",
              },
              why: {
                vi: "Sai nghiêm trọng: mỗi khi đổi giá niêm yết, toàn bộ doanh thu các quý trước sẽ bị tính lại sai lệch.",
                en: "Critical bug: changing a list price retroactively mutates historical revenue across past quarters.",
              },
            },
            {
              text: {
                vi: "Lưu giá/tiền thực bán ngay trên Fact + áp dụng SCD Type 2 cho `dim_products` (và tách `dim_dates`)",
                en: "Store transacted amount directly on the Fact + SCD Type 2 on `dim_products` (with a dedicated `dim_dates`)",
              },
              why: {
                vi: "Chuẩn xác: doanh thu đóng băng tại thời điểm mua, còn SCD Type 2 giữ nguyên danh mục sản phẩm đúng theo ngày đặt đơn.",
                en: "Correct: transacted revenue stays immutable on the Fact while SCD2 preserves as-was product categories.",
              },
            },
            {
              text: {
                vi: "Giữ nguyên 4 bảng OLTP 3NF và dùng `DATE_TRUNC` trên mọi dashboard",
                en: "Keep the 4 raw OLTP 3NF tables and call `DATE_TRUNC` on every dashboard",
              },
              why: {
                vi: "Gây chậm trên hàng trăm triệu dòng và khiến các báo cáo định nghĩa tuần/quý/ngày lễ lệch nhau.",
                en: "Scans and computes date logic repeatedly on hundreds of millions of rows and fragments calendar definitions.",
              },
            },
          ],
          correct: 1,
        },
      ],
    },
    queries: [
      {
        id: "sc-ecom-category-revenue",
        title: {
          vi: "Doanh thu ròng theo danh mục sản phẩm từng tháng (2025)",
          en: "Monthly Net Revenue by Product Category (2025)",
        },
        note: {
          vi: "Trả lời trực tiếp câu hỏi nghiệp vụ #1 của ShopFlow · Loại cancelled/refunded · Chạy được trên PostgreSQL / DuckDB / PySpark",
          en: "Answers ShopFlow Business Question #1 · Excludes cancelled/refunded · Runs on PostgreSQL / DuckDB / PySpark",
        },
        href: hrefOf({ name: "practice", area: "interviews", item: "sc-ecom-category-revenue" }),
        tablesUsed: ["fact_orders", "dim_products", "dim_dates"],
        badge: "SQL · Easy",
      },
      {
        id: "sc-ecom-top-customers",
        title: {
          vi: "Top 2 bậc chi tiêu trọn đời theo từng thành phố",
          en: "Top 2 Lifetime Spend Ranks per City",
        },
        note: {
          vi: "Trả lời trực tiếp câu hỏi nghiệp vụ #2 của ShopFlow · DENSE_RANK() xử lý hòa điểm · Cùng bảng fact_orders & dim_customers",
          en: "Answers ShopFlow Business Question #2 · DENSE_RANK() tie handling · Shared fact_orders & dim_customers",
        },
        href: hrefOf({ name: "practice", area: "interviews", item: "sc-ecom-top-customers" }),
        tablesUsed: ["fact_orders", "dim_customers"],
        badge: "SQL · Medium",
      },
    ],
    qa: [
      {
        id: "sc-ecom-qa-1",
        stageRef: {
          vi: "Tình huống 1 · Nghẽn quy mô 10× (Scale & Cost)",
          en: "Case 1 · 10× Scale & Cost Bottleneck",
        },
        evidence: {
          kicker: {
            vi: "Telemetry sự cố · Flash Sale 11.11 (6 tháng sau Go-Live)",
            en: "Incident telemetry · 11.11 Flash Sale (6 months post-launch)",
          },
          metrics: [
            { label: { vi: "Lưu lượng đỉnh", en: "Peak volume" }, value: "5 TB / day (10×)" },
            { label: { vi: "Thời gian MERGE", en: "MERGE runtime" }, value: "148 min (SLA 60m)" },
            { label: { vi: "Tệp bị đọc", en: "Files scanned" }, value: "98% of table (no prune)" },
          ],
        },
        question: {
          vi: "Đợt Flash Sale khiến lượng đơn tăng 10× lên 5 TB/ngày. Job `MERGE INTO fact_orders` mỗi giờ bỗng vọt từ 8 phút lên 148 phút vì quét tới 98% dữ liệu lịch sử 2 năm. Nguyên nhân gốc và hướng khắc phục đúng?",
          en: "A Flash Sale spikes volume 10× to 5 TB/day. The hourly `MERGE INTO fact_orders` jumps from 8 min to 148 min, scanning 98% of 2 years of history. Root cause and best fix?",
        },
        answer: {
          vi: [
            "Câu lệnh `MERGE` chỉ đặt `ON target.order_item_id = src.order_item_id` mà thiếu điều kiện chặn trên cột partition `order_date`. Iceberg buộc phải mở toàn bộ metadata và file dữ liệu 2 năm để dò khớp dù batch mới chỉ chạm tới vài ngày gần nhất.",
            "Cách xử lý chuẩn: trích `MIN(order_date)` và `MAX(order_date)` (hoặc tập danh sách ngày thực tế bị ảnh hưởng, ví dụ đơn hoàn tiền `1004`) rồi đẩy thẳng vào mệnh đề `ON`, kết hợp `COPY-ON-WRITE` / `MERGE-ON-READ` phù hợp và compaction hằng đêm.",
          ],
          en: [
            "The `MERGE` predicate matched only `order_item_id` without bounding the partition column `order_date`, forcing Iceberg to scan 2 years of partitions even when updates touch only a few recent days.",
            "Fix: extract the distinct affected `order_date` range from the deduplicated micro-batch and add it to the `MERGE ON` clause, paired with nightly compaction and Merge-on-Read delete files for heavy update bursts.",
          ],
        },
        keyPoints: {
          vi: [
            "Luôn thêm điều kiện partition (`order_date`) vào mệnh đề `ON` của `MERGE`.",
            "Cân nhắc Merge-on-Read (MoR) khi tỷ lệ `UPDATE` hoàn tiền cao đột biến.",
          ],
          en: [
            "Always bound the partition column (`order_date`) in `MERGE ON`.",
            "Consider Merge-on-Read during update-heavy sales spikes.",
          ],
        },
        defenseOptions: [
          {
            text: {
              vi: "Thiếu biên partition `order_date` trong `MERGE ON` làm mất partition pruning — phải truyền tập `order_date` bị ảnh hưởng từ batch CDC vào mệnh đề `ON`.",
              en: "Missing `order_date` bounds in `MERGE ON` broke partition pruning — push affected `order_date` values from the CDC batch into the `ON` predicate.",
            },
            valid: true,
            why: {
              vi: "Đúng: thay vì quét 98% dữ liệu 2 năm, Spark chỉ chạm đúng 1–7 partition ngày có phát sinh đơn mới hoặc hoàn tiền.",
              en: "Correct: cuts scan scope from 98% of 2 years down to just the 1–7 affected daily partitions.",
            },
          },
          {
            text: {
              vi: "Đổi sang Merge-on-Read (position deletes) cho giờ Flash Sale và chạy compaction `rewrite_data_files` ngoài giờ cao điểm để giảm write amplification.",
              en: "Use Merge-on-Read (position deletes) during peak hours and schedule off-peak `rewrite_data_files` compaction to cut write amplification.",
            },
            valid: true,
            why: {
              vi: "Đúng: ghi lại nguyên cả file Parquet 256 MB chỉ để sửa 1 đơn hoàn tiền là cực tốn I/O lúc cao điểm.",
              en: "Correct: avoids rewriting entire 256 MB Parquet files for a handful of refund updates during peak traffic.",
            },
          },
          {
            text: {
              vi: "Xóa partition theo ngày rồi đổi sang partition theo `order_item_id` để Spark tìm khóa chính nhanh hơn.",
              en: "Replace daily partitioning with `order_item_id` partitioning so Spark locates keys faster.",
            },
            valid: false,
            why: {
              vi: "Bẫy small-file thảm họa: hàng tỷ giá trị `order_item_id` tạo ra hàng triệu thư mục nhỏ, làm query Planning chết hẳn.",
              en: "Catastrophic small-file trap: billions of distinct `order_item_id` values destroy Iceberg metadata planning.",
            },
          },
          {
            text: {
              vi: "Tăng gấp 10× số lượng Spark executor nhưng giữ nguyên câu `MERGE` quét 98% bảng.",
              en: "Throw 10× more Spark executors at the cluster while leaving the unpruned `MERGE` untouched.",
            },
            valid: false,
            why: {
              vi: "Bẫy đốt tiền: chi phí cloud tăng 10× nhưng vẫn tiếp tục phình lên tuyến tính theo lịch sử dữ liệu 3 năm, 5 năm.",
              en: "Cost trap: multiplies cloud spend 10× while runtime still grows linearly with multi-year history.",
            },
          },
        ],
      },
      {
        id: "sc-ecom-qa-2",
        stageRef: {
          vi: "Tình huống 2 · Thay đổi nghiệp vụ (Schema Evolution)",
          en: "Case 2 · Requirement Evolution (Partial Refunds)",
        },
        question: {
          vi: "Sau 6 tháng Go-Live, Kế toán thông báo: (1) Khách giờ được **hoàn tiền một phần theo từng dòng hàng** (VD: mua 2 chuột, trả 1 chuột), và (2) Báo cáo tháng 1 đã khóa sổ tuyệt đối không được nhảy số — phần hoàn tiền tháng 2 phải hạch toán sang tháng 2. Bạn nâng cấp mô hình dữ liệu thế nào?",
          en: "Six months post-launch, Finance introduces **partial line-item refunds** (buy 2 mice, return 1) and mandates that **closed January books never change** — February returns must post in February. How do you evolve the schema?",
        },
        answer: {
          vi: [
            "Không bao giờ chạy `UPDATE` ghi đè `status = 'refunded'` ngược lại lên dòng bán hàng của tháng 1 đã khóa sổ kế toán. Giữ nguyên `fact_order_items` là bảng sự kiện bán hàng bất biến (append-only).",
            "Bổ sung bảng sự kiện mới `fact_order_refunds` (hoặc thêm dòng bút toán âm có `event_type = 'refund'` kèm `event_date` của ngày hoàn tiền, gắn khóa `order_item_id` và `refund_amount`). Khi đó doanh thu tháng 1 đứng yên 100%, còn báo cáo tháng 2 trừ đúng giá trị 1 chuột bị hoàn.",
          ],
          en: [
            "Never `UPDATE` closed January sale rows in place. Keep `fact_order_items` immutable (append-only) for original sales.",
            "Add a dedicated `fact_order_refunds` fact table (grain = 1 row per refund line item, keyed by `refund_date_id` + `order_item_id` + `refund_amount`), or append signed adjustment rows stamped with the refund date. January books stay locked while February reflects the partial return accurately.",
          ],
        },
        keyPoints: {
          vi: [
            "Tách sự kiện bán hàng (`order_date`) và sự kiện hoàn tiền (`refund_date`) theo chuẩn kế toán.",
            "Hỗ trợ hoàn tiền từng phần và hoàn nhiều lần mà không sửa dòng lịch sử.",
          ],
          en: [
            "Separate sale events (`order_date`) from refund events (`refund_date`).",
            "Supports multiple partial refunds per line item without mutating closed periods.",
          ],
        },
        defenseOptions: [
          {
            text: {
              vi: "Giữ dòng bán tháng 1 bất biến và ghi nhận hoàn tiền thành sự kiện mới (bảng `fact_order_refunds` hoặc bút toán âm `refund_date = Feb`) mang đúng `refund_qty` và `refund_amount`.",
              en: "Keep January sale rows immutable and record returns as separate events (`fact_order_refunds` or signed reversal rows dated in Feb) carrying `refund_qty` and `refund_amount`.",
            },
            valid: true,
            why: {
              vi: "Đúng: bảo vệ sổ kế toán tháng 1 đã khóa, đồng thời hỗ trợ khách trả hàng từng phần nhiều lần tự nhiên.",
              en: "Correct: protects closed January books and models multiple partial returns cleanly.",
            },
          },
          {
            text: {
              vi: "Cung cấp semantic view `v_net_sales_daily` tính `SUM(gross_sales) - SUM(refund_amount)` theo từng ngày ghi sổ, giữ nguyên cả 2 chiều `as-was` lẫn `as-is` qua SCD2 `dim_products`.",
              en: "Expose a semantic view combining gross sales and refunds by accounting date while preserving `as-was` category attribution via SCD2 `dim_products`.",
            },
            valid: true,
            why: {
              vi: "Đúng: BI đọc 1 metric chuẩn duy nhất không bị lệch giữa đội Tài chính và đội Sản phẩm.",
              en: "Correct: keeps Finance and Merchandising aligned on a single governed net-revenue definition.",
            },
          },
          {
            text: {
              vi: "Chạy `UPDATE fact_order_items SET quantity = quantity - 1, line_amount = 35` thẳng vào partition tháng 1.",
              en: "Run `UPDATE fact_order_items SET quantity = quantity - 1, line_amount = 35` directly inside the January partition.",
            },
            valid: false,
            why: {
              vi: "Bẫy kiểm toán nghiêm trọng: làm doanh thu tháng 1 đã chốt sổ bị tụt xuống đột ngột và xóa mất dấu vết khách đã từng mua 2 chiếc.",
              en: "Audit failure: silently rewrites closed January revenue and erases the original purchase quantity.",
            },
          },
          {
            text: {
              vi: "Chuyển cột `status` sang kiểu mảng `ARRAY<STRING>` và giữ nguyên `net_amount = 0` mỗi khi có hoàn tiền một phần.",
              en: "Change `status` to an `ARRAY<STRING>` and zero out `net_amount = 0` whenever a line has any partial refund.",
            },
            valid: false,
            why: {
              vi: "Bẫy mất doanh thu: trả 1/2 chuột nhưng lại xóa toàn bộ tiền đơn hàng về 0 làm lệch sổ quỹ một nửa.",
              en: "Revenue loss bug: returning 1 of 2 items wipes out revenue for the item the customer kept.",
            },
          },
        ],
      },
      {
        id: "sc-ecom-qa-3",
        stageRef: {
          vi: "Tình huống 3 · Bắt bệnh sai số liệu ngầm (Postmortem)",
          en: "Case 3 · Silent Data Bug Postmortem",
        },
        evidence: {
          kicker: {
            vi: "Ticket khẩn cấp · Doanh thu tháng 1 trên Dashboard lệch +50% so với OLTP",
            en: "Urgent ticket · Jan dashboard revenue inflated +50% vs OLTP truth",
          },
          sqlSnippet: `SELECT
  p.category,
  SUM(oi.quantity * p.list_price) AS revenue,
  SUM(o.shipping_fee) AS shipping_total
FROM oltp_order_items oi
JOIN oltp_orders o ON o.order_id = oi.order_id
JOIN master_products p ON p.product_id = oi.product_id
WHERE o.status = 'completed'
GROUP BY p.category;`,
          tables: [
            {
              name: "oltp_truth (Jan 2025)",
              role: {
                vi: "Số đối soát chuẩn (đơn 1001 & 1003, Mechanical Keyboard giá gốc 90)",
                en: "Ground truth (orders 1001 & 1003; Keyboard bought at 90)",
              },
              columns: ["category", "revenue", "shipping_total"],
              rows: [
                ["Electronics", 160, 20],
                ["Office", 120, 15],
              ],
            },
            {
              name: "dashboard_buggy (Feb 15)",
              role: {
                vi: "Số sai trên BI sau khi Keyboard đổi giá niêm yết 90 → 110",
                en: "Broken BI output after Keyboard list_price changed 90 → 110",
              },
              columns: ["category", "revenue", "shipping_total"],
              rows: [
                ["Electronics", 180, 40],
                ["Office", 120, 15],
              ],
            },
          ],
        },
        question: {
          vi: "Đối chiếu hai bảng trên: tháng 1 của `Electronics` bị vọt doanh thu (`160 → 180`) và **phí ship bị nhân đôi (`20 → 40`)**. Chọn đủ 2 nguyên nhân & cách sửa triệt để trong SQL / Fact model?",
          en: "Compare both tables: Jan `Electronics` jumped (`160 → 180`) and **shipping doubled (`20 → 40`)**. Pick BOTH exact root causes & permanent fixes!",
        },
        answer: {
          vi: [
            "Lỗi 1 (lệch doanh thu `160 → 180`): câu query lấy `p.list_price` hiện tại từ `master_products` thay vì giá thực thu đóng băng `oi.unit_price` (hoặc cột `line_amount` trên Fact). Khi bàn phím đổi giá `90 → 110` vào tháng 2, toàn bộ doanh thu tháng 1 bị tính lại sai.",
            "Lỗi 2 (phí ship `20 → 40`): `oltp_orders.shipping_fee = 20` nằm ở cấp đơn hàng (`order_id = 1001`), nhưng đơn `1001` có 2 dòng hàng (`501` và `502`). Join xuống cấp dòng hàng rồi `SUM(o.shipping_fee)` đã cộng phí ship 2 lần!",
          ],
          en: [
            "Bug 1 (`160 → 180`): multiplying `oi.quantity * p.list_price` retroactively re-prices January sales whenever `master_products.list_price` changes. Always use frozen transacted `oi.unit_price` stored on the Fact.",
            "Bug 2 (`20 → 40`): `shipping_fee = 20` is an order-header measure repeated across both line items (`501` & `502`) of `order_id = 1001`. Summing it at line-item grain double-counts shipping; keep it in an order-grain fact or allocate proportionally once per order.",
          ],
        },
        keyPoints: {
          vi: [
            "Không bao giờ join ngược `list_price` ở dimension để nhân doanh thu lịch sử.",
            "Cột cấp đơn (`shipping_fee`) không bao giờ được `SUM` trực tiếp ở grain dòng hàng.",
          ],
          en: [
            "Never multiply historical quantity by current dimension `list_price`.",
            "Never `SUM` order-header measures directly at line-item grain.",
          ],
        },
        defenseOptions: [
          {
            text: {
              vi: "Thay `p.list_price` bằng giá thực bán đóng băng `oi.unit_price` trên Fact để đổi giá tháng 2 không bao giờ làm nhảy doanh thu tháng 1 (`160` giữ nguyên `160`).",
              en: "Replace `p.list_price` with immutable transacted `oi.unit_price` on the Fact so February price updates never alter January revenue (`160` stays `160`).",
            },
            valid: true,
            why: {
              vi: "Đúng: loại bỏ hoàn toàn nguyên nhân lệch `160 → 180`.",
              en: "Correct: fixes the `160 → 180` retroactive price mutation permanently.",
            },
          },
          {
            text: {
              vi: "Tách `shipping_fee` về đúng grain `fact_order_headers` (1 dòng / `order_id`) hoặc phân bổ theo tỷ trọng trước khi `SUM` ở cấp dòng hàng.",
              en: "Keep `shipping_fee` at order grain (`fact_order_headers`, 1 row per `order_id`) or allocate it across line items before summing.",
            },
            valid: true,
            why: {
              vi: "Đúng: triệt tiêu lỗi cộng phí ship lặp `20 → 40` trên đơn `1001` có 2 sản phẩm.",
              en: "Correct: eliminates the `20 → 40` shipping double-count on multi-item order `1001`.",
            },
          },
          {
            text: {
              vi: "Dùng `SUM(DISTINCT o.shipping_fee)` ngay trong query dòng hàng là đủ chính xác.",
              en: "Using `SUM(DISTINCT o.shipping_fee)` inside the line-item query fixes shipping safely.",
            },
            valid: false,
            why: {
              vi: "Bẫy mất dữ liệu ngầm: nếu 2 đơn khác nhau cùng có phí ship `15`, `SUM(DISTINCT)` sẽ gộp thành 1 đơn `15`!",
              en: "Silent undercount trap: collapses two distinct orders that happen to share the same `15` shipping fee.",
            },
          },
          {
            text: {
              vi: "Đổi `JOIN` thành `LEFT JOIN` giữa `oltp_order_items` và `oltp_orders` để tránh nhân đôi `shipping_fee`.",
              en: "Switch `JOIN` to `LEFT JOIN` between `oltp_order_items` and `oltp_orders` to stop doubling `shipping_fee`.",
            },
            valid: false,
            why: {
              vi: "Bẫy hiểu sai SQL: `LEFT JOIN` vẫn trả đủ cả 2 dòng `501` và `502` của đơn `1001` nên phí ship vẫn bị cộng 2 lần thành `40`.",
              en: "SQL misconception: `LEFT JOIN` still outputs both line rows (`501` & `502`) of order `1001`, keeping shipping doubled at `40`.",
            },
          },
        ],
      },
    ],
  },
  {
    id: "clickstream-analytics",
    company: "PulseWeb",
    domain: { vi: "Clickstream", en: "Clickstream" },
    level: "Senior",
    minutes: 55,
    title: {
      vi: "PulseWeb: Clickstream thời gian thực & phễu chuyển đổi",
      en: "PulseWeb: Real-Time Clickstream & Conversion Funnel",
    },
    summary: {
      vi: "Một bài toán liền mạch cho PulseWeb: từ log sự kiện thô có retry lặp (`event_id = 101`) → quyết định Kafka/Flink/Iceberg và lịch sử → tự thiết kế mô hình đa grain & công thức phễu → viết SQL sessionization → Phản biện sự cố.",
      en: "One continuous loop for PulseWeb: raw retried clickstream logs (`event_id = 101`) → Kafka/Flink/Iceberg and history decisions → live schema & funnel formula modeling → sessionization SQL → post-go-live defense.",
    },
    stack: ["Kafka", "Flink", "Iceberg", "Event Model", "Window SQL"],
    requirement: {
      context: {
        vi: "PulseWeb ghi nhận 50.000 sự kiện click/page_view mỗi giây từ web & mobile (có thể gửi trùng `event_id` khi mạng yếu). Đội Growth cần bảng phiên (session kết thúc sau 30 phút không hoạt động) cập nhật trong vòng 15 phút để đo phễu chuyển đổi từ trang `/pricing` theo từng nhóm trang vào đầu tiên.",
        en: "PulseWeb ingests 50,000 web/mobile clickstream events/sec (with client retry duplicates on `event_id`). Growth needs 30-minute inactivity sessions updated within 15 minutes to measure `/pricing` funnel conversion by entry page category.",
      },
      metrics: [
        { label: { vi: "Lưu lượng", en: "Throughput" }, value: "50k events / sec" },
        { label: { vi: "Quy tắc phiên", en: "Session Gap" }, value: "30 min inactivity" },
        { label: { vi: "SLA độ tươi", en: "Freshness SLA" }, value: "≤ 15 min" },
      ],
      goals: {
        vi: [
          "Phân vùng Kafka theo `anonymous_id`, khử trùng `event_id` và xử lý sự kiện đến trễ bằng watermark.",
          "Tự thiết kế lược đồ phân tích clickstream đa mức độ chi tiết (events / pages / users / conversions) và công thức phễu không fanout.",
          "Viết SQL chia phiên 30 phút và tính phễu chuyển đổi trang bảng giá không bị nhân dòng.",
        ],
        en: [
          "Partition Kafka by `anonymous_id`, deduplicate `event_id` retries, and handle late events with watermarks.",
          "Independently design a multi-grain clickstream analytical schema and fanout-safe funnel formulas.",
          "Write 30-minute sessionization SQL and fanout-safe pricing conversion funnel SQL.",
        ],
      },
    },
    sourceTables: [
      {
        name: "raw_clickstream_events",
        role: {
          vi: "Log sự kiện thô từ Web/Mobile SDK (có retry lặp event_id = 101)",
          en: "Raw SDK event log (contains retried event_id = 101)",
        },
        columns: ["event_id", "anonymous_id", "user_id", "page_url", "event_type", "event_ts"],
        rows: [
          [101, "anon_a", null, "/blog/sql-guide", "page_view", "2025-03-01 09:00:00"],
          [101, "anon_a", null, "/blog/sql-guide", "page_view", "2025-03-01 09:00:00"],
          [102, "anon_a", null, "/pricing", "page_view", "2025-03-01 09:30:00"],
          [103, "anon_a", "u_42", "/pricing/team", "click", "2025-03-01 10:01:00"],
          [104, "anon_b", null, "/pricing", "page_view", "2025-03-01 09:12:00"],
        ],
      },
      {
        name: "app_page_catalog",
        role: {
          vi: "Master Data URL & phân nhóm trang web",
          en: "Master URL & page category catalog",
        },
        columns: ["page_id", "url", "category"],
        rows: [
          [1, "/blog/sql-guide", "blog"],
          [2, "/landing/de-loop", "landing"],
          [3, "/pricing", "pricing"],
          [4, "/pricing/team", "pricing"],
          [5, "/checkout", "checkout"],
        ],
      },
      {
        name: "app_conversions",
        role: {
          vi: "Log chuyển đổi từ backend thanh toán/đăng ký (event 103 có 2 dòng!)",
          en: "Backend conversion log (trigger_event_id = 103 has 2 rows!)",
        },
        columns: ["conversion_id", "anonymous_id", "trigger_event_id", "conversion_type", "amount"],
        rows: [
          [501, "anon_a", 103, "signup", 0],
          [502, "anon_a", 103, "upgrade", 49],
          [503, "anon_c", 107, "upgrade", 99],
        ],
      },
    ],
    designDecisions: [
      {
        id: "click-kafka-key",
        stepLabel: {
          vi: "Quyết định 1 · Kafka Partition Key",
          en: "Decision 1 · Kafka Partition Key",
        },
        prompt: {
          vi: "Để Flink chia phiên 30 phút chính xác cho từng khách (như `anon_a` xem `09:00 → 09:30 → 10:01`) mà không phải shuffle chéo liên tục giữa các partition Kafka, nên chọn partition key nào?",
          en: "So Flink can compute 30-minute sessions per visitor (e.g. `anon_a` at `09:00 → 09:30 → 10:01`) without constant cross-partition reordering, which Kafka partition key fits best?",
        },
        options: [
          {
            text: {
              vi: "Partition theo `anonymous_id` để mọi sự kiện của cùng 1 khách đi vào cùng 1 partition theo đúng thứ tự.",
              en: "Partition by `anonymous_id` so every event for a visitor lands in order on the same partition.",
            },
            why: {
              vi: "Sessionization là phép toán stateful theo từng khách (`anonymous_id`). Giữ toàn bộ dòng `101`, `102`, `103` của `anon_a` cùng partition giúp Flink tính gap 30 phút tại chỗ.",
              en: "Sessionization is stateful per visitor. Keeping `anon_a`'s events `101`, `102`, `103` together lets Flink evaluate 30-min gaps locally.",
            },
          },
          {
            text: {
              vi: "Partition theo `page_url` để mọi sự kiện `/pricing` gom chung một chỗ.",
              en: "Partition by `page_url` so all `/pricing` events land together.",
            },
            why: {
              vi: "Vừa gây hot-partition cực nặng ở trang chủ/`/pricing`, vừa xé lẻ hành trình `anon_a` (`/blog` ở P1, `/pricing` ở P2) làm gãy phép chia phiên.",
              en: "Creates severe hot partitions on `/pricing` and splits `anon_a`'s journey across partitions, breaking session boundaries.",
            },
          },
          {
            text: {
              vi: "Không đặt key (round-robin hoàn toàn) để cân bằng tải tuyệt đối.",
              en: "Use no key (pure round-robin) for maximum balance.",
            },
            why: {
              vi: "Mất hoàn toàn thứ tự thời gian của từng khách và buộc Flink phải shuffle lại 50.000 events/s qua mạng.",
              en: "Destroys per-visitor ordering and forces a full network shuffle of 50k events/sec inside Flink.",
            },
          },
        ],
        correct: 0,
        explanation: {
          vi: "Chọn key khớp với khóa `GROUP BY` / `keyBy` của bài toán stateful (ở đây là `anonymous_id`) giảm tối đa network shuffle và giữ thứ tự cục bộ.",
          en: "Aligning the Kafka key with the stateful operator key (`anonymous_id`) eliminates unnecessary shuffles and preserves locality.",
        },
        tradeoff: {
          vi: "Cần lọc hoặc gắn salt cho traffic bot/crawler để 1 `anonymous_id` bất thường không làm nghẽn riêng 1 partition.",
          en: "Filter or isolate bot traffic so a single anomalous `anonymous_id` never skews a partition.",
        },
      },
      {
        id: "click-small-files",
        stepLabel: {
          vi: "Quyết định 2 · Tránh Small Files trên Iceberg",
          en: "Decision 2 · Preventing Iceberg Small Files",
        },
        prompt: {
          vi: "Flink ghi bảng `events` xuống S3/Iceberg mỗi 1 phút để bám SLA 15 phút. Sau 1 tuần, bảng phình lên hàng trăm nghìn file nhỏ khiến query phễu chậm gấp 10×. Xử lý thế nào?",
          en: "Flink commits to the Iceberg `events` table every minute to hit the 15-minute SLA, creating hundreds of thousands of tiny files. How do you fix this sustainably?",
        },
        options: [
          {
            text: {
              vi: "Partition `events` theo ngày (`event_date`), tăng chu kỳ commit Flink lên 2–5 phút và chạy lịch compaction `rewrite_data_files` (128–512 MB) kèm `expire_snapshots`.",
              en: "Partition by `event_date`, commit every 2–5 minutes, and schedule Iceberg `rewrite_data_files` (128–512 MB) plus `expire_snapshots`.",
            },
            why: {
              vi: "Vẫn dư sức đạt SLA ≤ 15 phút trong khi compaction gom sạch hàng trăm file nhỏ thành file Parquet tối ưu cho quét phân tích.",
              en: "Easily hits the 15-minute SLA while compaction consolidates micro-commits into analytics-grade Parquet files.",
            },
          },
          {
            text: {
              vi: "Chuyển từ Parquet sang lưu CSV không nén để ghi nhanh hơn.",
              en: "Switch storage from Parquet to uncompressed CSV for faster writes.",
            },
            why: {
              vi: "Tăng dung lượng S3 và băng thông đọc gấp 5–10× vì mất nén cột và predicate pushdown.",
              en: "Inflates S3 storage and scan costs 5–10× by losing columnar compression and predicate pushdown.",
            },
          },
          {
            text: {
              vi: "Thêm cột `anonymous_id` làm partition key để chia nhỏ thư mục.",
              en: "Add `anonymous_id` as a partition key to break up folders.",
            },
            why: {
              vi: "Càng làm bùng nổ small files nặng hơn gấp hàng nghìn lần vì số lượng `anonymous_id` quá lớn.",
              en: "Worsens small-file explosion by orders of magnitude due to unbounded `anonymous_id` cardinality.",
            },
          },
        ],
        correct: 0,
        explanation: {
          vi: "Partition hạt thô theo ngày + compaction định kỳ giữ được cả hai mục tiêu: ingest gần thời gian thực lẫn quét BI nhanh.",
          en: "Coarse daily partitioning plus scheduled compaction satisfies both near-real-time ingestion and fast funnel analytics.",
        },
        tradeoff: {
          vi: "Dành một phần compute nền nhỏ cho compaction hằng giờ/đêm để đổi lấy thời gian query nhanh và hóa đơn S3 GET thấp.",
          en: "Modest background compaction compute yields dramatically faster query planning and lower S3 GET bills.",
        },
      },
      {
        id: "click-late-data",
        stepLabel: {
          vi: "Quyết định 3 · Sự kiện retry & Watermark trễ",
          en: "Decision 3 · Retries, Deduplication & Watermarks",
        },
        prompt: {
          vi: "SDK gửi lặp `event_id = 101` (như dòng 1–2 trong `raw_clickstream_events`) và khách mất sóng 10 phút trong thang máy mới gửi bù. Cơ chế Flink nào vừa khử trùng vừa không rớt event trễ?",
          en: "The SDK retried `event_id = 101` (rows 1–2 in `raw_clickstream_events`) and mobile users flush buffered events 10 minutes late. How should Flink handle both?",
        },
        options: [
          {
            text: {
              vi: "Dùng Processing Time (giờ server nhận) và bỏ qua hoàn toàn `event_ts` lẫn khử trùng `event_id`.",
              en: "Use Processing Time only and skip `event_id` deduplication.",
            },
            why: {
              vi: "Làm sai thứ tự thực tế của `anon_a` khi mạng chập chờn và đếm đôi page view `101` làm méo tỷ lệ chuyển đổi.",
              en: "Scrambles real user sequences during mobile buffering and double-counts retried event `101`.",
            },
          },
          {
            text: {
              vi: "Khử trùng `event_id` trong RocksDB state có TTL (24h), dùng Event Time (`event_ts`) kèm Watermark + `allowedLateness` (15 phút) và đẩy event trễ hơn sang side-output reconcile hằng đêm.",
              en: "Deduplicate `event_id` in TTL-bounded RocksDB state (24h), use Event Time (`event_ts`) with Watermark + `allowedLateness` (15m), and route ultra-late events to a side-output reconciled nightly.",
            },
            why: {
              vi: "Cân bằng chuẩn giữa khử trùng chính xác (`101` chỉ tính 1 lần), cập nhật kịp mobile trễ 10 phút và giới hạn RAM/state.",
              en: "Handles retried `101` exactly once, absorbs 10-min mobile delays, and keeps RocksDB state bounded.",
            },
          },
          {
            text: {
              vi: "Giữ toàn bộ lịch sử `event_id` và state phiên vĩnh viễn trong RAM không đặt TTL.",
              en: "Keep every seen `event_id` and session in heap RAM forever with no TTL.",
            },
            why: {
              vi: "Với 50.000 events/s (~4,3 tỷ dòng/ngày), job sẽ crash OOM chỉ sau vài giờ chạy.",
              en: "At 50k events/sec (~4.3B rows/day), unbounded state triggers OOM crashes within hours.",
            },
          },
        ],
        correct: 1,
        explanation: {
          vi: "Event Time + Watermark + Dedupe có TTL là công thức sống còn để xử lý clickstream vừa chính xác vừa không nổ bộ nhớ.",
          en: "Event Time, bounded-lateness watermarks, and TTL-scoped deduplication deliver exactness without unbounded state growth.",
        },
        tradeoff: {
          vi: "Bảng đích `sessions` trên Iceberg phải hỗ trợ upsert/merge theo `session_id` khi sự kiện đến trễ làm kéo dài phiên cũ.",
          en: "Downstream Iceberg `sessions` must support idempotent upserts when late events extend an existing session.",
        },
      },
      {
        id: "click-serving",
        stepLabel: {
          vi: "Quyết định 4 · Tầng Serving & Chặn MAU sai",
          en: "Decision 4 · Serving Rollups & Non-Additive KPIs",
        },
        prompt: {
          vi: "Dashboard tăng trưởng 90 ngày cần mở dưới 1 giây nhưng PM muốn xem cả DAU lẫn MAU chính xác từ bảng tổng hợp ngày `daily_aggregates`. Thiết kế thế nào?",
          en: "The 90-day growth dashboard must load in <1s, and PM asks for both DAU and exact MAU from `daily_aggregates`. What design prevents metric corruption?",
        },
        options: [
          {
            text: {
              vi: "Lưu sketch `HyperLogLog` (HLL) / bitmap mỗi ngày để merge ra MAU xấp xỉ siêu nhanh (sai số <1%) hoặc tính distinct trực tiếp từ `sessions` gọn nhẹ; tuyệt đối không `SUM(daily_dau)`.",
              en: "Store daily `HyperLogLog` sketches (mergeable for <1%-error MAU) or compute distinct users from compact `sessions`; never `SUM(daily_dau)`.",
            },
            why: {
              vi: "User quay lại 10 ngày/tháng chỉ được đếm 1 lần trong MAU — HLL/bitmap cộng gộp được theo mọi khoảng ngày tùy ý mà vẫn dưới 1 giây.",
              en: "Returning users count once per month; HLL sketches merge across arbitrary date ranges in sub-second latency.",
            },
          },
          {
            text: {
              vi: "Cộng thẳng `SUM(daily_dau)` của 30 ngày liên tiếp để báo cáo MAU.",
              en: "Simply compute `SUM(daily_dau)` across 30 consecutive days for MAU.",
            },
            why: {
              vi: "Sai bản chất thống kê: `COUNT(DISTINCT user_id)` là chỉ số không cộng được (non-additive), cộng 30 ngày làm MAU phồng gấp 3–10× thực tế.",
              en: "Classic non-additive error: summing daily distinct counts over-reports MAU by 3–10×.",
            },
          },
          {
            text: {
              vi: "Xóa toàn bộ bảng `events` gốc sau khi `daily_aggregates` chạy xong để tiết kiệm S3.",
              en: "Drop raw `events` right after `daily_aggregates` completes to save S3 costs.",
            },
            why: {
              vi: "Mất khả năng tính lại phễu mới hay sửa bug quy tắc phiên 30 phút → 60 phút.",
              en: "Eliminates the ability to backfill, audit, or evolve funnel and session definitions.",
            },
          },
        ],
        correct: 0,
        explanation: {
          vi: "Hiểu rõ tính cộng (additive / semi-additive / non-additive) quyết định liệu rollup table có trả đúng số liệu dài hạn hay không.",
          en: "Respecting metric additivity separates trustworthy serving rollups from silently broken executive KPIs.",
        },
        tradeoff: {
          vi: "HLL đánh đổi ~0,8% sai số thống kê chuẩn lấy tốc độ truy vấn MAU mọi cửa sổ thời gian dưới 1 giây.",
          en: "HLL trades ~0.8% standard error for instant distinct counts across arbitrary date windows.",
        },
      },
    ],
    deepDesignLink: {
      href: hrefOf({
        name: "system",
        section: "roadmap",
        item: "cases",
        tab: "cases",
        q: "sys-cs-case-clickstream",
      }),
      label: {
        vi: "Mở thêm case thiết kế rẽ nhánh (Clickstream 15 phút)",
        en: "Open deep-dive branching case (15-min Clickstream)",
      },
    },
    modeling: {
      slug: "event-tracking",
      title: {
        vi: "Tự thiết kế mô hình Clickstream cho PulseWeb",
        en: "Design PulseWeb's Clickstream Schema from Scratch",
      },
      note: {
        vi: "Khử trùng `event_id = 101`, chọn đúng Dim + SCD2 cho phân nhóm URL, nối danh tính ẩn danh và viết công thức tính phễu `/pricing` tránh fanout `app_conversions`.",
        en: "Deduplicate `event_id = 101`, configure page/user dimensions + SCD2, and write fanout-safe `/pricing` funnel formulas against `app_conversions`.",
      },
      href: hrefOf({ name: "practice", area: "modeling", item: "event-tracking" }),
      entities: ["users", "pages", "events", "sessions", "conversions", "daily_aggregates"],
      businessQuestions: {
        vi: [
          "Đếm số sự kiện thuộc nhóm trang `pricing` sau khi khử trùng sự kiện retry (`event_id = 101`)?",
          "Tổng giá trị nâng cấp (`upgrade`) của khách `anon_a` chính xác là `49` (không bị nhân đôi vì `event_id = 103` có 2 dòng `signup` + `upgrade`)?",
          "Giữ nguyên báo cáo chuyển đổi theo danh mục trang (`as-was`) nếu `/pricing/team` đổi phân nhóm sau này?",
        ],
        en: [
          "Count pricing-category events after deduplicating SDK retry `event_id = 101`?",
          "Total upgrade revenue attributed to `anon_a` equals `49` (no M:N fanout from `signup` + `upgrade` on event `103`)?",
          "Preserve historical category attribution (`as-was`) if `/pricing/team` is recategorized later?",
        ],
      },
      constraints: {
        vi: [
          "`raw_clickstream_events` chứa dòng retry lặp y hệt (`event_id = 101` xuất hiện 2 lần).",
          "Khách ghé thăm mang `anonymous_id` trước khi đăng ký (`user_id` NULL) — không được lọc bỏ hành trình ẩn danh.",
          "1 sự kiện click (`event_id = 103`) có thể sinh nhiều dòng `app_conversions` (`signup = 0` và `upgrade = 49`) — cẩn thận bẫy fanout M:N.",
        ],
        en: [
          "`raw_clickstream_events` contains exact retry duplicates (`event_id = 101` appears twice).",
          "Visitors carry `anonymous_id` before signup (`user_id` is NULL) — never drop anonymous top-of-funnel rows.",
          "One event (`event_id = 103`) can spawn multiple `app_conversions` (`signup = 0` and `upgrade = 49`) — watch for M:N fanout.",
        ],
      },
      preflight: [
        {
          id: "click-pf-grain",
          label: { vi: "Bước 1 · Kiến trúc đa mức Grain", en: "Step 1 · Multi-Grain Architecture" },
          prompt: {
            vi: "Để đo cả sự kiện click chi tiết, phễu theo phiên 30 phút lẫn dashboard 90 ngày dưới 1 giây, nên chọn mô hình bảng nào?",
            en: "To support raw click events, 30-min session funnels, and sub-second 90-day dashboards, which table design works best?",
          },
          options: [
            {
              text: {
                vi: "Gộp tất cả vào duy nhất 1 bảng `sessions` rồi vứt bỏ log sự kiện gốc",
                en: "Store everything in a single `sessions` table and discard raw events",
              },
              why: {
                vi: "Không thể tính lại phễu mới hay thay đổi quy tắc phiên 30 phút → 60 phút nếu mất bảng `events` gốc.",
                en: "Loses raw `events`, making new funnel rules or session-timeout changes impossible.",
              },
            },
            {
              text: {
                vi: "Giữ tầng atomic `events` bất biến, tách `sessions` (30 phút), `conversions`, `pages` và bảng tổng hợp `daily_aggregates`",
                en: "Keep immutable atomic `events`, plus `sessions`, `conversions`, `pages`, and pre-aggregated `daily_aggregates`",
              },
              why: {
                vi: "Chuẩn xác: mỗi tầng phục vụ đúng SLA và câu hỏi nghiệp vụ mà không tốn scan thừa.",
                en: "Correct: each grain matches a distinct query latency SLA without redundant scans.",
              },
            },
            {
              text: {
                vi: "Lưu lặp nguyên chuỗi `page_url` và `category` trên mọi dòng `events` không cần bảng `pages`",
                en: "Repeat raw `page_url` and `category` strings on every `events` row with no `pages` dimension",
              },
              why: {
                vi: "Phình dung lượng gấp nhiều lần và phải sửa lại hàng tỷ dòng mỗi khi đội Growth đổi phân nhóm URL.",
                en: "Bloats storage massively and forces huge backfills whenever page categories change.",
              },
            },
          ],
          correct: 1,
        },
        {
          id: "click-pf-stitch",
          label: {
            vi: "Bước 2 · Hành trình ẩn danh & Fanout",
            en: "Step 2 · Anonymous Stitching & Fanout",
          },
          prompt: {
            vi: "Khách xem `/pricing` khi `user_id` còn NULL rồi mới đăng ký. Xử lý danh tính và join `conversions` thế nào cho đúng?",
            en: "Visitors view `/pricing` with NULL `user_id` before signing up. How should identity stitching and `conversions` joins work?",
          },
          options: [
            {
              text: {
                vi: "Lọc bỏ toàn bộ dòng `events` có `user_id IS NULL` trước khi nạp vào kho",
                en: "Drop all `events` rows where `user_id IS NULL` before loading",
              },
              why: {
                vi: "Làm mất sạch điểm chạm đầu phễu (`blog`, `landing`, `/pricing`) — sai hoàn toàn báo cáo chuyển đổi.",
                en: "Erases top-of-funnel attribution (`blog`, `landing`, `/pricing`) completely.",
              },
            },
            {
              text: {
                vi: "Giữ `anonymous_id` trên `events` bất biến, ánh xạ sang `users` khi đọc và gom grain theo `session_id` trước khi join `conversions`",
                en: "Keep `anonymous_id` on immutable `events`, stitch via `users` at read time, and pre-aggregate to `session_id` before joining `conversions`",
              },
              why: {
                vi: "Chuẩn xác: bảo toàn 100% hành trình ẩn danh và chặn hoàn toàn lỗi nhân dòng (fanout).",
                en: "Correct: preserves pre-signup attribution and prevents Cartesian join fanout.",
              },
            },
            {
              text: {
                vi: "Ghi đè `user_id` ngược vào mọi partition Parquet cũ mỗi lần có người đăng ký mới",
                en: "Overwrite `user_id` into every historical Parquet partition on each new signup",
              },
              why: {
                vi: "Cực chậm và tốn chi phí I/O trên 50.000 sự kiện/giây vì liên tục tạo file Parquet nhỏ.",
                en: "Prohibitively expensive at 50k events/sec and causes severe small-file churn.",
              },
            },
          ],
          correct: 1,
        },
      ],
    },
    queries: [
      {
        id: "sc-click-pricing-funnel",
        title: {
          vi: "Phễu chuyển đổi từ trang bảng giá theo nhóm trang vào",
          en: "Pricing Page Conversion Funnel by Entry Category",
        },
        note: {
          vi: "Trả lời câu hỏi nghiệp vụ #1 & #3 của PulseWeb · Chống fanout giữa events và conversions",
          en: "Answers PulseWeb Business Questions #1 & #3 · Fanout-safe events ↔ conversions join",
        },
        href: hrefOf({ name: "practice", area: "interviews", item: "sc-click-pricing-funnel" }),
        tablesUsed: ["pages", "sessions", "events", "conversions"],
        badge: "SQL · Medium",
      },
      {
        id: "sc-click-session-windows",
        title: {
          vi: "Khử trùng sự kiện & chia phiên 30 phút không hoạt động",
          en: "Deduplicate Events & 30-Minute Sessionization",
        },
        note: {
          vi: "Hiện thực đúng quy tắc phiên 30 phút (> 1800 giây) trên bảng raw events bị lặp event_id",
          en: "Implements the exact 30-minute (>1800s) inactivity rule on duplicated raw events",
        },
        href: hrefOf({ name: "practice", area: "interviews", item: "sc-click-session-windows" }),
        tablesUsed: ["events"],
        badge: "SQL · Hard",
      },
    ],
    qa: [
      {
        id: "sc-click-qa-1",
        stageRef: {
          vi: "Tình huống 1 · Nghẽn quy mô 10× (Flink State)",
          en: "Case 1 · 10× Scale & RocksDB State Explosion",
        },
        evidence: {
          kicker: {
            vi: "Telemetry sự cố · Đợt bot crawler tràn vào lúc 02:00 sáng",
            en: "Incident telemetry · Bot crawl spike at 02:00 AM",
          },
          metrics: [
            { label: { vi: "Lưu lượng đỉnh", en: "Peak ingress" }, value: "450k events/s (9×)" },
            {
              label: { vi: "RocksDB state", en: "State size" },
              value: "1.8 TB → Checkpoint timeout",
            },
            { label: { vi: "Kafka consumer lag", en: "Consumer lag" }, value: "42 min (SLA 15m)" },
          ],
        },
        question: {
          vi: "Bot crawler phát 450.000 events/s (đa số từ 3 `anonymous_id` ảo) khiến 1 task Flink phình state RocksDB lên 1,8 TB, checkpoint timeout liên tục và lag vọt 42 phút. Bạn xử lý thế nào?",
          en: "A bot crawl spikes traffic to 450k events/sec (mostly from 3 synthetic `anonymous_id`s), ballooning one Flink RocksDB task to 1.8 TB with checkpoint timeouts and 42m lag. How do you stabilize it?",
        },
        answer: {
          vi: [
            "Vì Kafka và Flink đều `keyBy(anonymous_id)`, 3 con bot dồn toàn bộ traffic vào đúng 3 subtask → backpressure chặn đứng checkpoint và làm trễ toàn bộ 99% người dùng thật.",
            "Cần đặt tầng lọc bot/rate-limit trước khi vào stateful sessionization (đẩy traffic bot sang nhánh log thô riêng để audit), bật RocksDB incremental checkpoint + TTL chặt trên dedupe/session state để chặn phình vô hạn.",
          ],
          en: [
            "Because Kafka and Flink key by `anonymous_id`, 3 bot IDs saturate 3 subtasks, causing checkpoint barriers to time out and stalling lag for real visitors.",
            "Route bot/anomalous `anonymous_id` traffic to a stateless quarantine topic before sessionization, enable RocksDB incremental checkpoints, and enforce strict state TTLs.",
          ],
        },
        keyPoints: {
          vi: [
            "Bảo vệ stateful operator khỏi hot-key bot bằng lọc/quarantine sớm.",
            "Bật incremental checkpointing + state TTL để thời gian checkpoint ổn định.",
          ],
          en: [
            "Shield stateful session operators by quarantining anomalous bot keys upstream.",
            "Combine incremental RocksDB checkpoints with strict state TTLs.",
          ],
        },
        defenseOptions: [
          {
            text: {
              vi: "Phát hiện & cách ly traffic bot (`user_agent`/rate limit) sang topic quarantine trước bước `keyBy(anonymous_id)` stateful.",
              en: "Detect and quarantine bot traffic (`user_agent`/rate-limit rules) before the stateful `keyBy(anonymous_id)` sessionizer.",
            },
            valid: true,
            why: {
              vi: "Đúng: giữ sạch số liệu phễu Growth đồng thời triệt tiêu nguyên nhân hot-key làm nghẽn Flink.",
              en: "Correct: protects Growth conversion metrics and eliminates the hot-key bottleneck simultaneously.",
            },
          },
          {
            text: {
              vi: "Bật RocksDB incremental checkpointing, tắt unaligned timeout quá ngắn và đặt state TTL rõ ràng cho khóa khử trùng `event_id`.",
              en: "Enable RocksDB incremental checkpoints, unaligned checkpoints under backpressure, and strict TTLs on `event_id` dedupe state.",
            },
            valid: true,
            why: {
              vi: "Đúng: giảm mạnh I/O checkpoint và chặn state phình vô hạn khi traffic đột biến.",
              en: "Correct: keeps checkpoint duration bounded and prevents runaway state growth during bursts.",
            },
          },
          {
            text: {
              vi: "Tăng độ trễ `allowedLateness` từ 15 phút lên 7 ngày để Flink giữ kỹ mọi sự kiện của bot.",
              en: "Raise `allowedLateness` from 15 minutes to 7 days so Flink keeps every bot event in state.",
            },
            valid: false,
            why: {
              vi: "Bẫy tự sát: làm state RocksDB phình thêm hàng chục lần và khiến OOM xảy ra nhanh hơn.",
              en: "Self-inflicted outage: explodes RocksDB state even further and accelerates OOM crashes.",
            },
          },
          {
            text: {
              vi: "Chuyển sang Kafka partition round-robin hoàn toàn và tắt checkpoint Flink để chạy nhanh hơn.",
              en: "Switch to keyless round-robin partitioning and disable Flink checkpointing for speed.",
            },
            valid: false,
            why: {
              vi: "Bẫy kép: tắt checkpoint đánh mất exactly-once khi crash, còn bỏ key làm gãy toàn bộ sessionization.",
              en: "Double trap: disables fault-tolerant recovery and breaks ordered per-visitor sessions.",
            },
          },
        ],
      },
      {
        id: "sc-click-qa-2",
        stageRef: {
          vi: "Tình huống 2 · Thay đổi nghiệp vụ (Cross-Device Identity)",
          en: "Case 2 · Requirement Evolution (Cross-Device QR Login)",
        },
        question: {
          vi: "6 tháng sau Go-Live, PulseWeb ra mắt **đăng nhập bằng mã QR**: khách đọc `/blog` trên máy tính (`anon_web`, `user_id = NULL`) rồi quét QR bằng app điện thoại (`u_42`) để nâng cấp gói `$49` sau 3 ngày. Bạn nối danh tính hồi tố thế nào mà không `UPDATE` bảng `events` 50k/s?",
          en: "Six months later, PulseWeb launches **QR login**: a visitor reads `/blog` on desktop (`anon_web`, `user_id = NULL`), then scans a QR code on mobile (`u_42`) to buy the `$49` plan 3 days later. How do you stitch attribution without mutating raw `events`?",
        },
        answer: {
          vi: [
            "Tuyệt đối giữ bảng raw `events` bất biến (append-only) với `anonymous_id` gốc của thiết bị. Ghi nhận sự kiện `identify(anon_web, u_42, identified_at)` vào bảng đồ thị danh tính (`identity_graph` / `users`).",
            "Khi chạy tầng Gold/attribution hằng giờ, nối `events` với `identity_graph` (dùng `COALESCE(id_map.user_id, e.anonymous_id)`) trong cửa sổ lookback 7–30 ngày để gán lại công đầu phễu cho `/blog` trên desktop mà không tốn một byte write-amplification nào vào raw lake.",
          ],
          en: [
            "Keep raw `events` immutable (append-only) with the original `anonymous_id`. Emit `identify(anon_web, u_42, identified_at)` events into a separate `identity_graph` / `users` mapping table.",
            "Resolve canonical identity (`COALESCE(map.user_id, e.anonymous_id)`) inside the Silver/Gold attribution view over a 7–30 day lookback window — zero raw Parquet rewrites required.",
          ],
        },
        keyPoints: {
          vi: [
            "Tách rời dữ liệu sự kiện bất biến khỏi bảng ánh xạ danh tính thay đổi theo thời gian.",
            "Đặt ranh giới lookback (VD: 7–30 ngày) để kiểm soát chi phí attribution hồi tố.",
          ],
          en: [
            "Decouple immutable raw event logs from evolving identity mappings.",
            "Bound retroactive attribution windows (e.g., 7–30 days) for predictable cost.",
          ],
        },
        defenseOptions: [
          {
            text: {
              vi: "Giữ `events` bất biến và phát sự kiện `identify(anon_web, u_42)` vào bảng `identity_graph` riêng để join ánh xạ ở tầng Silver/Gold.",
              en: "Keep raw `events` immutable and emit `identify(anon_web, u_42)` into a separate `identity_graph` resolved in Silver/Gold.",
            },
            valid: true,
            why: {
              vi: "Đúng: khôi phục trọn vẹn điểm chạm `/blog` trên desktop mà không gây bão rewrite file Parquet.",
              en: "Correct: recovers desktop `/blog` attribution without triggering expensive raw-lake rewrites.",
            },
          },
          {
            text: {
              vi: "Chốt cửa sổ attribution hồi tố rõ ràng (VD: 7 ngày hoặc 30 ngày) và tách riêng cột `resolved_user_id` khỏi `raw_anonymous_id` để có thể audit lại bất cứ lúc nào.",
              en: "Bound retroactive attribution windows (7–30 days) and store `resolved_user_id` alongside `raw_anonymous_id` for full auditability.",
            },
            valid: true,
            why: {
              vi: "Đúng: tránh quét vô hạn quá khứ mỗi đêm và giữ nguyên bằng chứng gốc khi debug mô hình phễu.",
              en: "Correct: keeps nightly recomputes bounded and preserves raw identifiers for audits.",
            },
          },
          {
            text: {
              vi: "Mỗi khi có 1 lượt quét QR, chạy `UPDATE raw_events SET user_id = 'u_42' WHERE anonymous_id = 'anon_web'` thẳng trên Iceberg 50k/s.",
              en: "On every QR scan, execute `UPDATE raw_events SET user_id = 'u_42' WHERE anonymous_id = 'anon_web'` directly on the 50k/s lake.",
            },
            valid: false,
            why: {
              vi: "Bẫy I/O và xung đột commit: mỗi đăng nhập sửa lại nhiều partition lịch sử sẽ nhấn chìm Iceberg catalog.",
              en: "Write-amplification trap: thousands of point updates per minute choke Iceberg commits and explode small files.",
            },
          },
          {
            text: {
              vi: "Bỏ qua toàn bộ sự kiện ẩn danh có `user_id IS NULL` trước khi vào kho vì không thể nối thiết bị.",
              en: "Drop every anonymous event (`user_id IS NULL`) at ingestion because cross-device stitching is hard.",
            },
            valid: false,
            why: {
              vi: "Bẫy sai nghiệp vụ: làm biến mất 100% doanh thu phễu đầu từ SEO/Blog và quảng cáo thu hút khách mới.",
              en: "Business bug: zeroes out top-of-funnel SEO, blog, and paid-acquisition attribution completely.",
            },
          },
        ],
      },
      {
        id: "sc-click-qa-3",
        stageRef: {
          vi: "Tình huống 3 · Bắt bệnh sai số liệu ngầm (Postmortem)",
          en: "Case 3 · Silent Data Bug Postmortem",
        },
        evidence: {
          kicker: {
            vi: "Ticket khẩn cấp · Doanh thu phễu `/pricing` của `anon_a` bị nhân đôi (`49 → 98`)",
            en: "Urgent ticket · `anon_a` `/pricing` funnel revenue doubled (`49 → 98`)",
          },
          sqlSnippet: `SELECT
  e.anonymous_id,
  COUNT(*) AS pricing_events,
  SUM(c.amount) AS attributed_revenue
FROM raw_clickstream_events e
LEFT JOIN app_conversions c
  ON c.anonymous_id = e.anonymous_id
WHERE e.page_url LIKE '/pricing%'
GROUP BY e.anonymous_id;`,
          tables: [
            {
              name: "truth_funnel",
              role: {
                vi: "Số chuẩn sau khử trùng (anon_a xem 2 trang pricing, nâng cấp 49)",
                en: "Truth (anon_a viewed 2 pricing URLs, upgraded once for 49)",
              },
              columns: ["anonymous_id", "pricing_events", "attributed_revenue"],
              rows: [
                ["anon_a", 2, 49],
                ["anon_b", 1, 0],
              ],
            },
            {
              name: "dashboard_buggy",
              role: {
                vi: "Số sai từ query trên (2 pricing × 2 conversions = 4 dòng!)",
                en: "Broken BI output (2 pricing views × 2 conversions = 4 rows!)",
              },
              columns: ["anonymous_id", "pricing_events", "attributed_revenue"],
              rows: [
                ["anon_a", 4, 98],
                ["anon_b", 1, 0],
              ],
            },
          ],
        },
        question: {
          vi: "Vì sao `anon_a` bị phồng cả `pricing_events` (`2 → 4`) lẫn `attributed_revenue` (`49 → 98`)? Chọn đủ 2 nhận định & cách sửa chuẩn xác!",
          en: "Why did `anon_a` inflate in BOTH `pricing_events` (`2 → 4`) and `attributed_revenue` (`49 → 98`)? Select BOTH valid diagnostics & fixes!",
        },
        answer: {
          vi: [
            "Khách `anon_a` có 2 dòng pricing (`event_id = 102`, `103`) và 2 dòng trong `app_conversions` (`501 signup = 0`, `502 upgrade = 49`). Join trực tiếp theo `anonymous_id` tạo tích Descartes **2 × 2 = 4 dòng**, nhân đôi cả số lượt xem trang lẫn số tiền nâng cấp!",
            "Cách sửa an toàn là tổng hợp/khử trùng từng vế về đúng grain `1 dòng / anonymous_id` (hoặc `session_id`) trong CTE riêng — sau khi đã khử trùng `event_id` retry — rồi mới `LEFT JOIN`.",
          ],
          en: [
            "`anon_a` has 2 pricing rows (`event_id = 102`, `103`) and 2 rows in `app_conversions` (`501 signup = 0`, `502 upgrade = 49`). Joining directly on `anonymous_id` creates a **2 × 2 = 4-row Cartesian fanout**, doubling both counts and revenue!",
            "Fix: deduplicate retried `event_id`s first, pre-aggregate both `events` and `conversions` to 1 row per `anonymous_id` (or `session_id`) in separate CTEs, and then `LEFT JOIN`.",
          ],
        },
        keyPoints: {
          vi: [
            "Luôn kiểm tra quan hệ grain hai vế trước khi JOIN (đây là M:N trá hình).",
            "Tuyệt đối không dùng `SUM(DISTINCT amount)` để chữa cháy fanout.",
          ],
          en: [
            "Check left/right cardinality before every JOIN to catch hidden M:N fanout.",
            "Never patch fanout with `SUM(DISTINCT amount)`.",
          ],
        },
        defenseOptions: [
          {
            text: {
              vi: "2 dòng `/pricing` (`102`, `103`) join với 2 dòng `app_conversions` (`signup`, `upgrade`) gây fanout M:N 2 × 2 = 4 dòng, nhân đôi cả `COUNT(*)` lẫn `SUM(c.amount)`.",
              en: "2 `/pricing` rows (`102`, `103`) joined with 2 `app_conversions` (`signup`, `upgrade`) cause a 2 × 2 = 4-row M:N fanout, doubling both counts and sums.",
            },
            valid: true,
            why: {
              vi: "Đúng: đây chính xác là nguyên nhân biến `(2, 49)` thành `(4, 98)` trên dashboard.",
              en: "Correct: accounts exactly for `(2, 49)` turning into `(4, 98)`.",
            },
          },
          {
            text: {
              vi: "Khử trùng `event_id`, gom `events` và `app_conversions` thành 2 CTE ở cùng grain `1 dòng / anonymous_id` (hoặc `session_id`) rồi mới `LEFT JOIN`.",
              en: "Deduplicate `event_id`, pre-aggregate `events` and `app_conversions` in separate CTEs at 1 row per `anonymous_id` (or `session_id`), then `LEFT JOIN`.",
            },
            valid: true,
            why: {
              vi: "Đúng: khóa chặt phép nối 1:1 và bảo toàn cả khách xem giá nhưng chưa mua như `anon_b`.",
              en: "Correct: enforces a clean 1:1 join while preserving non-converting visitor `anon_b`.",
            },
          },
          {
            text: {
              vi: "Dùng `SUM(DISTINCT c.amount)` và `INNER JOIN` thay cho CTE để query ngắn gọn hơn.",
              en: "Use `SUM(DISTINCT c.amount)` with `INNER JOIN` instead of CTEs for shorter SQL.",
            },
            valid: false,
            why: {
              vi: "Bẫy kép: `INNER JOIN` xóa sạch khách chưa mua `anon_b` (làm tỷ lệ chuyển đổi thành 100%), còn `SUM(DISTINCT)` làm mất đơn nếu 2 khách/lần nâng cấp trùng mức giá `49`.",
              en: "Double bug: `INNER JOIN` drops non-converter `anon_b` (fake 100% CVR) and `SUM(DISTINCT)` deletes legitimate duplicate `$49` upgrades.",
            },
          },
          {
            text: {
              vi: "Thêm điều kiện `WHERE c.conversion_type = 'upgrade'` vào cuối câu query hiện tại là đủ.",
              en: "Simply append `WHERE c.conversion_type = 'upgrade'` to the existing query.",
            },
            valid: false,
            why: {
              vi: "Vẫn sai kép: vừa biến `LEFT JOIN` thành `INNER JOIN` xóa mất `anon_b`, vừa vẫn nhân đôi `$49 → $98` vì `anon_a` có 2 dòng `/pricing`!",
              en: "Still doubly broken: drops `anon_b` AND keeps `anon_a` doubled at `$98` because `anon_a` has 2 pricing views!",
            },
          },
        ],
      },
    ],
  },
  {
    id: "ride-hailing",
    company: "VeloRide",
    domain: { vi: "Ride-Hailing", en: "Ride-Hailing" },
    level: "Middle",
    minutes: 50,
    title: {
      vi: "VeloRide: Phân tích chuyến đi, tài xế & tuyến đường gọi xe",
      en: "VeloRide: Ride-Hailing Trips, Drivers & Routes Analytics",
    },
    summary: {
      vi: "Một bài toán liền mạch cho ứng dụng gọi xe VeloRide: từ bảng đặt xe OLTP & tài khoản gộp → quyết định Spark/Skew/Serving và lịch sử → tự thiết kế Dual-FK `locations` & công thức điểm tài xế → SQL hiệu suất & tuyến nóng → Phản biện sự cố.",
      en: "One unified loop for VeloRide: operational bookings & unified accounts → Spark/Skew/Serving and history decisions → Dual-FK `locations` & rating formulas → driver scorecard & route SQL → post-go-live defense.",
    },
    stack: ["Kafka", "Spark / PySpark", "Dual-FK Modeling", "Role-Playing Dim", "SQL"],
    requirement: {
      context: {
        vi: "VeloRide vận hành dịch vụ gọi xe tại Hà Nội và TP.HCM với 1,5 triệu chuyến mỗi ngày. Đội vận hành cần bảng hiệu suất tài xế (số chuyến hoàn thành, thu nhập, điểm chấm từ hành khách) và bản đồ tuyến đón → trả nóng nhất mỗi thành phố (như Sân bay Nội Bài → Hoàn Kiếm) để điều phối xe giờ cao điểm.",
        en: "VeloRide operates ride-hailing across Hanoi and HCMC with 1.5M trips/day. Operations needs driver scorecards (completed trips, earnings, rider-only ratings) and the busiest directed pickup → dropoff routes per city for peak fleet dispatch.",
      },
      metrics: [
        { label: { vi: "Quy mô", en: "Scale" }, value: "1.5M trips / day" },
        { label: { vi: "Điểm nóng", en: "Hot Zones" }, value: "Airports (10× skew)" },
        { label: { vi: "Đánh giá", en: "Ratings" }, value: "Two-way (rider & driver)" },
      ],
      goals: {
        vi: [
          "Xử lý skew tại các điểm đón sân bay giờ cao điểm và đảm bảo ghi idempotent khi trạng thái chuyến/đánh giá cập nhật.",
          "Tự thiết kế lược đồ phân tích chuyến đi, tài xế, hành khách, khu vực đón–trả (Role-Playing) và công thức điểm tài xế không làm lệch AVG.",
          "Viết SQL bảng hiệu suất tài xế (không nhân đôi cước phí khi join đánh giá) và xếp hạng tuyến đón–trả phổ biến nhất mỗi thành phố.",
        ],
        en: [
          "Handle airport peak-hour skew and idempotent trip/rating state transitions cleanly.",
          "Independently design trips, drivers, riders, Role-Playing `locations`, and NULL-safe rider rating formulas.",
          "Write fanout-free driver scorecard SQL and top pickup-to-dropoff route SQL.",
        ],
      },
    },
    sourceTables: [
      {
        name: "oltp_trip_bookings",
        role: {
          vi: "Bảng đặt chuyến OLTP (chứa thẳng tên vùng đón/trả)",
          en: "OLTP booking log (embeds pickup/dropoff zone strings)",
        },
        columns: [
          "trip_id",
          "rider_id",
          "driver_id",
          "pickup_zone",
          "dropoff_zone",
          "city",
          "fare",
          "status",
        ],
        rows: [
          [101, 50, 1, "Noi Bai Airport", "Hoan Kiem", "Hanoi", 320, "completed"],
          [102, 51, 1, "Noi Bai Airport", "Hoan Kiem", "Hanoi", 340, "completed"],
          [103, 52, 1, "Hoan Kiem", "Cau Giay", "Hanoi", 90, "cancelled"],
          [104, 53, 2, "Hoan Kiem", "Cau Giay", "Hanoi", 95, "completed"],
          [105, 54, 3, "Tan Son Nhat", "District 1", "HCMC", 250, "completed"],
          [106, 55, 4, "Tan Son Nhat", "District 1", "HCMC", 110, "cancelled"],
        ],
      },
      {
        name: "master_accounts",
        role: {
          vi: "Master Data tài khoản gộp (tài xế & khách chung bảng, nhiều cột NULL)",
          en: "Unified account master (riders & drivers mixed with sparse NULLs)",
        },
        columns: ["account_id", "name", "role", "vehicle_type", "license_no", "city"],
        rows: [
          [1, "Minh", "driver", "Sedan", "HN-8821", "Hanoi"],
          [2, "Nam", "driver", "Bike", "HN-3310", "Hanoi"],
          [3, "Linh", "driver", "SUV", "SG-9942", "HCMC"],
          [50, "Lan", "rider", null, null, "Hanoi"],
          [51, "Huy", "rider", null, null, "Hanoi"],
        ],
      },
      {
        name: "oltp_trip_feedback",
        role: {
          vi: "Bảng phản hồi sau chuyến (cả 2 chiều khách ↔ tài xế, trip 101 có 2 dòng!)",
          en: "Post-trip feedback log (both rider & driver; trip 101 has 2 rows!)",
        },
        columns: ["feedback_id", "trip_id", "author_role", "score", "submitted_at"],
        rows: [
          [1, 101, "rider", 5, "2025-04-01 09:30:00"],
          [2, 101, "driver", 4, "2025-04-01 09:35:00"],
          [3, 102, "rider", 4, "2025-04-02 12:10:00"],
          [4, 104, "driver", 5, "2025-04-02 18:05:00"],
          [5, 105, "rider", 5, "2025-04-03 08:20:00"],
        ],
      },
    ],
    designDecisions: [
      {
        id: "ride-ingestion",
        stepLabel: {
          vi: "Quyết định 1 · Tách luồng Trip & Rating trễ",
          en: "Decision 1 · Decoupling Trips & Delayed Ratings",
        },
        prompt: {
          vi: "Trong `oltp_trip_feedback`, hành khách thường gửi đánh giá muộn 1–3 ngày sau khi chuyến đi kết thúc. Pipeline cập nhật hiệu suất tài xế hằng ngày nên kéo dữ liệu thế nào?",
          en: "Riders often submit feedback in `oltp_trip_feedback` 1–3 days post-trip. How should the daily driver scorecard pipeline ingest trips and ratings?",
        },
        options: [
          {
            text: {
              vi: "Bỏ qua mọi dòng đánh giá gửi muộn quá 1 giờ sau khi chuyến đi kết thúc.",
              en: "Discard feedback arriving more than 1 hour after trip completion.",
            },
            why: {
              vi: "Đánh mất phần lớn đánh giá thật từ khách hàng mở lại app ngày hôm sau, làm điểm tài xế bị sai lệch nặng.",
              en: "Drops legitimate next-day rider reviews, skewing driver quality scores severely.",
            },
          },
          {
            text: {
              vi: "Tách riêng bảng `trips` và `ratings` theo đúng thời điểm sự kiện; job scorecard chạy cửa sổ lookback 7 ngày và overwrite partition ngày idempotent.",
              en: "Keep `trips` and `ratings` decoupled; run the daily scorecard with a 7-day rolling lookback window and idempotent partition overwrite.",
            },
            why: {
              vi: "Doanh thu chuyến đi có ngay trong ngày, còn đánh giá trễ vẫn tự động hòa vào bảng hiệu suất tài xế mà không cần khóa bảng cũ.",
              en: "Delivers same-day trip revenue while seamlessly absorbing late rider ratings on every run.",
            },
          },
          {
            text: {
              vi: "Chờ đủ 7 ngày mới nạp dữ liệu `trips` vào kho phân tích.",
              en: "Delay loading `trips` into the warehouse by 7 days.",
            },
            why: {
              vi: "Phá hủy hoàn toàn mục tiêu điều phối xe theo ngày và theo dõi doanh thu thời gian thực của đội vận hành.",
              en: "Breaks daily fleet dispatch and operations visibility completely.",
            },
          },
        ],
        correct: 1,
        explanation: {
          vi: "Không bao giờ ép hai sự kiện có vòng đời khác nhau (`trips` tức thì vs `ratings` trễ 1–3 ngày) phải chờ nhau mới được nạp vào Lakehouse.",
          en: "Never stall fast-arriving facts (`trips`) behind delayed companion events (`ratings`).",
        },
        tradeoff: {
          vi: "Tính lại cửa sổ 7 ngày gần nhất mỗi đêm tốn thêm một lượng compute rất nhỏ nhưng đổi lấy pipeline đơn giản, luôn idempotent.",
          en: "Recomputing a small 7-day window trades minor compute for dead-simple idempotency.",
        },
      },
      {
        id: "ride-skew",
        stepLabel: {
          vi: "Quyết định 2 · Xử lý Data Skew tại Sân bay",
          en: "Decision 2 · Handling Airport Hot-Zone Skew",
        },
        prompt: {
          vi: "Job Spark tổng hợp tuyến đón–trả theo `pickup_location_id` bị treo ở 2 task cuối cùng vì `Noi Bai Airport` và `Tan Son Nhat` có lượng chuyến gấp 10× mọi quận khác. Hướng xử lý chuẩn?",
          en: "Your Spark route aggregation stalls on 2 straggler tasks because `Noi Bai Airport` and `Tan Son Nhat` carry 10× more trips than other zones. Best fix?",
        },
        options: [
          {
            text: {
              vi: "Gom tổng 2 pha bằng Key Salting (gắn salt `0..N` cho khóa nóng rồi gộp lại theo khóa gốc) và Broadcast Hash Join bảng `locations` nhỏ.",
              en: "Use two-phase salted aggregation for hot pickup keys and Broadcast Hash Join the compact `locations` dimension.",
            },
            why: {
              vi: "Loại bỏ shuffle với bảng `locations` và san đều tải sân bay Nội Bài / Tân Sơn Nhất ra toàn bộ cluster executor.",
              en: "Eliminates dimension shuffles and spreads airport traffic evenly across executors.",
            },
          },
          {
            text: {
              vi: "Tăng `spark.sql.shuffle.partitions` lên 10.000 nhưng giữ nguyên khóa `pickup_location_id`.",
              en: "Raise `spark.sql.shuffle.partitions` to 10,000 while keeping `pickup_location_id` unchanged.",
            },
            why: {
              vi: "Không có tác dụng: mọi chuyến tại `Noi Bai Airport` vẫn hash vào đúng 1 partition duy nhất, tạo thêm 9.999 task rỗng vô ích.",
              en: "Useless against skew: every `Noi Bai Airport` row still hashes to a single partition while creating 9,999 empty tasks.",
            },
          },
          {
            text: {
              vi: "Lọc bỏ hoàn toàn các chuyến xuất phát từ sân bay khỏi bảng phân tích.",
              en: "Filter out airport pickups from the analytics pipeline.",
            },
            why: {
              vi: "Sai nghiêm trọng nghiệp vụ: sân bay là tuyến có giá trị cước cao nhất (320–340k/chuyến) và cần điều phối xe nhất.",
              en: "Critical business bug: airports are the highest-fare, highest-priority dispatch zones.",
            },
          },
        ],
        correct: 0,
        explanation: {
          vi: "Tăng số partition không chia nhỏ được 1 hot-key. Chỉ có Broadcast Join (cho bảng nhỏ) và Salting / AQE Skew Join mới triệt tiêu được straggler task.",
          en: "Adding partitions never splits a single hot key; Broadcast Joins and Salting/AQE eliminate straggler tasks directly.",
        },
        tradeoff: {
          vi: "Salting thêm 1 vòng gom nhỏ nhưng rút ngắn tail latency từ hàng chục phút xuống vài chục giây.",
          en: "Adds a lightweight second aggregation stage to slash tail latency from tens of minutes to seconds.",
        },
      },
      {
        id: "ride-udf",
        stepLabel: {
          vi: "Quyết định 3 · Tối ưu PySpark (Loại bỏ Python UDF)",
          en: "Decision 3 · Eliminating Row-by-Row Python UDFs",
        },
        prompt: {
          vi: "Kỹ sư viết Python UDF trong PySpark để tính cờ chuyến hoàn thành & phân hạng khoảng cách trên 1,5 triệu chuyến/ngày làm job chậm gấp 5×. Chọn cách tối ưu đúng?",
          en: "A row-by-row Python UDF classifies 1.5M trips/day in PySpark, slowing the job 5×. What is the right fix?",
        },
        options: [
          {
            text: {
              vi: "Thay Python UDF bằng biểu thức native `F.when(...).otherwise(...)` của Spark SQL để Catalyst tối ưu và chạy thẳng trong JVM (Whole-Stage Codegen).",
              en: "Replace the Python UDF with native Spark `F.when(...).otherwise(...)` so Catalyst compiles it in JVM Whole-Stage Codegen.",
            },
            why: {
              vi: "Loại bỏ hoàn toàn chi phí serialize JVM ↔ Python cho từng dòng, nhanh hơn gấp nhiều lần và không tốn RAM phụ.",
              en: "Removes per-row JVM ↔ Python serialization overhead and unlocks full Catalyst optimization.",
            },
          },
          {
            text: {
              vi: "Gọi `.collect()` kéo toàn bộ bảng về driver rồi chạy vòng lặp `for` bằng Python thuần.",
              en: "Call `.collect()` onto the driver and loop in pure Python.",
            },
            why: {
              vi: "Bẫy OOM kinh điển: kéo 1,5 triệu dòng (và 15 triệu dòng ngày lễ) về 1 node driver sẽ sập ứng dụng ngay lập tức.",
              en: "Classic driver OOM crash: pulling millions of rows to a single node eliminates distributed compute.",
            },
          },
          {
            text: {
              vi: "Ép kiểu tất cả cột số sang chuỗi trước khi truyền vào Python UDF.",
              en: "Cast every numeric column to strings before calling the Python UDF.",
            },
            why: {
              vi: "Càng làm phình dữ liệu và tốn thêm CPU serialize/parse chuỗi qua pipe Python.",
              en: "Inflates serialization cost and memory usage even further.",
            },
          },
        ],
        correct: 0,
        explanation: {
          vi: "Quy tắc vàng trên PySpark: luôn ưu tiên Native Spark SQL expressions → Vectorized Pandas UDF → Python UDF thuần là lựa chọn cuối cùng.",
          en: "PySpark golden rule: Native Spark expressions first, vectorized Pandas UDFs second, scalar Python UDFs last.",
        },
        tradeoff: {
          vi: "Chỉ dùng Pandas UDF khi bắt buộc phải gọi thư viện chuyên sâu (SciPy/geospatial) không có sẵn trong Spark SQL.",
          en: "Reserve Pandas UDFs strictly for specialized Python libraries unavailable natively in Spark SQL.",
        },
      },
      {
        id: "ride-quality",
        stepLabel: {
          vi: "Quyết định 4 · Kiểm định Fanout & Tài xế mới",
          en: "Decision 4 · Driver Scorecard Quality Checks",
        },
        prompt: {
          vi: "Trước khi xuất bản bảng `driver_scorecard` hằng ngày cho đội vận hành trả thưởng, invariant kiểm thử nào chặn được lỗi mất tài xế mới (`Nam` chưa có rating) và nhân đôi cước phí?",
          en: "Before publishing the daily `driver_scorecard` used for driver payouts, which automated invariant blocks both dropped unrated drivers and doubled fares?",
        },
        options: [
          {
            text: {
              vi: "Đối soát `COUNT(DISTINCT driver_id)` phải khớp 100% tài xế có chuyến hoàn thành, `SUM(total_fare)` trên scorecard = `SUM(fare)` trên `trips WHERE status = 'completed'`, và `avg_rating` nằm trong `[1, 5]` hoặc `NULL`.",
              en: "Verify distinct driver count matches completed drivers, `SUM(total_fare)` reconciles exactly against `trips WHERE status = 'completed'`, and `avg_rating` is in `[1, 5]` or `NULL`.",
            },
            why: {
              vi: "Bắt dính cả 3 bug nguy hiểm nhất: mất tài xế `Nam`, fanout nhân đôi cước chuyến `101`, và lỗi gán `0` sao sai khi tài xế chưa có đánh giá.",
              en: "Catches all three payout bugs: dropped driver `Nam`, fanout on trip `101`, and `COALESCE(score, 0)` rating corruption.",
            },
          },
          {
            text: {
              vi: "Chỉ kiểm tra bảng có ít nhất 1 dòng và không có `NULL` ở cột `avg_rating`.",
              en: "Only check that the table is non-empty and `avg_rating` has zero `NULL` values.",
            },
            why: {
              vi: "Cấm `NULL` ở `avg_rating` sẽ ép kỹ sư gán `0` sao cho tài xế chưa có đánh giá hoặc xóa sạch tài xế mới như `Nam`!",
              en: "Forbidding `NULL` on `avg_rating` forces engineers to either fill `0` stars or drop unrated drivers like `Nam`!",
            },
          },
          {
            text: {
              vi: "Chỉ đối chiếu `COUNT(*)` tổng số chuyến bao gồm cả chuyến `cancelled`.",
              en: "Only check total `COUNT(*)` across both completed and cancelled trips.",
            },
            why: {
              vi: "Không phát hiện được cước phí chuyến `103` (`cancelled`, 90) bị cộng nhầm hay chuyến `101` (320) bị cộng 2 lần.",
              en: "Misses cancelled fare leakage (`trip_id = 103`) and doubled fares on `trip_id = 101`.",
            },
          },
        ],
        correct: 0,
        explanation: {
          vi: "Kiểm định đối soát tổng tài chính (`SUM(total_fare)`) và miền giá trị hợp lệ (`[1, 5] OR NULL`) bảo vệ trực tiếp bảng tính lương thưởng tài xế.",
          en: "Reconciling financial sums and valid rating domains (`[1, 5] OR NULL`) directly safeguards driver payout accuracy.",
        },
        tradeoff: {
          vi: "Cần quy định rõ trên dashboard UI cách hiển thị tài xế mới có `avg_rating = NULL` (ví dụ: hiển thị nhãn `'Chưa có đánh giá'` thay vì `0.0`).",
          en: "Pair `NULL` ratings with clear BI formatting (`'Unrated'` instead of `0.0`).",
        },
      },
    ],
    modeling: {
      slug: "ride-sharing",
      title: {
        vi: "Tự thiết kế mô hình gọi xe cho VeloRide",
        en: "Design VeloRide's Ride-Hailing Schema from Scratch",
      },
      note: {
        vi: "Chốt grain `trip_id`, tách `drivers` & `riders` tránh NULL thưa, dựng Role-Playing `locations` (2 FK đón/trả) và viết công thức cước phí + điểm chấm `rider` chuẩn xác.",
        en: "Lock `trip_id` grain, split `drivers`/`riders` without sparse NULLs, wire Role-Playing `locations` (dual FKs), and write completed fare + rider-only rating formulas.",
      },
      href: hrefOf({ name: "practice", area: "modeling", item: "ride-sharing" }),
      entities: ["riders", "drivers", "locations", "trips", "ratings"],
      businessQuestions: {
        vi: [
          "Tổng cước phí & số chuyến hoàn thành theo tài xế (loại bỏ chuyến `cancelled` như `103`, `106`)?",
          "Tuyến đón → trả nóng nhất mỗi thành phố qua Role-Playing `locations` (2 khóa ngoại đón/trả)?",
          "Điểm đánh giá trung bình chỉ lấy từ hành khách (`author_role = 'rider'`) và giữ `NULL` cho tài xế chưa có đánh giá như `Nam`?",
        ],
        en: [
          "Completed trips & total fare per driver (excluding cancelled trips `103`, `106`)?",
          "Busiest directed pickup → dropoff routes per city via Role-Playing `locations` (dual FKs)?",
          "Average rating from riders only (`author_role = 'rider'`), keeping unrated drivers like `Nam` at `NULL` (not `0`)?",
        ],
      },
      constraints: {
        vi: [
          "Bảng `master_accounts` đang trộn chung hành khách và tài xế — hành khách có cột `vehicle_type`, `license_no` bị NULL.",
          "Mỗi chuyến (`oltp_trip_bookings`) tham chiếu 2 đầu địa điểm (đón & trả) đang lưu chuỗi lặp lại.",
          "Phản hồi (`oltp_trip_feedback`) có cả 2 chiều khách ↔ tài xế và gửi trễ 1–3 ngày (chuyến `101` có 2 dòng!).",
        ],
        en: [
          "`master_accounts` mixes riders and drivers — rider rows carry sparse NULLs for `vehicle_type` and `license_no`.",
          "Every trip (`oltp_trip_bookings`) needs two location links (pickup & dropoff) currently embedded as strings.",
          "Feedback (`oltp_trip_feedback`) stores both rider and driver reviews arriving 1–3 days late (trip `101` has 2 rows!).",
        ],
      },
      preflight: [
        {
          id: "ride-pf-entities",
          label: {
            vi: "Bước 1 · Tách thực thể & Role-Playing Dim",
            en: "Step 1 · Entities & Role-Playing Dim",
          },
          prompt: {
            vi: "Từ `master_accounts` và 2 chuỗi `pickup_zone` / `dropoff_zone`, cách tổ chức bảng nào chuẩn nhất?",
            en: "Given sparse `master_accounts` and repeated `pickup_zone` / `dropoff_zone` strings, which schema structure is cleanest?",
          },
          options: [
            {
              text: {
                vi: "Giữ 1 bảng `accounts` nhiều cột NULL và lưu thẳng chuỗi tên vùng trong `trips`",
                en: "Keep one sparse `accounts` table and embed zone strings directly in `trips`",
              },
              why: {
                vi: "Dễ lệch chính tả tên vùng và mất ràng buộc toàn vẹn phân biệt `rider_id` với `driver_id`.",
                en: "Invites zone naming drift and weakens FK clarity between riders and drivers.",
              },
            },
            {
              text: {
                vi: "Tách riêng `riders` & `drivers`, kèm 1 bảng `locations` duy nhất dùng làm Role-Playing Dim (2 FK trên `trips`)",
                en: "Split `riders` & `drivers`, and keep one Role-Playing `locations` dimension (two FKs from `trips`)",
              },
              why: {
                vi: "Chuẩn xác: tránh NULL thưa, single source of truth cho địa điểm và truy vấn tuyến đón→trả bằng 2 alias.",
                en: "Correct: eliminates sparse NULLs and keeps one authoritative `locations` table joined twice with aliases.",
              },
            },
            {
              text: {
                vi: "Tạo 2 bảng vật lý trùng nhau `pickup_locations` và `dropoff_locations`",
                en: "Maintain two duplicate physical tables: `pickup_locations` and `dropoff_locations`",
              },
              why: {
                vi: "Nhân đôi pipeline ETL và dễ lệch tên khu vực giữa hai bảng.",
                en: "Duplicates ETL maintenance and causes inconsistent zone metadata between pickup and dropoff.",
              },
            },
          ],
          correct: 1,
        },
        {
          id: "ride-pf-ratings",
          label: { vi: "Bước 2 · Grain đánh giá 2 chiều", en: "Step 2 · Two-Way Delayed Ratings" },
          prompt: {
            vi: "Hành khách và tài xế có thể chấm điểm nhau trễ 1–3 ngày sau chuyến đi. Thiết kế thế nào?",
            en: "Riders and drivers submit ratings up to 3 days post-trip. How should ratings be modeled?",
          },
          options: [
            {
              text: {
                vi: "Chèn thêm cột `score` vào `trips` và bỏ qua đánh giá gửi sau 1 giờ",
                en: "Embed a `score` column inside `trips` and drop ratings arriving after 1 hour",
              },
              why: {
                vi: "Không lưu được đánh giá 2 chiều (1 chuyến có thể có 2 điểm) và mất dữ liệu chấm điểm thực tế.",
                en: "Cannot hold two directional scores and discards valid post-trip feedback.",
              },
            },
            {
              text: {
                vi: "Tách bảng `ratings` riêng (1 dòng = 1 lượt đánh giá, FK `trip_id`) độc lập với grain của `trips`",
                en: "Store a separate `ratings` table (1 row per review, FK `trip_id`) decoupled from `trips`",
              },
              why: {
                vi: "Chuẩn xác: có ngay doanh thu `trips` trong ngày, còn đánh giá trễ bổ sung vào `ratings` mà không ghi đè Fact chính.",
                en: "Correct: delivers same-day trip revenue while absorbing late two-way ratings cleanly.",
              },
            },
            {
              text: {
                vi: "Chờ đủ 7 ngày mới nạp `trips` vào kho dữ liệu để đủ cả `ratings`",
                en: "Hold loading `trips` for 7 days until all `ratings` settle",
              },
              why: {
                vi: "Phá vỡ hoàn toàn nhu cầu điều phối xe và theo dõi doanh thu hằng ngày của đội vận hành.",
                en: "Breaks daily fleet dispatch and revenue visibility completely.",
              },
            },
          ],
          correct: 1,
        },
      ],
    },
    queries: [
      {
        id: "sc-ride-driver-performance",
        title: {
          vi: "Bảng hiệu suất tài xế theo thành phố (chuyến, thu nhập, điểm chấm)",
          en: "Driver Performance Scorecard by City",
        },
        note: {
          vi: "Trả lời câu hỏi nghiệp vụ #2 của VeloRide · Tránh fanout từ ratings 2 chiều · Giữ tài xế chưa có đánh giá",
          en: "Answers VeloRide Business Question #2 · Avoids two-way rating fanout · Keeps unrated drivers",
        },
        href: hrefOf({ name: "practice", area: "interviews", item: "sc-ride-driver-performance" }),
        tablesUsed: ["drivers", "trips", "ratings"],
        badge: "SQL · Medium",
      },
      {
        id: "sc-ride-top-routes",
        title: {
          vi: "Tuyến đón–trả phổ biến nhất mỗi thành phố",
          en: "Most Popular Pickup-to-Dropoff Route per City",
        },
        note: {
          vi: "Trả lời câu hỏi nghiệp vụ #5 của VeloRide · Role-playing join bảng locations 2 lần (pickup & dropoff)",
          en: "Answers VeloRide Business Question #5 · Role-playing double join on locations (pickup & dropoff)",
        },
        href: hrefOf({ name: "practice", area: "interviews", item: "sc-ride-top-routes" }),
        tablesUsed: ["locations", "trips"],
        badge: "SQL · Medium",
      },
    ],
    qa: [
      {
        id: "sc-ride-qa-1",
        stageRef: {
          vi: "Tình huống 1 · Nghẽn quy mô 10× (Airport Skew)",
          en: "Case 1 · 10× Scale & Airport Skew Spill",
        },
        evidence: {
          kicker: {
            vi: "Telemetry sự cố · Giờ cao điểm mưa bão tại Nội Bài & Tân Sơn Nhất",
            en: "Incident telemetry · Rainstorm peak at Noi Bai & Tan Son Nhat",
          },
          metrics: [
            { label: { vi: "Chuyến giờ cao điểm", en: "Peak rides" }, value: "15M / day (10×)" },
            { label: { vi: "Task chậm nhất", en: "Straggler task" }, value: "41 min (p50 = 12s)" },
            { label: { vi: "Shuffle spill", en: "Disk spill" }, value: "68 GB on 2 executors" },
          ],
        },
        question: {
          vi: "98% task Spark hoàn tất sau 12 giây, riêng 2 task xử lý `Noi Bai Airport` và `Tan Son Nhat` spill 68 GB xuống ổ cứng mất 41 phút. Chọn 2 giải pháp xử lý đúng tận gốc?",
          en: "98% of Spark tasks finish in 12s, while 2 tasks handling `Noi Bai Airport` and `Tan Son Nhat` spill 68 GB to disk and stall for 41 min. Which TWO fixes solve the root cause?",
        },
        answer: {
          vi: [
            "Đây là dấu hiệu kinh điển của data skew (`p50 = 12s` vs `max = 41m`). Phải chia nhỏ 2 hot-key sân bay ra nhiều task bằng two-phase salted aggregation (thêm salt `0..N` ở pha 1, cộng gộp lại ở pha 2).",
            "Đồng thời Broadcast Hash Join bảng `locations` nhỏ (chỉ vài nghìn khu vực) và bật Spark AQE (`skewJoin.enabled = true`) để tự tách partition lớn ở các phép join khác.",
          ],
          en: [
            "A 12s median vs 41m tail is textbook data skew. Split the two hot airport keys via two-phase salted aggregation so work fans out across executors.",
            "Also Broadcast Hash Join the compact `locations` table and enable AQE skew-join splitting for larger downstream joins.",
          ],
        },
        keyPoints: {
          vi: [
            "Tập trung tách riêng hot-key (`salt` / AQE) thay vì tăng số partition mù quáng.",
            "Luôn Broadcast bảng chiều nhỏ như `locations`.",
          ],
          en: [
            "Split hot keys directly with salting / AQE instead of raising partition counts blindly.",
            "Always broadcast small dimensions like `locations`.",
          ],
        },
        defenseOptions: [
          {
            text: {
              vi: "Dùng Key Salting 2 pha cho `GROUP BY pickup_location_id` để rải đều chuyến sân bay ra nhiều executor, triệt tiêu spill 68 GB.",
              en: "Use two-phase Key Salting on `GROUP BY pickup_location_id` to spread airport trips across executors and eliminate the 68 GB spill.",
            },
            valid: true,
            why: {
              vi: "Đúng: biến 2 task khổng lồ thành `2 × N` task cân bằng nhau chạy xong trong vài giây.",
              en: "Correct: breaks 2 massive tasks into `2 × N` balanced tasks finishing in seconds.",
            },
          },
          {
            text: {
              vi: "Broadcast Hash Join bảng `locations` nhỏ và bật Spark AQE (`skewJoin.enabled`) để tự động tối ưu các phép join lệch.",
              en: "Broadcast Hash Join the small `locations` table and enable Spark AQE skew-join handling.",
            },
            valid: true,
            why: {
              vi: "Đúng: xóa bỏ hoàn toàn shuffle thừa khi tra cứu tên khu vực đón/trả.",
              en: "Correct: removes unnecessary shuffles when looking up pickup and dropoff zone metadata.",
            },
          },
          {
            text: {
              vi: "Tăng `spark.sql.shuffle.partitions` lên 20.000 nhưng giữ nguyên khóa `pickup_location_id`.",
              en: "Raise `spark.sql.shuffle.partitions` to 20,000 while keeping `pickup_location_id` as-is.",
            },
            valid: false,
            why: {
              vi: "Bẫy vô nghĩa: cùng một `pickup_location_id` vẫn băm vào đúng 1 bucket nên 2 task sân bay vẫn spill 68 GB.",
              en: "No-op trap: identical keys still hash to the same bucket, leaving both airport tasks spilling 68 GB.",
            },
          },
          {
            text: {
              vi: "Dùng `.repartition(1)` trước khi `GROUP BY` để toàn bộ dữ liệu nằm cùng một máy không phải shuffle.",
              en: "Call `.repartition(1)` before `GROUP BY` so everything runs locally on one machine.",
            },
            valid: false,
            why: {
              vi: "Bẫy sập cluster: dồn toàn bộ 15 triệu chuyến vào 1 executor duy nhất gây OOM tức thì.",
              en: "Guaranteed OOM trap: funnels all 15M rides onto a single executor.",
            },
          },
        ],
      },
      {
        id: "sc-ride-qa-2",
        stageRef: {
          vi: "Tình huống 2 · Thay đổi nghiệp vụ (Multi-Stop Shared Rides)",
          en: "Case 2 · Requirement Evolution (Multi-Stop Shared Rides)",
        },
        question: {
          vi: "6 tháng sau Go-Live, VeloRide ra mắt **xe đi chung nhiều điểm dừng** (`1 chuyến` có thể có `2–4 hành khách` đón và trả tại các khu vực khác nhau trên cùng xe). Mô hình `trips` hiện tại bị vỡ thế nào và bạn sửa sao?",
          en: "Six months post-launch, VeloRide adds **multi-stop shared rides** where 1 vehicle trip serves 2–4 riders with distinct pickup/dropoff stops. How does the current schema break and how do you evolve it?",
        },
        answer: {
          vi: [
            "Hiện tại `trips` chỉ có 1 cột `rider_id`, 1 `pickup_location_id`, và 1 `dropoff_location_id` trên mỗi dòng (`trip_id`). Không thể nhét 3 hành khách và 3 điểm đón/trả khác nhau mà không ghi đè hoặc mất dữ liệu.",
            "Cần tách 2 mức grain rõ ràng: giữ `trips` (1 dòng = 1 hành trình xe của tài xế để tính quãng đường & KPI xe) và bổ sung bảng cầu/fact `trip_bookings` (hoặc `ride_legs`, 1 dòng = 1 hành khách đặt chỗ trong chuyến, giữ `rider_id`, `pickup_location_id`, `dropoff_location_id`, `fare_share`). Vẫn giữ Role-Playing `locations` duy nhất!",
          ],
          en: [
            "The single-rider columns (`rider_id`, `pickup_location_id`, `dropoff_location_id`) on `trips` cannot hold 2–4 distinct passenger legs without overwriting or truncating data.",
            "Split into two clean grains: keep `trips` (1 row = 1 driver vehicle journey) and add `trip_bookings` / `ride_legs` (1 row = 1 passenger booking with its own `rider_id`, `pickup_location_id`, `dropoff_location_id`, and `fare_share`), reusing the single Role-Playing `locations` table.",
          ],
        },
        keyPoints: {
          vi: [
            "Khi cardinality chuyển từ `1:1` sang `1:N`, luôn tách bảng Fact ở grain chi tiết hơn.",
            "Vẫn tái sử dụng 1 bảng `locations` duy nhất làm Role-Playing Dimension.",
          ],
          en: [
            "When cardinality shifts from `1:1` to `1:N`, introduce a finer-grain fact/bridge table.",
            "Keep reusing the single Role-Playing `locations` dimension.",
          ],
        },
        defenseOptions: [
          {
            text: {
              vi: "Giữ `trips` ở grain chuyến xe của tài xế và thêm bảng `trip_bookings` (1 dòng / hành khách đặt chỗ) với `pickup_location_id`, `dropoff_location_id` và `fare_share` riêng.",
              en: "Keep `trips` at driver-journey grain and add `trip_bookings` (1 row per passenger leg) with its own `pickup_location_id`, `dropoff_location_id`, and `fare_share`.",
            },
            valid: true,
            why: {
              vi: "Đúng: đếm chính xác cả số chuyến xe (không bị nhân đôi theo số khách) lẫn doanh thu từng chặng hành khách.",
              en: "Correct: keeps vehicle trip counts exact while cleanly modeling per-passenger routes and fare shares.",
            },
          },
          {
            text: {
              vi: "Giữ nguyên 1 bảng `locations` duy nhất làm Role-Playing Dim cho mọi FK đón/trả trên bảng mới `trip_bookings`.",
              en: "Continue referencing the single Role-Playing `locations` table for every pickup/dropoff FK in `trip_bookings`.",
            },
            valid: true,
            why: {
              vi: "Đúng: single source of truth cho tọa độ và tên khu vực không bị phân mảnh.",
              en: "Correct: preserves one authoritative source of truth for zone metadata.",
            },
          },
          {
            text: {
              vi: "Thêm các cột `rider_2_id`, `rider_3_id`, `pickup_2_id`, `pickup_3_id` thẳng vào bảng `trips`.",
              en: "Append wide columns `rider_2_id`, `rider_3_id`, `pickup_2_id`, `pickup_3_id` straight onto `trips`.",
            },
            valid: false,
            why: {
              vi: "Bẫy schema cứng: gãy ngay khi có xe 4–7 khách, toàn bộ SQL phải viết `COALESCE`/`UNION` rối rắm và đầy cột NULL thưa.",
              en: "Rigid anti-pattern: breaks on 4+ riders, fills the table with sparse NULLs, and ruins SQL readability.",
            },
          },
          {
            text: {
              vi: "Nhân đôi dòng trong `trips` giữ nguyên `trip_fare` đầy đủ cho từng khách rồi để analyst tự nhớ `DISTINCT trip_id`.",
              en: "Duplicate rows in `trips` copying the full trip fare onto each rider and tell analysts to remember `DISTINCT`.",
            },
            valid: false,
            why: {
              vi: "Bẫy fanout: mọi dashboard `SUM(fare)` sẽ cộng gấp 2–4 lần doanh thu thực tế của tài xế.",
              en: "Fanout trap: every downstream `SUM(fare)` quietly multiplies earnings by 2–4×.",
            },
          },
        ],
      },
      {
        id: "sc-ride-qa-3",
        stageRef: {
          vi: "Tình huống 3 · Bắt bệnh sai số liệu ngầm (Postmortem)",
          en: "Case 3 · Silent Data Bug Postmortem",
        },
        evidence: {
          kicker: {
            vi: "Ticket khẩn cấp · Tài xế Minh bị cộng đôi cước & Nam biến mất khỏi bảng thưởng!",
            en: "Urgent ticket · Minh's fare doubled & unrated driver Nam vanished!",
          },
          sqlSnippet: `SELECT
  d.name,
  SUM(t.fare) AS total_fare,
  AVG(r.score) AS avg_rating
FROM drivers d
JOIN oltp_trip_bookings t ON t.driver_id = d.driver_id
LEFT JOIN oltp_trip_feedback r ON r.trip_id = t.trip_id
WHERE t.status = 'completed'
  AND r.author_role = 'rider'
GROUP BY d.name;`,
          tables: [
            {
              name: "truth_scorecard",
              role: {
                vi: "Số chuẩn từ OLTP (Minh: 320 + 340 = 660; Nam chưa có rating)",
                en: "OLTP truth (Minh: 320 + 340 = 660; Nam has NULL rating)",
              },
              columns: ["name", "total_fare", "avg_rating"],
              rows: [
                ["Minh", 660, 4.5],
                ["Nam", 95, null],
                ["Linh", 250, 5.0],
              ],
            },
            {
              name: "dashboard_buggy",
              role: {
                vi: "Số sai (mất tài xế Nam do lọc r.author_role ở WHERE!)",
                en: "Broken BI output (Nam vanished! Multi-review trips also fan out)",
              },
              columns: ["name", "total_fare", "avg_rating"],
              rows: [
                ["Minh", 660, 4.5],
                ["Linh", 250, 5.0],
              ],
            },
          ],
        },
        question: {
          vi: "Đối chiếu bảng trên: tại sao tài xế `Nam` (cước `95`, có đánh giá từ tài xế nhưng **chưa có đánh giá từ khách**) biến mất hoàn toàn, và nếu bỏ dòng `WHERE r.author_role = 'rider'` thì `Minh` lại nhảy vọt cước lên `980`? Chọn đủ 2 nhận định chuẩn!",
          en: "Compare both tables: why did `Nam` (`fare = 95`, no rider review yet) vanish entirely, and why does simply deleting `AND r.author_role = 'rider'` jump `Minh`'s fare to `980`? Pick BOTH exact diagnostics & fixes!",
        },
        answer: {
          vi: [
            "Lỗi 1 (mất `Nam`): đặt `r.author_role = 'rider'` trong `WHERE` sau `LEFT JOIN` loại bỏ mọi dòng không khớp có `r.author_role IS NULL` — vô tình biến `LEFT JOIN` thành `INNER JOIN` và xóa sạch lương tài xế `Nam`.",
            "Lỗi 2 (fanout `660 → 980`): chuyến `101` của `Minh` có tới 2 dòng feedback (`1 rider`, `2 driver`). Bỏ lọc ở `WHERE` làm chuyến `101` (`fare = 320`) nhân đôi thành `640`! Cách chuẩn duy nhất: tách 2 CTE tính riêng `trip_stats` (grain `driver_id`) và `rider_ratings` (lọc `author_role = 'rider'`, grain `driver_id`) rồi mới `LEFT JOIN`.",
          ],
          en: [
            "Bug 1 (dropped `Nam`): filtering `r.author_role = 'rider'` inside `WHERE` discards NULL rows produced by the `LEFT JOIN`, silently collapsing it into an `INNER JOIN` and erasing Nam's `95` fare.",
            "Bug 2 (fanout `660 → 980`): Minh's trip `101` has 2 feedback rows (`rider` + `driver`). Simply removing the filter duplicates trip `101` (`320 × 2 = 640`)! Pre-aggregate `trip_stats` and `rider_ratings` separately in CTEs, then `LEFT JOIN`.",
          ],
        },
        keyPoints: {
          vi: [
            "Không bao giờ lọc cột bảng phải trong `WHERE` sau `LEFT JOIN`.",
            "Luôn tách CTE gom `trip_stats` và `rider_ratings` trước khi join.",
          ],
          en: [
            "Never filter right-side columns in `WHERE` after a `LEFT JOIN`.",
            "Pre-aggregate 1:N tables in separate CTEs before joining.",
          ],
        },
        defenseOptions: [
          {
            text: {
              vi: "Mệnh đề `WHERE r.author_role = 'rider'` loại các dòng NULL, biến `LEFT JOIN` thành `INNER JOIN` làm tài xế `Nam` biến mất khỏi bảng thưởng.",
              en: "`WHERE r.author_role = 'rider'` drops NULL rows, collapsing the `LEFT JOIN` into an `INNER JOIN` and erasing `Nam`.",
            },
            valid: true,
            why: {
              vi: "Đúng: đây chính là nguyên nhân `Nam` (`fare = 95`) không xuất hiện trong `dashboard_buggy`.",
              en: "Correct: directly explains why `Nam` (`fare = 95`) disappeared from payouts.",
            },
          },
          {
            text: {
              vi: "Tách 2 CTE độc lập (`trip_stats` ở grain `driver_id` và `rider_ratings` lọc `author_role = 'rider'`) rồi mới `LEFT JOIN` để vừa giữ `Nam` (`avg_rating = NULL`) vừa chặn fanout `Minh` (`660`).",
              en: "Pre-aggregate `trip_stats` and `rider_ratings` (`WHERE author_role = 'rider'`) in separate CTEs at `driver_id` grain before `LEFT JOIN`ing.",
            },
            valid: true,
            why: {
              vi: "Đúng: triệt tiêu đồng thời lỗi mất `Nam` lẫn lỗi cộng lặp chuyến `101` của `Minh`.",
              en: "Correct: eliminates both dropped drivers and trip `101` fare fanout permanently.",
            },
          },
          {
            text: {
              vi: "Đổi `LEFT JOIN` thành `RIGHT JOIN` và dùng `COALESCE(r.score, 0)` để giữ tất cả tài xế.",
              en: "Switch to `RIGHT JOIN` and apply `COALESCE(r.score, 0)` to keep every driver.",
            },
            valid: false,
            why: {
              vi: "Bẫy kép: `RIGHT JOIN` vẫn làm mất tài xế chưa có feedback, còn `COALESCE(score, 0)` biến chưa đánh giá thành 0 sao oan uổng.",
              en: "Double trap: `RIGHT JOIN` drops unrated trips and `COALESCE(score, 0)` unfairly drags averages down with fake 0-star scores.",
            },
          },
          {
            text: {
              vi: "Xóa bỏ dòng `AND r.author_role = 'rider'` là tự động giữ `Nam` và trả đúng số liệu.",
              en: "Simply delete `AND r.author_role = 'rider'` to restore `Nam` and fix the report.",
            },
            valid: false,
            why: {
              vi: "Bẫy fanout: chuyến `101` của `Minh` có 2 dòng feedback nên doanh thu `Minh` bị cộng lặp từ `660` lên `980`!",
              en: "Fanout trap: trip `101` has 2 feedback rows, inflating Minh's fare from `660` to `980`!",
            },
          },
        ],
      },
    ],
  },
];

export const END_TO_END_SCENARIOS = SCENARIOS.map((scenario) => ({
  ...scenario,
  designDecisions: [...scenario.designDecisions, historyDecision(scenario.id)],
}));
