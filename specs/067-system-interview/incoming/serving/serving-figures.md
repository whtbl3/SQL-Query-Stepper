# Spec hình: area:serving (bản 2, 2026-12-05)

Viết lại theo cách đã duyệt cho Modeling và Foundations: mỗi hình đi theo **thứ tự dẫn dắt của
nguồn uy tín** (thứ tự bước, cấu trúc hình), dùng dữ liệu và lời của Chalkline, không chép chữ hay
ảnh của nguồn. Mỗi mục ghi "Dẫn dắt theo". Bản 1 có số không khớp bài đọc (ví dụ tỷ lệ 3.0% /
1.27%); bản này lấy số theo bài đọc.

Luật chung: nhãn trong hình bằng tiếng Anh; số lấy từ bài đọc (`system_content_serving.py`); số thêm
vào gắn nhãn nhỏ "illustrative". Bảng hiện dòng dữ liệu thật. Mũi tên là đường nối thật. Desktop
only, vùng hình khoảng 712px, các bước xếp dọc. Giá trị trong ô không xuống dòng. Khi tích hợp:
thêm 5 tên vào `FIGURES` trong `scripts/build_system.py`.

## sv-semantic-layer

- Chủ đề: semantic-layer.
- Dẫn dắt theo: dbt Docs "dbt Semantic Layer"
  (https://docs.getdbt.com/docs/use-dbt-semantic-layer/dbt-sl): vấn đề là logic bị viết lặp ở
  từng công cụ; định nghĩa metric một lần trên model, Semantic Layer tự lo join; các công cụ phía
  sau dùng chung định nghĩa. Cube "Getting started with pre-aggregations"
  (https://docs.cube.dev/docs/pre-aggregations/getting-started-pre-aggregations) cho thứ tự cụ
  thể: model dữ liệu → một câu hỏi viết dưới dạng measures + dimensions → hệ thống trả lời.
- Ý chính: ba công cụ ba công thức ra ba số; định nghĩa `revenue` một lần, công cụ chỉ hỏi
  "revenue by channel", Semantic Layer sinh SQL kèm join.
- Bố cục: ba khối xếp dọc.
  1. **Before: the formula lives in each tool.** Ba hộp cạnh nhau, mỗi hộp một dòng công thức
     ngắn và một con số tháng 3:
     Power BI (DAX) `SUM(gross_amount)` → 4.20B · Superset (SQL) `SUM(net_amount) + shipping` →
     4.05B · notebook (pandas) `df.net_amount.sum() − returns` → 3.90B. Công thức và từng số
     illustrative; nhãn chung tô cảnh báo "March: numbers differ by 300 million VND" (số trong bài).
  2. **Define once.** Một khung `semantic layer` với ba phần như bài đọc:
     `metric revenue: sum of net_amount, excluding shipping, minus returns, by order date` ·
     `dimensions: date, product, channel, city` ·
     `relationship: fact_order_line → dim_customer on customer_key`.
  3. **Tools ask, the layer writes SQL.** Ba hộp công cụ cùng gửi một dòng
     `revenue by channel, March` vào khung semantic layer (ba đường nối riêng, không chụm). Từ khung
     đi xuống một khối SQL sinh ra (SELECT channel, SUM(net_amount) … JOIN … WHERE order_date in
     March … GROUP BY channel) rồi tới `warehouse`. Kết quả quay về: ba công cụ cùng một số
     (illustrative), tô màu đúng.
- Caption vi: "Trước: mỗi công cụ một công thức, tháng 3 lệch 300 triệu. Sau: định nghĩa một lần, công cụ chỉ hỏi và Semantic Layer viết SQL."
- Caption en: "Before: one formula per tool, 300 million apart in March. After: define once; tools only ask and the semantic layer writes the SQL."

## sv-ratio-of-sums

- Chủ đề: metric-definition.
- Dẫn dắt theo: Kimball "Additive, Semi-Additive, and Non-Additive Facts"
  (https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/additive-semi-additive-non-additive-fact/):
  tỷ lệ không cộng được, lưu tử và mẫu cộng được rồi chia ở bước cuối; dbt Docs "Ratio metrics"
  (https://docs.getdbt.com/docs/build/ratio): metric ratio khai báo riêng numerator và denominator.
  Thứ tự: bảng số theo ngày → hai cách tính tháng → định nghĩa ratio.
- Ý chính: tháng ngày nào cũng đúng vẫn ra số tháng sai nếu lấy trung bình tỷ lệ ngày: 3.1% so với
  2.4% (số trong bài).
- Bố cục: ba khối xếp dọc.
  1. **Daily rows.** Bảng 3 dòng: kind | days | sessions per day | orders per day | daily rate.
     - sale day | 2 | 80,000 | 800 | 1.0%
     - ordinary day | 29 | 10,000 | 320 | 3.2%
     - month | 31 | 450,000 total | 10,880 total | ?
     (số ngày và số phiên/đơn illustrative, chọn để ra đúng 3.1% và 2.4% như bài đọc.)
  2. **Two ways to fill the month row.** Hai dòng tính, thẳng hàng:
     - "average of daily rates": (2 × 1.0% + 29 × 3.2%) / 31 = 3.1% ✗ (tô cảnh báo), nhãn
       "every day gets the same weight".
     - "total orders / total sessions": 10,880 / 450,000 = 2.4% ✓ (tô màu đúng), nhãn "what
       accounting computes".
  3. **Define the ratio, not the result.** Khối YAML ngắn kiểu dbt: `name: conversion_rate`,
     `type: ratio`, `numerator: orders`, `denominator: sessions`. Nhãn "both are summed at the level
     the user picks, then divided". Bên cạnh một ô nhỏ "distinct counts: C-1077 buys on 3 days →
     daily buyers add to 3, monthly distinct buyers = 1" (C-1077 illustrative, ý theo bài đọc).
- Caption vi: "Trung bình 31 tỷ lệ ngày cho 3.1%, tổng đơn chia tổng phiên cho 2.4%; định nghĩa tử và mẫu để công cụ cộng trước rồi mới chia."
- Caption en: "Averaging 31 daily rates gives 3.1%, total orders over total sessions gives 2.4%; define numerator and denominator so tools sum first and divide last."

## sv-import-vs-direct

- Chủ đề: bi-tools.
- Dẫn dắt theo: Microsoft Learn "Semantic model modes in the Power BI service"
  (https://learn.microsoft.com/en-us/power-bi/connect-data/service-dataset-modes-understand):
  ba mục theo thứ tự Import mode (dữ liệu nạp vào bộ nhớ, nhanh, mới tới lần refresh cuối) →
  DirectQuery mode (model chỉ có metadata, mỗi lần dùng gửi query về nguồn) → Composite mode (đặt
  chế độ cho từng bảng: Import, DirectQuery hoặc Dual).
- Ý chính: import nhanh nhưng dừng ở lần refresh; DirectQuery mới nhưng mỗi lần mở là 12 query;
  composite import lịch sử, query trực tiếp bảng hôm nay.
- Bố cục: ba làn xếp dọc, cùng một cấu trúc: `warehouse` → model trong BI → report, kèm một dòng
  "at 15:00 operations sees …".
  1. **Import.** Mũi tên "scheduled refresh 06:00" từ warehouse vào hộp "model: data in memory".
     Report đọc từ model, nhãn "opens instantly". Dòng kết quả: "at 15:00: numbers stop at 06:00"
     (tô cảnh báo). Nhãn nhỏ "max 8 refreshes/day shared, 48 Premium".
  2. **DirectQuery.** Hộp "model: metadata only". Từ report, 12 đường mảnh "12 charts = 12 queries
     per open" đi qua model xuống warehouse. Dòng kết quả: "fresh at 15:00; 60 people × a few opens
     a day → bill doubled" (tô cảnh báo).
  3. **Composite.** Model chia hai bảng: `orders_history` (Import, refresh 06:00) và
     `orders_today` (DirectQuery, small table). Chỉ bảng hôm nay có đường query xuống warehouse.
     Dòng kết quả: "fast history, fresh today" (tô màu đúng). Kích thước "small" theo bài đọc,
     không ghi số.
- Caption vi: "Import nhanh nhưng dừng ở lần refresh 06:00; DirectQuery mới nhưng mỗi lần mở là 12 query; composite import lịch sử và chỉ query trực tiếp bảng hôm nay."
- Caption en: "Import is fast but stops at the 06:00 refresh; DirectQuery is fresh but every open sends 12 queries; composite imports history and queries only today live."

## sv-reverse-etl

- Chủ đề: reverse-etl.
- Dẫn dắt theo: Hightouch Docs "Syncs overview" (https://docs.hightouch.com/syncs/overview):
  model trong warehouse có primary key → sync (mode, mapping, schedule) → change data capture so
  kết quả hiện tại với lần chạy trước, chỉ gửi dòng added, changed, removed; lần đầu thêm mọi dòng,
  các lần sau gửi ít hơn nhiều.
- Ý chính: sync so với lần trước và chỉ gửi phần đổi; khách không còn rủi ro phải được gỡ khỏi
  danh sách.
- Bố cục: ba khối xếp dọc.
  1. **Model and sync.** Trái: `warehouse` với model `at_risk_customers` (primary key
     `customer_id`; "≥ 3 orders, no order in 60 days", bài đọc). Phải: thẻ sync ba dòng:
     `mode: upsert` · `mapping: customer_id → contact id, email → email` · `schedule: after the dbt
     run`. Đường nối model → sync → `email tool`.
  2. **Compare with the previous run.** Hai bảng cạnh nhau, cột customer_id | email
     (giá trị illustrative, dạng `lan@…`):
     previous run: C-101 · C-102 (old email) · C-103 · C-104;
     current run: C-101 · C-102 (new email) · C-105.
     Cột giữa là kết quả so sánh, mỗi dòng một nhãn màu: C-105 "+ added", C-102 "~ changed
     (email)", C-103 "− removed", C-104 "− removed (bought again)", C-101 "= unchanged, not sent".
  3. **What reaches the destination.** Ba đường từ cột kết quả sang `email tool`: "+ add to list",
     "~ update contact", "− remove from win-back list" (dòng này tô nhấn, nhãn "skip it and they keep
     getting win-back emails", bài đọc). Một dòng đếm dưới cùng: "first run: 50,000 added · a later
     hour: about 200 changed rows sent, not 50,000" (số trong bài).
- Caption vi: "Sync so kết quả với lần chạy trước và chỉ gửi dòng thêm, đổi, bỏ; dòng bỏ phải được gỡ ở đích, nếu không khách vẫn nhận email."
- Caption en: "The sync compares with the previous run and sends only added, changed and removed rows; removed rows must leave the destination list too."

## sv-cache-layers

- Chủ đề: cache-preaggregation.
- Dẫn dắt theo: ba tài liệu, mỗi làn theo tài liệu của nó:
  Snowflake "Using persisted query results"
  (https://docs.snowflake.com/en/user-guide/querying-persisted-results): kết quả giữ 24 giờ, chỉ
  dùng lại khi query giống hệt và dữ liệu bảng không đổi; PostgreSQL "Materialized Views"
  (https://www.postgresql.org/docs/current/rules-materializedviews.html): view lưu kết quả, không tự
  cập nhật, phải gọi REFRESH; Cube "Getting started with pre-aggregations"
  (https://docs.cube.dev/docs/pre-aggregations/getting-started-pre-aggregations): một query hay chạy
  → khai báo pre-aggregation → lần sau Cube trả lời từ bảng tóm tắt. Bài đọc trình bày ba tầng
  riêng rẽ, nên hình vẽ ba làn song song, không vẽ thành một chuỗi giả.
- Ý chính: 60 người mở cùng một dashboard làm kho quét 10 triệu dòng 60 lần để ra cùng 4,000 dòng;
  mỗi tầng cache giữ kết quả, và mỗi tầng có một điều kiện khiến số bị cũ.
- Bố cục: ba khối xếp dọc.
  1. **The repeated query.** `fact_order_line` (2 years, ≈ 10M rows) → mũi tên dày "scan" → bảng
     kết quả "≈ 4,000 rows (730 days × 5 channels)". Bên trái 60 chấm người với nhãn "60 opens at
     08:00 → 60 identical scans, 15 s each" (số trong bài).
  2. **Three places to keep the result.** Ba làn, mỗi làn bốn ô cùng hàng: kept where · reused when
     · refreshed by · stale when.
     - warehouse result cache: "in the warehouse, 24 h" · "query identical and table data
       unchanged" · "automatic" · "never stale, but misses after any data change".
     - materialized view: "a table holding the 4,000 rows" · "every query on the view" ·
       "REFRESH MATERIALIZED VIEW" · "until the next refresh".
     - semantic-layer pre-aggregation: "summary table built by Cube" · "Cube matches the query to
       it (aggregate awareness)" · "refresh rule of the pre-aggregation" · "until it is rebuilt".
  3. **The stale trap.** Một trục thời gian buổi sáng: "dbt run" (đoạn dài hơn thường, nhãn "late")
     và "view refresh" chạy trước khi dbt xong (tô cảnh báo), nhãn "dashboard misses yesterday, nobody
     knows". Dưới, trục sửa: "dbt run" → "refresh as the pipeline's last step" → dashboard có nhãn
     "updated at …" (tô màu đúng). Giờ cụ thể illustrative.
- Caption vi: "60 lần mở là 60 lần quét cùng một kết quả; ba tầng cache đều giữ được kết quả, nhưng refresh phải chạy sau pipeline và dashboard phải ghi cập nhật lúc nào."
- Caption en: "60 opens mean 60 scans for the same result; any of three layers can keep it, but the refresh must follow the pipeline and the dashboard must say when it was updated."
