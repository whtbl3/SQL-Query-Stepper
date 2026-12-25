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

export interface ModelingPreflightQuestion {
  id: string;
  label: { vi: string; en: string };
  prompt: { vi: string; en: string };
  options: {
    text: { vi: string; en: string };
    why: { vi: string; en: string };
  }[];
  correct: number;
}

export interface QaDefenseOption {
  text: { vi: string; en: string };
  valid: boolean;
  why: { vi: string; en: string };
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
  /** 2-question auto-graded Kimball pre-flight check rendered inside Stage 2 brief. */
  preflight: [ModelingPreflightQuestion, ModelingPreflightQuestion];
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
  /** 4 concrete production defense claims (2 valid + 2 traps) for auto-graded Stage 4. */
  defenseOptions: QaDefenseOption[];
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
                vi: "1 dòng = 1 dòng hàng trong đơn (`order_item_id`)",
                en: "1 row = 1 order line item (`order_item_id`)",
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
        defenseOptions: [
          {
            text: {
              vi: "Đặt grain ở cấp dòng hàng (`order_item_id`) để cắt được doanh thu theo từng `product_id` và `category` mà không bị nhân đôi.",
              en: "Use order-line grain (`order_item_id`) so revenue slices cleanly by `product_id` and `category` without join fanout.",
            },
            valid: true,
            why: {
              vi: "Đúng: đơn hàng 1001 có nhiều dòng thuộc nhiều SKU; atomic grain cho phép rollup mọi chiều an toàn.",
              en: "Correct: order 1001 holds multiple SKUs; atomic grain rolls up safely to every dimension.",
            },
          },
          {
            text: {
              vi: "Lưu `dim_dates` với khóa `date_id` dạng `YYYYMMDD` (INT 4 byte) tính sẵn thứ/quý/ngày lễ để đồng nhất lịch BI và dễ partition.",
              en: "Use a pre-computed `dim_dates` table with compact `YYYYMMDD` integer keys for consistent BI calendars and clean partitioning.",
            },
            valid: true,
            why: {
              vi: "Đúng: tránh lệch múi giờ và không phải lặp hàm ngày giờ phức tạp trên hàng trăm triệu dòng.",
              en: "Correct: eliminates timezone drift and repeated date expressions on huge fact tables.",
            },
          },
          {
            text: {
              vi: "Gộp `fact_orders` về 1 dòng / `order_id` rồi join với `oltp_order_items` mỗi lần BI mở báo cáo danh mục.",
              en: "Keep `fact_orders` at 1 row per `order_id` and join to `oltp_order_items` on every category dashboard load.",
            },
            valid: false,
            why: {
              vi: "Bẫy fanout: join thẳng 1:N ở BI vừa làm chậm truy vấn vừa cực dễ cộng lặp các cột cấp đơn (phí ship, giảm giá).",
              en: "Fanout trap: BI-time 1:N joins slow dashboards and easily double-count order-level measures.",
            },
          },
          {
            text: {
              vi: "Lưu ngày dưới dạng chuỗi `'Mon, Jan 10'` trong Fact để BI đỡ phải join bảng `dim_dates`.",
              en: "Store formatted strings like `'Mon, Jan 10'` inside the Fact to avoid joining `dim_dates`.",
            },
            valid: false,
            why: {
              vi: "Bẫy hiệu năng & sắp xếp: chuỗi tốn dung lượng, sắp xếp theo bảng chữ cái sai thứ tự thời gian và phá partition pruning.",
              en: "Storage & sort trap: string dates bloat facts, sort alphabetically instead of chronologically, and hurt pruning.",
            },
          },
        ],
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
        defenseOptions: [
          {
            text: {
              vi: "Đóng băng giá thực thu (`unit_price` / `total_amount`) ngay trong `fact_orders` tại lúc giao dịch xảy ra.",
              en: "Freeze transacted `unit_price` / `total_amount` directly on `fact_orders` at purchase time.",
            },
            valid: true,
            why: {
              vi: "Đúng: giá thực bán là số đo sự kiện (fact), không bao giờ phụ thuộc giá niêm yết hiện tại của bảng dimension.",
              en: "Correct: transacted price is an immutable fact measure, never pulled retroactively from a mutable dimension.",
            },
          },
          {
            text: {
              vi: "Dùng SCD Type 2 (`product_sk`, `valid_from`, `valid_to`, `is_current`) trên `dim_products` để giữ đúng danh mục as-was lúc khách mua.",
              en: "Apply SCD Type 2 (`product_sk`, `valid_from`, `valid_to`, `is_current`) on `dim_products` for accurate as-was category attribution.",
            },
            valid: true,
            why: {
              vi: "Đúng: giữ lịch sử thay đổi thuộc tính dimension giúp đối soát báo cáo các quý cũ hoàn toàn chính xác.",
              en: "Correct: versioned dimension rows let historical quarterly reports reconcile accurately.",
            },
          },
          {
            text: {
              vi: "Chạy `UPDATE` ghi đè `category` và `list_price` (SCD Type 1) rồi tính `quantity * dim_products.list_price`.",
              en: "Overwrite `category` and `list_price` in place (SCD Type 1) and compute `quantity * dim_products.list_price`.",
            },
            valid: false,
            why: {
              vi: "Bẫy sai số tài chính: làm thay đổi ngược toàn bộ doanh thu các tháng đã chốt sổ kế toán.",
              en: "Accounting bug: silently rewrites closed-period revenue whenever a product price changes.",
            },
          },
          {
            text: {
              vi: "Chạy `DELETE + INSERT` toàn bộ bảng `fact_orders` mỗi lần có 1 sản phẩm đổi danh mục.",
              en: "Run a full `DELETE + INSERT` rewrite of `fact_orders` whenever one product changes category.",
            },
            valid: false,
            why: {
              vi: "Bẫy chi phí & mất lịch sử: tốn kém vô ích trên 500 GB/ngày và làm mất thông tin danh mục tại thời điểm bán.",
              en: "Cost & history trap: massively expensive at 500 GB/day and destroys point-in-time attribution.",
            },
          },
        ],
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
        defenseOptions: [
          {
            text: {
              vi: "Neo cả PostgreSQL và Iceberg vào cùng một mốc watermark `updated_at <= T` rồi đối soát cả `COUNT(*)`, `COUNT(DISTINCT order_id)` lẫn `SUM(total_amount)` theo `status`.",
              en: "Pin both PostgreSQL and Iceberg to a shared watermark `updated_at <= T`, comparing `COUNT(*)`, distinct keys, and `SUM(total_amount)` by `status`.",
            },
            valid: true,
            why: {
              vi: "Đúng: neo watermark tránh lệch giả do đơn mới đến liên tục, còn đối soát tổng tiền bắt được sai lệch giá trị ngầm.",
              en: "Correct: pinning the watermark stops moving-target noise while sum checks catch silent value corruption.",
            },
          },
          {
            text: {
              vi: "Ghi kết quả đối soát vào bảng audit và chỉ fast-forward WAP branch sang production khi chênh lệch = 0.",
              en: "Persist reconciliation metrics to an audit table and fast-forward the WAP branch only when discrepancy is zero.",
            },
            valid: true,
            why: {
              vi: "Đúng: biến kiểm soát chất lượng thành cổng chặn tự động trước khi người dùng BI thấy dữ liệu lỗi.",
              en: "Correct: turns reconciliation into an automated gate before BI dashboards expose bad data.",
            },
          },
          {
            text: {
              vi: "Chỉ cần kiểm tra `SELECT COUNT(*) > 0` trên bảng Iceberg production mỗi giờ.",
              en: "Only check `SELECT COUNT(*) > 0` on the production Iceberg table each hour.",
            },
            valid: false,
            why: {
              vi: "Bẫy kiểm thử hời hợt: không phát hiện được đơn bị nhân đôi, thiếu đơn `refunded`, hay lệch tiền tệ.",
              en: "False-confidence trap: misses duplicate orders, dropped refunds, and corrupted totals completely.",
            },
          },
          {
            text: {
              vi: "So sánh `COUNT(*)` live trên primary PostgreSQL lúc hiện tại với snapshot Iceberg của 40 phút trước rồi báo động mỗi khi lệch.",
              en: "Compare live `COUNT(*)` on primary PostgreSQL right now against an Iceberg snapshot from 40 minutes ago and page on any diff.",
            },
            valid: false,
            why: {
              vi: "Bẫy alert giả (moving target): hai mốc thời gian khác nhau nên lúc nào cũng lệch, khiến đội trực lờ đi cảnh báo thật.",
              en: "Moving-target trap: comparing mismatched cutoffs floods on-call with false positives.",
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
        defenseOptions: [
          {
            text: {
              vi: "Giữ nguyên bảng `events` bất biến (append-only) chứa `anonymous_id` làm định danh gốc của thiết bị/trình duyệt.",
              en: "Keep raw `events` immutable (append-only) with `anonymous_id` as the durable pre-login identifier.",
            },
            valid: true,
            why: {
              vi: "Đúng: bảo toàn nguyên vẹn hành trình đầu phễu và tránh chi phí rewrite partition lớn.",
              en: "Correct: preserves top-of-funnel attribution without rewriting historical partitions.",
            },
          },
          {
            text: {
              vi: "Ghi sự kiện `identify(anonymous_id, user_id)` vào bảng ánh xạ `users` và nối danh tính ở tầng Silver/Gold.",
              en: "Persist `identify(anonymous_id, user_id)` mappings in `users` and stitch identities in Silver/Gold queries.",
            },
            valid: true,
            why: {
              vi: "Đúng: tách riêng mapping giúp query lại lịch sử chính xác bất cứ lúc nào khi có thêm người đăng ký.",
              en: "Correct: decoupling the mapping table makes historical stitching repeatable and fast.",
            },
          },
          {
            text: {
              vi: "Xóa bỏ mọi sự kiện chưa đăng nhập (`user_id IS NULL`) trong Flink để giảm tải cho Iceberg.",
              en: "Drop anonymous events (`user_id IS NULL`) inside Flink to shrink Iceberg storage.",
            },
            valid: false,
            why: {
              vi: "Bẫy sai nghiệp vụ: làm mất 100% lượt xem blog và `/pricing` trước khi khách bấm đăng ký.",
              en: "Business-logic bug: destroys every blog and `/pricing` touchpoint before signup.",
            },
          },
          {
            text: {
              vi: "Mỗi khi 1 user đăng ký, chạy `UPDATE events SET user_id = ...` thẳng trên bảng Parquet 50k events/s.",
              en: "Run `UPDATE events SET user_id = ...` directly on the 50k/sec Parquet table for every signup.",
            },
            valid: false,
            why: {
              vi: "Bẫy I/O: gây bão write-amplification và xung đột commit trên lakehouse.",
              en: "Write-amplification trap: causes severe commit contention and tiny-file explosions.",
            },
          },
        ],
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
        defenseOptions: [
          {
            text: {
              vi: "1 phiên xem 2 trang pricing và có 2 conversions sẽ nhân thành 2 × 2 = 4 dòng (M:N fanout), làm sai lệch số phiên lẫn tổng tiền.",
              en: "A session with 2 pricing views and 2 conversions fans out into 2 × 2 = 4 rows, corrupting both counts and sums.",
            },
            valid: true,
            why: {
              vi: "Đúng: đây là nguyên nhân kinh điển khiến tỷ lệ chuyển đổi và doanh thu phễu bị đội lên vô lý.",
              en: "Correct: classic M:N join fanout inflates conversion totals and revenue silently.",
            },
          },
          {
            text: {
              vi: "Khử trùng/tổng hợp từng vế về đúng grain `1 dòng / session_id` trong CTE riêng rồi mới `LEFT JOIN`.",
              en: "Pre-aggregate each branch to exactly 1 row per `session_id` in separate CTEs before `LEFT JOIN`ing.",
            },
            valid: true,
            why: {
              vi: "Đúng: khóa chặt grain 1:1 giữa hai CTE trước khi tính tỷ lệ chuyển đổi.",
              en: "Correct: guarantees a clean 1:1 join at session grain.",
            },
          },
          {
            text: {
              vi: "Dùng `INNER JOIN` thay vì `LEFT JOIN` để loại bớt dòng thừa và không cần CTE.",
              en: "Switch `LEFT JOIN` to `INNER JOIN` to drop extra rows without pre-aggregating.",
            },
            valid: false,
            why: {
              vi: "Bẫy kép: vừa vẫn bị nhân dòng M:N vừa xóa sạch các phiên xem `/pricing` nhưng không chuyển đổi (tỷ lệ thành 100%).",
              en: "Double trap: still fans out matching rows AND deletes non-converting sessions (falsely yielding 100%).",
            },
          },
          {
            text: {
              vi: "Chạy `SUM(DISTINCT amount)` sau khi join trực tiếp là đủ chính xác.",
              en: "Using `SUM(DISTINCT amount)` after the direct join solves all inflation bugs.",
            },
            valid: false,
            why: {
              vi: "Bẫy số liệu: nếu 2 đơn hàng hợp lệ cùng trị giá `$49`, `SUM(DISTINCT)` sẽ vô tình xóa mất 1 đơn thật.",
              en: "Silent data-loss trap: collapses two legitimate `$49` upgrades into a single `$49`.",
            },
          },
        ],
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
        defenseOptions: [
          {
            text: {
              vi: "Đánh đổi chuẩn hóa để dashboard 90–365 ngày đọc bảng tổng hợp nhỏ gọn dưới 1 giây với chi phí ổn định.",
              en: "Trades normalization for predictable sub-second 90–365 day dashboards at low compute cost.",
            },
            valid: true,
            why: {
              vi: "Đúng: đây là mẫu serving rollup tiêu chuẩn khi bảng atomic `events` có hàng tỷ dòng.",
              en: "Correct: standard serving-layer rollup pattern over multi-billion-row event tables.",
            },
          },
          {
            text: {
              vi: "Chấp nhận trách nhiệm vận hành pipeline backfill idempotent theo ngày mỗi khi có late data hoặc đổi định nghĩa phiên.",
              en: "Accepts owning idempotent daily recompute/backfills whenever late events arrive or session rules evolve.",
            },
            valid: true,
            why: {
              vi: "Đúng: không có sự tối ưu nào miễn phí — cần chủ động kế hoạch đồng bộ với tầng gốc.",
              en: "Correct: names the exact operational trade-off and keeps the rollup faithful to source facts.",
            },
          },
          {
            text: {
              vi: "Cộng trực tiếp cột `daily_dau` của 30 ngày liên tiếp để tính số người dùng hoạt động hàng tháng (MAU).",
              en: "Sum `daily_dau` across 30 days to report Monthly Active Users (MAU).",
            },
            valid: false,
            why: {
              vi: "Bẫy chỉ số không cộng được (non-additive): một khách ghé 10 ngày sẽ bị đếm thành 10 người trong MAU.",
              en: "Non-additive trap: double-counts returning users across days (must use HLL/Theta sketch or atomic distinct).",
            },
          },
          {
            text: {
              vi: "Xóa luôn bảng `events` sau khi `daily_aggregates` chạy xong vì dashboard không còn cần đến.",
              en: "Delete raw `events` once `daily_aggregates` finishes because dashboards no longer read it.",
            },
            valid: false,
            why: {
              vi: "Bẫy không thể phục hồi: mất dữ liệu gốc sẽ không bao giờ backfill lại được khi phát hiện bug.",
              en: "Irreversible trap: destroys your ability to recompute metrics or debug logic bugs.",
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
        defenseOptions: [
          {
            text: {
              vi: "Dùng duy nhất 1 bảng `locations` với 2 khóa ngoại (`pickup_location_id`, `dropoff_location_id`) trên `trips` để giữ single source of truth.",
              en: "Keep one `locations` table referenced by two FKs (`pickup_location_id`, `dropoff_location_id`) on `trips` as a single source of truth.",
            },
            valid: true,
            why: {
              vi: "Đúng: mọi địa điểm (như Nội Bài) chỉ cập nhật tên, thành phố, tọa độ tại 1 nơi duy nhất.",
              en: "Correct: updates to zone names, cities, or coordinates happen in one authoritative place.",
            },
          },
          {
            text: {
              vi: "Join `locations` hai lần với alias rõ ràng (`pu`, `do_loc`) hoặc tạo semantic view alias cho BI.",
              en: "Join `locations` twice using clear aliases (`pu`, `do_loc`) or expose lightweight BI view aliases.",
            },
            valid: true,
            why: {
              vi: "Đúng: vẫn rất dễ đọc cho analyst mà không phải nhân đôi dữ liệu vật lý.",
              en: "Correct: preserves analyst ergonomics without duplicating storage or ETL.",
            },
          },
          {
            text: {
              vi: "Nhân đôi dữ liệu sang 2 bảng vật lý `pickup_locations` và `dropoff_locations` với 2 job ETL khác nhau.",
              en: "Duplicate data into physical `pickup_locations` and `dropoff_locations` tables with separate ETL jobs.",
            },
            valid: false,
            why: {
              vi: "Bẫy bảo trì: hai job ETL dễ lệch dữ liệu khi thêm khu vực mới hoặc đổi tên quận/huyện.",
              en: "Drift trap: separate ETL pipelines inevitably fall out of sync on new or renamed zones.",
            },
          },
          {
            text: {
              vi: "Gom 2 đầu thành 1 cột chuỗi `'Noi Bai -> Hoan Kiem'` duy nhất trên `trips`.",
              en: "Concatenate both zones into a single `'Noi Bai -> Hoan Kiem'` string column on `trips`.",
            },
            valid: false,
            why: {
              vi: "Bẫy truy vấn: mất khả năng lọc riêng tất cả chuyến đón tại sân bay hoặc trả tại Hoàn Kiếm.",
              en: "Query trap: breaks indexing and filtering by pickup or dropoff zone independently.",
            },
          },
        ],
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
        defenseOptions: [
          {
            text: {
              vi: "Lọc `r.from_rider = true` trong `WHERE` biến `LEFT JOIN` thành `INNER JOIN`, làm biến mất mọi tài xế chưa có đánh giá.",
              en: "Filtering `r.from_rider = true` in `WHERE` collapses the `LEFT JOIN` into an `INNER JOIN`, dropping unrated drivers.",
            },
            valid: true,
            why: {
              vi: "Đúng: các dòng không khớp có `r.from_rider IS NULL` nên bị mệnh đề `WHERE` loại bỏ.",
              en: "Correct: unmatched NULL rows fail the `WHERE` predicate and vanish from earnings totals.",
            },
          },
          {
            text: {
              vi: "Nếu 1 chuyến có nhiều dòng `ratings`, `SUM(t.fare)` sẽ bị nhân đôi — phải tách CTE tổng hợp riêng rồi mới `LEFT JOIN`.",
              en: "Multiple `ratings` per trip double-count `SUM(t.fare)` — pre-aggregate each side in CTEs before `LEFT JOIN`ing.",
            },
            valid: true,
            why: {
              vi: "Đúng: cách này triệt tiêu đồng thời lỗi mất dòng lẫn lỗi fanout doanh thu.",
              en: "Correct: cleanly eliminates both dropped drivers and fare fanout at once.",
            },
          },
          {
            text: {
              vi: "Đổi thành `RIGHT JOIN ratings` để không bị mất tài xế mới.",
              en: "Switch to `RIGHT JOIN ratings` to retain newly onboarded drivers.",
            },
            valid: false,
            why: {
              vi: "Bẫy đảo chiều: càng mất sạch toàn bộ tài xế và chuyến đi chưa có đánh giá.",
              en: "Reversed-join trap: discards every trip and driver without a rating row.",
            },
          },
          {
            text: {
              vi: "Gán mặc định `COALESCE(r.score, 0)` trước khi tính `AVG` để tránh lỗi NULL.",
              en: "Replace missing scores with `COALESCE(r.score, 0)` before averaging to avoid NULLs.",
            },
            valid: false,
            why: {
              vi: "Bẫy thống kê: biến tài xế chưa được chấm thành bị chấm 0 sao, kéo tụt điểm trung bình sai thực tế.",
              en: "Statistical trap: treats unrated trips as 0-star reviews, dragging down average ratings unfairly.",
            },
          },
        ],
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
        defenseOptions: [
          {
            text: {
              vi: "Thuộc tính của tài xế (`vehicle_type`, `license_no`) và hành khách khác biệt rõ — tách riêng tránh bảng phình cột NULL thưa thớt.",
              en: "Driver attributes (`vehicle_type`, `license_no`) diverge sharply from rider attributes — splitting avoids sparse NULLs.",
            },
            valid: true,
            why: {
              vi: "Đúng: bảng gọn gàng hơn, dễ đặt ràng buộc `NOT NULL` đúng với từng vai trò.",
              en: "Correct: cleaner schema with meaningful `NOT NULL` constraints per entity.",
            },
          },
          {
            text: {
              vi: "Khóa ngoại `trips.rider_id` và `trips.driver_id` rõ nghĩa hơn, vẫn có thể liên kết chéo người dùng kiêm 2 vai trò qua `account_id`.",
              en: "Gives `trips.rider_id` and `trips.driver_id` crisp FK integrity while optionally linking dual-role people via `account_id`.",
            },
            valid: true,
            why: {
              vi: "Đúng: vừa đảm bảo toàn vẹn khóa ngoại vừa không đánh mất mối liên hệ tài khoản thật.",
              en: "Correct: preserves both referential clarity and cross-role identity analysis.",
            },
          },
          {
            text: {
              vi: "Một tài xế trong thực tế không bao giờ được phép làm hành khách đặt xe.",
              en: "Drivers are physically forbidden from ever booking rides as riders.",
            },
            valid: false,
            why: {
              vi: "Bẫy giả định sai: người dùng hoàn toàn có thể có cả hai vai trò trên ứng dụng gọi xe.",
              en: "False assumption: real users frequently act as both drivers and riders.",
            },
          },
          {
            text: {
              vi: "Tách bảng chỉ để giảm số dòng mỗi bảng vì database không join nổi bảng lớn hơn 10.000 dòng.",
              en: "Split tables purely because databases cannot join tables over 10,000 rows.",
            },
            valid: false,
            why: {
              vi: "Bẫy hiểu sai bản chất: lý do là thiết kế dữ liệu/toàn vẹn & giảm cột NULL, không phải giới hạn 10.000 dòng.",
              en: "Misconception: the motivation is schema cleanliness and integrity, not a 10k-row engine limit.",
            },
          },
        ],
      },
    ],
  },
];
