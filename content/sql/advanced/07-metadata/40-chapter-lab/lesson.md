---
schema_version: 1
id: sql-advanced-chapter-lab-40
title: "Đọc cấu trúc bảng từ metadata"
description: "Tìm cột bắt buộc và thứ tự khóa ghép trong catalog."
order: 5
estimated_minutes: 10
time_breakdown:
  reading: 3
  practice: 7
  quiz: 0
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-40
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-chapter-quiz-39
status: published
---

# Đọc cấu trúc bảng từ metadata

Mở một phiên PostgreSQL thử nghiệm riêng cho bài này để các bảng tạm được giữ giữa các bước.

Bạn nhận một bảng dòng hàng và cần viết câu cập nhật đúng từng dòng. Có hai cột số nguyên đứng cạnh nhau, nhưng tên cột chưa cho biết cột nào đủ để xác định duy nhất một dòng. Hãy tra định nghĩa PostgreSQL đã lưu trước khi đặt điều kiện `WHERE`.

## information_schema và pg_catalog

### Tìm cột bắt buộc và thứ tự cột trong khóa

```sql
CREATE TEMP TABLE lab_line_items (
  order_id int,
  line_no int,
  note text,
  PRIMARY KEY (order_id, line_no)
);

SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = (
  SELECT nspname FROM pg_namespace WHERE oid = pg_my_temp_schema()
)
AND table_name = 'lab_line_items'
ORDER BY ordinal_position;

SELECT k.ordinal_position, k.column_name
FROM information_schema.table_constraints AS t
JOIN information_schema.key_column_usage AS k
  ON k.constraint_catalog = t.constraint_catalog
 AND k.constraint_schema = t.constraint_schema
 AND k.constraint_name = t.constraint_name
 AND k.table_name = t.table_name
WHERE t.table_schema = (
  SELECT nspname FROM pg_namespace WHERE oid = pg_my_temp_schema()
)
AND t.table_name = 'lab_line_items'
AND t.constraint_type = 'PRIMARY KEY'
ORDER BY k.ordinal_position;
```

Ở kết quả đầu, `note` là cột duy nhất nhận `NULL`. Kết quả sau cho thấy khóa gồm `order_id` ở vị trí 1 và `line_no` ở vị trí 2. Các điều kiện theo schema đưa truy vấn về đúng bảng tạm trong phiên hiện tại, kể cả khi một schema khác có bảng trùng tên.

![Hai dòng đầu tạo khóa ghép. note có thể thiếu và không nằm trong khóa.](/images/lessons/sql-advanced-40-chapter-lab.svg)

Nếu đơn 101 có ba dòng hàng, `WHERE order_id = 101` có thể cập nhật cả ba. Viết điều kiện để cập nhật riêng dòng 2. Với kết quả metadata vừa đọc, ta cần cả `order_id = 101` và `line_no = 2`.

**Kết quả truy vấn khóa chính**

| ordinal_position | column_name |
| --- | --- |
| 1 | order_id |
| 2 | line_no |

## PRIMARY KEY đọc từ metadata

### Chuyển thông tin tra được thành điều kiện sửa một dòng

Kết quả columns cho thấy `order_id` và `line_no` đều bắt buộc, nhưng khả năng nhận `NULL` không đủ để kết luận đó là khóa. Kết quả thứ hai mới cho ta hai cột và vị trí trong khóa. Ghép hai mẩu thông tin này bằng tên cột khi đọc bằng mắt. Với đơn 101 có hai dòng, `WHERE` `order_id` = 101 chọn cả hai. Thêm AND `line_no` = 2 để khớp đúng cặp khóa cần sửa.

Thử lặp lại phần tra cứu trên bảng khác có khóa một cột. Phần câu truy vấn không đổi, nhưng nó chỉ trả một thành phần của khóa. Mục đích của bài là quyết định số điều kiện từ metadata thực tế thay vì từ quy ước tên cột.
