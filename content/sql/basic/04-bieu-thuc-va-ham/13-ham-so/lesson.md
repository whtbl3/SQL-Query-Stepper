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

Ở Bài 12, ta đã tính được giá trị mới cho từng dòng sản phẩm. Lần này, kho cần biết phải chuẩn bị bao nhiêu thùng cho từng loại hàng. Nếu phép chia cho khoảng 8,42 thùng, cần 9 thùng để chứa hết và chỉ có 8 thùng đầy. Ta sẽ dùng các hàm khác nhau cho hai câu hỏi đó, rồi tìm giá gần một mức tham chiếu. Trong các báo cáo đọc bảng `products`, mỗi dòng kết quả vẫn đại diện cho một sản phẩm.

## ROUND — Làm tròn kết quả

Chalkline Store có các mức giá:

| product_id | unit_price |
|---|---:|
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |

Giả sử mỗi mức giá được chia thành 12 phần bằng nhau. `ROUND` nhận giá trị cần làm tròn ở đối số đầu tiên và số chữ số thập phân cần giữ ở đối số thứ hai.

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

`ROUND(unit_price / 12, 2)` thực hiện phép chia trước, sau đó làm tròn đến hai chữ số thập phân. Với sản phẩm 3, giá có kiểu `numeric` nên `40.00 / 12` cho kết quả xấp xỉ `3.333…`. Làm tròn kết quả này được `3.33`.

Với dữ liệu `numeric` như giá trong bài, `ROUND` mặc định làm tròn đến số nguyên gần nhất nếu bỏ đối số thứ hai, tương đương truyền `0`. Khi số nằm đúng giữa hai kết quả, PostgreSQL chọn số xa 0 hơn. Hãy thử hai điểm giữa để thấy hướng làm tròn cho cả số dương và số âm.

```sql runnable
SELECT
    ROUND(2.5) AS positive_midpoint,
    ROUND(-2.5) AS negative_midpoint;
```

| positive_midpoint | negative_midpoint |
|---:|---:|
| 3 | -3 |

## CEIL — Làm tròn lên để đủ số thùng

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

Theo dấu số tồn 101 của sản phẩm 1. Với `101 / 12.0`, `CEIL` nhận khoảng 8.42 và trả 9. Với `101 / 12`, PostgreSQL chia hai số nguyên và trả 8 ngay ở bước chia. `CEIL(8)` vẫn bằng 8, chỉ đủ chỗ cho 96 món.

## FLOOR — Đếm số thùng đầy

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

Tám thùng đầy chứa `8 × 12 = 96` món. Năm món còn lại cần thùng thứ chín. Để kiểm tra điều gì xảy ra quanh một điểm chia hết, thử thùng giả định chứa 6 món và theo dõi số thùng cần lẫn số thùng đầy.

| Số món | Phép chia thập phân | Số thùng cần (CEIL) | Số thùng đầy (FLOOR) |
|---:|---:|---:|---:|
| 11 | 11 / 6.0 ≈ 1.83 | 2 | 1 |
| 12 | 12 / 6.0 = 2 | 2 | 2 |
| 13 | 13 / 6.0 ≈ 2.17 | 3 | 2 |

Khi vừa đủ 12 món, hai hàm cùng trả 2. Thêm món thứ 13 thì cần chuẩn bị thùng thứ ba. Làm tròn gần nhất bằng `ROUND(13.0 / 6)` chỉ cho 2 thùng, tức chỗ cho 12 món.

## So sánh ba cách làm tròn

| Giá trị | ROUND đến số nguyên | CEIL | FLOOR |
|---:|---:|---:|---:|
| 6.25 | 6 | 7 | 6 |
| 6.75 | 7 | 7 | 6 |
| 2.50 | 3 | 3 | 2 |
| 7.00 | 7 | 7 | 7 |

Với số âm, hãy đặt đầu vào giữa hai số nguyên. Số `-2.2` nằm giữa `-3` và `-2`. `CEIL` chọn đầu trên và `FLOOR` chọn đầu dưới.

```sql runnable
SELECT CEIL(-2.2) AS rounded_up, FLOOR(-2.2) AS rounded_down;
```

| rounded_up | rounded_down |
|---:|---:|
| -2 | -3 |

## ABS — Đo mức chênh lệch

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

Nếu còn cần biết giá cao hay thấp hơn mốc, giữ thêm cột `unit_price - 50` để đọc dấu. Để tìm **ba sản phẩm có giá gần 50 USD nhất** trên cả bảng, hãy sắp xếp theo khoảng cách tăng dần.

```sql runnable
SELECT
    product_id,
    unit_price,
    ABS(unit_price - 50) AS price_difference
FROM products
ORDER BY price_difference ASC, product_id ASC
LIMIT 3;
```

| product_id | unit_price | price_difference |
|---:|---:|---:|
| 4 | 50.00 | 0.00 |
| 9 | 50.00 | 0.00 |
| 14 | 50.00 | 0.00 |

Khi bỏ `WHERE`, các sản phẩm khác có giá 50.00 như 19, 24 và 29 cũng có khoảng cách bằng 0. `ORDER BY` từ Bài 06 sắp theo khoảng cách trước, rồi dùng `product_id ASC` để xếp các dòng đồng hạng theo mã tăng dần. `LIMIT 3` giữ ba dòng đầu trong thứ tự đó. Nếu bỏ khóa sắp xếp thứ hai, PostgreSQL có thể chọn ba mã khác trong các dòng có khoảng cách bằng 0.

## Chọn hàm theo câu hỏi

| Bạn cần làm gì? | Hàm phù hợp |
|---|---|
| Hiển thị giá với hai chữ số thập phân | `ROUND(value, 2)` |
| Chuẩn bị đủ số thùng để chứa hết hàng | `CEIL(quantity / capacity)` (chia thập phân) |
| Tính số thùng có đủ số lượng | `FLOOR(quantity / capacity)` (chia thập phân) |
| Tìm chênh lệch giá không xét dấu | `ABS(value - target)` |

Các ví dụ giá tiền dùng kiểu `numeric`. PostgreSQL có thể xử lý điểm giữa của `ROUND` trên kiểu dấu phẩy động `double precision` theo quy tắc của nền tảng chạy cơ sở dữ liệu.

## Kết luận

- `ROUND` làm tròn theo số chữ số được yêu cầu.
- `CEIL` và `FLOOR` có ý nghĩa khác nhau: đủ số đơn vị hay chỉ tính đơn vị đầy.
- `ABS` giúp tính khoảng cách không phụ thuộc dấu âm/dương.
- Chú ý phép chia số nguyên trước khi sử dụng hàm làm tròn.
