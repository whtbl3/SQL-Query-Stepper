---
schema_version: 1
id: sql-intermediate-aggregate-window
title: Aggregate Window Functions
description: 'Bài 12: SUM/AVG/COUNT/MIN/MAX, frame và running/moving aggregate.'
order: 3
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
- sql-intermediate-ranking-window
status: published
---

# Bài 12. Aggregate Window Functions — Tổng lũy kế và trung bình trượt

Hàm SUM, AVG, COUNT đã quen từ Basic. Khi kết hợp với `OVER`, chúng có thể tính tổng, trung bình hoặc số lượng trên **những dòng liên quan** mà vẫn giữ mỗi dòng chi tiết.

## 1. Tổng toàn bộ song song với dòng chi tiết

Năm sản phẩm đầu có giá 75, 30, 40, 50 và 10 USD; tổng bằng 205.

```sql runnable
SELECT product_id, unit_price,
       SUM(unit_price) OVER () AS total_price,
       MIN(unit_price) OVER () AS min_price,
       MAX(unit_price) OVER () AS max_price
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | unit_price | total_price | min_price | max_price |
|---:|---:|---:|---:|---:|
| 1 | 75.00 | 205.00 | 10.00 | 75.00 |
| 2 | 30.00 | 205.00 | 10.00 | 75.00 |
| 3 | 40.00 | 205.00 | 10.00 | 75.00 |
| 4 | 50.00 | 205.00 | 10.00 | 75.00 |
| 5 | 10.00 | 205.00 | 10.00 | 75.00 |

`OVER()` không phân nhóm và không quy định thứ tự, nên mỗi dòng nhận cùng tổng, min và max của tập năm sản phẩm đang xét.

## 2. Tổng lũy kế — Running Total

```sql runnable
SELECT product_id, unit_price,
       SUM(unit_price) OVER (
           ORDER BY product_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS running_total
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | unit_price | running_total |
|---:|---:|---:|
| 1 | 75.00 | 75.00 |
| 2 | 30.00 | 105.00 |
| 3 | 40.00 | 145.00 |
| 4 | 50.00 | 195.00 |
| 5 | 10.00 | 205.00 |

Frame `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` lấy các dòng từ đầu partition đến dòng hiện tại theo thứ tự chỉ định.

## 3. Moving Average — Trung bình trượt ba dòng

```sql runnable
SELECT product_id, unit_price,
       ROUND(AVG(unit_price) OVER (
           ORDER BY product_id
           ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ), 2) AS moving_avg
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | moving_avg |
|---:|---:|
| 1 | 75.00 |
| 2 | 52.50 |
| 3 | 48.33 |
| 4 | 40.00 |
| 5 | 33.33 |

`2 PRECEDING` nghĩa là **hai dòng trước**, không phải hai đơn vị product_id hoặc hai ngày. Ở dòng đầu, frame chỉ có một dòng; ở dòng thứ hai có hai dòng.

## 4. PARTITION, ORDER và Window Frame

PARTITION BY chia thành nhóm độc lập, ORDER BY trong OVER sắp thứ tự tính, Window Frame chọn phạm vi cho hàm trên dòng hiện tại. Ví dụ `COUNT(*) OVER (PARTITION BY status)` đếm đơn trong mỗi trạng thái nhưng vẫn giữ đơn chi tiết.

PostgreSQL có frame mặc định khi dùng ORDER BY; các dòng đồng hạng có thể cùng nằm trong một frame RANGE. Khi muốn cộng từng dòng theo thứ tự, viết frame ROWS tường minh để tránh hiểu nhầm.

## 5. Tỷ trọng trong toàn bộ tập

```sql runnable
SELECT product_id, unit_price,
       ROUND(unit_price * 100.0 /
             NULLIF(SUM(unit_price) OVER (), 0), 2) AS price_pct
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | price_pct |
|---:|---:|
| 1 | 36.59 |
| 2 | 14.63 |
| 3 | 19.51 |
| 4 | 24.39 |
| 5 | 4.88 |

Tỷ trọng được tính trong **năm sản phẩm đang xét**, không phải toàn bảng. Nếu lọc dòng trong WHERE, Window Functions chỉ nhìn những dòng còn lại sau WHERE.

## 6. Lọc kết quả Window Function

Không đặt Window Function trực tiếp trong WHERE. Dùng CTE hoặc Subquery để tính trước rồi lọc kết quả trong SELECT ngoài.

## Kết luận

Aggregate Window Functions áp dụng COUNT/SUM/AVG/MIN/MAX lên window và giữ dòng chi tiết. Running Total, Moving Average và tỷ trọng phụ thuộc mạnh vào PARTITION, ORDER và Window Frame.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
