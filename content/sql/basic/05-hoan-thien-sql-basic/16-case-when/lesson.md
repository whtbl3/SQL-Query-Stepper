---
schema_version: 1
id: sql-basic-case-when
title: CASE WHEN — Tạo giá trị theo điều kiện
description: 'Bài 16: Phân loại sản phẩm, xử lý NULL và CASE nhiều nhánh.'
order: 1
estimated_minutes: 35
time_breakdown:
  reading: 20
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
  - unit_price
  orders:
  - order_id
  - status
  customers:
  - customer_id
  - email
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-basic-cast-chuyen-kieu
status: published
---

# Bài 16. CASE WHEN — Tạo giá trị theo điều kiện

`WHERE` lọc những dòng được giữ lại. Nhưng nếu muốn hiển thị **mọi sản phẩm** và thêm nhãn phân loại cho từng dòng, ta cần một biểu thức khác: `CASE`.

## 1. Phân loại sản phẩm mà không loại dòng

Năm sản phẩm đầu tiên trong Chalkline Store có giá 75, 30, 40, 50 và 10 USD. Ta muốn giá từ 50 USD trở lên thuộc nhóm High; những giá còn lại thuộc nhóm Low.

```sql runnable
SELECT
    product_id,
    unit_price,
    CASE
        WHEN unit_price >= 50 THEN 'High'
        ELSE 'Low'
    END AS price_group
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | unit_price | price_group |
|---:|---:|---|
| 1 | 75.00 | High |
| 2 | 30.00 | Low |
| 3 | 40.00 | Low |
| 4 | 50.00 | High |
| 5 | 10.00 | Low |

Khác với WHERE, CASE không tự loại dòng. Nó tạo **giá trị đầu ra** theo điều kiện. Cột `price_group` chỉ xuất hiện trong kết quả SELECT, không được ghi vào bảng gốc.

## 2. Cấu trúc CASE WHEN

```sql
CASE
    WHEN condition THEN result
    ELSE other_result
END
```

PostgreSQL chọn kết quả của nhánh `WHEN` đầu tiên có điều kiện TRUE. Nếu không có nhánh nào phù hợp, nó dùng `ELSE`. Nếu không viết ELSE, kết quả là NULL. `END` đóng biểu thức CASE, `AS` đặt tên cho cột kết quả.

## 3. Nhiều điều kiện và thứ tự WHEN

Ta muốn chia sản phẩm thành High (từ 50), Medium (từ 20 đến dưới 50) và Low (dưới 20):

```sql runnable
SELECT
    product_id,
    unit_price,
    CASE
        WHEN unit_price >= 50 THEN 'High'
        WHEN unit_price >= 20 THEN 'Medium'
        ELSE 'Low'
    END AS price_group
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | unit_price | price_group |
|---:|---:|---|
| 1 | 75.00 | High |
| 2 | 30.00 | Medium |
| 3 | 40.00 | Medium |
| 4 | 50.00 | High |
| 5 | 10.00 | Low |

Nếu kiểm tra `unit_price >= 20` trước, giá 75 USD đã thỏa điều kiện và bị gắn nhãn Medium. Vì vậy **thứ tự WHEN rất quan trọng**. Ngưỡng giá trong ví dụ chỉ là quy tắc phân loại cho bài học.

## 4. Dịch trạng thái đơn hàng thành nhãn dễ đọc

```sql runnable
SELECT
    order_id,
    status,
    CASE status
        WHEN 'completed' THEN 'Đã hoàn tất'
        WHEN 'shipped' THEN 'Đang vận chuyển'
        WHEN 'placed' THEN 'Đã đặt hàng'
        ELSE 'Trạng thái khác'
    END AS status_label
FROM orders
WHERE order_id IN (1, 4, 5)
ORDER BY order_id;
```

| order_id | status | status_label |
|---:|---|---|
| 1 | completed | Đã hoàn tất |
| 4 | shipped | Đang vận chuyển |
| 5 | placed | Đã đặt hàng |

Đây là dạng `CASE expression WHEN value`, tiện khi so sánh cùng một cột với nhiều giá trị cụ thể. Dạng `CASE WHEN condition` linh hoạt hơn cho các điều kiện khoảng hoặc phối hợp AND/OR.

## 5. CASE và NULL

Để phân biệt khách hàng đã cung cấp email và chưa có email, hãy dùng `IS NULL`, không dùng `= NULL`:

```sql runnable
SELECT
    customer_id,
    CASE WHEN email IS NULL THEN 'Chưa có email'
         ELSE 'Đã có email'
    END AS email_status
FROM customers
WHERE customer_id IN (1, 2, 4)
ORDER BY customer_id;
```

| customer_id | email_status |
|---:|---|
| 1 | Chưa có email |
| 2 | Chưa có email |
| 4 | Đã có email |

`COALESCE(email, 'Không có')` cho một giá trị thay thế; CASE cho phép trả về những nhãn khác nhau dựa vào điều kiện. Hai cách không có mục đích hoàn toàn giống nhau.

## 6. Kết hợp CASE với tổng hợp

```sql runnable
SELECT
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_orders
FROM orders;
```

| total_orders | completed_orders |
|---:|---:|
| 120 | 36 |

Mỗi đơn completed tạo 1, đơn khác tạo 0; SUM cộng lại. Ở Intermediate, chúng ta sẽ học kỹ hơn cách tạo nhiều chỉ số theo điều kiện.

## Kết luận

CASE tạo giá trị dựa trên điều kiện mà không tự lọc dòng. Hãy kiểm tra thứ tự WHEN, dùng ELSE để có kết quả thay thế và nhớ `IS NULL` khi làm việc với dữ liệu thiếu.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
