---
schema_version: 1
id: sql-advanced-sessions
title: "Chia chuỗi sự kiện thành phiên"
description: "Nhóm sản phẩm muốn biết một lần sử dụng kéo dài bao lâu"
order: 1
estimated_minutes: 34
time_breakdown:
  reading: 22
  practice: 10
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-value-offset-window
- sql-intermediate-aggregate-window
status: published
---

# Chia chuỗi sự kiện thành phiên

## Một người có thể mở ứng dụng nhiều lần trong ngày

Nhóm sản phẩm muốn biết một lần sử dụng kéo dài bao lâu. Nhật ký chỉ ghi từng cú nhấp, mỗi dòng có mã người dùng, mã sự kiện và thời điểm. Hai cú nhấp cách nhau 5 phút có thể cùng phiên. Ta thống nhất khoảng ngắt **từ 30 phút trở lên** sẽ mở phiên mới, xét riêng từng người dùng. Đầu ra cần một dòng cho mỗi (user_id, session_no), với giờ bắt đầu, kết thúc và số sự kiện.

Theo ba dòng của A trên hình. Cặp 09:05–09:35 nằm đúng ngưỡng nên đánh dấu 09:35 là đầu phiên. Dữ liệu bên dưới là nhật ký sự kiện giả định.

![Mỗi người có một dòng đầu tiên. Khoảng 30 phút của A vừa chạm ngưỡng, nên 09:35 mở phiên 2.](/images/lessons/sql-advanced-sessions.svg)

Ba dòng A tạo hai phiên. Phiên 1 từ 09:00 đến 09:05 và có hai sự kiện. Phiên 2 chỉ có 09:35 nên thời lượng quan sát được bằng 0. B sở hữu một phiên riêng. Trước khi xem SQL, hãy ghi 1 tại mỗi dòng mở phiên và 0 ở dòng còn lại. Với A, chuỗi 1, 0, 1 khi cộng dồn thành 1, 1, 2.

## LAG và SUM OVER

### Tìm sự kiện liền trước rồi cộng cờ mở phiên

Trong prev, viết `LAG` sao cho 09:00 của A và 09:10 của B đều có prior_at là `NULL`. Thêm event_id sau giờ để hai sự kiện cùng lúc có thứ tự ổn định. Chạy `SELECT` trên prev trước. Bước numbered mới chuyển khoảng ngắt thành cờ và cộng dồn theo thứ tự đó. Chỉ đến `SELECT` cuối mới đổi từ một dòng mỗi sự kiện sang một dòng mỗi phiên.

Trước khi gom, đọc bảng ở grain **một sự kiện**. Hai cột đầu giữ ID để tìm lại dòng gốc. Cột cờ trả lời “có mở phiên ở đây không?”, còn số phiên trả lời “dòng này thuộc phiên nào?”. Cùng một số phiên có thể xuất hiện ở nhiều người vì bộ đếm bắt đầu lại trong mỗi partition.

| user_id | event_id | event_at | prior_at | starts_session | session_no |
| --- | ---: | --- | --- | ---: | ---: |
| A | 1 | 09:00 | NULL | 1 | 1 |
| A | 2 | 09:05 | 09:00 | 0 | 1 |
| A | 3 | 09:35 | 09:05 | 1 | 2 |
| B | 4 | 09:10 | NULL | 1 | 1 |

```sql
WITH events(user_id, event_id, event_at) AS (
  VALUES ('A', 1, TIME '09:00'), ('A', 2, TIME '09:05'),
         ('A', 3, TIME '09:35'), ('B', 4, TIME '09:10')
), prev AS (
  SELECT *, LAG(event_at) OVER (
    PARTITION BY user_id ORDER BY event_at, event_id
  ) AS prior_at
  FROM events
), flagged AS (
  SELECT *, CASE WHEN prior_at IS NULL
                   OR event_at - prior_at >= INTERVAL '30 minutes'
                 THEN 1 ELSE 0 END AS starts_session
  FROM prev
), numbered AS (
  SELECT *, SUM(starts_session) OVER (
    PARTITION BY user_id ORDER BY event_at, event_id
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
  ) AS session_no
  FROM flagged
)
SELECT user_id, session_no, MIN(event_at) AS started_at,
       MAX(event_at) AS ended_at, COUNT(*) AS events
FROM numbered GROUP BY user_id, session_no ORDER BY user_id, session_no;
```

| user_id | session_no | started_at | ended_at | events |
| --- | ---: | --- | --- | ---: |
| A | 1 | 09:00 | 09:05 | 2 |
| A | 2 | 09:35 | 09:35 | 1 |
| B | 1 | 09:10 | 09:10 | 1 |

### Vì sao frame được viết tường minh bằng ROWS

Khi cửa sổ có `ORDER BY` mà không ghi frame, PostgreSQL dùng mặc định `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. `RANGE` tính theo giá trị sắp xếp, nên mọi dòng **ngang hàng** (cùng giá trị `ORDER BY` với dòng hiện tại) đều nằm trong frame. `ROWS` dừng đúng ở dòng hiện tại. Ví dụ nhỏ dưới đây có hai sự kiện cùng 09:00 và đếm số sự kiện tính tới từng dòng.

```sql
WITH events(user_id, event_id, event_at) AS (
  VALUES ('A', 1, TIME '09:00'), ('A', 2, TIME '09:00'),
         ('A', 3, TIME '09:05')
)
SELECT user_id, event_id, event_at,
       COUNT(*) OVER (
         PARTITION BY user_id ORDER BY event_at
       ) AS default_frame,
       COUNT(*) OVER (
         PARTITION BY user_id ORDER BY event_at, event_id
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS rows_frame
FROM events
ORDER BY user_id, event_id;
```

| user_id | event_id | event_at | default_frame | rows_frame |
| --- | ---: | --- | ---: | ---: |
| A | 1 | 09:00 | 2 | 1 |
| A | 2 | 09:00 | 2 | 2 |
| A | 3 | 09:05 | 3 | 3 |

Cột mặc định cho cả hai dòng 09:00 giá trị 2, vì chỉ sắp theo `event_at` thì hai dòng ngang hàng. Cột `ROWS` sắp thêm theo `event_id`, nên đếm 1 rồi 2. Trong truy vấn phiên, `ORDER BY event_at, event_id` là duy nhất, nên không có dòng ngang hàng và hai frame cho cùng `session_no`. Viết `ROWS` để nói rõ ý "cộng tới đúng dòng này" thay vì dựa vào việc thứ tự tình cờ duy nhất. Với riêng cờ mở phiên, dòng cùng giờ đứng sau luôn có khoảng cách 0 và cờ 0, nên `RANGE` vẫn cho cùng số phiên. Một tổng tích lũy khác trên cùng thứ tự, như số thứ tự sự kiện ở trên, thì đổi ngay.

Kết quả cuối ở grain một người–phiên. Khoảng từ đầu đến cuối là **thời lượng quan sát được**. Một dòng lẻ không chứng minh người dùng rời ứng dụng ngay lập tức. Khi báo cáo bắt đầu lúc 09:30, đừng bỏ sự kiện 09:05 trước `LAG` nếu cần ánh xạ theo toàn bộ nhật ký. Nếu trước mốc cắt chỉ có sự kiện 09:10, khoảng trước 09:35 sẽ là 25 phút, nên sự kiện 09:35 tiếp tục phiên cũ. Còn nếu lọc `event_at >= TIME '09:30'` trước `LAG`, 09:35 thành dòng đầu tiên, nhận `prior_at` là `NULL` và mở một phiên mới sai.

Nếu viết > 30 phút, A sẽ chỉ có một phiên dài 35 phút. Sai lệch nằm đúng ở sự kiện 09:35. Nếu bỏ PARTITION BY trong `LAG`, B lại dùng một sự kiện của A làm mốc. Khi chạy thử, B nhận 09:05 của A, cách 5 phút, nên không còn cờ mở phiên. Lỗi lan cả sang A: 09:35 nhận 09:10 của B làm mốc, cách 25 phút, nên A không còn phiên 2.

Dữ liệu thật cần timestamp có ngày, vì một phiên có thể đi qua nửa đêm. Time trong ví dụ chỉ rút gọn cách hiển thị trong một ngày. Kiểu `time` không biết ngày: `TIME '00:10' - TIME '23:50'` trả `-23:40:00` chứ không phải 20 phút. Với `timestamptz`, `TIMESTAMPTZ '2026-05-02 00:10+07' - TIMESTAMPTZ '2026-05-01 23:50+07'` trả `00:20:00`. Hiệu của hai `timestamptz` là khoảng thời gian tuyệt đối, không phụ thuộc thiết lập TimeZone của phiên hay giờ mùa hè. Chỉ khi gắn một phiên vào ngày báo cáo mới cần chọn múi giờ, chẳng hạn `(started_at AT TIME ZONE 'Asia/Ho_Chi_Minh')::date`.
