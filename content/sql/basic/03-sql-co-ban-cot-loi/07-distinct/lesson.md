---
schema_version: 1
id: sql-basic-distinct
title: DISTINCT — Loại bỏ dòng trùng lặp
description: 'Bài 07: DISTINCT — Loại bỏ dòng trùng lặp; ví dụ trên Chalkline Store, PostgreSQL 16.'
order: 4
estimated_minutes: 25
time_breakdown:
  reading: 16
  practice: 5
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
replaces_legacy_id: basic-20
supersedes_pilot_ids: []
prerequisites:
- sql-basic-order-limit-offset
status: published
---

# DISTINCT — Loại bỏ dòng trùng lặp

Cửa hàng có hai hồ sơ cùng tên Alex Rivers. Danh sách hồ sơ cần giữ cả hai mã khách, còn danh sách những tên đã xuất hiện chỉ cần ghi Alex Rivers một lần. Hãy chạy cùng một câu hỏi với một cột và với hai cột để xem PostgreSQL dựa vào toàn bộ dòng kết quả như thế nào khi dùng `DISTINCT`.

## SELECT thông thường giữ các giá trị trùng nhau

Đây là ba khách hàng chúng ta đã gặp:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Khi viết:

```sql runnable
SELECT name
FROM customers;
```

Nhìn vào ba dòng này, phần tên tương ứng sẽ là:

| name |
| --- |
| Alex Rivers |
| Alex Rivers |
| Customer 4 |

Khi chỉ viết `SELECT name`, PostgreSQL mặc định dùng `SELECT ALL name`. Hai hồ sơ 1 và 2 mỗi hồ sơ đóng góp một dòng `Alex Rivers`, nên mẫu có ba dòng tên.

## DISTINCT — Mỗi giá trị khác nhau chỉ xuất hiện một lần

Đặt ba giá trị tên ở đầu vào cạnh danh sách muốn xem. Hai dòng đầu có cùng giá trị `name` dù đến từ hai hồ sơ.

![Hai giá trị Alex Rivers thu về một dòng. Customer 4 vẫn có một dòng.](/images/lessons/sql-distinct-values.svg)

Hai đường từ Alex Rivers hội vào một dòng kết quả vì `SELECT DISTINCT name` chỉ so cột tên. Khi thêm `customer_id`, hai tổ hợp khác nhau và cả hai sẽ được giữ.

Muốn lấy những tên không trùng nhau, thêm `DISTINCT` sau `SELECT`:

```sql runnable
SELECT DISTINCT name
FROM customers
ORDER BY name;
```

Trong ba dòng chúng ta đang quan sát, các tên khác nhau là:

| name |
| --- |
| Alex Rivers |
| Customer 4 |

`DISTINCT` chỉ giữ một lần cho mỗi giá trị `name` trong kết quả. Nó **không xóa** bất kỳ khách hàng nào khỏi database. Khách hàng số 1 và số 2 vẫn là hai bản ghi riêng.

Nếu trong bảng còn những tên khác, chúng cũng được đưa vào danh sách. `DISTINCT` chỉ loại tên bị lặp, chứ không giới hạn kết quả vào hai tên trên.

### Khóa sắp của danh sách tên

`ORDER BY name` sắp theo tên đã chọn. Thử giữ đầu ra chỉ có tên và đổi khóa sắp sang mã khách.

```sql
SELECT DISTINCT name
FROM customers
ORDER BY customer_id;
```

PostgreSQL 16 báo lỗi `for SELECT DISTINCT, ORDER BY expressions must appear in select list`. Dòng `Alex Rivers` đã gộp đến từ hai mã 1 và 2. Muốn sắp theo mã, cần đưa mã vào danh sách `SELECT`. Khi đó tổ hợp được so cũng đổi, và hai hồ sơ Alex sẽ có hai dòng riêng.

## DISTINCT với nhiều cột

Bây giờ, thử lấy cả mã khách hàng:

```sql runnable
SELECT DISTINCT customer_id, name
FROM customers
ORDER BY customer_id;
```

Với ba dòng trên, kết quả là:

| customer_id | name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |
| 4 | Customer 4 |

Vì sao vẫn có hai dòng `Alex Rivers`? Vì `DISTINCT` đang xét **cả `customer_id` và `name`**. Hai tổ hợp `(1, Alex Rivers)` và `(2, Alex Rivers)` khác nhau ở mã khách hàng nên đều được giữ lại.

Hãy so sánh:

| Các cột được chọn | Số dòng khác nhau trong ba dòng trên |
| --- | ---: |
| `name` | 2 |
| `customer_id, name` | 3 |
| `name, email` | 2 |

**DISTINCT loại dòng trùng trên toàn bộ những cột được chọn**, chứ không loại trùng riêng từng cột.

## DISTINCT và giá trị NULL

Hai khách hàng đầu tiên có `email` là NULL. Nếu chỉ muốn xem những email khác nhau:

```sql runnable
SELECT DISTINCT email
FROM customers
ORDER BY email NULLS FIRST;
```

Đối với ba bản ghi đang xem, chỉ có hai giá trị kết quả:

| email |
| --- |
| NULL |
| customer4@example.test |

Khi loại trùng, `DISTINCT` xem hai ô `NULL` ở cùng cột là tương đương. Với danh sách chỉ có `email`, hai ô thiếu của mẫu thu về một dòng `NULL`. Như ở bài `WHERE`, phép so sánh `NULL = NULL` vẫn cho `UNKNOWN`.

Giữ cột `email` và thêm `name`. Hãy dự đoán hai hồ sơ Alex sẽ đóng góp bao nhiêu dòng khi cả tên lẫn email được so.

```sql runnable
SELECT DISTINCT name, email
FROM customers
ORDER BY name, email;
```

| name | email |
| --- | --- |
| Alex Rivers | NULL |
| Customer 4 | customer4@example.test |

Hai dòng Alex gộp lại vì tên giống nhau và cả hai ô email đều là `NULL`. Bây giờ đổi cột `name` thành `customer_id`.

```sql runnable
SELECT DISTINCT customer_id, email
FROM customers
ORDER BY customer_id;
```

| customer_id | email |
| ---: | --- |
| 1 | NULL |
| 2 | NULL |
| 4 | customer4@example.test |

Hai ô email thiếu vẫn được xem là tương đương khi loại trùng. Mã 1 khác mã 2, nên cả hai tổ hợp được giữ. Hai dòng cùng có `NULL` chỉ gộp khi các cột còn lại cũng khớp.

Nếu bạn chỉ muốn những email đã có giá trị, kết hợp thêm `WHERE`:

```sql runnable
SELECT DISTINCT email
FROM customers
WHERE email IS NOT NULL
ORDER BY email;
```

`WHERE` loại các dòng email NULL trước, rồi `DISTINCT` loại các email trùng nhau còn lại.

## WHERE và DISTINCT khác nhau ở đâu?

Xem câu SQL sau:

```sql runnable
SELECT DISTINCT name
FROM customers
WHERE email IS NULL
ORDER BY name;
```

Theo dấu cả ba hồ sơ mẫu. Bảng này mô tả ý nghĩa của các bước trong truy vấn.

| Bước | Dòng hoặc giá trị còn lại trong mẫu |
| --- | --- |
| `FROM customers` đọc hồ sơ | Mã 1, 2, 4 |
| `WHERE email IS NULL` lọc hồ sơ | Mã 1, 2. Hồ sơ 4 có email nên dừng ở đây. |
| Chiếu cột `name` | Hai dòng `Alex Rivers` |
| `DISTINCT` loại trùng | Một dòng `Alex Rivers` |
| `ORDER BY name` sắp danh sách | Một dòng `Alex Rivers` |

Bỏ `WHERE` thì cả ba hồ sơ mẫu đều qua bước lọc. Sau khi bỏ trùng, hai tên `Alex Rivers` và `Customer 4` có mặt. Bỏ `ORDER BY` thì hai tên vẫn có mặt trong biến thể đó, nhưng PostgreSQL không bảo đảm thứ tự.

## Khi nào không nên dùng DISTINCT?

Giả sử bạn được giao nhiệm vụ đếm số khách hàng. Nếu chỉ lấy tên khác nhau rồi đếm, hai khách hàng cùng tên có thể bị tính thành một. Để đếm khách hàng, cần dựa vào bản ghi hoặc mã định danh `customer_id`, không chỉ dựa vào `name`.

Tương tự, nếu đang kiểm tra toàn bộ đơn hàng, việc loại dòng trùng không đúng mục đích có thể che mất thông tin quan trọng.

Vì vậy, chỉ dùng `DISTINCT` khi câu hỏi thực sự cần **những giá trị hoặc tổ hợp giá trị khác nhau**. Không cần thêm nó vào mọi truy vấn.

Nếu cần liệt kê các thành phố có khách, một dòng cho mỗi giá trị `city` là phù hợp. Khi gặp kết quả có vẻ lặp, hãy xem hai dòng đại diện cho cùng một đối tượng hay hai đối tượng có vài thuộc tính giống nhau. Ở chương `JOIN`, ta sẽ gặp trường hợp điều kiện ghép sai tạo thêm dòng và có thể làm sai phép tính. Khi đó cần sửa điều kiện ghép trước.

## Kết luận

`DISTINCT` giữ một dòng cho mỗi tổ hợp giá trị đã chọn. Khi so hai dòng để loại trùng, các ô `NULL` cùng cột được xem là tương đương và các cột còn lại vẫn được so.

Bài tiếp theo sẽ giúp bạn tìm dữ liệu thuận tiện hơn bằng **IN, BETWEEN và LIKE**.
