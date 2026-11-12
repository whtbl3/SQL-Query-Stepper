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
replaces_legacy_id: basic-09
supersedes_pilot_ids: []
prerequisites:
- sql-basic-distinct
status: published
---

# IN, BETWEEN và LIKE — Tìm kiếm linh hoạt hơn

Ở Bài 05, chúng ta dùng `WHERE` để lọc theo điều kiện. Nhưng đôi khi câu hỏi không phải “giá có lớn hơn 40 không?” mà là “mã khách hàng có thuộc danh sách này không?”, “giá có nằm trong khoảng này không?” hoặc “tên có bắt đầu bằng Alex không?”.

Ba công cụ `IN`, `BETWEEN` và `LIKE` giúp viết những điều kiện đó một cách ngắn gọn, dễ đọc.

## 1. IN — Tìm trong một danh sách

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

`NOT IN` chọn những mã không nằm trong danh sách. Khi dùng nó, nên bảo đảm danh sách không chứa NULL; NULL có thể khiến phép so sánh cho kết quả không xác định. Nếu muốn kiểm tra dữ liệu bị thiếu, hãy dùng `IS NULL` hoặc `IS NOT NULL` như Bài 05.

## 2. BETWEEN — Tìm trong một khoảng

Giả sử người quản lý muốn xem sản phẩm có giá từ 20 đến 50, **bao gồm cả 20 và 50**.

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

Nếu yêu cầu là “từ 20 đến *dưới* 50”, bạn nên viết `unit_price >= 20 AND unit_price < 50`, vì lúc này giá 50 phải bị loại.

`NOT BETWEEN 20 AND 50` chọn các giá nằm ngoài khoảng đó, đối với giá trị số xác định.

Khi làm việc với ngày giờ, cần cẩn thận hơn: một mốc 00:00 đầu ngày không đại diện cho tất cả các thời điểm trong ngày. Chúng ta sẽ tìm hiểu kỹ việc lọc dữ liệu thời gian ở những bài sau.

## 3. LIKE — Tìm theo một phần văn bản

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

Trong `LIKE`, dấu `%` đại diện cho **không hoặc nhiều ký tự**. Vì vậy `'Alex%'` tìm tên bắt đầu bằng `Alex`, dù phần phía sau dài bao nhiêu.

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

Trong những khách hàng ở đầu bài, `customer4@example.test` phù hợp, còn email NULL không khớp mẫu. `LIKE` giúp tìm chuỗi theo mẫu, nhưng bản thân nó không kiểm tra một địa chỉ email có hợp lệ hay không.

## 4. ILIKE — Không phân biệt chữ hoa và chữ thường

Trong PostgreSQL, `LIKE` thông thường có phân biệt chữ hoa và chữ thường. Mẫu `'alex%'` không khớp với tên `Alex Rivers` theo cách so khớp thông thường.

Nếu muốn tìm mà không cần quan tâm viết hoa hay viết thường, dùng `ILIKE`:

```sql runnable
SELECT customer_id, name
FROM customers
WHERE name ILIKE 'alex%'
ORDER BY customer_id;
```

Lúc này, `Alex Rivers` vẫn được tìm thấy. Tuy nhiên, `ILIKE` **không tự xóa khoảng trắng ở đầu hoặc cuối tên**. Để xử lý khoảng trắng, bạn sẽ học hàm `TRIM` ở Bài 09.

`ILIKE` là phần mở rộng có trong PostgreSQL; các hệ quản trị SQL khác có thể có cách tìm kiếm không phân biệt hoa thường riêng.

## 5. Kết hợp các điều kiện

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

## Kết luận

Dùng `IN` để tìm trong danh sách giá trị, `BETWEEN` để lọc khoảng gồm cả hai đầu, `LIKE` để so khớp mẫu ký tự và `ILIKE` để tìm không phân biệt hoa thường trong PostgreSQL. Chọn đúng công cụ sẽ giúp câu SQL dễ đọc và ít nhầm điều kiện hơn.

Ở Bài 09, chúng ta sẽ học cách **xử lý và biến đổi giá trị ngay trong SELECT** bằng các hàm SQL.

## Nguồn tham khảo
- Alan Beaulieu, *Learning SQL*, 3rd ed., O’Reilly, 2020, Chương 4 (*Filtering*).
- Allen G. Taylor, *SQL For Dummies*, 9th ed., Wiley, 2019 — các phần về điều kiện tìm kiếm.
- [PostgreSQL 16 — Pattern Matching](https://www.postgresql.org/docs/16/functions-matching.html).
- [PostgreSQL 16 — Comparison Functions](https://www.postgresql.org/docs/16/functions-comparison.html).
