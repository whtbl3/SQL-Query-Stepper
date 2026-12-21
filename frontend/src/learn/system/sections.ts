/** System Design (spec 067): what the left rail lists. Content comes later; every page is a
 *  "coming soon" placeholder for now (2026-12-03). Vietnamese first, English beside it. */

export type SystemSection = "roadmap" | "pattern" | "tool" | "cases" | "mock";
export const SYSTEM_SECTIONS: SystemSection[] = ["roadmap", "pattern", "tool", "cases", "mock"];

type Text = { vi: string; en: string };

export interface SystemItem {
  id: string;
  label: Text;
  /** What the item will hold: patterns of a group, or a tool's area. */
  detail: Text;
  /** The problem a pattern family solves, in one line (a pattern group only). */
  problem?: Text;
  /** Pattern names (a pattern group only). */
  patterns?: string[];
  /** Optional override when the catalog node uses a legacy id (e.g. tool:governance). */
  catalogId?: string;
}

export interface ToolTier {
  id: "storage" | "streaming" | "compute";
  label: Text;
  detail: Text;
  toolIds: string[];
}

export const PATTERN_GROUPS: SystemItem[] = [
  {
    id: "idempotency",
    label: { vi: "Idempotency", en: "Idempotency" },
    detail: {
      vi: "Chạy lại bao nhiêu lần kết quả vẫn như nhau",
      en: "Re-runs give the same result",
    },
    problem: {
      vi: "Chạy lại bao nhiêu lần, bảng đích vẫn đúng.",
      en: "Re-run a job any number of times and the target stays right.",
    },
    patterns: [
      "Fast Metadata Cleaner",
      "Data Overwrite",
      "Merger",
      "Stateful Merger",
      "Keyed Idempotency",
      "Transactional Writer",
      "Proxy",
    ],
  },
  {
    id: "error-management",
    label: { vi: "Error Management", en: "Error Management" },
    detail: {
      vi: "Record lỗi, dữ liệu trùng, dữ liệu đến trễ",
      en: "Bad records, duplicates, late data",
    },
    problem: {
      vi: "Record lỗi, trùng hoặc đến trễ không làm dừng cả pipeline.",
      en: "Bad, duplicate or late records don't stop the whole pipeline.",
    },
    patterns: [
      "Dead-Letter",
      "Windowed Deduplicator",
      "Late Data Detector",
      "Static Late Data Integrator",
      "Dynamic Late Data Integrator",
      "Filter Interceptor",
      "Checkpointer",
    ],
  },
  {
    id: "ingestion",
    label: { vi: "Ingestion", en: "Ingestion" },
    detail: {
      vi: "Full load, incremental, CDC, replication",
      en: "Full load, incremental, CDC, replication",
    },
    problem: {
      vi: "Đưa dữ liệu vào nền tảng: toàn bộ, từng phần hay theo thay đổi.",
      en: "Bring data in: in full, incrementally or as changes.",
    },
    patterns: [
      "Full Loader",
      "Incremental Loader",
      "Change Data Capture",
      "Passthrough Replicator",
      "Transformation Replicator",
      "Compactor",
      "Readiness Marker",
      "External Trigger",
    ],
  },
  {
    id: "data-value",
    label: { vi: "Data Value", en: "Data Value" },
    detail: {
      vi: "Enrich, aggregate, sessionize, sắp thứ tự",
      en: "Enrich, aggregate, sessionize, order",
    },
    problem: {
      vi: "Biến dữ liệu thô thành dữ liệu dùng được: join, tổng hợp, sessionize.",
      en: "Turn raw data into usable data: join, aggregate, sessionize.",
    },
    patterns: [
      "Static Joiner",
      "Dynamic Joiner",
      "Wrapper",
      "Metadata Decorator",
      "Distributed Aggregator",
      "Local Aggregator",
      "Incremental Sessionizer",
      "Stateful Sessionizer",
      "Bin Pack Orderer",
      "FIFO Orderer",
    ],
  },
  {
    id: "data-flow",
    label: { vi: "Data Flow", en: "Data Flow" },
    detail: { vi: "Thứ tự chạy, fan-in, fan-out", en: "Sequencing, fan-in, fan-out" },
    problem: {
      vi: "Các bước phụ thuộc nhau chạy đúng thứ tự, tuần tự hay song song.",
      en: "Run dependent steps in the right order, in sequence or in parallel.",
    },
    patterns: [
      "Local Sequencer",
      "Isolated Sequencer",
      "Aligned Fan-In",
      "Unaligned Fan-In",
      "Parallel Split",
      "Exclusive Choice",
      "Single Runner",
      "Concurrent Runner",
    ],
  },
  {
    id: "security",
    label: { vi: "Security", en: "Security" },
    detail: {
      vi: "Xóa dữ liệu, phân quyền, ẩn danh, secret",
      en: "Removal, access, anonymizing, secrets",
    },
    problem: {
      vi: "Ai được đọc gì, xóa dữ liệu cá nhân thế nào, giữ secret ở đâu.",
      en: "Who reads what, how personal data is removed, where secrets live.",
    },
    patterns: [
      "Vertical Partitioner",
      "In-Place Overwriter",
      "Fine-Grained Accessor",
      "Encryptor",
      "Anonymizer",
      "Pseudo-Anonymizer",
      "Secrets Pointer",
      "Secretless Connector",
    ],
  },
  {
    id: "storage",
    label: { vi: "Storage", en: "Storage" },
    detail: {
      vi: "Partition, bucket, sort, materialize",
      en: "Partition, bucket, sort, materialize",
    },
    problem: {
      vi: "Tổ chức dữ liệu để đọc nhanh và rẻ: partition, bucket, sắp xếp.",
      en: "Lay data out to read it fast and cheaply: partition, bucket, sort.",
    },
    patterns: [
      "Horizontal Partitioner",
      "Vertical Partitioner",
      "Bucket",
      "Sorter",
      "Metadata Enhancer",
      "Dataset Materializer",
      "Manifest",
      "Normalizer",
      "Denormalizer",
    ],
  },
  {
    id: "data-quality",
    label: { vi: "Data Quality", en: "Data Quality" },
    detail: { vi: "Kiểm tra trước khi publish, schema", en: "Checks before publish, schemas" },
    problem: {
      vi: "Chặn dữ liệu sai trước khi người dùng nhìn thấy.",
      en: "Stop wrong data before anyone reads it.",
    },
    patterns: [
      "Audit-Write-Audit-Publish",
      "Constraints Enforcer",
      "Schema Compatibility Enforcer",
      "Schema Migrator",
      "Offline Observer",
      "Online Observer",
    ],
  },
  {
    id: "governance",
    label: { vi: "Governance", en: "Governance" },
    detail: { vi: "Catalog, lineage, phân quyền, PII", en: "Catalog, lineage, access, PII" },
    problem: {
      vi: "Quản trị catalog, nguồn gốc dữ liệu (lineage), phân quyền và tuân thủ PII.",
      en: "Manage catalog, lineage, access controls, and PII compliance.",
    },
    catalogId: "tool:governance",
  },
  {
    id: "observability",
    label: { vi: "Observability", en: "Observability" },
    detail: {
      vi: "Phát hiện gián đoạn, skew, lag, trễ SLA",
      en: "Interruptions, skew, lag, SLA misses",
    },
    problem: {
      vi: "Biết pipeline chậm, lệch hay ngừng trước khi người dùng báo.",
      en: "Know a pipeline is late, skewed or stalled before users say so.",
    },
    patterns: [
      "Flow Interruption Detector",
      "Skew Detector",
      "Lag Detector",
      "SLA Misses Detector",
      "Dataset Tracker",
      "Fine-Grained Tracker",
    ],
  },
];

export const TOOLS: SystemItem[] = [
  {
    id: "s3",
    label: { vi: "Amazon S3", en: "Amazon S3" },
    detail: { vi: "Lưu trữ đối tượng", en: "Object storage" },
  },
  {
    id: "oracle",
    label: { vi: "Oracle Database", en: "Oracle Database" },
    detail: { vi: "Cơ sở dữ liệu", en: "Database" },
  },
  { id: "dbt", label: { vi: "dbt", en: "dbt" }, detail: { vi: "Transform", en: "Transform" } },
  {
    id: "airflow",
    label: { vi: "Airflow", en: "Airflow" },
    detail: { vi: "Orchestration", en: "Orchestration" },
  },
  { id: "spark", label: { vi: "Spark", en: "Spark" }, detail: { vi: "Batch", en: "Batch" } },
  {
    id: "kafka",
    label: { vi: "Kafka", en: "Kafka" },
    detail: { vi: "Streaming", en: "Streaming" },
  },
  {
    id: "flink",
    label: { vi: "Flink", en: "Flink" },
    detail: { vi: "Streaming", en: "Streaming" },
  },
  {
    id: "cdc",
    label: { vi: "CDC (Debezium)", en: "CDC (Debezium)" },
    detail: { vi: "Ingestion", en: "Ingestion" },
  },
  {
    id: "lakehouse",
    label: { vi: "Iceberg / Delta", en: "Iceberg / Delta" },
    detail: { vi: "Lakehouse", en: "Lakehouse" },
  },
  {
    id: "warehouse",
    label: { vi: "Snowflake / BigQuery", en: "Snowflake / BigQuery" },
    detail: { vi: "Warehouse", en: "Warehouse" },
  },
];

/** Three-tier Tools organization (Storage, Streaming, Compute & Orchestration). */
export const TOOL_TIERS: ToolTier[] = [
  {
    id: "storage",
    label: { vi: "Storage & Warehouse", en: "Storage & Warehouse" },
    detail: {
      vi: "Object storage, CSDL nguồn, Lakehouse (Iceberg/Delta) và Cloud Warehouse.",
      en: "Object storage, source databases, open Lakehouse tables, and cloud warehouses.",
    },
    toolIds: ["s3", "oracle", "lakehouse", "warehouse"],
  },
  {
    id: "streaming",
    label: { vi: "Streaming & CDC", en: "Streaming & CDC" },
    detail: {
      vi: "Event log, xử lý luồng stateful và Change Data Capture thời gian thực.",
      en: "Event logs, stateful stream processing, and real-time Change Data Capture.",
    },
    toolIds: ["kafka", "flink", "cdc"],
  },
  {
    id: "compute",
    label: { vi: "Compute & Orchestration", en: "Compute & Orchestration" },
    detail: {
      vi: "Xử lý phân tán, biến đổi SQL/dbt và điều phối DAG quy mô lớn.",
      en: "Distributed compute, SQL/dbt transformations, and workflow orchestration.",
    },
    toolIds: ["spark", "dbt", "airflow"],
  },
];

/** Areas written in full (spec 067 area units), at #/system/roadmap/<id>. */
export const AREA_ITEMS: SystemItem[] = [
  {
    id: "foundations",
    label: { vi: "Nền tảng", en: "Foundations" },
    detail: { vi: "SQL, Python, Git, Docker, Linux", en: "SQL, Python, Git, Docker, Linux" },
  },
  {
    id: "modeling",
    label: { vi: "Modeling", en: "Modeling" },
    detail: { vi: "3NF, star schema, grain, SCD", en: "3NF, star schema, grain, SCD" },
  },
  {
    id: "batch",
    label: { vi: "Batch", en: "Batch" },
    detail: { vi: "Spark, file format, Trino, DuckDB", en: "Spark, file formats, Trino, DuckDB" },
  },
  {
    id: "serving",
    label: { vi: "Serving", en: "Serving" },
    detail: { vi: "Semantic layer, BI, reverse ETL", en: "Semantic layer, BI, reverse ETL" },
  },
  {
    id: "platform",
    label: { vi: "Platform & Cost", en: "Platform & Cost" },
    detail: { vi: "CI/CD, Terraform, FinOps", en: "CI/CD, Terraform, FinOps" },
  },
  {
    id: "cases",
    label: { vi: "Case tổng hợp", en: "Capstone cases" },
    detail: { vi: "5 case end-to-end", en: "5 end-to-end cases" },
  },
];

/** The catalog id prefix of a section's items. */
export const prefixOf = (section: SystemSection) =>
  section === "roadmap" || section === "cases" ? "area" : section;

/** The section whose pages show a catalog node. */
export const sectionOf = (nodeId: string): SystemSection =>
  nodeId.startsWith("area:") ? "roadmap" : nodeId.startsWith("tool:") ? "tool" : "pattern";

export const SECTION_TEXT: Record<SystemSection, { label: Text; lead: Text }> = {
  roadmap: {
    label: { vi: "Roadmap", en: "Roadmap" },
    lead: {
      vi: "Toàn cảnh các mảng từ Modeling, Ingestion, Batch, Streaming tới Governance, kèm tiến độ của bạn.",
      en: "Every area from Modeling, Ingestion, Batch and Streaming to Governance, with your progress.",
    },
  },
  pattern: {
    label: { vi: "Patterns & Principles", en: "Patterns & Principles" },
    lead: {
      vi: "Nguyên lý kiến trúc cốt lõi: Idempotency, CDC, Partitioning, Data Quality, Governance và Observability.",
      en: "Core architectural principles: Idempotency, CDC, Partitioning, Data Quality, Governance, and Observability.",
    },
  },
  tool: {
    label: { vi: "Tools", en: "Tools" },
    lead: {
      vi: "10 công cụ cốt lõi chia theo 3 tầng: Storage, Streaming và Compute & Orchestration.",
      en: "10 core tools organized in 3 tiers: Storage, Streaming, and Compute & Orchestration.",
    },
  },
  cases: {
    label: { vi: "Case tổng hợp", en: "Cases" },
    lead: {
      vi: "Case end-to-end có rẽ nhánh: mỗi lựa chọn dẫn tới một hệ quả và câu hỏi tiếp theo.",
      en: "End-to-end branching cases: every choice leads to a consequence and a follow-up.",
    },
  },
  mock: {
    label: { vi: "Mock interview", en: "Mock interview" },
    lead: {
      vi: "Phỏng vấn thử có giới hạn thời gian, chấm điểm theo từng kỹ năng ở cuối buổi.",
      en: "A timed mock interview, scored by skill at the end.",
    },
  },
};

export const itemsOf = (section: SystemSection): SystemItem[] =>
  section === "pattern"
    ? PATTERN_GROUPS
    : section === "tool"
      ? TOOLS
      : section === "roadmap"
        ? AREA_ITEMS
        : [];
