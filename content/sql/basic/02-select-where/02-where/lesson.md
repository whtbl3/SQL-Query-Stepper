---
schema_version: 1
id: sql-pilot-where
title: WHERE — lọc dòng
description: Dùng điều kiện để lọc đơn hàng.
order: 2
estimated_minutes: 6
dataset_id: sales_orders_v1
tables_used: [orders]
prerequisites: [sql-pilot-select]
status: published
---
## Điều kiện lọc

`WHERE` giữ lại những dòng thỏa điều kiện.

<!-- dc:schema tables="orders" -->

```sql runnable
SELECT order_id, total
FROM orders
WHERE total > 100;
```

- So sánh số bằng `>`, `<` hoặc `=`.
- Kết hợp điều kiện bằng `AND` và `OR`.

<!-- dc:exercise id="sql-ex-where" -->

> **Thử suy nghĩ:** Điều gì xảy ra với dòng có `total` bằng 100?

<!-- dc:quiz id="sql-quiz-where" -->
