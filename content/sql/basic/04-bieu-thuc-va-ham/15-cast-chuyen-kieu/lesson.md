---
schema_version: 1
id: sql-basic-cast-chuyen-kieu
title: CAST và chuyển đổi kiểu dữ liệu
description: 'Bài 15: CAST, kiểu số thập phân, cú pháp :: và lỗi chuyển kiểu.'
order: 4
estimated_minutes: 30
time_breakdown:
  reading: 15
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- products
columns_used:
  products:
  - product_id
  - unit_price
  - stock_quantity
replaces_legacy_id: basic-28
supersedes_pilot_ids: []
prerequisites:
- sql-basic-ngay-gio
status: published
---

# Bài 15. CAST và chuyển đổi kiểu dữ liệu

Ở những bài trước, chúng ta đã biết rằng dữ liệu có kiểu số, kiểu văn bản và kiểu ngày giờ. Nhưng điều gì xảy ra khi một giá trị được ghi bằng văn bản trong khi phép tính yêu cầu số? **Chuyển đổi kiểu dữ liệu** cho phép chúng ta biểu diễn giá trị bằng một kiểu khác khi giá trị đó hợp lệ.

## 1. Phân biệt giá trị và kiểu dữ liệu

`101` là số nguyên. `'101'` là chuỗi văn bản có hình thức giống một số. Để thực hiện phép cộng sau khi chuyển từ văn bản sang số nguyên, dùng `CAST`:

```sql runnable
SELECT CAST('101' AS INT) + 1 AS next_number;
```

| next_number |
|---:|
| 102 |

Cú pháp tổng quát là `CAST(expression AS data_type)`. PostgreSQL xem giá trị `'101'` như số nguyên và cộng thêm 1. Nó không tự sửa các chuỗi chứa ký tự không hợp lệ.

## 2. Chuyển sang kiểu số, văn bản và ngày

```sql runnable
SELECT
    CAST('25' AS INT) AS quantity,
    CAST('75.50' AS DECIMAL(12,2)) AS amount,
    CAST('2024-02-29' AS DATE) AS sample_date;
```

| quantity | amount | sample_date |
|---:|---:|---|
| 25 | 75.50 | 2024-02-29 |

`INT` lưu số nguyên; `DECIMAL(12,2)` biểu diễn số thập phân với hai chữ số sau dấu phẩy; `DATE` biểu diễn ngày hợp lệ. Ngày 29/02/2024 là hợp lệ vì năm 2024 nhuận. Ngược lại, chuỗi `'2024-02-30'` không thể chuyển thành DATE vì ngày đó không tồn tại.

## 3. Cú pháp :: của PostgreSQL

PostgreSQL còn có cách viết ngắn:

```sql runnable
SELECT '101'::INT + 1 AS next_number;
```

| next_number |
|---:|
| 102 |

`CAST('101' AS INT)` và `'101'::INT` có cùng mục đích. `CAST` là cú pháp tiêu chuẩn; `::` rất phổ biến trong PostgreSQL.

## 4. Tránh mất phần lẻ trong phép chia

Hãy xét tồn kho của ba sản phẩm:

| product_id | stock_quantity |
|---:|---:|
| 1 | 101 |
| 2 | 102 |
| 3 | 103 |

Nếu chia hai số nguyên `101 / 2`, PostgreSQL trả về 50, bỏ phần lẻ. Để giữ phần thập phân, ta chuyển số lượng sang DECIMAL trước phép chia:

```sql runnable
SELECT
    product_id,
    stock_quantity,
    ROUND(stock_quantity::DECIMAL / 2, 1) AS half_stock
FROM products
WHERE product_id BETWEEN 1 AND 3
ORDER BY product_id;
```

| product_id | stock_quantity | half_stock |
|---:|---:|---:|
| 1 | 101 | 50.5 |
| 2 | 102 | 51.0 |
| 3 | 103 | 51.5 |

CAST không chỉ thay đổi cách hiển thị: nó có thể thay đổi **kết quả tính toán** khi kiểu dữ liệu tham gia phép tính khác nhau.

## 5. Chuyển số thành văn bản

```sql runnable
SELECT
    product_id,
    unit_price,
    CAST(unit_price AS TEXT) AS price_text
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | price_text |
|---:|---:|---|
| 1 | 75.00 | 75.00 |
| 2 | 30.00 | 30.00 |
| 3 | 40.00 | 40.00 |

Hai cột có thể nhìn giống nhau nhưng `unit_price` là số để tính toán, còn `price_text` là văn bản. Biểu thức SELECT không thay đổi kiểu dữ liệu đang lưu trong bảng.

## 6. Lỗi chuyển đổi và NULL

Các biểu thức sau **không hợp lệ**, đừng chạy như bài thực hành đúng:

```sql
SELECT CAST('hello' AS INT);
SELECT CAST('2024-02-30' AS DATE);
```

PostgreSQL không thể biến `'hello'` thành số nguyên hay biến một ngày không tồn tại thành ngày hợp lệ. CAST không tự sửa dữ liệu sai. Còn nếu đầu vào là NULL, kết quả chuyển kiểu vẫn là NULL:

```sql runnable
SELECT CAST(NULL AS INT) AS missing_number;
```

| missing_number |
|---|
| NULL |

## 7. Chọn đúng công cụ

CAST dùng để chuyển đổi kiểu; ROUND để làm tròn số; còn định dạng đầu ra để đáp ứng cách trình bày. Không nên mặc định CAST sang INT là một cách làm tròn tiền. Chuyển một thời điểm thành DATE có thể bỏ phần giờ, vì vậy hãy xem thông tin nào phải được giữ lại.

## Kết luận

`CAST(expression AS type)` và `expression::type` chuyển giá trị sang kiểu phù hợp. Hãy kiểm tra nội dung đầu vào và chú ý phép chia số nguyên. Ở Bài 16, chúng ta sẽ dùng CASE WHEN để tạo giá trị theo điều kiện.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition.
- *SQL Queries for Mere Mortals*, John L. Viescas, 4th Edition.
- [PostgreSQL 16 Documentation](https://www.postgresql.org/docs/16/).
