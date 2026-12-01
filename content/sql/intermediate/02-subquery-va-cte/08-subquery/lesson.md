---
schema_version: 1
id: sql-intermediate-subquery
title: Subquery — Truy vấn độc lập và tương quan
description: 'Bài 08: Subquery một giá trị, một hàng nhiều cột, bảng; IN, EXISTS và NULL.'
order: 2
estimated_minutes: 53
time_breakdown:
  reading: 38
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- products
- orders
- customers
columns_used:
  products:
  - product_id
  - name
  - unit_price
  - category_id
  orders:
  - order_id
  - customer_id
  - status
  customers:
  - customer_id
  - name
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-set-operations
status: published
---

# Bài 08. Subquery — Truy vấn bên trong truy vấn

Một quản lý muốn gắn nhãn “giá cao” cho những món có giá lớn hơn trung bình cửa hàng. Có hai cách đọc yêu cầu này. Nếu ngưỡng là 32 do quản lý đặt, ta chỉ cần `WHERE unit_price > 32`. Nhưng nếu 32 là trung bình của bảng giá hôm nay, ngày mai giá đổi thì ngưỡng cũng phải đổi. Trước khi lọc, ta cần để một truy vấn trả lời câu hỏi “trung bình hiện tại là bao nhiêu?”.

Bài này dùng bảng giá minh họa năm món để có thể tính tay. Mỗi khối SQL tự tạo đúng năm dòng bằng `VALUES`. Phần `WITH assortment(...) AS (...)` chỉ đặt tên cho bảng nhỏ trong câu đang chạy. Cách đặt tên này sẽ được giải thích trong bài CTE.

| product_id | category_id | unit_price |
| ---: | ---: | ---: |
| 101 | 10 | 20 |
| 102 | 10 | 40 |
| 103 | 10 | 60 |
| 201 | 20 | 15 |
| 202 | 20 | 25 |

## Scalar Subquery

### Tính ngưỡng trước, rồi dùng ngưỡng để lọc

Tạm gác danh sách cần gửi quản lý. Hãy tính riêng mức giá trung bình. Cả năm giá cộng lại bằng 160. Chia cho 5, ta được 32. Câu dưới trả **một dòng, một cột**, chứa số 32. Khi bấm chạy, ô kết quả hiện `32.0000000000000000`: `AVG` trên cột số nguyên trả kiểu `numeric`, nên PostgreSQL in kèm phần thập phân. Giá trị vẫn là 32. Các bảng trong bài ghi gọn thành 32, 40, 20.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT AVG(unit_price) AS store_avg
FROM assortment;
```

Bây giờ đặt `SELECT AVG(unit_price) FROM assortment` trong ngoặc, vào đúng chỗ trước đó ta viết số 32. Một `SELECT` nằm trong câu truy vấn khác được gọi là *truy vấn con* (*subquery*). Ở bên phải dấu `>`, câu ngoài cần đúng một giá trị để so. Truy vấn con dùng theo kiểu đó gọi là *scalar subquery*.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT p.product_id, p.unit_price
FROM assortment AS p
WHERE p.unit_price > (SELECT AVG(unit_price) FROM assortment)
ORDER BY p.product_id;
```

| product_id | unit_price |
| ---: | ---: |
| 102 | 40 |
| 103 | 60 |

Các giá 20, 15 và 25 bị loại vì đều nhỏ hơn 32. Truy vấn con đọc cả bảng giá, trong khi `WHERE` chỉ quyết định những dòng nào của câu ngoài được hiện. Chẳng hạn nếu thêm `p.product_id = 103` vào `WHERE` ngoài, mức trung bình vẫn là 32. Chỉ khi đặt giới hạn đó **bên trong** câu con, tập giá dùng để tính mới đổi.

### Khi vị trí đó chỉ nhận được một giá trị

Nếu thay `AVG(unit_price)` bằng `unit_price`, câu trong ngoặc trả năm dòng. PostgreSQL báo lỗi `more than one row returned by a subquery used as an expression` vì dấu `>` đang đợi một giá trị ở bên phải. Một giá trị cũng có nghĩa là **đúng một cột**. Câu con `SELECT unit_price, product_id FROM assortment LIMIT 1` chỉ trả một dòng, nhưng dòng đó có hai cột, nên PostgreSQL báo lỗi `subquery must return only one column`. Nếu thay bằng `SELECT unit_price FROM assortment WHERE product_id = 999`, câu con trả không dòng nào. PostgreSQL dùng `NULL` ở vị trí đó, nên `WHERE unit_price > NULL` bỏ cả năm dòng. Phân biệt tập rỗng này với `SELECT AVG(...)` trên tập rỗng. `AVG` vẫn tạo một dòng nhưng giá trị trong dòng đó là `NULL`.

Ta cũng có thể dùng scalar subquery ở danh sách `SELECT` nếu muốn hiện ngưỡng cạnh giá từng món. Đó là cách quan sát dữ liệu trước khi lọc. Bài EXPLAIN sẽ dùng đúng bảng năm món này để đo cách PostgreSQL tạo ra ngưỡng đó. [PostgreSQL 16 — Scalar subqueries](https://www.postgresql.org/docs/16/sql-expressions.html#SQL-SYNTAX-SCALAR-SUBQUERIES)

## Correlated Subquery

### Mỗi sản phẩm cần ngưỡng của chính danh mục mình

Nhìn lại món 202. Giá 25 thấp hơn trung bình cả cửa hàng, nên ở trên nó bị loại. Hai món trong danh mục 20 chỉ có giá 15 và 25. Nếu quản lý muốn tìm món đắt hơn mặt bằng **trong danh mục của nó**, ngưỡng của 202 là 20, và món này phải xuất hiện. Khi xem món 103, ta lại cần ba giá của danh mục 10. Câu tính trung bình bây giờ cần một thông tin mà chỉ dòng ngoài mới có.

Gọi sản phẩm đang xét là `p`. Gọi những sản phẩm có thể đóng góp vào phép tính là `s`. Hai tên cùng trỏ vào bảng giá, nhưng chúng có việc khác nhau. Trong câu con, `s.category_id = p.category_id` đọc mã ở dòng `p` rồi kiểm tra nó với từng dòng `s`. Chẳng hạn với món 103, có thể đọc điều kiện như `s.category_id = 10`. Với 202, hãy thay 10 bằng 20.

![Dòng ngoài 103 đưa danh mục 10 vào AVG và nhận 40. Dòng ngoài 202 đưa danh mục 20 vào và nhận 20.](/images/lessons/sql-correlated-average.svg)

Hai lượt trên hình cho thấy cùng một câu con có thể nhận hai mã danh mục. Bảng dưới mở rộng tới cả năm sản phẩm, gồm cả những lượt cùng mã. `AVG` lấy cả giá của món đang xét vì món đó cũng thỏa điều kiện cùng danh mục.

| Dòng ngoài | Mã đưa vào câu con | Dòng được AVG đọc | Trung bình | Giá lớn hơn trung bình? |
| ---: | ---: | --- | ---: | --- |
| 101 | 10 | 101, 102, 103 | (20 + 40 + 60) / 3 = 40 | Không |
| 102 | 10 | 101, 102, 103 | (20 + 40 + 60) / 3 = 40 | Không, vì 40 = 40 |
| 103 | 10 | 101, 102, 103 | (20 + 40 + 60) / 3 = 40 | Có |
| 201 | 20 | 201, 202 | (15 + 25) / 2 = 20 | Không |
| 202 | 20 | 201, 202 | (15 + 25) / 2 = 20 | Có |

Câu con tham chiếu `p.category_id` của câu bao ngoài. Sự phụ thuộc này gọi là *correlation*. Để nhìn rõ nó, chạy câu dưới trước khi thêm bất kỳ phép lọc giá nào. Cột `category_avg` phải đổi từ 40 sang 20 khi sang danh mục 20. Giống `store_avg`, khi chạy cột này hiện `40.0000000000000000` và `20.0000000000000000`; bảng dưới ghi gọn.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT p.product_id, p.category_id, p.unit_price,
       (SELECT AVG(s.unit_price)
        FROM assortment AS s
        WHERE s.category_id = p.category_id) AS category_avg
FROM assortment AS p
ORDER BY p.product_id;
```

| product_id | category_id | unit_price | category_avg |
| ---: | ---: | ---: | ---: |
| 101 | 10 | 20 | 40 |
| 102 | 10 | 40 | 40 |
| 103 | 10 | 60 | 40 |
| 201 | 20 | 15 | 20 |
| 202 | 20 | 25 | 20 |

Mã 103 và 202 có `unit_price` lớn hơn `category_avg`. Lúc nãy, khi ngưỡng là 32 ở mọi dòng, kết quả là 102 và 103. Hãy nhớ món 102 bị loại ở lần này vì ngưỡng của nó tăng từ 32 lên 40, đúng bằng giá món.

### Bỏ nhầm tham chiếu ngoài và gặp mã danh mục thiếu

Thử thay `p.category_id` ở vế phải thành `s.category_id`. Mỗi dòng `s` bây giờ tự so mã với chính nó. Cả năm dòng đều có mã, nên mỗi lần tính `AVG` đều cho 32. Câu vẫn chạy, nhưng báo cáo quay về câu hỏi ban đầu. Đọc riêng ngưỡng trước khi lọc giúp bắt lỗi này ở món 202, nơi ta đợi 20 mà thấy 32.

Nếu thêm `(401, NULL, 70)` vào `VALUES`, với món 401 điều kiện trở thành `s.category_id = NULL`. Cả dòng có mã lẫn dòng thiếu mã đều cho kết quả chưa xác định. Tập đưa vào `AVG` rỗng và cột `category_avg` của 401 là `NULL`. Nếu nghiệp vụ thực sự coi các món chưa phân loại là một nhóm, dùng `s.category_id IS NOT DISTINCT FROM p.category_id` để hai mã thiếu khớp nhau. Với một món chưa phân loại, ngưỡng của nhóm đó là 70.

Bảng năm lượt giúp dự đoán **ý nghĩa** của câu SQL. Khi cần biết máy có thực sự tính lại ba lần cho danh mục 10 hay có cách xử lý khác, ta sẽ xem kế hoạch đo được trong bài EXPLAIN.

## Row Subquery — Một dòng, nhiều cột

Ta muốn tìm sản phẩm có **cùng danh mục và cùng giá** với Product 1:

```sql
SELECT product_id, category_id, unit_price
FROM products
WHERE (category_id, unit_price) = (
    SELECT category_id, unit_price
    FROM products
    WHERE product_id = 1
)
ORDER BY product_id;
```

Phần trong ngoặc, nếu chạy riêng, trả về một dòng có hai cột `(3, 75.00)`: danh mục và giá của Product 1. Bên ngoài so sánh cặp `(category_id, unit_price)` của từng sản phẩm với cặp này theo vị trí tương ứng: cột thứ nhất với 3, cột thứ hai với 75.00. Đây là **Row Subquery**, không phải hai Scalar Subquery độc lập. Một sản phẩm chỉ đi qua điều kiện khi đúng cả danh mục 3 lẫn giá 75,00. Trong dữ liệu mẫu, chỉ chính Product 1 thỏa cả hai, nên câu ngoài trả:

| product_id | category_id | unit_price |
| ---: | ---: | ---: |
| 1 | 3 | 75.00 |

Đừng lẫn hai kết quả: `(3, 75.00)` là cặp giá trị vế trong đưa ra để so, còn bảng trên là kết quả của câu ngoài, có thêm cột `product_id`.

## Table Subquery — Tập kết quả nhiều dòng/cột

```sql runnable
SELECT status, order_count
FROM (
    SELECT status, COUNT(*) AS order_count
    FROM orders
    GROUP BY status
) AS status_counts
WHERE order_count >= 30
ORDER BY order_count DESC, status;
```

Đọc theo thứ tự PostgreSQL xử lý. Truy vấn con trong `FROM` chạy `GROUP BY status` trước và tạo một bảng tạm năm dòng, mỗi trạng thái một dòng:

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |
| shipped | 27 |
| cancelled | 26 |
| draft | 1 |

Sau đó `WHERE order_count >= 30` của câu ngoài xét từng dòng của bảng tạm này. Các nhóm 27, 26 và 1 nhỏ hơn 30 nên bị loại, chỉ còn hai nhóm:

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |

Subquery trong FROM tạo một **derived table**, còn gọi là inline view trong một số hệ quản trị như Oracle. Table Subquery có thể tạo nhiều dòng, nhiều cột; không nhất thiết phải đúng một dòng.

Từ PostgreSQL 16, bí danh `AS status_counts` sau derived table là tùy chọn: bỏ nó đi, câu trên vẫn chạy và trả đúng hai dòng. Ví dụ vẫn đặt tên vì hai lý do. Khi derived table được nối với bảng khác, tên này cho phép viết rõ `status_counts.order_count`. PostgreSQL 15 trở về trước và nhiều hệ quản trị khác bắt buộc phải có bí danh, nên viết sẵn giúp câu lệnh chạy được ở cả những nơi đó. [PostgreSQL 16 — SELECT](https://www.postgresql.org/docs/16/sql-select.html)

## IN — Sử dụng danh sách từ truy vấn con

```sql runnable
SELECT c.customer_id, c.name
FROM customers AS c
WHERE c.customer_id IN (
    SELECT customer_id FROM orders WHERE order_id BETWEEN 1 AND 3
)
ORDER BY c.customer_id;
```

| customer_id | name |
|---:|---|
| 2 | Alex Rivers |
| 3 | `  ALEX RIVERS  ` |
| 4 | Customer 4 |

Subquery tạo tập mã khách hàng 2, 3, 4; IN giữ những khách hàng có mã thuộc tập đó. Subquery trong IN thường trả về nhiều dòng nhưng mỗi dòng chỉ cần một cột để so sánh với `c.customer_id`. Bí danh `c` chỉ khách hàng ở truy vấn ngoài; truy vấn con này không đọc `c` nên độc lập với từng dòng ngoài.

## EXISTS và NOT EXISTS

### Lọc khách có ít nhất một đơn hoàn tất

Bây giờ kết quả cần một dòng mỗi khách và chỉ cần biết có đơn hoàn tất hay không. Khách 1 có hai đơn hoàn tất, 101 và 102. Khách 2 chỉ có bản nháp 103. Khách 3 chưa có đơn. Đơn 104 đã hoàn tất nhưng là đơn vãng lai, không có mã khách. Đọc từng trường hợp theo hai điều kiện: cùng `customer_id` và status = 'completed'.

| customer_id | Đơn hoàn tất khớp khóa | EXISTS |
| ---: | --- | --- |
| 1 | 101, 102 | true |
| 2 | Không có | false |
| 3 | Không có | false |

Mã 2 từng đặt đơn. Nhưng khi thế `c.customer_id` bằng 2, chỉ tìm thấy đơn nháp và điều kiện trạng thái loại nó. Dùng `EXISTS` khi cần khách 1 và dùng `NOT EXISTS` khi cần khách 2, 3, tức những khách chưa có đơn **hoàn tất**. Một `INNER JOIN` với cùng điều kiện sẽ trả hai dòng cho mã 1 vì có hai cặp khách–đơn.

Theo dõi số dòng bên trái đi qua hai loại kiểm tra tồn tại. Hai mã đơn khớp với cùng khách chỉ làm điều kiện đúng một lần.

![EXISTS giữ khách 1 một lần. NOT EXISTS giữ khách 2 và 3, mỗi khách một lần.](/images/lessons/sql-existence-check.svg)

Đây là mô hình semi-join và anti-join. Semi-join giữ dòng trái khi có cặp khớp. Anti-join giữ dòng trái khi tập khớp rỗng. Ta biểu đạt chúng bằng `WHERE EXISTS` và `WHERE NOT EXISTS` trong PostgreSQL. Đơn vãng lai không làm tập khớp của khách 2 đầy lên vì khóa `NULL` không bằng 2.

### Đọc đúng tập rỗng và giá trị NULL

Truy vấn sau đặt ba cách kiểm tra cạnh nhau. Đọc cột `not_in_paid` cho mã 2 trước. Danh sách đơn hoàn tất có giá trị 1, 1 và `NULL`. Mã 2 khác 1, nhưng so với `NULL` cho `UNKNOWN`. Vì vậy 2 `NOT IN` (...) cho `NULL`. Trong phép kiểm tra `NOT EXISTS`, hai dòng mã 1 và dòng guest đều không khớp mã 2, nên tập khớp rỗng và kết quả là true.

```sql runnable
WITH shoppers(customer_id) AS (VALUES (1), (2), (3)),
purchases(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'),
           (103, 2, 'draft'), (104, NULL, 'completed')
)
SELECT c.customer_id,
       EXISTS (SELECT 1 FROM purchases AS o
               WHERE o.customer_id = c.customer_id
                 AND o.status = 'completed') AS has_completed,
       NOT EXISTS (SELECT 1 FROM purchases AS o
                   WHERE o.customer_id = c.customer_id
                     AND o.status = 'completed') AS no_completed,
       c.customer_id NOT IN (SELECT o.customer_id FROM purchases AS o
                             WHERE o.status = 'completed') AS not_in_paid
FROM shoppers AS c
ORDER BY c.customer_id;
```

| customer_id | has_completed | no_completed | not_in_paid |
| ---: | --- | --- | --- |
| 1 | true | false | false |
| 2 | false | true | NULL |
| 3 | false | true | NULL |

Một lỗi khác là đổi `SELECT` 1 thành `SELECT` `COUNT`(*) bên trong `EXISTS`. Không có đơn nào thì `COUNT`(*) vẫn trả **một dòng chứa 0**. `EXISTS` thấy dòng đó và trả true. Khi cần trả số đơn, dùng `COUNT`(*) làm scalar subquery rồi đọc kết quả 2, 0, 0 cho ba khách. Khi cần kiểm tra có dòng, giữ trực tiếp tập đơn phù hợp ở trong `EXISTS`.

## ANY và ALL

### Kiểm tra từng phép so sánh trước khi gộp

Giá 15 lớn hơn 10 và nhỏ hơn 20. Với ANY, một phép so sánh đúng là đủ. Với ALL, một phép so sánh sai làm kết quả sai. Khi tập không có dòng, ANY sai vì không tìm thấy trường hợp đúng và ALL đúng vì không có trường hợp vi phạm. Với tập {10, `NULL`}, ANY vẫn đúng nhờ 10; ALL trả `NULL` vì 15 > `NULL` chưa xác định.

| Tập giá | 15 > ANY | 15 > ALL |
| --- | --- | --- |
| 10, 20 | true | false |
| Rỗng | false | true |
| 10, NULL | true | NULL |

## Chọn truy vấn con theo kết quả cần dùng

Để lấy ngưỡng giá, câu ngoài cần một giá trị. `SELECT` `unit_price` với một `product_id` duy nhất (khóa chính) trả một dòng nếu mã tồn tại; mã không có trả `NULL` khi dùng dưới dạng scalar. Nếu đổi điều kiện thành `category_id` = 10 và lấy trực tiếp `unit_price`, ba giá 20, 40 và 60 gây lỗi nhiều dòng. Khi câu hỏi nói “trung bình”, chọn `AVG`. Khi câu hỏi nói “giá mới nhất”, cần cột thời điểm và cách phá hòa rõ ràng trước khi dùng LIMIT 1. Để biết khách có ít nhất một đơn phù hợp, chỉ cần tập dòng trong `EXISTS`.

[PostgreSQL 16 — Subquery expressions](https://www.postgresql.org/docs/16/functions-subquery.html)
