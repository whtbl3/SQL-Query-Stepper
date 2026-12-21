import type { Text } from "./content";

/** What the case workspace draws above the decisions (owner's concept, 2026-12-04): the
 *  systems in the case (English, as in every figure), the headline number, and a short name
 *  per decision for the stepper. A case without an entry shows no system row and numbers its
 *  decisions instead. Kept beside the page, not in the catalog, while the content scripts are
 *  being edited; move it into the catalog when they settle. */
export interface CaseLayout {
  systems: string[];
  /** The systems as a flow (arrows) or as a set the case spans (no arrows). */
  flow: boolean;
  metric: Text;
  steps: Text[];
}

const t = (vi: string, en: string): Text => ({ vi, en });

export const CASE_LAYOUT: Record<string, CaseLayout> = {
  "sys-idem-order-pipeline": {
    systems: ["PostgreSQL CDC", "Kafka", "Spark Streaming", "Iceberg", "Dashboard"],
    flow: true,
    metric: t("500 GB/ngày", "500 GB/day"),
    steps: [
      t("Ghi dữ liệu", "Write"),
      t("Khử trùng", "Deduplication"),
      t("Thứ tự event", "Event ordering"),
      t("Commit & retry", "Commit & retry"),
      t("Backfill", "Backfill"),
      t("Công bố", "Publication"),
    ],
  },
  "sys-ow-backfill-90d": {
    systems: ["Backfill job", "Iceberg branch", "Checks", "Iceberg main", "Dashboard"],
    flow: true,
    metric: t("2 TB/ngày · 90 ngày", "2 TB/day · 90 days"),
    steps: [
      t("Nơi ghi", "Write target"),
      t("Commit đồng thời", "Concurrent commits"),
      t("Công bố an toàn", "Safe publish"),
      t("Khôi phục", "Recovery"),
      t("Song song", "Parallelism"),
    ],
  },
  "sys-em-case": {
    systems: ["Kafka Connect", "Spark", "Flink", "Iceberg", "PostgreSQL"],
    flow: false,
    metric: t("10.000 message", "10,000 messages"),
    steps: [
      t("Message lỗi", "Bad records"),
      t("Khử trùng", "Deduplication"),
      t("Dữ liệu trễ", "Late data"),
      t("Phục hồi crash", "Crash recovery"),
      t("Công bố tạm tính", "Provisional publish"),
    ],
  },
  "sys-in-case": {
    systems: ["PostgreSQL", "Object storage", "Airflow", "Iceberg"],
    flow: true,
    metric: t("5 nguồn", "5 sources"),
    steps: [
      t("CDC & xóa", "CDC & deletes"),
      t("Staging ẩn danh", "Masked staging"),
      t("File nhỏ", "Small files"),
      t("Đủ file", "Completeness"),
      t("Thông báo lặp", "Duplicate notices"),
    ],
  },
  "sys-dv-case": {
    systems: ["Warehouse", "Spark", "Kinesis", "Reports"],
    flow: false,
    metric: t("2.000 event/giây", "2,000 events/s"),
    steps: [
      t("Lịch sử tham chiếu", "Reference history"),
      t("Join stream", "Stream join"),
      t("Tổng hợp", "Aggregation"),
      t("Session window", "Session window"),
      t("Gửi theo thứ tự", "Ordered delivery"),
    ],
  },
  "sys-df-case": {
    systems: ["Platform DAG", "orders_curated", "Analytics DAG", "Dashboard"],
    flow: true,
    metric: t("4 vùng · 8 hub", "4 regions · 8 hubs"),
    steps: [
      t("Revision", "Revisions"),
      t("Chờ đủ vùng", "Completeness gate"),
      t("Công bố một phần", "Partial publish"),
      t("Đầu vào chung", "Shared input"),
      t("Checkpoint", "Checkpoint"),
    ],
  },
  "sys-sec-case": {
    systems: ["Orders", "Warehouse", "S3", "Partner API"],
    flow: false,
    metric: t("20 triệu đơn", "20M orders"),
    steps: [
      t("Dữ liệu cá nhân", "Personal data"),
      t("Quyền dòng/cột", "Row & column access"),
      t("Mã hóa", "Encryption"),
      t("Chia sẻ thống kê", "Aggregate sharing"),
      t("Quản lý key", "Credentials"),
    ],
  },
  "sys-st-case": {
    systems: ["order_events", "Parquet", "PostgreSQL 16", "Dashboard"],
    flow: false,
    metric: t("1.200 GB · 30 ngày", "1,200 GB · 30 days"),
    steps: [
      t("Partition", "Partitioning"),
      t("Thống kê file", "File statistics"),
      t("Nạp idempotent", "Idempotent load"),
      t("Tổng hợp sẵn", "Precompute"),
      t("Refresh", "Refresh"),
    ],
  },
  "sys-dq-case": {
    systems: ["daily_revenue", "payment_events", "shipment_events", "invoices", "parcel_scans"],
    flow: false,
    metric: t("100.000 đơn", "100,000 orders"),
    steps: [
      t("Cổng công bố", "Publish gate"),
      t("Ràng buộc ghi", "Write constraints"),
      t("Tương thích schema", "Schema compatibility"),
      t("Đổi kiểu cột", "Column migration"),
      t("Cảnh báo", "Alerting"),
    ],
  },
  "sys-obs-case": {
    systems: ["GPS stream", "Kafka", "orders_hourly", "daily_revenue"],
    flow: false,
    metric: t("Hạn 07:00", "Due 07:00"),
    steps: [
      t("Độ tươi", "Freshness"),
      t("Độ đầy đủ", "Completeness"),
      t("Consumer lag", "Consumer lag"),
      t("Hạn công bố", "Deadline"),
      t("Lineage", "Lineage"),
    ],
  },
};
