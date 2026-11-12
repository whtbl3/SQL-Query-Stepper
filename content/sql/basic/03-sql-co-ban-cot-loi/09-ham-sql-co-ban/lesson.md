---
schema_version: 1
id: sql-basic-ham-sql-co-ban
title: Các hàm SQL cơ bản
description: 'Bài 09: Các hàm SQL cơ bản; ví dụ trên Chalkline Store, PostgreSQL 16.'
order: 6
estimated_minutes: 30
time_breakdown:
  reading: 18
  practice: 7
  quiz: 5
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
replaces_legacy_id: basic-25
supersedes_pilot_ids: []
prerequisites:
- sql-basic-in-between-like
status: published
---

# Các hàm SQL cơ bản — Xử lý và biến đổi dữ liệu

Các câu SQL trước đây thường trả về dữ liệu đúng như cách nó được lưu trong bảng. Nhưng đôi khi bạn muốn tên khách hàng được viết hoa, muốn biết tên dài bao nhiêu ký tự hoặc muốn hiển thị `Not provided` khi khách hàng chưa có email.

SQL có những **hàm (functions)** để xử lý các yêu cầu này. Chúng nhận giá trị đầu vào và trả về một giá trị mới.

## 1. Hàm nhận giá trị và trả về kết quả

Hãy thử một câu SQL rất ngắn:

```sql runnable
SELECT UPPER('Alex Rivers') AS display_name;
```

| display_name |
| --- |
| ALEX RIVERS |

`UPPER` là hàm chuyển văn bản sang chữ hoa. `'Alex Rivers'` là giá trị đưa vào hàm, còn `display_name` là tên cột kết quả.

Với ví dụ này, chúng ta dùng một chuỗi có sẵn nên không cần `FROM`. Khi đưa một cột của bảng vào hàm, PostgreSQL sẽ tính kết quả cho từng dòng.

## 2. LOWER và UPPER — Chữ thường và chữ hoa

Hai hàm đầu tiên rất dễ nhớ:

- `UPPER(text)`: chuyển văn bản sang chữ hoa.
- `LOWER(text)`: chuyển văn bản sang chữ thường.

Ví dụ:

```sql runnable
SELECT customer_id, name, LOWER(name) AS lowercase_name
FROM customers
WHERE customer_id <= 2
ORDER BY customer_id;
```

Kết quả:

| customer_id | name | lowercase_name |
| ---: | --- | --- |
| 1 | Alex Rivers | alex rivers |
| 2 | Alex Rivers | alex rivers |

Hàm chỉ thay đổi cách dữ liệu xuất hiện trong kết quả. Trong bảng `customers`, tên khách hàng vẫn được lưu như trước.

Bạn cũng có thể dùng hàm trong `WHERE`, chẳng hạn `WHERE LOWER(name) = 'alex rivers'` để so sánh sau khi chuyển tên sang chữ thường.

## 3. TRIM — Bỏ khoảng trắng thừa ở hai đầu

Trong Chalkline Store, khách hàng số 3 có tên được lưu với khoảng trắng ở đầu và cuối:

| customer_id | name |
| ---: | --- |
| 3 | `  ALEX RIVERS  ` |

Nếu hiển thị trực tiếp, khoảng trắng thừa có thể khó nhận ra. Hãy dùng `TRIM`:

```sql runnable
SELECT customer_id, TRIM(name) AS cleaned_name
FROM customers
WHERE customer_id = 3;
```

| customer_id | cleaned_name |
| ---: | --- |
| 3 | ALEX RIVERS |

`TRIM` loại khoảng trắng ở **đầu và cuối** chuỗi. Nó không xóa khoảng trắng bình thường giữa `ALEX` và `RIVERS`.

Chúng ta có thể kết hợp `TRIM` với `LOWER`:

```sql runnable
SELECT customer_id, name,
       LOWER(TRIM(name)) AS normalized_name
FROM customers
WHERE customer_id BETWEEN 1 AND 3
ORDER BY customer_id;
```

| customer_id | name | normalized_name |
| ---: | --- | --- |
| 1 | Alex Rivers | alex rivers |
| 2 | Alex Rivers | alex rivers |
| 3 | `  ALEX RIVERS  ` | alex rivers |

PostgreSQL xử lý `TRIM(name)` trước, sau đó dùng `LOWER(...)` trên kết quả đó. Nhờ vậy, cả ba cách viết tên đều trở thành `alex rivers` trong cột `normalized_name`.

Đây là cách xử lý văn bản để so sánh hoặc hiển thị nhất quán, **không có nghĩa ba mã khách hàng là cùng một người**.

## 4. LENGTH — Đếm số ký tự

Nếu muốn biết tên khách hàng dài bao nhiêu ký tự, dùng `LENGTH`:

```sql runnable
SELECT customer_id, name, LENGTH(name) AS name_length
FROM customers
WHERE customer_id IN (1, 4)
ORDER BY customer_id;
```

| customer_id | name | name_length |
| ---: | --- | ---: |
| 1 | Alex Rivers | 11 |
| 4 | Customer 4 | 10 |

`Alex Rivers` có 4 chữ cái trong `Alex`, một dấu cách và 6 chữ cái trong `Rivers`, tổng cộng 11 ký tự.

Bạn còn có thể tìm những tên dài hơn 10 ký tự:

```sql runnable
SELECT customer_id, name
FROM customers
WHERE LENGTH(name) > 10
ORDER BY customer_id;
```

`LENGTH` tính số ký tự của văn bản, không phải số byte dùng để lưu văn bản đó.

## 5. ROUND — Làm tròn số

Giá sản phẩm được lưu ở `products.unit_price`. Khi cần hiển thị giá đã làm tròn, chúng ta có thể dùng `ROUND`.

Trước tiên, xem một vài giá trị để hiểu quy tắc:

| Giá trị ban đầu | Sau khi làm tròn đến số nguyên |
| ---: | ---: |
| 29.90 | 30 |
| 149.99 | 150 |
| 499.49 | 499 |

Bạn có thể thử trực tiếp:

```sql runnable
SELECT ROUND(29.90, 0) AS rounded_price;
```

`ROUND(29.90, 0)` trả về `30`. Số `0` cho biết chúng ta không giữ chữ số nào sau dấu thập phân.

Khi dùng với bảng sản phẩm:

```sql runnable
SELECT product_id, unit_price,
       ROUND(unit_price, 0) AS rounded_price
FROM products
ORDER BY product_id
LIMIT 5;
```

Hàm sẽ được áp dụng cho giá của từng sản phẩm. Những giá `75.00`, `30.00` hay `40.00` vốn đã là số nguyên về giá trị nên không thay đổi khi làm tròn.

Lưu ý: một mức giá đã làm tròn không nhất thiết bằng giá gốc. Khi làm báo cáo tiền tệ, cần biết mình đang dùng giá gốc hay giá đã làm tròn để tránh sai số.

## 6. COALESCE — Hiển thị giá trị thay thế khi gặp NULL

Một vài khách hàng chưa cung cấp email:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Giả sử danh sách hiển thị cần có dòng chữ `Not provided` thay cho email NULL.

```sql runnable
SELECT customer_id, name,
       COALESCE(email, 'Not provided') AS display_email
FROM customers
WHERE customer_id IN (1, 2, 4)
ORDER BY customer_id;
```

Kết quả:

| customer_id | name | display_email |
| ---: | --- | --- |
| 1 | Alex Rivers | Not provided |
| 2 | Alex Rivers | Not provided |
| 4 | Customer 4 | customer4@example.test |

`COALESCE` lần lượt xét các giá trị được đưa vào và trả về giá trị đầu tiên **không phải NULL**. Nếu email đã có, nó giữ email đó; nếu email là NULL, nó lấy chuỗi thay thế.

Hãy nhớ: `Not provided` chỉ là chữ hiển thị trong kết quả. PostgreSQL **không tự ghi** chuỗi này vào cột email của khách hàng.

## 7. Kết hợp các hàm khi cần

Bạn có thể sử dụng nhiều hàm trong một câu SQL, thậm chí lồng chúng vào nhau như `LOWER(TRIM(name))`. Điều quan trọng là hiểu từng bước: đầu tiên bỏ khoảng trắng, sau đó chuyển sang chữ thường.

Hãy bắt đầu bằng những hàm đơn giản. Khi kết quả đúng rồi, bạn mới kết hợp chúng để xử lý những yêu cầu phức tạp hơn.

## Kết luận

`LOWER` và `UPPER` đổi chữ hoa, chữ thường; `TRIM` loại khoảng trắng hai đầu; `LENGTH` đếm ký tự; `ROUND` làm tròn số; `COALESCE` tạo giá trị thay thế khi gặp NULL. Các hàm này giúp biến đổi **giá trị trả về trong SELECT**, không tự sửa dữ liệu nguồn.

Bài tiếp theo sẽ giới thiệu những hàm dùng để **tính toán trên nhiều dòng cùng lúc**.

## Nguồn tham khảo
- Alan Beaulieu, *Learning SQL*, 3rd ed., O’Reilly, 2020, các chương về biểu thức, hàm và xử lý dữ liệu.
- Allen G. Taylor, *SQL For Dummies*, 9th ed., Wiley, 2019 — các phần về hàm và biểu thức SQL.
- [PostgreSQL 16 — String Functions](https://www.postgresql.org/docs/16/functions-string.html).
- [PostgreSQL 16 — Mathematical Functions](https://www.postgresql.org/docs/16/functions-math.html).
- [PostgreSQL 16 — Conditional Expressions](https://www.postgresql.org/docs/16/functions-conditional.html).
