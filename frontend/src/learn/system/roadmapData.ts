import { hrefOf } from "../router";

export type RoadmapText = { vi: string; en: string };

export interface RoadmapStage {
  id: string;
  no: string;
  shortLabel: RoadmapText;
  title: RoadmapText;
  summary: RoadmapText;
  iconPath: string;
}

export interface RoadmapContrast {
  title: RoadmapText;
  body: RoadmapText;
}

export interface RoadmapMilestone {
  id: string;
  stageId: string;
  /** Real node ID in /api/system (`area:<group>/<sub>` or `pattern:<group>/<sub>`). */
  nodeId: string;
  title: RoadmapText;
  minutes: number;
  skills: string[];
  /** Signature 2-column mental model box (`① / ②`) shown at the top of the inline lesson card. */
  contrast: [RoadmapContrast, RoadmapContrast];
  lab?: { label: RoadmapText; href: string };
}

/** 8 sequential stages inspired by roadmap.sh/data-engineer. */
export const DE_STAGES: RoadmapStage[] = [
  {
    id: "foundations",
    no: "01",
    shortLabel: { vi: "Nền tảng", en: "Foundations" },
    title: { vi: "Foundations", en: "Foundations" },
    summary: {
      vi: "SQL phân tích, Python xử lý dữ liệu, Linux CLI, Git và Docker.",
      en: "Analytical SQL, Python data handling, Linux CLI, Git, and Docker.",
    },
    iconPath: "M4 6h16M4 12h10M4 18h16",
  },
  {
    id: "modeling",
    no: "02",
    shortLabel: { vi: "Modeling", en: "Data Modeling" },
    title: { vi: "Data Modeling", en: "Data Modeling" },
    summary: {
      vi: "OLTP/OLAP, 3NF, Grain, Fact/Dimension, Star Schema và SCD Type 2.",
      en: "OLTP/OLAP, 3NF, grain, fact/dimension, star schema, and SCD Type 2.",
    },
    iconPath: "M4 4h7v7H4zM13 13h7v7h-7zM7.5 11v5.5H13",
  },
  {
    id: "storage",
    no: "03",
    shortLabel: { vi: "Lakehouse", en: "Storage" },
    title: { vi: "Storage & Lakehouse", en: "Storage & Lakehouse" },
    summary: {
      vi: "Parquet/ORC/Avro, partitioning, bucketing, Iceberg/Delta và tối ưu file nhỏ.",
      en: "Parquet/ORC/Avro, partitioning, bucketing, Iceberg/Delta, and compaction.",
    },
    iconPath: "M12 3 3 8l9 5 9-5-9-5zM3 12l9 5 9-5M3 16l9 5 9-5",
  },
  {
    id: "ingestion",
    no: "04",
    shortLabel: { vi: "Ingestion", en: "Ingestion" },
    title: { vi: "Ingestion & CDC", en: "Ingestion & CDC" },
    summary: {
      vi: "Full load, incremental watermark, log-based CDC (Debezium) và triggers.",
      en: "Full loads, watermark incremental extraction, log-based CDC, and triggers.",
    },
    iconPath: "M12 4v12m0 0-4-4m4 4 4-4M4 20h16",
  },
  {
    id: "batch",
    no: "05",
    shortLabel: { vi: "Batch & Spark", en: "Batch & Spark" },
    title: { vi: "Batch, Spark & Transform", en: "Batch, Spark & Transform" },
    summary: {
      vi: "Spark DAG, narrow vs wide shuffle, idempotent MERGE, dbt/Trino/DuckDB.",
      en: "Spark DAGs, narrow vs wide shuffle, idempotent MERGE, dbt, Trino, and DuckDB.",
    },
    iconPath: "M13 2 3 14h8l-1 8 10-12h-8l1-8z",
  },
  {
    id: "orchestration",
    no: "06",
    shortLabel: { vi: "Orchestration", en: "Orchestration" },
    title: { vi: "Orchestration & DataOps", en: "Orchestration & DataOps" },
    summary: {
      vi: "Airflow DAGs, fan-in/sensors, backfill an toàn, môi trường dev/prod và CI/CD.",
      en: "Airflow DAGs, fan-in/sensors, safe backfills, isolated envs, and Data CI/CD.",
    },
    iconPath:
      "M5 6h4v4H5zM15 6h4v4h-4zM10 15h4v4h-4zM9 8h6M17 10v3a2 2 0 0 1-2 2h-1M7 10v3a2 2 0 0 0 2 2h1",
  },
  {
    id: "streaming",
    no: "07",
    shortLabel: { vi: "Streaming", en: "Streaming" },
    title: { vi: "Streaming & Real-Time", en: "Streaming & Real-Time" },
    summary: {
      vi: "Batch vs streaming, Kafka offsets, deduplication, watermarks và DLQ.",
      en: "Batch vs streaming, Kafka offsets, dedup windows, watermarks, and DLQ.",
    },
    iconPath: "M3 12h4l3-7 4 14 3-7h4",
  },
  {
    id: "governance",
    no: "08",
    shortLabel: { vi: "Quality & BI", en: "Quality & BI" },
    title: { vi: "Quality, Governance & Serving", en: "Quality, Governance & Serving" },
    summary: {
      vi: "Write-Audit-Publish, observability, phân quyền/PII, semantic layer và capstone.",
      en: "Write-Audit-Publish, observability, access/PII, semantic layer, and capstone.",
    },
    iconPath: "M12 3 4 7v6c0 4.5 3.4 7.7 8 9 4.6-1.3 8-4.5 8-9V7l-8-4zm-3 9 2 2 4-4",
  },
];

/** 39 curated milestones mapped 1:1 to real bilingual SysNode readings in /api/system. */
export const DE_MILESTONES: RoadmapMilestone[] = [
  // Stage 01 · Foundations (5)
  {
    id: "sql-for-de",
    stageId: "foundations",
    nodeId: "area:foundations/sql-for-de",
    title: { vi: "SQL cho Data Engineer", en: "SQL for Data Engineers" },
    minutes: 15,
    skills: ["Window Functions", "CTEs", "EXPLAIN"],
    contrast: [
      {
        title: { vi: "GROUP BY gộp mất dòng", en: "GROUP BY collapses rows" },
        body: {
          vi: "Chỉ giữ lại 1 dòng trên mỗi nhóm khóa — phù hợp tổng hợp báo cáo, không giữ được chi tiết từng bản ghi.",
          en: "Outputs one row per group key; ideal for summaries when record-level detail is no longer needed.",
        },
      },
      {
        title: { vi: "Window giữ nguyên chi tiết", en: "Windows keep every row" },
        body: {
          vi: "Tính xếp hạng, dedup `ROW_NUMBER()`, tổng lũy kế ngay bên cạnh dòng gốc mà không làm mất dữ liệu.",
          en: "Compute rankings, `ROW_NUMBER()` dedup, and running totals while preserving row-level grain.",
        },
      },
    ],
    lab: {
      label: { vi: "Luyện 251 bài SQL", en: "Practice SQL problems" },
      href: hrefOf({ name: "practice", area: "interviews" }),
    },
  },
  {
    id: "python-for-de",
    stageId: "foundations",
    nodeId: "area:foundations/python-for-de",
    title: { vi: "Python cho Data Pipeline", en: "Python for Data Pipelines" },
    minutes: 12,
    skills: ["APIs", "Streaming I/O", "DataFrames"],
    contrast: [
      {
        title: { vi: "Đọc toàn bộ vào RAM", en: "Load everything in RAM" },
        body: {
          vi: "Dễ viết với file nhỏ nhưng nhanh chóng gây OOM khi dữ liệu tăng gấp 10× trên worker.",
          en: "Fast to prototype on small files, but quickly hits OOM when production volume grows 10×.",
        },
      },
      {
        title: { vi: "Xử lý theo lô / generator", en: "Chunked & generator I/O" },
        body: {
          vi: "Đọc từng trang API hoặc chunk Parquet để giữ bộ nhớ ổn định và retry an toàn.",
          en: "Stream API pages or Parquet row groups to keep memory bounded and retries predictable.",
        },
      },
    ],
    lab: {
      label: { vi: "Mở SQL Sandbox", en: "Open Sandbox" },
      href: hrefOf({ name: "sandbox" }),
    },
  },
  {
    id: "linux-bash",
    stageId: "foundations",
    nodeId: "area:foundations/linux-bash",
    title: { vi: "Linux CLI & Bash Scripting", en: "Linux CLI & Bash Scripting" },
    minutes: 10,
    skills: ["Pipes", "awk / sed", "Exit Codes"],
    contrast: [
      {
        title: { vi: "Script chạy im lặng khi lỗi", en: "Silent partial failures" },
        body: {
          vi: "Thiếu `set -euo pipefail` khiến pipeline tiếp tục chạy dù bước download đầu tiên đã fail.",
          en: "Without `set -euo pipefail`, downstream steps run on missing or truncated upstream files.",
        },
      },
      {
        title: { vi: "Fail-fast & exit code rõ ràng", en: "Fail-fast exit semantics" },
        body: {
          vi: "Dừng ngay khi lỗi và ghi stderr chuẩn để Airflow/cron phát hiện và alert chính xác.",
          en: "Stop immediately on error and emit clean exit codes so orchestrators retry reliably.",
        },
      },
    ],
  },
  {
    id: "git-workflow",
    stageId: "foundations",
    nodeId: "area:foundations/git-workflow",
    title: { vi: "Git & Schema Version Control", en: "Git & Schema Version Control" },
    minutes: 10,
    skills: ["Branching", "Code Review", "Migrations"],
    contrast: [
      {
        title: { vi: "Sửa trực tiếp trên prod", en: "Ad-hoc prod edits" },
        body: {
          vi: "Không có lịch sử, không review PR, không thể rollback khi một câu `ALTER` phá dashboard.",
          en: "No audit trail, no PR checks, and no clean rollback when a transformation breaks BI.",
        },
      },
      {
        title: { vi: "Mọi thay đổi đi qua PR", en: "Versioned PR workflow" },
        body: {
          vi: "Lưu SQL/dbt/DAG trên Git để chạy CI test, review logic metric và rollback trong vài giây.",
          en: "Track SQL, dbt, and DAG definitions in Git with automated checks and peer review.",
        },
      },
    ],
  },
  {
    id: "docker-basics",
    stageId: "foundations",
    nodeId: "area:foundations/docker-basics",
    title: { vi: "Docker & Môi trường tái lập", en: "Docker & Reproducible Builds" },
    minutes: 12,
    skills: ["Images", "Layers", "Volumes"],
    contrast: [
      {
        title: { vi: "Chạy được trên máy cá nhân", en: "Works on my machine" },
        body: {
          vi: "Lệch phiên bản Python, Java hay driver JDBC gây bug khó truy vết khi lên server.",
          en: "Mismatched Python, JDK, or driver versions cause subtle failures across environments.",
        },
      },
      {
        title: { vi: "Đóng gói image bất biến", en: "Immutable runtime images" },
        body: {
          vi: "Cùng một container image chạy giống hệt nhau ở local, CI, Airflow và Kubernetes.",
          en: "The same pinned container image behaves identically in local dev, CI, and production.",
        },
      },
    ],
  },

  // Stage 02 · Data Modeling (6)
  {
    id: "oltp-olap",
    stageId: "modeling",
    nodeId: "area:modeling/oltp-olap",
    title: { vi: "OLTP vs OLAP & Kiến trúc kho", en: "OLTP vs OLAP & Warehouses" },
    minutes: 12,
    skills: ["Row vs Column", "Warehouse", "Lakehouse"],
    contrast: [
      {
        title: { vi: "OLTP tối ưu ghi giao dịch", en: "OLTP optimizes point writes" },
        body: {
          vi: "Lưu theo dòng (row-store), cập nhật từng đơn lẻ trong vài mili-giây với index B-Tree.",
          en: "Row-oriented storage built for fast single-row inserts and updates with strict ACID locks.",
        },
      },
      {
        title: { vi: "OLAP tối ưu quét phân tích", en: "OLAP optimizes column scans" },
        body: {
          vi: "Lưu theo cột, nén cao, chỉ đọc đúng các cột cần thiết qua hàng trăm triệu dòng.",
          en: "Column-oriented storage compresses repeated values and skips unneeded columns during scans.",
        },
      },
    ],
  },
  {
    id: "normalization",
    stageId: "modeling",
    nodeId: "area:modeling/normalization",
    title: { vi: "Chuẩn hoá dữ liệu (1NF → 3NF)", en: "Normalization (1NF → 3NF)" },
    minutes: 12,
    skills: ["1NF / 2NF / 3NF", "Anomalies", "FKs"],
    contrast: [
      {
        title: { vi: "Bảng gộp lặp thông tin", en: "Redundant flat rows" },
        body: {
          vi: "Đổi email 1 khách hàng phải sửa hàng nghìn dòng đơn — dễ lệch dữ liệu (update anomaly).",
          en: "Updating one attribute forces edits across many rows, risking update anomalies.",
        },
      },
      {
        title: { vi: "3NF tách rõ thực thể", en: "3NF isolates entities" },
        body: {
          vi: "Mỗi thông tin nằm đúng 1 chỗ, đổi 1 dòng là đồng bộ, phù hợp tuyệt đối cho OLTP.",
          en: "Every non-key fact lives once, keeping transactional updates clean and consistent.",
        },
      },
    ],
  },
  {
    id: "grain",
    stageId: "modeling",
    nodeId: "area:modeling/grain",
    title: { vi: "Xác định Grain bảng Fact", en: "Declaring Fact Grain" },
    minutes: 14,
    skills: ["Atomic Grain", "Fan-out", "Double Counting"],
    contrast: [
      {
        title: { vi: "Trộn lẫn grain trong 1 bảng", en: "Mixed grain in one table" },
        body: {
          vi: "Lưu cả tổng đơn lẫn từng dòng hàng chung 1 bảng khiến `SUM(revenue)` bị nhân đôi âm thầm.",
          en: "Mixing order headers and line items causes silent fan-out and inflated `SUM()` totals.",
        },
      },
      {
        title: { vi: "Một bảng, một grain duy nhất", en: "One atomic grain per fact" },
        body: {
          vi: "Khai báo rõ '1 dòng = 1 sản phẩm trong 1 đơn' để mọi phép join & cộng đều chính xác.",
          en: "State explicitly what one row represents so every downstream join and roll-up stays exact.",
        },
      },
    ],
    lab: {
      label: { vi: "Mở Schema Canvas", en: "Open Modeling Canvas" },
      href: hrefOf({ name: "practice", area: "modeling", item: "ecommerce-star" }),
    },
  },
  {
    id: "fact-dimension",
    stageId: "modeling",
    nodeId: "area:modeling/fact-dimension",
    title: { vi: "Fact, Dimension & Surrogate Key", en: "Facts, Dimensions & Keys" },
    minutes: 14,
    skills: ["Measures", "Surrogate Keys", "Additivity"],
    contrast: [
      {
        title: { vi: "Fact chứa số đo & khóa ngoại", en: "Facts store measurements" },
        body: {
          vi: "Bảng hẹp, rất nhiều dòng, tập trung vào con số cộng dồn (`qty`, `revenue`) và FK tới Dim.",
          en: "Tall, narrow event tables holding numeric measures and foreign keys to surrounding dims.",
        },
      },
      {
        title: { vi: "Dimension chứa ngữ cảnh lọc", en: "Dimensions store context" },
        body: {
          vi: "Bảng rộng hơn nhưng ít dòng: ai, cái gì, ở đâu, khi nào — dùng để `GROUP BY` & `WHERE`.",
          en: "Wider descriptive tables answering who, what, where, and when for slicing and filtering.",
        },
      },
    ],
  },
  {
    id: "star-schema",
    stageId: "modeling",
    nodeId: "area:modeling/star-schema",
    title: { vi: "Star Schema vs Snowflake", en: "Star vs Snowflake Schema" },
    minutes: 15,
    skills: ["Star Schema", "Snowflake", "BI Joins"],
    contrast: [
      {
        title: { vi: "Star denormalize dimension", en: "Star denormalizes dims" },
        body: {
          vi: "1 bước join duy nhất từ Fact tới mỗi Dim — nhanh cho BI, dễ hiểu cho analyst.",
          en: "Single-hop joins from Fact to each flat Dimension; fast and intuitive for analytics.",
        },
      },
      {
        title: { vi: "Snowflake chuẩn hoá sâu hơn", en: "Snowflake normalizes dims" },
        body: {
          vi: "Giảm lặp thuộc tính phân cấp nhưng tăng số join ở mọi truy vấn dashboard.",
          en: "Saves modest dim storage at the cost of extra multi-hop joins on every BI query.",
        },
      },
    ],
    lab: {
      label: { vi: "Thực hành Star Schema", en: "Design Star Schema" },
      href: hrefOf({ name: "practice", area: "modeling", item: "ecommerce-star" }),
    },
  },
  {
    id: "scd",
    stageId: "modeling",
    nodeId: "area:modeling/scd",
    title: { vi: "Slowly Changing Dimensions (SCD)", en: "Slowly Changing Dimensions" },
    minutes: 15,
    skills: ["SCD Type 1", "SCD Type 2", "As-Of Joins"],
    contrast: [
      {
        title: { vi: "SCD Type 1 ghi đè hiện tại", en: "Type 1 overwrites history" },
        body: {
          vi: "Khách đổi thành phố thì báo cáo doanh thu năm ngoái tự động bị chuyển sang thành phố mới.",
          en: "Updating a customer's city silently rewrites historical revenue reports from past years.",
        },
      },
      {
        title: { vi: "SCD Type 2 lưu dòng phiên bản", en: "Type 2 versions every change" },
        body: {
          vi: "Dùng `valid_from`, `valid_to`, `is_current` để khóa đúng thuộc tính tại thời điểm phát sinh đơn.",
          en: "Track `valid_from`, `valid_to`, and `is_current` so old facts always match past context.",
        },
      },
    ],
  },

  // Stage 03 · Storage & Lakehouse (5)
  {
    id: "file-formats",
    stageId: "storage",
    nodeId: "area:batch/file-formats",
    title: { vi: "Định dạng file: Parquet, ORC, Avro", en: "Parquet, ORC & Avro Formats" },
    minutes: 14,
    skills: ["Parquet", "ORC", "Avro"],
    contrast: [
      {
        title: { vi: "Avro lưu theo dòng (row)", en: "Avro stores full rows" },
        body: {
          vi: "Rất mạnh khi ghi append nhanh hoặc truyền message qua Kafka kèm schema evolution.",
          en: "Ideal for append-heavy writes and Kafka event streams with compact binary row schemas.",
        },
      },
      {
        title: { vi: "Parquet/ORC lưu theo cột", en: "Parquet/ORC store columns" },
        body: {
          vi: "Đọc đúng 2/50 cột, nén dictionary/RLE và pushdown predicate bằng min/max statistics.",
          en: "Column pruning, high compression, and row-group min/max skipping for fast OLAP scans.",
        },
      },
    ],
  },
  {
    id: "horizontal-partitioner",
    stageId: "storage",
    nodeId: "pattern:storage/horizontal-partitioner",
    title: { vi: "Partitioning & Partition Pruning", en: "Partitioning & Pruning" },
    minutes: 12,
    skills: ["Partition Keys", "Pruning", "Cardinality"],
    contrast: [
      {
        title: { vi: "Cột quá ít/quá nhiều giá trị", en: "Over-partitioning trap" },
        body: {
          vi: "Partition theo `user_id` hoặc `minute` sinh ra hàng trăm nghìn thư mục file tí hon.",
          en: "Partitioning on high-cardinality IDs explodes file counts and kills metadata listing.",
        },
      },
      {
        title: { vi: "Partition theo cách lọc phổ biến", en: "Match query filter patterns" },
        body: {
          vi: "Chọn `event_date` (cardinality vừa phải) để bỏ qua 99% dữ liệu mà vẫn giữ file ~128–512 MB.",
          en: "Partition by coarse query predicates (e.g. `event_date`) to prune scans with healthy file sizes.",
        },
      },
    ],
  },
  {
    id: "bucket",
    stageId: "storage",
    nodeId: "pattern:storage/bucket",
    title: { vi: "Bucketing & Clustering Keys", en: "Bucketing & Clustering Keys" },
    minutes: 12,
    skills: ["Hash Bucketing", "Z-Order", "Join Pruning"],
    contrast: [
      {
        title: { vi: "Partitioning chia thư mục thô", en: "Coarse folder pruning" },
        body: {
          vi: "Chỉ hiệu quả cho cột ít giá trị rời rạc như ngày/tháng hoặc vùng địa lý.",
          en: "Best for low-cardinality discrete keys such as dates, regions, or tenants.",
        },
      },
      {
        title: { vi: "Clustering gom cụm khóa cao", en: "High-cardinality clustering" },
        body: {
          vi: "Sắp xếp/hash theo `customer_id`, `tenant_id` để tăng pruning và giảm shuffle khi join.",
          en: "Co-locate high-cardinality join/filter keys so engines skip blocks and avoid shuffles.",
        },
      },
    ],
  },
  {
    id: "manifest",
    stageId: "storage",
    nodeId: "pattern:storage/manifest",
    title: { vi: "Iceberg / Delta Manifests & ACID", en: "Open Table Formats & ACID" },
    minutes: 15,
    skills: ["Iceberg", "Delta Lake", "Time Travel"],
    contrast: [
      {
        title: { vi: "Data Lake chỉ là folder file", en: "Plain folder lakes lack ACID" },
        body: {
          vi: "Job ghi nửa chừng bị crash để lại dữ liệu rác; `LIST` trên S3 chậm khi có triệu file.",
          en: "Partial writes expose corrupt reads and cloud object `LIST` calls bottleneck metadata.",
        },
      },
      {
        title: { vi: "Manifest log tạo snapshot ACID", en: "Manifest logs give ACID" },
        body: {
          vi: "Commit nguyên tử bằng pointer metadata, hỗ trợ schema evolution, `MERGE` và time travel.",
          en: "Atomic snapshot swaps enable safe concurrent reads/writes, upserts, and time travel.",
        },
      },
    ],
  },
  {
    id: "storage-cost",
    stageId: "storage",
    nodeId: "area:platform/storage-cost",
    title: { vi: "Compaction, File nhỏ & Storage Cost", en: "Compaction & Storage FinOps" },
    minutes: 12,
    skills: ["Small Files", "Bin-pack", "Lifecycle Tiers"],
    contrast: [
      {
        title: { vi: "Streaming tạo file KB nhỏ lẻ", en: "Small-file explosion" },
        body: {
          vi: "Hàng chục nghìn file 80 KB khiến overhead mở file lớn hơn thời gian đọc dữ liệu thực.",
          en: "Tens of thousands of tiny Parquet files spend more time listing/opening than scanning.",
        },
      },
      {
        title: { vi: "Compaction & expire snapshots", en: "Scheduled compaction" },
        body: {
          vi: "Gộp file về ~256–512 MB định kỳ và dọn orphan files để tối ưu cả tốc độ lẫn chi phí S3.",
          en: "Bin-pack files to 256–512 MB and expire stale snapshots to cut scan time and cloud spend.",
        },
      },
    ],
    lab: {
      label: { vi: "Xử lý sự cố Small Files", en: "Small Files War-Room" },
      href: hrefOf({ name: "practice", area: "troubleshooting" }),
    },
  },

  // Stage 04 · Ingestion & CDC (4)
  {
    id: "full-loader",
    stageId: "ingestion",
    nodeId: "pattern:ingestion/full-loader",
    title: { vi: "Full Load vs Incremental", en: "Full Load vs Incremental" },
    minutes: 10,
    skills: ["Snapshots", "OLTP Impact", "Simple Recovery"],
    contrast: [
      {
        title: { vi: "Full Load đơn giản cho bảng nhỏ", en: "Full load fits small tables" },
        body: {
          vi: "Thay thế toàn bộ bảng dimension vài nghìn dòng mỗi ngày, tự bắt được cả delete cứng.",
          en: "Replaces small lookup/dim tables cleanly and captures hard deletes with zero state.",
        },
      },
      {
        title: { vi: "Vỡ tải trên bảng lớn trăm GB", en: "Breaks on large tables" },
        body: {
          vi: "Quét full bảng `orders` mỗi giờ vừa đè tải primary DB vừa đội chi phí mạng/compute.",
          en: "Full scans on multi-hundred-GB OLTP tables saturate source I/O and miss hourly SLAs.",
        },
      },
    ],
  },
  {
    id: "incremental-loader",
    stageId: "ingestion",
    nodeId: "pattern:ingestion/incremental-loader",
    title: { vi: "Incremental Watermark Loading", en: "Watermark Incremental Loads" },
    minutes: 12,
    skills: ["updated_at", "Lookback", "Checkpoints"],
    contrast: [
      {
        title: { vi: "Dùng `created_at` bỏ sót update", en: "`created_at` misses edits" },
        body: {
          vi: "Đơn đặt tuần trước hôm nay chuyển sang `refunded` sẽ không bao giờ được kéo lại.",
          en: "Rows created last week and updated today vanish permanently from warehouse totals.",
        },
      },
      {
        title: { vi: "Watermark `updated_at` + lookback", en: "`updated_at` + overlap window" },
        body: {
          vi: "Kèm khoảng gối đầu an toàn + `MERGE` theo khóa để tránh bỏ sót giao dịch commit trễ.",
          en: "Use a small overlap window plus idempotent `MERGE` to catch late-committing updates.",
        },
      },
    ],
  },
  {
    id: "change-data-capture",
    stageId: "ingestion",
    nodeId: "pattern:ingestion/change-data-capture",
    title: { vi: "Log-Based CDC (WAL / Debezium)", en: "Log-Based CDC (WAL)" },
    minutes: 15,
    skills: ["WAL / Binlog", "Debezium", "Hard Deletes"],
    contrast: [
      {
        title: { vi: "Polling truy vấn thẳng OLTP", en: "Polling queries source DB" },
        body: {
          vi: "Không bắt được hard delete và bỏ mất các lần đổi trạng thái trung gian giữa 2 lần chạy.",
          en: "Cannot detect hard deletes and drops intermediate status transitions between polls.",
        },
      },
      {
        title: { vi: "Đọc transaction log liên tục", en: "Tail database commit log" },
        body: {
          vi: "Bắt đủ insert/update/delete độ trễ thấp với ảnh hưởng gần như bằng 0 lên query OLTP.",
          en: "Captures every insert, update, and delete at low latency with minimal OLTP load.",
        },
      },
    ],
    lab: {
      label: { vi: "Thực chiến ShopFlow CDC", en: "ShopFlow E2E Scenario" },
      href: hrefOf({ name: "practice", area: "scenarios", item: "ecommerce-platform" }),
    },
  },
  {
    id: "readiness-marker",
    stageId: "ingestion",
    nodeId: "pattern:ingestion/readiness-marker",
    title: { vi: "Readiness Markers & Triggers", en: "Readiness Markers & Triggers" },
    minutes: 10,
    skills: ["_SUCCESS", "Sensors", "Event Triggers"],
    contrast: [
      {
        title: { vi: "Chạy mù theo giờ cố định", en: "Blind clock-based polling" },
        body: {
          vi: "Upstream trễ 20 phút khiến job downstream đọc dữ liệu thiếu và xuất báo cáo sai.",
          en: "When upstream slips by 20 minutes, blind cron schedules read partial partitions.",
        },
      },
      {
        title: { vi: "Chờ tín hiệu hoàn tất dữ liệu", en: "Gate on completion signal" },
        body: {
          vi: "File `_SUCCESS` hoặc dataset event đảm bảo dữ liệu đã sẵn sàng mới kích hoạt job sau.",
          en: "Emit a marker or dataset event only after atomic commit completes downstream triggers.",
        },
      },
    ],
  },

  // Stage 05 · Batch, Spark & Transformation (5)
  {
    id: "mapreduce-to-spark",
    stageId: "batch",
    nodeId: "area:batch/mapreduce-to-spark",
    title: { vi: "Kiến trúc thực thi Spark DAG", en: "Spark Execution & DAGs" },
    minutes: 14,
    skills: ["Driver", "Executors", "Lazy Eval"],
    contrast: [
      {
        title: { vi: "MapReduce ghi đĩa giữa mọi bước", en: "MapReduce spills to disk" },
        body: {
          vi: "Mỗi vòng map-reduce lại serialize/ghi HDFS nên pipeline nhiều bước chạy rất chậm.",
          en: "Each rigid Map-Reduce stage writes intermediates to disk, slowing multi-step jobs.",
        },
      },
      {
        title: { vi: "Spark tối ưu DAG trong bộ nhớ", en: "Spark optimizes whole DAG" },
        body: {
          vi: "Lazy evaluation gộp filter/projection vào chung một stage và thực thi trên RAM.",
          en: "Catalyst plans the entire lazy DAG, pipelining steps in memory across executors.",
        },
      },
    ],
  },
  {
    id: "shuffle-partition",
    stageId: "batch",
    nodeId: "area:batch/shuffle-partition",
    title: { vi: "Narrow vs Wide, Shuffle & Skew", en: "Narrow vs Wide & Skew" },
    minutes: 16,
    skills: ["Shuffle", "Broadcast Join", "Data Skew"],
    contrast: [
      {
        title: { vi: "Narrow steps không truyền mạng", en: "Narrow steps move no data" },
        body: {
          vi: "Mỗi partition con chỉ đọc từ 1 partition cha (`filter`, `map`, `select`) nên chạy cực nhanh.",
          en: "Each child partition depends on one parent partition; zero network transfer occurs.",
        },
      },
      {
        title: { vi: "Wide steps bắt buộc phải shuffle", en: "Wide steps need a shuffle" },
        body: {
          vi: "`groupBy`, `join`, `distinct` gom cùng key về 1 executor — điểm hay gây OOM & data skew.",
          en: "All rows with the same key must meet on one partition across the network.",
        },
      },
    ],
    lab: {
      label: { vi: "Debug Spark Skew & OOM", en: "Troubleshooting Drills" },
      href: hrefOf({ name: "practice", area: "troubleshooting" }),
    },
  },
  {
    id: "merger",
    stageId: "batch",
    nodeId: "pattern:idempotency/merger",
    title: { vi: "Idempotent Writes & MERGE", en: "Idempotent Writes & MERGE" },
    minutes: 14,
    skills: ["Overwrite", "MERGE INTO", "Safe Retries"],
    contrast: [
      {
        title: { vi: "Append mù gây trùng khi retry", en: "Blind append duplicates" },
        body: {
          vi: "Task fail rồi retry tự động ghi thêm bản sao khiến doanh thu vọt lên gấp đôi.",
          en: "Retrying a failed insert silently duplicates rows and inflates downstream metrics.",
        },
      },
      {
        title: { vi: "Chạy lại N lần kết quả y nguyên", en: "Re-runs stay exact" },
        body: {
          vi: "Dùng `INSERT OVERWRITE` theo partition ngày hoặc `MERGE` khóa tự nhiên/business key.",
          en: "Partition overwrite or keyed `MERGE` guarantees identical output on every retry.",
        },
      },
    ],
  },
  {
    id: "distributed-aggregator",
    stageId: "batch",
    nodeId: "pattern:data-value/distributed-aggregator",
    title: { vi: "Tổng hợp phân tán & Sessionize", en: "Distributed Aggregations" },
    minutes: 14,
    skills: ["Map-side Combine", "HyperLogLog", "Salting"],
    contrast: [
      {
        title: { vi: "Gửi toàn bộ dòng thô qua mạng", en: "Shuffle raw unreduced rows" },
        body: {
          vi: "Gây nghẽn băng thông và dồn bộ nhớ vào reducer khi key bị lệch nặng.",
          en: "Transfers billions of raw rows across executors before any reduction happens.",
        },
      },
      {
        title: { vi: "Partial aggregate cục bộ trước", en: "Combine locally first" },
        body: {
          vi: "Tính sum/count sơ bộ ngay tại mỗi partition (hoặc salting cho hot keys) rồi mới gom lại.",
          en: "Pre-aggregate per partition before shuffling (and salt hot keys when skew hits).",
        },
      },
    ],
  },
  {
    id: "trino-duckdb",
    stageId: "batch",
    nodeId: "area:batch/trino-duckdb",
    title: { vi: "SQL Engines: dbt, Trino & DuckDB", en: "dbt, Trino & DuckDB" },
    minutes: 13,
    skills: ["dbt Models", "MPP SQL", "In-Process"],
    contrast: [
      {
        title: { vi: "Dùng Spark cho mọi việc nhỏ", en: "Over-sizing tiny workloads" },
        body: {
          vi: "Khởi động cluster Spark tốn phút chỉ để biến đổi vài GB làm chậm feedback loop.",
          en: "Spinning up a JVM cluster for a 2 GB transform wastes startup latency and cost.",
        },
      },
      {
        title: { vi: "Chọn engine khớp quy mô dữ liệu", en: "Right-size the SQL engine" },
        body: {
          vi: "DuckDB cực nhanh cho single-node/dev, Trino cho federated MPP, Spark cho TB-scale ETL.",
          en: "DuckDB for fast single-node/local, Trino for ad-hoc MPP, Spark for heavy batch ETL.",
        },
      },
    ],
  },

  // Stage 06 · Orchestration & DataOps (5)
  {
    id: "local-sequencer",
    stageId: "orchestration",
    nodeId: "pattern:data-flow/local-sequencer",
    title: { vi: "Điều phối DAG trong Airflow", en: "Airflow DAG Sequencing" },
    minutes: 12,
    skills: ["DAGs", "Operators", "Idempotent Tasks"],
    contrast: [
      {
        title: { vi: "Cron script rời rạc khó theo dõi", en: "Brittle scattered crons" },
        body: {
          vi: "Không biết job nào phụ thuộc job nào, không có UI retry từng bước hay cảnh báo SLA.",
          en: "Hidden dependencies, manual recovery, and no visibility into partial DAG failures.",
        },
      },
      {
        title: { vi: "DAG khai báo rõ luồng phụ thuộc", en: "Explicit DAG dependency graph" },
        body: {
          vi: "Mô hình hóa task nhỏ, đơn nhiệm, retry được và chạy độc lập theo `logical_date`.",
          en: "Compose atomic, retryable tasks parameterized strictly by `logical_date`.",
        },
      },
    ],
  },
  {
    id: "aligned-fan-in",
    stageId: "orchestration",
    nodeId: "pattern:data-flow/aligned-fan-in",
    title: { vi: "Fan-in, Parallel Split & Sensors", en: "Fan-In & Sensor Gates" },
    minutes: 12,
    skills: ["Parallelism", "Deferrable", "Fan-In"],
    contrast: [
      {
        title: { vi: "Chạy tuần tự mọi nhánh nguồn", en: "Serializing independent loads" },
        body: {
          vi: "Tốn gấp 3× tổng thời gian dù 3 nguồn CRM, Orders, Payments không hề phụ thuộc nhau.",
          en: "Running unrelated upstream extracts one by one wastes SLA headroom.",
        },
      },
      {
        title: { vi: "Song song + đồng bộ tại fan-in", en: "Parallelize then join cleanly" },
        body: {
          vi: "Chạy song song các extract độc lập, dùng deferrable sensor chờ đủ rồi mới build mart.",
          en: "Extract in parallel and block downstream marts on a clean fan-in gate.",
        },
      },
    ],
  },
  {
    id: "single-runner",
    stageId: "orchestration",
    nodeId: "pattern:data-flow/single-runner",
    title: { vi: "Concurrency Locks & Backfills", en: "Concurrency & Backfills" },
    minutes: 12,
    skills: ["max_active_runs", "Backfill", "Catchup"],
    contrast: [
      {
        title: { vi: "Hai lần chạy ghi đè cùng bảng", en: "Overlapping writes collide" },
        body: {
          vi: "Job backfill chạy song song với lịch hàng giờ gây race condition hoặc deadlock.",
          en: "Unbounded backfills clash with live hourly runs, corrupting watermarks and tables.",
        },
      },
      {
        title: { vi: "Khoá single-runner & dùng param", en: "Guard runs & pass dates" },
        body: {
          vi: "Giới hạn `max_active_runs=1` cho job có state và tuyệt đối không dùng `NOW()` trong SQL.",
          en: "Serialize stateful tasks and parameterize date windows so backfills stay deterministic.",
        },
      },
    ],
  },
  {
    id: "environments",
    stageId: "orchestration",
    nodeId: "area:platform/environments",
    title: { vi: "Tách môi trường Dev / Staging / Prod", en: "Dev, Staging & Prod Envs" },
    minutes: 10,
    skills: ["Zero-copy Clone", "Schemas", "Isolation"],
    contrast: [
      {
        title: { vi: "Test code mới ngay trên prod", en: "Testing directly on prod" },
        body: {
          vi: "Một lệnh `DROP` hay bug filter sai phá hỏng dữ liệu báo cáo thật của cả công ty.",
          en: "One broken transform immediately pollutes executive dashboards and downstream teams.",
        },
      },
      {
        title: { vi: "Cô lập namespace & dữ liệu mẫu", en: "Isolated PR schemas" },
        body: {
          vi: "Dùng schema riêng theo PR hoặc zero-copy clone Iceberg/Snowflake để test an toàn.",
          en: "Use per-PR target schemas or zero-copy clones to validate changes safely.",
        },
      },
    ],
  },
  {
    id: "ci-cd-data",
    stageId: "orchestration",
    nodeId: "area:platform/ci-cd-data",
    title: { vi: "Data CI/CD, IaC & Compute FinOps", en: "Data CI/CD, IaC & FinOps" },
    minutes: 12,
    skills: ["CI Tests", "Terraform", "FinOps"],
    contrast: [
      {
        title: { vi: "Cấu hình thủ công & lãng phí", en: "Manual infra & idle spend" },
        body: {
          vi: "Cluster luôn bật 24/7, quyền IAM cấp tay khó kiểm soát và tốn gấp đôi ngân sách cloud.",
          en: "Always-on warehouses and manual IAM clicks drift silently and bloat cloud bills.",
        },
      },
      {
        title: { vi: "Tự động kiểm thử & auto-suspend", en: "Automated checks & IaC" },
        body: {
          vi: "CI chạy lint + dbt build + unit test; Terraform quản lý bucket/IAM và auto-scale cluster.",
          en: "Gate merges with CI tests, provision infra via Terraform, and enforce compute caps.",
        },
      },
    ],
  },

  // Stage 07 · Streaming & Real-Time (4)
  {
    id: "batch-vs-streaming",
    stageId: "streaming",
    nodeId: "area:batch/batch-vs-streaming",
    title: { vi: "Batch vs Micro-Batch vs Streaming", en: "Batch vs Streaming" },
    minutes: 14,
    skills: ["Latency SLA", "Cost", "Complexity"],
    contrast: [
      {
        title: { vi: "Batch rẻ hơn & dễ sửa lỗi hơn", en: "Batch is simpler & cheaper" },
        body: {
          vi: "Rất phù hợp khi dashboard chỉ cần cập nhật mỗi giờ/ngày — backfill lịch sử dễ dàng.",
          en: "Lower operational cost and trivial historical reprocessing when hourly SLA suffices.",
        },
      },
      {
        title: { vi: "Streaming cho phản hồi giây/phút", en: "Streaming cuts latency" },
        body: {
          vi: "Bắt buộc cho chặn gian lận, cảnh báo tồn kho hay ETA tài xế — nhưng quản lý state khó hơn.",
          en: "Required for fraud blocking, alerts, and live dispatch, with higher stateful complexity.",
        },
      },
    ],
    lab: {
      label: { vi: "Thực chiến VeloRide", en: "VeloRide E2E Scenario" },
      href: hrefOf({ name: "practice", area: "scenarios", item: "ride-hailing" }),
    },
  },
  {
    id: "windowed-deduplicator",
    stageId: "streaming",
    nodeId: "pattern:error-management/windowed-deduplicator",
    title: { vi: "Kafka Offsets & Deduplication", en: "Kafka & Windowed Dedup" },
    minutes: 14,
    skills: ["Offsets", "At-least-once", "Dedup State"],
    contrast: [
      {
        title: { vi: "At-least-once luôn có event trùng", en: "At-least-once sends dupes" },
        body: {
          vi: "Producer retry hoặc consumer rebalance khiến cùng một `event_id` được xử lý 2 lần.",
          en: "Network retries and rebalances routinely deliver the same `event_id` more than once.",
        },
      },
      {
        title: { vi: "Giữ state dedup có TTL theo cửa sổ", en: "Bounded dedup window" },
        body: {
          vi: "Lưu tập `event_id` trong cửa sổ thời gian giới hạn để vừa khử trùng vừa không tràn RAM.",
          en: "Track seen keys inside a TTL-bounded window to drop duplicates without unbounded state.",
        },
      },
    ],
    lab: {
      label: { vi: "Thực chiến PulseWeb", en: "PulseWeb E2E Scenario" },
      href: hrefOf({ name: "practice", area: "scenarios", item: "clickstream-analytics" }),
    },
  },
  {
    id: "late-data-detector",
    stageId: "streaming",
    nodeId: "pattern:error-management/late-data-detector",
    title: { vi: "Event-Time Watermarks & Late Data", en: "Watermarks & Late Data" },
    minutes: 15,
    skills: ["Event Time", "Watermarks", "Allowed Lateness"],
    contrast: [
      {
        title: { vi: "Processing time sai lệch thực tế", en: "Processing time skews truth" },
        body: {
          vi: "Thiết bị di động mất mạng gửi sự kiện trễ 10 phút bị tính nhầm sang cửa sổ giờ tiếp theo.",
          en: "Delayed mobile events get bucketed into the wrong window when using arrival time.",
        },
      },
      {
        title: { vi: "Event time + watermark kiểm soát", en: "Event time + watermark" },
        body: {
          vi: "Chờ trong ngưỡng trễ cho phép; sự kiện quá muộn tách sang nhánh side-output để xử lý bù.",
          en: "Bound window state with a watermark and route truly late events to a side output.",
        },
      },
    ],
  },
  {
    id: "dead-letter",
    stageId: "streaming",
    nodeId: "pattern:error-management/dead-letter",
    title: { vi: "Dead-Letter Queue & Checkpointing", en: "DLQ & Failure Recovery" },
    minutes: 12,
    skills: ["Poison Pills", "DLQ", "Replay"],
    contrast: [
      {
        title: { vi: "Một record lỗi làm treo cả stream", en: "One bad row halts all" },
        body: {
          vi: "JSON vỡ định dạng gây crash loop liên tục, consumer lag tăng vọt không dừng.",
          en: "A single malformed payload triggers infinite retries and stalls the whole partition.",
        },
      },
      {
        title: { vi: "Tách sang DLQ kèm lý do lỗi", en: "Quarantine to DLQ & replay" },
        body: {
          vi: "Ghi payload lỗi + stacktrace vào topic/bảng riêng để pipeline chính tiếp tục thông suốt.",
          en: "Route bad records with error context to a DLQ, alert engineers, and replay after fixing.",
        },
      },
    ],
  },

  // Stage 08 · Quality, Governance & Serving (5)
  {
    id: "audit-write-audit-publish",
    stageId: "governance",
    nodeId: "pattern:data-quality/audit-write-audit-publish",
    title: { vi: "Write-Audit-Publish & Contracts", en: "Write-Audit-Publish (WAP)" },
    minutes: 14,
    skills: ["WAP", "Schema Contracts", "dbt Tests"],
    contrast: [
      {
        title: { vi: "Publish xong mới chạy kiểm tra", en: "Alert after BI reads bad data" },
        body: {
          vi: "Giám đốc đã mở dashboard thấy doanh thu = 0 trước khi kênh Slack báo lỗi chất lượng.",
          en: "Stakeholders already see broken numbers before post-load quality tests alert you.",
        },
      },
      {
        title: { vi: "Audit trên branch/staging trước", en: "Gate publish behind checks" },
        body: {
          vi: "Ghi vào staging, kiểm tra null/unique/volume/freshness pass mới swap nguyên tử lên prod.",
          en: "Write to a staging branch, pass automated gates, then atomically publish to production.",
        },
      },
    ],
  },
  {
    id: "skew-detector",
    stageId: "governance",
    nodeId: "pattern:observability/skew-detector",
    title: { vi: "Observability: Freshness, Lag & Skew", en: "Data Observability" },
    minutes: 12,
    skills: ["SLA", "Lag Alerts", "Volume Drift"],
    contrast: [
      {
        title: { vi: "Chỉ theo dõi job xanh hay đỏ", en: "Job status alone hides bugs" },
        body: {
          vi: "Pipeline báo Success nhưng hôm nay nguồn API đổi schema nên đẩy 0 dòng suốt 3 ngày.",
          en: "Tasks report green while silent schema drift feeds zero rows into key metrics.",
        },
      },
      {
        title: { vi: "Đo freshness, volume & distribution", en: "Monitor data signals" },
        body: {
          vi: "Cảnh báo sớm khi độ trễ SLA, Kafka lag, số dòng hoặc tỷ lệ null lệch khỏi baseline.",
          en: "Alert proactively on freshness slips, consumer lag, row-count drops, and skew.",
        },
      },
    ],
  },
  {
    id: "fine-grained-accessor",
    stageId: "governance",
    nodeId: "pattern:security/fine-grained-accessor",
    title: { vi: "Governance, Catalog & Bảo mật PII", en: "Governance, Lineage & PII" },
    minutes: 12,
    skills: ["RBAC", "Column Masking", "Lineage"],
    contrast: [
      {
        title: { vi: "Cấp full quyền đọc mọi bảng raw", en: "Blanket read permissions" },
        body: {
          vi: "Mọi analyst đều xem được email/CCCD gốc, khó đáp ứng GDPR và xóa dữ liệu người dùng.",
          en: "Wide access exposes raw PII everywhere and makes GDPR erasure audits painful.",
        },
      },
      {
        title: { vi: "Phân quyền dòng/cột & masking", en: "Fine-grained access & tags" },
        body: {
          vi: "Áp tag PII trên catalog, mask cột nhạy cảm theo role và theo dõi lineage end-to-end.",
          en: "Classify PII in the catalog, enforce row/column policies, and trace full lineage.",
        },
      },
    ],
  },
  {
    id: "semantic-layer",
    stageId: "governance",
    nodeId: "area:serving/semantic-layer",
    title: { vi: "Semantic Layer, BI & Reverse ETL", en: "Semantic Layer & Serving" },
    minutes: 12,
    skills: ["Metric Layer", "BI", "Reverse ETL"],
    contrast: [
      {
        title: { vi: "Mỗi dashboard tự định nghĩa metric", en: "Duplicated BI metric logic" },
        body: {
          vi: "Finance tính doanh thu khác Growth vì mỗi nơi lọc đơn hoàn tiền một kiểu.",
          en: "Teams report conflicting revenue numbers because filter logic lives inside BI charts.",
        },
      },
      {
        title: { vi: "Định nghĩa metric tại 1 nơi duy nhất", en: "Single metric definition" },
        body: {
          vi: "Semantic layer phục vụ thống nhất cho BI, notebook lẫn Reverse ETL đẩy về CRM.",
          en: "Centralize KPI definitions once so BI, ad-hoc SQL, and Reverse ETL always agree.",
        },
      },
    ],
  },
  {
    id: "order-pipeline",
    stageId: "governance",
    nodeId: "area:cases/order-pipeline",
    title: { vi: "Capstone: Kiến trúc Pipeline trọn gói", en: "Capstone: End-to-End Pipeline" },
    minutes: 18,
    skills: ["Architecture", "Trade-offs", "Interview"],
    contrast: [
      {
        title: { vi: "Liệt kê tên tool rời rạc", en: "Name-dropping isolated tools" },
        body: {
          vi: "Nói 'dùng Kafka + Spark + Iceberg' nhưng không giải thích được SLA, grain hay failure mode.",
          en: "Listing tools without tying them to SLAs, grain, idempotency, or recovery fails review.",
        },
      },
      {
        title: { vi: "Thiết kế xuyên suốt theo ràng buộc", en: "Constraint-driven architecture" },
        body: {
          vi: "Gắn kết Ingestion → Storage → Modeling → Quality → Serving kèm trade-off rõ ràng.",
          en: "Connect every layer from ingestion to serving with clear trade-offs and failure handling.",
        },
      },
    ],
    lab: {
      label: { vi: "Mở 3 End-to-End Scenarios", en: "Open Full-Loop Scenarios" },
      href: hrefOf({ name: "practice", area: "scenarios" }),
    },
  },
];

/** Deep-link URL for a milestone's full reading or question list. */
export function milestoneDeepHref(nodeId: string, questionsOnly = false): string {
  const colon = nodeId.indexOf(":");
  const prefix = colon >= 0 ? nodeId.slice(0, colon) : "pattern";
  const rest = colon >= 0 ? nodeId.slice(colon + 1) : nodeId;
  const slash = rest.indexOf("/");
  const item = slash >= 0 ? rest.slice(0, slash) : rest;
  const sub = slash >= 0 ? rest.slice(slash + 1) : undefined;
  const section = prefix === "area" ? "roadmap" : "pattern";
  return hrefOf({
    name: "system",
    section,
    item,
    ...(sub ? { sub } : {}),
    ...(questionsOnly ? { tab: "questions" } : {}),
  });
}
