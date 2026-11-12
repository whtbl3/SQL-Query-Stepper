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

Trong Bài 09, bạn dùng `LOWER` hoặc `ROUND` để xử lý một giá trị của từng dòng. Nhưng một người quản lý còn cần những con số tổng quát hơn: **có bao nhiêu khách hàng? Giá sản phẩm trung bình là bao nhiêu? Mức giá cao nhất là bao nhiêu?**

Những câu hỏi này cần tính toán từ nhiều dòng dữ liệu. SQL có các **hàm tổng hợp (aggregate functions)** để thực hiện công việc đó.

## 1. COUNT(*) — Đếm số dòng

Để đếm số khách hàng trong bảng `customers`:

```sql runnable
SELECT COUNT(*) AS total_customers
FROM customers;
```

`COUNT(*)` đếm số dòng trong bảng. `AS total_customers` đặt tên cho cột kết quả.

Điều khác biệt so với `SELECT customer_id, name` là chúng ta không còn xem từng khách hàng; kết quả chỉ có một dòng chứa tổng số khách hàng.

Nếu muốn đếm sản phẩm thay vì khách hàng, chỉ cần đổi bảng:

```sql runnable
SELECT COUNT(*) AS total_products
FROM products;
```

## 2. COUNT(column) — Chỉ đếm giá trị không NULL

Hai câu SQL `COUNT(*)` và `COUNT(email)` không giống nhau. Hãy nhìn ba khách hàng:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Trong ba dòng này có ba khách hàng, nhưng chỉ một người có giá trị email.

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

Bạn đã học `DISTINCT` ở Bài 07. Có thể kết hợp nó với `COUNT` để đếm những giá trị không trùng:

```sql runnable
SELECT COUNT(DISTINCT name) AS distinct_names
FROM customers
WHERE customer_id IN (1, 2, 4);
```

Kết quả là `2`, vì ba khách hàng này có hai tên khác nhau: `Alex Rivers` và `Customer 4`.

Đây là số lượng **tên khác nhau**, không phải số khách hàng. Hai khách hàng vẫn có thể trùng tên.

## 3. SUM — Tính tổng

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

## 4. AVG — Tính trung bình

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

`AVG` bỏ qua các giá trị NULL khi tính trung bình. Nó không tự thay NULL bằng số 0. Trong Chalkline Store, `products.unit_price` được yêu cầu có giá trị nên chúng ta không gặp NULL ở cột này; quy tắc bỏ qua NULL vẫn rất quan trọng khi học những bảng khác.

## 5. MIN và MAX — Giá trị nhỏ nhất, lớn nhất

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

Nếu muốn xem **một sản phẩm** rẻ nhất kèm mã sản phẩm, bạn có thể dùng:

```sql runnable
SELECT product_id, unit_price
FROM products
ORDER BY unit_price ASC, product_id ASC
LIMIT 1;
```

Truy vấn này chọn một dòng. Nếu nhiều sản phẩm đồng giá thấp nhất, chỉ một sản phẩm sẽ xuất hiện do `LIMIT 1`.

## 6. WHERE thay đổi những dòng được đem đi tính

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

## 7. Nếu không có dòng nào để tính?

Chalkline Store không cho phép giá sản phẩm âm. Hãy thử:

```sql runnable
SELECT COUNT(*) AS product_count,
       SUM(unit_price) AS total_listed_price
FROM products
WHERE unit_price < 0;
```

Kết quả:

| product_count | total_listed_price |
| ---: | --- |
| 0 | NULL |

`COUNT(*)` trả về `0` vì không có dòng nào thỏa điều kiện. `SUM` trả về NULL vì không có giá trị nào để tính tổng. Tương tự, `AVG`, `MIN` và `MAX` trả về NULL nếu không có giá trị không NULL để xử lý.

Nếu một báo cáo thực sự muốn hiển thị số 0 thay cho tổng NULL, chúng ta có thể viết `COALESCE(SUM(unit_price), 0)`. Hãy chỉ dùng cách này khi số 0 diễn đạt đúng điều muốn báo cáo.

## 8. Đếm theo từng khách hàng thì sao?

Câu SQL `SELECT COUNT(*) FROM orders;` cho bạn tổng số đơn hàng. Nhưng nếu muốn biết **mỗi khách hàng có bao nhiêu đơn**, một con số tổng là chưa đủ.

Chúng ta cần chia đơn hàng thành các nhóm theo `customer_id`, rồi đếm từng nhóm. Đó là nội dung của bài học tiếp theo.

## Kết luận

`COUNT` dùng để đếm, `SUM` tính tổng, `AVG` tính trung bình, `MIN` và `MAX` tìm giá trị nhỏ nhất, lớn nhất. Trước khi đọc một kết quả tổng hợp, hãy xác định rõ **đang đếm hoặc tính trên những dòng nào** và **kết quả có ý nghĩa gì**.

Bài 11 sẽ hướng dẫn tổng hợp dữ liệu **riêng cho từng nhóm** bằng `GROUP BY`.

## Nguồn tham khảo
- Alan Beaulieu, *Learning SQL*, 3rd ed., O’Reilly, 2020, chương về nhóm và tổng hợp dữ liệu.
- Allen G. Taylor, *SQL For Dummies*, 9th ed., Wiley, 2019 — các phần về aggregate functions.
- [PostgreSQL 16 — Aggregate Functions](https://www.postgresql.org/docs/16/functions-aggregate.html).
- [PostgreSQL 16 — SELECT](https://www.postgresql.org/docs/16/sql-select.html).
