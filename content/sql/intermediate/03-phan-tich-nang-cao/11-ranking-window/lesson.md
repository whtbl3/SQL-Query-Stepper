---
schema_version: 1
id: sql-intermediate-ranking-window
title: Ranking Window Functions
description: 'Bài 11: ROW_NUMBER, RANK, DENSE_RANK và Top N per Group.'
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
columns_used:
  products:
  - product_id
  - unit_price
  orders:
  - order_id
  - status
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-conditional-aggregation
status: published
---

# Bài 11. Ranking Functions — Đánh số và xếp hạng

`ORDER BY` sắp xếp dòng nhưng không tự thêm cột thứ hạng. Window Functions tính toán trên các dòng liên quan mà **không làm mất dòng chi tiết** như GROUP BY.

## 1. OVER và PARTITION BY

```sql runnable
SELECT order_id, status,
       COUNT(*) OVER (PARTITION BY status) AS status_count
FROM orders
WHERE order_id BETWEEN 1 AND 5
ORDER BY order_id;
```

| order_id | status | status_count |
|---:|---|---:|
| 1 | completed | 3 |
| 2 | completed | 3 |
| 3 | completed | 3 |
| 4 | shipped | 1 |
| 5 | placed | 1 |

GROUP BY sẽ làm năm dòng thành ba dòng nhóm; Window Function vẫn giữ đủ năm đơn. PARTITION BY chia thành nhóm để tính độc lập.

## 2. ROW_NUMBER — Số thứ tự duy nhất

```sql runnable
SELECT product_id, unit_price,
       ROW_NUMBER() OVER (
           ORDER BY unit_price DESC, product_id
       ) AS row_num
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY row_num;
```

| product_id | unit_price | row_num |
|---:|---:|---:|
| 1 | 75.00 | 1 |
| 4 | 50.00 | 2 |
| 3 | 40.00 | 3 |
| 2 | 30.00 | 4 |
| 5 | 10.00 | 5 |

`ORDER BY` trong OVER xác định thứ tự **đánh số**. ORDER BY ngoài cùng xác định thứ tự **hiển thị**. Thêm khóa phụ product_id để phá hòa khi giá bằng nhau.

## 3. RANK và DENSE_RANK khi đồng hạng

Xét bốn mức điểm 90, 90, 75 và 60:

```sql runnable
WITH scores(student, score) AS (
    VALUES ('An',90),('Bình',90),('Chi',75),('Dung',60)
)
SELECT student, score,
       ROW_NUMBER() OVER (ORDER BY score DESC, student) AS row_num,
       RANK() OVER (ORDER BY score DESC) AS ranking,
       DENSE_RANK() OVER (ORDER BY score DESC) AS dense_ranking
FROM scores
ORDER BY score DESC, student;
```

| student | score | row_num | ranking | dense_ranking |
|---|---:|---:|---:|---:|
| An | 90 | 1 | 1 | 1 |
| Bình | 90 | 2 | 1 | 1 |
| Chi | 75 | 3 | 3 | 2 |
| Dung | 60 | 4 | 4 | 3 |

ROW_NUMBER gán số riêng từng dòng. RANK cho cùng điểm cùng hạng nhưng có thể **bỏ số** sau đồng hạng. DENSE_RANK không bỏ số.

## 4. Đánh số theo từng trạng thái

```sql runnable
SELECT order_id, status,
       ROW_NUMBER() OVER (
           PARTITION BY status ORDER BY order_id
       ) AS order_position
FROM orders
WHERE order_id BETWEEN 1 AND 5
ORDER BY order_id;
```

| order_id | status | order_position |
|---:|---|---:|
| 1 | completed | 1 |
| 2 | completed | 2 |
| 3 | completed | 3 |
| 4 | shipped | 1 |
| 5 | placed | 1 |

Mỗi trạng thái có bộ số thứ tự bắt đầu từ 1 vì PARTITION BY tách chúng.

## 5. Top N per Group bằng CTE

```sql runnable
WITH numbered AS (
    SELECT order_id, status,
           ROW_NUMBER() OVER (PARTITION BY status ORDER BY order_id) AS rn
    FROM orders WHERE order_id BETWEEN 1 AND 5
)
SELECT order_id, status, rn
FROM numbered WHERE rn <= 2
ORDER BY order_id;
```

| order_id | status | rn |
|---:|---|---:|
| 1 | completed | 1 |
| 2 | completed | 2 |
| 4 | shipped | 1 |
| 5 | placed | 1 |

Không đặt Window Function trực tiếp trong WHERE của cùng cấp: tính trong CTE trước, rồi lọc bên ngoài. Nếu muốn **tối đa hai dòng** mỗi nhóm, ROW_NUMBER thường phù hợp hơn RANK khi có đồng hạng.

## Kết luận

ROW_NUMBER đánh số duy nhất; RANK và DENSE_RANK xử lý đồng hạng theo hai quy tắc khác nhau. PARTITION BY giúp xếp hạng theo nhóm; CTE hỗ trợ lọc kết quả window.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
