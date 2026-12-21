---
schema_version: 1
id: sql-basic-ham-tong-hop
title: Hàm tổng hợp — COUNT, SUM, AVG, MIN, MAX
description: 'Bài 10: Hàm tổng hợp — COUNT, SUM, AVG, MIN, MAX; ví dụ trên Chalkline Store, PostgreSQL 16.'
order: 7
estimated_minutes: 30
time_breakdown:
  reading: 18
  practice: 7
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
replaces_legacy_id: basic-32
supersedes_pilot_ids: []
prerequisites:
- sql-basic-ham-sql-co-ban
status: published
---

# COUNT, SUM, AVG, MIN và MAX — Tính toán trên nhiều dòng

Quản lý hỏi cửa hàng có bao nhiêu khách và bao nhiêu người trong số đó đã cung cấp email. Cả hai con số đều lấy từ bảng `customers`, nhưng một phép đếm xét mọi dòng, còn phép còn lại cần một giá trị email. Ta đếm toàn bộ khách trước rồi đổi đúng phần cần thay để tính chỉ số thứ hai.

## COUNT(*) — Đếm số dòng

Để đếm số khách hàng trong bảng `customers`:

```sql runnable
SELECT COUNT(*) AS total_customers
FROM customers;
```

`COUNT(*)` đếm số dòng trong bảng. `AS total_customers` đặt tên cho cột kết quả.

Mỗi dòng đầu vào là một khách hàng. Khi bỏ `GROUP BY`, PostgreSQL coi toàn bộ dòng đưa vào phép tổng hợp là một nhóm. Kết quả ở đây là một dòng ghi tổng số khách hàng.

Nếu muốn đếm sản phẩm thay vì khách hàng, chỉ cần đổi bảng:

```sql runnable
SELECT COUNT(*) AS total_products
FROM products;
```

Số khách đã có. Để trả lời câu hỏi thứ hai, ta giữ cùng bảng và chỉ đếm những dòng có giá trị email.

## COUNT(column)

### Đếm những khách có email

Hai câu SQL `COUNT(*)` và `COUNT(email)` không giống nhau. Hãy nhìn ba khách hàng:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Trong ba dòng này có ba khách hàng, nhưng chỉ một người có giá trị email.

Đánh dấu riêng hai phép đếm trước khi chạy. Với khách 1 và 2, dòng hồ sơ có mặt nhưng cột email trống.

![COUNT(*) đánh dấu cả ba mã 1, 2 và 4. COUNT(email) chỉ đánh dấu mã 4.](/images/lessons/sql-count-rows-values.svg)

Dấu ở cột đầu cho biết hồ sơ được tính. Ở cột sau, một dòng chỉ được tính khi có giá trị email. Tổng hai cột lần lượt là 3 và 1.

Hãy viết một truy vấn để thấy rõ sự khác biệt:

```sql runnable
SELECT COUNT(*) AS total_customers,
       COUNT(email) AS customers_with_email
FROM customers
WHERE customer_id IN (1, 2, 4);
```

Kết quả:

| total_customers | customers_with_email |
| ---: | ---: |
| 3 | 1 |

`COUNT(*)` đếm cả ba dòng. `COUNT(email)` chỉ đếm những dòng có email **khác NULL**.

Vì thế, nếu muốn đếm tất cả khách hàng, hãy dùng `COUNT(*)`. Nếu muốn đếm số dòng đã cung cấp email, dùng `COUNT(email)`.

### COUNT(DISTINCT column)

Giữ ba khách 1, 2 và 4. `COUNT(name)` đếm cả ba tên, tính cả hai lần xuất hiện của `Alex Rivers`. `COUNT(DISTINCT name)` chỉ đếm một lần cho mỗi tên khác `NULL`. Hãy dự đoán hai số đếm, rồi xác định ba khách này có bao nhiêu email khác `NULL` và khác nhau.

```sql runnable
SELECT COUNT(name) AS names_present,
       COUNT(DISTINCT name) AS distinct_names,
       COUNT(DISTINCT email) AS distinct_emails
FROM customers
WHERE customer_id IN (1, 2, 4);
```

| names_present | distinct_names | distinct_emails |
| ---: | ---: | ---: |
| 3 | 2 | 1 |

Ba dòng tên cho hai giá trị khác nhau là `Alex Rivers` và `Customer 4`. Khách 1 và 2 có email `NULL`, còn khách 4 có giá trị duy nhất, nên `COUNT(DISTINCT email)` bằng 1. Chạy `SELECT DISTINCT email` trên đúng ba khách này và đếm các dòng hiện ra:

```sql runnable
SELECT DISTINCT email
FROM customers
WHERE customer_id IN (1, 2, 4)
ORDER BY email NULLS LAST;
```

| email |
| --- |
| customer4@example.test |
| NULL |

`SELECT DISTINCT` gộp hai email `NULL` thành một dòng. `COUNT(DISTINCT email)` chỉ đếm giá trị có mặt, nên kết quả là 1 dù danh sách giá trị phân biệt có hai dòng.

## SUM — Tính tổng

Hãy xem giá của sáu sản phẩm đầu tiên:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |
| 5 | 10.00 |
| 6 | 20.00 |

Muốn tính tổng các giá trong bảng này:

```sql runnable
SELECT SUM(unit_price) AS total_listed_price
FROM products
WHERE product_id BETWEEN 1 AND 6;
```

Kết quả:

| total_listed_price |
| ---: |
| 225.00 |

Vì `75 + 30 + 40 + 50 + 10 + 20 = 225`.

**Chú ý:** đây là tổng giá niêm yết của sáu sản phẩm, **không phải doanh thu bán hàng**. Muốn tính doanh thu, chúng ta cần biết sản phẩm nào đã được bán, số lượng và giá trị của các giao dịch.

## AVG — Tính trung bình

Vẫn với sáu sản phẩm trên, giá trung bình được tính bằng tổng chia cho số sản phẩm:

```sql runnable
SELECT ROUND(AVG(unit_price), 2) AS average_price
FROM products
WHERE product_id BETWEEN 1 AND 6;
```

Kết quả:

| average_price |
| ---: |
| 37.50 |

Vì `225 / 6 = 37.50`.

Cả sáu giá đều tham gia vì cột `products.unit_price` yêu cầu có giá trị. Ví dụ về điểm số bên dưới sẽ cho thấy `AVG` xử lý thế nào khi có giá trị thiếu.

## MIN và MAX — Giá trị nhỏ nhất, lớn nhất

Muốn biết mức giá thấp nhất và cao nhất của sáu sản phẩm:

```sql runnable
SELECT MIN(unit_price) AS lowest_price,
       MAX(unit_price) AS highest_price
FROM products
WHERE product_id BETWEEN 1 AND 6;
```

Kết quả:

| lowest_price | highest_price |
| ---: | ---: |
| 10.00 | 75.00 |

`MIN` lấy giá trị nhỏ nhất, `MAX` lấy giá trị lớn nhất. Nhưng `MIN(unit_price)` chỉ trả về **giá**, không tự trả về mã sản phẩm có giá đó.

Để lấy **một dòng sản phẩm** có giá thấp nhất trong cùng sáu sản phẩm, sắp theo giá tăng dần rồi lấy dòng đầu.

```sql runnable
SELECT product_id, unit_price
FROM products
WHERE product_id BETWEEN 1 AND 6
ORDER BY unit_price ASC, product_id ASC
LIMIT 1;
```

| product_id | unit_price |
| ---: | ---: |
| 5 | 10.00 |

Nếu nhiều sản phẩm đồng giá thấp nhất, `product_id ASC` đưa sản phẩm có mã nhỏ nhất lên đầu. `LIMIT 1` giữ lại đúng dòng đó.

## WHERE thay đổi những dòng được đem đi tính

Nếu chỉ muốn tính giá trung bình của các sản phẩm có giá từ 40 trở lên:

```sql runnable
SELECT COUNT(*) AS product_count,
       ROUND(AVG(unit_price), 2) AS average_price
FROM products
WHERE product_id BETWEEN 1 AND 6
  AND unit_price >= 40;
```

Trong sáu sản phẩm đầu, chỉ còn ba mức giá `75`, `40` và `50`.

| product_count | average_price |
| ---: | ---: |
| 3 | 55.00 |

`WHERE` chọn các dòng phù hợp **trước khi** PostgreSQL tính `COUNT` và `AVG`. Vì vậy, đổi điều kiện WHERE sẽ làm thay đổi kết quả tổng hợp.

## Giá trị nào tham gia phép tính tổng và trung bình?

Báo cáo điểm có ba bản ghi, với các điểm 10, 20 và `NULL`. Bản ghi thứ ba chưa được chấm. `SUM`, `AVG`, `MIN` và `MAX` bỏ qua ô điểm thiếu. Hai điểm đã biết cho tổng 30, trung bình `30 / 2 = 15`, nhỏ nhất 10 và lớn nhất 20.

Nếu quy tắc báo cáo yêu cầu tính điểm chưa chấm là 0 thì sao? `COALESCE(score, 0)` thay ô thiếu bằng 0 trước khi `AVG` đọc giá trị đó. Hãy đối chiếu hai phép tính trung bình trên cùng ba bản ghi.

```sql runnable
SELECT SUM(score) AS total_score,
       AVG(score) AS average_score,
       MIN(score) AS lowest_score,
       MAX(score) AS highest_score,
       AVG(COALESCE(score, 0)) AS average_with_zero
FROM (VALUES (10), (20), (NULL)) AS sample(score);
```

| total_score | average_score | lowest_score | highest_score | average_with_zero |
| ---: | ---: | ---: | ---: | ---: |
| 30 | 15 | 10 | 20 | 10 |

Tổng điểm vẫn là 30, còn mẫu số tăng từ hai thành ba. Kết quả là `30 / 3 = 10`. Hãy thay giá trị trước `AVG` khi quy tắc báo cáo quy định tính điểm thiếu là 0.

### So sánh tập rỗng, giá trị thiếu và điểm 0 đã ghi

Dùng hai bản ghi thử, một dòng `NULL` và một dòng 0, để tạo ba đầu vào. `WHERE FALSE` loại cả hai dòng. Chạy truy vấn rồi chỉ thay dòng cuối bằng `WHERE x IS NULL;` để giữ giá trị thiếu và `WHERE x = 0;` để giữ điểm 0. Trường hợp nào có `row_count` lớn hơn 0 và `value_count` bằng 0?

```sql runnable
SELECT COUNT(*) AS row_count,
       COUNT(x) AS value_count,
       SUM(x) AS total,
       AVG(x) AS average
FROM (VALUES (NULL), (0)) AS sample(x)
WHERE FALSE;
```

| Điều kiện lọc | Đầu vào | row_count | value_count | total | average |
| --- | --- | ---: | ---: | ---: | ---: |
| `WHERE FALSE` | `[]` | 0 | 0 | NULL | NULL |
| `WHERE x IS NULL` | `[NULL]` | 1 | 0 | NULL | NULL |
| `WHERE x = 0` | `[0]` | 1 | 1 | 0 | 0 |

Mỗi lần chạy truy vấn tổng hợp này, dù không có `GROUP BY`, đều cho một dòng kết quả. Với `WHERE x IS NULL`, có một bản ghi để đếm dòng và không có giá trị đã biết để tính tổng hay trung bình. Với `WHERE x = 0`, điểm 0 đã ghi được tính là một giá trị và tham gia cả hai phép tính.

Nếu quy tắc báo cáo yêu cầu hiển thị tổng bị thiếu thành 0, hãy dùng `COALESCE(SUM(x), 0)`. Đây là quy tắc hiển thị áp dụng sau phép tính tổng và khiến hai tổng đầu trông giống tổng của trường hợp thứ ba.

## Đếm theo từng khách hàng thì sao?

Câu SQL `SELECT COUNT(*) FROM orders;` cho bạn tổng số đơn hàng. Nhưng nếu muốn biết **mỗi khách hàng có bao nhiêu đơn**, một con số tổng là chưa đủ.

Chúng ta cần chia đơn hàng thành các nhóm theo `customer_id`, rồi đếm từng nhóm. Đó là nội dung của bài học tiếp theo.

Ba đơn có mã khách lần lượt là 1, 1 và 2. `COUNT(*)` trên cả bảng trả 3. Với `GROUP BY` `customer_id`, mã 1 nhận 2, mã 2 nhận 1. Hãy xác định mình cần một dòng của toàn cửa hàng hay một dòng cho mỗi khách trước khi thêm `GROUP BY`.

## Kết luận

`COUNT` dùng để đếm, `SUM` tính tổng, `AVG` tính trung bình, `MIN` và `MAX` tìm giá trị nhỏ nhất, lớn nhất. Trước khi đọc một kết quả tổng hợp, hãy xác định rõ **đang đếm hoặc tính trên những dòng nào** và **kết quả có ý nghĩa gì**.

Bài 11 sẽ hướng dẫn tổng hợp dữ liệu **riêng cho từng nhóm** bằng `GROUP BY`.
