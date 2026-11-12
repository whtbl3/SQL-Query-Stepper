---
schema_version: 1
id: sql-basic-ngay-gio
title: Xử lý ngày và thời gian trong SQL
description: 'Bài 14: Lấy năm tháng, tính khoảng thời gian và lọc đơn hàng theo ngày.'
order: 3
estimated_minutes: 35
time_breakdown:
  reading: 22
  practice: 9
  quiz: 4
dataset_id: sales_orders_v1
tables_used: [orders]
columns_used:
  orders: [order_id, ordered_at, status, shipped_at, delivered_at]
replaces_legacy_id: basic-27
supersedes_pilot_ids: []
prerequisites: [sql-basic-ham-so]
status: published
---

# Bài 14. Xử lý ngày và thời gian trong SQL

Một đơn hàng không chỉ có sản phẩm và số tiền. Nó còn có **thời điểm được tạo**, **thời điểm gửi hàng** và có thể cả **thời điểm giao hàng**. Nếu biết cách làm việc với ngày giờ, chúng ta có thể xem đơn theo tháng hoặc tính thời gian xử lý đơn.

Ở Bài 03, bạn đã làm quen với `DATE`, `TIMESTAMP` và `TIMESTAMPTZ`. Bây giờ, hãy sử dụng dữ liệu đó trong SQL.

## 1. Đọc dữ liệu thời gian của đơn hàng

Bảng `orders` chứa các cột:

| Cột | Ý nghĩa |
|---|---|
| `order_id` | Mã đơn hàng |
| `ordered_at` | Thời điểm tạo đơn |
| `shipped_at` | Thời điểm gửi hàng |
| `delivered_at` | Thời điểm giao hàng |

Một số đơn hàng tại Chalkline Store:

| order_id | ordered_at | status |
|---|---|---|
| 1 | 2024-01-15 10:00:00+00 | completed |
| 3 | 2024-02-29 10:00:00+00 | completed |
| 4 | 2024-03-31 10:00:00+00 | shipped |
| 5 | 2024-04-01 10:00:00+00 | placed |

`+00` thể hiện múi giờ UTC. Trong bài học này, chúng ta đọc và so sánh thời gian theo UTC. Ngày 29/02/2024 hợp lệ vì 2024 là năm nhuận.

## 2. EXTRACT — Lấy năm, tháng, ngày, giờ

Nếu muốn biết đơn hàng được tạo **trong tháng nào**, hãy sử dụng `EXTRACT`:

```sql runnable
SELECT
    order_id,
    ordered_at,
    EXTRACT(MONTH FROM ordered_at) AS order_month
FROM orders
WHERE order_id IN (1, 3, 4, 5)
ORDER BY order_id;
```

| order_id | ordered_at | order_month |
|---|---|---:|
| 1 | 2024-01-15 10:00:00+00 | 1 |
| 3 | 2024-02-29 10:00:00+00 | 2 |
| 4 | 2024-03-31 10:00:00+00 | 3 |
| 5 | 2024-04-01 10:00:00+00 | 4 |

`EXTRACT(MONTH FROM ordered_at)` lấy **số tháng** từ cột thời điểm. Bạn có thể thay `MONTH` bằng những thành phần khác:

| Biểu thức | Kết quả |
|---|---|
| `EXTRACT(YEAR FROM ordered_at)` | Năm |
| `EXTRACT(MONTH FROM ordered_at)` | Tháng |
| `EXTRACT(DAY FROM ordered_at)` | Ngày trong tháng |
| `EXTRACT(HOUR FROM ordered_at)` | Giờ |

Ví dụ, để xem cả năm và tháng:

```sql runnable
SELECT
    order_id,
    EXTRACT(YEAR FROM ordered_at) AS order_year,
    EXTRACT(MONTH FROM ordered_at) AS order_month
FROM orders
WHERE order_id IN (1, 3, 4, 5)
ORDER BY order_id;
```

| order_id | order_year | order_month |
|---|---:|---:|
| 1 | 2024 | 1 |
| 3 | 2024 | 2 |
| 4 | 2024 | 3 |
| 5 | 2024 | 4 |

## 3. DATE_TRUNC — Đưa thời điểm về đầu tháng

Muốn gom các đơn theo tháng, chúng ta có thể đưa mọi thời điểm trong tháng về **cùng một mốc đầu tháng** bằng `DATE_TRUNC`.

```sql runnable
SELECT
    order_id,
    ordered_at,
    DATE_TRUNC('month', ordered_at) AS month_start
FROM orders
WHERE order_id IN (1, 3, 4, 5)
ORDER BY order_id;
```

| order_id | ordered_at | month_start |
|---|---|---|
| 1 | 2024-01-15 10:00:00+00 | 2024-01-01 00:00:00+00 |
| 3 | 2024-02-29 10:00:00+00 | 2024-02-01 00:00:00+00 |
| 4 | 2024-03-31 10:00:00+00 | 2024-03-01 00:00:00+00 |
| 5 | 2024-04-01 10:00:00+00 | 2024-04-01 00:00:00+00 |

`DATE_TRUNC('month', ordered_at)` đưa thời điểm về đầu tháng tương ứng. Tương tự, `'day'` đưa về đầu ngày và `'year'` đưa về đầu năm.

Kết hợp với `GROUP BY`, bạn có thể **đếm số đơn theo tháng**:

```sql runnable
SELECT
    DATE_TRUNC('month', ordered_at) AS order_month,
    COUNT(*) AS order_count
FROM orders
GROUP BY DATE_TRUNC('month', ordered_at)
ORDER BY order_month;
```

Mỗi dòng trong kết quả là một tháng có đơn hàng. `COUNT(*)` đếm số đơn được tạo trong tháng đó.

> Chú ý: `EXTRACT(MONTH FROM ordered_at)` chỉ trả về số tháng từ 1 đến 12. Nếu nhóm **chỉ theo số tháng**, tháng 1 của các năm khác nhau có thể bị gộp vào cùng một nhóm. `DATE_TRUNC('month', ordered_at)` giữ cả mốc năm và tháng.

Với cột `TIMESTAMPTZ`, kết quả `DATE_TRUNC` phụ thuộc múi giờ phiên làm việc. Chalkline Store dùng UTC trong tài liệu báo cáo này. Khi cần xác định mốc UTC tường minh, PostgreSQL 16 cũng hỗ trợ dạng `DATE_TRUNC('month', ordered_at, 'UTC')`.

## 4. INTERVAL — Cộng và trừ khoảng thời gian

Giả sử bạn muốn xem thời điểm **một ngày sau** khi tạo đơn:

```sql runnable
SELECT
    order_id,
    ordered_at,
    ordered_at + INTERVAL '1 day' AS next_day
FROM orders
WHERE order_id IN (3, 4)
ORDER BY order_id;
```

| order_id | ordered_at | next_day |
|---|---|---|
| 3 | 2024-02-29 10:00:00+00 | 2024-03-01 10:00:00+00 |
| 4 | 2024-03-31 10:00:00+00 | 2024-04-01 10:00:00+00 |

`INTERVAL '1 day'` biểu diễn khoảng thời gian một ngày. PostgreSQL xử lý được ngày cuối tháng và năm nhuận. Bạn có thể dùng `INTERVAL '7 days'`, `INTERVAL '2 hours'` hoặc `INTERVAL '1 month'` tùy yêu cầu.

Muốn lùi lại một ngày, thay phép cộng bằng phép trừ:

```sql
ordered_at - INTERVAL '1 day'
```

## 5. Lọc đơn hàng trong một khoảng thời gian

Muốn lấy các đơn hàng **từ đầu tháng 2 đến hết tháng 3 năm 2024**, hãy viết:

```sql runnable
SELECT
    order_id,
    ordered_at
FROM orders
WHERE ordered_at >= '2024-02-01 00:00:00+00'
  AND ordered_at < '2024-04-01 00:00:00+00'
ORDER BY ordered_at, order_id;
```

Điều kiện đầu lấy những đơn từ đầu ngày 01/02. Điều kiện sau loại các đơn bắt đầu từ 01/04. Nhờ vậy, **toàn bộ tháng 2 và tháng 3** được tính vào khoảng lọc.

Nhìn vào những đơn hàng đã gặp:

| order_id | ordered_at | Có được chọn? |
|---|---|---|
| 1 | 2024-01-15 10:00:00+00 | Không |
| 3 | 2024-02-29 10:00:00+00 | Có |
| 4 | 2024-03-31 10:00:00+00 | Có |
| 5 | 2024-04-01 10:00:00+00 | Không |

Khi lọc `TIMESTAMPTZ`, cặp điều kiện `>=` cho mốc bắt đầu và `<` cho mốc kết thúc tiếp theo giúp tránh bỏ sót các thời điểm cuối ngày.

## 6. Trừ hai thời điểm để tính thời gian xử lý

Đơn hàng có `ordered_at` là thời điểm được tạo và `shipped_at` là thời điểm được gửi:

| order_id | ordered_at | shipped_at |
|---|---|---|
| 1 | 2024-01-15 10:00:00+00 | 2024-01-16 10:00:00+00 |
| 3 | 2024-02-29 10:00:00+00 | 2024-03-01 10:00:00+00 |
| 5 | 2024-04-01 10:00:00+00 | NULL |

Muốn tính khoảng thời gian từ khi đặt đến khi gửi hàng:

```sql runnable
SELECT
    order_id,
    shipped_at - ordered_at AS time_to_ship
FROM orders
WHERE order_id IN (1, 3, 5)
ORDER BY order_id;
```

| order_id | time_to_ship |
|---|---|
| 1 | 1 day |
| 3 | 1 day |
| 5 | NULL |

Đơn số 5 chưa được ghi nhận thời điểm gửi, nên không có đủ dữ liệu để tính khoảng chênh lệch: kết quả là NULL.

`shipped_at - ordered_at` là **thời gian chờ gửi hàng**. Nếu muốn tính thời gian vận chuyển, phải dùng `delivered_at - shipped_at` khi cả hai thời điểm đều có giá trị.

## Kết luận

- `EXTRACT` lấy một thành phần như năm, tháng hoặc ngày từ thời điểm.
- `DATE_TRUNC` đưa thời điểm về đầu một khoảng, hữu ích khi nhóm dữ liệu theo tháng.
- `INTERVAL` giúp cộng hoặc trừ khoảng thời gian; phép trừ hai thời điểm cho biết độ chênh lệch giữa chúng.
- Khi lọc thời gian, hãy chú ý múi giờ và ranh giới của khoảng lọc.

## Nguồn tham khảo

- *Learning SQL*, Alan Beaulieu, 3rd Edition — dữ liệu ngày và thời gian.
- *SQL For Dummies*, Allen G. Taylor, 9th Edition — truy vấn thời gian.
- [PostgreSQL 16 — Date/Time Functions and Operators](https://www.postgresql.org/docs/16/functions-datetime.html).
- [PostgreSQL 16 — Date/Time Types](https://www.postgresql.org/docs/16/datatype-datetime.html).
