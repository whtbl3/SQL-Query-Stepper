---
schema_version: 1
id: sql-intermediate-cte
title: CTE — Viết truy vấn nhiều bước
description: 'Bài 09: WITH, nhiều CTE, so sánh derived table và giới hạn phạm vi.'
order: 3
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
  products:
  - product_id
  - name
  - unit_price
  - stock_quantity
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-subquery
status: published
---

# Bài 09. CTE — Common Table Expressions

Khi một truy vấn chứa nhiều subquery lồng nhau, việc theo dõi logic có thể khó khăn. **CTE** cho phép đặt tên các kết quả trung gian ngay đầu câu SQL bằng `WITH`, giúp chia bài toán thành nhiều bước rõ ràng.

## 1. Từ Derived Table đến CTE

Muốn xem trạng thái có từ 30 đơn, ta có thể viết subquery trong FROM. Hoặc viết CTE như sau:

```sql runnable
WITH status_counts AS (
    SELECT status, COUNT(*) AS order_count
    FROM orders
    GROUP BY status
)
SELECT status, order_count
FROM status_counts
WHERE order_count >= 30
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |

`WITH status_counts AS (...)` định nghĩa một kết quả được đặt tên. SELECT cuối đọc từ tên đó. CTE không tự tạo bảng lưu trữ lâu dài.

## 2. Hai CTE phụ thuộc nhau

Giả sử muốn tính giá trị tồn kho của năm sản phẩm đầu rồi chỉ giữ sản phẩm có giá trị từ 4.000 USD:

```sql runnable
WITH inventory_values AS (
    SELECT product_id, name,
           unit_price * stock_quantity AS inventory_value
    FROM products
    WHERE product_id BETWEEN 1 AND 5
), high_inventory AS (
    SELECT product_id, name, inventory_value
    FROM inventory_values
    WHERE inventory_value >= 4000
)
SELECT product_id, name, inventory_value
FROM high_inventory
ORDER BY inventory_value DESC, product_id;
```

| product_id | name | inventory_value |
|---:|---|---:|
| 1 | Product 1 | 7575.00 |
| 4 | Product 4 | 5200.00 |
| 3 | Product 3 | 4120.00 |

CTE thứ hai đọc kết quả của CTE thứ nhất. Cách này trình bày rõ hai giai đoạn: **tính toán** rồi **lọc**.

## 3. CTE kết hợp GROUP BY

```sql runnable
WITH selected_orders AS (
    SELECT order_id, status FROM orders WHERE order_id BETWEEN 1 AND 5
), status_counts AS (
    SELECT status, COUNT(*) AS order_count
    FROM selected_orders GROUP BY status
)
SELECT status, order_count
FROM status_counts
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 3 |
| placed | 1 |
| shipped | 1 |

Ở đây phạm vi tính là **năm đơn đầu**, không phải toàn bộ 120 đơn. Truy vấn cần ghi rõ phạm vi để tránh kết luận sai.

## 4. CTE, Derived Table và View

Derived Table là subquery trong FROM của truy vấn. CTE là một kết quả tạm đặt tên trong phạm vi câu lệnh. **View** là đối tượng database có định nghĩa truy vấn được lưu để sử dụng lại. CTE không tự tồn tại sau khi câu lệnh kết thúc.

## 5. CTE không mặc định chạy nhanh hơn

PostgreSQL có thể gộp hoặc materialize CTE tùy cấu trúc, số lần tham chiếu và bộ tối ưu. CTE là công cụ tổ chức logic, không phải bảo đảm hiệu năng. Hãy ưu tiên kết quả đúng và rõ ràng; sau này dùng EXPLAIN để xem kế hoạch thực thi.

## 6. CTE đệ quy

PostgreSQL hỗ trợ `WITH RECURSIVE` cho cây danh mục hoặc chuỗi quản lý nhiều cấp. **Runner Chalkline chưa cho phép CTE đệ quy**, nên các bài SQL Coding tại đây chỉ dùng CTE không đệ quy.

## Kết luận

CTE đặt tên các bước xử lý, giúp đọc và bảo trì truy vấn dễ hơn. Nó không thay thế mọi subquery và không phải bảng lưu trữ lâu dài.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- *Effective SQL*, John L. Viescas, Douglas J. Steele và Ben G. Clothier.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
