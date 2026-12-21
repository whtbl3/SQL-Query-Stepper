import { hrefOf } from "../router";

export type CompareCategory = "streaming" | "storage" | "compute" | "modeling";

export interface CompareRow {
  criterion: { vi: string; en: string };
  left: { vi: string; en: string };
  right: { vi: string; en: string };
}

export interface ComparePair {
  id: string;
  category: CompareCategory;
  leftName: string;
  rightName: string;
  tagline: { vi: string; en: string };
  rows: CompareRow[];
  chooseLeft: { vi: string; en: string };
  chooseRight: { vi: string; en: string };
  soundbite: { vi: string; en: string };
  relatedHref?: string;
  relatedLabel?: { vi: string; en: string };
}

export const COMPARE_CATEGORIES: {
  id: CompareCategory | "all";
  label: { vi: string; en: string };
}[] = [
  { id: "all", label: { vi: "Tất cả", en: "All" } },
  { id: "streaming", label: { vi: "Streaming & Messaging", en: "Streaming & Messaging" } },
  { id: "storage", label: { vi: "Storage & Lakehouse", en: "Storage & Lakehouse" } },
  { id: "compute", label: { vi: "Compute & Architecture", en: "Compute & Architecture" } },
  { id: "modeling", label: { vi: "Modeling & Warehouse", en: "Modeling & Warehouse" } },
];

export const COMPARE_PAIRS: ComparePair[] = [
  {
    id: "kafka-vs-rabbitmq",
    category: "streaming",
    leftName: "Apache Kafka",
    rightName: "RabbitMQ",
    tagline: {
      vi: "Distributed commit log bất biến vs Smart message broker theo hàng đợi",
      en: "Immutable distributed commit log vs Smart queue-based message broker",
    },
    rows: [
      {
        criterion: { vi: "Mô hình lưu trữ", en: "Storage model" },
        left: {
          vi: "Append-only log theo partition; giữ message theo retention (ngày/tuần), đọc lại (replay) được.",
          en: "Partitioned append-only log; retains messages by policy so consumers can replay.",
        },
        right: {
          vi: "Hàng đợi (Queue); xóa message ngay khi consumer ACK.",
          en: "Queue-based; deletes messages once acknowledged by the consumer.",
        },
      },
      {
        criterion: { vi: "Định tuyến (Routing)", en: "Routing" },
        left: {
          vi: "Dumb broker, smart consumer; phân luồng đơn giản theo topic + partition key.",
          en: "Dumb broker, smart consumer; simple topic + partition key routing.",
        },
        right: {
          vi: "Smart broker với Exchange linh hoạt (direct, topic, fanout, headers, priority queue).",
          en: "Smart broker with rich exchanges (direct, topic, fanout, headers, priority queues).",
        },
      },
      {
        criterion: { vi: "Thông lượng & Consumer", en: "Throughput & Fan-out" },
        left: {
          vi: "Hàng triệu msg/giây; nhiều consumer group đọc độc lập cùng 1 luồng sự kiện.",
          en: "Millions of msg/s; multiple independent consumer groups read the same stream.",
        },
        right: {
          vi: "Hàng chục nghìn msg/giây; mạnh về work queue & retry/dead-letter theo từng task.",
          en: "Tens of thousands msg/s; excels at task queues, per-message acks & complex retries.",
        },
      },
      {
        criterion: { vi: "Thứ tự (Ordering)", en: "Ordering" },
        left: {
          vi: "Đảm bảo thứ tự chặt trong từng partition (theo key).",
          en: "Strict ordering per partition key.",
        },
        right: {
          vi: "FIFO trên 1 queue với 1 consumer; mất thứ tự khi nhiều consumer hoặc requeue.",
          en: "FIFO with single consumer; ordering breaks with competing consumers or requeues.",
        },
      },
    ],
    chooseLeft: {
      vi: "Clickstream, CDC, event sourcing, cần replay dữ liệu cho nhiều hệ thống downstream (Spark, Flink, Lakehouse).",
      en: "Clickstream, CDC, event sourcing, high throughput, or multi-consumer replay.",
    },
    chooseRight: {
      vi: "Task queue microservice, routing phức tạp, priority queue, gửi email/thanh toán cần ACK từng job.",
      en: "Microservice work queues, complex routing, priority jobs, or per-message ACK/DLQ.",
    },
    soundbite: {
      vi: "Kafka là cuốn sổ cái sự kiện để nhiều hệ thống đọc lại nhiều lần với thông lượng cực lớn; RabbitMQ là bưu điện định tuyến từng tác vụ rồi xóa ngay khi giao xong.",
      en: "Kafka is a replayable high-throughput event log for many consumers; RabbitMQ is a smart post office that routes individual tasks and removes them upon delivery.",
    },
    relatedHref: hrefOf({ name: "system", section: "tool", item: "kafka" }),
    relatedLabel: { vi: "Mở trang Kafka", en: "Open Kafka tool" },
  },
  {
    id: "iceberg-vs-delta",
    category: "storage",
    leftName: "Apache Iceberg",
    rightName: "Delta Lake",
    tagline: {
      vi: "Hai chuẩn Open Table Format hàng đầu cho Lakehouse (ACID, Time Travel, Schema Evolution)",
      en: "Leading open Lakehouse table formats with ACID, Time Travel, and Schema Evolution",
    },
    rows: [
      {
        criterion: { vi: "Quản trị & Hệ sinh thái", en: "Governance & Ecosystem" },
        left: {
          vi: "Apache Software Foundation; engine-agnostic từ đầu (Trino, Snowflake, BigQuery, Flink, Spark, Athena).",
          en: "Apache Foundation; engine-neutral from day one (Trino, Snowflake, BigQuery, Flink, Spark).",
        },
        right: {
          vi: "Linux Foundation (Databricks dẫn dắt); tích hợp sâu và mượt nhất trên Spark/Databricks (có UniForm).",
          en: "Linux Foundation (Databricks-led); deepest native integration on Spark/Databricks (plus UniForm).",
        },
      },
      {
        criterion: { vi: "Partitioning", en: "Partitioning" },
        left: {
          vi: "Hidden Partitioning & Partition Evolution — đổi chiến lược partition không cần viết lại dữ liệu cũ.",
          en: "Hidden partitioning & in-place partition evolution without rewriting historical files.",
        },
        right: {
          vi: "Truyền thống theo cột vật lý; thế hệ mới dùng Liquid Clustering để bỏ partition cứng.",
          en: "Historically physical partitions; modern Delta uses Liquid Clustering to replace rigid partitions.",
        },
      },
      {
        criterion: { vi: "Metadata Layer", en: "Metadata Layer" },
        left: {
          vi: "Cây phân cấp Catalog → Metadata JSON → Manifest List → Manifest File (lọc file nhanh ở quy mô PB).",
          en: "Hierarchical Catalog → Metadata JSON → Manifest List → Manifest Files (fast pruning at PB scale).",
        },
        right: {
          vi: "Transaction log `_delta_log/*.json` kèm checkpoint Parquet định kỳ mỗi 10 commit.",
          en: "Linear `_delta_log/*.json` transaction log compacted with periodic Parquet checkpoints.",
        },
      },
      {
        criterion: { vi: "Row-level Deletes/Updates", en: "Row-level Deletes/Updates" },
        left: {
          vi: "Hỗ trợ cả Copy-on-Write (CoW) và Merge-on-Read (MoR — Position/Equality deletes).",
          en: "Supports both Copy-on-Write (CoW) and Merge-on-Read (MoR position/equality deletes).",
        },
        right: {
          vi: "Copy-on-Write truyền thống + Deletion Vectors cho Merge-on-Read nhanh.",
          en: "Copy-on-Write plus Deletion Vectors for fast Merge-on-Read mutations.",
        },
      },
    ],
    chooseLeft: {
      vi: "Hệ thống multi-engine (Snowflake + Trino + Flink + Spark), ưu tiên chuẩn mở trung lập và Hidden Partitioning.",
      en: "Multi-engine stacks (Snowflake, Trino, Flink, Spark) prioritizing vendor neutrality and partition evolution.",
    },
    chooseRight: {
      vi: "Đội ngũ chạy chủ lực trên Databricks / Spark, tận dụng Liquid Clustering, Photon và Unity Catalog.",
      en: "Databricks / Spark-first teams leveraging Liquid Clustering, Photon, and Unity Catalog.",
    },
    soundbite: {
      vi: "Cả hai đều mang ACID & Time Travel lên Object Storage; chọn Iceberg nếu ưu tiên multi-engine & partition evolution, chọn Delta nếu hệ sinh thái xoay quanh Spark/Databricks.",
      en: "Both bring ACID and Time Travel to object storage; pick Iceberg for multi-engine neutrality and partition evolution, or Delta for Spark/Databricks-centric stacks.",
    },
    relatedHref: hrefOf({ name: "system", section: "tool", item: "lakehouse" }),
    relatedLabel: { vi: "Mở trang Iceberg / Delta", en: "Open Iceberg / Delta" },
  },
  {
    id: "batch-vs-streaming",
    category: "compute",
    leftName: "Batch Processing",
    rightName: "Stream Processing",
    tagline: {
      vi: "Xử lý theo lô hữu hạn (giờ/ngày) vs Xử lý luồng liên tục (giây/mili-giây)",
      en: "Bounded periodic datasets vs Unbounded continuous event streams",
    },
    rows: [
      {
        criterion: { vi: "Độ trễ dữ liệu (Freshness)", en: "Data freshness" },
        left: {
          vi: "Phút, giờ hoặc ngày (SLA báo cáo tài chính, đối soát cuối ngày).",
          en: "Minutes, hours, or daily (financial close, executive BI).",
        },
        right: {
          vi: "Mili-giây đến vài giây (chống gian lận, cảnh báo tồn kho, gợi ý tức thời).",
          en: "Milliseconds to seconds (fraud detection, stock alerts, live pricing).",
        },
      },
      {
        criterion: { vi: "Độ phức tạp vận hành", en: "Operational complexity" },
        left: {
          vi: "Thấp — dễ backfill, dễ debug, dễ đảm bảo chính xác tuyệt đối với toàn bộ dữ liệu.",
          en: "Lower — straightforward backfills, simple debugging, complete input boundaries.",
        },
        right: {
          vi: "Cao — phải quản lý state (RocksDB), watermark, dữ liệu đến trễ, out-of-order và checkpoint.",
          en: "Higher — requires state backends, watermarks, late/out-of-order handling, and checkpointing.",
        },
      },
      {
        criterion: { vi: "Chi phí hạ tầng", en: "Infrastructure cost" },
        left: {
          vi: "Chạy theo lịch rồi tắt cluster → tối ưu chi phí cho khối lượng lớn.",
          en: "Ephemeral clusters spin down after runs → cost-efficient for high volume.",
        },
        right: {
          vi: "Cluster chạy 24/7 (always-on) → cần bài toán tạo giá trị thực sự từ độ trễ thấp.",
          en: "Always-on 24/7 compute → justify with clear low-latency business value.",
        },
      },
    ],
    chooseLeft: {
      vi: "Báo cáo doanh thu, đối soát kế toán, huấn luyện ML định kỳ, hoặc khi độ trễ 15–60 phút đã đủ cho nghiệp vụ.",
      en: "Financial reporting, reconciliation, periodic ML training, or whenever 15–60 min latency suffices.",
    },
    chooseRight: {
      vi: "Phát hiện gian lận, cảnh báo flash-sale hết hàng, giám sát SLA thời gian thực, personalisation tức thời.",
      en: "Fraud blocking, flash-sale inventory alerts, real-time SLA monitoring, or live personalization.",
    },
    soundbite: {
      vi: "Mặc định chọn Batch để rẻ, đơn giản và dễ đối soát; chỉ lên Streaming khi hành động nghiệp vụ thực sự mất giá trị nếu chậm vài phút.",
      en: "Default to Batch for simplicity, cost, and easy backfills; adopt Streaming only when business actions lose value after minutes of delay.",
    },
    relatedHref: hrefOf({
      name: "system",
      section: "roadmap",
      item: "batch",
      tab: "questions",
      q: "sys-bt-bs-3",
    }),
    relatedLabel: { vi: "Làm bài Batch vs Streaming", en: "Practice Batch vs Streaming" },
  },
  {
    id: "warehouse-vs-lake-vs-lakehouse",
    category: "storage",
    leftName: "Cloud Data Warehouse",
    rightName: "Data Lakehouse",
    tagline: {
      vi: "Snowflake / BigQuery quản lý trọn gói vs S3 + Iceberg/Delta mở hoàn toàn",
      en: "Managed Snowflake / BigQuery vs Open S3 + Iceberg/Delta Lakehouse",
    },
    rows: [
      {
        criterion: { vi: "Quyền sở hữu dữ liệu", en: "Data ownership" },
        left: {
          vi: "Lưu định dạng tối ưu độc quyền của vendor (dễ quản trị nhưng có nguy cơ vendor lock-in).",
          en: "Proprietary managed storage (zero ops, higher vendor lock-in).",
        },
        right: {
          vi: "Parquet + Iceberg/Delta nằm trực tiếp trên S3/GCS của bạn — nhiều engine cùng đọc không cần copy.",
          en: "Open Parquet + Iceberg/Delta in your own S3/GCS bucket — zero-copy multi-engine access.",
        },
      },
      {
        criterion: { vi: "Khối lượng công việc", en: "Workload fit" },
        left: {
          vi: "Xuất sắc cho SQL BI đồng thời cao (hàng trăm analyst/dashboard), ít phải tinh chỉnh.",
          en: "Excels at high-concurrency SQL BI with minimal tuning.",
        },
        right: {
          vi: "Gom cả dữ liệu thô, bán cấu trúc, ML/AI và BI trên 1 nền tảng với chi phí lưu trữ rẻ.",
          en: "Unifies raw, semi-structured, ML/AI, and BI at low object-storage cost.",
        },
      },
      {
        criterion: { vi: "Công sức vận hành", en: "Maintenance effort" },
        left: {
          vi: "Rất thấp — tự động compaction, clustering, tối ưu metadata.",
          en: "Minimal — automated compaction, caching, and metadata optimization.",
        },
        right: {
          vi: "Cần vận hành compaction (small files), expire snapshots và phân quyền catalog.",
          en: "Requires managing compaction, snapshot expiration, and catalog governance.",
        },
      },
    ],
    chooseLeft: {
      vi: "Team nhỏ 2–5 người ưu tiên ra BI nhanh, workload chủ yếu là SQL, không muốn tự quản trị compaction/cluster.",
      en: "Lean SQL-first teams prioritizing fast BI delivery and minimal ops overhead.",
    },
    chooseRight: {
      vi: "Dữ liệu hàng trăm TB–PB, có cả Spark/Flink/ML và BI, muốn tiết kiệm chi phí lưu trữ và tránh khóa chặt vào 1 vendor.",
      en: "Large multi-TB/PB platforms serving Spark, Flink, ML, and BI with open storage economics.",
    },
    soundbite: {
      vi: "Warehouse thắng về tốc độ triển khai và vận hành nhàn cho SQL BI; Lakehouse thắng về chi phí quy mô lớn, dữ liệu phi cấu trúc/ML và không bị lock-in.",
      en: "Warehouses win on turnkey SQL BI speed and low ops; Lakehouses win on PB-scale economics, ML/unstructured workloads, and open multi-engine freedom.",
    },
    relatedHref: hrefOf({
      name: "system",
      section: "tool",
      item: "lakehouse",
      tab: "interview",
      q: "warehouse-lake-lakehouse",
    }),
    relatedLabel: { vi: "Xem Q&A Warehouse vs Lakehouse", en: "Read Warehouse vs Lakehouse Q&A" },
  },
  {
    id: "star-vs-snowflake",
    category: "modeling",
    leftName: "Star Schema",
    rightName: "Snowflake Schema",
    tagline: {
      vi: "Dimension phi chuẩn hóa 1 tầng join vs Dimension chuẩn hóa tách nhánh nhiều tầng",
      en: "Denormalized single-hop dimensions vs Normalized multi-hop dimension hierarchies",
    },
    rows: [
      {
        criterion: { vi: "Số phép JOIN & Tốc độ đọc", en: "Join depth & Query speed" },
        left: {
          vi: "Tối đa 1 hop từ Fact → Dimension → query BI ngắn gọn, chạy nhanh và dễ hiểu.",
          en: "Single join hop from Fact → Dimension → simpler SQL and faster BI queries.",
        },
        right: {
          vi: "Nhiều hop (Fact → Product → Subcategory → Category) → query phức tạp và tốn join hơn.",
          en: "Multi-hop joins (Fact → Product → Subcategory → Category) → heavier query plans.",
        },
      },
      {
        criterion: { vi: "Lưu trữ & Dư thừa", en: "Storage & Redundancy" },
        left: {
          vi: "Lặp lại tên Category/Region trong Dimension, nhưng nén cột (Parquet/Warehouse) làm dung lượng gần như không đáng kể.",
          en: "Repeats hierarchy attributes, though columnar compression makes overhead tiny.",
        },
        right: {
          vi: "Chuẩn hóa 3NF cho Dimension nên giảm lặp lại và dễ cập nhật thuộc tính cấp cha.",
          en: "Normalized dimensions reduce duplication and isolate parent-attribute updates.",
        },
      },
    ],
    chooseLeft: {
      vi: "90% trường hợp Data Mart & BI hiện đại (Snowflake, BigQuery, Redshift, PowerBI/Tableau).",
      en: "90% of modern analytical marts and BI tools (Snowflake, BigQuery, PowerBI, Tableau).",
    },
    chooseRight: {
      vi: "Dimension có cấp bậc thay đổi độc lập, bảng dimension cực lớn (hàng chục triệu dòng) hoặc cần quản trị chặt thuộc tính cấp cha dùng chung.",
      en: "Massive dimensions or shared parent hierarchies with independent lifecycles and strict governance.",
    },
    soundbite: {
      vi: "Trong kho dữ liệu dạng cột hiện đại, luôn ưu tiên Star Schema để giảm join và dễ cho BI; chỉ tách Snowflake ở nhánh dimension quá lớn hoặc thay đổi độc lập.",
      en: "On modern columnar warehouses, default to Star Schema for fast, readable BI queries; snowflake only when a huge or shared hierarchy truly demands isolation.",
    },
    relatedHref: hrefOf({ name: "practice", area: "modeling", item: "ecommerce-star" }),
    relatedLabel: { vi: "Luyện vẽ Star Schema", en: "Practice Star Schema" },
  },
  {
    id: "kimball-vs-inmon",
    category: "modeling",
    leftName: "Kimball (Bottom-Up)",
    rightName: "Inmon (Top-Down)",
    tagline: {
      vi: "Xây Data Mart theo quy trình nghiệp vụ trước vs Xây Enterprise DW 3NF tập trung trước",
      en: "Business-process dimensional marts first vs Normalized enterprise DW first",
    },
    rows: [
      {
        criterion: { vi: "Kiến trúc lõi", en: "Core architecture" },
        left: {
          vi: "Dimensional Bus (Star Schema + Conformed Dimensions); Data Mart kết hợp thành DW.",
          en: "Dimensional bus (Star Schema + Conformed Dimensions); marts compose the DW.",
        },
        right: {
          vi: "Corporate Information Factory: kho trung tâm chuẩn hóa 3NF trước rồi mới tách ra các Data Mart.",
          en: "Corporate Information Factory: centralized 3NF EDW first, then dependent marts.",
        },
      },
      {
        criterion: { vi: "Thời gian ra giá trị", en: "Time to value" },
        left: {
          vi: "Nhanh — vài tuần đã có mart bán hàng/marketing phục vụ kinh doanh.",
          en: "Fast — deliver first business mart in weeks.",
        },
        right: {
          vi: "Chậm lúc đầu — tốn nhiều tháng thiết kế mô hình doanh nghiệp chuẩn 3NF.",
          en: "Slower upfront — months to model an enterprise-wide 3NF core.",
        },
      },
      {
        criterion: { vi: "Độ nhất quán toàn doanh nghiệp", en: "Enterprise consistency" },
        left: {
          vi: "Dễ lệch định nghĩa giữa các team nếu không giữ kỷ luật Conformed Dimensions.",
          en: "Risks metric drift across teams if Conformed Dimensions aren't enforced.",
        },
        right: {
          vi: "Một nguồn sự thật (Single Source of Truth) tập trung chặt chẽ trước khi phân nhánh.",
          en: "Strong centralized Single Source of Truth before downstream marts diverge.",
        },
      },
    ],
    chooseLeft: {
      vi: "Startup/Scale-up cần ra báo cáo nhanh từng mảng nghiệp vụ, kết hợp dbt + Medallion (Silver → Gold Star Schema).",
      en: "Fast-moving teams delivering iterative business value with dbt and Medallion Gold marts.",
    },
    chooseRight: {
      vi: "Tập đoàn tài chính/ngân hàng/y tế yêu cầu tích hợp hàng chục hệ thống nguồn với kiểm toán chặt chẽ.",
      en: "Regulated enterprises (banking, healthcare) integrating dozens of core systems under strict auditability.",
    },
    soundbite: {
      vi: "Thực tế hiện đại thường kết hợp cả hai: tầng Silver chuẩn hóa/tích hợp theo tinh thần Inmon (hoặc Data Vault), còn tầng Gold phục vụ BI theo Star Schema của Kimball.",
      en: "Modern stacks blend both: an integrated, normalized Silver layer (Inmon spirit) feeding Kimball Star Schema marts in Gold for BI.",
    },
    relatedHref: hrefOf({ name: "practice", area: "interview-reports" }),
    relatedLabel: { vi: "Xem Q&A Kimball vs Inmon", en: "Read Kimball vs Inmon Q&A" },
  },
  {
    id: "broadcast-vs-sort-merge-join",
    category: "compute",
    leftName: "Broadcast Hash Join",
    rightName: "Sort-Merge Join (Spark)",
    tagline: {
      vi: "Gửi bản sao bảng nhỏ tới mọi executor (0 shuffle) vs Shuffle & sắp xếp cả 2 bảng lớn",
      en: "Replicate small table to every executor (zero shuffle) vs Shuffle & sort both tables",
    },
    rows: [
      {
        criterion: { vi: "Chi phí mạng (Shuffle)", en: "Network shuffle" },
        left: {
          vi: "Không shuffle bảng lớn; chỉ gửi bảng nhỏ qua Driver tới từng Executor.",
          en: "Zero shuffle on the large table; broadcasts the small table once.",
        },
        right: {
          vi: "Shuffle cả hai bảng theo join key rồi sort từng partition trước khi merge.",
          en: "Shuffles both sides by join key and sorts every partition before merging.",
        },
      },
      {
        criterion: { vi: "Giới hạn RAM & Rủi ro", en: "Memory limits & Risk" },
        left: {
          vi: "Bắt buộc bảng nhỏ vừa RAM Driver + Executor (mặc định ~10 MB, an toàn <100–200 MB); quá lớn gây OOM Exit 137.",
          en: "Small table must fit in Driver + Executor memory; oversized tables trigger OOM (Exit 137).",
        },
        right: {
          vi: "Xử lý được hai bảng hàng TB nhờ spill ra đĩa; nhưng nhạy cảm với Data Skew.",
          en: "Scales to multi-TB joins via disk spill, but vulnerable to Data Skew.",
        },
      },
    ],
    chooseLeft: {
      vi: "Join bảng Fact lớn với bảng Dimension nhỏ (sản phẩm, cửa hàng, tỷ giá) vừa gọn trong RAM.",
      en: "Joining a huge Fact table with a small Dimension table that comfortably fits in memory.",
    },
    chooseRight: {
      vi: "Join hai bảng đều lớn (Orders ↔ Payments / Clicks), kết hợp AQE Skew Join để chia tải key nóng.",
      en: "Joining two large tables (Orders ↔ Payments), paired with AQE Skew Join for hot keys.",
    },
    soundbite: {
      vi: "Broadcast loại bỏ hoàn toàn shuffle nên nhanh gấp nhiều lần cho Fact–Dim nhỏ, nhưng ép broadcast bảng đang phình to là nguyên nhân hàng đầu gây Spark OOM.",
      en: "Broadcast eliminates shuffle for small dimensions, but forcing it on growing tables is the #1 cause of Spark OOM; default to AQE Sort-Merge Join for large-to-large joins.",
    },
    relatedHref: hrefOf({ name: "practice", area: "troubleshooting" }),
    relatedLabel: { vi: "Luyện xử lý Spark OOM", en: "Practice Spark OOM drill" },
  },
  {
    id: "scd-type-1-2-6",
    category: "modeling",
    leftName: "SCD Type 1 & Type 2",
    rightName: "SCD Type 6 (Hybrid)",
    tagline: {
      vi: "Ghi đè hiện tại (T1) / Lưu toàn bộ phiên bản (T2) vs Kết hợp cả lịch sử lẫn hiện tại (T6)",
      en: "Overwrite current (T1) / Full row history (T2) vs Hybrid history + current value (T6)",
    },
    rows: [
      {
        criterion: { vi: "Lưu lịch sử thay đổi", en: "Historical tracking" },
        left: {
          vi: "Type 1: không lưu lịch sử (ghi đè). Type 2: thêm dòng mới với `valid_from`, `valid_to`, `is_current`.",
          en: "Type 1 overwrites in place. Type 2 inserts a new version row with `valid_from`, `valid_to`, `is_current`.",
        },
        right: {
          vi: "Giữ dòng phiên bản như Type 2, đồng thời thêm cột `current_*` cập nhật kiểu Type 1 trên mọi dòng cũ.",
          en: "Keeps Type 2 version rows while updating a `current_*` column (Type 1) across all historical versions.",
        },
      },
      {
        criterion: { vi: "Kiểu báo cáo phục vụ", en: "Reporting capability" },
        left: {
          vi: "Type 2 cho biết chính xác trạng thái khách/sản phẩm tại thời điểm phát sinh đơn hàng (as-was).",
          en: "Type 2 answers 'as-was' questions accurately at transaction time.",
        },
        right: {
          vi: "Trả lời cả 'as-was' (theo lịch sử lúc mua) lẫn 'as-is' (theo phân khúc hiện tại) mà không cần self-join.",
          en: "Answers both 'as-was' and 'as-is' analytics in one query without self-joining.",
        },
      },
    ],
    chooseLeft: {
      vi: "Type 1 cho lỗi chính tả/email không cần lịch sử; Type 2 là chuẩn mặc định cho giá, hạng khách, địa chỉ giao hàng.",
      en: "Type 1 for typo corrections; Type 2 as the default for pricing, tiers, and customer attributes.",
    },
    chooseRight: {
      vi: "Ban lãnh đạo thường xuyên vừa xem doanh số theo vùng lúc bán (as-was) vừa gộp lại theo cơ cấu vùng mới (as-is).",
      en: "Leadership frequently slices historical facts by both historical and current territory/segment.",
    },
    soundbite: {
      vi: "Type 1 sửa lỗi không cần vết, Type 2 là xương sống bảo vệ số liệu lịch sử (as-was), còn Type 6 chỉ thêm cột current khi nghiệp vụ liên tục cần đối chiếu as-was vs as-is.",
      en: "Type 1 fixes typos, Type 2 preserves as-was historical truth, and Type 6 adds current attributes only when analysts routinely compare as-was vs as-is.",
    },
    relatedHref: hrefOf({
      name: "practice",
      area: "modeling",
      item: "scd-customer-segments-type6",
    }),
    relatedLabel: { vi: "Luyện bài SCD Type 6", en: "Practice SCD Type 6" },
  },
];
