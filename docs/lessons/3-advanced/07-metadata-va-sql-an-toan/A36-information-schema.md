# information_schema: database tự mô tả chính nó

*4 phút đọc*

Bạn vừa chuyển sang một nhóm mới, và được giao một database có hai trăm bảng mà không có tài liệu nào đi kèm. Bảng nào chứa thông tin khách hàng? Cột nào lưu ngày tháng? Bảng đơn hàng nối với bảng nào? Bạn có thể mở từng bảng ra đoán, nhưng có một cách tốt hơn nhiều: **hỏi chính database**.

Mọi hệ quản trị đều ghi lại cấu trúc của chính nó: có những bảng nào, mỗi bảng có những cột nào, kiểu gì, ràng buộc gì. Thông tin đó gọi là **metadata**, "dữ liệu về dữ liệu", và chuẩn SQL đưa nó ra qua một tập hợp view có tên chung là `information_schema`. Bạn đọc chúng bằng đúng những câu `SELECT` mà bạn đã quen. Ở khóa Basic, bạn đã xem cấu trúc bảng bằng `DESCRIBE`, một lệnh chỉ có trên vài hệ; `information_schema` là cách làm việc đó trên hầu hết mọi hệ.

## Catalog, schema, bảng, cột

Các đối tượng trong database được sắp xếp theo nhiều tầng, giống như ổ đĩa, thư mục và tệp. Một **catalog** (thường chính là một database) chứa các **schema**; mỗi schema chứa các bảng và view; mỗi bảng chứa các cột. Trong môi trường học, mọi bảng của cửa hàng nằm trong schema `main` của catalog `memory`. Trên PostgreSQL, schema mặc định có tên là `public`; trên MySQL, schema và database là một.

## Có những bảng nào?

View `information_schema.tables` có một dòng cho mỗi bảng hay view:

```sql
SELECT table_catalog, table_schema, table_name, table_type
FROM information_schema.tables
WHERE table_schema = 'main'
ORDER BY table_name;
```

**Kết quả:**

| table_catalog | table_schema | table_name | table_type |
|---|---|---|---|
| memory | main | categories | BASE TABLE |
| memory | main | customers | BASE TABLE |
| memory | main | departments | BASE TABLE |
| memory | main | employees | BASE TABLE |
| memory | main | months | BASE TABLE |
| memory | main | order_items | BASE TABLE |
| memory | main | orders | BASE TABLE |
| memory | main | products | BASE TABLE |
| memory | main | reviews | BASE TABLE |
| memory | main | suppliers | BASE TABLE |

Mười bảng của cửa hàng, tất cả đều là `BASE TABLE`, tức bảng thật chứa dữ liệu. Một view cũng có một dòng trong `information_schema.tables`, với `table_type` là `VIEW`; bạn sẽ thấy điều đó ở Bài 2.

Hãy luôn lọc theo schema. Trên nhiều hệ, như PostgreSQL, `information_schema.tables` còn liệt kê hàng trăm bảng hệ thống thuộc các schema khác; câu truy vấn không có điều kiện `table_schema` sẽ cho bạn một danh sách rất dài và rất khó đọc.

## Mỗi bảng có những cột nào?

View `information_schema.columns` có một dòng cho mỗi cột của mỗi bảng:

```sql
SELECT column_name, ordinal_position, data_type, is_nullable, column_default
FROM information_schema.columns
WHERE table_schema = 'main' AND table_name = 'orders'
ORDER BY ordinal_position;
```

**Kết quả:**

| column_name | ordinal_position | data_type | is_nullable | column_default |
|---|---|---|---|---|
| order_id | 1 | INTEGER | NO | NULL |
| customer_id | 2 | INTEGER | NO | NULL |
| employee_id | 3 | INTEGER | YES | NULL |
| order_date | 4 | DATE | NO | NULL |
| delivered_date | 5 | DATE | YES | NULL |
| status | 6 | VARCHAR | NO | NULL |
| payment_method | 7 | VARCHAR | NO | NULL |
| total_amount | 8 | INTEGER | YES | NULL |

`ordinal_position` là thứ tự của cột trong bảng. `is_nullable` là `'NO'` với những cột có `NOT NULL` và `'YES'` với những cột còn lại: đúng như thiết kế, `delivered_date`, `employee_id` và `total_amount` được phép để trống. `column_default` là giá trị mặc định, ở đây không cột nào có. Đây chính là những gì `DESCRIBE orders` cho bạn thấy, nhưng dưới dạng một bảng mà bạn có thể lọc, nối và gộp nhóm như mọi bảng khác.

## Câu lệnh được xử lý như thế nào?

Sức mạnh thật của `information_schema` là bạn có thể **truy vấn** nó. Hãy trả lời câu hỏi: "cột `customer_id` xuất hiện trong những bảng nào, và mỗi bảng đó có bao nhiêu cột?"

**Bước 1 – Tìm cột theo tên.** Lọc `information_schema.columns` theo tên cột, trên mọi bảng của schema:

**Kết quả:**

| table_name | column_name | data_type |
|---|---|---|
| customers | customer_id | INTEGER |
| orders | customer_id | INTEGER |
| reviews | customer_id | INTEGER |

**Bước 2 – Đếm số cột của mọi bảng.** Gộp nhóm `information_schema.columns` theo bảng, như gộp nhóm bất kỳ bảng nào:

**Kết quả:**

| table_name | so_cot |
|---|---|
| categories | 3 |
| customers | 6 |
| departments | 3 |
| employees | 9 |
| months | 4 |
| order_items | 4 |
| orders | 8 |
| products | 6 |
| reviews | 6 |
| suppliers | 5 |

**Bước 3 – Kết hợp.** Dùng kết quả bước 1 làm điều kiện cho bước 2, bằng một truy vấn con:

**Kết quả:**

| table_name | so_cot |
|---|---|
| customers | 6 |
| orders | 8 |
| reviews | 6 |

Ba bảng có cột `customer_id`: `customers`, nơi nó là khóa chính, và `orders`, `reviews`, nơi nó trỏ tới khách hàng. Không có gì đặc biệt trong cách xử lý: `information_schema.columns` là một view, và mọi kỹ thuật bạn đã học, từ `WHERE`, `GROUP BY` tới truy vấn con, đều dùng được với nó.

## Các ràng buộc

View `information_schema.table_constraints` liệt kê ràng buộc của mỗi bảng, kèm tên và loại:

```sql
SELECT constraint_name, constraint_type
FROM information_schema.table_constraints
WHERE table_schema = 'main' AND table_name = 'order_items'
ORDER BY constraint_type, constraint_name;
```

**Kết quả:**

| constraint_name | constraint_type |
|---|---|
| order_items_order_id_not_null | CHECK |
| order_items_product_id_not_null | CHECK |
| order_items_quantity_not_null | CHECK |
| order_items_unit_price_not_null | CHECK |
| order_items_order_id_order_id_fkey | FOREIGN KEY |
| order_items_product_id_product_id_fkey | FOREIGN KEY |
| order_items_order_id_product_id_pkey | PRIMARY KEY |

Bảng `order_items` có một khóa chính, hai khóa ngoại, và bốn ràng buộc loại `CHECK`. Bốn ràng buộc `CHECK` này thực ra là bốn `NOT NULL`: môi trường học biểu diễn mỗi `NOT NULL` như một điều kiện `cột IS NOT NULL`. Không phải hệ nào cũng làm vậy; PostgreSQL chẳng hạn không đưa `NOT NULL` vào view này, mà chỉ thể hiện nó qua cột `is_nullable` của `information_schema.columns`. Bài A37 sẽ cho thấy cách đọc từ đây xem khóa chính gồm những cột nào, và khóa ngoại trỏ tới đâu.

Tên ràng buộc, như `order_items_order_id_product_id_pkey`, do hệ quản trị tự đặt khi bạn không đặt tên. Đó là lý do bài A17 khuyên đặt tên cho các ràng buộc quan trọng bằng `CONSTRAINT tên`: tên đó sẽ hiện ra ở đây, và trong mọi thông báo lỗi.

> **Trên các hệ khác.** `information_schema` có trên PostgreSQL, MySQL, SQL Server, và môi trường học, với các view `tables`, `columns`, `table_constraints`, `key_column_usage`, `referential_constraints` mà bạn dùng trong chương này; chi tiết từng hệ có khác nhau đôi chút. Oracle thì không có `information_schema`, mà có các view riêng như `ALL_TABLES` và `ALL_TAB_COLUMNS`. Ngoài ra, mỗi hệ còn có danh mục hệ thống riêng, chi tiết hơn: `pg_catalog` của PostgreSQL, các bảng `sys.` của SQL Server, `sqlite_master` của SQLite, cùng những lệnh tiện lợi như `\d` của công cụ `psql` hay `SHOW TABLES` của MySQL. Những câu truy vấn trên `information_schema` là thứ bạn mang theo được giữa các hệ.

## Kết luận

Database lưu cấu trúc của chính nó, và bạn đọc cấu trúc đó bằng SQL:

- metadata là dữ liệu về dữ liệu: bảng, cột, kiểu, ràng buộc; chuẩn SQL đưa nó ra qua các view của `information_schema`;
- các đối tượng được xếp theo tầng: catalog, schema, bảng, cột; hãy luôn lọc theo `table_schema`;
- `information_schema.tables` liệt kê bảng (`BASE TABLE`) và view (`VIEW`);
- `information_schema.columns` cho biết tên, thứ tự, kiểu, `is_nullable`, giá trị mặc định của từng cột;
- `information_schema.table_constraints` liệt kê ràng buộc; trong môi trường học, `NOT NULL` hiện ra dưới dạng `CHECK`;
- vì là view, `information_schema` dùng được với mọi kỹ thuật truy vấn: lọc, gộp nhóm, nối, truy vấn con.

## Quiz

### Câu 1

Metadata là gì?

- A. Dữ liệu đã bị xóa nhưng còn lưu lại
- B. Dữ liệu mô tả cấu trúc của database: bảng, cột, kiểu, ràng buộc
- C. Bản sao lưu của database
- D. Dữ liệu được nén

**Đáp án: B.** Metadata trả lời câu hỏi "database này được tổ chức thế nào", chứ không phải "database này chứa gì".

### Câu 2

Vì sao nên thêm `WHERE table_schema = 'main'` (hay `'public'` trên PostgreSQL) khi đọc `information_schema.tables`?

- A. Vì không có điều kiện đó, câu truy vấn báo lỗi
- B. Vì trên nhiều hệ, view này còn liệt kê các bảng hệ thống thuộc những schema khác
- C. Vì `information_schema` chỉ có một schema
- D. Vì điều kiện đó làm câu truy vấn chạy nhanh hơn

**Đáp án: B.** Lọc theo schema giữ lại đúng những bảng của ứng dụng.

### Câu 3

Câu truy vấn nào liệt kê các cột **được phép** `NULL` của bảng `customers`?

- A. `SELECT column_name FROM information_schema.columns WHERE table_name = 'customers' AND is_nullable = 'YES';`
- B. `SELECT column_name FROM customers WHERE column_name IS NULL;`
- C. `SELECT * FROM information_schema.tables WHERE table_name = 'customers';`
- D. `DESCRIBE information_schema.columns;`

**Đáp án: A.** B đọc dữ liệu của bảng `customers` và báo lỗi, vì bảng không có cột nào tên `column_name`; C chỉ có một dòng cho cả bảng.

### Câu 4

Trong môi trường học, bảng `orders` có 5 cột `NOT NULL`, một khóa chính và hai khóa ngoại. `information_schema.table_constraints` có bao nhiêu dòng loại `CHECK` cho bảng này?

- A. 0
- B. 2
- C. 5
- D. 8

**Đáp án: C.** Mỗi `NOT NULL` hiện ra như một ràng buộc `CHECK`. Trên PostgreSQL, câu trả lời sẽ là 0.

### Câu 5

Ưu điểm chính của `information_schema` so với lệnh `DESCRIBE` là gì?

- A. Nó chạy nhanh hơn
- B. Nó có trên hầu hết các hệ, và là các view có thể lọc, nối, gộp nhóm bằng SQL thông thường
- C. Nó cho phép sửa cấu trúc bảng
- D. Nó hiển thị cả dữ liệu của bảng

**Đáp án: B.** `information_schema` chỉ để đọc; muốn sửa cấu trúc, bạn vẫn dùng `ALTER TABLE`.

## Thực hành

### Bài 1. Tìm mọi cột ngày tháng

Bộ phận báo cáo muốn biết dữ liệu của cửa hàng có những mốc thời gian nào. Liệt kê mọi cột có kiểu `DATE` trong schema `main`, kèm tên bảng, sắp theo tên bảng rồi tên cột.

Gợi ý: lọc `information_schema.columns` theo `data_type`.

**Lời giải**

```sql
SELECT table_name, column_name
FROM information_schema.columns
WHERE table_schema = 'main' AND data_type = 'DATE'
ORDER BY table_name, column_name;
```

**Kết quả:**

| table_name | column_name |
|---|---|
| customers | joined_date |
| employees | hire_date |
| months | month_start |
| orders | delivered_date |
| orders | order_date |
| reviews | review_date |

Sáu cột ngày: ngày khách đăng ký, ngày nhân viên vào làm, tháng của bảng lịch, ngày đặt và ngày giao của đơn hàng, ngày đánh giá. Với một database lạ, câu truy vấn này là một trong những câu đầu tiên đáng chạy: nó cho bạn biết ngay dữ liệu "có lịch sử" ở những đâu.

### Bài 2. Bảng nào lớn nhất về số cột?

Tạo view `v_don_doanh_thu` gồm `order_id`, `customer_id`, `order_date`, `total_amount` của các đơn đã giao, rồi liệt kê các **bảng thật** (không tính view) của schema `main` cùng số cột của mỗi bảng, bảng nhiều cột nhất đứng đầu. Câu truy vấn phải bỏ qua view vừa tạo.

Gợi ý: nối `information_schema.tables` với `information_schema.columns` theo cả `table_schema` lẫn `table_name`, rồi lọc `table_type = 'BASE TABLE'`.

**Lời giải**

Trước hết, tạo view và kiểm tra rằng nó xuất hiện trong `information_schema.tables`:

```sql
CREATE VIEW v_don_doanh_thu AS
SELECT order_id, customer_id, order_date, total_amount
FROM orders
WHERE status = 'delivered';
```

✓ Lệnh chạy thành công.

```sql
SELECT table_name, table_type
FROM information_schema.tables
WHERE table_schema = 'main' AND table_type = 'VIEW';
```

**Kết quả:**

| table_name | table_type |
|---|---|
| v_don_doanh_thu | VIEW |

Giờ đếm cột của các bảng thật:

```sql
SELECT t.table_name, COUNT(*) AS so_cot
FROM information_schema.tables t
JOIN information_schema.columns c
  ON c.table_schema = t.table_schema AND c.table_name = t.table_name
WHERE t.table_schema = 'main' AND t.table_type = 'BASE TABLE'
GROUP BY t.table_name
ORDER BY so_cot DESC, t.table_name;
```

**Kết quả:**

| table_name | so_cot |
|---|---|
| employees | 9 |
| orders | 8 |
| customers | 6 |
| products | 6 |
| reviews | 6 |
| suppliers | 5 |
| months | 4 |
| order_items | 4 |
| categories | 3 |
| departments | 3 |

`employees` có nhiều cột nhất, 9 cột; `categories` và `departments` ít nhất, 3 cột. View `v_don_doanh_thu` cũng có các cột trong `information_schema.columns`, và chính phép nối với điều kiện `table_type = 'BASE TABLE'` đã loại nó ra. Nối theo cả schema lẫn tên bảng là một thói quen nên có: hai schema khác nhau có thể có hai bảng trùng tên.

### Bài 3. Tỉ lệ cột bắt buộc

Một cách nhanh để đánh giá mức độ "chặt chẽ" của thiết kế là đếm xem bao nhiêu cột bắt buộc phải có giá trị. Với mỗi bảng thật của schema `main`, hãy cho biết tổng số cột, số cột `NOT NULL`, và số cột được phép `NULL`.

Gợi ý: `SUM(CASE WHEN is_nullable = 'NO' THEN 1 ELSE 0 END)`.

**Lời giải**

```sql
SELECT c.table_name,
       COUNT(*) AS so_cot,
       SUM(CASE WHEN c.is_nullable = 'NO' THEN 1 ELSE 0 END) AS bat_buoc,
       SUM(CASE WHEN c.is_nullable = 'YES' THEN 1 ELSE 0 END) AS duoc_null
FROM information_schema.columns c
JOIN information_schema.tables t
  ON t.table_schema = c.table_schema AND t.table_name = c.table_name
WHERE c.table_schema = 'main' AND t.table_type = 'BASE TABLE'
GROUP BY c.table_name
ORDER BY c.table_name;
```

**Kết quả:**

| table_name | so_cot | bat_buoc | duoc_null |
|---|---|---|---|
| categories | 3 | 2 | 1 |
| customers | 6 | 3 | 3 |
| departments | 3 | 2 | 1 |
| employees | 9 | 5 | 4 |
| months | 4 | 4 | 0 |
| order_items | 4 | 4 | 0 |
| orders | 8 | 5 | 3 |
| products | 6 | 3 | 3 |
| reviews | 6 | 5 | 1 |
| suppliers | 5 | 2 | 3 |

`order_items` và `months` có mọi cột bắt buộc; `customers` có ba cột được phép `NULL` là email, số điện thoại và thành phố, đúng với những gì bạn đã gặp khi làm sạch dữ liệu khách hàng ở chương trước. Một cột được phép `NULL` không phải là lỗi thiết kế; nhưng mỗi cột như vậy là một câu hỏi đáng được trả lời: thiếu thông tin này thì có sao không?
