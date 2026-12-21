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

Ở chương trước, ta mở hồ sơ khách 1 để xem tên Alex Rivers và email còn thiếu. Bây giờ nhân viên cần một danh sách liên hệ để rà cả những địa chỉ chưa được ghi. Mỗi dòng của danh sách sẽ là một hồ sơ khách, kể cả hồ sơ có email `NULL`. Trước khi viết SQL, hãy xác định bảng chứa các hồ sơ, rồi chọn hai thông tin cần hiện. Hai quyết định ấy trở thành `FROM` và `SELECT`.

## SELECT và FROM

### Lấy tên và email từ bảng khách

Đây là một vài khách hàng trong bảng `customers`:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Ba hồ sơ vẫn ở đúng hàng. Hãy chọn theo chiều dọc hai cột mà danh sách cần.

![Ba hàng nguồn vẫn có mặt. SELECT name, email lấy hai cột được tô, không lấy customer_id.](/images/lessons/sql-column-projection.svg)

Màu đánh dấu `name` và `email`. Cột `customer_id` vẫn nằm trong bảng nguồn. Hai hàng Alex Rivers vẫn là hai hàng riêng và email trống vẫn hiển thị `NULL`.

Để lấy tên và email, viết:

```sql runnable
SELECT name, email
FROM customers;
```

Hãy đọc câu SQL theo từng dòng:

- `SELECT name, email`: Lấy hai cột `name` và `email`.
- `FROM customers`: Lấy dữ liệu từ bảng `customers`.
- `;`: Kết thúc câu lệnh.

Kết quả có hai cột. Từ đây, các bảng trích trong bài được trình bày theo mã nguồn để bạn dễ đối chiếu từng hồ sơ.

| name | email |
| --- | --- |
| Alex Rivers | NULL |
| Alex Rivers | NULL |
| Customer 4 | customer4@example.test |

`FROM customers` cung cấp các hồ sơ nguồn. Câu này lấy từ một bảng và bỏ `WHERE`, nên mọi dòng đều đi qua bước lọc. `SELECT name, email` chỉ lấy hai ô trên mỗi dòng, gọi là **chiếu cột**. PostgreSQL mặc định dùng `SELECT ALL` khi ta viết `SELECT` như trên. Vì vậy cả hai dòng `(Alex Rivers, NULL)` vẫn có mặt, dù mã khách đã khuất khỏi kết quả.

Nếu hai dòng cùng tên, danh sách trên chưa đủ để bạn biết đang xem hồ sơ nào. Giữ nguyên bảng nguồn và thêm mã khách vào danh sách cột cần đọc.

## SELECT nhiều cột

### Đọc thêm mã khách để phân biệt hai hồ sơ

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

Quay lại danh sách liên hệ và đổi thứ tự hai cột. Hãy dự đoán có bao nhiêu dòng từ ba hồ sơ mẫu khi viết `SELECT email, name FROM customers`.

```sql runnable
SELECT email, name
FROM customers;
```

| email | name |
| --- | --- |
| NULL | Alex Rivers |
| NULL | Alex Rivers |
| customer4@example.test | Customer 4 |

Danh sách vẫn có ba dòng từ mẫu. Thứ tự viết trong `SELECT` đưa `email` lên trước `name`.

## Đổi bảng với FROM

Khi cần xem sản phẩm thay vì khách hàng, chúng ta chuyển sang bảng `products`:

```sql runnable
SELECT product_id, unit_price
FROM products;
```

Trích kết quả theo mã sản phẩm.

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

## SELECT * — Lấy tất cả các cột

Nếu vừa gặp một bảng mới và muốn biết nó chứa những thông tin gì, bạn có thể sử dụng dấu `*`:

```sql runnable
SELECT *
FROM stores;
```

Dấu `*` mở rộng thành **tất cả các cột** hiện có trong bảng. Xem sáu tiêu đề và dòng của cửa hàng mã 1.

| store_id | store_code | name | city | opened_on | is_active |
| ---: | --- | --- | --- | --- | --- |
| 1 | STORE-NY | North Store | New York | 2020-01-01 | true |

Cách viết này tiện khi khám phá dữ liệu. Nhưng nếu chỉ cần mã và tên cửa hàng, hãy chọn đúng hai cột:

```sql runnable
SELECT store_id, name
FROM stores;
```

| store_id | name |
| ---: | --- |
| 1 | North Store |

Viết rõ các cột cần lấy giúp câu truy vấn dễ hiểu hơn và tránh lấy quá nhiều thông tin không cần thiết.

## AS — Đặt tên dễ hiểu cho cột kết quả

Giả sử bạn muốn kết quả hiển thị tiêu đề `customer_name` thay vì `name`:

```sql runnable
SELECT customer_id, name AS customer_name
FROM customers;
```

Trích kết quả theo mã khách.

| customer_id | customer_name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |
| 4 | Customer 4 |

Khi lấy trực tiếp một cột và bỏ bí danh, PostgreSQL dùng tên cột nguồn làm tiêu đề. Từ khóa `AS` đặt **bí danh (alias)** cho cột kết quả. Hai ô `Alex Rivers` vẫn giữ nguyên giá trị, còn tiêu đề đổi từ `name` thành `customer_name`.

Bạn cũng có thể viết `unit_price AS listed_price` khi muốn cột giá hiện dưới tên `listed_price`.

## Điều gì quyết định thứ tự dòng?

Khi câu SQL bỏ `ORDER BY`, PostgreSQL có thể trả các dòng theo thứ tự bất kỳ. Bài này trình bày các đoạn trích theo mã để bạn lần theo từng dòng. Ở Bài 06, ta sẽ yêu cầu PostgreSQL trả kết quả theo thứ tự đã chọn.

## Nếu PostgreSQL báo tên cột không tồn tại?

Giả sử bạn viết:

```sql
SELECT customer_name
FROM customers;
```

PostgreSQL sẽ báo lỗi vì `customer_name` không phải tên cột trong bảng. Cột thật là `name`. Nếu muốn dùng tên `customer_name` để hiển thị, phải viết `name AS customer_name`.

Khi gặp lỗi này, hãy kiểm tra các cột trong Database Explorer và sửa lại đúng tên. Không cần ghi nhớ toàn bộ cấu trúc bảng ngay từ đầu.

## Chuyển một câu yêu cầu thành hai quyết định

Đội bán hàng cần “mã và tên sản phẩm”. Trước khi xem câu SQL, hãy chọn bảng nguồn, dự đoán hai tiêu đề theo đúng thứ tự và cho biết số dòng sẽ thay đổi thế nào so với danh sách mã và giá.

```sql runnable
SELECT product_id, name
FROM products;
```

Đọc `FROM products` để xác định mỗi dòng là một sản phẩm. Hai tiêu đề là `product_id`, rồi `name`. Mọi sản phẩm vẫn có một dòng, nên số dòng bằng danh sách mã và giá. Trong hai dòng đầu của phần trích theo mã, ta thấy `(1, Product 1)` và `(2, Product 2)`.

### Khi kết quả có hai dòng trông giống nhau

Nếu hai sản phẩm trùng tên và danh sách chỉ hiển thị `name`, mặc định `ALL` vẫn giữ cả hai dòng. Khi cần phân biệt các sản phẩm, hãy giữ `product_id`. Bài 07 sẽ dùng `DISTINCT` khi mục tiêu là liệt kê mỗi tên một lần.

## Kết luận

Một câu truy vấn SELECT đơn giản có hai câu hỏi: **lấy cột nào?** và **lấy từ bảng nào?** `SELECT` trả lời câu thứ nhất, `FROM` trả lời câu thứ hai. Dùng `*` khi cần xem toàn bộ cột và `AS` khi muốn đặt tên đầu ra rõ hơn.

Ở Bài 05, chúng ta sẽ học `WHERE` để chọn **đúng những dòng** mình cần, thay vì lấy tất cả khách hàng hoặc sản phẩm.
