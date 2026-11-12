---
schema_version: 1
id: sql-basic-select-from
title: SELECT và FROM — Truy xuất dữ liệu đầu tiên
description: 'Bài 04: SELECT và FROM — Truy xuất dữ liệu đầu tiên; ví dụ trên Chalkline Store, PostgreSQL 16.'
order: 1
estimated_minutes: 30
time_breakdown:
  reading: 18
  practice: 8
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- customers
- products
- stores
columns_used:
  customers:
  - customer_id
  - name
  - email
  products:
  - product_id
  - unit_price
  stores:
  - store_id
  - name
replaces_legacy_id: basic-04
supersedes_pilot_ids:
- sql-pilot-select
prerequisites:
- sql-basic-kieu-du-lieu-null
status: published
---

# SELECT và FROM — Truy xuất dữ liệu đầu tiên

Chúng ta đã biết Chalkline Store lưu thông tin khách hàng trong bảng `customers` và thông tin sản phẩm trong bảng `products`. Giờ hãy thử lấy dữ liệu ra bằng SQL.

Giả sử bạn cần xem tên và email khách hàng. Bạn không cần xem mọi cột của bảng, mà chỉ cần yêu cầu PostgreSQL trả về đúng hai thông tin đó. Hai từ khóa đầu tiên cần học là **SELECT** và **FROM**.

## 1. SELECT và FROM dùng để làm gì?

Đây là một vài khách hàng trong bảng `customers`:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Để lấy tên và email, viết:

```sql runnable
SELECT name, email
FROM customers;
```

Hãy đọc câu SQL theo từng dòng:

- `SELECT name, email`: Lấy hai cột `name` và `email`.
- `FROM customers`: Lấy dữ liệu từ bảng `customers`.
- `;`: Kết thúc câu lệnh.

Kết quả có hai cột như sau:

| name | email |
| --- | --- |
| Alex Rivers | NULL |
| Alex Rivers | NULL |
| Customer 4 | customer4@example.test |

*Bảng trên hiển thị một vài dòng để bạn dễ quan sát.*

Bạn có thấy cột `customer_id` không còn xuất hiện? Vì chúng ta không chọn nó trong `SELECT`. **SELECT chỉ lấy những cột được yêu cầu; dữ liệu trong bảng vẫn được giữ nguyên.**

## 2. Muốn lấy thêm cột thì làm thế nào?

Hai khách hàng đầu tiên cùng tên `Alex Rivers`. Nếu muốn phân biệt họ, hãy lấy cả mã khách hàng:

```sql runnable
SELECT customer_id, name
FROM customers;
```

| customer_id | name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |
| 4 | Customer 4 |

Mỗi cột muốn xem được viết sau `SELECT`, ngăn cách nhau bằng dấu phẩy. Bạn có thể lấy một cột, hai cột hoặc nhiều cột.

Thứ tự liệt kê cũng quyết định thứ tự cột trong kết quả. Ví dụ, `SELECT email, name` sẽ hiển thị `email` trước `name`.

## 3. Đổi bảng với FROM

Khi cần xem sản phẩm thay vì khách hàng, chúng ta chuyển sang bảng `products`:

```sql runnable
SELECT product_id, unit_price
FROM products;
```

Một vài dòng dữ liệu sản phẩm:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |
| 5 | 10.00 |

`product_id` là mã sản phẩm; `unit_price` là giá niêm yết của một đơn vị sản phẩm. Chúng ta chỉ cần thay tên bảng và danh sách cột, cấu trúc câu SQL vẫn giống hệt:

```sql
SELECT ten_cot
FROM ten_bang;
```

Trong môi trường thực hành, bạn có thể mở Database Explorer để tìm tên bảng và tên cột. Tên cột phải được viết đúng. Chẳng hạn, bảng `products` có `unit_price`, không có cột `price`.

## 4. SELECT * — Lấy tất cả các cột

Nếu vừa gặp một bảng mới và muốn biết nó chứa những thông tin gì, bạn có thể sử dụng dấu `*`:

```sql runnable
SELECT *
FROM stores;
```

Dấu `*` có nghĩa là **tất cả các cột** của bảng. Vì vậy, câu SQL trên sẽ hiển thị toàn bộ những cột hiện có trong `stores`.

Cách viết này tiện khi khám phá dữ liệu. Nhưng nếu chỉ cần mã và tên cửa hàng, hãy chọn đúng hai cột:

```sql runnable
SELECT store_id, name
FROM stores;
```

Viết rõ các cột cần lấy giúp câu truy vấn dễ hiểu hơn và tránh lấy quá nhiều thông tin không cần thiết.

## 5. AS — Đặt tên dễ hiểu cho cột kết quả

Giả sử bạn muốn kết quả hiển thị tiêu đề `customer_name` thay vì `name`:

```sql runnable
SELECT customer_id, name AS customer_name
FROM customers;
```

Một vài dòng của kết quả:

| customer_id | customer_name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |
| 4 | Customer 4 |

Từ khóa `AS` tạo ra **bí danh (alias)** cho cột kết quả. Tên cột trong bảng vẫn là `name`; chúng ta chỉ thay đổi tên dùng để hiển thị.

Bạn cũng có thể viết `unit_price AS listed_price` khi muốn cột giá hiện dưới tên `listed_price`.

## 6. Hai điều cần nhớ khi đọc kết quả

**Thứ nhất, SELECT không tự sắp xếp dữ liệu.** Nếu bạn thấy mã khách hàng tăng dần, đó chưa phải là một thứ tự được bảo đảm. Sau này chúng ta sẽ sử dụng `ORDER BY` khi cần sắp xếp.

**Thứ hai, SELECT không tự loại các giá trị trùng nhau.** Trong bảng `customers`, hai khách hàng có cùng tên `Alex Rivers`. Vì thế, câu SQL `SELECT name FROM customers;` có thể hiển thị tên đó hai lần. Điều này đúng: mỗi dòng tương ứng với một bản ghi khách hàng.

Chúng ta sẽ học cách lấy các giá trị không trùng bằng `DISTINCT` ở Bài 07.

## 7. Nếu PostgreSQL báo tên cột không tồn tại?

Giả sử bạn viết:

```sql
SELECT customer_name
FROM customers;
```

PostgreSQL sẽ báo lỗi vì `customer_name` không phải tên cột trong bảng. Cột thật là `name`. Nếu muốn dùng tên `customer_name` để hiển thị, phải viết `name AS customer_name`.

Khi gặp lỗi này, hãy kiểm tra các cột trong Database Explorer và sửa lại đúng tên. Không cần ghi nhớ toàn bộ cấu trúc bảng ngay từ đầu.

## Kết luận

Một câu truy vấn SELECT đơn giản có hai câu hỏi: **lấy cột nào?** và **lấy từ bảng nào?** `SELECT` trả lời câu thứ nhất, `FROM` trả lời câu thứ hai. Dùng `*` khi cần xem toàn bộ cột và `AS` khi muốn đặt tên đầu ra rõ hơn.

Ở Bài 05, chúng ta sẽ học `WHERE` để chọn **đúng những dòng** mình cần, thay vì lấy tất cả khách hàng hoặc sản phẩm.

## Nguồn tham khảo
- Alan Beaulieu, *Learning SQL*, 3rd ed., O’Reilly, 2020, Chương 3 (*Query Primer*).
- Allen G. Taylor, *SQL For Dummies*, 9th ed., Wiley, 2019, phần SQL Fundamentals và SELECT.
- [PostgreSQL 16 — SELECT](https://www.postgresql.org/docs/16/sql-select.html) và [Select Lists](https://www.postgresql.org/docs/16/queries-select-lists.html).
