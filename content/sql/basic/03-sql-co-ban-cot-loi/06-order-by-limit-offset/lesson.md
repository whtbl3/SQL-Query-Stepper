---
schema_version: 1
id: sql-basic-order-limit-offset
title: ORDER BY, LIMIT và OFFSET
description: 'Bài 06: ORDER BY, LIMIT và OFFSET; ví dụ trên Chalkline Store, PostgreSQL 16.'
order: 3
estimated_minutes: 30
time_breakdown:
  reading: 18
  practice: 8
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- customers
- products
columns_used:
  customers:
  - customer_id
  - name
  - email
  products:
  - product_id
  - unit_price
replaces_legacy_id: basic-16
supersedes_pilot_ids: []
prerequisites:
- sql-basic-where
status: published
---

# ORDER BY, LIMIT và OFFSET — Sắp xếp và giới hạn kết quả

Bạn đã biết dùng `WHERE` để tìm các dòng mình cần. Nhưng khi một bảng có nhiều sản phẩm, người quản lý có thể muốn xem **sản phẩm đắt nhất trước**, hoặc chỉ xem **năm dòng trên mỗi trang**. Đó là công việc của `ORDER BY`, `LIMIT` và `OFFSET`.

## 1. ORDER BY — Sắp xếp theo một cột

Đây là một vài khách hàng trong Chalkline Store:

| customer_id | name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |
| 4 | Customer 4 |

Nếu muốn khách hàng có mã nhỏ hơn xuất hiện trước, viết:

```sql runnable
SELECT customer_id, name
FROM customers
ORDER BY customer_id ASC;
```

`ORDER BY customer_id` là yêu cầu sắp xếp theo mã khách hàng. `ASC` viết tắt của *ascending*, nghĩa là tăng dần. Bạn có thể bỏ `ASC` vì đây là hướng mặc định.

Ngược lại, muốn mã lớn hơn xuất hiện trước:

```sql runnable
SELECT customer_id, name
FROM customers
ORDER BY customer_id DESC;
```

Trong ba dòng trên, thứ tự giảm dần là:

| customer_id | name |
| ---: | --- |
| 4 | Customer 4 |
| 2 | Alex Rivers |
| 1 | Alex Rivers |

`DESC` nghĩa là giảm dần. Hãy nhớ rằng khi không có `ORDER BY`, PostgreSQL **không bảo đảm thứ tự trả về**. Vì vậy, nếu thứ tự quan trọng, bạn phải viết rõ trong SQL.

## 2. Sắp xếp giá sản phẩm

Bảng `products` chứa giá sản phẩm ở cột `unit_price`. Hãy xem sáu sản phẩm đầu tiên:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |
| 5 | 10.00 |
| 6 | 20.00 |

Để sắp các sản phẩm này theo giá từ cao xuống thấp:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 6
ORDER BY unit_price DESC;
```

Kết quả:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 4 | 50.00 |
| 3 | 40.00 |
| 2 | 30.00 |
| 6 | 20.00 |
| 5 | 10.00 |

Chúng ta vẫn lấy sáu sản phẩm đó, nhưng thứ tự đã thay đổi theo giá.

## 3. Nếu hai sản phẩm có cùng giá thì sao?

Trong Chalkline Store, sản phẩm số 3 và số 8 đều có giá `40.00`. Nếu chỉ viết `ORDER BY unit_price DESC`, PostgreSQL không phải đặt hai sản phẩm này theo một thứ tự cụ thể.

Muốn sản phẩm có mã nhỏ hơn đứng trước khi bằng giá, hãy thêm cột thứ hai:

```sql runnable
SELECT product_id, unit_price
FROM products
ORDER BY unit_price DESC, product_id ASC;
```

PostgreSQL sẽ sắp theo giá giảm dần trước. Khi giá bằng nhau, nó dùng `product_id` tăng dần để quyết định thứ tự.

Cách nhớ đơn giản: **cột thứ nhất là tiêu chí ưu tiên; cột thứ hai dùng khi tiêu chí đầu bằng nhau**. Với những danh sách cần thứ tự ổn định, thêm một khóa định danh làm tiêu chí cuối thường rất hữu ích.

## 4. LIMIT — Chỉ lấy một số dòng đầu

Nếu chỉ muốn xem ba sản phẩm đắt nhất trong sáu sản phẩm đầu tiên:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 6
ORDER BY unit_price DESC, product_id ASC
LIMIT 3;
```

Kết quả:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 4 | 50.00 |
| 3 | 40.00 |

`LIMIT 3` có nghĩa là lấy **tối đa ba dòng đầu** sau khi sắp xếp. Nếu truy vấn chỉ tìm được hai dòng, kết quả cũng chỉ có hai dòng.

Điều quan trọng: `LIMIT 3` không tự hiểu “ba sản phẩm đắt nhất”. Chính `ORDER BY unit_price DESC` mới xác định sản phẩm nào đứng đầu; `LIMIT` chỉ giới hạn số dòng.

## 5. OFFSET — Bỏ qua những dòng đầu tiên

Giả sử bạn muốn hiển thị danh sách sản phẩm thành từng trang, mỗi trang ba sản phẩm.

**Trang 1:**

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 6
ORDER BY product_id
LIMIT 3 OFFSET 0;
```

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |

**Trang 2:**

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 6
ORDER BY product_id
LIMIT 3 OFFSET 3;
```

| product_id | unit_price |
| ---: | ---: |
| 4 | 50.00 |
| 5 | 10.00 |
| 6 | 20.00 |

`OFFSET 3` có nghĩa là bỏ qua ba dòng đầu tiên, sau đó `LIMIT 3` lấy tối đa ba dòng tiếp theo. Đây là một cách tạo phân trang đơn giản.

Tuy nhiên, nếu có sản phẩm được thêm hoặc xóa giữa lúc xem các trang, vị trí dòng có thể thay đổi. Với những hệ thống dữ liệu lớn, người ta còn dùng các kỹ thuật phân trang khác; ở đây bạn chỉ cần nắm cách `LIMIT` và `OFFSET` hoạt động.

## 6. Sắp xếp khi có NULL

Trong `customers`, một vài người chưa có địa chỉ email. Khi sắp xếp theo email tăng dần, PostgreSQL mặc định đặt NULL ở cuối. Nếu muốn đặt NULL lên đầu, bạn có thể viết:

```sql runnable
SELECT customer_id, name, email
FROM customers
ORDER BY email ASC NULLS FIRST, customer_id ASC;
```

`NULLS FIRST` đưa những dòng thiếu email lên trước. `NULLS LAST` đưa chúng xuống cuối. Ở đây, `customer_id` là tiêu chí phụ để các dòng có cùng email được sắp xếp rõ ràng.

## 7. Kết hợp những gì đã học

Hãy đọc truy vấn sau:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE unit_price >= 40
ORDER BY unit_price DESC, product_id ASC
LIMIT 5;
```

Truy vấn yêu cầu: **tìm các sản phẩm có giá từ 40 trở lên, sắp từ đắt nhất xuống và lấy tối đa năm sản phẩm**.

`WHERE` chọn những dòng đủ điều kiện; `ORDER BY` xếp chúng theo thứ tự; `LIMIT` xác định số dòng hiển thị. Ba thành phần phục vụ ba mục đích khác nhau.

## Kết luận

Dùng `ORDER BY` khi cần sắp xếp, `LIMIT` khi chỉ cần một số dòng đầu và `OFFSET` khi muốn bỏ qua các dòng trước đó. Khi lấy top sản phẩm hay phân trang, hãy sắp xếp rõ ràng để không phụ thuộc thứ tự ngẫu nhiên của kết quả.

Bài tiếp theo sẽ hướng dẫn cách **loại bỏ những dòng trùng nhau trong kết quả** bằng `DISTINCT`.

## Nguồn tham khảo
- Alan Beaulieu, *Learning SQL*, 3rd ed., O’Reilly, 2020 — các phần truy vấn, sắp xếp và giới hạn kết quả.
- Allen G. Taylor, *SQL For Dummies*, 9th ed., Wiley, 2019 — các phần về `ORDER BY` và truy vấn kết quả.
- [PostgreSQL 16 — Sorting Rows](https://www.postgresql.org/docs/16/queries-order.html).
- [PostgreSQL 16 — LIMIT and OFFSET](https://www.postgresql.org/docs/16/queries-limit.html).
