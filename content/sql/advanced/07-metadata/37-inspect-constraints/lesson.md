---
schema_version: 1
id: sql-advanced-inspect-constraints
title: Kiểm kê khóa và các cột tham gia ràng buộc
description: Đọc khóa ghép theo thứ tự và JOIN metadata bằng đủ tên catalog, schema
  và constraint.
order: 2
estimated_minutes: 22
time_breakdown:
  reading: 20
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-37
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-metadata
status: published
---

# Kiểm kê khóa và các cột tham gia ràng buộc

Bạn cần ghép một bảng chi tiết với bảng cha. Cả hai có nhiều cột trông giống mã. Hãy đọc cột nào thuộc khóa, rồi đối chiếu từng vị trí của khóa ngoại với khóa được tham chiếu. Bước đó đặc biệt cần thiết khi quan hệ dùng hai cột trở lên.

## Tìm cột của khóa chính và khóa duy nhất

Một dòng trong `table_constraints` mô tả ràng buộc. Nếu khóa có hai cột, ta cần hai dòng `key_column_usage` để biết thứ tự của cả hai cột. Truy vấn ghép hai loại thông tin đó bằng danh tính ràng buộc và bảng sở hữu nó.

```sql
SELECT tc.table_schema, tc.table_name, tc.constraint_name,
       tc.constraint_type, kcu.column_name, kcu.ordinal_position
FROM information_schema.table_constraints AS tc
JOIN information_schema.key_column_usage AS kcu
  ON kcu.constraint_catalog = tc.constraint_catalog
 AND kcu.constraint_schema = tc.constraint_schema
 AND kcu.constraint_name = tc.constraint_name
 AND kcu.table_catalog = tc.table_catalog
 AND kcu.table_schema = tc.table_schema
 AND kcu.table_name = tc.table_name
WHERE tc.table_schema = 'public'
  AND tc.constraint_type IN ('PRIMARY KEY', 'UNIQUE')
ORDER BY tc.table_name, tc.constraint_name, kcu.ordinal_position;
```

Ví dụ khóa `(order_id, line_number)` sẽ có hai dòng sau khi ghép. Dòng thứ nhất mang `order_id` ở vị trí 1, dòng thứ hai mang `line_number` ở vị trí 2. Đọc cả hai dòng cùng nhau để khôi phục định nghĩa. Chỉ lấy tên ràng buộc hoặc cố chọn một dòng bằng `DISTINCT` sẽ bỏ mất thông tin về cột thứ hai.

![Một ràng buộc khóa ghép tạo hai dòng metadata. Thứ tự cho biết cột nào đứng trước.](/images/lessons/sql-advanced-37-inspect-constraints.svg)

Lý do truy vấn so cả schema và tên bảng là để một tên ràng buộc xuất hiện ở nhiều bảng vẫn được nối đúng chỗ. Nếu truy vấn chưa thấy bảng mong muốn, xác nhận schema và quyền của phiên trước. Khi bài toán chuyển sang khóa ngoại, ngoài danh sách cột ta còn cần biết từng vị trí ở phía con đi với cột nào ở phía cha.

## Đọc khóa ngoại cần ghép đúng từng cặp cột

Danh sách cột con và danh sách cột cha không nên được ghép bằng một tích mọi tổ hợp. Cần dùng metadata về vị trí tương ứng, hoặc dùng pg_catalog cùng các mảng cột của constraint để dựng đúng cặp. Một khóa hai cột cần hai cặp đúng, không phải bốn cặp.

Nếu mục tiêu chỉ là đọc định nghĩa để kiểm tra thủ công trong PostgreSQL, pg_get_constraintdef cùng pg_constraint có thể hữu ích hơn một JOIN metadata quá phức tạp. Khi xây công cụ tự động, phải xử lý khóa ghép, schema và quyền một cách có chủ ý.

Trong dữ liệu Chalkline, một khoản hoàn tiền dùng cặp (`order_id`, `refund_of_payment_id`) để trỏ về (`order_id`, `payment_id`). Với cặp (101, 7), cần tìm khoản thanh toán số 7 **của đơn 101**. Nếu đọc nhầm `ordinal_position` và ghép `refund_of_payment_id` sang `order_id`, câu đối chiếu sẽ tìm đơn mang mã 7 và bỏ sai ý nghĩa khóa.

## Một kết quả kiểm kê nên trả lời điều gì?

Với mỗi khóa, lưu đủ bảng, tên constraint, loại và thứ tự cột. Với FK, còn cần bảng/cột đích và chính sách UPDATE/DELETE. Thông tin này giúp đánh giá đường JOIN và hậu quả của việc ghi hoặc xóa.

Ví dụ hàng kiểm kê của khóa `items_pkey` cần cho thấy cùng một constraint có `order_id` ở vị trí 1 và `line_number` ở vị trí 2. Hai hàng này cho người đọc biết `WHERE` `order_id` = 101 có thể sửa nhiều dòng. Để sửa riêng dòng 2, thêm điều kiện `line_number` = 2.

## key_column_usage và vị trí cột

### Dựng lại định nghĩa khóa từ các dòng metadata

Đọc hai dòng có cùng tên ràng buộc như một định nghĩa. Vị trí 1 là `order_id`, vị trí 2 là line_number. Cặp (101, 2) xác định một dòng, còn riêng 101 có thể trùng trên nhiều dòng hàng. Khi `JOIN` bảng siêu dữ liệu chỉ theo constraint_name, cùng tên ở schema hoặc bảng khác có thể ghép nhầm. Hãy xem số dòng mỗi ràng buộc và giữ các cột catalog, schema và bảng cho điều kiện nối.

Với khóa ngoại ghép, đọc cột nguồn và cột đích theo cặp tương ứng. Thứ tự trong khóa nguồn có thể khác thứ tự của bảng đích. Dùng vị trí trong ràng buộc đích thay vì lấy thứ tự vật lý của cột. Nếu không thấy điều kiện `CHECK` trong key_column_usage, đọc nơi lưu biểu thức `CHECK`, vì bảng này mô tả thành phần của khóa chứ không đưa ra mọi quy tắc nghiệp vụ.

## Ghi nhớ

Metadata cũng cần cardinality và khóa JOIN đúng như dữ liệu nghiệp vụ. Một truy vấn kiểm kê chạy được nhưng nhân các cột khóa thành mọi tổ hợp sẽ tạo sơ đồ quan hệ sai.

## Đọc thêm

[PostgreSQL 16: Key column usage](https://www.postgresql.org/docs/16/infoschema-key-column-usage.html)
