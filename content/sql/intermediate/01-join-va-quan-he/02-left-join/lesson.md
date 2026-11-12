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

INNER JOIN loại những dòng không có bản ghi phù hợp ở phía còn lại. Nhưng người quản lý thường muốn **giữ đầy đủ một danh sách**, chẳng hạn tất cả khách hàng kèm đơn hàng nếu có. Khi đó ta sử dụng LEFT JOIN.

## 1. Bảng nào phải được giữ đầy đủ?

Trong cú pháp `FROM customers c LEFT JOIN orders o`, bảng bên trái là `customers`. Mọi khách hàng được giữ lại; cột của `orders` nhận NULL nếu khách chưa có đơn.

```sql runnable
SELECT c.customer_id, c.name, o.order_id
FROM customers AS c
LEFT JOIN orders AS o ON c.customer_id = o.customer_id
WHERE c.customer_id IN (1, 2, 4)
ORDER BY c.customer_id, o.order_id
LIMIT 15;
```

Kết quả có thể có nhiều dòng cho một khách hàng vì mỗi đơn hàng tạo một dòng sau JOIN. NULL ở cột `o.order_id` chỉ xuất hiện ở khách hàng không có đơn phù hợp. Mỗi dòng của báo cáo này là **một quan hệ khách–đơn**, hoặc dòng giữ lại cho khách chưa có đơn.

## 2. Giữ mọi đơn kể cả khách vãng lai

Đổi bảng bên trái thành `orders` để giữ đủ đơn hàng:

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

Đơn số 7 có NULL ở thông tin khách hàng nhưng vẫn được giữ lại.

## 3. ON khác WHERE trong OUTER JOIN

Người quản lý muốn giữ **mọi khách hàng** và chỉ ghép các đơn đã hoàn tất. Điều kiện trạng thái phải nằm trong ON:

```sql runnable
SELECT c.customer_id, o.order_id, o.status
FROM customers AS c
LEFT JOIN orders AS o
    ON c.customer_id = o.customer_id
   AND o.status = 'completed'
WHERE c.customer_id BETWEEN 1 AND 3
ORDER BY c.customer_id, o.order_id;
```

Nếu chuyển `o.status = 'completed'` xuống WHERE, những khách không có đơn hoàn tất sẽ bị loại: điều kiện WHERE không chấp nhận NULL ở cột trạng thái. **Đây là một lỗi phổ biến làm biến LEFT JOIN thành kết quả gần giống INNER JOIN.**

## 4. Tìm những bản ghi không có liên kết

Muốn tìm khách hàng chưa từng có đơn hàng, dùng LEFT JOIN rồi kiểm tra khóa chính của bảng bên phải:

```sql runnable
SELECT c.customer_id, c.name
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id;
```

`o.order_id` không thể NULL ở đơn hàng có thật, nên NULL ở đây báo rằng không tìm thấy đơn khớp.

## 5. COUNT(*) và COUNT(column) sau LEFT JOIN

```sql runnable
SELECT c.customer_id, COUNT(o.order_id) AS order_count
FROM customers AS c
LEFT JOIN orders AS o ON o.customer_id = c.customer_id
GROUP BY c.customer_id
ORDER BY c.customer_id
LIMIT 5;
```

`COUNT(*)` đếm cả dòng giữ lại cho khách chưa có đơn, có thể cho kết quả 1. `COUNT(o.order_id)` chỉ đếm mã đơn **không NULL**, nên khách chưa có đơn nhận 0. Trước khi đếm, phải biết JOIN đang làm gì với số dòng.

## Kết luận

LEFT JOIN giữ mọi dòng của bảng bên trái. Hãy chọn bảng trái theo yêu cầu, phân biệt ON/WHERE và cẩn thận COUNT sau OUTER JOIN. Ở bài tiếp theo, chúng ta mở rộng sang nhiều bảng và quan hệ nhiều–nhiều.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
