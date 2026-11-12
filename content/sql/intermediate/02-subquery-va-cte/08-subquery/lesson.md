---
schema_version: 1
id: sql-intermediate-subquery
title: Subquery — Scalar, Row và Table
description: 'Bài 08: Subquery một giá trị, một hàng nhiều cột, bảng; IN, EXISTS và NULL.'
order: 2
estimated_minutes: 45
time_breakdown:
  reading: 30
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- products
- orders
- customers
columns_used:
  products:
  - product_id
  - name
  - unit_price
  - category_id
  orders:
  - order_id
  - customer_id
  - status
  customers:
  - customer_id
  - name
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-set-operations
status: published
---

# Bài 08. Subquery — Truy vấn bên trong truy vấn

Người quản lý muốn tìm những sản phẩm có giá cao hơn **giá trung bình toàn cửa hàng**. Ta chưa biết ngưỡng so sánh trước khi tính AVG. Subquery cho phép đặt kết quả của một câu SELECT vào bên trong câu SQL khác.

## 1. Scalar Subquery — Một cột, tối đa một dòng

```sql runnable
SELECT product_id, name, unit_price
FROM products
WHERE product_id BETWEEN 1 AND 5
  AND unit_price > (SELECT AVG(unit_price) FROM products)
ORDER BY product_id;
```

| product_id | name | unit_price |
|---:|---|---:|
| 1 | Product 1 | 75.00 |
| 3 | Product 3 | 40.00 |
| 4 | Product 4 | 50.00 |

Toàn bộ 30 sản phẩm có giá trung bình 31.50 USD. Scalar Subquery trả về một giá trị để biểu thức `>` so sánh. Nếu không có dòng, scalar subquery có giá trị NULL; nếu nhiều hơn một dòng trong ngữ cảnh cần một giá trị, PostgreSQL báo lỗi.

Scalar Subquery cũng có thể xuất hiện trong SELECT:

```sql runnable
SELECT product_id, unit_price,
       (SELECT ROUND(AVG(unit_price), 2) FROM products) AS average_price
FROM products
WHERE product_id BETWEEN 1 AND 3
ORDER BY product_id;
```

Mỗi sản phẩm hiển thị cùng mức trung bình toàn bảng là 31.50 USD.

## 2. Row Subquery — Một dòng, nhiều cột

Ta muốn tìm sản phẩm có **cùng danh mục và cùng giá** với Product 1:

```sql
SELECT product_id, category_id, unit_price
FROM products
WHERE (category_id, unit_price) = (
    SELECT category_id, unit_price
    FROM products
    WHERE product_id = 1
)
ORDER BY product_id;
```

Phần trong ngoặc trả về một dòng có hai cột `(3, 75.00)`. Bên ngoài so sánh cặp `(category_id, unit_price)` theo vị trí tương ứng. Đây là **Row Subquery**, không phải hai Scalar Subquery độc lập. Cú pháp row comparison này cần kiểm tra allowlist của Chalkline trước khi gắn nút Chạy SQL; ví dụ được trình bày để học lý thuyết.

## 3. Table Subquery — Tập kết quả nhiều dòng/cột

```sql runnable
SELECT status, order_count
FROM (
    SELECT status, COUNT(*) AS order_count
    FROM orders
    GROUP BY status
) AS status_counts
WHERE order_count >= 30
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |

Subquery trong FROM tạo một **derived table**, còn gọi là inline view trong một số hệ quản trị như Oracle. Nó có tên `status_counts` để truy vấn ngoài sử dụng. Table Subquery có thể tạo nhiều dòng, nhiều cột; không nhất thiết phải đúng một dòng.

## 4. IN — Sử dụng danh sách từ truy vấn con

```sql runnable
SELECT customer_id, name
FROM customers
WHERE customer_id IN (
    SELECT customer_id FROM orders WHERE order_id BETWEEN 1 AND 3
)
ORDER BY customer_id;
```

| customer_id | name |
|---:|---|
| 2 | Alex Rivers |
| 3 | `  ALEX RIVERS  ` |
| 4 | Customer 4 |

Subquery tạo tập mã khách hàng 2, 3, 4; IN giữ những khách hàng có mã thuộc tập đó. Subquery trong IN thường trả về nhiều dòng nhưng mỗi dòng chỉ cần một cột để so sánh với customer_id.

## 5. EXISTS và Correlated Subquery

```sql runnable
SELECT c.customer_id, c.name
FROM customers AS c
WHERE c.customer_id <= 4
  AND EXISTS (
      SELECT 1 FROM orders AS o
      WHERE o.customer_id = c.customer_id
        AND o.order_id BETWEEN 1 AND 3
  )
ORDER BY c.customer_id;
```

EXISTS chỉ kiểm tra **có ít nhất một dòng** khớp hay không. Subquery tham chiếu `c.customer_id` từ truy vấn ngoài, nên gọi là **Correlated Subquery**. Ngược lại, subquery AVG(unit_price) ở đầu bài không cần dữ liệu của từng dòng ngoài, nên là Non-correlated Subquery. Đây là **một cách phân loại khác** với Scalar/Row/Table: chúng nói về hình dạng kết quả, còn correlated nói về sự phụ thuộc.

## 6. NOT EXISTS và bẫy NULL của NOT IN

Trong `orders`, đơn 7 có `customer_id=NULL`. Nếu dùng `customer_id NOT IN (SELECT customer_id FROM orders WHERE order_id IN (1,7))`, sự xuất hiện NULL có thể làm điều kiện trở thành UNKNOWN và không trả về khách hàng nào.

```sql runnable
SELECT c.customer_id, c.name
FROM customers AS c
WHERE c.customer_id <= 4
  AND NOT EXISTS (
      SELECT 1 FROM orders AS o
      WHERE o.customer_id = c.customer_id
        AND o.order_id BETWEEN 1 AND 3
  )
ORDER BY c.customer_id;
```

| customer_id | name |
|---:|---|
| 1 | Alex Rivers |

Khách 1 không có đơn trong phạm vi 1–3; điều đó **không có nghĩa họ chưa từng đặt hàng**.

## 7. ANY và ALL — Mở rộng tập giá trị

`> ALL (subquery)` kiểm tra lớn hơn mọi giá trị trả về; `> ANY (subquery)` kiểm tra lớn hơn ít nhất một giá trị. Với tập rỗng và tập có NULL cần nắm quy tắc logic ba giá trị. Cú pháp này được giới thiệu lý thuyết; chỉ đưa vào SQL Coding khi runner xác nhận hỗ trợ.

## Kết luận

Scalar Subquery có một cột, tối đa một dòng; Row Subquery là một dòng nhiều cột; Table Subquery là tập kết quả nhiều dòng/cột. IN, EXISTS, NOT EXISTS và correlated subquery giải quyết những nhu cầu khác nhau; chú ý NULL khi dùng NOT IN.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
