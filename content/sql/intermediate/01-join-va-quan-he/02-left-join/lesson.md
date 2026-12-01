---
schema_version: 1
id: sql-intermediate-left-join
title: LEFT JOIN — Giữ những dòng không khớp
description: 'Bài 02: LEFT JOIN, ON/WHERE và COUNT sau outer join.'
order: 2
estimated_minutes: 40
time_breakdown:
  reading: 25
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- customers
- orders
columns_used:
  customers:
  - customer_id
  - name
  orders:
  - order_id
  - customer_id
  - status
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-inner-join
status: published
---

# Bài 02. LEFT JOIN — Giữ những dòng không khớp

Quản lý cần danh sách khách kèm các đơn đã đặt, kể cả khách chưa có đơn. Hãy chỉ ra bảng phải xuất hiện đầy đủ rồi xem SQL điền gì khi không tìm được đơn tương ứng. Khi câu hỏi đổi sang giữ mọi đơn, ta sẽ chuyển bảng đơn hàng sang vị trí đó.

## LEFT JOIN trên sơ đồ Venn

Bắt đầu với `FROM customers AS c LEFT JOIN orders AS o`. Khách ở A, đơn ở B. Giống bài INNER JOIN, nối hai dòng khi `c.customer_id = o.customer_id`. Lần này báo cáo còn cần Maya, dù cô chưa có cặp khớp.

![LEFT JOIN tô vùng A và vùng giao. Hai đường nối của Alex tạo hai dòng, Maya đứng riêng và nhận order_id NULL.](/images/lessons/sql-join-explorer.svg)

Đọc vùng chỉ A rồi nhìn Maya ở hàng không có đường nối. Cô vẫn xuất hiện với `order_id = NULL`, trong khi đơn 103 ở vùng chỉ B bị loại. Alex tạo hai dòng và John tạo một. Với ba khách ban đầu, đầu ra có **bốn dòng** vì một dòng bây giờ đại diện cho một cặp khớp hoặc một khách được giữ riêng. Khi muốn giữ mọi đơn thay vì giữ mọi khách, đổi vị trí hai bảng.

## LEFT JOIN

### Giữ cả khách chưa có đơn

Trong cú pháp `FROM customers c LEFT JOIN orders o`, bảng bên trái là `customers`. `LEFT JOIN` là cách viết gọn của `LEFT OUTER JOIN`. Mỗi khách có một dòng cho từng đơn khớp. Nếu thiếu cặp, khách có đúng một dòng với `NULL` ở các cột của đơn. Trong Chalkline Store, khách 4 có năm đơn, còn khách 26 chưa có đơn nào.

```sql runnable
SELECT c.customer_id, c.name, o.order_id
FROM customers AS c
LEFT JOIN orders AS o ON c.customer_id = o.customer_id
WHERE c.customer_id IN (4, 26)
ORDER BY c.customer_id, o.order_id;
```

| customer_id | name | order_id |
| ---: | --- | ---: |
| 4 | Customer 4 | 3 |
| 4 | Customer 4 | 28 |
| 4 | Customer 4 | 53 |
| 4 | Customer 4 | 78 |
| 4 | Customer 4 | 103 |
| 26 | Customer 26 | NULL |

Khách 4 có năm dòng vì mỗi đơn hàng tạo một dòng sau JOIN. Khách 26 không có đơn khớp nên nhận đúng một dòng, với `NULL` ở cột `o.order_id`. Mỗi dòng của báo cáo này là **một quan hệ khách–đơn**, hoặc dòng giữ lại cho khách chưa có đơn.

### Giữ mọi đơn kể cả khách vãng lai

Đổi bảng bên trái thành `orders` để giữ đủ đơn hàng, rồi đọc từ `FROM orders` để xác định bên cần giữ. Việc giữ tất cả đơn được quyết định trước khi lấy tên khách. Sau khi `ON` tìm cặp, hãy thử điều kiện `WHERE` trên cả đơn 1 lẫn đơn 7.

```sql runnable
SELECT o.order_id, o.customer_id, c.name AS customer_name
FROM orders AS o
LEFT JOIN customers AS c ON o.customer_id = c.customer_id
WHERE o.order_id IN (1, 7)
ORDER BY o.order_id;
```

| order_id | customer_id | customer_name |
|---:|---:|---|
| 1 | 2 | Alex Rivers |
| 7 | NULL | NULL |

Đơn 1 tìm được khách số 2, nên đầu ra có cả mã đơn lẫn tên. Đơn 7 không tìm được hồ sơ. Vì `orders` nằm bên trái, PostgreSQL vẫn tạo một dòng với mã đơn 7 và điền `NULL` cho các cột từ `customers`. Cả hai dòng đều qua `WHERE` vì điều kiện đang đọc `o.order_id`, tức cột có sẵn trên phía được giữ.

Nếu `WHERE` yêu cầu tên khách bằng Alex Rivers, dòng đơn 7 sẽ rớt ở bước lọc vì tên của nó đang là `NULL`. Muốn giữ đơn 7 nhưng chỉ điền tên khi hồ sơ thỏa điều kiện, ta sẽ đặt điều kiện của hồ sơ vào chính phép ghép.

Ở hai ví dụ vừa rồi, `ON` chỉ kiểm tra mã khách. Nếu thêm điều kiện trạng thái, hãy quyết định nó dùng để tìm đơn phù hợp hay để lọc danh sách sau khi ghép.

## ON và WHERE

### Ghép đơn hoàn tất và vẫn giữ khách

Quản lý cần đếm số đơn hoàn tất cho mỗi khách, kể cả khách có số đếm 0. Dùng mẫu trạng thái riêng trong hình. Ở đây đơn 102 thuộc Maya, còn trong Explorer ở trên, đơn 102 thuộc Alex. Alex có đơn 101 đã hoàn tất. Maya có đơn 102 đã hủy. Cả hai cần có mặt trong báo cáo cuối.

![Lọc completed trong ON giữ Maya với số đơn 0; lọc cùng điều kiện trong WHERE làm Maya biến mất.](/images/lessons/sql-left-filter.svg)

Theo nhánh `ON` của hình. `LEFT JOIN` tìm các cặp thỏa **cả hai** điều kiện trong `ON`. Alex khớp đơn 101. Maya khớp mã khách ở đơn 102, nhưng trạng thái không khớp. Vì toàn bộ điều kiện nối không có cặp nào đúng cho Maya, phép ghép tạo một dòng giữ Maya và điền `NULL` vào các cột đơn hàng.

```sql runnable
WITH shoppers(customer_id, name) AS (
    VALUES (1, 'Alex'), (2, 'Maya')
), purchases(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 2, 'cancelled')
)
SELECT c.customer_id, c.name, o.order_id, o.status
FROM shoppers AS c
LEFT JOIN purchases AS o
    ON c.customer_id = o.customer_id
   AND o.status = 'completed'
ORDER BY c.customer_id;
```

| customer_id | name | order_id | status |
| ---: | --- | ---: | --- |
| 1 | Alex | 101 | completed |
| 2 | Maya | NULL | NULL |

Bây giờ chuyển riêng `AND o.status = 'completed'` thành `WHERE o.status = 'completed'`. `ON` lúc đó chỉ kiểm tra mã khách. Maya ghép với đơn thật 102, nhận trạng thái `cancelled`. `WHERE` chỉ giữ những dòng có điều kiện bằng `TRUE`. So sánh trạng thái `cancelled` với `completed` cho `FALSE`, nên dòng của Maya bị loại. Phép ghép đã xong nên không có thêm dòng nào được tạo để giữ Maya. Thêm `OR o.order_id IS NULL` ở `WHERE` cũng không giữ được cô, vì dòng ghép chứa mã 102.

| Điều kiện trạng thái đặt ở đâu? | Dòng của Maya ngay sau JOIN | Dòng của Maya sau WHERE |
| --- | --- | --- |
| Trong `ON` | (2, Maya, NULL, NULL) | Còn dòng |
| Trong `WHERE` | (2, Maya, 102, cancelled) | Mất dòng |

## COUNT(*) và COUNT(column) sau LEFT JOIN

Giữ điều kiện trạng thái trong `ON` và đếm trên mẫu hai khách vừa ghép. Gom theo khách để báo cáo có một dòng mỗi người.

```sql runnable
WITH shoppers(customer_id, name) AS (
    VALUES (1, 'Alex'), (2, 'Maya')
), purchases(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 2, 'cancelled')
)
SELECT c.name,
       COUNT(*) AS joined_rows,
       COUNT(o.order_id) AS completed_orders
FROM shoppers AS c
LEFT JOIN purchases AS o
    ON c.customer_id = o.customer_id
   AND o.status = 'completed'
GROUP BY c.customer_id, c.name
ORDER BY c.customer_id;
```

| name | joined_rows | completed_orders |
| --- | ---: | ---: |
| Alex | 1 | 1 |
| Maya | 1 | 0 |

`COUNT(*)` đếm dòng giữ lại cho Maya. `COUNT(o.order_id)` chỉ đếm mã đơn có giá trị, nên dòng đó góp 0 vào số đơn hoàn tất của cô.

## Tìm những bản ghi không có liên kết

Muốn tìm khách hàng chưa từng có đơn hàng, dùng LEFT JOIN rồi kiểm tra khóa chính của bảng bên phải:

```sql runnable
SELECT c.customer_id, c.name
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id;
```

| customer_id | name |
| ---: | --- |
| 26 | Customer 26 |
| 27 | Customer 27 |
| 28 | Customer 28 |
| 29 | Customer 29 |
| 30 | Customer 30 |

Năm khách 26–30 không ghép được đơn nào, nên dòng giữ lại của họ có `o.order_id` là `NULL`. `o.order_id` là khóa chính nên đơn thật luôn có mã. Trong mẫu trạng thái, thêm `WHERE o.order_id IS NULL` vào truy vấn chi tiết có điều kiện `completed` trong `ON` để tìm Maya. Cô chưa có đơn hoàn tất. Bỏ điều kiện trạng thái khỏi `ON` thì đơn 102 ghép được, nên Maya không qua bộ lọc tìm khách chưa từng đặt đơn.

## Kết luận

LEFT JOIN giữ mọi dòng của bảng bên trái. Hãy chọn bảng trái theo yêu cầu, phân biệt ON/WHERE và cẩn thận COUNT sau OUTER JOIN. Ở bài tiếp theo, chúng ta mở rộng sang nhiều bảng và quan hệ nhiều–nhiều.
