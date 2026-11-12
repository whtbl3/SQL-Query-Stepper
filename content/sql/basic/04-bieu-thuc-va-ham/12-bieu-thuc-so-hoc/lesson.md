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

Ở Bài 11, chúng ta đã biết dùng `GROUP BY` để tính toán theo nhóm. Nhưng còn những phép tính đơn giản cho **từng sản phẩm** thì sao? Ví dụ: giá sau khi cộng thêm 10 USD, số hàng còn lại sau khi bán hoặc giá trị số hàng đang có trong kho.

Bạn không cần tạo thêm cột trong database. Chỉ cần viết phép tính ngay trong `SELECT`.

## 1. Tính một cột mới từ dữ liệu có sẵn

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

`unit_price * 2` nhân giá của **mỗi dòng** với 2. `AS double_price` đặt tên cho cột kết quả. Chúng ta vẫn dùng bảng `products` như trước; chỉ có đầu ra là thêm một cột được tính toán.

## 2. Các toán tử số học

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

`unit_price * stock_quantity` sử dụng hai cột trong cùng một dòng. Lưu ý: đây là giá trị **theo giá niêm yết**, không phải doanh thu và cũng không phải giá vốn.

## 3. Chia và cách SQL xử lý số nguyên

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

Nhưng hãy thử hai phép chia sau:

```sql runnable
SELECT
    5 / 2 AS integer_result,
    5.0 / 2 AS decimal_result;
```

| integer_result | decimal_result |
|---:|---:|
| 2 | 2.5 |

`5 / 2` là phép chia **hai số nguyên**, nên phần lẻ bị bỏ đi. Với `5.0 / 2`, PostgreSQL xử lý giá trị thập phân và giữ phần lẻ.

Vì vậy, khi tính tỷ lệ, hãy chú ý kiểu dữ liệu của các số tham gia phép chia. Cũng đừng chia cho 0: PostgreSQL sẽ báo lỗi.

## 4. Phần dư với toán tử %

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

## 5. Thứ tự thực hiện và dấu ngoặc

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

`(1 - 0.10)` bằng `0.90`: tức 90% giá ban đầu. Dấu ngoặc giúp câu SQL dễ đọc và thể hiện rõ phép tính.

## 6. Phép tính trong SELECT không sửa dữ liệu nguồn

Sau truy vấn trên, giá gốc của Product 1 vẫn là `75.00`. `discounted_price` chỉ xuất hiện trong kết quả mà bạn đang xem. Khi cần cập nhật dữ liệu đang lưu, SQL dùng những lệnh khác mà chúng ta sẽ học sau.

## Kết luận

- Bạn có thể đặt phép cộng, trừ, nhân, chia và chia lấy phần dư ngay trong `SELECT`.
- Biểu thức có thể kết hợp các cột và giá trị cố định; `AS` giúp đặt tên cột kết quả.
- Hãy chú ý phép chia số nguyên và dùng dấu ngoặc khi biểu thức có nhiều phép tính.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition — biểu thức và phép tính trong SQL.
- *SQL For Dummies*, Allen G. Taylor, 9th Edition — toán tử và biểu thức.
- [PostgreSQL 16 — Mathematical Functions and Operators](https://www.postgresql.org/docs/16/functions-math.html).
