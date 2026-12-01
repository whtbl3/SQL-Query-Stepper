---
schema_version: 1
id: sql-advanced-cohort-retention
title: "Retention theo cohort đăng ký"
description: "Cố định nhóm đăng ký, tính tháng hoạt động và đo tỷ lệ người quay lại qua năm mới"
order: 3
estimated_minutes: 39
time_breakdown:
  reading: 25
  practice: 12
  quiz: 2
dataset_id: sales_orders_v1
tables_used: [orders]
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-calendar-metrics
- sql-intermediate-cte
status: published
---

# Retention theo cohort đăng ký

## Cohort membership

### Giữ nguyên nhóm ban đầu khi đếm người quay lại

Chalkline Store muốn biết người đăng ký cuối năm có trở lại sau kỳ nghỉ hay không. Tháng 1 có đơn và lượt sử dụng từ cả người cũ lẫn người mới. Nếu gộp tất cả như một nhóm, ta không biết người đã đăng ký tháng 12 có quay lại. Mỗi người chỉ thuộc một cohort. Ta gắn họ với tháng đăng ký một lần rồi đếm xem bao nhiêu người **trong chính nhóm đó** hoạt động ở từng tháng sau.

Tháng đăng ký là `cohort_month`. Tháng xảy ra sự kiện là `event_month`. Cùng một tháng 1 có thể là **offset 1** của người đăng ký tháng 12 và **offset 0** của người đăng ký tháng 1. Mỗi ô báo cáo là một dòng cho một cặp `(cohort_month, month_offset)`. Tử số đếm những người khác nhau có hoạt động ở ô đó. Mẫu số giữ nguyên số người đăng ký của cohort, kể cả người chưa từng hoạt động.

![Cohort tháng 12 có mẫu số 3 ở cả hai cột và số người hoạt động tăng từ 1 lên 2. Cohort tháng 1 có mẫu số 1 và offset 1 chưa quan sát.](/images/lessons/sql-advanced-cohort-retention.svg)

### Chọn mốc để xếp một người vào nhóm

Báo cáo **signup cohort** lấy tháng đăng ký từ hồ sơ. Ví dụ C đăng ký tháng 12 và chưa có event nào, nên vẫn thuộc nhóm tháng 12. Một **first activity cohort** hỏi câu khác: người dùng bắt đầu sử dụng khi nào? Nếu hoạt động đủ điều kiện đầu tiên của B ở tháng 1 thì B thuộc tháng 1 theo định nghĩa đó, còn C chưa được gán cohort. Mốc có thể là lần mua đầu tiên, lượt phát đầu tiên hoặc một event khác do nghiệp vụ chọn.

## Input

### 1. users — một dòng mỗi người đăng ký

Ví dụ dùng bốn hồ sơ đăng ký và tám event minh họa của cửa hàng. Hai bảng dưới đây được khai báo bằng `VALUES` trong query để có thể chạy ví dụ trong Sandbox. Chúng mô tả một báo cáo sản phẩm giả lập. Phần thực hành sau dùng bảng `orders` của Chalkline Store.

| user_id | signup_date |
| --- | --- |
| A | 2025-12-04 |
| B | 2025-12-09 |
| C | 2025-12-20 |
| D | 2026-01-15 |

### 2. events — một dòng mỗi sự kiện

Một người có thể xuất hiện nhiều lần. A có hai event trong tháng 1. B có event ngày 1/12, sớm hơn ngày đăng ký 9/12 nhưng vẫn cùng tháng. Một lượt như vậy có thể đến từ hoạt động trước đăng ký đã được nối vào cùng hồ sơ.

| event_id | user_id | event_date |
| ---: | --- | --- |
| 1 | A | 2025-11-30 |
| 2 | B | 2025-12-01 |
| 3 | A | 2025-12-05 |
| 4 | B | 2026-01-02 |
| 5 | A | 2026-01-07 |
| 6 | D | 2026-01-14 |
| 7 | D | 2026-01-17 |
| 8 | A | 2026-01-21 |

## cohort_members và cohort_sizes

### 3. Chốt tháng đăng ký trước khi nhìn events

Đưa `signup_date` về ngày đầu tháng bằng `DATE_TRUNC('month', signup_date)::date`. PostgreSQL không có phiên bản `DATE_TRUNC` riêng cho `date`. Nó đổi ngày thành nửa đêm theo TimeZone của phiên và trả `timestamptz`, ví dụ `2025-12-01 00:00:00+00` khi phiên dùng UTC. `::date` đưa giá trị về lại kiểu ngày. Hai lần đổi dùng cùng một múi giờ, nên với cột `date` kết quả vẫn là `2025-12-01` ở mọi phiên. Giữ cả ngày đăng ký gốc vì bước lọc theo ngày vẫn cần dùng nó. `cohort_members` vẫn có một dòng mỗi người.

| user_id | signup_date | cohort_month |
| --- | --- | --- |
| A | 2025-12-04 | 2025-12-01 |
| B | 2025-12-09 | 2025-12-01 |
| C | 2025-12-20 | 2025-12-01 |
| D | 2026-01-15 | 2026-01-01 |

### 4. Tính mẫu số trước khi ghép hoạt động

Đếm `COUNT(*)` trên `cohort_members` rồi `GROUP BY cohort_month`. Kết quả `cohort_sizes` có một dòng mỗi tháng đăng ký và sẽ được gắn vào mọi offset của nhóm đó. Nếu đếm sau khi `INNER JOIN` với `events`, C biến mất. Dùng `COUNT(DISTINCT user_id)` trên bảng ghép có thể khử sự lặp của A, nhưng vẫn không đếm được C.

| cohort_month | cohort_size |
| --- | ---: |
| 2025-12-01 | 3 |
| 2026-01-01 | 1 |

## user_events

### 5. Chọn event được tính vào retention

Giữ đúng quy tắc nghiệp vụ trước khi tính offset. Ví dụ này dùng **Quy tắc A**: chỉ tính từ **ngày đăng ký** trở đi, tức `e.event_date >= m.signup_date`. Một báo cáo khác có thể dùng **Quy tắc B**: tính từ **đầu tháng đăng ký**, tức `e.event_date >= m.cohort_month`. Hai báo cáo có cùng cohort và mẫu số. Tử số của tháng 0 có thể khác.

| event_id | So với ngày và tháng đăng ký | Quy tắc A | Quy tắc B |
| ---: | --- | --- | --- |
| 1 | 30/11, trước tháng đăng ký của A | Loại | Loại |
| 2 | 1/12, trước ngày đăng ký 9/12 của B | Loại | Giữ |
| 6 | 14/1, trước ngày đăng ký 15/1 của D | Loại | Giữ |
| 7 | 17/1, sau ngày đăng ký của D | Giữ | Giữ |

Sau khi ghép đúng người và áp dụng Quy tắc A, `user_events` có một dòng mỗi event hợp lệ. Hãy tìm A trong bảng: các event 5 và 8 vẫn còn cả hai. Tới bước đếm người mới gộp chúng.

| cohort_month | user_id | event_id | event_date | event_month |
| --- | --- | ---: | --- | --- |
| 2025-12-01 | A | 3 | 2025-12-05 | 2025-12-01 |
| 2025-12-01 | B | 4 | 2026-01-02 | 2026-01-01 |
| 2025-12-01 | A | 5 | 2026-01-07 | 2026-01-01 |
| 2026-01-01 | D | 7 | 2026-01-17 | 2026-01-01 |
| 2025-12-01 | A | 8 | 2026-01-21 | 2026-01-01 |

## month_offset

### 6. Đo khoảng cách theo tháng, kể cả qua năm mới

Tháng 1/2026 cách tháng 12/2025 một tháng. Lấy riêng số tháng sẽ cho `1 - 12 = -11`. Mỗi năm chênh lệch đóng góp thêm 12 tháng, nên công thức cho `(2026 - 2025) * 12 + (1 - 12) = 1`. Cùng công thức cho 12 khi so tháng 12 năm sau với tháng 12 năm trước. Thêm offset làm đổi cách đặt event vào ô báo cáo, nhưng `offsets` vẫn có một dòng mỗi event hợp lệ.

| cohort_month | user_id | event_id | event_month | month_offset |
| --- | --- | ---: | --- | ---: |
| 2025-12-01 | A | 3 | 2025-12-01 | 0 |
| 2025-12-01 | B | 4 | 2026-01-01 | 1 |
| 2025-12-01 | A | 5 | 2026-01-01 | 1 |
| 2026-01-01 | D | 7 | 2026-01-01 | 0 |
| 2025-12-01 | A | 8 | 2026-01-01 | 1 |

## COUNT(DISTINCT user_id)

### 7. Đếm người hoạt động trong mỗi ô

Đây là bước đổi grain từ event sang một dòng mỗi `(cohort_month, month_offset)` có hoạt động. Cohort tháng 12 ở offset 1 có ba event, nhưng chỉ hai người là A và B. `COUNT(DISTINCT user_id)` cho 2. D cũng hoạt động tháng 1 nhưng phải được đếm ở ô khác vì cohort của D là tháng 1.

| cohort_month | month_offset | active_users |
| --- | ---: | ---: |
| 2025-12-01 | 0 | 1 |
| 2025-12-01 | 1 | 2 |
| 2026-01-01 | 0 | 1 |

## Retention percentage

### 8. Chia cho kích thước nhóm cố định

Ghép `active_counts` với `cohort_sizes` theo `cohort_month`. Ở offset 1 của tháng 12, ta lấy hai người hoạt động chia cho ba người đăng ký tháng 12. Dùng `100.0 * active_users / cohort_size` để phép chia giữ phần thập phân rồi làm tròn một chữ số. PostgreSQL chia số nguyên `2 / 3` thành 0; nhân với 100 sau đó vẫn cho 0. Ở offset 0, không mặc định 100%: với signup cohort, đăng ký có thể là hành động khác với event đang đo.

| cohort_month | month_offset | active_users | cohort_size | retention_pct |
| --- | ---: | ---: | ---: | ---: |
| 2025-12-01 | 0 | 1 | 3 | 33.3 |
| 2025-12-01 | 1 | 2 | 3 | 66.7 |
| 2026-01-01 | 0 | 1 | 1 | 100.0 |

### Query hoàn chỉnh

Chạy cả câu để đối chiếu bảng trên. Muốn xem riêng một bước, giữ phần `WITH` rồi đổi `SELECT` cuối, chẳng hạn thành `SELECT * FROM user_events ORDER BY event_id`. Tiếp đó xem `offsets`, rồi `active_counts`. Đọc từng bảng theo grain đã ghi ở trên trước khi nhìn tỷ lệ.

```sql runnable
WITH users(user_id, signup_date) AS (
  VALUES ('A', DATE '2025-12-04'), ('B', DATE '2025-12-09'),
         ('C', DATE '2025-12-20'), ('D', DATE '2026-01-15')
), events(event_id, user_id, event_date) AS (
  VALUES (1, 'A', DATE '2025-11-30'), (2, 'B', DATE '2025-12-01'),
         (3, 'A', DATE '2025-12-05'), (4, 'B', DATE '2026-01-02'),
         (5, 'A', DATE '2026-01-07'), (6, 'D', DATE '2026-01-14'),
         (7, 'D', DATE '2026-01-17'), (8, 'A', DATE '2026-01-21')
), cohort_members AS (
  SELECT user_id, signup_date, DATE_TRUNC('month', signup_date)::date AS cohort_month
  FROM users
), cohort_sizes AS (
  SELECT cohort_month, COUNT(*) AS cohort_size
  FROM cohort_members GROUP BY cohort_month
), user_events AS (
  SELECT m.cohort_month, m.user_id, e.event_id, e.event_date,
         DATE_TRUNC('month', e.event_date)::date AS event_month
  FROM cohort_members AS m
  JOIN events AS e ON e.user_id = m.user_id AND e.event_date >= m.signup_date
), offsets AS (
  SELECT cohort_month, user_id, event_id, event_month,
         ((EXTRACT(YEAR FROM event_month) - EXTRACT(YEAR FROM cohort_month)) * 12
           + EXTRACT(MONTH FROM event_month) - EXTRACT(MONTH FROM cohort_month))::int
           AS month_offset
  FROM user_events
), active_counts AS (
  SELECT cohort_month, month_offset, COUNT(DISTINCT user_id) AS active_users
  FROM offsets GROUP BY cohort_month, month_offset
)
SELECT a.cohort_month, a.month_offset, a.active_users, s.cohort_size,
       ROUND(100.0 * a.active_users / s.cohort_size, 1) AS retention_pct
FROM active_counts AS a
JOIN cohort_sizes AS s ON s.cohort_month = a.cohort_month
ORDER BY a.cohort_month, a.month_offset;
```

### Đổi mốc nhận sự kiện, giữ cố định mẫu số

Để kiểm tra Quy tắc B, chạy lại cả truy vấn và chỉ thay `m.signup_date` bằng `m.cohort_month` trong điều kiện ghép `user_events`. Trước khi chạy, hãy tìm hai event được thêm. Sau đó đối chiếu ba ô đã có hoạt động.

| cohort_month | month_offset | active_under_a | active_under_b | cohort_size | pct_a | pct_b |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2025-12-01 | 0 | 1 | 2 | 3 | 33.3 | 66.7 |
| 2025-12-01 | 1 | 2 | 2 | 3 | 66.7 | 66.7 |
| 2026-01-01 | 0 | 1 | 1 | 1 | 100.0 | 100.0 |

Ở tháng 12, thêm event 2 làm B trở thành người hoạt động ở offset 0, nên tỷ lệ tăng từ 1/3 lên 2/3. Ở tháng 1, event 6 của D cũng được thêm, nhưng event 7 đã tính D trong cùng ô. Vì `COUNT(DISTINCT user_id)` đếm người, tỷ lệ ở ô này giữ nguyên. Đề signup-month trong thư viện Interview dùng Quy tắc B và chỉ trả các ô có hoạt động. Giữ nguyên cách chọn mốc, kiểu cột và phạm vi output mà đề đó yêu cầu.

## Mốc quan sát và ô retention bằng 0

Báo cáo trên bắt đầu từ `active_counts`, nên chỉ hiện ô có hoạt động. Khi chốt hết tháng 1, cohort tháng 1 chưa có offset 1 vì đó là tháng 2. Nếu đã chốt hết tháng 2 và không thấy event của D, lúc đó offset 1 mới có giá trị 0%. Một ô chưa quan sát cần hiển thị khác với 0 đã đo.

| cohort_month | month_offset | Đến hết tháng 1 | Đến hết tháng 2, nếu tháng 2 không có event |
| --- | ---: | --- | --- |
| 2025-12-01 | 1 | 2/3 | 2/3 |
| 2025-12-01 | 2 | Chưa quan sát | 0/3 |
| 2026-01-01 | 1 | Chưa quan sát | 0/1 |

### Dựng đủ ô cho những tháng đã chốt

Bắt đầu từ `cohort_sizes` và lịch tháng đã chốt. Giữ các tháng từ tháng đăng ký trở đi và chỉ đến hết `through_month`. `LEFT JOIN` số đếm theo **cả cohort và tháng hoạt động**. Với một ô đã quan sát mà không có số đếm, `COALESCE(active_users, 0)` cho tử số bằng 0. Nếu đưa tháng tương lai vào lịch trước rồi điền toàn bộ ô trống bằng 0, báo cáo sẽ gán tỷ lệ sai cho cohort mới. Phép chia cho `s.cohort_size` không cần `NULLIF`, vì mỗi dòng của `cohort_sizes` sinh ra từ ít nhất một người đăng ký, nên mẫu số luôn từ 1 trở lên. Ở bài sau, tập đầu kỳ có thể rỗng, nên phép chia ở đó dùng `NULLIF`.

Query dưới dùng lại hai bảng kết quả đã tính. `active_counts` lưu tháng hoạt động thay cho offset để ghép trực tiếp với lịch. Lịch có cả tháng 3 nhưng báo cáo chỉ chốt đến tháng 2.

```sql runnable
WITH cohort_sizes(cohort_month, cohort_size) AS (
  VALUES (DATE '2025-12-01', 3), (DATE '2026-01-01', 1)
), active_counts(cohort_month, event_month, active_users) AS (
  VALUES (DATE '2025-12-01', DATE '2025-12-01', 1),
         (DATE '2025-12-01', DATE '2026-01-01', 2),
         (DATE '2026-01-01', DATE '2026-01-01', 1)
), calendar(month_start) AS (
  VALUES (DATE '2025-12-01'), (DATE '2026-01-01'),
         (DATE '2026-02-01'), (DATE '2026-03-01')
), settings(through_month) AS (VALUES (DATE '2026-02-01'))
SELECT s.cohort_month, c.month_start, s.cohort_size,
       COALESCE(a.active_users, 0) AS active_users,
       ROUND(100.0 * COALESCE(a.active_users, 0) / s.cohort_size, 1) AS retention_pct
FROM cohort_sizes AS s
JOIN calendar AS c ON c.month_start >= s.cohort_month
CROSS JOIN settings AS k
LEFT JOIN active_counts AS a ON a.cohort_month = s.cohort_month AND a.event_month = c.month_start
WHERE c.month_start <= k.through_month
ORDER BY s.cohort_month, c.month_start;
```

| cohort_month | month_start | cohort_size | active_users | retention_pct |
| --- | --- | ---: | ---: | ---: |
| 2025-12-01 | 2025-12-01 | 3 | 1 | 33.3 |
| 2025-12-01 | 2026-01-01 | 3 | 2 | 66.7 |
| 2025-12-01 | 2026-02-01 | 3 | 0 | 0.0 |
| 2026-01-01 | 2026-01-01 | 1 | 1 | 100.0 |
| 2026-01-01 | 2026-02-01 | 1 | 0 | 0.0 |

Kết quả có năm dòng. Cohort tháng 12 có ba ô lần lượt 33,3%, 66,7%, 0%. Cohort tháng 1 có hai ô 100%, 0%. Chuyển `through_month` về `2026-01-01` rồi chạy lại. Hai dòng của tháng 2 phải biến mất vì chưa được quan sát.

## Thực hành có hướng dẫn

### Thay quy tắc nhận event và dự đoán ô thay đổi

Dùng đúng các hồ sơ và sự kiện đã cho. Tháng 12 theo Quy tắc B sẽ thay đổi ở offset nào? Trước khi chạy, ghi lại số người ở tử số và mẫu số mà bạn dự đoán cho ô đó.

1. Nhìn vào input. Tìm các event bị loại bởi Quy tắc A dù vẫn ở tháng đăng ký. Event nào làm xuất hiện thêm một người chưa được tính, và event nào chỉ thêm hoạt động của người đã được tính?
2. Giữ nguyên grain của `cohort_sizes`. Tập người đăng ký và tháng họ thuộc về có thay đổi khi nghiệp vụ nới điều kiện event không?
3. Thử nghiệm trong SQL. Đổi duy nhất điều kiện ngày của `user_events` để nó so với đầu tháng đăng ký. Chạy lần lượt `user_events` rồi `active_counts` để tách lỗi lọc event khỏi lỗi đếm trùng.

## Thực hành độc lập

### Đưa `ordered_at` về tháng UTC

Các ví dụ trên dùng cột `date`, nên một ngày luôn thuộc đúng một tháng. Cột `orders.ordered_at` của Chalkline Store có kiểu `timestamptz`, tức một thời điểm tuyệt đối. Cùng một thời điểm có thể rơi vào hai ngày, thậm chí hai tháng, tùy múi giờ dùng để đọc nó. `DATE_TRUNC('month', ordered_at)` cắt theo TimeZone của phiên đang chạy. Kết quả vì vậy có thể đổi khi chạy ở máy chủ hoặc công cụ khác. Khi đề yêu cầu tháng theo UTC, hãy đổi múi giờ trước khi cắt. `ordered_at AT TIME ZONE 'UTC'` trả một `timestamp` không kèm múi giờ, mang giờ đồng hồ ở UTC. `DATE_TRUNC('month', ...)` trên giá trị đó rồi `::date` cho ngày đầu tháng mà không phụ thuộc vào cài đặt của phiên.

Truy vấn dưới đọc hai thời điểm sát ranh giới tháng theo UTC và theo giờ Tokyo (UTC+9). Trước khi chạy, hãy đoán đơn nào đổi tháng.

```sql runnable
WITH orders(order_id, ordered_at) AS (
  VALUES (1, TIMESTAMPTZ '2025-11-30 18:00:00+00'),
         (2, TIMESTAMPTZ '2025-12-01 02:00:00+00')
)
SELECT order_id,
       ordered_at AT TIME ZONE 'UTC' AS utc_time,
       DATE_TRUNC('month', ordered_at AT TIME ZONE 'UTC')::date AS utc_month,
       ordered_at AT TIME ZONE 'Asia/Tokyo' AS tokyo_time,
       DATE_TRUNC('month', ordered_at AT TIME ZONE 'Asia/Tokyo')::date AS tokyo_month
FROM orders
ORDER BY order_id;
```

| order_id | utc_time | utc_month | tokyo_time | tokyo_month |
| ---: | --- | --- | --- | --- |
| 1 | 2025-11-30 18:00:00 | 2025-11-01 | 2025-12-01 03:00:00 | 2025-12-01 |
| 2 | 2025-12-01 02:00:00 | 2025-12-01 | 2025-12-01 11:00:00 | 2025-12-01 |

Đơn 1 lúc 18:00 ngày 30/11 theo UTC đã là 03:00 ngày 1/12 ở Tokyo, nên tháng của nó đổi từ tháng 11 sang tháng 12. Đơn 2 thuộc tháng 12 theo cả hai múi giờ. Với cohort, một đơn như đơn 1 có thể chuyển một khách sang cohort khác và làm lệch offset của mọi tháng sau. Bài thực hành dưới tính tháng theo UTC, nên dùng `DATE_TRUNC('month', ordered_at AT TIME ZONE 'UTC')::date` cho cả tháng cohort lẫn tháng hoạt động.

### Tìm cohort theo đơn hoàn tất đầu tiên

Bài dưới đổi cả mốc xếp nhóm lẫn loại hoạt động. Trên Chalkline Store, một khách vào cohort khi có đơn hoàn tất đầu tiên đã gắn mã khách, rồi được tính ở các tháng có đơn hoàn tất. Hãy tự xác định mẫu số của mỗi cohort trước khi ghép vào số khách hoạt động.

<!-- dc:exercise id="sql-advanced-cohort-retention-ex1" -->

Nếu kho [SQL Interviews](/#/practice/interviews) có bật bộ đề mở rộng, tìm `sp-cohort-03` để luyện signup cohort theo **Quy tắc B** và `sp-cohort-01` để luyện cohort tháng có đơn đầu tiên. Đọc lại điều kiện chọn đơn và kiểu cột đầu ra trong từng đề trước khi áp dụng query ở đây.
