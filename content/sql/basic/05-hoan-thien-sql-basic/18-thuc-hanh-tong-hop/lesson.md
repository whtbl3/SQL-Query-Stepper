---
schema_version: 1
id: sql-basic-thuc-hanh-tong-hop
title: Thực hành tổng hợp SQL Basic
description: 'Bài 18: Tổng hợp kỹ năng SELECT, WHERE, GROUP BY, HAVING, CASE và hàm SQL.'
order: 3
estimated_minutes: 45
time_breakdown:
  reading: 30
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- orders
- products
- customers
columns_used:
  orders:
  - order_id
  - status
  products:
  - product_id
  - unit_price
  - stock_quantity
  customers:
  - customer_id
  - name
  - email
replaces_legacy_id: basic-50
supersedes_pilot_ids: []
prerequisites:
- sql-basic-cau-select-hoan-chinh
status: published
---

# Bài 18. Thực hành tổng hợp SQL Basic

Đây là bài kết thúc SQL Basic. Chúng ta không giới thiệu thêm cú pháp mới, mà luyện cách chuyển yêu cầu tại Chalkline Store thành những câu truy vấn có kết quả đáng tin cậy.

## 1. Bạn đã biết những gì?

Từ Bài 01–03, chúng ta hiểu database, bảng, khóa, quan hệ giữa các bảng, kiểu dữ liệu và NULL. Từ Bài 04–08, chúng ta học SELECT, FROM, WHERE, ORDER BY, LIMIT, DISTINCT, IN, BETWEEN và LIKE. Các bài tiếp theo bổ sung hàm SQL, COUNT/SUM/AVG, GROUP BY, HAVING, biểu thức số học, CAST và CASE.

Trong phần tổng kết này, chúng ta chỉ dùng các kỹ thuật **trên một bảng tại một thời điểm**. JOIN nhiều bảng sẽ bắt đầu ở SQL Intermediate.

## 2. Đọc yêu cầu nghiệp vụ

Ví dụ: “Trong từng trạng thái đơn hàng, có bao nhiêu đơn? Chỉ xem các trạng thái có từ 27 đơn trở lên.”

Ta phải xác định bảng `orders`, cột `status`, phép đếm `COUNT(*)`, cấp nhóm `status` và điều kiện trên số dòng của từng nhóm.

```sql runnable
SELECT status, COUNT(*) AS order_count
FROM orders
GROUP BY status
HAVING COUNT(*) >= 27
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |
| shipped | 27 |

Bảng kết quả có ba dòng vì chỉ ba trạng thái đạt ngưỡng. Nó không nói gì về những trạng thái bị loại, trừ khi ta xem tổng thể dữ liệu ban đầu.

## 3. Tính toán đúng với ý nghĩa nghiệp vụ

Người quản lý muốn xem giá trị niêm yết của hàng tồn kho từng sản phẩm. Từ bảng `products`, ta có `unit_price` và `stock_quantity`.

```sql runnable
SELECT
    product_id,
    unit_price,
    stock_quantity,
    unit_price * stock_quantity AS inventory_value
FROM products
WHERE product_id BETWEEN 1 AND 3
ORDER BY product_id;
```

| product_id | unit_price | stock_quantity | inventory_value |
|---:|---:|---:|---:|
| 1 | 75.00 | 101 | 7575.00 |
| 2 | 30.00 | 102 | 3060.00 |
| 3 | 40.00 | 103 | 4120.00 |

Đây là giá trị theo **giá niêm yết**, không phải doanh thu hay giá vốn. Một kết quả số học đúng vẫn có thể bị hiểu sai nếu người đọc không hiểu định nghĩa chỉ số.

## 4. Không nhầm NULL và không có dòng

Một khách hàng chưa có email có `email IS NULL`, nhưng đó vẫn là một bản ghi khách hàng. Truy vấn không trả về dòng nào không đồng nghĩa với dữ liệu bị lỗi: có thể không có bản ghi thỏa điều kiện.

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE email IS NULL
ORDER BY customer_id;
```

| customer_id | name | email |
|---:|---|---|
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |

Nhớ dùng `IS NULL` thay vì `= NULL`.

## 5. Quy trình giải một bài tập SQL

1. Xác định đối tượng: khách hàng, đơn hàng hay sản phẩm.
2. Xác định bảng/cột và kiểu dữ liệu.
3. Viết SELECT/FROM đơn giản, sau đó thêm WHERE khi cần.
4. Nếu là báo cáo tổng hợp, chọn GROUP BY và các hàm tổng hợp đúng mục tiêu.
5. Sắp xếp kết quả bằng ORDER BY; dùng khóa phụ nếu cần thứ tự ổn định.
6. Đối chiếu vài dòng kết quả và số lượng dòng với yêu cầu.

Đừng cố đưa tất cả những gì đã học vào một câu truy vấn. Dùng đúng công cụ cần thiết cho câu hỏi.

## 6. Chuẩn bị cho SQL Intermediate

Ở Basic, chúng ta đã hiểu mối quan hệ giữa bảng và khóa chính/khóa ngoại. Intermediate sẽ giúp biến những mối liên hệ này thành câu JOIN: ghép khách hàng với đơn hàng, đơn hàng với dòng sản phẩm, và hiểu tại sao JOIN có thể làm tăng số dòng.

## Kết luận

Sau khi hoàn thành Quiz và Practice tổng hợp, bạn đã đủ nền tảng để tự đọc yêu cầu cơ bản, viết SQL có điều kiện, tính toán và tổng hợp trên một bảng. Khóa Intermediate sẽ mở rộng sang truy vấn nhiều bảng và phân tích nâng cao.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
