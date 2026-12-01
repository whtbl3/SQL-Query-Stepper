---
schema_version: 1
id: sql-basic-where
title: WHERE — Lọc dữ liệu theo điều kiện
description: 'Bài 05: WHERE — Lọc dữ liệu theo điều kiện; ví dụ trên Chalkline Store, PostgreSQL 16.'
order: 2
estimated_minutes: 35
time_breakdown:
  reading: 20
  practice: 10
  quiz: 5
dataset_id: sales_orders_v1
tables_used:
- customers
- products
- orders
columns_used:
  customers:
  - customer_id
  - name
  - email
  products:
  - product_id
  - unit_price
  orders:
  - order_id
  - customer_id
replaces_legacy_id: basic-06
supersedes_pilot_ids:
- sql-pilot-where
prerequisites:
- sql-basic-select-from
status: published
---

# WHERE — Lọc dữ liệu theo điều kiện

Danh sách liên hệ ở bài trước có cả ba hồ sơ mẫu. Bây giờ nhân viên cần mã hồ sơ của những khách tên Alex Rivers. Mỗi dòng kết quả sẽ hiện một mã khách. Ta vẫn đọc bảng `customers`, rồi dùng `WHERE` để kiểm tra tên trên từng dòng trước khi `SELECT` lấy mã.

## WHERE

### Giữ các hồ sơ có tên đang tìm

Quan sát bảng khách hàng:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

`name = 'Alex Rivers'` là một **vị từ**, tức điều kiện cho kết quả `TRUE`, `FALSE` hoặc `UNKNOWN` trên mỗi dòng. Như ở Bài 03, `WHERE` chỉ giữ những dòng cho `TRUE`. Hãy đoán hai mã sẽ xuất hiện.

```sql runnable
SELECT customer_id
FROM customers
WHERE name = 'Alex Rivers';
```

Trích kết quả từ ba hồ sơ mẫu, trình bày theo mã khách.

| customer_id |
| ---: |
| 1 |
| 2 |

Dòng 1 và 2 đều cho `TRUE`. Dòng 4 cho `FALSE` vì tên là `Customer 4`. `WHERE` đọc cột `name`, còn `SELECT` chỉ trả về `customer_id`. Nếu bỏ `WHERE`, bước lọc giữ cả ba mã trong mẫu `1, 2, 4`.

Để tìm đúng tên ta dùng dấu bằng. Khi tìm sản phẩm, ta có thể cần so giá với một ngưỡng.

## Toán tử so sánh trong WHERE

### Lọc giá theo một ngưỡng

Ngoài dấu `=`, SQL còn có các toán tử:

| Toán tử | Ý nghĩa | Ví dụ |
| --- | --- | --- |
| `=` | Bằng | `unit_price = 40` |
| `<>` | Khác | `unit_price <> 40` |
| `>` | Lớn hơn | `unit_price > 40` |
| `<` | Nhỏ hơn | `unit_price < 40` |
| `>=` | Lớn hơn hoặc bằng | `unit_price >= 40` |
| `<=` | Nhỏ hơn hoặc bằng | `unit_price <= 40` |

Xem giá của sáu sản phẩm đầu tiên trong Chalkline Store:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |
| 5 | 10.00 |
| 6 | 20.00 |

Giả sử chúng ta muốn tìm các sản phẩm **có mã từ 1 đến 6** và giá **lớn hơn 40**:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1
  AND product_id <= 6
  AND unit_price > 40;
```

Kết quả trong nhóm sáu sản phẩm này:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 4 | 50.00 |

Sản phẩm số 3 có giá đúng bằng 40 nên không được chọn. Nếu điều kiện là `unit_price >= 40`, sản phẩm đó cũng sẽ xuất hiện. Phân biệt `>` với `>=` giúp bạn tránh bỏ sót những giá trị nằm đúng ở ranh giới.

Theo dấu riêng ba mức giá quanh ngưỡng 40. Giá 40 dừng lại ở điều kiện so sánh, còn giá 50 đi tiếp ra kết quả.

![Giá 30 và 40 dừng ở FALSE. Giá 50 vượt qua điều kiện lớn hơn 40.](/images/lessons/sql-where-rows.svg)

## AND — Các điều kiện phải cùng đúng

Trong ví dụ vừa rồi, chúng ta dùng `AND` để kết hợp nhiều điều kiện. Mỗi sản phẩm được giữ lại phải thỏa **tất cả** yêu cầu: mã không nhỏ hơn 1, mã không lớn hơn 6 và giá lớn hơn 40.

Hãy đổi yêu cầu: trong sáu sản phẩm đầu tiên, tìm sản phẩm có giá **từ 30 đến dưới 50**.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1
  AND product_id <= 6
  AND unit_price >= 30
  AND unit_price < 50;
```

Kết quả:

| product_id | unit_price |
| ---: | ---: |
| 2 | 30.00 |
| 3 | 40.00 |

Giá 30 được chọn vì điều kiện dùng `>= 30`; giá 50 không được chọn vì điều kiện dùng `< 50`.

Nếu đội bán hàng cần “giá từ 50 trở lên và còn hàng”, ghép `unit_price >= 50 AND stock_quantity > 0`. Thử dự đoán trên ba sản phẩm của Chalkline Store. Bảng sau trích mã 3, 4 và 29.

| product_id | unit_price | stock_quantity | Qua cả hai điều kiện? |
| ---: | ---: | ---: | --- |
| 3 | 40.00 | 103 | FALSE |
| 4 | 50.00 | 104 | TRUE |
| 29 | 50.00 | 0 | FALSE |

Chỉ mã 4 đáp ứng cả hai điều kiện. Đổi `>= 50` thành `> 50` thì ngay cả mã 4 cũng dừng, vì giá nằm đúng ngưỡng.

## OR — Chỉ cần một điều kiện đúng

Giờ hãy tìm các sản phẩm trong nhóm trên có giá **dưới 20 hoặc từ 50 trở lên**:

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id >= 1
  AND product_id <= 6
  AND (unit_price < 20 OR unit_price >= 50);
```

Kết quả:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 4 | 50.00 |
| 5 | 10.00 |

`OR` cho phép một dòng được chọn khi **ít nhất một điều kiện đúng**. Sản phẩm số 5 có giá dưới 20; sản phẩm số 1 và 4 có giá từ 50 trở lên.

## Dấu ngoặc giúp điều kiện không bị hiểu sai

Đội hỗ trợ cần đơn của khách 1 hoặc khách 2 có mã lớn hơn 10. Hãy thử đọc câu sau trên bốn đơn mẫu của Chalkline Store. Bảng đối chiếu bên dưới chỉ theo dấu các đơn có mã 1, 8, 11 và 26.

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE customer_id = 1
   OR customer_id = 2
  AND order_id > 10;
```

Khi thiếu dấu ngoặc, PostgreSQL nhóm `NOT` (phủ định) chặt nhất, rồi đến `AND`, sau đó là `OR`. Câu trên được nhóm thành `customer_id = 1 OR (customer_id = 2 AND order_id > 10)`. Nhánh đầu đủ để đơn 8 đi qua vì khách là 1. Điều kiện mã lớn hơn 10 chỉ nằm trong nhánh dành cho khách 2. Quy tắc này xác định cách ghép biểu thức. PostgreSQL có thể đánh giá các vế theo thứ tự khác.

Hãy nhóm hai lựa chọn khách vào cùng một cặp ngoặc. Trước khi xem bảng, thử đoán đơn 8 sẽ qua hay dừng lần này.

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE (customer_id = 1 OR customer_id = 2)
  AND order_id > 10;
```

| order_id | customer_id | `order_id > 10` | Cách nhóm mặc định | Có ngoặc quanh hai khách |
| ---: | ---: | --- | --- | --- |
| 1 | 2 | FALSE | FALSE | FALSE |
| 8 | 1 | FALSE | TRUE | FALSE |
| 11 | 1 | TRUE | TRUE | TRUE |
| 26 | 2 | TRUE | TRUE | TRUE |

Trong mẫu, cách nhóm mặc định giữ đơn `8, 11, 26`. Khi có ngoặc, điều kiện về mã áp dụng cho cả hai khách. Đơn 8 cho `TRUE AND FALSE` và dừng, nên chỉ còn `11, 26`.

## NOT — Phủ định điều kiện

`NOT` đổi `TRUE` thành `FALSE`, đổi `FALSE` thành `TRUE` và giữ `UNKNOWN`. Ví dụ với giá đã biết.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE NOT (unit_price >= 40);
```

Với cột giá có giá trị xác định, câu SQL này chọn sản phẩm có giá dưới 40. Trong ví dụ đơn giản, bạn cũng có thể viết `unit_price < 40`.

Thêm đơn vãng lai 7 vào bảng nháp. Ô `customer_id` của đơn này là `NULL`, nên phép so sánh `customer_id = 1` cho `UNKNOWN`. Thử phủ định chính phép so sánh ấy.

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE NOT (customer_id = 1);
```

Đơn 7 vẫn dừng ở `WHERE` vì `NOT UNKNOWN` cho `UNKNOWN`. Quay lại hai cách nhóm ở trên và theo dấu cùng đơn này. Cả hai phép so mã khách đều cho `UNKNOWN`, còn `7 > 10` cho `FALSE`.

| Cách nhóm | Tính trên đơn 7 | Kết quả |
| --- | --- | --- |
| Mặc định | `UNKNOWN OR (UNKNOWN AND FALSE)` → `UNKNOWN OR FALSE` | UNKNOWN |
| Có ngoặc quanh hai khách | `(UNKNOWN OR UNKNOWN) AND FALSE` → `UNKNOWN AND FALSE` | FALSE |

`WHERE` loại đơn 7 trong cả hai trường hợp. Muốn tìm chính các đơn thiếu mã khách, cần kiểm tra giá trị thiếu bằng `IS NULL`.

## Tìm dữ liệu NULL bằng IS NULL

Ở Bài 03, chúng ta đã thấy email của hai khách hàng `Alex Rivers` là NULL. Hãy thử tìm những khách hàng chưa có email.

Cách viết dễ nhầm là:

```sql
WHERE email = NULL
```

Với cấu hình mặc định của PostgreSQL, phép so sánh này cho `UNKNOWN` trên mọi dòng. `WHERE` trả về 0 dòng.

Hãy dùng:

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE email IS NULL;
```

Trong Chalkline Store, hai dòng có email NULL là:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |

Nếu muốn tìm những khách hàng **đã có email**, đổi thành `WHERE email IS NOT NULL`. Trong ba hồ sơ mẫu, `IS NULL` giữ mã `1, 2`, còn `IS NOT NULL` giữ mã `4`.

Tương tự, câu SQL sau tìm các đơn hàng không có mã khách hàng đăng ký:

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE customer_id IS NULL;
```

Kết quả có đơn vãng lai 7.

## Không tìm thấy dòng nào có phải lỗi không?

Không nhất thiết. Nếu bạn yêu cầu một mức giá mà không sản phẩm nào đáp ứng, PostgreSQL có thể trả về kết quả rỗng. Điều đó đơn giản là không có dòng nào phù hợp với điều kiện.

Khi kết quả khác mong đợi, hãy kiểm tra xem bạn có dùng đúng dấu `>`, `>=`, `AND`, `OR` và dấu ngoặc hay chưa. Đừng chỉ kiểm tra câu SQL có chạy được; hãy kiểm tra xem nó có trả lời đúng câu hỏi của bạn không.

## Kết luận

`WHERE` giúp chọn dòng theo điều kiện. Dùng toán tử so sánh để kiểm tra giá trị, `AND` khi tất cả điều kiện phải đúng, `OR` khi chỉ cần một điều kiện đúng, `NOT` để phủ định và dấu ngoặc để làm rõ cách kết hợp. Đối với NULL, hãy dùng `IS NULL` hoặc `IS NOT NULL`.

Bài tiếp theo sẽ hướng dẫn **sắp xếp kết quả và chỉ lấy số dòng cần xem**.
