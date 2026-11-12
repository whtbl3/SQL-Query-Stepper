---
schema_version: 1
id: sql-intermediate-join-nhieu-bang
title: JOIN nhiều bảng và grain dữ liệu
description: 'Bài 03: Nhiều phép JOIN, quan hệ N–N, tránh nhân đôi số liệu.'
order: 3
estimated_minutes: 45
time_breakdown:
  reading: 30
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- orders
- customers
- order_items
- products
- product_vendors
- vendors
columns_used:
  orders:
  - order_id
  - customer_id
  - total
  customers:
  - customer_id
  - name
  order_items:
  - order_id
  - line_number
  - product_id
  - line_total
  products:
  - product_id
  - name
  - unit_price
  product_vendors:
  - product_id
  - vendor_id
  vendors:
  - vendor_id
  - name
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-left-join
status: published
---

# Bài 03. JOIN nhiều bảng — Từ đơn hàng đến sản phẩm

Một đơn hàng thuộc một khách hàng nhưng có thể chứa nhiều dòng sản phẩm. Muốn xem tên khách hàng cùng tên từng sản phẩm, ta cần đi qua **nhiều quan hệ**, không chỉ một JOIN.

## 1. Bốn bảng trong quy trình bán hàng

| Bảng | Khóa liên kết | Ý nghĩa |
|---|---|---|
| customers | customer_id | Hồ sơ khách hàng |
| orders | order_id, customer_id | Đơn hàng và khách đặt |
| order_items | order_id, product_id | Các dòng sản phẩm của đơn |
| products | product_id | Danh mục sản phẩm |

`order_items` là nơi nối đơn hàng với sản phẩm. Một đơn hàng có thể có nhiều dòng; một sản phẩm có thể xuất hiện trong nhiều đơn khác nhau. Quan hệ N–N giữa đơn hàng và sản phẩm được biểu diễn thông qua bảng trung gian này.

## 2. JOIN theo từng mối quan hệ

```sql runnable
SELECT
    o.order_id,
    c.name AS customer_name,
    oi.line_number,
    p.name AS product_name,
    oi.line_total
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
JOIN order_items AS oi ON oi.order_id = o.order_id
JOIN products AS p ON p.product_id = oi.product_id
WHERE o.order_id IN (1, 2)
ORDER BY o.order_id, oi.line_number;
```

| order_id | customer_name | line_number | product_name | line_total |
|---:|---|---:|---|---:|
| 1 | Alex Rivers | 1 | Product 1 | 100.00 |
| 1 | Alex Rivers | 2 | Product 2 | 50.00 |
| 2 | `  ALEX RIVERS  ` | 1 | Product 2 | 50.00 |
| 2 | `  ALEX RIVERS  ` | 2 | Product 2 | 50.00 |

Bây giờ mỗi dòng đại diện cho **một dòng sản phẩm thuộc đơn hàng**, không còn là một đơn hàng. Cột `line_number` xác định vị trí bên trong từng đơn. Với hai đơn, kết quả có bốn dòng.

## 3. COUNT(*) có thể không còn đếm đơn hàng

```sql runnable
SELECT COUNT(*) AS item_rows,
       COUNT(DISTINCT o.order_id) AS distinct_orders
FROM orders AS o
JOIN order_items AS oi ON oi.order_id = o.order_id
WHERE o.order_id IN (1, 2);
```

| item_rows | distinct_orders |
|---:|---:|
| 4 | 2 |

COUNT(*) đếm các dòng hàng sau JOIN. COUNT(DISTINCT order_id) đếm đơn khác nhau **có mặt trong kết quả**. Nếu muốn đếm toàn bộ đơn kể cả đơn chưa có dòng hàng, cần chọn nguồn và loại JOIN phù hợp.

## 4. Tránh nhân đôi tổng tiền

`orders.total` là tổng giá trị đơn. Nếu JOIN sang hai dòng hàng rồi `SUM(o.total)`, cùng một đơn có thể bị tính hai lần. Để tính tổng tiền của các đơn được chọn, có thể tổng hợp trực tiếp từ `orders`:

```sql runnable
SELECT SUM(total) AS order_total_sum
FROM orders
WHERE order_id IN (1, 2);
```

| order_total_sum |
|---:|
| 250.00 |

Trong khi đó, muốn tính tổng các dòng hàng hãy tổng hợp `order_items.line_total` ở đúng grain. Đừng dùng DISTINCT để che lỗi JOIN sai, vì nó có thể loại những dòng hợp lệ.

## 5. Quan hệ N–N qua bảng product_vendors

Một sản phẩm có thể có nhiều nhà cung cấp, và một nhà cung cấp có thể cung ứng nhiều sản phẩm. Bảng `product_vendors(product_id, vendor_id)` giữ các cặp liên kết.

```sql runnable
SELECT p.product_id, p.name AS product_name,
       v.vendor_id, v.name AS vendor_name
FROM products AS p
JOIN product_vendors AS pv ON pv.product_id = p.product_id
JOIN vendors AS v ON v.vendor_id = pv.vendor_id
WHERE p.product_id = 1
ORDER BY v.vendor_id;
```

| product_id | product_name | vendor_id | vendor_name |
|---:|---|---:|---|
| 1 | Product 1 | 1 | Alex Rivers |
| 1 | Product 1 | 2 | Alex Rivers |

Hai nhà cung cấp có cùng tên nhưng mã khác nhau. Ghép theo `vendor_id`, **không ghép theo tên**. Đây là cầu nối trực tiếp từ bài Relationships ở SQL Basic sang JOIN trong Intermediate.

## Kết luận

Khi JOIN nhiều bảng, hãy xác định quan hệ 1–N/N–N và grain của từng dòng. Tổng tiền đơn hàng và tổng tiền dòng hàng là hai cấp dữ liệu khác nhau. Nắm rõ cấp độ kết quả trước khi COUNT hoặc SUM.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
