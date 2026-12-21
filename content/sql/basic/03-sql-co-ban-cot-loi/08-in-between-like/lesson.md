---
schema_version: 1
id: sql-basic-in-between-like
title: IN, BETWEEN và LIKE
description: 'Bài 08: IN, BETWEEN và LIKE; ví dụ trên Chalkline Store, PostgreSQL 16.'
order: 5
estimated_minutes: 35
time_breakdown:
  reading: 20
  practice: 10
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
  - sku
replaces_legacy_id: basic-09
supersedes_pilot_ids: []
prerequisites:
- sql-basic-distinct
status: published
---

# IN, BETWEEN và LIKE — Tìm kiếm linh hoạt hơn

Chăm sóc khách hàng có ba yêu cầu. Họ có sẵn một danh sách mã cần tra, muốn tìm các sản phẩm trong một khoảng giá, và đôi khi chỉ nhớ vài ký tự của một cái tên. Cả ba truy vấn sẽ dùng `WHERE`. Ta bắt đầu với yêu cầu đã biết chính xác các mã, rồi đổi cách kiểm tra cho hai yêu cầu còn lại.

## IN — Tìm trong một danh sách

Hãy xem một số khách hàng:

| customer_id | name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |
| 4 | Customer 4 |

Nếu muốn tìm khách hàng có mã 1 hoặc 4, bạn đã biết cách dùng `OR`:

```sql
WHERE customer_id = 1 OR customer_id = 4
```

Nhưng với `IN`, chúng ta có thể viết ngắn hơn:

```sql runnable
SELECT customer_id, name
FROM customers
WHERE customer_id IN (1, 4)
ORDER BY customer_id;
```

Kết quả:

| customer_id | name |
| ---: | --- |
| 1 | Alex Rivers |
| 4 | Customer 4 |

`IN (1, 4)` có nghĩa là mã khách hàng bằng **một trong các giá trị** được liệt kê. Nó không có nghĩa là chọn mọi số từ 1 đến 4.

Muốn loại trừ những khách hàng có mã 1 hoặc 2, dùng `NOT IN`:

```sql runnable
SELECT customer_id, name
FROM customers
WHERE customer_id NOT IN (1, 2)
ORDER BY customer_id;
```

`NOT IN` phủ định kết quả của `IN`. Để xem điều gì xảy ra khi danh sách có `NULL`, giữ mã 1 và 4 rồi thêm một mã bị thiếu. Ta dùng `VALUES` để tạo ba dòng thử với một cột tên `x`. Đặt hai phép thử trong `SELECT` để nhìn thấy cả những kết quả mà `WHERE` sẽ loại.

```sql runnable
SELECT x, x IN (1, NULL) AS in_list, x NOT IN (1, NULL) AS not_in_list
FROM (VALUES (1), (4), (NULL)) AS sample(x)
ORDER BY x NULLS LAST;
```

| x | in_list | not_in_list |
| ---: | --- | --- |
| 1 | TRUE | FALSE |
| 4 | NULL | NULL |
| NULL | NULL | NULL |

Đọc `x IN (1, NULL)` như `x = 1 OR x = NULL`. Phép so sánh với `NULL` cho kết quả không xác định (`UNKNOWN`), hiển thị là `NULL` trong hai cột kết quả. Với mã 1, `TRUE OR UNKNOWN` cho `TRUE`, nên phủ định của nó là `FALSE`. Với mã 4, `FALSE OR UNKNOWN` cho `UNKNOWN`. Với mã bị thiếu, cả hai phép so sánh đều cho `UNKNOWN`. Phủ định của `UNKNOWN` vẫn là `UNKNOWN`.

`WHERE` chỉ giữ dòng có điều kiện `TRUE`. Vì vậy `WHERE x IN (1, NULL)` giữ mã 1, còn `WHERE x NOT IN (1, NULL)` loại cả ba dòng thử. Khi kiểm tra dữ liệu bị thiếu, dùng `IS NULL` hoặc `IS NOT NULL` như Bài 05.

## BETWEEN — Tìm trong một khoảng

Giả sử người quản lý muốn xem sản phẩm có giá từ 20 đến 50, **bao gồm cả 20 và 50**. Trước khi chạy, hãy dự đoán hai sản phẩm giá 20 và 50 có xuất hiện không.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id <= 6
  AND unit_price BETWEEN 20 AND 50
ORDER BY unit_price, product_id;
```

Trong sáu sản phẩm đầu tiên đã học, các dòng phù hợp là:

| product_id | unit_price |
| ---: | ---: |
| 6 | 20.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |

`BETWEEN 20 AND 50` tương đương:

```sql
unit_price >= 20 AND unit_price <= 50
```

Hãy chú ý sản phẩm giá `50.00` vẫn được chọn. **BETWEEN bao gồm cả hai đầu của khoảng**.

Nếu yêu cầu là “từ 20 đến *dưới* 50”, hãy thay điều kiện giá bằng `unit_price >= 20 AND unit_price < 50`. Chỉ sản phẩm 4 ở đúng giá 50 bị loại. Sản phẩm 6 ở giá 20 vẫn được giữ.

`NOT BETWEEN 20 AND 50` chọn các giá nằm ngoài khoảng đó, đối với giá trị số xác định.

Khi làm việc với ngày giờ, cần cẩn thận hơn: một mốc 00:00 đầu ngày không đại diện cho tất cả các thời điểm trong ngày. Chúng ta sẽ tìm hiểu kỹ việc lọc dữ liệu thời gian ở những bài sau.

## LIKE — Tìm theo một phần văn bản

Giả sử bạn nhớ khách hàng có tên bắt đầu bằng `Alex`, nhưng không nhớ đầy đủ họ tên.

Điều kiện `name = 'Alex'` chỉ khớp với tên chính xác là `Alex`, không khớp `Alex Rivers`. Ta sử dụng `LIKE`:

```sql runnable
SELECT customer_id, name
FROM customers
WHERE name LIKE 'Alex%'
ORDER BY customer_id;
```

Kết quả:

| customer_id | name |
| ---: | --- |
| 1 | Alex Rivers |
| 2 | Alex Rivers |

`LIKE` so mẫu với **toàn bộ chuỗi**. Dấu `%` khớp với **từ 0 ký tự trở lên**. Vì vậy `'Alex%'` tìm tên bắt đầu bằng `Alex`, dù phần phía sau dài bao nhiêu.

Hãy xem một số mẫu thường dùng:

| Mẫu | Tìm kiếm |
| --- | --- |
| `'Alex%'` | Bắt đầu bằng `Alex` |
| `'%Rivers'` | Kết thúc bằng `Rivers` |
| `'%Riv%'` | Có chứa `Riv` ở bất kỳ vị trí nào |
| `'Alex _ivers'` | Sau `Alex ` có đúng một ký tự trước `ivers` |

Dấu `_` đại diện cho **đúng một ký tự**, khác với `%` có thể đại diện cho không, một hoặc nhiều ký tự.

Một ví dụ khác là tìm các email kết thúc bằng `@example.test`:

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE email LIKE '%@example.test'
ORDER BY customer_id;
```

Trong những khách hàng ở đầu bài, `customer4@example.test` cho kết quả `TRUE`. Hai email `NULL` cho `UNKNOWN`, nên `WHERE` loại cả hai dòng. Phép so mẫu ở đây chỉ kiểm tra đoạn cuối của địa chỉ email.

## ILIKE — Không phân biệt chữ hoa và chữ thường

Trong PostgreSQL, `LIKE` thông thường có phân biệt chữ hoa và chữ thường. Mẫu `'alex%'` không khớp với tên `Alex Rivers` theo cách so khớp thông thường.

Nếu muốn tìm mà không cần quan tâm viết hoa hay viết thường, dùng `ILIKE`:

```sql runnable
SELECT customer_id, name
FROM customers
WHERE name ILIKE 'alex%'
ORDER BY customer_id;
```

Lúc này, `Alex Rivers` vẫn được tìm thấy. Tuy nhiên, `ILIKE` **không tự xóa khoảng trắng ở đầu hoặc cuối tên**. Để xử lý khoảng trắng, bạn sẽ học hàm `TRIM` ở Bài 09.

`ILIKE` là phần mở rộng của PostgreSQL. Nó so khớp không phân biệt hoa thường theo quy tắc của thiết lập ngôn ngữ đang dùng (locale).

### Đọc mẫu trên từng chuỗi

Thử dự đoán trước hai dòng. Nếu dấu `%` có thể khớp với 0 ký tự, `A` có qua mẫu `A%` không? Nếu `LIKE` xét toàn bộ chuỗi, cần mẫu nào để tìm chữ `A` trong `BA`?

```sql runnable
SELECT sample_text,
       sample_text LIKE 'A%' AS starts_with_a,
       sample_text LIKE 'A_' AS a_plus_one,
       sample_text LIKE '%A%' AS contains_a,
       sample_text ILIKE 'A%' AS starts_with_a_ignore_case
FROM (VALUES (1, 'A'), (2, 'AB'), (3, 'ABC'),
             (4, 'BA'), (5, 'aB'), (6, NULL)) AS sample(pos, sample_text)
ORDER BY pos;
```

| sample_text | starts_with_a | a_plus_one | contains_a | starts_with_a_ignore_case |
| --- | --- | --- | --- | --- |
| A | TRUE | FALSE | TRUE | TRUE |
| AB | TRUE | TRUE | TRUE | TRUE |
| ABC | TRUE | FALSE | TRUE | TRUE |
| BA | FALSE | FALSE | TRUE | FALSE |
| aB | FALSE | FALSE | FALSE | TRUE |
| NULL | NULL | NULL | NULL | NULL |

Ở `A%`, dấu `%` khớp với phần đuôi rỗng của `A`, đuôi `B` của `AB` và đuôi `BC` của `ABC`. Mẫu `A_` chỉ vừa với `AB` vì cần đúng một ký tự sau `A`. Để tìm `A` trong `BA`, dùng `%A%` để dấu `%` đầu khớp với `B` và dấu cuối khớp với phần rỗng. `aB` chỉ cho `TRUE` ở cột dùng `ILIKE`. Ô đầu vào `NULL` cho `UNKNOWN` ở cả bốn phép thử.

## Kết hợp các điều kiện

Bây giờ hãy tìm những khách hàng có mã 1, 2 hoặc 4, **đồng thời** có tên bắt đầu bằng `Alex`:

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE customer_id IN (1, 2, 4)
  AND name LIKE 'Alex%'
ORDER BY customer_id;
```

Kết quả:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |

Khách hàng số 4 thuộc danh sách mã được chọn nhưng tên không bắt đầu bằng `Alex`, nên không xuất hiện.

Khi đọc câu SQL này, hãy nhớ: `IN` kiểm tra danh sách, `LIKE` kiểm tra mẫu tên, còn `AND` yêu cầu cả hai điều kiện cùng đúng.

### Từ danh sách đề cử đến danh sách cần mở

Tiếp tục với bảng sản phẩm. Nhân viên nhận bốn mã để duyệt: 2, 3, 4 và 12. Họ chỉ cần mở hàng có giá từ 30 đến dưới 50 và thuộc dãy SKU-00x. Mã sản phẩm xác định danh sách cần xem, giá xác định ngân sách, còn mẫu SKU cho biết định dạng phải khớp. Trước khi đưa cả ba điều kiện vào `WHERE`, giữ bốn dòng đề cử và đặt hai phép kiểm tra còn lại vào `SELECT` để thấy từng lý do.

```sql runnable
SELECT product_id, sku, unit_price,
       unit_price >= 30 AND unit_price < 50 AS in_budget,
       sku LIKE 'SKU-00_' AS early_sku
FROM products
WHERE product_id IN (2, 3, 4, 12)
ORDER BY product_id;
```

| product_id | sku | unit_price | in_budget | early_sku |
| ---: | --- | ---: | --- | --- |
| 2 | SKU-002 | 30.00 | true | true |
| 3 | SKU-003 | 40.00 | true | true |
| 4 | SKU-004 | 50.00 | false | true |
| 12 | SKU-012 | 30.00 | true | false |

Dòng 4 có SKU đúng nhưng ở ngay biên giá trên. Dòng 12 cùng giá với dòng 2 nhưng chữ số hàng chục của SKU khác mẫu. Nếu yêu cầu cả hai phép kiểm tra đúng, chỉ còn 2 và 3.

`AS` đặt tên cho hai cột đầu ra `in_budget` và `early_sku`. Ở cùng cấp truy vấn, `WHERE` lọc dòng trước khi `SELECT` tạo hai cột này, nên dùng lại hai biểu thức gốc và nối chúng với điều kiện mã bằng `AND`.

```sql runnable
SELECT product_id, sku, unit_price
FROM products
WHERE product_id IN (2, 3, 4, 12)
  AND unit_price >= 30 AND unit_price < 50
  AND sku LIKE 'SKU-00_'
ORDER BY product_id;
```

| product_id | sku | unit_price |
| ---: | --- | ---: |
| 2 | SKU-002 | 30.00 |
| 3 | SKU-003 | 40.00 |

Khi tên hoặc SKU đến từ tệp nhập, một dấu cách ở đầu chuỗi cũng đủ làm mẫu trượt. Bài tiếp theo cho bạn cách quan sát và xử lý giá trị đó.

## Kết luận

Dùng `IN` để tìm trong danh sách giá trị, `BETWEEN` để lọc khoảng gồm cả hai đầu, `LIKE` để so khớp mẫu ký tự và `ILIKE` để tìm không phân biệt hoa thường trong PostgreSQL. Chọn đúng công cụ sẽ giúp câu SQL dễ đọc và ít nhầm điều kiện hơn.

Ở Bài 09, chúng ta sẽ học cách **xử lý và biến đổi giá trị ngay trong SELECT** bằng các hàm SQL.
