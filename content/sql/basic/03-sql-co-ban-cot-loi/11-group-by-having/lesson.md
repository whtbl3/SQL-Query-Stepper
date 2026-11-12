---
schema_version: 1
id: sql-basic-group-by-having
title: GROUP BY và HAVING
description: 'Bài 11: GROUP BY và HAVING; ví dụ trên Chalkline Store, PostgreSQL 16.'
order: 8
estimated_minutes: 35
time_breakdown:
  reading: 22
  practice: 8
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
replaces_legacy_id: basic-41
supersedes_pilot_ids: []
prerequisites:
- sql-basic-ham-tong-hop
status: published
---

# GROUP BY và HAVING — Tổng hợp dữ liệu theo nhóm

Ở Bài 10, bạn đã biết đếm tổng số đơn hàng bằng `COUNT(*)`. Nhưng câu hỏi “**Mỗi khách hàng đã đặt bao nhiêu đơn?**” cần một kết quả khác: mỗi khách hàng phải có số đơn hàng riêng.

Để làm được điều đó, chúng ta cần **nhóm các đơn hàng theo khách hàng**. Trong SQL, từ khóa dùng để nhóm dữ liệu là `GROUP BY`.

## 1. GROUP BY — Gom các dòng có cùng giá trị

Hãy xem sáu đơn hàng trong Chalkline Store:

| order_id | customer_id |
| ---: | ---: |
| 7 | NULL |
| 8 | 1 |
| 9 | 1 |
| 10 | 1 |
| 11 | 1 |
| 12 | 1 |

Có năm đơn hàng mang `customer_id = 1` và một đơn không có mã khách hàng.

Nếu muốn PostgreSQL đếm số đơn của mỗi nhóm:

```sql runnable
SELECT customer_id, COUNT(*) AS order_count
FROM orders
WHERE order_id BETWEEN 7 AND 12
GROUP BY customer_id
ORDER BY customer_id NULLS LAST;
```

Kết quả:

| customer_id | order_count |
| ---: | ---: |
| 1 | 5 |
| NULL | 1 |

Hãy đọc từng phần:

- `FROM orders`: Lấy dữ liệu đơn hàng.
- `WHERE order_id BETWEEN 7 AND 12`: Chỉ xét sáu đơn hàng trên.
- `GROUP BY customer_id`: Gom những đơn hàng có cùng mã khách hàng.
- `COUNT(*) AS order_count`: Đếm số đơn trong mỗi nhóm.

Trước khi nhóm, chúng ta có sáu dòng đơn hàng. Sau khi nhóm, kết quả có hai dòng, mỗi dòng đại diện cho **một nhóm**.

## 2. Nhóm NULL có nghĩa gì?

Đơn hàng số 7 có `customer_id` là NULL. PostgreSQL đưa đơn này vào nhóm NULL.

Nếu có nhiều đơn hàng với `customer_id` NULL, chúng sẽ được tính chung trong nhóm đó. Nhưng điều này **không có nghĩa** các đơn hàng ấy đều do cùng một khách vãng lai đặt. Nó chỉ có nghĩa những đơn đó không có mã khách hàng đăng ký được ghi nhận.

Đây là lý do cần hiểu mỗi nhóm đại diện cho điều gì trước khi diễn giải kết quả.

## 3. WHERE — Lọc dòng trước khi nhóm

Giả sử bạn chỉ muốn thống kê các đơn hàng có mã khách hàng đăng ký.

```sql runnable
SELECT customer_id, COUNT(*) AS order_count
FROM orders
WHERE order_id BETWEEN 7 AND 12
  AND customer_id IS NOT NULL
GROUP BY customer_id;
```

Kết quả:

| customer_id | order_count |
| ---: | ---: |
| 1 | 5 |

`WHERE customer_id IS NOT NULL` loại đơn hàng số 7 **trước khi** thực hiện GROUP BY. Vì vậy, nhóm NULL không còn xuất hiện.

Bạn đã học `WHERE` dùng để lọc dòng. Ở đây nó vẫn giữ nguyên nhiệm vụ đó, chỉ khác là các dòng được chọn sẽ tiếp tục được đem đi nhóm.

## 4. HAVING — Lọc nhóm sau khi tính toán

Bây giờ, người quản lý muốn tìm những khách hàng đăng ký có **ít nhất ba đơn hàng**.

Chúng ta cần đếm đơn của từng khách hàng trước, rồi giữ những nhóm có kết quả đếm từ 3 trở lên.

```sql runnable
SELECT customer_id, COUNT(*) AS order_count
FROM orders
WHERE order_id BETWEEN 7 AND 12
  AND customer_id IS NOT NULL
GROUP BY customer_id
HAVING COUNT(*) >= 3;
```

Kết quả:

| customer_id | order_count |
| ---: | ---: |
| 1 | 5 |

Từ khóa `HAVING` kiểm tra **kết quả của mỗi nhóm**. Ở đây, nhóm khách hàng số 1 có năm đơn, nên đáp ứng điều kiện `COUNT(*) >= 3`.

Bạn không thể dùng `WHERE COUNT(*) >= 3` trong cùng truy vấn, vì `WHERE` được xử lý về mặt logic trước khi kết quả đếm theo nhóm được tạo ra.

Hãy so sánh hai mệnh đề:

| Mệnh đề | Nó lọc điều gì? | Ví dụ |
| --- | --- | --- |
| `WHERE` | Các dòng trước khi nhóm | `customer_id IS NOT NULL` |
| `HAVING` | Các nhóm sau khi tính toán | `COUNT(*) >= 3` |

Một truy vấn có thể dùng cả `WHERE` lẫn `HAVING` vì chúng làm hai công việc khác nhau.

## 5. Vì sao không thể lấy tùy ý một cột chi tiết cùng GROUP BY?

Xét câu SQL:

```sql
SELECT customer_id, order_id, COUNT(*)
FROM orders
GROUP BY customer_id;
```

Trong nhóm khách hàng số 1 có nhiều mã đơn hàng: 8, 9, 10, 11 và 12. Vậy nếu kết quả chỉ hiển thị **một dòng cho khách hàng số 1**, cột `order_id` phải lấy mã nào?

Câu truy vấn không cho PostgreSQL một quy tắc lựa chọn hợp lệ, nên nó báo lỗi. Khi dùng `GROUP BY`, hãy chọn cột dùng để nhóm hoặc dùng hàm tổng hợp cho những giá trị khác.

Nếu bạn muốn lấy mã đơn hàng **nhỏ nhất** trong mỗi nhóm, hãy viết rõ:

```sql runnable
SELECT customer_id, MIN(order_id) AS smallest_order_id
FROM orders
WHERE order_id BETWEEN 7 AND 12
GROUP BY customer_id
ORDER BY customer_id NULLS LAST;
```

Chú ý: mã đơn nhỏ nhất chưa chắc là đơn hàng được đặt sớm nhất theo thời gian. Muốn tìm đơn sớm nhất, cần dựa vào dữ liệu thời gian phù hợp.

## 6. GROUP BY nhiều cột

Chúng ta cũng có thể nhóm theo **tổ hợp của nhiều cột**. Ví dụ, đếm số khách hàng có cùng tên và email:

```sql runnable
SELECT name, email, COUNT(*) AS customer_count
FROM customers
WHERE customer_id IN (1, 2, 4)
GROUP BY name, email
ORDER BY name, email NULLS LAST;
```

Với ba khách hàng này:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Kết quả:

| name | email | customer_count |
| --- | --- | ---: |
| Alex Rivers | NULL | 2 |
| Customer 4 | customer4@example.test | 1 |

Hai khách hàng đầu tiên thuộc cùng nhóm **tên–email**, vì cả tên lẫn email trùng nhau theo cách GROUP BY xử lý NULL. Tuy nhiên, mã khách hàng của họ khác nhau, nên không được kết luận rằng đó là cùng một người.

Bạn chọn nhóm theo cột nào thì **mỗi dòng kết quả sẽ đại diện cho một giá trị hoặc một tổ hợp giá trị của những cột đó**.

## 7. Kết hợp GROUP BY, HAVING và ORDER BY

Giả sử người quản lý muốn xem những khách hàng có ít nhất hai đơn hàng, xếp người có nhiều đơn nhất lên trước:

```sql runnable
SELECT customer_id, COUNT(*) AS order_count
FROM orders
WHERE customer_id IS NOT NULL
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY order_count DESC, customer_id ASC;
```

Câu SQL thực hiện ba việc:

1. Nhóm đơn theo `customer_id` và đếm số đơn từng nhóm.
2. Chỉ giữ nhóm có ít nhất hai đơn.
3. Sắp theo số đơn giảm dần; nếu bằng nhau thì theo mã khách hàng tăng dần.

Lúc này, kết quả phản ánh **số đơn hàng theo khách hàng**, không phải tổng doanh thu. Một khách hàng đặt nhiều đơn chưa chắc mua nhiều tiền hơn một khách hàng có ít đơn.

## 8. Nhóm sản phẩm theo mức giá

`GROUP BY` không chỉ dành cho khách hàng hoặc đơn hàng. Bạn còn có thể hỏi: “Những mức giá nào có từ hai sản phẩm trở lên?”

```sql runnable
SELECT unit_price, COUNT(*) AS product_count
FROM products
GROUP BY unit_price
HAVING COUNT(*) >= 2
ORDER BY unit_price DESC;
```

Mỗi dòng kết quả đại diện cho **một mức giá**, còn `product_count` cho biết có bao nhiêu sản phẩm mang mức giá đó. Nếu muốn thống kê theo danh mục, chúng ta có thể nhóm theo mã danh mục `category_id` thay vì giá.

## Kết luận

`GROUP BY` gom những dòng có cùng giá trị nhóm để tính toán bằng `COUNT`, `SUM`, `AVG`, `MIN` hoặc `MAX`. `WHERE` lọc dòng **trước khi nhóm**, còn `HAVING` lọc **nhóm sau khi tính**.

Khi viết một truy vấn tổng hợp, hãy tự hỏi: **“Mỗi dòng trong kết quả đang đại diện cho điều gì?”** Trả lời được câu hỏi này sẽ giúp bạn chọn đúng cột nhóm và tránh diễn giải sai báo cáo.

Ở bài tiếp theo, chúng ta sẽ học **JOIN** để kết hợp dữ liệu từ nhiều bảng.

## Nguồn tham khảo
- Alan Beaulieu, *Learning SQL*, 3rd ed., O’Reilly, 2020, chương về nhóm và hàm tổng hợp.
- Allen G. Taylor, *SQL For Dummies*, 9th ed., Wiley, 2019 — các phần về `GROUP BY` và `HAVING`.
- [PostgreSQL 16 — Table Expressions (GROUP BY and HAVING)](https://www.postgresql.org/docs/16/queries-table-expressions.html).
- [PostgreSQL 16 — Aggregate Functions](https://www.postgresql.org/docs/16/functions-aggregate.html).
