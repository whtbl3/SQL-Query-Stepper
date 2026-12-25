import { hrefOf } from "../router";

export type RoadmapText = { vi: string; en: string };

export interface RoadmapFlowStep {
  label: string;
  sub: string;
  accent?: boolean;
}

export interface RoadmapTopic {
  id: string;
  stageId: string;
  title: RoadmapText;
  tools: string[];
}

export interface RoadmapStage {
  id: string;
  no: string;
  shortLabel: RoadmapText;
  title: RoadmapText;
  duration: RoadmapText;
  takeawayTitle: RoadmapText;
  summary: RoadmapText;
  hudCaption: RoadmapText;
  iconPath: string;
  flow: [RoadmapFlowStep, RoadmapFlowStep, RoadmapFlowStep, RoadmapFlowStep];
  lab?: { label: RoadmapText; href: string };
}

/** 10 sequential Data Engineer milestones following https://roadmap.sh/data-engineer.
 *  Structure, flow schematics, and concise summaries come first; deep articles follow later. */
export const DE_STAGES: RoadmapStage[] = [
  {
    id: "foundations",
    no: "01",
    shortLabel: { vi: "Nền tảng", en: "Foundations" },
    title: { vi: "Introduction & SWE Basics", en: "Introduction & SWE Basics" },
    duration: { vi: "2 tuần", en: "2 wks" },
    takeawayTitle: {
      vi: "Dữ liệu đi qua 5 chặng vòng đời cố định",
      en: "Every pipeline follows a 5-stage lifecycle",
    },
    summary: {
      vi: "Hiểu rõ vai trò Data Engineer từ lúc dữ liệu sinh ra đến khi phục vụ báo cáo, kèm nền tảng Linux CLI, Git và mạng HTTP/REST để vận hành pipeline đáng tin cậy.",
      en: "Ground yourself in the Data Engineering lifecycle from generation to serving, plus Linux CLI, Git workflows, and HTTP/REST fundamentals.",
    },
    hudCaption: {
      vi: "Vòng đời DE, Linux CLI, Git và kiến thức mạng nền tảng trước khi viết pipeline.",
      en: "DE lifecycle, Linux CLI, Git, and networking basics before writing pipelines.",
    },
    iconPath: "M4 6h16M4 12h10M4 18h16",
    flow: [
      { label: "Generate", sub: "Apps & DBs" },
      { label: "Ingest", sub: "CLI / APIs", accent: true },
      { label: "Transform", sub: "Git + Scripts" },
      { label: "Serve", sub: "BI & ML" },
    ],
  },
  {
    id: "programming",
    no: "02",
    shortLabel: { vi: "SQL & Python", en: "SQL & Python" },
    title: { vi: "Programming: SQL & Python", en: "Programming: SQL & Python" },
    duration: { vi: "4 tuần", en: "4 wks" },
    takeawayTitle: {
      vi: "SQL định hình tập dữ liệu, Python điều phối I/O",
      en: "SQL shapes sets; Python orchestrates I/O",
    },
    summary: {
      vi: "Thành thạo SQL phân tích (CTEs, Window Functions, EXPLAIN) song song với Python typing, Pandas/Polars và gọi REST API để lấy dữ liệu sạch.",
      en: "Master analytical SQL (CTEs, window functions, query plans) alongside typed Python, Pandas/Polars DataFrames, and resilient API clients.",
    },
    hudCaption: {
      vi: "Hai ngôn ngữ cốt lõi của DE: SQL phân tích sâu và Python xử lý dữ liệu.",
      en: "The two daily DE languages: analytical SQL and data-focused Python.",
    },
    iconPath: "M8 7 3 12l5 5M16 7l5 5-5 5M13 5l-2 14",
    flow: [
      { label: "SQL", sub: "CTEs / Windows", accent: true },
      { label: "EXPLAIN", sub: "Index & Cost" },
      { label: "Python", sub: "Pandas / Polars" },
      { label: "API I/O", sub: "JSON / Retry" },
    ],
    lab: {
      label: { vi: "Luyện 251 bài SQL & PySpark", en: "Practice 251 SQL & PySpark" },
      href: hrefOf({ name: "practice", area: "interviews" }),
    },
  },
  {
    id: "databases",
    no: "03",
    shortLabel: { vi: "Databases", en: "Databases" },
    title: { vi: "Databases: RDBMS & NoSQL", en: "Databases: RDBMS & NoSQL" },
    duration: { vi: "2 tuần", en: "2 wks" },
    takeawayTitle: {
      vi: "Chọn mô hình lưu trữ theo kiểu truy cập",
      en: "Pick storage engines by access pattern",
    },
    summary: {
      vi: "Hiểu ACID, isolation levels và cấu trúc bên trong của PostgreSQL/MySQL, đồng thời biết khi nào hệ thống nguồn dùng Redis, MongoDB hay Cassandra.",
      en: "Understand ACID, isolation levels, and PostgreSQL/MySQL internals, plus when source systems choose Redis, MongoDB, or Cassandra.",
    },
    hudCaption: {
      vi: "Đọc hiểu cơ sở dữ liệu nguồn (RDBMS & NoSQL) để extract không gây sập prod.",
      en: "Understand OLTP RDBMS and NoSQL internals before extracting from them.",
    },
    iconPath:
      "M12 3c4.4 0 8 1.3 8 3s-3.6 3-8 3-8-1.3-8-3 3.6-3 8-3zM4 6v6c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6",
    flow: [
      { label: "ACID", sub: "WAL & Locks" },
      { label: "RDBMS", sub: "Postgres / MySQL", accent: true },
      { label: "Key-Value", sub: "Redis Cache" },
      { label: "NoSQL", sub: "Mongo / Cassandra" },
    ],
  },
  {
    id: "warehousing",
    no: "04",
    shortLabel: { vi: "Modeling", en: "Data Modeling" },
    title: { vi: "Data Modeling & Warehousing", en: "Data Modeling & Warehousing" },
    duration: { vi: "3 tuần", en: "3 wks" },
    takeawayTitle: {
      vi: "Chốt Grain trước khi vẽ Fact & Dimension",
      en: "Declare the grain before any Fact or Dim",
    },
    summary: {
      vi: "Phân biệt OLTP với OLAP, đi từ 3NF chuẩn hóa sang mô hình Kimball Star/Snowflake Schema, thiết kế Fact/Dim chuẩn và giữ lịch sử bằng SCD Type 2.",
      en: "Separate OLTP from OLAP, move from 3NF to Kimball Star/Snowflake schemas, define exact grain, and preserve history with SCD Type 2.",
    },
    hudCaption: {
      vi: "OLTP vs OLAP, chuẩn hóa 3NF, Kimball Star Schema và SCD giữ lịch sử.",
      en: "OLTP vs OLAP, 3NF, Kimball Star Schema, and SCD history tracking.",
    },
    iconPath: "M4 4h7v7H4zM13 13h7v7h-7zM7.5 11v5.5H13",
    flow: [
      { label: "3NF OLTP", sub: "Source Tables" },
      { label: "Grain", sub: "1 Row = ?" },
      { label: "Star Schema", sub: "Fact + Dims", accent: true },
      { label: "SCD Type 2", sub: "History Ranges" },
    ],
    lab: {
      label: { vi: "Mở Data Modeling Canvas", en: "Open Modeling Canvas" },
      href: hrefOf({ name: "practice", area: "modeling" }),
    },
  },
  {
    id: "ingestion-elt",
    no: "05",
    shortLabel: { vi: "Ingestion", en: "ETL & ELT" },
    title: { vi: "Ingestion, ETL / ELT & dbt", en: "Ingestion, ETL / ELT & dbt" },
    duration: { vi: "3 tuần", en: "3 wks" },
    takeawayTitle: {
      vi: "Mọi pipeline nạp phải chạy lại an toàn (idempotent)",
      en: "Every load must be safe to replay",
    },
    summary: {
      vi: "Thiết kế luồng lấy dữ liệu full/incremental watermark, log-based CDC (Debezium), kết nối API/Airbyte rồi biến đổi theo tầng bằng dbt và MERGE chống trùng.",
      en: "Design full vs watermark incremental loads, log-based CDC (Debezium), Airbyte connectors, dbt models, and idempotent MERGE backfills.",
    },
    hudCaption: {
      vi: "Từ watermark, CDC Debezium đến ELT với dbt và backfill idempotent.",
      en: "Incremental watermarks, Debezium CDC, dbt ELT, and idempotent backfills.",
    },
    iconPath: "M12 4v12m0 0-4-4m4 4 4-4M4 20h16",
    flow: [
      { label: "CDC / API", sub: "Debezium / Airbyte" },
      { label: "Raw Load", sub: "Watermark", accent: true },
      { label: "dbt", sub: "Staging → Marts" },
      { label: "MERGE", sub: "Idempotent" },
    ],
  },
  {
    id: "lakehouse",
    no: "06",
    shortLabel: { vi: "Lakehouse", en: "Lakehouse" },
    title: { vi: "Data Lakehouse & Open Formats", en: "Data Lakehouse & Open Formats" },
    duration: { vi: "3 tuần", en: "3 wks" },
    takeawayTitle: {
      vi: "Định dạng cột + metadata ACID = Lakehouse",
      en: "Columnar files + ACID metadata = Lakehouse",
    },
    summary: {
      vi: "Lưu trữ trên S3/GCS bằng Parquet/Avro/ORC, bổ sung giao dịch ACID, time-travel và compaction qua Apache Iceberg/Delta Lake, đối chiếu với Snowflake/BigQuery.",
      en: "Store columnar Parquet/ORC/Avro on S3/GCS, add ACID snapshots and compaction via Iceberg/Delta Lake, and compare with Snowflake/BigQuery.",
    },
    hudCaption: {
      vi: "Object storage, Parquet/ORC, Iceberg/Delta Lake và cloud warehouses.",
      en: "Object storage, Parquet/ORC, Iceberg/Delta Lake, and cloud warehouses.",
    },
    iconPath: "M12 3 3 8l9 5 9-5-9-5zM3 12l9 5 9-5M3 16l9 5 9-5",
    flow: [
      { label: "Object Store", sub: "S3 / GCS" },
      { label: "Parquet", sub: "Columnar" },
      { label: "Iceberg", sub: "ACID Table", accent: true },
      { label: "Warehouse", sub: "Snowflake / BQ" },
    ],
  },
  {
    id: "spark-batch",
    no: "07",
    shortLabel: { vi: "Spark", en: "Big Data & Spark" },
    title: { vi: "Big Data & Apache Spark", en: "Big Data & Apache Spark" },
    duration: { vi: "3 tuần", en: "3 wks" },
    takeawayTitle: {
      vi: "Hiệu năng Spark nằm ở shuffle và phân bố khóa",
      en: "Spark cost is dominated by shuffles and skew",
    },
    summary: {
      vi: "Nắm cách dữ liệu chia partition phân tán, cơ chế Driver/Executor, Catalyst DAG, narrow vs wide shuffle, AQE và xử lý data skew, spill, OOM thực tế.",
      en: "Learn distributed partitioning, Driver/Executor execution, Catalyst DAGs, narrow vs wide shuffles, AQE, and skew/spill/OOM debugging.",
    },
    hudCaption: {
      vi: "Kiến trúc Apache Spark, DAG shuffle, AQE và gỡ lỗi skew / OOM.",
      en: "Spark architecture, DAG shuffles, AQE, and skew/OOM debugging.",
    },
    iconPath: "M13 2 3 14h8l-1 8 10-12h-8l1-8z",
    flow: [
      { label: "Driver", sub: "Catalyst Plan" },
      { label: "Narrow", sub: "No Shuffle" },
      { label: "Wide", sub: "Shuffle / AQE", accent: true },
      { label: "Executors", sub: "Skew / Spill" },
    ],
    lab: {
      label: { vi: "Thực hành Troubleshooting", en: "Open Incident Drills" },
      href: hrefOf({ name: "practice", area: "troubleshooting" }),
    },
  },
  {
    id: "streaming",
    no: "08",
    shortLabel: { vi: "Streaming", en: "Streaming" },
    title: { vi: "Stream Processing & Real-Time", en: "Stream Processing & Real-Time" },
    duration: { vi: "3 tuần", en: "3 wks" },
    takeawayTitle: {
      vi: "Event-time và watermark quyết định độ đúng",
      en: "Event time and watermarks define correctness",
    },
    summary: {
      vi: "Xây dựng luồng thời gian thực qua Kafka topics/partitions/offsets, consumer groups, bảo đảm giao nhận at-least-once/exactly-once, Flink/Spark Streaming và DLQ.",
      en: "Build real-time pipelines with Kafka partitions/offsets, consumer groups, delivery semantics, Flink/Spark stateful windows, and DLQs.",
    },
    hudCaption: {
      vi: "Kafka offsets, consumer groups, Flink/Spark Streaming và DLQ.",
      en: "Kafka offsets, consumer groups, Flink/Spark Streaming, and DLQs.",
    },
    iconPath: "M3 12h4l3-7 4 14 3-7h4",
    flow: [
      { label: "Producers", sub: "Events" },
      { label: "Kafka", sub: "Partitions / Log", accent: true },
      { label: "Flink / Spark", sub: "Watermarks" },
      { label: "Sink / DLQ", sub: "At-Least-Once" },
    ],
  },
  {
    id: "orchestration-cloud",
    no: "09",
    shortLabel: { vi: "Airflow & Cloud", en: "Orchestration" },
    title: { vi: "Orchestration, Containers & Cloud", en: "Orchestration, Containers & Cloud" },
    duration: { vi: "3 tuần", en: "3 wks" },
    takeawayTitle: {
      vi: "Hạ tầng khai báo giúp môi trường lặp lại 100%",
      en: "Declarative infra keeps runs reproducible",
    },
    summary: {
      vi: "Lập lịch DAG bằng Airflow/Dagster, đóng gói pipeline với Docker/Kubernetes, quản trị hạ tầng bằng Terraform + CI/CD và triển khai trên AWS hoặc GCP.",
      en: "Schedule DAGs with Airflow/Dagster, package jobs in Docker/Kubernetes, automate infra with Terraform/CI-CD, and deploy on AWS or GCP.",
    },
    hudCaption: {
      vi: "Airflow/Dagster DAGs, Docker/K8s, Terraform CI/CD và Cloud AWS/GCP.",
      en: "Airflow/Dagster DAGs, Docker/K8s, Terraform CI/CD, and AWS/GCP.",
    },
    iconPath:
      "M5 6h4v4H5zM15 6h4v4h-4zM10 15h4v4h-4zM9 8h6M17 10v3a2 2 0 0 1-2 2h-1M7 10v3a2 2 0 0 0 2 2h1",
    flow: [
      { label: "Airflow", sub: "DAG / Sensors", accent: true },
      { label: "Docker", sub: "K8s Workers" },
      { label: "Terraform", sub: "IaC + CI/CD" },
      { label: "Cloud", sub: "AWS / GCP" },
    ],
  },
  {
    id: "governance-capstone",
    no: "10",
    shortLabel: { vi: "Governance", en: "Governance" },
    title: {
      vi: "Data Quality, Governance & Portfolio",
      en: "Data Quality, Governance & Portfolio",
    },
    duration: { vi: "3 tuần", en: "3 wks" },
    takeawayTitle: {
      vi: "Dữ liệu chỉ có giá trị khi đáng tin và kiểm chứng được",
      en: "Data earns trust only when audited and governed",
    },
    summary: {
      vi: "Chốt chất lượng bằng Write-Audit-Publish, data contracts, observability & freshness SLAs, lineage/PII/RBAC, rồi ghép toàn bộ vào dự án Full-Loop end-to-end.",
      en: "Enforce quality with Write-Audit-Publish, contracts, freshness SLAs, lineage/PII/RBAC, and tie it together in end-to-end portfolio projects.",
    },
    hudCaption: {
      vi: "Chất lượng dữ liệu, lineage, PII/RBAC và bài toán Full-Loop tổng hợp.",
      en: "Data quality, lineage, PII/RBAC, and end-to-end capstone systems.",
    },
    iconPath: "M12 3 4 7v6c0 4.5 3.4 7.7 8 9 4.6-1.3 8-4.5 8-9V7l-8-4zm-3 9 2 2 4-4",
    flow: [
      { label: "WAP", sub: "Contracts / Tests" },
      { label: "Observe", sub: "Freshness SLA" },
      { label: "Govern", sub: "Lineage / PII", accent: true },
      { label: "Capstone", sub: "End-to-End" },
    ],
    lab: {
      label: { vi: "Làm 3 bài Full-Loop Scenarios", en: "Try 3 Full-Loop Scenarios" },
      href: hrefOf({ name: "practice", area: "scenarios" }),
    },
  },
];

/** 45 structured roadmap.sh/data-engineer topics grouped across the 10 stages. */
export const DE_MILESTONES: RoadmapTopic[] = [
  // 01 · Introduction & SWE Basics (4)
  {
    id: "de-lifecycle",
    stageId: "foundations",
    title: { vi: "Vòng đời Data Engineering (5 trụ cột)", en: "Data Engineering Lifecycle" },
    tools: ["Generate", "Store", "Serve"],
  },
  {
    id: "linux-shell",
    stageId: "foundations",
    title: { vi: "Linux CLI & Shell Scripting", en: "Linux & Shell Scripting" },
    tools: ["Bash", "SSH", "cron"],
  },
  {
    id: "git-workflow",
    stageId: "foundations",
    title: { vi: "Quản lý mã nguồn Git & GitHub", en: "Git & GitHub Workflow" },
    tools: ["Branch", "PR", "Rebase"],
  },
  {
    id: "networking-http",
    stageId: "foundations",
    title: { vi: "Mạng cơ bản, DNS & HTTP/REST", en: "Networking & HTTP/REST" },
    tools: ["TCP/IP", "REST", "TLS"],
  },

  // 02 · Programming: SQL & Python (5)
  {
    id: "sql-windows",
    stageId: "programming",
    title: { vi: "SQL phân tích & Window Functions", en: "Analytical SQL & Window Functions" },
    tools: ["CTEs", "RANK()", "Aggs"],
  },
  {
    id: "sql-explain-index",
    stageId: "programming",
    title: { vi: "Query Plans, Indexing & tối ưu SQL", en: "Query Plans & Indexing" },
    tools: ["EXPLAIN", "B-Tree", "Joins"],
  },
  {
    id: "python-dsa-typing",
    stageId: "programming",
    title: { vi: "Python cấu trúc dữ liệu & Typing", en: "Python Data Structures & Typing" },
    tools: ["dict/set", "Generators", "pydantic"],
  },
  {
    id: "python-dataframes",
    stageId: "programming",
    title: { vi: "DataFrames với Pandas & Polars", en: "DataFrames: Pandas & Polars" },
    tools: ["Pandas", "Polars", "Lazy"],
  },
  {
    id: "python-io-apis",
    stageId: "programming",
    title: { vi: "File I/O & gọi API bền vững", en: "File I/O & API Clients" },
    tools: ["JSON/CSV", "Backoff", "Pagination"],
  },

  // 03 · Databases: RDBMS & NoSQL (5)
  {
    id: "acid-isolation",
    stageId: "databases",
    title: { vi: "ACID, Transactions & Isolation Levels", en: "ACID & Isolation Levels" },
    tools: ["MVCC", "Locks", "WAL"],
  },
  {
    id: "rdbms-internals",
    stageId: "databases",
    title: { vi: "PostgreSQL & MySQL Internals", en: "PostgreSQL & MySQL Internals" },
    tools: ["Postgres", "MySQL", "Replication"],
  },
  {
    id: "kv-redis",
    stageId: "databases",
    title: { vi: "Key-Value & Caching với Redis", en: "Key-Value & Caching (Redis)" },
    tools: ["Redis", "TTL", "DynamoDB"],
  },
  {
    id: "doc-mongodb",
    stageId: "databases",
    title: { vi: "Document Databases (MongoDB)", en: "Document Stores (MongoDB)" },
    tools: ["MongoDB", "BSON", "Sharding"],
  },
  {
    id: "wide-column-ts",
    stageId: "databases",
    title: {
      vi: "Wide-Column & Time-Series Databases",
      en: "Wide-Column & Time-Series Stores",
    },
    tools: ["Cassandra", "LSM-Tree", "InfluxDB"],
  },

  // 04 · Data Modeling & Warehousing (5)
  {
    id: "oltp-vs-olap",
    stageId: "warehousing",
    title: { vi: "Khác biệt OLTP vs OLAP", en: "OLTP vs OLAP Workloads" },
    tools: ["Row Store", "Col Store", "Latency"],
  },
  {
    id: "norm-3nf",
    stageId: "warehousing",
    title: { vi: "Chuẩn hóa dữ liệu 1NF → 3NF", en: "3NF Normalization" },
    tools: ["PK/FK", "3NF", "Integrity"],
  },
  {
    id: "star-snowflake",
    stageId: "warehousing",
    title: { vi: "Kimball Star & Snowflake Schema", en: "Kimball Star & Snowflake Schema" },
    tools: ["Star", "Snowflake", "OLAP"],
  },
  {
    id: "fact-grain-dim",
    stageId: "warehousing",
    title: { vi: "Thiết kế Grain, Fact & Dimension", en: "Fact Grain & Dimensions" },
    tools: ["Grain", "Measures", "Surrogate Key"],
  },
  {
    id: "scd-types",
    stageId: "warehousing",
    title: { vi: "Slowly Changing Dimensions (SCD 1/2/3)", en: "Slowly Changing Dimensions (SCD)" },
    tools: ["SCD1", "SCD2", "Valid From/To"],
  },

  // 05 · Ingestion, ETL / ELT & dbt (5)
  {
    id: "full-vs-incremental",
    stageId: "ingestion-elt",
    title: { vi: "Full Load vs Incremental Watermark", en: "Full vs Incremental Watermark Loads" },
    tools: ["Watermark", "Cursor", "Lookback"],
  },
  {
    id: "log-cdc",
    stageId: "ingestion-elt",
    title: { vi: "Log-Based CDC với Debezium", en: "Log-Based CDC (Debezium)" },
    tools: ["Debezium", "Binlog", "WAL"],
  },
  {
    id: "connectors-airbyte",
    stageId: "ingestion-elt",
    title: { vi: "SaaS & API Connectors (Airbyte)", en: "Airbyte & API Connectors" },
    tools: ["Airbyte", "Webhooks", "Schema Sync"],
  },
  {
    id: "dbt-analytics-eng",
    stageId: "ingestion-elt",
    title: { vi: "Analytics Engineering với dbt", en: "Analytics Engineering with dbt" },
    tools: ["dbt", "Models", "Tests/Docs"],
  },
  {
    id: "idempotent-merge",
    stageId: "ingestion-elt",
    title: { vi: "Idempotent MERGE & Backfills", en: "Idempotent MERGE & Backfills" },
    tools: ["UPSERT", "Dedupe", "Replay"],
  },

  // 06 · Data Lakehouse & Open Formats (5)
  {
    id: "object-storage",
    stageId: "lakehouse",
    title: { vi: "Object Storage (AWS S3 & GCS)", en: "Object Storage (S3 & GCS)" },
    tools: ["S3", "GCS", "Prefixes"],
  },
  {
    id: "columnar-formats",
    stageId: "lakehouse",
    title: { vi: "Định dạng Parquet, Avro & ORC", en: "Columnar Formats: Parquet/Avro/ORC" },
    tools: ["Parquet", "Avro", "ORC"],
  },
  {
    id: "iceberg-delta",
    stageId: "lakehouse",
    title: { vi: "Apache Iceberg & Delta Lake ACID", en: "Apache Iceberg & Delta Lake" },
    tools: ["Iceberg", "Delta", "Time-Travel"],
  },
  {
    id: "partition-compaction",
    stageId: "lakehouse",
    title: { vi: "Partitioning, Z-Order & Compaction", en: "Partitioning, Z-Order & Compaction" },
    tools: ["Pruning", "Z-Order", "Small Files"],
  },
  {
    id: "cloud-warehouses",
    stageId: "lakehouse",
    title: { vi: "Cloud Warehouses: Snowflake & BigQuery", en: "Cloud Warehouses: Snowflake & BQ" },
    tools: ["Snowflake", "BigQuery", "Redshift"],
  },

  // 07 · Big Data & Apache Spark (4)
  {
    id: "dist-partitioning",
    stageId: "spark-batch",
    title: { vi: "Phân mảnh dữ liệu phân tán", en: "Distributed Partitioning Basics" },
    tools: ["Hash", "Range", "Parallelism"],
  },
  {
    id: "spark-catalyst-dag",
    stageId: "spark-batch",
    title: { vi: "Driver, Executor & Catalyst DAG", en: "Driver, Executor & Catalyst DAG" },
    tools: ["Driver", "Executor", "Catalyst"],
  },
  {
    id: "narrow-wide-aqe",
    stageId: "spark-batch",
    title: { vi: "Narrow vs Wide Shuffle & AQE", en: "Narrow vs Wide Shuffle & AQE" },
    tools: ["Shuffle", "Broadcast", "AQE"],
  },
  {
    id: "skew-spill-oom",
    stageId: "spark-batch",
    title: { vi: "Data Skew, Spill & xử lý OOM", en: "Data Skew, Spill & OOM Tuning" },
    tools: ["Salting", "Spill", "Heap/Overhead"],
  },

  // 08 · Stream Processing & Real-Time (4)
  {
    id: "kafka-topics",
    stageId: "streaming",
    title: { vi: "Kafka Topics, Partitions & Offsets", en: "Kafka Topics, Partitions & Offsets" },
    tools: ["Topics", "Partitions", "Retention"],
  },
  {
    id: "consumer-delivery",
    stageId: "streaming",
    title: { vi: "Consumer Groups & Delivery Semantics", en: "Consumer Groups & Delivery" },
    tools: ["Rebalance", "At-Least-Once", "EOS"],
  },
  {
    id: "flink-spark-streaming",
    stageId: "streaming",
    title: { vi: "Stateful Streaming (Flink & Spark)", en: "Stateful Streams: Flink & Spark" },
    tools: ["Flink", "Windows", "Checkpoints"],
  },
  {
    id: "watermarks-dlq",
    stageId: "streaming",
    title: { vi: "Event-Time Watermarks & DLQ", en: "Watermarks & Dead-Letter Queues" },
    tools: ["Event-Time", "Late Data", "DLQ"],
  },

  // 09 · Orchestration, Containers & Cloud (4)
  {
    id: "airflow-dagster",
    stageId: "orchestration-cloud",
    title: { vi: "Orchestration: Airflow & Dagster", en: "Orchestration: Airflow & Dagster" },
    tools: ["Airflow", "Dagster", "Sensors"],
  },
  {
    id: "docker-k8s",
    stageId: "orchestration-cloud",
    title: { vi: "Docker Containers & Kubernetes", en: "Docker & Kubernetes" },
    tools: ["Dockerfile", "Compose", "K8s"],
  },
  {
    id: "terraform-cicd",
    stageId: "orchestration-cloud",
    title: { vi: "Terraform IaC & Data CI/CD", en: "Terraform IaC & CI/CD" },
    tools: ["Terraform", "GH Actions", "Envs"],
  },
  {
    id: "cloud-platforms",
    stageId: "orchestration-cloud",
    title: { vi: "Nền tảng Cloud (AWS / GCP)", en: "Cloud Data Platforms (AWS/GCP)" },
    tools: ["IAM", "VPC", "Serverless"],
  },

  // 10 · Data Quality, Governance & Portfolio (4)
  {
    id: "wap-contracts",
    stageId: "governance-capstone",
    title: { vi: "Write-Audit-Publish & Data Contracts", en: "Write-Audit-Publish & Contracts" },
    tools: ["WAP", "Schema", "Great Exp."],
  },
  {
    id: "observability-sla",
    stageId: "governance-capstone",
    title: { vi: "Data Observability & Freshness SLA", en: "Data Observability & SLAs" },
    tools: ["Freshness", "Volume", "Alerts"],
  },
  {
    id: "lineage-pii-rbac",
    stageId: "governance-capstone",
    title: { vi: "Lineage, Data Catalog & PII/RBAC", en: "Lineage, Catalogs & PII/RBAC" },
    tools: ["DataHub", "Masking", "RBAC"],
  },
  {
    id: "portfolio-capstone",
    stageId: "governance-capstone",
    title: { vi: "Dự án Portfolio & System Design", en: "End-to-End Portfolio & Design" },
    tools: ["Architecture", "Trade-offs", "Demo"],
  },
];
