---
schema_version: 1
id: sql-intermediate-right-full-join
title: RIGHT JOIN và FULL OUTER JOIN
description: 'Bài 04: Giữ dòng ở bên phải hoặc cả hai phía; phân biệt không khớp.'
order: 4
estimated_minutes: 35
time_breakdown:
  reading: 20
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- customers
- orders
- categories
- products
columns_used:
  customers:
  - customer_id
  - name
  orders:
  - order_id
  - customer_id
  - status
  categories:
  - category_id
  - name
  products:
  - product_id
  - category_id
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-join-nhieu-bang
status: published
---

# RIGHT JOIN và FULL OUTER JOIN

Quản lý muốn ghi tên người đặt bên cạnh mỗi đơn, kể cả đơn thiếu mã khách. Sau đó, danh sách còn cần hiện cả khách chưa đặt đơn. Hãy dùng lại mẫu Explorer từ bài INNER JOIN để lần theo hai trường hợp ở hai phía phép nối.

## RIGHT JOIN và FULL OUTER JOIN trên sơ đồ Venn

Đặt `customers` bên trái (A) và `orders` bên phải (B). Điều kiện `ON` so hai mã khách. Alex có đơn 101 và 102, John có đơn 104. Maya chưa đặt đơn và đơn 103 thiếu mã khách.

![RIGHT JOIN giữ riêng đơn 103. FULL OUTER JOIN giữ thêm Maya. Ba đường ghép giống nhau ở cả hai trạng thái.](/images/lessons/sql-join-explorer.svg)

RIGHT giữ ba cặp khớp và đơn 103. Đơn này nằm bên phải và thiếu cặp, nên RIGHT tạo đúng một dòng cho nó và điền `NULL` vào các cột phía khách. FULL giữ cả đơn 103 lẫn Maya. Dòng Maya được bù `NULL` phía đơn, như ở bài LEFT JOIN. Cùng ba đường nối, RIGHT có bốn dòng và FULL có năm dòng.

## RIGHT JOIN

### Giữ đơn vãng lai khi orders nằm bên phải

`RIGHT JOIN` là cách viết gọn của `RIGHT OUTER JOIN`. Thử giữ đơn 1 và 7 trên Chalkline Store. Như trong Explorer, `orders` nằm bên phải.

```sql runnable
SELECT o.order_id, o.customer_id, c.name AS customer_name
FROM customers AS c
RIGHT JOIN orders AS o ON c.customer_id = o.customer_id
WHERE o.order_id IN (1, 7)
ORDER BY o.order_id;
```

Đổi chỗ hai bảng và dùng `LEFT JOIN`. Giữ nguyên các cột có bí danh trong `SELECT`, điều kiện ghép và bộ lọc.

```sql runnable
SELECT o.order_id, o.customer_id, c.name AS customer_name
FROM orders AS o
LEFT JOIN customers AS c ON c.customer_id = o.customer_id
WHERE o.order_id IN (1, 7)
ORDER BY o.order_id;
```

| order_id | customer_id | customer_name |
| ---: | ---: | --- |
| 1 | 2 | Alex Rivers |
| 7 | NULL | NULL |

Cả hai câu giữ `orders`. Đơn 1 có hồ sơ khách khớp. Đơn 7 vẫn giữ mã đơn và nhận `NULL` ở cột tên vì thiếu cặp phía khách.

## FULL OUTER JOIN

### Giữ các dòng thiếu cặp ở cả hai phía

Trở lại đúng các dòng của Explorer. `FULL OUTER JOIN` giữ từng cặp thỏa `ON`, rồi thêm một dòng cho mỗi dòng thiếu cặp ở mỗi phía. `FULL JOIN` cho cùng kết quả vì có thể bỏ `OUTER`. Hãy tách ba nhóm trước khi chạy. Alex và John tạo ba cặp. Maya đứng riêng bên trái và đơn 103 đứng riêng bên phải.

```sql runnable
WITH customers(customer_id, name) AS (
    VALUES (1, 'Alex'), (2, 'Maya'), (3, 'John')
), orders(order_id, customer_id) AS (
    VALUES (101, 1), (102, 1), (103, NULL), (104, 3)
)
SELECT c.customer_id, c.name, o.order_id
FROM customers AS c
FULL OUTER JOIN orders AS o
  ON c.customer_id = o.customer_id
ORDER BY c.customer_id NULLS LAST, o.order_id;
```

| customer_id | name | order_id |
| ---: | --- | ---: |
| 1 | Alex | 101 |
| 1 | Alex | 102 |
| 2 | Maya | NULL |
| 3 | John | 104 |
| NULL | NULL | 103 |

Dòng Maya có mã khách thật và mã đơn `NULL`. Dòng 103 có mã đơn thật và cả hai cột khách là `NULL`.

**Thử dự đoán.** Thêm `(105, 2)` vào `orders` để Maya có đơn khớp. Chạy lại FULL rồi đổi sang RIGHT. Cả hai cho cùng năm dòng. Cặp Maya–105 thay chỗ dòng Maya đứng riêng, còn đơn 103 vẫn được giữ vì nằm bên phải.

## WHERE sau OUTER JOIN

### Phân biệt dòng thiếu cặp bằng khóa từng phía

Thử trên mẫu ban đầu, trước khi thêm đơn 105. Khóa của dòng thật luôn có giá trị. Trong kết quả FULL, `c.customer_id IS NULL` nhận ra đơn 103 vì phía khách được bù `NULL`. `o.order_id IS NULL` nhận ra Maya vì phía đơn được bù `NULL`.

Thêm `WHERE o.order_id = 103` trước `ORDER BY` của truy vấn FULL. Dòng của 103 qua lọc vì mã đơn thực vẫn là 103 dù cột khách là `NULL`. Mã đơn của Maya là `NULL`, phép so sánh cho `UNKNOWN` và `WHERE` chỉ giữ `TRUE`. Kết quả còn đúng dòng `(NULL, NULL, 103)`.

### Tìm danh mục chưa có sản phẩm gắn trực tiếp

Dùng LEFT JOIN để giữ đầy đủ `categories`, rồi tìm những dòng thiếu khóa từ phía sản phẩm.

```sql runnable
SELECT c.category_id, c.name
FROM categories AS c
LEFT JOIN products AS p ON p.category_id = c.category_id
WHERE p.product_id IS NULL
ORDER BY c.category_id;
```

Truy vấn ghép theo mã danh mục gắn trực tiếp trên sản phẩm. Nếu một danh mục cha xuất hiện trong kết quả, các danh mục con của nó vẫn có thể có sản phẩm.
