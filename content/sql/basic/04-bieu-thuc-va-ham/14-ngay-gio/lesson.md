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

Quản lý cần đếm số đơn theo tháng và đo thời gian chờ gửi hàng. Mỗi dòng trong `orders` đại diện cho một đơn có nhiều mốc thời gian. Báo cáo đếm trả một dòng mỗi tháng, còn báo cáo thời gian chờ giữ một dòng mỗi đơn. Dùng lại kiến thức về kiểu ngày giờ ở Bài 03 và `GROUP BY` ở Bài 11 để chọn mốc, nhóm tháng và tính khoảng thời gian.

## Đọc dữ liệu thời gian của đơn hàng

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

`+00` là độ lệch 0 giờ so với UTC. Trình chạy SQL của Chalkline đặt `TimeZone` của phiên là UTC. Với cột `TIMESTAMPTZ` như `ordered_at`, PostgreSQL mặc định dùng múi giờ phiên khi lấy các phần lịch bằng `EXTRACT` và khi xác định đầu kỳ bằng `DATE_TRUNC` hai đối số. Các bảng kết quả dưới đây hiển thị thời điểm theo UTC. Ngày 29/02/2024 hợp lệ vì 2024 là năm nhuận.

## EXTRACT — Lấy năm, tháng, ngày, giờ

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

## DATE_TRUNC — Đưa thời điểm về đầu tháng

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

Để thấy hai cách lấy tháng ảnh hưởng đến báo cáo thế nào, hãy dùng ba đơn 1, 2 và 17 trong Chalkline Store. Hai đơn đầu thuộc tháng 1 năm 2024. Đơn 17 cũng thuộc tháng 1 nhưng ở năm 2025. Trước khi nhóm, hãy so sánh các giá trị mà hai phép tính tạo ra cho từng dòng.

| order_id | ordered_at (UTC) | EXTRACT(MONTH FROM ordered_at) | DATE_TRUNC('month', ordered_at) |
|---:|---|---:|---|
| 1 | 2024-01-15 10:00:00+00 | 1 | 2024-01-01 00:00:00+00 |
| 2 | 2024-01-15 10:00:00+00 | 1 | 2024-01-01 00:00:00+00 |
| 17 | 2025-01-31 23:59:00+00 | 1 | 2025-01-01 00:00:00+00 |

Dùng số tháng làm khóa nhóm thì cả ba dòng có cùng khóa `1`. `COUNT(*)` đếm ba đơn trong nhóm đó.

```sql runnable
SELECT
    EXTRACT(MONTH FROM ordered_at) AS month_number,
    COUNT(*) AS order_count
FROM orders
WHERE order_id IN (1, 2, 17)
GROUP BY EXTRACT(MONTH FROM ordered_at)
ORDER BY month_number;
```

| month_number | order_count |
|---:|---:|
| 1 | 3 |

Dùng mốc đầu tháng làm khóa nhóm thì đơn 1 và 2 có cùng mốc, còn đơn 17 có mốc riêng. Hãy đếm số đơn trong từng nhóm trước khi đối chiếu kết quả.

```sql runnable
SELECT
    DATE_TRUNC('month', ordered_at) AS month_start,
    COUNT(*) AS order_count
FROM orders
WHERE order_id IN (1, 2, 17)
GROUP BY DATE_TRUNC('month', ordered_at)
ORDER BY month_start;
```

| month_start | order_count |
|---|---:|
| 2024-01-01 00:00:00+00 | 2 |
| 2025-01-01 00:00:00+00 | 1 |

Khi cần một dòng cho mỗi tháng của từng năm, hãy nhóm theo mốc đầu tháng. Bỏ `WHERE` để đếm trên cả bảng. Nếu báo cáo luôn dùng tháng UTC dù múi giờ phiên khác UTC, hãy chỉ rõ múi giờ bằng `DATE_TRUNC('month', ordered_at, 'UTC')`.

## INTERVAL — Cộng và trừ khoảng thời gian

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

`INTERVAL` là kiểu biểu diễn một khoảng thời gian. Với `INTERVAL '1 day'`, đơn 3 đi từ 10:00 ngày 29/02 sang 10:00 ngày 01/03, vì PostgreSQL tiến một ngày lịch qua ngày nhuận. Bạn cũng có thể dùng `INTERVAL '7 days'`, `INTERVAL '2 hours'` hoặc `INTERVAL '1 month'` tùy yêu cầu.

Nếu múi giờ phiên có đổi giờ mùa hè, một ngày lịch có thể dài hơn hoặc ngắn hơn 24 giờ. Trong phiên `America/New_York`, cộng `INTERVAL '1 day'` vào 12:00 ngày 09/03/2024 cho 12:00 ngày 10/03. Đồng hồ đã nhảy tới trước một giờ, nên cộng `INTERVAL '24 hours'` cho 13:00 ngày 10/03.

Muốn lùi lại một ngày, thay phép cộng bằng phép trừ:

```sql
ordered_at - INTERVAL '1 day'
```

## Lọc đơn hàng trong một khoảng thời gian

Đặt hai mốc trên cùng trục giờ UTC. Trước khi viết điều kiện, hãy quyết định từng điểm đúng ngay biên có được giữ hay không.

![Khoảng bắt đầu ngày 1/2 lấy cả thời điểm ngay tại mốc. Khoảng dừng trước ngày 1/4, không lấy thời điểm ngay tại mốc đó.](/images/lessons/sql-date-boundaries.svg)

Điểm trái được tô kín vì `>=` lấy đúng 00:00 ngày 1/2. Điểm phải để rỗng vì `<` loại đúng 00:00 ngày 1/4. Khoảng vẫn giữ toàn bộ phần còn lại của tháng 3, kể cả đơn lúc 23:59:59.999.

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

Cặp `>=` và `<` tạo **khoảng nửa mở**, lấy mốc đầu và dừng ngay trước mốc cuối. Hậu tố `+00` chỉ rõ độ lệch UTC của hai mốc. Nếu viết một giá trị `TIMESTAMPTZ` thiếu độ lệch hoặc tên múi giờ, PostgreSQL diễn giải ngày giờ đó theo múi giờ phiên.

## Trừ hai thời điểm để tính thời gian xử lý

Đơn hàng có `ordered_at` là thời điểm được tạo và `shipped_at` là thời điểm được gửi:

| order_id | ordered_at | shipped_at |
|---|---|---|
| 1 | 2024-01-15 10:00:00+00 | 2024-01-16 10:00:00+00 |
| 3 | 2024-02-29 10:00:00+00 | 2024-03-01 10:00:00+00 |
| 5 | 2024-04-01 10:00:00+00 | NULL |

Trừ thời điểm tạo đơn khỏi thời điểm gửi hàng. Phép trừ hai thời điểm trả về một `interval`.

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

## TIMESTAMPTZ và ngày báo cáo

### Một đơn ở cuối tháng UTC có thể thuộc tháng sau ở cửa hàng

Xét hai đơn giả định trong bảng mẫu `arrivals`. Đơn 101 được ghi lúc 17:00 UTC ngày 28 tháng 2. Tại Việt Nam, đó là đúng 00:00 ngày 1 tháng 3. Đơn 102 đến sớm hơn một giây, lúc 16:59:59 UTC, nên vẫn là ngày cuối tháng 2 tại cửa hàng. Cùng một thời điểm có thể mang nhãn ngày khác nhau. Trước khi lọc tháng, cần chốt người đọc báo cáo đang dùng múi giờ nào.

```sql runnable
WITH arrivals(order_id, ordered_at) AS (
    VALUES (101, TIMESTAMPTZ '2026-02-28 17:00:00+00'),
           (102, TIMESTAMPTZ '2026-02-28 16:59:59+00')
)
SELECT order_id,
       (ordered_at AT TIME ZONE 'UTC')::date AS utc_day,
       (ordered_at AT TIME ZONE 'Asia/Ho_Chi_Minh')::date AS store_day
FROM arrivals
ORDER BY order_id;
```

| order_id | utc_day | store_day |
| ---: | --- | --- |
| 101 | 2026-02-28 | 2026-03-01 |
| 102 | 2026-02-28 | 2026-02-28 |

Với đầu vào `TIMESTAMPTZ`, `AT TIME ZONE` cho ta ngày và giờ địa phương trong múi giờ được chỉ định. Chẳng hạn, giờ của đơn 101 tại cửa hàng là `2026-03-01 00:00:00`. Sau đó `::date` bỏ phần giờ, giữ lại ngày 01/03. Bài 15 giải thích thêm cú pháp chuyển kiểu này.

Để lọc cả tháng 3 ở cửa hàng, hãy đổi hai mốc nửa đêm theo giờ cửa hàng sang UTC. Cả hai mốc đều có độ lệch `+07:00`, nên trừ 7 giờ để ra thời điểm tương ứng ở UTC.

| Cận | Giờ cửa hàng (+07:00) | Thời điểm UTC |
|---|---|---|
| Lấy từ mốc đầu (`>=`) | 2026-03-01 00:00:00 | 2026-02-28 17:00:00+00 |
| Dừng trước mốc cuối (`<`) | 2026-04-01 00:00:00 | 2026-03-31 17:00:00+00 |

Đơn 101 chạm đúng mốc đầu. Đơn 102 đến sớm hơn mốc đầu một giây. Hãy kiểm tra đơn nào còn lại sau khi áp dụng cả hai điều kiện.

```sql runnable
WITH arrivals(order_id, ordered_at) AS (
    VALUES (101, TIMESTAMPTZ '2026-02-28 17:00:00+00'),
           (102, TIMESTAMPTZ '2026-02-28 16:59:59+00')
)
SELECT order_id, ordered_at
FROM arrivals
WHERE ordered_at >= TIMESTAMPTZ '2026-02-28 17:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-03-31 17:00:00+00'
ORDER BY order_id;
```

| order_id | ordered_at |
|---:|---|
| 101 | 2026-02-28 17:00:00+00 |

## Kết luận

- `EXTRACT` lấy một thành phần như năm, tháng hoặc ngày từ thời điểm.
- `DATE_TRUNC` đưa thời điểm về đầu một khoảng, hữu ích khi nhóm dữ liệu theo tháng.
- `INTERVAL` giúp cộng hoặc trừ khoảng thời gian; phép trừ hai thời điểm cho biết độ chênh lệch giữa chúng.
- Khi lọc thời gian, hãy chú ý múi giờ và ranh giới của khoảng lọc.
