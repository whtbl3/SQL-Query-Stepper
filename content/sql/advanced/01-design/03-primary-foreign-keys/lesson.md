---
schema_version: 1
id: sql-advanced-primary-foreign-keys
title: PRIMARY KEY, FOREIGN KEY và quan hệ
description: Dùng khóa để định danh và bảo vệ tham chiếu; phân biệt khóa ngoại với
  ràng buộc duy nhất.
order: 3
estimated_minutes: 28
time_breakdown:
  reading: 20
  practice: 6
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-03
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-create-table
status: published
---

# PRIMARY KEY, FOREIGN KEY và quan hệ

Bạn muốn ghi đơn 101 cho khách 1. PostgreSQL cần làm hai việc khác nhau là nhận ra mã đơn đã dùng hay chưa và kiểm tra khách 1 có tồn tại. Hãy tạo bảng khách trước, sau đó đọc hai điều kiện ấy trong định nghĩa bảng đơn. Khi thêm đơn thứ hai của cùng khách, dự đoán ràng buộc nào được kiểm tra.

Dùng cùng một phiên PostgreSQL thử nghiệm cho các đoạn tạo bảng và đổi mã khách bên dưới.

## Hai bảng và một tham chiếu

Tạo bảng khách trước để có chỗ tra mã khách. Trong bảng đơn, nhìn riêng `order_id` và `customer_id`. Với mỗi dòng sắp thêm, hãy hỏi mã đơn đã xuất hiện chưa, rồi hỏi mã khách có hồ sơ tương ứng không.

```sql
CREATE TEMP TABLE demo_customers (
    customer_id integer PRIMARY KEY,
    name text NOT NULL
);
CREATE TEMP TABLE demo_orders (
    order_id integer PRIMARY KEY,
    customer_id integer REFERENCES demo_customers(customer_id)
);
INSERT INTO demo_customers VALUES (1, 'Alex');
INSERT INTO demo_orders VALUES (101, 1), (102, 1), (103, NULL);
```

Khi thêm đơn 101, `PRIMARY KEY` kiểm tra số 101 trong bảng đơn và `REFERENCES` tìm số 1 trong bảng khách. Đơn 102 dùng mã đơn mới nên cũng hợp lệ. Nó trỏ lại khách 1, minh họa một khách có thể xuất hiện trong nhiều đơn. Nếu sửa đơn 102 thành **mã đơn 101**, lỗi sẽ đến từ khóa chính dù mã khách vẫn đúng. Nếu dùng **mã đơn 104 với mã khách 9**, khóa chính sẽ chấp nhận mã mới nhưng khóa ngoại sẽ chặn tham chiếu.

![Hai đơn dùng cùng mã khách 1 và đều có đích. Đơn 104 dùng mã 9, nhưng bảng khách không có mã đó.](/images/lessons/sql-advanced-03-primary-foreign-keys.svg)

Đơn 103 đi qua một trường hợp khác. `customer_id` là `NULL` và cột này cho phép thiếu giá trị, nên PostgreSQL không cần tìm một khách tương ứng. Để mọi đơn đều có khách, ta phải khai báo thêm `NOT NULL` trên chính cột đó. Quyết định này phụ thuộc cửa hàng có chấp nhận đơn vãng lai hay không.

## FOREIGN KEY và UNIQUE

### Hai đơn được dùng chung một mã khách, hai hồ sơ phụ thì sao?

Bảng đơn đã có hai dòng (101, 1) và (102, 1). Đọc chúng theo phía khách: cả hai đều tìm được hồ sơ 1. Nếu chương trình tích điểm chỉ cho phát một thẻ mỗi khách, bảng thẻ cần thêm UNIQUE(customer_id). Giả sử thẻ 201 đã thuộc khách 1. Dòng (202, 1) tìm được khách nên qua khóa ngoại, nhưng bị UNIQUE từ chối vì mã 1 đã dùng trong bảng thẻ.

| Dòng thứ hai | FOREIGN KEY | UNIQUE(customer_id) |
| --- | --- | --- |
| Đơn (102, 1) | Tìm thấy khách 1 | Bảng đơn không có quy tắc này |
| Thẻ (202, 1) | Tìm thấy khách 1 | Trùng với thẻ 201 |

Đơn vãng lai 103 cho thấy một lựa chọn khác. Nếu mọi thẻ đều phải thuộc một khách, cột customer_id ở bảng thẻ còn cần NOT NULL. Còn với bảng đơn lớn, truy vấn “tìm đơn của khách 1” có thể cần index trên demo_orders.customer_id. PostgreSQL không tự thêm index phía bảng con chỉ vì cột đó là khóa ngoại.

## PRIMARY KEY ghép

### Chọn khóa theo cách một món xuất hiện trong đơn

Đơn 101 có hai dòng cùng sản phẩm PEN. Dòng 1 lấy từ lô A với giá 5, dòng 2 lấy từ lô B với giá 4. Nếu khóa là (order_id, product_code), cả hai mang (101, 'PEN') và dòng thứ hai bị từ chối dù nghiệp vụ cho phép. Nếu khóa là (order_id, line_no), hai cặp (101, 1) và (101, 2) lưu được. Chọn theo nghĩa của một dòng hàng, rồi dùng đúng cặp khóa khi sửa giá của dòng 2.

## INSERT và ON UPDATE

### Thử dự đoán trước khi ghi

Quay lại bảng demo_customers. Khách 1 tên Alex và có hai đơn 101, 102. Một người khác cũng tên Alex, dùng mã 2. Dự đoán trước số hồ sơ tên Alex sau lệnh INSERT.

```sql
INSERT INTO demo_customers VALUES (2, 'Alex');
SELECT customer_id, name FROM demo_customers ORDER BY customer_id;
```

Kết quả có (1, 'Alex') và (2, 'Alex'). Khóa chính đặt trên customer_id, nên tên được phép lặp. Bây giờ thử đổi mã của khách 1 thành **7**, một mã chưa dùng. Chọn 7 để thấy đúng hành vi của khóa ngoại. Nếu chọn mã 2, câu UPDATE sẽ đụng khóa chính của hồ sơ Alex thứ hai. Chạy câu dưới đây riêng trong chế độ tự xác nhận của công cụ SQL.

```sql
UPDATE demo_customers
SET customer_id = 7
WHERE customer_id = 1;
```

PostgreSQL báo lỗi khóa ngoại. Nếu lệnh thành công, đơn 101 và 102 sẽ còn giữ mã 1 mà không tìm được hồ sơ đích. Vì khóa ngoại hiện tại dùng NO ACTION mặc định, cập nhật bị từ chối. Chạy SELECT trên demo_orders lúc này vẫn thấy hai đơn mang customer_id = 1 và đơn 103 mang NULL.

Để so với ON UPDATE CASCADE, đổi chính sách trên **bảng tạm của bài** rồi thử đúng lần đổi mã đó. Câu ALTER dưới đây thay khóa ngoại cũ bằng một khóa ngoại có cùng cột, cùng đích và thêm quy tắc cập nhật.

```sql
ALTER TABLE demo_orders
    DROP CONSTRAINT demo_orders_customer_id_fkey,
    ADD CONSTRAINT demo_orders_customer_id_fkey
        FOREIGN KEY (customer_id) REFERENCES demo_customers (customer_id)
        ON UPDATE CASCADE;

UPDATE demo_customers
SET customer_id = 7
WHERE customer_id = 1;

SELECT order_id, customer_id
FROM demo_orders
ORDER BY order_id;
```

| order_id | customer_id |
| ---: | ---: |
| 101 | 7 |
| 102 | 7 |
| 103 | NULL |

Đơn 101 và 102 theo hồ sơ từ mã 1 sang mã 7. Đơn 103 không trỏ vào mã 1 nên giữ nguyên. Hồ sơ Alex mã 2 cũng không đổi: quan hệ đi theo mã, không đi theo tên.

## SELECT

### Tìm đơn đang trỏ tới hồ sơ thiếu

Điều kiện `IS NOT NULL` bỏ đơn vãng lai trước. `NOT EXISTS` giữ đơn có mã nhưng tìm mã đó trong bảng khách không thấy.

```sql runnable
WITH customers(customer_id) AS (
    VALUES (1), 
           (2)
)
SELECT o.order_id FROM (VALUES (101,1),(102,9),(103,NULL),(104,3)) AS o(order_id,customer_id) WHERE o.customer_id IS NOT NULL AND NOT EXISTS (SELECT 1 FROM customers AS c WHERE c.customer_id=o.customer_id) ORDER BY o.order_id;
```

Câu truy vấn trả 102 và 104. Đơn 101 tìm được khách 1. Đơn 103 bị điều kiện `IS NOT NULL` loại ngay vì không cung cấp mã khách. Với hai đơn còn lại, mã 9 và 3 đều có giá trị nhưng không tìm được hồ sơ. Đây là hai dòng cần sửa hoặc đối soát trước khi thêm khóa ngoại vào dữ liệu cũ.

## Ghi nhớ

PRIMARY KEY trả lời “đây là dòng nào”; FOREIGN KEY trả lời “tham chiếu này có hợp lệ không”; UNIQUE và NOT NULL bổ sung những giới hạn riêng. Kết hợp chúng để biểu đạt đúng quan hệ, thay vì mong một loại khóa làm mọi việc.

## Đọc thêm

[PostgreSQL 16: Data definition](https://www.postgresql.org/docs/16/ddl.html)
