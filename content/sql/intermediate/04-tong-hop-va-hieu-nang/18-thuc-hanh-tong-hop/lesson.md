---
schema_version: 1
id: sql-intermediate-thuc-hanh-tong-hop
title: Thực hành tổng hợp SQL Intermediate
description: 'Bài 18: Kết hợp JOIN, Subquery, CTE, Window Functions và hiểu hiệu năng.'
order: 4
estimated_minutes: 60
time_breakdown:
  reading: 45
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- customers
- orders
- products
- order_items
columns_used:
  customers:
  - customer_id
  - name
  orders:
  - order_id
  - customer_id
  - status
  - total
  products:
  - product_id
  - name
  - unit_price
  - stock_quantity
  order_items:
  - order_id
  - line_number
  - product_id
  - line_total
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-explain-plan
status: published
---

# Bài 18. Thực hành tổng hợp — Từ yêu cầu kinh doanh đến báo cáo SQL

Đây là bài cuối của SQL Intermediate. Học viên không cần học cú pháp mới, mà cần **chuyển yêu cầu nghiệp vụ thành truy vấn có grain đúng, dữ liệu đúng và giải thích đúng ý nghĩa chỉ số**.

## 1. Bắt đầu từ câu hỏi và grain

Trước khi viết SQL, hãy xác định:

- Đối tượng: khách hàng, đơn hàng, sản phẩm hay dòng hàng?
- Chỉ số: số lượng, giá trị, tỷ lệ, thứ hạng hoặc chênh lệch?
- Phạm vi: nhóm nào, khoảng thời gian nào, có giữ dòng không khớp không?

Ví dụ, “Top 3 sản phẩm có giá trị tồn kho cao nhất” nghĩa là **mỗi dòng kết quả là một sản phẩm**, không phải một đơn hàng.

## 2. Báo cáo đơn hàng và khách vãng lai

Đơn 7 có customer_id NULL. Người quản lý muốn giữ đơn, kể cả khi không có tên khách.

```sql runnable
SELECT o.order_id, o.status,
       CASE WHEN o.customer_id IS NULL THEN 'Khách vãng lai'
            ELSE c.name END AS customer_name
FROM orders AS o
LEFT JOIN customers AS c ON o.customer_id = c.customer_id
WHERE o.order_id IN (1, 7)
ORDER BY o.order_id;
```

| order_id | status | customer_name |
|---:|---|---|
| 1 | completed | Alex Rivers |
| 7 | placed | Khách vãng lai |

LEFT JOIN giữ mọi đơn được chọn, CASE tạo nhãn cho khách vãng lai.

## 3. Báo cáo trạng thái với CTE và FILTER

```sql runnable
WITH selected_orders AS (
    SELECT order_id, status FROM orders WHERE order_id BETWEEN 1 AND 5
)
SELECT COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders,
       ROUND(COUNT(*) FILTER (WHERE status='completed') * 100.0
             / NULLIF(COUNT(*),0),2) AS completed_rate_pct
FROM selected_orders;
```

| total_orders | completed_orders | completed_rate_pct |
|---:|---:|---:|
| 5 | 3 | 60.00 |

Đây là **60% của năm đơn được chọn**, không phải tỷ lệ của toàn bộ bảng orders.

## 4. Top 3 sản phẩm bằng Window Function

```sql runnable
WITH inventory_values AS (
    SELECT product_id, name,
           unit_price * stock_quantity AS inventory_value
    FROM products
    WHERE product_id BETWEEN 1 AND 5
), ranked AS (
    SELECT product_id, name, inventory_value,
           ROW_NUMBER() OVER (ORDER BY inventory_value DESC, product_id) AS position
    FROM inventory_values
)
SELECT position, product_id, name, inventory_value
FROM ranked
WHERE position <= 3
ORDER BY position;
```

| position | product_id | name | inventory_value |
|---:|---:|---|---:|
| 1 | 1 | Product 1 | 7575.00 |
| 2 | 4 | Product 4 | 5200.00 |
| 3 | 3 | Product 3 | 4120.00 |

CTE thứ nhất tính giá trị, CTE thứ hai xếp hạng, SELECT cuối chỉ giữ ba dòng. Đây là cách tránh đặt Window Function trực tiếp trong WHERE.

## 5. Scalar Subquery và phạm vi so sánh

```sql runnable
SELECT product_id, name, unit_price
FROM products
WHERE product_id BETWEEN 1 AND 5
  AND unit_price > (
      SELECT AVG(unit_price) FROM products
      WHERE product_id BETWEEN 1 AND 5
  )
ORDER BY unit_price DESC, product_id;
```

| product_id | name | unit_price |
|---:|---|---:|
| 1 | Product 1 | 75.00 |
| 4 | Product 4 | 50.00 |

Giá trung bình của **năm sản phẩm** là 41. Nếu bỏ lọc trong subquery, ngưỡng đổi thành trung bình cả 30 sản phẩm (31.50), nên câu hỏi nghiệp vụ cũng thay đổi.

## 6. Đếm đúng sau JOIN

```sql runnable
SELECT COUNT(*) AS item_rows,
       COUNT(DISTINCT o.order_id) AS distinct_orders
FROM orders AS o
JOIN order_items AS oi ON o.order_id = oi.order_id
WHERE o.order_id IN (1, 2);
```

| item_rows | distinct_orders |
|---:|---:|
| 4 | 2 |

Hai đơn nhưng bốn dòng hàng. Đừng cộng `orders.total` trên các dòng JOIN nếu một đơn bị nhân nhiều lần; hãy tính ở đúng grain hoặc tổng hợp trên bảng đơn trước khi JOIN.

## 7. Hiệu năng đến sau tính đúng đắn

Khi truy vấn chậm, kiểm tra logic JOIN và grain trước, rồi xem khối lượng dòng và Execution Plan trong môi trường phù hợp. Một câu SQL chạy nhanh nhưng tính sai doanh thu vẫn là kết quả không đạt.

## 8. Quy trình tự giải yêu cầu mới

1. Đọc câu hỏi, xác định đầu ra và grain.
2. Chọn bảng, xác định PK/FK và loại JOIN.
3. Tách các bước tính bằng CTE/Subquery nếu cần.
4. Lựa chọn tổng hợp, Window Functions và điều kiện lọc phù hợp.
5. Kiểm tra số dòng, NULL, dòng trùng và một vài phép tính thủ công.
6. Chỉ đánh giá Index/EXPLAIN sau khi kết quả đã đúng.

## Kết luận

Hoàn thành khóa Intermediate không chỉ là nhớ tên JOIN hay Window Function. Quan trọng hơn là biết cách biến một câu hỏi kinh doanh thành truy vấn SQL đúng và **giải thích được từng dòng kết quả**.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
