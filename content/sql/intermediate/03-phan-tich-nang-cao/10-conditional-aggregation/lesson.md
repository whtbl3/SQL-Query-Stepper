---
schema_version: 1
id: sql-intermediate-conditional-aggregation
title: Conditional Aggregation — Tổng hợp theo điều kiện
description: 'Bài 10: FILTER, SUM(CASE), COUNT và tỷ lệ.'
order: 1
estimated_minutes: 40
time_breakdown:
  reading: 25
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- orders
- products
columns_used:
  orders:
  - order_id
  - status
  - customer_id
  products:
  - product_id
  - unit_price
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-cte
status: published
---

# Bài 10. Conditional Aggregation — Tổng hợp theo điều kiện

Trong SQL Basic, COUNT hoặc SUM tính một chỉ số cho từng nhóm. Nhưng người quản lý muốn **tổng đơn, số đơn hoàn tất, đơn đã gửi và đơn bị hủy trong cùng một dòng**. Ta có thể tổng hợp theo nhiều điều kiện mà không cần các truy vấn riêng.

## 1. SUM kết hợp CASE WHEN

Dữ liệu Chalkline Store có 120 đơn: completed 36, shipped 27, cancelled 26, placed 30, draft 1.

```sql runnable
SELECT COUNT(*) AS total_orders,
       SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_orders,
       SUM(CASE WHEN status = 'shipped' THEN 1 ELSE 0 END) AS shipped_orders,
       SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_orders
FROM orders;
```

| total_orders | completed_orders | shipped_orders | cancelled_orders |
|---:|---:|---:|---:|
| 120 | 36 | 27 | 26 |

Mỗi dòng completed tạo 1, dòng khác tạo 0; SUM cộng các giá trị. Tương tự cho các trạng thái khác. Đừng cộng ba chỉ số rồi cho là tổng 120 vì còn placed và draft.

## 2. FILTER — Chọn đầu vào riêng cho từng phép tổng hợp

PostgreSQL hỗ trợ `FILTER (WHERE condition)`:

```sql runnable
SELECT COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders,
       COUNT(*) FILTER (WHERE status = 'shipped') AS shipped_orders,
       COUNT(*) FILTER (WHERE status = 'cancelled') AS cancelled_orders
FROM orders;
```

Kết quả giống truy vấn trước. Khác với `WHERE` ở cấp truy vấn, FILTER chỉ áp dụng cho **hàm tổng hợp đứng trước nó**, giúp tính nhiều chỉ số trong cùng tập nguồn.

## 3. Tính tỷ lệ và tránh chia cho 0

```sql runnable
SELECT COUNT(*) AS total_orders,
       ROUND(
           COUNT(*) FILTER (WHERE status = 'completed') * 100.0
           / NULLIF(COUNT(*), 0), 2
       ) AS completed_percentage
FROM orders;
```

| total_orders | completed_percentage |
|---:|---:|
| 120 | 30.00 |

Đây là **tỷ lệ đơn có trạng thái hiện tại completed**, không phải tỷ lệ giao đúng hạn. `NULLIF` giúp mẫu số không bằng 0; `100.0` giữ phép chia thập phân.

## 4. Phân loại sản phẩm theo ngưỡng giá

```sql runnable
SELECT
    COUNT(*) FILTER (WHERE unit_price >= 50) AS high_count,
    COUNT(*) FILTER (WHERE unit_price >= 20 AND unit_price < 50) AS medium_count,
    COUNT(*) FILTER (WHERE unit_price < 20) AS low_count
FROM products
WHERE product_id BETWEEN 1 AND 5;
```

| high_count | medium_count | low_count |
|---:|---:|---:|
| 2 | 2 | 1 |

Năm sản phẩm có giá 75, 30, 40, 50, 10 USD; các nhóm tương ứng 2, 2 và 1.

## 5. GROUP BY và đếm đúng sau JOIN

```sql runnable
SELECT customer_id, COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders
FROM orders
WHERE customer_id IS NOT NULL
GROUP BY customer_id
ORDER BY customer_id
LIMIT 5;
```

Mỗi dòng đại diện cho khách hàng **có đơn**. Muốn giữ cả khách chưa có đơn, cần LEFT JOIN từ customers và đếm khóa đơn `COUNT(o.order_id)`. Nếu đã JOIN order_items, số dòng có thể tăng và COUNT(*) lúc đó đếm dòng hàng, không phải đơn.

## 6. COUNT và SUM(CASE) trên tập rỗng

COUNT(*) trả về 0 khi không có dòng. SUM trên tập rỗng thường trả về NULL, kể cả bạn đã viết ELSE 0 trong CASE mà không có dòng nào để đánh giá. Điều này quan trọng với báo cáo dùng bộ lọc động.

## Kết luận

Conditional Aggregation giúp tạo nhiều chỉ số bằng CASE hoặc FILTER. Hãy kiểm tra grain, mẫu số khi tính tỷ lệ và phân biệt WHERE của truy vấn với FILTER của từng hàm.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
