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

Tệp nhập kho gửi số lượng 101 dưới dạng văn bản. Để tính với số lượng đó, ta cần chuyển giá trị sang kiểu số. Sau đó, ta sẽ thử chia đôi tồn kho trên ba dòng trong `products`. Mỗi dòng vẫn là một sản phẩm và sẽ cho thấy kết quả khi chuyển kiểu ở hai vị trí trong phép chia.

## Phân biệt giá trị và kiểu dữ liệu

`101` là số nguyên. `'101'` là giá trị viết trực tiếp trong dấu nháy, gọi là literal. PostgreSQL ban đầu gán kiểu `unknown` cho literal này rồi xác định kiểu dựa vào ngữ cảnh. Dùng `CAST` để chỉ rõ kiểu số nguyên trước khi cộng.

```sql runnable
SELECT CAST('101' AS INT) + 1 AS next_number;
```

| next_number |
|---:|
| 102 |

Trong `CAST(expression AS data_type)`, `data_type` là kiểu đích. Ở đây PostgreSQL đọc `'101'` thành số nguyên 101 rồi cộng 1. Để thấy phép chuyển từ một đầu vào đã có kiểu văn bản, dùng `CAST('101'::text AS INT) + 1`. Cả hai cách đều cho 102. Ta sẽ gặp lại cú pháp `::` bên dưới.

## Chuyển sang kiểu số, văn bản và ngày

```sql runnable
SELECT
    CAST('25' AS INT) AS quantity,
    CAST('75.50' AS DECIMAL(12,2)) AS amount,
    CAST('2024-02-29' AS DATE) AS sample_date;
```

| quantity | amount | sample_date |
|---:|---:|---|
| 25 | 75.50 | 2024-02-29 |

`INT` lưu số nguyên. `DATE` biểu diễn ngày hợp lệ như 29/02/2024 trong bài ngày giờ. Trong PostgreSQL, `DECIMAL` và `numeric` là hai tên của cùng một kiểu số thập phân chính xác. Với `numeric(12,2)`, 12 là tổng số chữ số tối đa (precision), còn 2 là số chữ số sau dấu thập phân (scale). Giá trị có thể có tối đa 10 chữ số trước dấu thập phân. PostgreSQL làm tròn theo scale rồi báo lỗi nếu phần trước dấu thập phân vượt giới hạn.

```sql runnable
SELECT
    75.505::numeric AS unrestricted_amount,
    75.505::numeric(12,2) AS two_decimal_places,
    75.505::numeric(12) AS zero_decimal_places;
```

| unrestricted_amount | two_decimal_places | zero_decimal_places |
|---:|---:|---:|
| 75.505 | 75.51 | 76 |

Bỏ cả hai tham số trong `numeric` thì PostgreSQL giữ `75.505` mà không ép số chữ số sau dấu thập phân. Chọn scale 2 thì `75.505` được làm tròn thành `75.51`. Chỉ khai báo precision như `numeric(12)` thì scale mặc định là 0, nên kết quả là `76`.

## Cú pháp :: của PostgreSQL

PostgreSQL còn có cách viết ngắn:

```sql runnable
SELECT '101'::INT + 1 AS next_number;
```

| next_number |
|---:|
| 102 |

`CAST('101' AS INT)` và `'101'::INT` có cùng mục đích. `CAST` là cú pháp tiêu chuẩn; `::` rất phổ biến trong PostgreSQL.

## Tránh mất phần lẻ trong phép chia

Hãy xét tồn kho của ba sản phẩm:

| product_id | stock_quantity |
|---:|---:|
| 1 | 101 |
| 2 | 102 |
| 3 | 103 |

Ở Bài 12, bạn đã thấy phép chia hai số nguyên cắt phần lẻ về 0. Với sản phẩm 1, hãy theo dõi xem phép chia nhận kiểu nào khi đặt `::numeric` sau hoặc trước dấu `/`.

```sql runnable
SELECT
    product_id,
    stock_quantity,
    (stock_quantity / 2)::numeric AS cast_after,
    stock_quantity::numeric / 2 AS cast_before
FROM products
WHERE product_id BETWEEN 1 AND 3
ORDER BY product_id;
```

| product_id | stock_quantity | cast_after | cast_before |
|---:|---:|---:|---:|
| 1 | 101 | 50 | 50.5 |
| 2 | 102 | 51 | 51 |
| 3 | 103 | 51 | 51.5 |

Ở cột `cast_after`, PostgreSQL tính `101 / 2` thành 50 rồi chuyển 50 sang `numeric`. Ở cột `cast_before`, PostgreSQL chuyển 101 sang `numeric` trước, nên phép chia giữ được phần lẻ và trả 50.5. Sản phẩm 2 có số tồn chia hết cho 2, nên hai cột đều bằng 51.

## Chuyển số thành văn bản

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

Hai ô của sản phẩm 1 cùng hiển thị `75.00`. Ô `unit_price` có kiểu `numeric` và dùng được trong phép tính. Ô `price_text` là giá trị `text` trong kết quả. Bảng vẫn lưu `unit_price` dưới dạng số.

## Lỗi chuyển đổi và NULL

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

## Chọn đúng công cụ

Dùng `CAST` khi phép tính cần một kiểu khác, như chuyển `'12.50'::text` sang `numeric` để cộng tiền. Dùng `ROUND` khi muốn làm tròn một giá trị số đến số chữ số đã chọn.

Với mã kho `'0012'`, chuyển sang `integer` cho 12 và làm mất hai số 0 đầu. Nếu hệ thống dùng mã kho bốn ký tự thì hãy giữ kiểu văn bản. Chuyển `'-5'` sang số nguyên cũng thành công, nhưng việc cho phép tồn kho âm là một quy tắc nghiệp vụ riêng.

Khi lấy ngày từ `TIMESTAMPTZ`, PostgreSQL xác định ngày theo múi giờ phiên nếu chuyển trực tiếp bằng `::date`. Với đơn giả định 101 của Bài 14, ép kiểu trực tiếp trong phiên UTC cho ngày 28/02/2026. Đổi sang giờ cửa hàng bằng `AT TIME ZONE 'Asia/Ho_Chi_Minh'` trước rồi ép kiểu cho ngày 01/03/2026.

## Kết luận

`CAST(expression AS type)` và `expression::type` chuyển giá trị sang kiểu phù hợp. Hãy kiểm tra nội dung đầu vào và chú ý phép chia số nguyên. Ở Bài 16, chúng ta sẽ dùng CASE WHEN để tạo giá trị theo điều kiện.
