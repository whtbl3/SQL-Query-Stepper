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

Hãy nhớ lại hai khách hàng cùng tên `Alex Rivers` trong Chalkline Store. Nếu bạn muốn xem **danh sách khách hàng**, cả hai đều cần xuất hiện. Nhưng nếu chỉ muốn biết **có những tên nào** trong dữ liệu, bạn không cần đọc tên `Alex Rivers` hai lần.

Đó là tình huống phù hợp để sử dụng `DISTINCT`.

## 1. SELECT thông thường giữ các giá trị trùng nhau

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

Tên `Alex Rivers` xuất hiện hai lần vì có hai bản ghi khách hàng khác nhau. Đây không phải lỗi. `SELECT` chưa yêu cầu loại bỏ những giá trị trùng nhau.

## 2. DISTINCT — Mỗi giá trị khác nhau chỉ xuất hiện một lần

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

## 3. DISTINCT với nhiều cột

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

## 4. DISTINCT và giá trị NULL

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

Dù email NULL xuất hiện ở hai dòng nguồn, `DISTINCT` chỉ hiển thị một dòng NULL. Điều này **không** có nghĩa hai khách hàng có cùng một địa chỉ email; họ đều chưa có email được ghi nhận.

Nếu bạn chỉ muốn những email đã có giá trị, kết hợp thêm `WHERE`:

```sql runnable
SELECT DISTINCT email
FROM customers
WHERE email IS NOT NULL
ORDER BY email;
```

`WHERE` loại các dòng email NULL trước, rồi `DISTINCT` loại các email trùng nhau còn lại.

## 5. WHERE và DISTINCT khác nhau ở đâu?

Xem câu SQL sau:

```sql runnable
SELECT DISTINCT name
FROM customers
WHERE email IS NULL
ORDER BY name;
```

Hãy đọc theo mục đích:

- `WHERE email IS NULL`: Chỉ xét khách hàng chưa có email.
- `SELECT DISTINCT name`: Lấy những tên khác nhau trong nhóm khách hàng đó.
- `ORDER BY name`: Sắp xếp danh sách tên.

Nếu chỉ xét hai khách hàng số 1 và 2, kết quả có một tên `Alex Rivers`. `WHERE` quyết định **dòng nào đủ điều kiện**, còn `DISTINCT` quyết định **những giá trị đầu ra giống nhau có nên lặp lại**.

## 6. Khi nào không nên dùng DISTINCT?

Giả sử bạn được giao nhiệm vụ đếm số khách hàng. Nếu chỉ lấy tên khác nhau rồi đếm, hai khách hàng cùng tên có thể bị tính thành một. Để đếm khách hàng, cần dựa vào bản ghi hoặc mã định danh `customer_id`, không chỉ dựa vào `name`.

Tương tự, nếu đang kiểm tra toàn bộ đơn hàng, việc loại dòng trùng không đúng mục đích có thể che mất thông tin quan trọng.

Vì vậy, chỉ dùng `DISTINCT` khi câu hỏi thực sự cần **những giá trị hoặc tổ hợp giá trị khác nhau**. Không cần thêm nó vào mọi truy vấn.

## Kết luận

`DISTINCT` loại các dòng trùng lặp trong kết quả truy vấn. Với một cột, nó lấy những giá trị khác nhau của cột đó. Với nhiều cột, nó xét toàn bộ tổ hợp giá trị. Trong phép loại trùng, những NULL giống nhau được thể hiện bằng một dòng NULL.

Bài tiếp theo sẽ giúp bạn tìm dữ liệu thuận tiện hơn bằng **IN, BETWEEN và LIKE**.

## Nguồn tham khảo
- Alan Beaulieu, *Learning SQL*, 3rd ed., O’Reilly, 2020 — các phần SELECT và kết quả truy vấn.
- Allen G. Taylor, *SQL For Dummies*, 9th ed., Wiley, 2019 — SELECT DISTINCT và truy vấn bảng quan hệ.
- [PostgreSQL 16 — Select Lists](https://www.postgresql.org/docs/16/queries-select-lists.html).
- [PostgreSQL 16 — SELECT](https://www.postgresql.org/docs/16/sql-select.html).
