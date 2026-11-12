---
schema_version: 1
id: sql-basic-ham-so
title: Các hàm số trong SQL
description: 'Bài 13: Làm tròn, lấy giá trị tuyệt đối và tính số thùng từ dữ liệu.'
order: 2
estimated_minutes: 30
time_breakdown:
  reading: 19
  practice: 8
  quiz: 3
dataset_id: sales_orders_v1
tables_used: [products]
columns_used:
  products: [product_id, unit_price, stock_quantity]
replaces_legacy_id: basic-26
supersedes_pilot_ids: []
prerequisites: [sql-basic-bieu-thuc-so-hoc]
status: published
---

# Bài 13. Các hàm số trong SQL — ROUND, ABS, CEIL và FLOOR

Ở Bài 12, bạn đã biết tính toán trong `SELECT`. Nhưng nếu phép chia cho ra `8.42` thùng hàng, chúng ta phải chuẩn bị bao nhiêu thùng? Nếu sản phẩm đắt hơn hoặc rẻ hơn giá chuẩn, làm sao đo được **mức chênh lệch** mà không quan tâm dấu âm hay dương?

Các hàm `ROUND`, `CEIL`, `FLOOR` và `ABS` giúp giải quyết những câu hỏi đó.

## 1. ROUND — Làm tròn kết quả

Chalkline Store có các mức giá:

| product_id | unit_price |
|---|---:|
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |

Giả sử mỗi mức giá được chia thành 12 phần bằng nhau:

```sql runnable
SELECT
    product_id,
    unit_price,
    ROUND(unit_price / 12, 2) AS price_per_part
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | price_per_part |
|---|---:|---:|
| 1 | 75.00 | 6.25 |
| 2 | 30.00 | 2.50 |
| 3 | 40.00 | 3.33 |

`ROUND(unit_price / 12, 2)` thực hiện phép chia trước, sau đó làm tròn đến hai chữ số thập phân. Với Product 3, `40 / 12` có phần lẻ kéo dài nên sau khi làm tròn còn `3.33`.

Nếu muốn làm tròn đến số nguyên, hãy đổi tham số thứ hai thành `0`:

```sql
ROUND(unit_price / 12, 0)
```

## 2. CEIL — Làm tròn lên để đủ số thùng

Một thùng chứa **tối đa 12 sản phẩm**. Trong kho đang có:

| product_id | stock_quantity |
|---|---:|
| 1 | 101 |
| 2 | 102 |
| 3 | 103 |

101 sản phẩm chia cho 12 bằng khoảng 8.42 thùng. Không thể chuẩn bị 8.42 thùng, nên để chứa hết hàng cần **9 thùng**.

`CEIL` trả về số nguyên nhỏ nhất **lớn hơn hoặc bằng** số đầu vào.

```sql runnable
SELECT
    product_id,
    stock_quantity,
    CEIL(stock_quantity / 12.0) AS boxes_needed
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | stock_quantity | boxes_needed |
|---|---:|---:|
| 1 | 101 | 9 |
| 2 | 102 | 9 |
| 3 | 103 | 9 |

Tại sao là `12.0` mà không phải `12`? Vì `stock_quantity` là số nguyên. Dùng `12.0` giúp phép chia giữ phần thập phân **trước khi** `CEIL` làm tròn. Nếu viết `stock_quantity / 12`, phép chia số nguyên có thể bỏ phần lẻ trước và làm kết quả sai.

## 3. FLOOR — Đếm số thùng đầy

Vẫn là 101 sản phẩm, nhưng bây giờ câu hỏi khác: có thể đóng **bao nhiêu thùng đầy 12 sản phẩm**? Chỉ có 8 thùng đầy, vì số sản phẩm còn lại chưa đủ thêm một thùng.

`FLOOR` trả về số nguyên lớn nhất **nhỏ hơn hoặc bằng** số đầu vào.

```sql runnable
SELECT
    product_id,
    stock_quantity,
    FLOOR(stock_quantity / 12.0) AS full_boxes
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | stock_quantity | full_boxes |
|---|---:|---:|
| 1 | 101 | 8 |
| 2 | 102 | 8 |
| 3 | 103 | 8 |

Cùng một dữ liệu, `CEIL` trả lời “cần mấy thùng để chứa hết”, còn `FLOOR` trả lời “có bao nhiêu thùng đầy”.

## 4. So sánh ba cách làm tròn

| Giá trị | ROUND đến số nguyên | CEIL | FLOOR |
|---:|---:|---:|---:|
| 6.25 | 6 | 7 | 6 |
| 6.75 | 7 | 7 | 6 |
| 2.50 | 3 | 3 | 2 |
| 7.00 | 7 | 7 | 7 |

`ROUND` làm tròn theo độ chính xác yêu cầu. `CEIL` chọn số nguyên nhỏ nhất không bé hơn giá trị ban đầu; `FLOOR` chọn số nguyên lớn nhất không lớn hơn giá trị ban đầu.

Với số âm, điều này vẫn đúng:

```sql runnable
SELECT CEIL(-2.2) AS rounded_up, FLOOR(-2.2) AS rounded_down;
```

| rounded_up | rounded_down |
|---:|---:|
| -2 | -3 |

`FLOOR(-2.2)` bằng `-3`, không phải `-2`. Vì vậy, `FLOOR` không đơn thuần là xóa phần thập phân.

## 5. ABS — Đo mức chênh lệch

Giả sử mức giá tham chiếu là **50 USD**. Có sản phẩm cao hơn 50 USD, có sản phẩm thấp hơn. Nếu chỉ quan tâm chênh lệch **bao nhiêu USD**, chúng ta dùng giá trị tuyệt đối.

| product_id | unit_price | unit_price - 50 |
|---|---:|---:|
| 1 | 75.00 | 25.00 |
| 2 | 30.00 | -20.00 |
| 3 | 40.00 | -10.00 |
| 4 | 50.00 | 0.00 |

`ABS` biến số âm thành độ lớn không có dấu âm, đồng thời giữ nguyên độ lớn của số dương:

```sql runnable
SELECT
    product_id,
    unit_price,
    ABS(unit_price - 50) AS price_difference
FROM products
WHERE product_id IN (1, 2, 3, 4)
ORDER BY product_id;
```

| product_id | unit_price | price_difference |
|---|---:|---:|
| 1 | 75.00 | 25.00 |
| 2 | 30.00 | 20.00 |
| 3 | 40.00 | 10.00 |
| 4 | 50.00 | 0.00 |

Nếu muốn tìm **ba sản phẩm có giá gần 50 USD nhất**, hãy sắp xếp theo chênh lệch tăng dần:

```sql runnable
SELECT
    product_id,
    unit_price,
    ABS(unit_price - 50) AS price_difference
FROM products
ORDER BY price_difference ASC, product_id ASC
LIMIT 3;
```

Câu SQL sẽ ưu tiên sản phẩm có độ chênh lệch nhỏ nhất. Bạn đã biết `ORDER BY` và `LIMIT` từ Bài 06.

## 6. Chọn hàm theo câu hỏi

| Bạn cần làm gì? | Hàm phù hợp |
|---|---|
| Hiển thị giá với hai chữ số thập phân | `ROUND(value, 2)` |
| Chuẩn bị đủ số thùng để chứa hết hàng | `CEIL(quantity / capacity)` (chia thập phân) |
| Tính số thùng có đủ số lượng | `FLOOR(quantity / capacity)` (chia thập phân) |
| Tìm chênh lệch giá không xét dấu | `ABS(value - target)` |

## Kết luận

- `ROUND` làm tròn theo số chữ số được yêu cầu.
- `CEIL` và `FLOOR` có ý nghĩa khác nhau: đủ số đơn vị hay chỉ tính đơn vị đầy.
- `ABS` giúp tính khoảng cách không phụ thuộc dấu âm/dương.
- Chú ý phép chia số nguyên trước khi sử dụng hàm làm tròn.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition — biểu thức và hàm SQL.
- *SQL For Dummies*, Allen G. Taylor, 9th Edition — tính toán với SQL.
- [PostgreSQL 16 — Mathematical Functions and Operators](https://www.postgresql.org/docs/16/functions-math.html).
