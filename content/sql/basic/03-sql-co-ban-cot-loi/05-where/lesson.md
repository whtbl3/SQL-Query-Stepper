---
schema_version: 1
id: sql-basic-where
title: WHERE — Lọc dữ liệu theo điều kiện
description: 'Bài 05: WHERE — Lọc dữ liệu theo điều kiện; ví dụ trên Chalkline Store, PostgreSQL 16.'
order: 2
estimated_minutes: 35
time_breakdown:
  reading: 20
  practice: 10
  quiz: 5
dataset_id: sales_orders_v1
tables_used:
- customers
- products
- orders
columns_used:
  customers:
  - customer_id
  - name
  - email
  products:
  - product_id
  - unit_price
  orders:
  - order_id
  - customer_id
replaces_legacy_id: basic-06
supersedes_pilot_ids:
- sql-pilot-where
prerequisites:
- sql-basic-select-from
status: published
---

# WHERE — Lọc dữ liệu theo điều kiện

Ở Bài 04, bạn đã biết cách lấy tên và email từ bảng `customers`. Nhưng nếu chỉ muốn tìm khách hàng có tên `Alex Rivers`, chúng ta không cần xem toàn bộ danh sách. Hãy để PostgreSQL tìm giúp bằng **WHERE**.

## 1. WHERE chọn những dòng đáp ứng điều kiện

Quan sát bảng khách hàng:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Muốn tìm khách hàng tên `Alex Rivers`, viết:

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE name = 'Alex Rivers';
```

Trong ba khách hàng trên, những dòng phù hợp là:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |

`WHERE name = 'Alex Rivers'` có nghĩa là **chỉ chọn dòng có tên bằng Alex Rivers**. Khách hàng `Customer 4` không xuất hiện vì tên không khớp.

Chú ý: truy vấn trả về hai khách hàng cùng tên. Đó là hai người có mã định danh khác nhau, không phải một bản ghi bị lặp lỗi.

## 2. Những toán tử so sánh thường dùng

Ngoài dấu `=`, SQL còn có các toán tử:

| Toán tử | Ý nghĩa | Ví dụ |
| --- | --- | --- |
| `=` | Bằng | `unit_price = 40` |
| `<>` | Khác | `unit_price <> 40` |
| `>` | Lớn hơn | `unit_price > 40` |
| `<` | Nhỏ hơn | `unit_price < 40` |
| `>=` | Lớn hơn hoặc bằng | `unit_price >= 40` |
| `<=` | Nhỏ hơn hoặc bằng | `unit_price <= 40` |

Xem giá của sáu sản phẩm đầu tiên trong Chalkline Store:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |
| 5 | 10.00 |
| 6 | 20.00 |

Giả sử chúng ta muốn tìm các sản phẩm **có mã từ 1 đến 6** và giá **lớn hơn 40**:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1
  AND product_id <= 6
  AND unit_price > 40;
```

Kết quả trong nhóm sáu sản phẩm này:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 4 | 50.00 |

Sản phẩm số 3 có giá đúng bằng 40 nên không được chọn. Nếu điều kiện là `unit_price >= 40`, sản phẩm đó cũng sẽ xuất hiện. Phân biệt `>` với `>=` giúp bạn tránh bỏ sót những giá trị nằm đúng ở ranh giới.

## 3. AND — Các điều kiện phải cùng đúng

Trong ví dụ vừa rồi, chúng ta dùng `AND` để kết hợp nhiều điều kiện. Mỗi sản phẩm được giữ lại phải thỏa **tất cả** yêu cầu: mã không nhỏ hơn 1, mã không lớn hơn 6 và giá lớn hơn 40.

Hãy đổi yêu cầu: trong sáu sản phẩm đầu tiên, tìm sản phẩm có giá **từ 30 đến dưới 50**.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1
  AND product_id <= 6
  AND unit_price >= 30
  AND unit_price < 50;
```

Kết quả:

| product_id | unit_price |
| ---: | ---: |
| 2 | 30.00 |
| 3 | 40.00 |

Giá 30 được chọn vì điều kiện dùng `>= 30`; giá 50 không được chọn vì điều kiện dùng `< 50`.

## 4. OR — Chỉ cần một điều kiện đúng

Giờ hãy tìm các sản phẩm trong nhóm trên có giá **dưới 20 hoặc từ 50 trở lên**:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1
  AND product_id <= 6
  AND (unit_price < 20 OR unit_price >= 50);
```

Kết quả:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 4 | 50.00 |
| 5 | 10.00 |

`OR` cho phép một dòng được chọn khi **ít nhất một điều kiện đúng**. Sản phẩm số 5 có giá dưới 20; sản phẩm số 1 và 4 có giá từ 50 trở lên.

## 5. Dấu ngoặc giúp điều kiện không bị hiểu sai

Hãy đọc điều kiện sau:

```sql
WHERE customer_id = 1
   OR customer_id = 2
  AND order_id > 10
```

Trong SQL, `AND` được ưu tiên trước `OR`. Vì vậy, câu trên được hiểu là:

```sql
WHERE customer_id = 1
   OR (customer_id = 2 AND order_id > 10)
```

Mọi đơn hàng của khách hàng số 1 đều phù hợp, nhưng đơn hàng của khách hàng số 2 phải có mã lớn hơn 10.

Nếu bạn muốn **đơn hàng có mã lớn hơn 10 của một trong hai khách hàng**, hãy viết:

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE (customer_id = 1 OR customer_id = 2)
  AND order_id > 10;
```

Dấu ngoặc khiến điều kiện `order_id > 10` được áp dụng cho cả hai khách hàng. Đó là lý do một câu SQL viết đúng cú pháp vẫn có thể đưa ra kết quả sai ý muốn nếu bạn đặt điều kiện không đúng.

## 6. NOT — Phủ định điều kiện

`NOT` dùng để đảo ngược một điều kiện. Ví dụ:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE NOT (unit_price >= 40);
```

Với cột giá có giá trị xác định, câu SQL này chọn sản phẩm có giá dưới 40. Trong ví dụ đơn giản, bạn cũng có thể viết `unit_price < 40`.

Chúng ta thường dùng `NOT` khi muốn diễn đạt việc **không thỏa** một điều kiện, đặc biệt khi điều kiện đó phức tạp hơn một phép so sánh.

## 7. Tìm dữ liệu NULL bằng IS NULL

Ở Bài 03, chúng ta đã thấy email của hai khách hàng `Alex Rivers` là NULL. Hãy thử tìm những khách hàng chưa có email.

Cách viết dễ nhầm là:

```sql
WHERE email = NULL
```

Đây không phải cách đúng. NULL không phải một giá trị thông thường để so sánh bằng dấu `=`.

Hãy dùng:

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE email IS NULL;
```

Trong Chalkline Store, hai dòng có email NULL là:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |

Nếu muốn tìm những khách hàng **đã có email**, đổi thành `WHERE email IS NOT NULL`.

Tương tự, câu SQL sau tìm các đơn hàng không có mã khách hàng đăng ký:

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE customer_id IS NULL;
```

## 8. Không tìm thấy dòng nào có phải lỗi không?

Không nhất thiết. Nếu bạn yêu cầu một mức giá mà không sản phẩm nào đáp ứng, PostgreSQL có thể trả về kết quả rỗng. Điều đó đơn giản là không có dòng nào phù hợp với điều kiện.

Khi kết quả khác mong đợi, hãy kiểm tra xem bạn có dùng đúng dấu `>`, `>=`, `AND`, `OR` và dấu ngoặc hay chưa. Đừng chỉ kiểm tra câu SQL có chạy được; hãy kiểm tra xem nó có trả lời đúng câu hỏi của bạn không.

## Kết luận

`WHERE` giúp chọn dòng theo điều kiện. Dùng toán tử so sánh để kiểm tra giá trị, `AND` khi tất cả điều kiện phải đúng, `OR` khi chỉ cần một điều kiện đúng, `NOT` để phủ định và dấu ngoặc để làm rõ cách kết hợp. Đối với NULL, hãy dùng `IS NULL` hoặc `IS NOT NULL`.

Bài tiếp theo sẽ hướng dẫn **sắp xếp kết quả và chỉ lấy số dòng cần xem**.

## Nguồn tham khảo
- Alan Beaulieu, *Learning SQL*, 3rd ed., O’Reilly, 2020, Chương 4 (*Filtering*).
- Allen G. Taylor, *SQL For Dummies*, 9th ed., Wiley, 2019, phần `WHERE` và điều kiện tìm kiếm.
- [PostgreSQL 16 — SELECT](https://www.postgresql.org/docs/16/sql-select.html) và [Comparison Functions](https://www.postgresql.org/docs/16/functions-comparison.html).
