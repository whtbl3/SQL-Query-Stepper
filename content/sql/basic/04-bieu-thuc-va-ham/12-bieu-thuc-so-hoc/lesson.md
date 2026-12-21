---
schema_version: 1
id: sql-basic-bieu-thuc-so-hoc
title: Biểu thức số học trong SELECT
description: 'Bài 12: Tính toán với các cột bằng toán tử số học và đặt bí danh.'
order: 1
estimated_minutes: 30
time_breakdown:
  reading: 19
  practice: 8
  quiz: 3
dataset_id: sales_orders_v1
tables_used: [products]
columns_used:
  products: [product_id, name, unit_price, stock_quantity]
replaces_legacy_id: basic-05
supersedes_pilot_ids: []
prerequisites: [sql-basic-group-by-having]
status: published
---

# Bài 12. Biểu thức số học trong SELECT

Cửa hàng muốn biết giá trị tồn kho theo giá niêm yết của từng sản phẩm. Ở Bài 11, `GROUP BY` cho một kết quả mỗi nhóm. Lần này, mỗi dòng đầu vào và mỗi dòng kết quả đều đại diện cho một sản phẩm. Ta sẽ nhân giá một món với số món còn trong kho ngay trên từng dòng.

## Tính một cột mới từ dữ liệu có sẵn

Hãy xem ba sản phẩm trong Chalkline Store:

| product_id | name | unit_price |
|---|---|---:|
| 1 | Product 1 | 75.00 |
| 2 | Product 2 | 30.00 |
| 3 | Product 3 | 40.00 |

`unit_price` là giá bán niêm yết cho một đơn vị sản phẩm, tính bằng USD. Nếu muốn xem giá **gấp đôi**, hãy viết:

```sql runnable
SELECT
    product_id,
    unit_price,
    unit_price * 2 AS double_price
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | double_price |
|---|---:|---:|
| 1 | 75.00 | 150.00 |
| 2 | 30.00 | 60.00 |
| 3 | 40.00 | 80.00 |

`unit_price * 2` là một **biểu thức**, tức công thức tạo ra một giá trị. PostgreSQL lấy giá của mỗi dòng và nhân với 2. `AS double_price` đặt bí danh cho cột kết quả. Bỏ `AS double_price` và đọc riêng sản phẩm 1 để xem tên PostgreSQL tự chọn cho biểu thức này.

```sql runnable
SELECT unit_price * 2
FROM products
WHERE product_id = 1;
```

| ?column? |
|---:|
| 150.00 |

PostgreSQL đặt tên cột này là `?column?` và giá trị vẫn là 150.00. Bí danh giúp người đọc nhận ra ý nghĩa của cột ngay trong kết quả.

## Các toán tử số học

PostgreSQL hỗ trợ những phép tính quen thuộc:

| Toán tử | Phép tính | Ví dụ |
|---|---|---|
| `+` | Cộng | `unit_price + 10` |
| `-` | Trừ | `stock_quantity - 5` |
| `*` | Nhân | `unit_price * 2` |
| `/` | Chia | `unit_price / 2` |
| `%` | Chia lấy phần dư | `stock_quantity % 2` |

### Cộng và trừ

Nếu cửa hàng muốn thử mức giá tăng thêm 10 USD:

```sql runnable
SELECT
    product_id,
    unit_price,
    unit_price + 10 AS increased_price
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | increased_price |
|---|---:|---:|
| 1 | 75.00 | 85.00 |
| 2 | 30.00 | 40.00 |
| 3 | 40.00 | 50.00 |

Phép trừ cũng tương tự. Bảng `products` có cột `stock_quantity` là số sản phẩm còn trong kho:

| product_id | stock_quantity |
|---|---:|
| 1 | 101 |
| 2 | 102 |
| 3 | 103 |

Nếu giả sử mỗi sản phẩm vừa bán được 10 đơn vị, chúng ta tính số hàng còn lại:

```sql runnable
SELECT
    product_id,
    stock_quantity,
    stock_quantity - 10 AS remaining_stock
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | stock_quantity | remaining_stock |
|---|---:|---:|
| 1 | 101 | 91 |
| 2 | 102 | 92 |
| 3 | 103 | 93 |

Đây là một phép tính để xem kết quả, không phải thao tác xuất kho.

### Nhân hai cột

Người quản lý muốn ước tính giá trị niêm yết của hàng tồn kho. Với Product 1, giá 75 USD và tồn kho 101 đơn vị, nên giá trị là `75 × 101 = 7575` USD.

```sql runnable
SELECT
    product_id,
    unit_price,
    stock_quantity,
    unit_price * stock_quantity AS inventory_value
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | stock_quantity | inventory_value |
|---|---:|---:|---:|
| 1 | 75.00 | 101 | 7575.00 |
| 2 | 30.00 | 102 | 3060.00 |
| 3 | 40.00 | 103 | 4120.00 |

`unit_price * stock_quantity` đọc hai cột trong cùng một dòng. Giá tính bằng USD mỗi món, nhân với số món cho ra USD theo giá niêm yết. Giữ nguyên giá 75.00 của sản phẩm 1 và thử hai số lượng giả định. Trường hợp thứ nhất đã kiểm kê và thấy hết hàng. Trường hợp thứ hai chưa biết số lượng. `NULL::integer` biểu diễn một giá trị thiếu có kiểu số nguyên.

```sql runnable
SELECT
    unit_price * 0 AS zero_stock_value,
    unit_price * NULL::integer AS unknown_stock_value
FROM products
WHERE product_id = 1;
```

| zero_stock_value | unknown_stock_value |
|---:|---:|
| 0.00 | NULL |

Với tồn kho bằng 0, giá trị tồn bằng 0.00 USD. Với số lượng `NULL`, phép nhân trả `NULL` vì thiếu số lượng để tính.

## Chia và cách SQL xử lý số nguyên

Giả sử chia giá sản phẩm thành ba phần bằng nhau:

```sql runnable
SELECT
    product_id,
    unit_price,
    ROUND(unit_price / 3, 2) AS price_per_part
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | price_per_part |
|---|---:|---:|
| 1 | 75.00 | 25.00 |
| 2 | 30.00 | 10.00 |
| 3 | 40.00 | 13.33 |

Dấu `/` thực hiện phép chia. `ROUND(..., 2)` làm tròn đến hai chữ số thập phân; bạn đã gặp hàm này ở Bài 09.

Thử chia với số nguyên dương, số nguyên âm và số thập phân.

```sql runnable
SELECT
    5 / 2 AS integer_result,
    -5 / 2 AS negative_integer_result,
    5.0 / 2 AS decimal_result;
```

| integer_result | negative_integer_result | decimal_result |
|---:|---:|---:|
| 2 | -2 | 2.5 |

Khi cả hai toán hạng là số nguyên, PostgreSQL cắt phần lẻ về 0. Do đó `-5 / 2` được `-2`. Với `5.0 / 2`, toán hạng `5.0` có kiểu `numeric`, nên kết quả giữ phần lẻ.

Mẫu số bằng 0 gây lỗi. Nếu nghiệp vụ quy định tỷ lệ với mẫu số 0 là chưa xác định, dùng `5.0 / NULLIF(0, 0)`. Hàm `NULLIF` từ Bài 09 trả `NULL` khi hai đối số bằng nhau, nên phép chia này cũng trả `NULL`.

## Phần dư với toán tử %

Giả sử mỗi hộp chứa đúng hai sản phẩm. Nếu đang có 101 sản phẩm, sau khi chia thành từng cặp sẽ dư một sản phẩm.

```sql runnable
SELECT
    product_id,
    stock_quantity,
    stock_quantity % 2 AS remaining_items
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | stock_quantity | remaining_items |
|---|---:|---:|
| 1 | 101 | 1 |
| 2 | 102 | 0 |
| 3 | 103 | 1 |

`% 2` trả về phần dư sau khi chia cho 2. Nếu kết quả bằng 0, số lượng đó là số chẵn; nếu bằng 1, số lượng đó là số lẻ (với số lượng không âm).

## Thứ tự thực hiện và dấu ngoặc

Hãy so sánh:

```sql runnable
SELECT
    2 + 3 * 4 AS result_a,
    (2 + 3) * 4 AS result_b;
```

| result_a | result_b |
|---:|---:|
| 14 | 20 |

Trong `2 + 3 * 4`, phép nhân được thực hiện trước, nên kết quả là `14`. Còn `(2 + 3) * 4` cộng trong ngoặc trước nên bằng `20`.

Giả sử cần tính giá sau khi giảm 10%:

```sql runnable
SELECT
    product_id,
    unit_price,
    ROUND(unit_price * (1 - 0.10), 2) AS discounted_price
FROM products
WHERE product_id IN (1, 2, 3)
ORDER BY product_id;
```

| product_id | unit_price | discounted_price |
|---|---:|---:|
| 1 | 75.00 | 67.50 |
| 2 | 30.00 | 27.00 |
| 3 | 40.00 | 36.00 |

PostgreSQL tính `1 - 0.10` trong ngoặc trước được `0.90`, tức 90% giá ban đầu. Với sản phẩm 1, `75.00 × 0.90 = 67.50` USD. Viết `unit_price - 0.10` sẽ áp dụng một mức giảm cố định 0.10 USD.

## Phép tính trong SELECT không sửa dữ liệu nguồn

Cột `discounted_price` chỉ xuất hiện trong kết quả của truy vấn vừa chạy. Đọc lại cột `unit_price` của sản phẩm 1 để kiểm tra giá đang lưu.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id = 1;
```

| product_id | unit_price |
|---:|---:|
| 1 | 75.00 |

## Kết luận

- Bạn có thể đặt phép cộng, trừ, nhân, chia và chia lấy phần dư ngay trong `SELECT`.
- Biểu thức có thể kết hợp các cột và giá trị cố định; `AS` giúp đặt tên cột kết quả.
- Hãy chú ý phép chia số nguyên và dùng dấu ngoặc khi biểu thức có nhiều phép tính.
