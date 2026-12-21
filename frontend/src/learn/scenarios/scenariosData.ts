import { hrefOf } from "../router";

export interface SampleTable {
  name: string;
  role: { vi: string; en: string };
  columns: string[];
  rows: (string | number | boolean | null)[][];
}

export interface DesignDecision {
  id: string;
  stepLabel: { vi: string; en: string };
  prompt: { vi: string; en: string };
  options: { vi: string; en: string }[];
  correct: number;
  explanation: { vi: string; en: string };
  tradeoff: { vi: string; en: string };
}

export interface ScenarioModelingTask {
  slug: string;
  title: { vi: string; en: string };
  note: { vi: string; en: string };
  href: string;
  /** Target warehouse tables (hidden until the learner passes the Schema Canvas). */
  entities: string[];
  /** Business questions the learner's self-designed model must answer (no schema spoilers). */
  businessQuestions: { vi: string[]; en: string[] };
  /** Real-world data constraints observable in sourceTables (no schema spoilers). */
  constraints: { vi: string[]; en: string[] };
}

export interface ScenarioQueryTask {
  id: string;
  title: { vi: string; en: string };
  note: { vi: string; en: string };
  href: string;
  tablesUsed: string[];
  badge: string;
}

export interface ScenarioQaItem {
  id: string;
  stageRef: { vi: string; en: string };
  question: { vi: string; en: string };
  answer: { vi: string[]; en: string[] };
  keyPoints: { vi: string[]; en: string[] };
}

export interface EndToEndScenario {
  id: string;
  company: string;
  domain: { vi: string; en: string };
  level: "Middle" | "Senior";
  minutes: number;
  title: { vi: string; en: string };
  summary: { vi: string; en: string };
  stack: string[];
  /** One unified business requirement + SLA + scale shared across all 4 stages. */
  requirement: {
    context: { vi: string; en: string };
    metrics: { label: { vi: string; en: string }; value: string }[];
    goals: { vi: string[]; en: string[] };
  };
  /** Raw OLTP / Master Data tables shown upfront (never spoiling the target Star/Event schema). */
  sourceTables: SampleTable[];
  /** Stage 1: System Design decisions tailored strictly to this scenario. */
  designDecisions: DesignDecision[];
  deepDesignLink?: { href: string; label: { vi: string; en: string } };
  /** Stage 2: Exact matching interactive Data Modeling canvas. */
  modeling: ScenarioModelingTask;
  /** Stage 3: Dedicated SQL/PySpark problems running on the exact sample tables above. */
  queries: ScenarioQueryTask[];
  /** Stage 4: Verbal defense Q&A probing Stages 1–3 directly. */
  qa: ScenarioQaItem[];
}

export const END_TO_END_SCENARIOS: EndToEndScenario[] = [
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
      vi: "Một bài toán xuyên suốt 4 chặng cho sàn bán lẻ ShopFlow: bắt đầu từ dữ liệu OLTP & Master Data thô → thiết kế kiến trúc CDC → chốt Grain & tách Dim/Fact → viết SQL trên Star Schema → Phản biện.",
      en: "One cohesive 4-stage loop for ShopFlow retail: start from raw OLTP & Master Data → design CDC architecture → declare Grain & Dim/Fact → query the Star Schema → Bar-Raiser Q&A.",
    },
    stack: ["PostgreSQL CDC", "Iceberg", "Star Schema", "SQL / PySpark"],
    requirement: {
      context: {
        vi: "ShopFlow vận hành sàn thương mại điện tử với PostgreSQL OLTP ghi nhận ~2 triệu dòng đơn hàng mỗi ngày (500 GB/ngày tính cả log cập nhật trạng thái). Ban giám đốc cần dashboard doanh thu ròng theo danh mục sản phẩm và xếp hạng khách hàng VIP cập nhật mỗi giờ, tuyệt đối không bị nhân đôi khi job chạy lại hoặc gặp đơn hoàn tiền.",
        en: "ShopFlow runs an e-commerce store on OLTP PostgreSQL generating ~2M order lines/day (500 GB/day including status updates). Leadership needs hourly net-revenue-by-category and VIP customer ranking dashboards that stay exact across retries and refunds.",
      },
      metrics: [
        { label: { vi: "Khối lượng", en: "Volume" }, value: "500 GB / day" },
        { label: { vi: "SLA độ tươi", en: "Freshness SLA" }, value: "≤ 60 min" },
        { label: { vi: "Độ chính xác", en: "Accuracy" }, value: "Idempotent (0 dupes)" },
      ],
      goals: {
        vi: [
          "Đưa thay đổi trạng thái đơn (`completed`, `cancelled`, `refunded`) từ OLTP lên Lakehouse mỗi giờ không ảnh hưởng DB bán hàng.",
          "Tự thiết kế mô hình phân tích (Grain, Fact & Dimension) từ 4 bảng nguồn OLTP & Master Data thô.",
          "Viết query doanh thu ròng theo danh mục từng tháng và xếp hạng khách chi tiêu theo thành phố trên mô hình kho dữ liệu.",
        ],
        en: [
          "Replicate order state changes (`completed`, `cancelled`, `refunded`) hourly from OLTP to the Lakehouse without straining production.",
          "Independently design the analytical model (Grain, Facts & Dimensions) from the 4 raw OLTP & Master Data tables.",
          "Write monthly net revenue by category and per-city VIP ranking queries on the analytical warehouse tables.",
        ],
      },
    },
    sourceTables: [
      {
        name: "oltp_orders",
        role: {
          vi: "Bảng giao dịch OLTP (1 dòng = 1 đơn hàng)",
          en: "OLTP header table (1 row = 1 order)",
        },
        columns: ["order_id", "customer_id", "order_ts", "status", "updated_at"],
        rows: [
          [1001, 1, "2025-01-10 09:15:00", "completed", "2025-01-10 09:18:00"],
          [1003, 2, "2025-01-18 14:20:00", "completed", "2025-01-18 14:25:00"],
          [1004, 2, "2025-01-18 15:00:00", "refunded", "2025-01-22 10:10:00"],
          [1005, 3, "2025-02-05 11:05:00", "completed", "2025-02-05 11:07:00"],
          [1006, 3, "2025-02-05 16:40:00", "cancelled", "2025-02-05 16:42:00"],
        ],
      },
      {
        name: "oltp_order_items",
        role: {
          vi: "Chi tiết dòng hàng OLTP (1 đơn có nhiều sản phẩm)",
          en: "OLTP line items (multiple items per order)",
        },
        columns: ["order_item_id", "order_id", "product_id", "quantity", "unit_price"],
        rows: [
          [501, 1001, 10, 2, 35],
          [502, 1001, 11, 1, 90],
          [503, 1003, 12, 3, 40],
          [504, 1004, 11, 1, 90],
          [505, 1005, 10, 4, 35],
          [506, 1006, 13, 2, 15],
        ],
      },
      {
        name: "master_products",
        role: {
          vi: "Master Data sản phẩm (giá & danh mục có thể đổi)",
          en: "Product master data (mutable price & category)",
        },
        columns: ["product_id", "product_name", "category", "list_price"],
        rows: [
          [10, "Wireless Mouse", "Electronics", 35],
          [11, "Mechanical Keyboard", "Electronics", 90],
          [12, "Standing Desk Mat", "Office", 40],
          [13, "Ceramic Mug", "Home", 15],
        ],
      },
      {
        name: "master_customers",
        role: { vi: "Master Data khách hàng", en: "Customer master data" },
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
        stepLabel: { vi: "Quyết định 1 · Ingestion", en: "Decision 1 · Ingestion" },
        prompt: {
          vi: "ShopFlow cập nhật trạng thái đơn (`completed` → `refunded`) có thể xảy ra sau 7 ngày đặt hàng. Chọn cơ chế kéo dữ liệu nào từ PostgreSQL lên Lakehouse mỗi giờ mà không bỏ sót đơn hoàn tiền và không đè tải OLTP?",
          en: "ShopFlow orders can transition (`completed` → `refunded`) up to 7 days later. Which hourly ingestion approach captures every refund without overloading OLTP PostgreSQL?",
        },
        options: [
          {
            vi: "Chạy `SELECT * FROM orders WHERE created_at >= NOW() - INTERVAL '1 hour'` trực tiếp trên primary PostgreSQL.",
            en: "Run `SELECT * FROM orders WHERE created_at >= NOW() - INTERVAL '1 hour'` on primary PostgreSQL.",
          },
          {
            vi: "Dùng log-based CDC (Debezium đọc WAL) đẩy sự kiện insert/update sang Kafka/object storage rồi ghi micro-batch mỗi giờ vào bảng Iceberg staging.",
            en: "Use log-based CDC (Debezium reading WAL) to capture every insert/update, landing hourly micro-batches into an Iceberg staging table.",
          },
          {
            vi: "Full dump toàn bộ bảng orders 500 GB mỗi giờ qua `pg_dump`.",
            en: "Full dump all 500 GB of orders every hour via `pg_dump`.",
          },
        ],
        correct: 1,
        explanation: {
          vi: "Lọc theo `created_at` sẽ bỏ sót hoàn toàn các đơn mua tuần trước nhưng hôm nay mới chuyển sang `refunded`. Log-based CDC (WAL) bắt trọn mọi thay đổi trạng thái mà gần như không tạo tải query lên OLTP.",
          en: "Filtering on `created_at` misses refunds on orders placed days ago. Log-based CDC captures every status update from WAL with minimal OLTP impact.",
        },
        tradeoff: {
          vi: "Đổi lại cần giám sát replication slot WAL để tránh đầy ổ đĩa PostgreSQL nếu connector dừng quá lâu.",
          en: "Trade-off: monitor PostgreSQL WAL replication slots so a stalled connector never fills disk.",
        },
      },
      {
        id: "ecom-idempotency",
        stepLabel: {
          vi: "Quyết định 2 · Ghi Idempotent vào fact_orders",
          en: "Decision 2 · Idempotent Writes to fact_orders",
        },
        prompt: {
          vi: "Job Spark cập nhật `fact_orders` trên Iceberg mỗi giờ. Nếu Airflow retry job do lỗi mạng, cách ghi nào vừa xử lý được đơn `refunded` của ngày cũ vừa không nhân đôi doanh thu?",
          en: "Your hourly Spark job updates `fact_orders` on Iceberg. If Airflow retries after a transient failure, which write pattern handles late refunds without duplicating revenue?",
        },
        options: [
          {
            vi: "Dùng `mode('append')` vì Iceberg đã có ACID transaction.",
            en: "Use `mode('append')` because Iceberg already provides ACID transactions.",
          },
          {
            vi: "Khử trùng batch CDC theo `order_id` (lấy phiên bản mới nhất theo `updated_at`), sau đó chạy `MERGE INTO fact_orders` theo `order_id` kèm lọc partition `date_id` liên quan.",
            en: "Deduplicate the CDC batch per `order_id` (latest `updated_at`), then run a partition-pruned `MERGE INTO fact_orders` on `order_id`.",
          },
          {
            vi: "Xóa trắng toàn bộ `fact_orders` rồi tính lại từ đầu mỗi giờ.",
            en: "Truncate all of `fact_orders` and recompute full history every hour.",
          },
        ],
        correct: 1,
        explanation: {
          vi: "ACID không ngăn hai lần `append` ghi trùng cùng `order_id`. `MERGE INTO` trên batch đã khử trùng theo `order_id` vừa đảm bảo idempotent khi retry vừa cập nhật đúng `status = 'refunded'` cho các đơn cũ.",
          en: "ACID prevents torn writes, not duplicate appends. A deduplicated, partition-pruned `MERGE INTO` on `order_id` is idempotent on retries and updates late refunds cleanly.",
        },
        tradeoff: {
          vi: "Cần truyền thêm điều kiện phạm vi `date_id` trong mệnh đề `ON` để Iceberg chỉ mở các partition bị ảnh hưởng thay vì quét toàn bảng.",
          en: "Include affected `date_id` bounds in the `MERGE ON` predicate to keep partition pruning fast.",
        },
      },
      {
        id: "ecom-quality",
        stepLabel: {
          vi: "Quyết định 3 · Chặn sai số trước khi lên Dashboard",
          en: "Decision 3 · Pre-Publish Data Quality Gate",
        },
        prompt: {
          vi: "Làm sao đảm bảo dashboard doanh thu không bao giờ hiển thị số liệu bị trùng dòng hoặc thiếu dữ liệu trước khi người dùng mở báo cáo?",
          en: "How do you guarantee the revenue dashboard never displays duplicated or incomplete numbers to executives?",
        },
        options: [
          {
            vi: "Áp dụng mô hình Write-Audit-Publish (WAP) trên branch/snapshot Iceberg: chạy kiểm tra `COUNT(*) = COUNT(DISTINCT order_id)`, đối chiếu tổng doanh thu với nguồn rồi mới fast-forward publish.",
            en: "Use Write-Audit-Publish (WAP) on an Iceberg branch/snapshot: verify `order_id` uniqueness and revenue reconciliation before fast-forwarding to production.",
          },
          {
            vi: "Publish thẳng vào bảng production rồi gửi email nếu analyst phát hiện sai.",
            en: "Publish directly to production and fix later if an analyst spots an issue.",
          },
          {
            vi: "Chỉ kiểm tra bảng không rỗng (`COUNT(*) > 0`).",
            en: "Only check that the table is non-empty (`COUNT(*) > 0`).",
          },
        ],
        correct: 0,
        explanation: {
          vi: "WAP tận dụng snapshot isolation của Iceberg để kiểm thử chất lượng (tính duy nhất khóa chính, không null khóa ngoại, đối soát doanh thu) trước khi người dùng BI nhìn thấy dữ liệu mới.",
          en: "WAP uses Iceberg branching/snapshots to enforce primary-key uniqueness, FK integrity, and revenue reconciliation before BI readers see new commits.",
        },
        tradeoff: {
          vi: "Tăng độ trễ thêm 1–2 phút cho bước audit nhưng loại bỏ hoàn toàn sự cố báo cáo sai số giờ cao điểm.",
          en: "Adds 1–2 minutes for validation checks while preventing executive dashboard outages.",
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
        vi: "Quan sát 4 bảng OLTP / Master Data ở cột trái, tự quyết định Grain, các bảng Fact & Dimension rồi mở Schema Canvas tự vẽ từ trang trắng — hệ thống sẽ tự chấm cấu trúc, khóa ngoại và bắt lỗi thiết kế.",
        en: "Inspect the 4 raw OLTP / Master Data tables on the left, decide your own Grain, Facts & Dimensions, then open the blank Schema Canvas for automated structural grading.",
      },
      href: hrefOf({ name: "practice", area: "modeling", item: "ecommerce-star" }),
      entities: ["fact_orders", "dim_products", "dim_customers", "dim_dates"],
      businessQuestions: {
        vi: [
          "Doanh thu ròng theo từng danh mục sản phẩm qua từng tháng, quý và ngày trong tuần (loại đơn hủy/hoàn tiền)?",
          "Top khách hàng chi tiêu cao nhất tại từng thành phố và từng phân khúc?",
          "Số lượng bán ra và doanh thu thực thu của từng SKU ngay cả khi giá niêm yết sau này thay đổi?",
        ],
        en: [
          "Net revenue by product category across months, quarters, and days of week (excluding cancelled/refunded)?",
          "Top spending customers per city and tier?",
          "Units sold and actual transacted revenue per SKU even after list prices change later?",
        ],
      },
      constraints: {
        vi: [
          "Một đơn hàng (`oltp_orders`) có thể chứa nhiều mặt hàng thuộc nhiều danh mục khác nhau (`oltp_order_items`).",
          "Giá niêm yết trong `master_products` và thành phố trong `master_customers` có thể cập nhật theo thời gian — báo cáo lịch sử không được bị lệch.",
          "BI cần cắt lớp nhanh theo ngày, tháng, quý, cuối tuần mà không phải tính lại hàm ngày giờ trên hàng trăm triệu dòng.",
        ],
        en: [
          "One order (`oltp_orders`) can contain multiple items across different categories (`oltp_order_items`).",
          "List prices in `master_products` and cities in `master_customers` change over time — historical reports must stay accurate.",
          "BI slices frequently by day, month, quarter, and weekend without running date functions over hundreds of millions of rows.",
        ],
      },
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
          vi: "Bám Chặng 2 (Modeling) & Chặng 3 (SQL)",
          en: "Ties to Stage 2 (Modeling) & Stage 3 (SQL)",
        },
        question: {
          vi: "Tại sao `fact_orders` của ShopFlow nên đặt grain ở mức dòng hàng (order line) và lưu riêng `dim_dates` thay vì dùng hàm `DATE_TRUNC` trên timestamp?",
          en: "Why should ShopFlow's `fact_orders` use order-line grain and a dedicated `dim_dates` table instead of calling `DATE_TRUNC` at query time?",
        },
        answer: {
          vi: [
            "Một đơn hàng có thể gồm nhiều sản phẩm thuộc các danh mục khác nhau (như Electronics và Office). Nếu đặt grain ở cấp đơn hàng (`order_id`), bạn không thể cộng doanh thu theo `dim_products.category` mà không bị mất chi tiết hoặc gây fanout.",
            "Bảng `dim_dates` tính sẵn `day_of_week`, `quarter`, ngày lễ và năm tài chính giúp mọi dashboard BI cắt cùng một định nghĩa lịch mà không lặp lại biểu thức ngày phức tạp hay lệch múi giờ.",
          ],
          en: [
            "One order often contains multiple products from different categories. Order-level grain cannot slice revenue by `dim_products.category` without losing granularity or risking join fanout.",
            "A pre-computed `dim_dates` table standardizes `day_of_week`, quarters, holidays, and fiscal calendars across every BI dashboard without timezone drift.",
          ],
        },
        keyPoints: {
          vi: [
            "Grain nhỏ nhất quyết định khả năng cắt chiều (`product_id`) sau này.",
            "Surrogate key `date_id` dạng `YYYYMMDD` gọn (4 byte INTEGER), partition tốt và dễ đọc.",
          ],
          en: [
            "Atomic grain unlocks product-level slicing without re-engineering.",
            "Integer `YYYYMMDD` `date_id` keys stay compact, readable, and partition-friendly.",
          ],
        },
      },
      {
        id: "sc-ecom-qa-2",
        stageRef: { vi: "Bám Chặng 1 (System Design)", en: "Ties to Stage 1 (System Design)" },
        question: {
          vi: "Nếu một sản phẩm trong `dim_products` đổi giá hoặc đổi danh mục giữa quý, bạn giữ lịch sử báo cáo doanh thu ShopFlow như thế nào?",
          en: "If a product in `dim_products` changes price or category mid-quarter, how do you protect ShopFlow's historical revenue reports?",
        },
        answer: {
          vi: [
            "Giữ nguyên giá thực bán tại thời điểm giao dịch trong `fact_orders.total_amount` (không bao giờ tính `quantity * dim_products.price` ngược từ bảng dimension hiện tại).",
            "Với thuộc tính danh mục (`category`), áp dụng SCD Type 2 trên `dim_products` (`valid_from`, `valid_to`, `is_current`, surrogate key `product_sk`) để báo cáo as-was giữ đúng danh mục lúc mua, hoặc bổ sung cột `current_category` (SCD Type 6) nếu lãnh đạo cần so sánh cả as-is.",
          ],
          en: [
            "Store transacted `total_amount` directly on `fact_orders` rather than multiplying `quantity * dim_products.price` dynamically.",
            "Apply SCD Type 2 on `dim_products` (`valid_from`, `valid_to`, `is_current`) for accurate as-was category reporting, or SCD Type 6 when leadership also needs as-is rollups.",
          ],
        },
        keyPoints: {
          vi: [
            "Không bao giờ tính lại doanh thu lịch sử từ giá hiện tại của dimension.",
            "Tách rõ yêu cầu báo cáo as-was (SCD2) vs as-is (SCD1/6).",
          ],
          en: [
            "Never recompute historical revenue from current dimension prices.",
            "Clarify as-was (SCD2) vs as-is (SCD1/6) stakeholder needs upfront.",
          ],
        },
      },
      {
        id: "sc-ecom-qa-3",
        stageRef: {
          vi: "Bám Chặng 1 & Chặng 3 (Data Quality)",
          en: "Ties to Stage 1 & Stage 3 (Data Quality)",
        },
        question: {
          vi: "Làm sao chứng minh (reconciliation) bảng `fact_orders` trên Lakehouse khớp 100% với PostgreSQL OLTP sau mỗi giờ chạy?",
          en: "How do you reconcile `fact_orders` on the Lakehouse against OLTP PostgreSQL every hour?",
        },
        answer: {
          vi: [
            "Đối soát theo 3 tầng trên cùng một cửa sổ thời gian chốt (watermark): (1) tổng số bản ghi theo từng `status`, (2) tổng giá trị tài chính `SUM(total_amount)` theo ngày/trạng thái, và (3) kiểm tra chênh lệch khóa chính (thiếu hoặc trùng `order_id`).",
            "Ghi kết quả kiểm soát vào bảng audit và chỉ mở publish snapshot WAP khi sai lệch bằng 0 (hoặc nằm trong ngưỡng trễ replication đã định sẵn).",
          ],
          en: [
            "Reconcile across three layers over a shared cutoff watermark: (1) row counts by `status`, (2) financial sums (`SUM(total_amount)`), and (3) key-level missing/duplicate `order_id` checks.",
            "Log results to an audit table and gate the WAP publish step on zero discrepancy.",
          ],
        },
        keyPoints: {
          vi: [
            "Row count thôi chưa đủ — bắt buộc đối chiếu tổng tiền (`SUM`) theo trạng thái.",
            "Luôn neo cùng 1 mốc watermark để tránh lệch do dữ liệu mới phát sinh lúc đang so sánh.",
          ],
          en: [
            "Row counts alone miss silent value corruption — always sum financial columns.",
            "Pin both sides to the same watermark cutoff to avoid moving-target false alarms.",
          ],
        },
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
      vi: "Một bài toán liền mạch cho PulseWeb: từ log sự kiện thô (`raw_clickstream_events`) và bảng ứng dụng → kiến trúc Kafka/Flink 30 phút → tự thiết kế mô hình phân tích clickstream → viết SQL phễu & sessionization.",
      en: "One continuous loop for PulseWeb: start from raw clickstream logs & app tables → Kafka/Flink 30-min architecture → design the clickstream analytical schema → funnel & sessionization SQL.",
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
          "Tự thiết kế lược đồ phân tích clickstream đa mức độ chi tiết từ luồng log thô & bảng ứng dụng.",
          "Viết SQL chia phiên 30 phút và tính phễu chuyển đổi trang bảng giá không bị fanout.",
        ],
        en: [
          "Partition Kafka by `anonymous_id`, deduplicate `event_id` retries, and handle late events with watermarks.",
          "Independently design a multi-grain clickstream analytical schema from raw logs & app tables.",
          "Write 30-minute sessionization SQL and fanout-safe pricing conversion funnel SQL.",
        ],
      },
    },
    sourceTables: [
      {
        name: "raw_clickstream_events",
        role: {
          vi: "Log sự kiện thô từ Web/Mobile SDK (có retry lặp event_id)",
          en: "Raw SDK event log (contains retried event_ids)",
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
          vi: "Log chuyển đổi từ backend thanh toán/đăng ký",
          en: "Backend signup & upgrade conversion log",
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
          vi: "Để Flink chia phiên 30 phút chính xác cho từng khách truy cập mà không phải shuffle chéo giữa các partition Kafka, nên chọn partition key nào cho topic `raw_events`?",
          en: "So Flink can compute 30-minute sessions per visitor without unnecessary cross-partition reordering, which partition key should `raw_events` use in Kafka?",
        },
        options: [
          {
            vi: "Partition theo `anonymous_id` để mọi sự kiện của cùng 1 khách đi vào cùng 1 partition theo đúng thứ tự.",
            en: "Partition by `anonymous_id` so every event for a visitor lands in order on the same partition.",
          },
          {
            vi: "Partition theo `page_id` để các sự kiện trên `/pricing` vào chung 1 chỗ.",
            en: "Partition by `page_id` so all `/pricing` events land together.",
          },
          {
            vi: "Không đặt key (round-robin hoàn toàn) để cân bằng tuyệt đối.",
            en: "Use no key (pure round-robin) for maximum balance.",
          },
        ],
        correct: 0,
        explanation: {
          vi: "Sessionization là phép toán stateful theo từng người dùng (`anonymous_id`). Partition theo `page_id` vừa gây hot-partition ở trang chủ/`/pricing` vừa xé lẻ hành trình của cùng 1 khách ra nhiều partition khác nhau.",
          en: "Sessionization is stateful per visitor (`anonymous_id`). Partitioning by `page_id` creates hot partitions on landing/pricing pages and scatters each user's journey.",
        },
        tradeoff: {
          vi: "Cần lọc bot/crawler (hoặc gán salt cho traffic bot) để 1 `anonymous_id` bất thường không tạo skew trên 1 partition.",
          en: "Filter or isolate bots so an anomalous `anonymous_id` cannot skew a single Kafka partition.",
        },
      },
      {
        id: "click-late-data",
        stepLabel: {
          vi: "Quyết định 2 · Sự kiện đến trễ & Session Window",
          en: "Decision 2 · Late Events & Session Windows",
        },
        prompt: {
          vi: "Ứng dụng mobile của khách đi vào thang máy mất mạng 10 phút rồi mới gửi bù loạt sự kiện cũ. Làm sao Flink đóng cửa sổ session 30 phút mà vẫn giữ được các sự kiện đến trễ này?",
          en: "A mobile visitor loses signal in an elevator for 10 minutes and flushes buffered events later. How should Flink handle 30-minute session windows without dropping those events?",
        },
        options: [
          {
            vi: "Dùng Processing Time (giờ server nhận) và bỏ qua hoàn toàn `event_ts` của thiết bị.",
            en: "Use Processing Time only and ignore client `event_ts`.",
          },
          {
            vi: "Dùng Event Time (`event_ts`) với Bounded-Out-of-Orderness Watermark + `allowedLateness` (ví dụ 15 phút) để cập nhật lại session; sự kiện trễ hơn nữa đẩy sang side-output để job batch hằng đêm hòa trộn lại.",
            en: "Use Event Time (`event_ts`) with a Bounded-Out-of-Orderness Watermark + `allowedLateness` (e.g., 15m) to update sessions, routing ultra-late events to a side-output reconciled nightly.",
          },
          {
            vi: "Giữ toàn bộ state phiên vĩnh viễn trong RAM không bao giờ hết hạn.",
            en: "Keep all session state in RAM forever with no TTL.",
          },
        ],
        correct: 1,
        explanation: {
          vi: "Event Time + Watermark + `allowedLateness` cân bằng giữa độ tươi 15 phút và tính đúng đắn khi mạng chập chờn, còn side-output + batch backfill giúp state RocksDB không bị phình vô hạn.",
          en: "Event Time + Watermark + `allowedLateness` balances 15-minute freshness with mobile jitter while keeping RocksDB state bounded via nightly reconciliation.",
        },
        tradeoff: {
          vi: "Bảng đích `sessions` trên Iceberg phải hỗ trợ upsert/merge theo `session_id` khi phiên được cập nhật thêm sự kiện đến trễ.",
          en: "The downstream Iceberg `sessions` table must support idempotent upserts on `session_id` when late updates arrive.",
        },
      },
      {
        id: "click-small-files",
        stepLabel: {
          vi: "Quyết định 3 · Tránh Small Files trên Iceberg",
          en: "Decision 3 · Preventing Iceberg Small Files",
        },
        prompt: {
          vi: "Flink ghi bảng `events` xuống S3/Iceberg mỗi 1 phút để đảm bảo SLA 15 phút. Sau 1 tuần, bảng phình lên hàng trăm nghìn file nhỏ khiến query phễu cực chậm. Xử lý thế nào?",
          en: "Flink commits to the Iceberg `events` table every minute to meet the 15-minute SLA, creating hundreds of thousands of tiny files. How do you fix this sustainably?",
        },
        options: [
          {
            vi: "Partition `events` theo ngày (`event_date`) thay vì từng phút/trang, bật sink commit 2–5 phút và chạy lịch `rewrite_data_files` (compaction) gom về 128–512 MB + `expire_snapshots`.",
            en: "Partition by `event_date` (not minute/page), commit every 2–5 minutes, and schedule Iceberg `rewrite_data_files` compaction to 128–512 MB + `expire_snapshots`.",
          },
          {
            vi: "Chuyển từ Parquet sang lưu CSV không nén.",
            en: "Switch storage from Parquet to uncompressed CSV.",
          },
          {
            vi: "Thêm cột `anonymous_id` làm partition key để chia nhỏ thư mục.",
            en: "Partition the table by `anonymous_id`.",
          },
        ],
        correct: 0,
        explanation: {
          vi: "Partition hạt thô theo ngày kết hợp compaction định kỳ giữ cả tốc độ ghi near-real-time lẫn tốc độ quét phân tích cho đội Growth.",
          en: "Coarse daily partitioning plus scheduled Iceberg compaction keeps both near-real-time ingestion and analytical funnel queries fast.",
        },
        tradeoff: {
          vi: "Tốn thêm một phần chi phí compute nền cho job compaction hằng giờ/hằng đêm nhưng giảm mạnh thời gian planning và chi phí S3 GET.",
          en: "Uses modest background compute for compaction in exchange for dramatically faster query planning and lower S3 GET bills.",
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
        vi: "Quan sát log sự kiện thô và bảng ứng dụng bên trái, tự quyết định các tầng Grain (sự kiện / phiên / tổng hợp) cùng các bảng tra cứu rồi vẽ trên Schema Canvas tự chấm.",
        en: "Inspect the raw event log and app tables on the left, decide your own grain layers and lookup dimensions, then build the schema on the auto-graded Canvas.",
      },
      href: hrefOf({ name: "practice", area: "modeling", item: "event-tracking" }),
      entities: ["users", "pages", "events", "sessions", "conversions", "daily_aggregates"],
      businessQuestions: {
        vi: [
          "Tỷ lệ chuyển đổi từ trang `/pricing` theo từng nhóm trang vào đầu tiên (blog, landing, pricing) ở cấp phiên?",
          "Thời lượng phiên trung bình và số trang xem mỗi phiên (kết thúc sau 30 phút không hoạt động)?",
          "Biểu đồ DAU / số phiên / tổng giá trị chuyển đổi 90 ngày gần nhất phải mở dưới 1 giây trên dashboard?",
        ],
        en: [
          "Session-level conversion rate from `/pricing` broken down by entry page category (blog, landing, pricing)?",
          "Average session duration and pages per session (closing after 30 minutes of inactivity)?",
          "90-day DAU, session volume, and conversion value trends loading in under 1 second on BI dashboards?",
        ],
      },
      constraints: {
        vi: [
          "Khách ghé thăm có `anonymous_id` trước khi đăng ký (`user_id` bị NULL) rồi mới có `user_id` sau khi tạo tài khoản — không được làm mất hành trình ẩn danh.",
          "Chuỗi `page_url` dài lặp lại hàng tỷ lần trong log thô, còn phân nhóm trang nằm ở `app_page_catalog`.",
          "Một phiên có thể phát sinh 0, 1 hoặc nhiều chuyển đổi (`app_conversions`) — cần tránh fanout khi đếm phiên và tính tổng giá trị.",
        ],
        en: [
          "Visitors have an `anonymous_id` before signing up (`user_id` is NULL) and gain a `user_id` afterward — anonymous journeys must remain linked.",
          "Long `page_url` strings repeat billions of times in raw logs while page categories live in `app_page_catalog`.",
          "One session can trigger 0, 1, or multiple conversions (`app_conversions`) — avoid fanout when counting sessions and summing value.",
        ],
      },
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
        stageRef: { vi: "Bám Chặng 2 (Modeling)", en: "Ties to Stage 2 (Modeling)" },
        question: {
          vi: "Tại sao PulseWeb lưu cả `anonymous_id` lẫn `user_id` (Identity Stitching) và nên nối hành vi trước khi đăng nhập bằng cách nào?",
          en: "Why does PulseWeb track both `anonymous_id` and `user_id`, and how do you stitch pre-signup browsing history?",
        },
        answer: {
          vi: [
            "Khách mới đọc blog và xem `/pricing` trước khi tạo tài khoản, lúc đó chưa có `user_id`. Nếu chỉ lưu `user_id` sẽ mất toàn bộ điểm chạm đầu phễu (attribution).",
            "Khi khách đăng nhập/đăng ký, phát sự kiện `identify(anonymous_id, user_id)` cập nhật bảng ánh xạ `users`. Khi phân tích phễu, join `events.anonymous_id` sang bảng ánh xạ (hoặc dùng `COALESCE(user_id, anonymous_id)`) mà không cần sửa lại hàng tỷ dòng `events` bất biến.",
          ],
          en: [
            "Visitors browse blog and `/pricing` before signing up, so `user_id` is NULL at the top of the funnel.",
            "On signup/login, emit an `identify(anonymous_id, user_id)` mapping into `users`, then resolve canonical identities at read/gold time without mutating immutable raw `events`.",
          ],
        },
        keyPoints: {
          vi: [
            "Giữ bảng `events` bất biến (append-only); tách bảng ánh xạ danh tính riêng.",
            "Tránh ghi đè hàng loạt `user_id` ngược vào quá khứ trên raw lake.",
          ],
          en: [
            "Keep raw `events` immutable; resolve identity via a mapping table.",
            "Avoid expensive historical back-updates on raw event partitions.",
          ],
        },
      },
      {
        id: "sc-click-qa-2",
        stageRef: { vi: "Bám Chặng 3 (SQL Funnel)", en: "Ties to Stage 3 (SQL Funnel)" },
        question: {
          vi: "Tại sao trong bài phễu `/pricing` không nên join thẳng `events` với `conversions` rồi `COUNT(*)`?",
          en: "Why does joining `events` directly to `conversions` and calling `COUNT(*)` break the `/pricing` funnel?",
        },
        answer: {
          vi: [
            "Một phiên như `s1` có thể mở 2 trang pricing (`/pricing` và `/pricing/team`) và phát sinh 2 dòng conversion (`signup` + `upgrade`). Join trực tiếp tạo tích Descartes 2 × 2 = 4 dòng cho 1 phiên, làm sai cả mẫu số lẫn tử số.",
            "Cách an toàn là khử trùng tập `session_id` theo từng tập điều kiện trong CTE riêng (hoặc gom về đúng grain 1 dòng / `session_id`) trước khi join.",
          ],
          en: [
            "One session (`s1`) can view multiple pricing URLs and fire multiple conversions, multiplying rows via a Cartesian fanout.",
            "Pre-aggregate or deduplicate each side to 1 row per `session_id` in CTEs before joining.",
          ],
        },
        keyPoints: {
          vi: [
            "Luôn kiểm tra grain hai vế trước khi JOIN (1:N hay M:N).",
            "Phễu cấp phiên phải tính ở grain 1 dòng = 1 `session_id`.",
          ],
          en: [
            "Verify left/right grain before every join.",
            "Session funnels must operate at 1 row per `session_id`.",
          ],
        },
      },
      {
        id: "sc-click-qa-3",
        stageRef: {
          vi: "Bám Chặng 1 & Chặng 2 (Serving)",
          en: "Ties to Stage 1 & Stage 2 (Serving)",
        },
        question: {
          vi: "Tại sao `daily_aggregates` trong schema PulseWeb cố tình không có khóa ngoại và đánh đổi điều gì?",
          en: "Why does `daily_aggregates` intentionally omit foreign keys, and what is the trade-off?",
        },
        answer: {
          vi: [
            "Dashboard tăng trưởng hằng ngày quét xu hướng 90–365 ngày; nếu truy vấn trực tiếp hàng tỷ dòng `events` sẽ rất chậm và tốn chi phí compute. `daily_aggregates` tính sẵn DAU, tổng phiên và chuyển đổi theo ngày để BI đọc dưới 1 giây.",
            "Đánh đổi là phải vận hành pipeline backfill đồng bộ mỗi khi định nghĩa phiên thay đổi hoặc khi có sự kiện đến trễ làm thay đổi ngày cũ.",
          ],
          en: [
            "90-day growth dashboards would be slow and expensive over billions of raw `events`; pre-aggregated `daily_aggregates` delivers sub-second BI latency.",
            "Trade-off: requires coordinated backfills whenever session rules change or late events revise past days.",
          ],
        },
        keyPoints: {
          vi: [
            "Đánh đổi chuẩn hóa lấy tốc độ đọc và chi phí BI ổn định.",
            "Phải gắn quy trình recompute/backfill rõ ràng theo ngày.",
          ],
          en: [
            "Trades normalization for predictable sub-second BI cost.",
            "Requires clear daily recompute/backfill ownership.",
          ],
        },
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
      vi: "Một bài toán liền mạch cho ứng dụng gọi xe VeloRide: từ bảng đặt xe OLTP & bảng tài khoản gộp (`master_accounts`) → xử lý skew sân bay → tự thiết kế mô hình dữ liệu chuyến đi & đánh giá → viết SQL hiệu suất & tuyến nóng.",
      en: "One unified loop for VeloRide: start from operational bookings & unified accounts → solve airport skew → design the ride-hailing analytical schema → driver scorecard & top-route SQL.",
    },
    stack: ["Kafka", "Spark / PySpark", "Dual-FK Modeling", "Role-Playing Dim", "SQL"],
    requirement: {
      context: {
        vi: "VeloRide vận hành dịch vụ gọi xe tại Hà Nội và TP.HCM với 1,5 triệu chuyến mỗi ngày. Đội vận hành cần bảng hiệu suất tài xế (số chuyến hoàn thành, thu nhập, điểm chấm từ hành khách) và bản đồ tuyến đón → trả nóng nhất mỗi thành phố (như Sân bay Nội Bài → Hoàn Kiếm) để điều phối xe giờ cao điểm.",
        en: "VeloRide operates ride-hailing across Hanoi and HCMC with 1.5M trips/day. Operations needs driver scorecards (completed trips, earnings, rider-only ratings) and the busiest directed pickup → dropoff routes per city for peak fleet dispatch.",
      },
      metrics: [
        { label: { vi: "Quy mô", en: "Scale" }, value: "1.5M trips / day" },
        { label: { vi: "Điểm nóng", en: "Hot Zones" }, value: "Airports (10x skew)" },
        { label: { vi: "Đánh giá", en: "Ratings" }, value: "Two-way (rider & driver)" },
      ],
      goals: {
        vi: [
          "Xử lý skew tại các điểm đón sân bay giờ cao điểm và đảm bảo ghi idempotent khi trạng thái chuyến cập nhật.",
          "Tự thiết kế lược đồ phân tích chuyến đi, tài xế, hành khách, khu vực đón–trả và đánh giá 2 chiều từ 3 bảng OLTP/Master.",
          "Viết SQL bảng hiệu suất tài xế (không nhân đôi cước phí khi join đánh giá) và xếp hạng tuyến đón–trả phổ biến nhất mỗi thành phố.",
        ],
        en: [
          "Handle airport peak-hour skew and idempotent trip state transitions cleanly.",
          "Independently design the ride-hailing analytical schema from the 3 raw OLTP/Master tables.",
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
          vi: "Bảng phản hồi sau chuyến (cả 2 chiều khách ↔ tài xế)",
          en: "Post-trip feedback log (both rider and driver reviews)",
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
        id: "ride-skew",
        stepLabel: {
          vi: "Quyết định 1 · Xử lý Data Skew tại Sân bay",
          en: "Decision 1 · Handling Airport Hot-Zone Skew",
        },
        prompt: {
          vi: "Job Spark tổng hợp tuyến đường và doanh thu theo `pickup_location_id` bị treo ở 2 task cuối cùng vì `Noi Bai Airport` và `Tan Son Nhat` chiếm gấp 10 lần lượng chuyến các khu vực khác. Hướng xử lý đúng nhất?",
          en: "Your Spark aggregation by `pickup_location_id` stalls on 2 straggler tasks because `Noi Bai Airport` and `Tan Son Nhat` have 10x more trips than any other zone. Best fix?",
        },
        options: [
          {
            vi: "Gom tổng 2 pha bằng Key Salting (thêm salt `0..N` vào `pickup_location_id` ở pha 1, cộng gộp lại theo key gốc ở pha 2) hoặc bật AQE Skew Join khi join với `locations` (và dùng Broadcast Join cho bảng `locations` nhỏ).",
            en: "Use two-phase salted aggregation for hot zones, and Broadcast Hash Join the small `locations` dimension (plus AQE skew handling for large joins).",
          },
          {
            vi: "Tăng số partition shuffle lên 10.000 mà giữ nguyên key `pickup_location_id`.",
            en: "Raise shuffle partitions to 10,000 while keeping the exact same `pickup_location_id` key.",
          },
          {
            vi: "Loại bỏ các chuyến từ sân bay khỏi bảng phân tích.",
            en: "Drop airport trips from the analytics table.",
          },
        ],
        correct: 0,
        explanation: {
          vi: "Bảng `locations` chỉ có vài trăm đến vài nghìn khu vực nên Broadcast Hash Join loại bỏ hoàn toàn shuffle khi tra tên khu vực đón/trả. Với phép `GROUP BY` có key sân bay cực nóng, Salting 2 pha chia tải ra nhiều executor đều đặn.",
          en: "`locations` is small enough for a zero-shuffle Broadcast Hash Join; for hot-key aggregations, two-phase salting spreads airport traffic evenly across executors.",
        },
        tradeoff: {
          vi: "Salting tăng thêm 1 bước shuffle nhẹ cho dữ liệu đã được gom gọn, nhưng rút ngắn tổng thời gian chạy từ hàng chục phút xuống vài chục giây.",
          en: "Adds a lightweight second aggregation stage while cutting tail latency from tens of minutes to seconds.",
        },
      },
      {
        id: "ride-late-ratings",
        stepLabel: {
          vi: "Quyết định 2 · Đánh giá đến trễ sau chuyến đi",
          en: "Decision 2 · Delayed Post-Trip Ratings",
        },
        prompt: {
          vi: "Hành khách thường mở app chấm điểm tài xế sau khi chuyến đi kết thúc 1–3 ngày. Pipeline cập nhật bảng hiệu suất tài xế hằng ngày nên thiết kế thế nào?",
          en: "Riders frequently submit driver ratings 1–3 days after a trip finishes. How should the daily driver scorecard pipeline handle delayed ratings?",
        },
        options: [
          {
            vi: "Bỏ qua mọi dòng `ratings` gửi muộn quá 1 giờ sau chuyến đi.",
            en: "Discard ratings arriving more than 1 hour after trip completion.",
          },
          {
            vi: "Tách riêng bảng `trips` và `ratings` theo đúng sự kiện phát sinh; job tổng hợp hiệu suất hằng ngày chạy cửa sổ lookback (ví dụ 7 ngày gần nhất) và overwrite partition ngày/tuần tương ứng một cách idempotent.",
            en: "Keep `trips` and `ratings` decoupled; run the daily scorecard with a 7-day rolling lookback window and idempotent partition overwrite.",
          },
          {
            vi: "Chờ đủ 7 ngày mới nạp dữ liệu chuyến đi vào kho phân tích.",
            en: "Delay loading trips into the warehouse by 7 days.",
          },
        ],
        correct: 1,
        explanation: {
          vi: "Tách bảng `trips` (có ngay sau khi hoàn thành) khỏi `ratings` (cập nhật bất đồng bộ) kết hợp cửa sổ lookback 7 ngày giúp doanh thu có ngay trong ngày mà điểm chất lượng vẫn cập nhật đầy đủ.",
          en: "Decoupling `trips` and `ratings` with a rolling lookback window delivers same-day revenue while seamlessly absorbing late rider ratings.",
        },
        tradeoff: {
          vi: "Tốn thêm một phần nhỏ chi phí tính lại 7 ngày gần nhất nhưng giữ logic cực đơn giản và luôn đồng nhất khi backfill.",
          en: "Recomputes a small 7-day rolling window in exchange for simple, deterministic backfills.",
        },
      },
      {
        id: "ride-udf",
        stepLabel: {
          vi: "Quyết định 3 · Tối ưu PySpark cho dữ liệu chuyến đi",
          en: "Decision 3 · Optimizing PySpark Transformations",
        },
        prompt: {
          vi: "Đội dữ liệu viết Python UDF trên PySpark để phân loại chuyến đi ngắn/trung bình/dài từ `distance_km` trên 1,5 triệu chuyến/ngày làm job chậm gấp 5 lần. Nên sửa thế nào?",
          en: "An engineer used a row-by-row Python UDF in PySpark to classify trip distances across 1.5M trips/day, slowing the job 5x. What is the right fix?",
        },
        options: [
          {
            vi: "Thay Python UDF bằng biểu thức native `F.when(...).otherwise(...)` của Spark SQL để Catalyst tối ưu và chạy thẳng trong JVM (Whole-Stage Codegen), chỉ dùng Pandas UDF khi bắt buộc cần thư viện Python.",
            en: "Replace the Python UDF with native Spark `F.when(...).otherwise(...)` so Catalyst compiles it in JVM Whole-Stage Codegen; reserve Pandas UDFs only for mandatory Python libraries.",
          },
          {
            vi: "Giữ Python UDF nhưng gọi `.collect()` về driver để chạy vòng lặp `for` cho nhanh.",
            en: "Keep the Python UDF logic by calling `.collect()` to the driver and looping in Python.",
          },
          {
            vi: "Chuyển toàn bộ số thực sang chuỗi trước khi truyền vào Python UDF.",
            en: "Cast all numeric fields to strings before passing into the Python UDF.",
          },
        ],
        correct: 0,
        explanation: {
          vi: "Python UDF thông thường phải serialize từng dòng dữ liệu qua pipe giữa JVM và Python worker, tắt hoàn toàn tối ưu hóa Catalyst. Biểu thức native Spark chạy trong JVM nhanh hơn nhiều lần và tránh OOM overhead.",
          en: "Row-by-row Python UDFs serialize every row between JVM and Python processes and opaque-box Catalyst. Native Spark expressions execute directly in JVM with zero serialization overhead.",
        },
        tradeoff: {
          vi: "Mất đi một chút linh hoạt của Python thuần cho logic cực phức tạp, nhưng với quy tắc phân loại/tính cước thì native Spark ngắn hơn, nhanh hơn và ít lỗi bộ nhớ hơn.",
          en: "For complex ML/scientific code use vectorized Pandas UDFs; for business rules, native Spark is faster and safer.",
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
        vi: "Quan sát 3 bảng OLTP / Master Data ở cột trái, tự quyết định cách chuẩn hóa tài khoản, địa điểm đón/trả và tách grain đánh giá rồi mở Schema Canvas tự vẽ.",
        en: "Inspect the 3 raw OLTP / Master Data tables on the left, decide how to normalize accounts, pickup/dropoff zones, and delayed ratings, then build on the blank Canvas.",
      },
      href: hrefOf({ name: "practice", area: "modeling", item: "ride-sharing" }),
      entities: ["riders", "drivers", "locations", "trips", "ratings"],
      businessQuestions: {
        vi: [
          "Hiệu suất từng tài xế theo thành phố: số chuyến hoàn thành, tổng cước phí và điểm đánh giá trung bình từ hành khách?",
          "Top tuyến đón → trả có hướng nóng nhất mỗi thành phố (ví dụ: Sân bay Nội Bài → Hoàn Kiếm) để điều phối xe?",
          "Tài xế mới chưa có đánh giá nào vẫn phải xuất hiện trên bảng xếp hạng với tổng thu nhập chính xác?",
        ],
        en: [
          "Driver scorecard by city: completed trips, total fare earned, and average rider-given rating?",
          "Busiest directed pickup → dropoff routes per city (e.g., Noi Bai Airport → Hoan Kiem) for fleet dispatch?",
          "Drivers with zero ratings so far must still appear on the scorecard with accurate total fare?",
        ],
      },
      constraints: {
        vi: [
          "Bảng `master_accounts` đang trộn chung hành khách và tài xế — hành khách có hàng loạt cột `vehicle_type`, `license_no` bị NULL.",
          "Mỗi chuyến (`oltp_trip_bookings`) đều cần 2 đầu địa điểm (điểm đón và điểm trả) đang lưu dưới dạng chuỗi lặp lại.",
          "Đánh giá (`oltp_trip_feedback`) có thể phát sinh 0, 1 hoặc 2 dòng mỗi chuyến (khách chấm tài xế & ngược lại) và gửi trễ 1–3 ngày sau chuyến đi.",
        ],
        en: [
          "`master_accounts` mixes riders and drivers in one table — rider rows carry sparse NULLs for `vehicle_type` and `license_no`.",
          "Every trip (`oltp_trip_bookings`) references two locations (pickup and dropoff) currently stored as repeated text strings.",
          "Feedback (`oltp_trip_feedback`) generates 0, 1, or 2 rows per trip (rider rating driver & vice versa) arriving 1–3 days late.",
        ],
      },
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
          vi: "Bám Chặng 2 (Modeling) & Chặng 3 (SQL Routes)",
          en: "Ties to Stage 2 (Modeling) & Stage 3 (SQL Routes)",
        },
        question: {
          vi: "Trong schema VeloRide, khái niệm Role-Playing Dimension áp dụng cho bảng `locations` như thế nào và vì sao không tạo 2 bảng `pickup_locations` và `dropoff_locations` riêng?",
          en: "How does Role-Playing Dimension apply to `locations` in VeloRide, and why not maintain separate `pickup_locations` and `dropoff_locations` tables?",
        },
        answer: {
          vi: [
            "Một địa điểm vật lý như `Noi Bai Airport` vừa có thể là điểm đón của chuyến này vừa là điểm trả của chuyến khác. Lưu duy nhất 1 bảng `locations` rồi cho `trips` giữ 2 khóa ngoại (`pickup_location_id`, `dropoff_location_id`) giúp quản lý tên khu vực, thành phố và tọa độ tại một chỗ duy nhất.",
            "Khi truy vấn tuyến đường (như Chặng 3), chỉ cần join `locations` 2 lần với 2 alias (`pu` và `do_loc`).",
          ],
          en: [
            "The same physical zone (`Noi Bai Airport`) acts as pickup for one trip and dropoff for another. Keeping one `locations` table referenced by two FKs on `trips` maintains a single source of truth for names, cities, and coordinates.",
            "Queries simply join `locations` twice with clear aliases (`pu` and `do_loc`).",
          ],
        },
        keyPoints: {
          vi: [
            "Giảm trùng lặp ETL và tránh lệch tên khu vực giữa đón và trả.",
            "Có thể tạo view alias trong tầng semantic/BI nếu người dùng cần tên bảng rõ nghĩa.",
          ],
          en: [
            "Prevents duplicated ETL and inconsistent zone naming.",
            "BI layers can expose lightweight views (`dim_pickup_location`, `dim_dropoff_location`) over the same physical table.",
          ],
        },
      },
      {
        id: "sc-ride-qa-2",
        stageRef: {
          vi: "Bám Chặng 2 & Chặng 3 (Driver Scorecard)",
          en: "Ties to Stage 2 & Stage 3 (Driver Scorecard)",
        },
        question: {
          vi: "Tại sao khi tính bảng hiệu suất tài xế trên `trips` và `ratings`, join trực tiếp rồi lọc `WHERE r.from_rider = true` lại sai kép?",
          en: "Why does directly joining `trips` to `ratings` with `WHERE r.from_rider = true` cause two distinct bugs in the driver scorecard?",
        },
        answer: {
          vi: [
            "Lỗi 1 (mất dữ liệu): nếu đặt `r.from_rider = true` trong `WHERE` sau `LEFT JOIN`, mọi chuyến hoàn thành nhưng chưa được hành khách đánh giá (như tài xế Nam) sẽ bị loại sạch khỏi tổng thu nhập và số chuyến.",
            "Lỗi 2 (fanout): nếu dữ liệu thực tế có nhiều bản ghi đánh giá trên 1 chuyến (hoặc bỏ điều kiện lọc), `SUM(t.fare)` bị cộng lặp nhiều lần. Tách 2 CTE tính riêng `trip_stats` và `rider_ratings` rồi `LEFT JOIN` giải quyết triệt để cả hai lỗi.",
          ],
          en: [
            "Bug 1 (dropped drivers): placing `r.from_rider = true` in `WHERE` turns a `LEFT JOIN` into an `INNER JOIN`, erasing completed trips from unrated drivers like Nam.",
            "Bug 2 (fare fanout): multiple rating rows per trip double-count `SUM(t.fare)`. Aggregating `trip_stats` and `rider_ratings` in separate CTEs fixes both cleanly.",
          ],
        },
        keyPoints: {
          vi: [
            "Không bao giờ lọc cột của bảng phải trong `WHERE` sau `LEFT JOIN`.",
            "Luôn tổng hợp trước khi join nếu hai bảng có quan hệ 1:N.",
          ],
          en: [
            "Never filter right-side columns in `WHERE` after a `LEFT JOIN`.",
            "Pre-aggregate 1:N child tables in CTEs before joining.",
          ],
        },
      },
      {
        id: "sc-ride-qa-3",
        stageRef: { vi: "Bám Chặng 2 (Modeling)", en: "Ties to Stage 2 (Modeling)" },
        question: {
          vi: "Vì sao VeloRide tách `riders` và `drivers` thành hai bảng riêng thay vì gộp chung một bảng `users` có cột `role`?",
          en: "Why separate `riders` and `drivers` instead of one `users` table with a `role` column?",
        },
        answer: {
          vi: [
            "Một người ngoài đời có thể vừa làm tài xế vừa đi xe như hành khách, nhưng bộ thuộc tính phân tích của hai vai trò rất khác nhau (`license_number`, `vehicle_type`, ngày duyệt hồ sơ chỉ có ở tài xế; còn hành khách có phương thức thanh toán, hạng thành viên).",
            "Tách riêng tránh hàng loạt cột NULL thưa thớt, giúp khóa ngoại `trips.rider_id` và `trips.driver_id` rõ nghĩa và kiểm soát tính toàn vẹn dữ liệu chặt chẽ hơn.",
          ],
          en: [
            "One person can be both a rider and a driver, yet their analytical attributes diverge sharply (`license_number`, `vehicle_type` apply only to drivers).",
            "Separating entities avoids sparse NULL columns and gives `trips.rider_id` and `trips.driver_id` crisp referential integrity.",
          ],
        },
        keyPoints: {
          vi: [
            "Tránh bảng `users` phình to toàn giá trị NULL theo vai trò.",
            "Vẫn có thể liên kết bằng `account_id` nếu cần nhận diện người dùng kiêm cả 2 vai trò.",
          ],
          en: [
            "Avoids sparse role-specific NULL columns.",
            "Still supports linking dual-role accounts via an optional shared `account_id`.",
          ],
        },
      },
    ],
  },
];
