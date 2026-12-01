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

Một danh sách sản phẩm cần mở ở món đắt nhất, mỗi trang chỉ hiển thị một số dòng. Muốn biết trang đầu gồm những món nào, trước hết hãy quyết định thứ tự của toàn bộ danh sách. Ta thử trước trên một danh sách tên để thấy một cột quyết định thứ tự ra sao, rồi áp dụng cách đó cho giá và chia trang.

## ORDER BY — Sắp xếp theo một cột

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

## Sắp xếp giá và phân định khi bằng giá

Bảng `products` lưu giá ở cột `unit_price`. Lấy tám sản phẩm có mã từ 1 đến 8 của Chalkline Store để dùng xuyên suốt ví dụ sắp giá và chia trang.

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |
| 5 | 10.00 |
| 6 | 20.00 |
| 7 | 30.00 |
| 8 | 40.00 |

Sản phẩm 3 và 8 đều giá 40. Nếu chỉ viết `ORDER BY unit_price DESC`, PostgreSQL xếp cả hai sau giá 50 và trước giá 30. Hai món có thể đổi chỗ cho nhau. Ta cần một **khóa phụ**, tức tiêu chí dùng khi giá bằng nhau. Hãy dùng mã sản phẩm nhỏ trước.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 8
ORDER BY unit_price DESC, product_id;
```

PostgreSQL so giá giảm dần. Chỉ khi giá bằng nhau, nó mới so mã. Hướng của mỗi khóa độc lập. Vì không ghi hướng cho `product_id`, khóa này mặc định dùng `ASC` ngay cả khi giá dùng `DESC`. Danh sách sau khi sắp có các vị trí sau.

| Vị trí | product_id | unit_price |
| ---: | ---: | ---: |
| 1 | 1 | 75.00 |
| 2 | 4 | 50.00 |
| 3 | 3 | 40.00 |
| 4 | 8 | 40.00 |
| 5 | 2 | 30.00 |
| 6 | 7 | 30.00 |
| 7 | 6 | 20.00 |
| 8 | 5 | 10.00 |

## LIMIT — Lấy ba dòng ở đầu danh sách

Thêm `LIMIT 3` để lấy tối đa ba dòng đầu của danh sách tám món vừa sắp. Trước khi chạy, hãy dự đoán sản phẩm nào giữ vị trí thứ ba nếu chỉ đổi hướng ở khóa phụ thành `product_id DESC`.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 8
ORDER BY unit_price DESC, product_id
LIMIT 3;
```

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 4 | 50.00 |
| 3 | 40.00 |

Với mã tăng dần, vị trí thứ ba là sản phẩm 3. Đổi thành `product_id DESC` thì sản phẩm 8 đứng thứ ba, nên mã trả về là `1, 4, 8`. Giá ở cả ba vị trí vẫn là 75, 50 và 40. `ORDER BY` đặt thứ tự, còn `LIMIT` dừng sau tối đa ba dòng.

## OFFSET — Bỏ qua các dòng đầu

Để lấy một đoạn ở giữa danh sách, dùng `OFFSET` để bỏ qua số dòng ở đầu rồi dùng `LIMIT` để đếm số dòng cần lấy. Giá trị mặc định khi bỏ `OFFSET` là 0. Bỏ `LIMIT` thì lấy toàn bộ phần còn lại. Trước khi chạy, dùng cột **Vị trí** của bảng đã sắp để dự đoán hai dòng sau khi bỏ vị trí 1 và 2.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1 AND product_id <= 8
ORDER BY unit_price DESC, product_id
LIMIT 2 OFFSET 2;
```

| Phần thêm sau `ORDER BY` | Vị trí giữ | Mã sản phẩm |
| --- | --- | --- |
| `LIMIT 2 OFFSET 2` | 3, 4 | 3, 8 |
| `LIMIT 3 OFFSET 6` | 7, 8 | 6, 5 |
| `OFFSET 2` | 3–8 | 3, 8, 2, 7, 6, 5 |

`LIMIT 2 OFFSET 2` giữ hai sản phẩm đồng giá 40. Với `LIMIT 3 OFFSET 6`, chỉ hai dòng cuối còn lại. Khi bỏ `LIMIT` và chỉ dùng `OFFSET 2`, kết quả có sáu dòng, từ mã 3 đến mã 5 theo thứ tự trong bảng.

Sơ đồ bên dưới minh họa cùng cách cắt với năm sản phẩm có mã 1–5, lần này sắp giá tăng dần. Bỏ vị trí của mã 5 và 2, rồi lấy mã 3 và 4.

![Sắp năm mức giá tăng dần, bỏ 10 và 30, rồi lấy 40 và 50.](/images/lessons/sql-sort-slice.svg)

### Khi có sản phẩm mới giữa hai lần mở trang

Ta dùng lại giá của tám sản phẩm ở trên để mô phỏng một danh sách thay đổi. `VALUES` tạo các dòng mẫu ngay trong truy vấn. `AS sample_products(product_id, unit_price)` đặt tên cho nguồn dữ liệu và hai cột. Câu `SELECT` đọc toàn bộ mẫu, nên ta có thể thêm một dòng vào `VALUES` để thử mà không cần ghi vào Chalkline Store.

```sql runnable
SELECT product_id, unit_price
FROM (VALUES
    (1, 75.00), (2, 30.00), (3, 40.00), (4, 50.00),
    (5, 10.00), (6, 20.00), (7, 30.00), (8, 40.00)
) AS sample_products(product_id, unit_price)
ORDER BY unit_price ASC, product_id
LIMIT 3;
```

Lần đầu, trang 1 trả về `5, 6, 2`. Hai món 2 và 7 cùng giá 30, nên mã 2 đứng trước và lấy chỗ cuối trang. Để mô phỏng một sản phẩm mới xuất hiện trước khi mở trang 2, thêm `, (31, 5.00)` sau `(8, 40.00)` trong `VALUES` rồi đổi dòng cuối thành `LIMIT 3 OFFSET 3;`. So sánh các vị trí đã sắp trước và sau khi thêm dòng.

| Vị trí sau khi sắp | Trước khi thêm (8 sản phẩm) | Sau khi thêm (9 sản phẩm) |
| --- | --- | --- |
| 1–3 (`LIMIT 3`) | 5, 6, **2** | 31, 5, 6 |
| 4–6 (`LIMIT 3 OFFSET 3`) | 7, 3, 8 | **2**, 7, 3 |
| Từ 7 trở đi | 4, 1 | 8, 4, 1 |

Giá 5 đưa mã 31 lên đầu, đẩy mã 2 từ vị trí 3 xuống vị trí 4. `OFFSET 3` bỏ ba dòng đầu của lần chạy hiện tại, giờ là `31, 5, 6`. Vì vậy, người đã xem trang 1 trước khi thêm dòng sẽ gặp lại mã 2 ở trang 2. Khóa phụ duy nhất giữ thứ tự ổn định khi dữ liệu đầu vào cố định.

## NULLS FIRST và NULLS LAST

### Quyết định vị trí của các giá trị còn thiếu

Khách 1 và 2 chưa có email. Khách 4 có `customer4@example.test`. Giả sử báo cáo liên hệ cần hiện email theo thứ tự giảm dần và để các hồ sơ thiếu email ở cuối. Nếu chỉ viết `ORDER BY email DESC`, PostgreSQL đặt `NULL` lên đầu theo mặc định. Mã khách tăng dần sẽ xếp 1 trước 2 trong hai dòng cùng thiếu email.

```sql runnable
SELECT customer_id, email
FROM customers
WHERE customer_id = 1 OR customer_id = 2 OR customer_id = 4
ORDER BY email DESC, customer_id;
```

| Cách sắp email trong PostgreSQL | Mã khách theo thứ tự kết quả |
| --- | --- |
| `email ASC, customer_id` | 4, 1, 2 |
| `email DESC, customer_id` | 1, 2, 4 |
| `email DESC NULLS LAST, customer_id` | 4, 1, 2 |

Mặc định của `ASC` là `NULLS LAST`, còn mặc định của `DESC` là `NULLS FIRST`. Hãy thêm `NULLS LAST` sau `email DESC` trong câu trên để đáp ứng yêu cầu báo cáo. Cột mã khách vẫn xếp được hai hồ sơ thiếu email theo cùng một thứ tự. [PostgreSQL 16 — Sorting rows](https://www.postgresql.org/docs/16/queries-order.html)

## Kết hợp những gì đã học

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
