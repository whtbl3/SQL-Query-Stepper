# Spec hình: area:cases (bản 2, 2026-12-05)

Viết lại theo cách đã duyệt cho Modeling và Foundations: mỗi hình đi theo **thứ tự dẫn dắt của
nguồn uy tín** (thứ tự bước, cấu trúc hình), dùng dữ liệu và lời của Chalkline, không chép chữ hay
ảnh của nguồn. Mỗi mục ghi "Dẫn dắt theo". Bản 1 là sơ đồ hộp nối hộp cho cả kiến trúc; bản này
mỗi hình lần theo **một bản ghi hoặc một vài sự kiện cụ thể** qua thiết kế, như các nguồn làm.

Luật chung: nhãn trong hình bằng tiếng Anh; số lấy từ bài đọc (`system_content_cases.py`); số thêm
vào gắn nhãn nhỏ "illustrative". Bảng hiện dòng dữ liệu thật. Mũi tên là đường nối thật. Desktop
only, vùng hình khoảng 712px, các bước xếp dọc. Giá trị trong ô không xuống dòng. Khi tích hợp:
thêm 5 tên vào `FIGURES` trong `scripts/build_system.py`.

## cs-order-pipeline

- Chủ đề: order-pipeline.
- Dẫn dắt theo: Airflow "Dag Runs", mục Data Interval
  (https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dag-run.html): mỗi run có
  một data interval, các interval nối liền nhau trên trục thời gian; dbt "Incremental models"
  (https://docs.getdbt.com/docs/build/incremental-models): với `unique_key` và strategy `merge`,
  dòng đã có thì cập nhật, dòng mới thì thêm.
- Ý chính: mỗi run đọc đúng cửa sổ `updated_at` của nó; merge theo `order_id` nên đơn đổi trạng
  thái hay run chạy lại vẫn chỉ một dòng; test chặn trước khi dashboard đọc.
- Bố cục: ba khối xếp dọc.
  1. **One window per run.** Trục giờ 12:00 → 16:00, ba đoạn liền nhau `run 13:00–14:00`,
     `run 14:00–15:00`, `run 15:00–16:00`; mỗi đoạn có phần chồng nhỏ bên trái nhãn "small
     overlap: late commits". Dưới trục: `WHERE updated_at >= data_interval_start AND updated_at <
     data_interval_end`, nhãn "never now(); re-running 14:00 pulls 14:00 again". Nhãn bên lề:
     "CronDataIntervalTimetable: start < end" (bài đọc). Nguồn: "orders · 20M rows · index on
     updated_at" (số trong bài).
  2. **Order 1042 across two runs.** Hai dòng nguồn: run 14:00 thấy `1042 · placed · updated_at
     14:20`; 20 ngày sau một run thấy `1042 · returned · updated_at …` (giờ và 20 ngày illustrative;
     bài đọc: trả hàng tới 30 ngày). Hai bảng đích cạnh nhau:
     - "merge on order_id": một dòng 1042 · returned (tô màu đúng), nhãn "updated in place".
     - "append (INSERT)": hai dòng 1042 placed và 1042 returned (tô cảnh báo), nhãn "returned order
       still counted".
  3. **Test, then publish.** `fct_orders (new version)` → cổng bốn ô test: `unique(order_id)`,
     `not_null(order_id)`, `accepted_values(status)`, `relationships(dim_customer)` → `dashboard`.
     Nhánh đỏ từ cổng: "fail → not published; dashboard keeps the previous hour". Nhãn nhỏ trên
     nguồn: "source freshness: warn 2h, error 3h" (bài đọc).
- Caption vi: "Mỗi run đọc đúng cửa sổ updated_at của nó, merge theo order_id nên đơn 1042 chỉ còn một dòng, và test phải qua thì dashboard mới thấy bản mới."
- Caption en: "Each run reads its own updated_at window, a merge on order_id keeps order 1042 as one row, and the dashboard sees a new version only after the tests pass."

## cs-clickstream

- Chủ đề: clickstream.
- Dẫn dắt theo: Spark "Structured Streaming APIs", mục Handling Late Data and Watermarking và
  Types of time windows
  (https://spark.apache.org/docs/latest/streaming/apis-on-dataframes-and-datasets.html): lấy một
  sự kiện có event time sớm nhưng tới muộn, nó vẫn cập nhật cửa sổ cũ; watermark quyết định giữ
  state tới đâu; session window bắt đầu từ một sự kiện, kéo dài khi sự kiện tiếp theo tới trong
  gap.
- Ý chính: tính theo event time, bỏ trùng theo `event_id`, cắt session ở khoảng lặng 30 phút; sự
  kiện trễ hơn watermark 2 giờ đi bảng riêng để batch tính lại.
- Bố cục: ba khối xếp dọc.
  1. **The path.** Một hàng ngắn: `web / app` → `collector` → `Kafka web_events (key: user_id)` →
     `Spark Structured Streaming` → `Iceberg sessions`. Nhãn dưới Kafka: "same user, same
     partition, in order". Số "≈ 3,000 events/s at peak" (bài đọc).
  2. **One user's events on event time.** Trục event_time 09:00 → 10:30. Các chấm của một người
     (giờ illustrative): 09:00, 09:05, 09:12, rồi 09:55, 10:02. Khoảng 09:12 → 09:55 ghi
     "gap > 30 min" và ngoặc dưới cắt thành `session 1` và `session 2`. Chấm 09:05 có một chấm
     sao chép chồng lên, nhãn "resent, same event_id → dropped". Chấm 09:12 có nhãn "arrived 11:00,
     still counted at 09:12" (bài đọc: ghi lúc 9, tới lúc 11 vẫn thuộc 9).
  3. **Watermark: how long to wait.** Trục ngang arrival time, dọc event time (kiểu hình watermark
     của Spark). Đường watermark = max event time − 2 h. Chấm trên đường "within 2 h: updates its
     window"; chấm dưới đường tô cảnh báo "later than watermark → separate table → nightly batch
     recompute" (bài đọc). Nhãn phụ "state older than the watermark is dropped: memory stays
     bounded". Một dòng nhỏ dưới cùng: "micro-batches write small files → rewriteDataFiles nightly,
     then expire snapshots".
- Caption vi: "Sự kiện được xếp theo event time, bản gửi lại bị bỏ theo event_id, khoảng lặng hơn 30 phút cắt session; trễ quá watermark 2 giờ thì vào bảng riêng để batch tính lại."
- Caption en: "Events are placed by event time, resends are dropped by event_id, a gap over 30 minutes splits the session; anything past the 2-hour watermark goes to a table the nightly batch recomputes."

## cs-cdc-lakehouse

- Chủ đề: cdc-lakehouse.
- Dẫn dắt theo: Debezium "Connector for PostgreSQL", mục Data change events
  (https://debezium.io/documentation/reference/stable/connectors/postgresql.html): trình bày lần
  lượt create event, update event, delete event, mỗi event có `op`, `before`, `after`; Iceberg
  "Spark Writes" (MERGE INTO với nhiều WHEN MATCHED, đã trích trong bài).
- Ý chính: theo một khách qua tạo, sửa, xóa; giữ sự kiện cuối theo khóa rồi MERGE, nên xóa cũng
  được áp như mọi thay đổi.
- Bố cục: ba khối xếp dọc.
  1. **Three change events for one customer.** Ba thẻ event xếp theo thứ tự, theo cấu trúc của
     Debezium: key `id = 77` (illustrative) và các trường `op`, `before`, `after`:
     - `op: c` · before `null` · after `{id: 77, name: "Test shop"}`
     - `op: u` · before `{…, status: active}` · after `{…, status: flagged}`
     - `op: d` · before `{id: 77, …}` · after `null`
     Nhãn bên lề "Kafka topic per table · key = primary key → same partition, in order".
  2. **Keep the last event per key.** Bảng batch 4 dòng (id 77 c, id 77 u, id 77 d, id 81 u,
     illustrative) → bảng `latest_changes` 2 dòng (77 d, 81 u). Nhãn "several rows for one key make
     MERGE fail" (bài đọc).
  3. **MERGE INTO the Iceberg table.** Bảng đích trước (77, 81) và sau (chỉ còn 81 đã cập nhật).
     Ba nhánh nối từ `latest_changes`: "matched and op = d → DELETE" (77, tô cảnh báo rồi biến mất),
     "matched → UPDATE" (81), "not matched and op ≠ d → INSERT" (không có dòng nào lần này, vẽ mờ).
  - Hai nhãn nhỏ cuối hình: "connector crash → resume from last offset → duplicates; merge by key
    is idempotent" và "connector down all weekend → slot keeps WAL → alert on slot lag" (bài đọc).
- Caption vi: "Theo khách 77 qua ba sự kiện c, u, d; giữ sự kiện cuối theo khóa rồi MERGE, nên lệnh xóa ở nguồn cũng xóa dòng trong Iceberg."
- Caption en: "Follow customer 77 through c, u and d events; keep the last event per key and MERGE, so a delete at the source removes the Iceberg row."

## cs-stock-alerts

- Chủ đề: stock-alerts.
- Dẫn dắt theo: Flink "Timely Stream Processing", mục Event Time and Watermarks và Lateness
  (https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/): một dòng sự kiện có
  timestamp, không đúng thứ tự, xen các watermark W(t); phần tử có timestamp ≤ t tới sau W(t) là
  phần tử trễ; Flink "Windows" (allowed lateness, side output, đã trích trong bài).
- Ý chính: watermark đi sau 30 giây; khi watermark qua cuối cửa sổ 5 phút thì tính và báo; trễ
  trong 1 phút thì cửa sổ phát lại; trễ hơn thì vào side output.
- Bố cục: ba khối xếp dọc.
  1. **Out-of-order events and watermarks.** Một dải 8 ô theo thứ tự tới (trái → phải), mỗi ô là
     event time của một đơn SKU-A (illustrative). Dưới mỗi ô ghi watermark sau khi ô đó tới
     (W = max event time đã thấy − 30 s):
     10:04:10 (W 10:03:40) · 10:04:50 (W 10:04:20) · 10:04:35 (W 10:04:20, out of order but on
     time) · 10:05:40 (W 10:05:10) · 10:04:30 (late: ≤ W) · 10:06:20 (W 10:05:50) · 10:07:00
     (W 10:06:30) · 10:04:45 (late: ≤ W).
     Ô 10:04:35 viền xám "out of order, on time"; hai ô late tô vàng. Nhãn luật: "late = event
     time ≤ watermark when it arrives".
  2. **Window 10:00–10:05 for SKU-A.** Trục event time với cửa sổ tumbling 5 phút. Mốc "watermark
     passes 10:05 → fire: 212 units > 200 → alert" (212 illustrative). Một dải "allowed lateness
     1 min" từ 10:05 tới 10:06 (theo watermark): ô late 10:04:30 tới khi W = 10:05:10, rơi vào
     dải này, nhãn "window fires again". Ô late 10:04:45 tới khi W = 10:06:30, đã qua 10:06, rơi
     xuống hộp `side output`, nhãn "count and investigate".
  3. **Deliver once.** `Flink job` → `KafkaSink EXACTLY_ONCE` → `stock_alerts` → `consumer
     (read_committed)` → `pager`. Trên luồng các vạch "checkpoint every 20–30 s", nhãn "messages
     visible when the checkpoint commits; every 5 min would break the 1-minute target". Nhãn nhỏ ở
     consumer: "refires: dedupe on (sku_id, window_end)" (bài đọc).
- Caption vi: "Watermark đi sau 30 giây; qua cuối cửa sổ thì tính và báo, trễ trong 1 phút thì phát lại, trễ hơn vào side output; sink theo giao dịch và checkpoint 20–30 giây giữ một lần báo."
- Caption en: "The watermark trails by 30 s; past the window end the count fires, events up to 1 min late refire it, later ones go to a side output; a transactional sink with 20–30 s checkpoints sends each alert once."

## cs-erasure

- Chủ đề: erasure-request.
- Dẫn dắt theo: bảng "Delete in each system, including history copies" của chính bài đọc, xây
  từ các tài liệu đã trích (Iceberg Maintenance, Delta VACUUM, Snowflake Time Travel và Fail-safe,
  Kafka retention), và GDPR Art. 12 (https://gdpr-info.eu/art-12-gdpr/): trả lời trong một tháng,
  gia hạn thêm hai tháng nếu phức tạp. Thứ tự: dữ liệu nằm ở đâu → tách định danh → mỗi hệ thống
  xóa bản hiện tại rồi tới khi bản lịch sử cuối cùng biến mất, so với hạn.
- Ý chính: định danh nằm ở một bảng, nên xóa một dòng thay vì viết lại hàng trăm triệu dòng sự
  kiện; nhưng bản lịch sử ở mỗi hệ thống còn sống thêm một thời gian, và tổng thời gian đó phải
  nằm trong hạn.
- Bố cục: hai khối xếp dọc.
  1. **Identity in one table.** Giữa: `identity (customer_key, name, email, phone)` với dòng
     `4821 · Lan · lan@… · 0901 333 444` bị gạch (illustrative, trùng khách ở Modeling). Xung quanh
     ba bảng `orders`, `sessions`, `fct_orders` chỉ có cột `customer_key = 4821`, nhãn "no rewrite:
     rows no longer tie to a person; still personal data, so delete the rest too" (bài đọc).
     Góc: `invoices (kept: tax law)` có ổ khóa; `erasure_log (no personal data)`.
  2. **When does the last copy disappear?** Trục ngày từ "request day 0" tới "day 40", vạch dọc
     đậm "one month (Art. 12)" ở khoảng ngày 30. Mỗi hệ thống một hàng: đoạn đặc "current table
     deleted" ở ngày 0–2, rồi đoạn nhạt "history still kept" tới khi hết:
     - Kafka: retention 7 days → hết ở ngày 7.
     - Iceberg: tới khi expire snapshots + remove orphan files (vẽ ở ngày 3, nhãn "scheduled job",
       illustrative).
     - Delta: VACUUM 7-day threshold → ngày 7.
     - Snowflake `dim_customer`: Time Travel 30 days rồi Fail-safe 7 days → ngày 37, đoạn vượt vạch
       one month tô cảnh báo, nhãn "plan for long Time Travel" (bài đọc).
- Caption vi: "Xóa một dòng định danh thay cho viết lại bảng sự kiện; nhưng mỗi hệ thống còn giữ bản lịch sử, và Snowflake với 30 ngày Time Travel cộng 7 ngày Fail-safe vượt hạn một tháng nếu không lên kế hoạch."
- Caption en: "Delete one identity row instead of rewriting event tables; but each system keeps history, and Snowflake's 30-day Time Travel plus 7-day Fail-safe outlasts the one-month deadline unless planned for."
