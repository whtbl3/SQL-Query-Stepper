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

Trước khi gửi danh sách khách, bạn muốn tên viết nhất quán và ô email thiếu có nhãn dễ đọc. Giá trị trong bảng vẫn có thể được giữ nguyên, còn câu truy vấn tính giá trị hiển thị khi đọc. Thử trước một hàm trên một chuỗi ngắn để thấy giá trị nào đi vào và giá trị nào đi ra.

## Hàm nhận giá trị và trả về kết quả

Hãy thử một câu SQL rất ngắn:

```sql runnable
SELECT UPPER('Alex Rivers') AS display_name;
```

| display_name |
| --- |
| ALEX RIVERS |

`UPPER` là hàm chuyển văn bản sang chữ hoa. `'Alex Rivers'` là giá trị đưa vào hàm, còn `display_name` là tên cột kết quả.

Với ví dụ này, chúng ta dùng một chuỗi có sẵn nên không cần `FROM`. Khi đưa một cột của bảng vào hàm, PostgreSQL sẽ tính kết quả cho từng dòng.

## LOWER và UPPER — Chữ thường và chữ hoa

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

## TRIM — Bỏ khoảng trắng thừa ở hai đầu

Trong Chalkline Store, tên khách hàng số 3 có hai dấu cách ở mỗi đầu. Hai dấu cách đầu chuỗi có thể làm mẫu tìm tên ở Bài 08 bị trượt.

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

Mặc định, `TRIM(text)` bỏ ký tự dấu cách ở **cả hai đầu**. Dấu cách giữa `ALEX` và `RIVERS` vẫn còn. Tab là ký tự khác và được giữ nguyên theo mặc định này.

Chúng ta có thể kết hợp `TRIM` với `LOWER`:

```sql runnable
SELECT customer_id, name,
       TRIM(name) AS trimmed_name,
       LOWER(TRIM(name)) AS normalized_name
FROM customers
WHERE customer_id BETWEEN 1 AND 3
ORDER BY customer_id;
```

| customer_id | name | trimmed_name | normalized_name |
| ---: | --- | --- | --- |
| 1 | Alex Rivers | Alex Rivers | alex rivers |
| 2 | Alex Rivers | Alex Rivers | alex rivers |
| 3 | `  ALEX RIVERS  ` | ALEX RIVERS | alex rivers |

Với khách 3, PostgreSQL bỏ bốn dấu cách ngoài cùng để được `ALEX RIVERS`, rồi `LOWER` chuyển thành `alex rivers`. Mỗi mã khách vẫn có dòng kết quả riêng. Tên đã chuẩn hóa giúp so sánh nhất quán, và hai khách khác nhau vẫn có thể trùng tên.

## LENGTH — Đếm số ký tự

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

`LENGTH(text)` đếm ký tự, gồm cả dấu cách và tab. Chuỗi rỗng dài 0 ký tự. Đầu vào `NULL` cho kết quả `NULL`. Để xem mặc định `TRIM` bỏ ký tự nào, hãy so sánh `A` có một dấu cách ở mỗi đầu với `A` có một tab ở mỗi đầu. Chuỗi thứ hai trong câu SQL chứa các ký tự tab thật.

```sql runnable
SELECT LENGTH(TRIM(' A ')) AS spaces_trimmed_length,
       LENGTH(TRIM('	A	')) AS tabs_trimmed_length;
```

| spaces_trimmed_length | tabs_trimmed_length |
| ---: | ---: |
| 1 | 3 |

## ROUND — Làm tròn số

Cột `products.unit_price` có kiểu `numeric`, kiểu số thập phân chính xác của PostgreSQL. Đối số thứ hai trong `ROUND(numeric, s)` quy định số chữ số sau dấu thập phân. Dùng 0 để làm tròn đến số nguyên. Khi bỏ đối số thứ hai, PostgreSQL cũng làm tròn đến số nguyên gần nhất.

Trước tiên, xem một vài giá trị để hiểu quy tắc:

| Giá trị ban đầu | Sau khi làm tròn đến số nguyên |
| ---: | ---: |
| 29.90 | 30 |
| 149.99 | 150 |
| 499.49 | 499 |

Thử thêm vài giá trị nằm đúng giữa hai kết quả có thể có. Với kiểu `numeric`, điểm giữa được làm tròn ra xa 0. Trước khi chạy, hãy dự đoán kết quả của `2.5` và `-2.5`.

```sql runnable
SELECT ROUND(29.90, 0) AS rounded_price,
       ROUND(2.5) AS positive_half,
       ROUND(-2.5) AS negative_half,
       ROUND(29.905, 2) AS rounded_to_cents;
```

| rounded_price | positive_half | negative_half | rounded_to_cents |
| ---: | ---: | ---: | ---: |
| 30 | 3 | -3 | 29.91 |

`2.5` và `-2.5` lần lượt làm tròn thành `3` và `-3`, xa 0 hơn. Khi giữ hai chữ số thập phân, `29.905` nằm đúng giữa `29.90` và `29.91`, nên làm tròn thành `29.91`.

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

## COALESCE — Hiển thị giá trị thay thế khi gặp NULL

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

`COALESCE` xét các đối số từ trái sang phải và trả về giá trị khác `NULL` đầu tiên. Nếu tất cả đối số đều là `NULL`, kết quả cũng là `NULL`, như trong `COALESCE(NULL::text, NULL)`. Chuỗi rỗng vẫn là một giá trị, nên `COALESCE('', 'Guest')` trả về chuỗi rỗng.

Hãy nhớ: `Not provided` chỉ là chữ hiển thị trong kết quả. PostgreSQL **không tự ghi** chuỗi này vào cột email của khách hàng.

## Kết hợp các hàm khi cần

Bạn có thể sử dụng nhiều hàm trong một câu SQL, thậm chí lồng chúng vào nhau như `LOWER(TRIM(name))`. Điều quan trọng là hiểu từng bước: đầu tiên bỏ khoảng trắng, sau đó chuyển sang chữ thường.

Hãy bắt đầu bằng những hàm đơn giản. Khi kết quả đúng rồi, bạn mới kết hợp chúng để xử lý những yêu cầu phức tạp hơn.

Với tên nhập từ tệp, hãy quyết định có coi tên toàn dấu cách là tên thiếu hay không. `TRIM` biến tên này thành chuỗi rỗng. Sau đó, `NULLIF(value, '')` trả `NULL` nếu `value` là chuỗi rỗng và trả `value` trong các trường hợp còn lại. Ta có thể xử lý bước này trước khi đặt tên hiển thị.

### Giữ dấu vết của giá trị trước và sau khi xử lý

Tệp nhập giả định có một tên kèm dấu cách ở hai đầu, một tên toàn dấu cách và một ô thiếu. Hai dòng sau đều nhận nhãn `Guest`. Hãy hiện độ dài trước và sau `TRIM` cùng với giá trị sau `NULLIF` để theo dõi cách mỗi dòng nhận nhãn. `VALUES` cung cấp ba dòng thử, mỗi dòng là một bản ghi nhập.

```sql runnable
SELECT input_id,
       LENGTH(raw_name) AS input_length,
       LENGTH(TRIM(raw_name)) AS clean_length,
       NULLIF(TRIM(raw_name), '') AS name_before_label,
       COALESCE(LOWER(NULLIF(TRIM(raw_name), '')), 'Guest') AS display_name
FROM (VALUES
    (1, '  ALEX RIVERS  '),
    (2, '   '),
    (3, CAST(NULL AS text))
) AS imported(input_id, raw_name)
ORDER BY input_id;
```

| input_id | input_length | clean_length | name_before_label | display_name |
| ---: | ---: | ---: | --- | --- |
| 1 | 15 | 11 | ALEX RIVERS | alex rivers |
| 2 | 3 | 0 | NULL | Guest |
| 3 | NULL | NULL | NULL | Guest |

Ở dòng 2, sau khi bỏ dấu cách ta có chuỗi rỗng dài 0 ký tự. `NULLIF` chuyển chuỗi rỗng ấy thành `NULL`. Ở dòng 3, đầu vào đã thiếu nên cả hai độ dài và `name_before_label` đều là `NULL`. Khi đến `COALESCE`, cả hai dòng đều thiếu tên và nhận nhãn `Guest`. Để đếm số dòng có tên sau khi xử lý, hãy đếm giá trị ở `name_before_label`. Đếm `display_name` sẽ tính thêm cả hai nhãn. Bài tiếp theo sẽ cho thấy cách đếm giá trị có mặt.

## Kết luận

`LOWER` và `UPPER` đổi chữ hoa, chữ thường; `TRIM` loại khoảng trắng hai đầu; `LENGTH` đếm ký tự; `ROUND` làm tròn số; `COALESCE` tạo giá trị thay thế khi gặp NULL. Các hàm này giúp biến đổi **giá trị trả về trong SELECT**, không tự sửa dữ liệu nguồn.

Bài tiếp theo sẽ giới thiệu những hàm dùng để **tính toán trên nhiều dòng cùng lúc**.
