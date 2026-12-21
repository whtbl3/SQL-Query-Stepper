---
schema_version: 1
id: sql-basic-case-when
title: CASE WHEN — Tạo giá trị theo điều kiện
description: 'Bài 16: Phân loại sản phẩm, xử lý NULL và CASE nhiều nhánh.'
order: 1
estimated_minutes: 35
time_breakdown:
  reading: 20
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
  - unit_price
  orders:
  - order_id
  - status
  customers:
  - customer_id
  - email
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-basic-cast-chuyen-kieu
status: published
---

# Bài 16. CASE WHEN — Tạo giá trị theo điều kiện

Báo cáo sản phẩm cần giữ đủ các dòng và thêm nhãn theo giá. Hãy thử dự đoán nhãn của sản phẩm có giá đúng 50. Khi đã thấy một nhãn được tạo trên từng dòng, ta sẽ thêm nhãn thứ ba và thử đổi thứ tự kiểm tra.

## CASE WHEN

### Gắn nhãn cho từng sản phẩm theo giá

Năm sản phẩm đầu tiên trong Chalkline Store có giá 75, 30, 40, 50 và 10 USD. Ta muốn giá từ 50 USD trở lên thuộc nhóm `High`, các giá đã biết dưới 50 thuộc nhóm `Low`. Trong `CASE WHEN ... THEN ... END`, viết điều kiện sau `WHEN` và giá trị trả về khi điều kiện đúng sau `THEN`. `ELSE` cho giá trị dự phòng.

```sql runnable
SELECT
    product_id,
    unit_price,
    CASE
        WHEN unit_price >= 50 THEN 'High'
        ELSE 'Low'
    END AS price_group
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | unit_price | price_group |
|---:|---:|---|
| 1 | 75.00 | High |
| 2 | 30.00 | Low |
| 3 | 40.00 | Low |
| 4 | 50.00 | High |
| 5 | 10.00 | Low |

Khác với WHERE, CASE không tự loại dòng. Nó tạo **giá trị đầu ra** theo điều kiện. Cột `price_group` chỉ xuất hiện trong kết quả SELECT, không được ghi vào bảng gốc.

Theo dấu hai sản phẩm giá 50 và 40. Cả hai đều có mặt ở cột kết quả, mỗi sản phẩm nhận nhãn của nhánh vừa đi qua.

![Giá 50 đi qua nhánh TRUE đến High. Giá 40 đi qua nhánh ELSE đến Low.](/images/lessons/sql-case-routes.svg)

## Cấu trúc CASE WHEN

```sql
CASE
    WHEN condition THEN result
    ELSE other_result
END
```

PostgreSQL chọn kết quả của nhánh `WHEN` đầu tiên có điều kiện TRUE. Nếu không có nhánh nào phù hợp, nó dùng `ELSE`. Nếu không viết ELSE, kết quả là NULL. `END` đóng biểu thức CASE, `AS` đặt tên cho cột kết quả.

## Nhiều điều kiện và thứ tự WHEN

Ta muốn chia sản phẩm thành High (từ 50), Medium (từ 20 đến dưới 50) và Low (dưới 20):

```sql runnable
SELECT
    product_id,
    unit_price,
    CASE
        WHEN unit_price >= 50 THEN 'High'
        WHEN unit_price >= 20 THEN 'Medium'
        ELSE 'Low'
    END AS price_group
FROM products
WHERE product_id BETWEEN 1 AND 5
ORDER BY product_id;
```

| product_id | unit_price | price_group |
|---:|---:|---|
| 1 | 75.00 | High |
| 2 | 30.00 | Medium |
| 3 | 40.00 | Medium |
| 4 | 50.00 | High |
| 5 | 10.00 | Low |

Thử đổi chỗ hai dòng `WHEN` rồi chạy lại trên đúng năm sản phẩm. Sản phẩm 1 có giá 75 nên thỏa cả `>= 50` lẫn `>= 20`. Khi ngưỡng 50 đứng trước, nhánh đó cho `High`. Khi ngưỡng 20 đứng trước, nhánh đó cho `Medium` và PostgreSQL đã chọn xong. Sản phẩm 4 giá đúng 50 cũng thỏa cả hai ngưỡng và đổi nhãn theo cùng cách. Với hai điều kiện chồng nhau như vậy, hãy đặt điều kiện hẹp hơn trước.

## Dịch trạng thái đơn hàng thành nhãn dễ đọc

```sql runnable
SELECT
    order_id,
    status,
    CASE status
        WHEN 'completed' THEN 'Completed'
        WHEN 'shipped' THEN 'Shipping'
        WHEN 'placed' THEN 'Placed'
        ELSE 'Other'
    END AS status_label
FROM orders
WHERE order_id IN (1, 4, 5)
ORDER BY order_id;
```

| order_id | status | status_label |
|---:|---|---|
| 1 | completed | Completed |
| 4 | shipped | Shipping |
| 5 | placed | Placed |

Đây là dạng `CASE expression WHEN value`. PostgreSQL lần lượt so **bằng** biểu thức sau `CASE` với từng giá trị sau `WHEN`. Ở đơn 4, `status = 'completed'` cho `FALSE`, rồi `status = 'shipped'` cho `TRUE`, nên nhãn là `Shipping`. Một nhánh `WHEN NULL` trong dạng này sẽ so `status = NULL`, vốn cho `UNKNOWN`. Để kiểm tra trạng thái còn thiếu, dùng dạng điều kiện `CASE WHEN status IS NULL THEN ...`. Dạng điều kiện cũng dùng được cho khoảng giá hay điều kiện ghép với `AND` và `OR`.

### Mọi nhánh trả về cùng một kiểu kết quả

Mỗi dòng chọn được một nhánh, và cột kết quả cần một kiểu dữ liệu dùng chung cho tất cả các dòng. PostgreSQL tìm kiểu chung cho các giá trị sau `THEN` và `ELSE` rồi chuyển chúng về kiểu đó. Thử ví dụ sau trong PostgreSQL để thấy lỗi kiểu dữ liệu.

```sql
SELECT CASE WHEN unit_price >= 50 THEN 1 ELSE 'Low'::text END AS price_group
FROM products
WHERE product_id = 1;
```

Dù sản phẩm 1 giá 75 sẽ chọn `THEN`, PostgreSQL vẫn báo lỗi vì hai nhánh khai báo `integer` và `text` không khớp kiểu. Nếu cột này chứa nhãn, đổi `THEN 1` thành `THEN 'High'`. Nếu nó chứa cờ số, đổi `ELSE 'Low'::text` thành `ELSE 0`.

## CASE và NULL

### Một giá đã biết và một giá còn thiếu

Giữ giá 40 của sản phẩm 3 và đặt cạnh nó một giá giả định chưa biết. `VALUES` tạo hai dòng minh họa tại chỗ, `AS sample(unit_price)` đặt tên cho tập mẫu và cột giá. `NULL::numeric` biểu diễn một ô giá số còn thiếu. Hãy dự đoán cả hai dòng qua ba cách viết.

```sql runnable
SELECT unit_price,
       CASE WHEN unit_price >= 50 THEN 'High' ELSE 'Low' END AS with_else,
       CASE WHEN unit_price >= 50 THEN 'High' END AS without_else,
       CASE WHEN unit_price IS NULL THEN 'Unknown'
            WHEN unit_price >= 50 THEN 'High'
            ELSE 'Low'
       END AS with_null_check
FROM (VALUES (40.00), (NULL::numeric)) AS sample(unit_price)
ORDER BY unit_price NULLS LAST;
```

| unit_price | with_else | without_else | with_null_check |
|---:|---|---|---|
| 40.00 | Low | NULL | Low |
| NULL | Low | NULL | Unknown |

`40 >= 50` cho `FALSE`. `NULL >= 50` cho `UNKNOWN` vì thiếu giá để so sánh. `CASE` chỉ chọn nhánh `WHEN` khi điều kiện là `TRUE`, nên cả `FALSE` và `UNKNOWN` đều đi tiếp. Với `ELSE 'Low'`, cả hai giá nhận cùng một nhãn. Khi bỏ `ELSE`, PostgreSQL mặc định trả `NULL` cho cả hai ô kết quả. Thêm `IS NULL` giúp tách riêng giá chưa biết vì điều kiện đó cho `TRUE` trên dòng thứ hai. Cả hai dòng đều có mặt ở đầu ra trong cả ba cách viết.

### Kiểm tra email còn thiếu

Áp dụng cùng phép kiểm tra `IS NULL` cho ba khách có thật trong Chalkline Store.

```sql runnable
SELECT
    customer_id,
    CASE WHEN email IS NULL THEN 'Email missing'
         ELSE 'Email provided'
    END AS email_status
FROM customers
WHERE customer_id IN (1, 2, 4)
ORDER BY customer_id;
```

| customer_id | email_status |
|---:|---|
| 1 | Email missing |
| 2 | Email missing |
| 4 | Email provided |

`COALESCE(email, 'Không có')` giữ địa chỉ đã có và điền giá trị thay thế vào ô thiếu. `CASE` ở đây tạo nhãn trạng thái cho cả hai trường hợp.

## Kết hợp CASE với tổng hợp

```sql runnable
SELECT
    COUNT(*) AS total_orders,
    SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_orders
FROM orders;
```

| total_orders | completed_orders |
|---:|---:|
| 120 | 36 |

Đơn 1 có trạng thái `completed` nên đóng góp 1. Đơn 4 có trạng thái `shipped` nên đóng góp 0. `SUM` cộng các cờ 0/1 của cả 120 đơn, được 36. Thử thay riêng `SUM` bằng `COUNT` trong biểu thức `completed_orders`. Kết quả sẽ là 120 vì `COUNT` đếm mọi ô có giá trị, kể cả 0. Ở Intermediate, ta sẽ dùng nguyên tắc này để tính nhiều chỉ số theo điều kiện trong cùng báo cáo.

## Kết luận

CASE tạo giá trị dựa trên điều kiện mà không tự lọc dòng. Hãy kiểm tra thứ tự WHEN, dùng ELSE để có kết quả thay thế và nhớ `IS NULL` khi làm việc với dữ liệu thiếu.
