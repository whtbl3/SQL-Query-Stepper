---
schema_version: 1
id: sql-intermediate-index-sargable
title: Index và SARGable Predicates
description: 'Bài 16: B-tree, selectivity, expression/composite index.'
order: 2
estimated_minutes: 45
time_breakdown:
  reading: 30
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- products
- customers
- orders
columns_used:
  products:
  - product_id
  - name
  - unit_price
  customers:
  - customer_id
  - name
  orders:
  - order_id
  - customer_id
  - ordered_at
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-advanced-grouping
status: published
---

# Bài 16. Index — Viết truy vấn có thể tìm kiếm hiệu quả

Một câu SQL đúng không nhất thiết nhanh khi dữ liệu tăng hàng triệu dòng. PostgreSQL có **Index** để hỗ trợ tìm kiếm, nhưng index có chi phí lưu trữ và cập nhật. Học cách dùng index bắt đầu từ việc hiểu cách bộ tối ưu quyết định truy cập bảng.

## 1. B-Tree Index

B-Tree là loại index phổ biến, hỗ trợ nhiều phép so sánh bằng và khoảng giá trị. Khóa chính `products.product_id` được hỗ trợ bằng index duy nhất. Ta có thể viết truy vấn tìm đúng một sản phẩm:

```sql runnable
SELECT product_id, name, unit_price
FROM products
WHERE product_id = 3;
```

| product_id | name | unit_price |
|---:|---|---:|
| 3 | Product 3 | 40.00 |

Nếu bảng có index và điều kiện chọn ít dòng, PostgreSQL **có thể** dùng nó. Nhưng bảng 30 sản phẩm quá nhỏ, Seq Scan cũng có thể rẻ hơn.

## 2. Seq Scan và Index Scan

Seq Scan duyệt tuần tự bảng. Index Scan tìm qua index rồi có thể đọc bảng để lấy những cột khác. Không thể kết luận index luôn nhanh hơn: nếu gần như mọi dòng đều cần, đọc tuần tự thường hợp lý. Bộ tối ưu so sánh các phương án bằng chi phí ước tính.

## 3. SARGable — Điều kiện thuận lợi cho index

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE unit_price > 50
ORDER BY product_id;
```

Điều kiện `unit_price > 50` phù hợp cho tìm kiếm khoảng trên B-Tree index của `unit_price`, nếu index tồn tại. Viết `unit_price * 2 > 100` tương đương về mặt toán học với dữ liệu số thông thường, nhưng đặt phép tính lên cột và có thể không tận dụng index thông thường của cột đó. Hãy ưu tiên điều kiện trực tiếp khi có thể.

## 4. Lọc khoảng thời gian nửa mở

```sql runnable
SELECT order_id, ordered_at
FROM orders
WHERE ordered_at >= TIMESTAMPTZ '2024-03-01 00:00:00+00'
  AND ordered_at <  TIMESTAMPTZ '2024-04-01 00:00:00+00'
ORDER BY ordered_at, order_id;
```

Cách dùng `>= start AND < end` bao gồm toàn tháng 3 theo UTC, không bỏ sót các thời điểm cuối ngày. So với `EXTRACT(MONTH FROM ordered_at) = 3`, nó rõ cả giới hạn năm và thường thuận lợi hơn cho index trực tiếp trên ordered_at.

## 5. Index trên biểu thức

```sql
CREATE INDEX idx_customers_lower_name
ON customers (LOWER(name));
```

Đây là ví dụ DDL **không được chạy trong runner chỉ đọc**. Nó minh họa expression index để hỗ trợ `WHERE LOWER(name) = 'alex rivers'`. Nhưng tên khách hàng số 3 có khoảng trắng đầu/cuối; muốn bỏ chúng phải dùng `LOWER(TRIM(name))`, và biểu thức index phải phù hợp với biểu thức truy vấn.

## 6. Composite Index và thứ tự cột

```sql
CREATE INDEX idx_orders_customer_date
ON orders (customer_id, ordered_at);
```

Index nhiều cột có thứ tự. Với B-Tree `(customer_id, ordered_at)`, điều kiện `customer_id = 1 AND ordered_at >= ...` có thể thuận lợi hơn so với truy vấn chỉ lọc thời gian; index đảo thứ tự cột không hoàn toàn tương đương. Thiết kế index phải dựa trên truy vấn thực tế.

## 7. Chi phí của index

Index cần dung lượng và phải được bảo trì khi INSERT/UPDATE/DELETE. Không tạo index cho mọi cột. Một điều kiện lọc trả về 99% số dòng có thể khiến Seq Scan phù hợp hơn Index Scan. **Hãy đo**, đừng giả định.

## Kết luận

Index là cấu trúc hỗ trợ truy cập dữ liệu; SARGable predicate và thứ tự cột index có thể ảnh hưởng tới lựa chọn của planner. Không có quy tắc index luôn nhanh hơn Seq Scan.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
