import { HISTORY_LABELS, HISTORY_POLICIES } from "./scenarioModelingDesign";
import type { BiText, EndToEndScenario } from "./scenariosData";

const t = (vi: string, en: string): BiText => ({ vi, en });
type DecisionView = {
  title: BiText;
  choices: BiText[];
  impact: BiText;
  // Display the relevant source underneath the selected decision.
  table: number;
  step: number;
};
const catalog: Record<string, DecisionView> = {
  "ecom-ingestion": {
    title: t("Thu nhận thay đổi", "Change capture"),
    choices: [
      t("Truy vấn theo giờ đặt", "Poll by order time"),
      t("Đọc WAL bằng Debezium", "Debezium CDC"),
      t("Sao lưu toàn bảng", "Full export"),
    ],
    impact: t(
      "Đơn 1004 được hoàn tiền sau bốn ngày. Cột status quyết định số tiền được tính trên từng dòng hàng.",
      "Order 1004 was refunded four days later. Its status determines how much each line contributes.",
    ),
    table: 0,
    step: 2,
  },
  "ecom-storage": {
    title: t("Phân vùng", "Partitioning"),
    choices: [
      t("Phân vùng theo ngày", "Daily partitions"),
      t("Theo mã đơn hoặc khách", "ID partitions"),
      t("Theo giờ và trạng thái", "Hourly status partitions"),
    ],
    impact: t(
      "Báo cáo lọc theo ngày đặt hàng. Dùng order_ts để tạo các thuộc tính ngày, tháng và quý.",
      "Reports filter by order date. Derive day, month and quarter from order_ts.",
    ),
    table: 0,
    step: 4,
  },
  "ecom-idempotency": {
    title: t("Ghi dữ liệu", "Write strategy"),
    choices: [
      t("Ghi nối tiếp", "Append"),
      t("Khử trùng và MERGE", "Deduplicate + MERGE"),
      t("Ghi lại toàn bộ", "Full rebuild"),
    ],
    impact: t(
      "Đơn 1001 có hai dòng 501 và 502. Chọn khóa để khi chạy lại, mỗi dòng được cập nhật đúng một lần.",
      "Order 1001 has lines 501 and 502. Choose a key that lets a retry update each line exactly once.",
    ),
    table: 1,
    step: 1,
  },
  "ecom-quality": {
    title: t("Đối soát", "Reconciliation"),
    choices: [
      t("Kiểm tra trước khi công bố", "Write-Audit-Publish"),
      t("Kiểm tra bảng có dữ liệu", "Non-empty check"),
      t("So với OLTP hiện tại", "Live row count"),
    ],
    impact: t(
      "Mỗi dòng hàng phải tìm thấy đúng một sản phẩm. Nối sai phiên bản sẽ làm lệch doanh thu theo danh mục.",
      "Every line needs exactly one product. Matching the wrong version changes revenue by category.",
    ),
    table: 2,
    step: 6,
  },
  "click-kafka-key": {
    title: t("Khóa Kafka", "Kafka key"),
    choices: [
      t("Theo khách truy cập", "Visitor ID"),
      t("Theo URL", "Page URL"),
      t("Chia đều", "Round-robin"),
    ],
    impact: t(
      "anonymous_id có mặt trước khi khách đăng nhập. Dùng nó để nối các tương tác của cùng người truy cập.",
      "anonymous_id exists before login. Use it to connect interactions from the same visitor.",
    ),
    table: 0,
    step: 4,
  },
  "click-small-files": {
    title: t("Tệp Iceberg", "Iceberg files"),
    choices: [
      t("Gom tệp theo ngày", "Daily compaction"),
      t("Ghi CSV", "CSV files"),
      t("Theo khách truy cập", "Visitor partitions"),
    ],
    impact: t(
      "Nhiều sự kiện có chung ngày. Phân vùng là cách lưu tệp, mỗi dòng fact vẫn cần định danh riêng.",
      "Many events share the same day. A partition groups files, each fact row still needs its own identity.",
    ),
    table: 0,
    step: 1,
  },
  "click-late-data": {
    title: t("Sự kiện đến trễ", "Late events"),
    choices: [
      t("Dùng giờ xử lý", "Processing time"),
      t("Khử trùng theo event_id", "Event-time deduplication"),
      t("Lưu toàn bộ trong RAM", "Unbounded state"),
    ],
    impact: t(
      "Sự kiện 101 xuất hiện hai lần do SDK gửi lại. Kiểm tra số dòng sau khi khử trùng.",
      "The SDK sent event 101 twice. Check the row count after deduplication.",
    ),
    table: 0,
    step: 1,
  },
  "click-serving": {
    title: t("Tổng hợp", "Rollups"),
    choices: [
      t("Đếm khách duy nhất", "Distinct visitors"),
      t("Cộng DAU", "Sum daily users"),
      t("Xóa sự kiện gốc", "Drop raw events"),
    ],
    impact: t(
      "Một người có thể có nhiều sự kiện. Đếm sự kiện và đếm người dùng là hai phép tính khác nhau.",
      "One visitor can generate many events. Counting events and counting visitors require different aggregations.",
    ),
    table: 0,
    step: 2,
  },
  "ride-ingestion": {
    title: t("Nhận đánh giá", "Feedback ingestion"),
    choices: [
      t("Bỏ đánh giá trễ", "Discard late ratings"),
      t("Nạp riêng hai nguồn", "Independent feeds"),
      t("Chờ bảy ngày", "Seven-day delay"),
    ],
    impact: t(
      "Chuyến 101 có hai đánh giá. Lưu riêng từng đánh giá để tránh nhân đôi cước.",
      "Trip 101 has two ratings. Store each rating separately to avoid doubling the fare.",
    ),
    table: 2,
    step: 3,
  },
  "ride-skew": {
    title: t("Điểm nóng", "Data skew"),
    choices: [
      t("Chia nhỏ khóa nóng", "Salted aggregation"),
      t("Tăng số phân vùng", "More partitions"),
      t("Bỏ chuyến sân bay", "Exclude airports"),
    ],
    impact: t(
      "Cùng một địa điểm có thể là nơi đón hoặc trả. Dùng hai khóa ngoại trỏ tới cùng dimension.",
      "The same location can be a pickup or a drop-off. Use two foreign keys into one dimension.",
    ),
    table: 0,
    step: 6,
  },
  "ride-udf": {
    title: t("Phân loại chuyến", "Trip classification"),
    choices: [
      t("Biểu thức Spark", "Native Spark"),
      t("Tính trên driver", "Driver loop"),
      t("Đổi sang chuỗi", "Cast to strings"),
    ],
    impact: t(
      "Trạng thái chuyến quyết định cước được ghi nhận. Thử tính trên cả chuyến hủy và hoàn tất.",
      "Trip status controls the recognized fare. Test both cancelled and completed trips.",
    ),
    table: 0,
    step: 2,
  },
  "ride-quality": {
    title: t("Kiểm tra chất lượng", "Quality checks"),
    choices: [
      t("Đối soát theo tài xế", "Reconcile drivers"),
      t("Cấm điểm NULL", "Reject null ratings"),
      t("Đếm tất cả chuyến", "Count all trips"),
    ],
    impact: t(
      "Giữ tài xế chưa có điểm khi tính cước. Giá trị thiếu không phải điểm 0.",
      "Keep unrated drivers in fare totals. Missing ratings must stay null when calculating averages.",
    ),
    table: 2,
    step: 2,
  },
};
export function decisionView(s: EndToEndScenario, index: number): DecisionView {
  const d = s.designDecisions[index];
  if (catalog[d.id]) return catalog[d.id];
  return {
    title: t("Lịch sử thuộc tính", "Dimension history"),
    choices: HISTORY_POLICIES.map((p) => HISTORY_LABELS[p]),
    impact: t(
      "Đối chiếu giá trị trước và sau thay đổi. Kiểm tra khóa dimension mà từng dòng fact tham chiếu.",
      "Compare values before and after a change. Check which dimension key each fact row references.",
    ),
    table: s.id === "ecommerce-platform" ? 2 : 1,
    step: 7,
  };
}
