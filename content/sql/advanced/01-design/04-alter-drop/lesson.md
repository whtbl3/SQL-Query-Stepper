---
schema_version: 1
id: sql-advanced-alter-drop
title: ALTER TABLE và DROP TABLE có kiểm soát
description: Lập trình tự thay đổi cấu trúc có dữ liệu sẵn và kiểm tra dependency
  trước khi xóa.
order: 4
estimated_minutes: 17
time_breakdown:
  reading: 15
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-04
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-primary-foreign-keys
status: published
---

# ALTER TABLE và DROP TABLE có kiểm soát

Bảng khách đã có hồ sơ của Alex và ứng dụng muốn bắt đầu bắt buộc email. Hãy thử dự đoán giá trị của cột mới trên dòng Alex ở ngay sau `ADD COLUMN`. Dòng cũ đó quyết định ta cần điền dữ liệu ở bước nào trước khi đặt `NOT NULL`.

![Sau khi thêm email, hai bản ghi đều thiếu giá trị. Kiểm tra NOT NULL chỉ thành công khi tất cả dòng đã được điền.](/images/lessons/sql-advanced-04-alter-drop.svg)

## ALTER TABLE

### Thêm email bắt buộc cho bảng đã có dữ liệu

Dòng Alex đã tồn tại trước khi có cột email. Theo dòng ấy qua ba lệnh thay đổi bên dưới. Mỗi lệnh cần chuẩn bị được điều mà lệnh kế tiếp sẽ kiểm tra.

```sql
CREATE TEMP TABLE demo_customers (
    customer_id integer PRIMARY KEY,
    name text NOT NULL
);
INSERT INTO demo_customers VALUES (1, 'Alex');
ALTER TABLE demo_customers ADD COLUMN email text;
UPDATE demo_customers
SET email = 'alex@example.test'
WHERE customer_id = 1;
ALTER TABLE demo_customers ALTER COLUMN email SET NOT NULL;
```

### Đối chiếu trước khi siết ràng buộc

Thử riêng trên bảng tạm hai hồ sơ. Sau khi thêm email, điền khách 1 như trong ví dụ rồi thử `SET NOT NULL` trước lần điền thứ hai. Nếu đang trong transaction, đặt savepoint trước lần thử và quay lại savepoint sau lỗi để đọc tiếp. Trong phiên autocommit, câu ALTER thất bại và bảng vẫn đọc được. Đếm đúng số ô thiếu để tìm lý do.

| stage | remaining_null_emails | observation |
| --- | ---: | --- |
| ADD COLUMN | 2 | customer 1 and 2 have NULL |
| UPDATE customer 1 | 1 | customer 2 still has NULL |
| SET NOT NULL | 1 | SQLSTATE 23502, constraint not installed |
| UPDATE customer 2 | 0 | both rows ready for SET NOT NULL |

Sau `ADD COLUMN email text`, hồ sơ Alex vẫn còn, với email là `NULL`. Nếu chạy `SET NOT NULL` ngay lúc đó, PostgreSQL sẽ gặp dòng vi phạm và từ chối thay đổi. Vì vậy, câu `UPDATE` đi trước và điền một địa chỉ đã biết cho đúng hồ sơ số 1. Lúc chạy `SET NOT NULL`, dòng này đã đáp ứng yêu cầu. Từ đó, những lần ghi mới cũng phải đưa vào một email hợp lệ theo các ràng buộc của bảng.

Với nhiều hồ sơ hơn, bước điền dữ liệu cần dùng nguồn chính xác. Có thể đọc lại các dòng `WHERE email IS NULL` sau bước điền để biết hồ sơ nào vẫn cần xử lý. Nếu còn hồ sơ chưa có email, bảng có thể giữ cột tùy chọn trong giai đoạn chuyển tiếp. Sau khi xử lý dữ liệu cũ và cập nhật các nơi ghi mới, mới đến bước yêu cầu email cho toàn bảng.

## RENAME COLUMN

### Sửa tên cột mà báo cáo vẫn đọc được

Báo cáo cũ gửi `SELECT` name FROM `demo_customers`. Sau ALTER TABLE `demo_customers` RENAME COLUMN name TO `display_name`, dòng Alex vẫn còn nguyên, nhưng chính câu `SELECT` cũ sẽ lỗi vì name không còn là tên cột. Câu `SELECT` `display_name` FROM `demo_customers` đọc lại được Alex. So hai câu truy vấn để thấy lỗi nằm ở tên mà báo cáo gọi, không nằm ở dữ liệu.

## DROP và CASCADE khác nhau ở phạm vi tác động

DROP TABLE xóa đối tượng bảng cùng dữ liệu của nó. Mặc định, dependency có thể chặn việc xóa. CASCADE cho phép xóa các đối tượng phụ thuộc theo cơ chế của PostgreSQL; nó không phải lựa chọn “sửa lỗi” vô hại khi DROP bị từ chối.

Trước khi dùng CASCADE, liệt kê view, ràng buộc và đối tượng phụ thuộc sẽ bị tác động. IF EXISTS chỉ xử lý việc đối tượng không có; nó không chứng minh đang trỏ đúng database hoặc đúng bảng.

Hãy thử xác định quan hệ phụ thuộc trên một bảng tạm có view. Nếu chỉ thấy câu SQL của ứng dụng, bạn có thể bỏ sót một view vẫn đọc trực tiếp từ bảng cũ.

```sql
CREATE TEMP TABLE demo_retired_orders (order_id integer PRIMARY KEY);
CREATE TEMP VIEW demo_retired_report AS
SELECT order_id FROM demo_retired_orders;
-- DROP TABLE demo_retired_orders;  -- view still depends on this table
DROP VIEW demo_retired_report;
DROP TABLE demo_retired_orders;
```

Sau khi tạo bảng và view, chạy riêng câu `DROP TABLE` đang được chú thích để thấy trường hợp bị chặn. PostgreSQL chỉ ra view còn phụ thuộc bảng. Khi cả hai đối tượng đã ngừng dùng, xóa view trước rồi mới xóa bảng giúp thể hiện rõ phạm vi. Nếu view vẫn cần phục vụ báo cáo, bước tiếp theo là chuyển nó sang nguồn phù hợp trước khi gỡ bảng.

## Kiểm tra trước và sau thay đổi

Trước migration, đếm các dòng chưa đáp ứng quy tắc mới. Sau migration, thử cả một lần ghi hợp lệ lẫn một lần ghi vi phạm. Với bảng lớn, còn cần xét thời gian khóa và cách triển khai; một thao tác thành công tức thì trên bảng thử một dòng không dự đoán được chi phí của hệ thật.

Trước `SET NOT NULL`, `SELECT` `COUNT`(*) FROM `demo_customers` `WHERE` email IS `NULL` phải trả 0. Với hai khách mà chỉ khách 1 có email, phép đếm trả 1. Kiểm tra số dòng chung sẽ trả 2 trước lẫn sau lần điền đầu tiên, nên không phát hiện được hồ sơ khách 2 còn thiếu.

## ALTER TABLE

### Đưa bảng đã có khách qua một lần thay đổi

Hình dung còn hai hồ sơ trong bảng lúc triển khai. Sau khi thêm cột email cho phép trống, cả hai dòng cũ đều có `NULL` vì ta chưa có địa chỉ cho họ. Điền địa chỉ cho khách 1 chỉ mới thay đổi một phần dữ liệu. Nếu dừng tại đó và chạy SET `NOT NULL`, PostgreSQL còn gặp khách 2 có email `NULL` nên từ chối thay đổi ràng buộc. Phép kiểm tra này xét trạng thái bảng hiện tại bên cạnh những lần ghi sẽ đến sau.

Do đó cần xác định nguồn để điền, rồi nhìn vào số dòng còn thiếu để quyết định đã đến lúc siết ràng buộc chưa. Nếu ứng dụng cũ còn tạo khách mà không gửi email, hai lần kiểm tra liên tiếp có thể khác nhau vì có bản ghi mới xuất hiện giữa chúng. Hãy cho đường ghi bắt đầu gửi email, xử lý các bản ghi chưa có địa chỉ và chạy lại kiểm tra trước khi siết. Nếu email thực sự không tồn tại ở một nhóm khách, nhóm đó cần một quy tắc nghiệp vụ chấp nhận dữ liệu thiếu.

## Ghi nhớ

Một thay đổi cấu trúc hoàn chỉnh bao gồm dữ liệu hiện có, các lần ghi tiếp theo và những người dùng cấu trúc ấy. Cú pháp chỉ là một bước trong quá trình đó.

## Đọc thêm

[PostgreSQL 16: Data definition](https://www.postgresql.org/docs/16/ddl.html)
