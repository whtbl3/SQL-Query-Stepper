---
schema_version: 1
id: sql-advanced-metadata
title: Đọc metadata của database
description: Dùng metadata để khám phá bảng, cột và kiểu mà không nhầm quyền nhìn
  thấy với danh sách mọi đối tượng đang tồn tại.
order: 1
estimated_minutes: 17
time_breakdown:
  reading: 15
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-36
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-view-contracts
status: published
---

# Đọc metadata của database

Bạn vừa nhận một database và cần tìm cột trạng thái, nhưng chưa biết các bảng nằm ở đâu. Hãy lấy danh sách bảng của một schema trước, rồi chọn một tên bảng và tra các cột của nó. Những truy vấn đó đọc thông tin về cấu trúc, nên chúng cũng giúp xác nhận cách tham chiếu bảng.

## Liệt kê các bảng trong một schema

Hãy tìm tên bảng trước, từ chính database mà bạn đang kết nối. Truy vấn bên dưới hỏi danh mục các đối tượng trong `public`, nên cần xác định đúng schema trước khi suy luận từ kết quả.

```sql
SELECT table_schema, table_name, table_type
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;
```

Mỗi dòng trả về cho biết một đối tượng hai thành phần là schema và tên, cùng loại của nó. Chẳng hạn nếu thấy `(public, orders, BASE TABLE)`, hãy dùng đúng `public` và `orders` khi truy vấn danh sách cột ở bước tiếp theo. Nếu thấy `VIEW` ở cột loại, bạn đang đọc định nghĩa qua một giao diện truy vấn. Bảng có thể ở một schema khác. Trên Chalkline, dữ liệu mẫu nằm trong `sales_orders_v1`, nên có thể thay `public` bằng schema đó để đối chiếu.

![Cùng tên orders có thể tồn tại ở hai schema. Tra cột theo đúng cặp schema và tên.](/images/lessons/sql-advanced-36-metadata.svg)

## Đi từ tên bảng đến các cột

Bây giờ dùng cặp schema và tên bảng vừa tìm làm điều kiện. Hãy chọn một cột số và một cột trạng thái trong kết quả, rồi đọc kiểu, khả năng nhận `NULL` và giá trị mặc định của từng cột.

```sql
SELECT column_name, data_type, is_nullable, column_default
FROM information_schema.columns
WHERE table_schema = 'public'
  AND table_name = 'orders'
ORDER BY ordinal_position;
```

`ordinal_position` đưa các dòng về thứ tự cột như khi định nghĩa bảng. Nếu `is_nullable` là `NO`, hãy dùng thông tin đó khi chuẩn bị thao tác ghi. Nếu `column_default` có biểu thức, ứng dụng có thể để database điền trong trường hợp phù hợp. Với một cột tiền kiểu `numeric`, `data_type` mới cho biết họ kiểu. Khi cần biết chính xác số chữ số phần lẻ, đọc thêm `numeric_scale` và `numeric_precision`.

## Schema không phải một bảng

Một database có thể có nhiều schema, mỗi schema chứa các đối tượng. Hai schema có thể cùng có bảng orders. Khi viết hoặc tra metadata, ghi rõ schema giúp tránh nhầm đối tượng. search_path ảnh hưởng việc tên không có schema được phân giải ra sao.

Nếu bộ kết quả hiện public.orders và sales_orders_v1.orders, hãy giữ cột `table_schema` bên cạnh `table_name` khi kiểm kê. `SELECT` từ thông tin cột với `table_name` = 'orders' sẽ gom kết quả của cả hai bảng nếu vai trò thấy cả hai. Đặt thêm `table_schema` = 'sales_orders_v1' để kiểm tra đúng bảng Chalkline cần dùng.

## Metadata và quyền truy cập

information_schema chỉ hiển thị các đối tượng phù hợp với quyền và quy tắc của các view metadata. Một kết quả rỗng có thể do không có bảng, schema sai hoặc role không nhìn thấy; không đủ để kết luận dữ liệu đã bị xóa.

pg_catalog cung cấp thông tin đặc thù PostgreSQL sâu hơn. information_schema hữu ích cho những câu hỏi chuẩn hóa, nhưng không phải mọi chi tiết index, storage hoặc tính năng riêng đều được biểu diễn đầy đủ ở đó.

Một ví dụ đối chiếu là chạy câu liệt kê bảng của schema sales_orders_v1 bằng tài khoản chủ sở hữu, rồi bằng tài khoản chỉ có quyền trên orders. Nếu lần thứ hai không thấy bảng payments, trước tiên kiểm tra quyền và kết nối đang dùng. Từ tập kết quả riêng của một vai trò không thể kết luận payments đã bị xóa.

## information_schema.columns

### Phân biệt bảng cùng tên trước khi viết truy vấn

Giả sử phía phát triển thấy hai dòng orders khi liệt kê bảng, một ở public và một ở sales_orders_v1. Nếu bỏ table_schema ở truy vấn columns, kết quả có thể trộn cả hai danh sách. Khi một cột xuất hiện hai lần, đó có thể là hai bảng cùng tên, chứ chưa phải metadata bị lặp. Giữ table_schema trong `SELECT` khi chẩn đoán, rồi đặt điều kiện schema đích trước khi đọc các cột.

Đọc thứ tự cột để kiểm tra dữ liệu xuất. Đọc data_type để biết vì sao so sánh ngày và văn bản cho kết quả khác. Đọc is_nullable để biết cột có thể chứa `NULL` theo định nghĩa. Không suy ra câu trả lời đó bằng việc xem vài dòng mẫu đều có dữ liệu. Nếu đối tượng mong đợi không hiện, xác nhận cơ sở dữ liệu, schema và quyền đang dùng trước khi kết luận bảng đã bị xóa.

## Ghi nhớ

Metadata giúp thay phỏng đoán bằng kiểm tra cấu trúc. Luôn ghi rõ database, schema, role và loại thông tin cần tìm trước khi diễn giải một kết quả kiểm kê.

## Đọc thêm

[PostgreSQL 16: Information schema](https://www.postgresql.org/docs/16/information-schema.html)
