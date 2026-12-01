---
schema_version: 1
id: sql-advanced-calendar-metrics
title: "Calendar Spine và chỉ số chuỗi thời gian"
description: "Tạo lịch báo cáo, tính doanh thu theo kỳ và đếm DAU, WAU, MAU trong các cửa sổ trượt."
order: 2
estimated_minutes: 42
time_breakdown:
  reading: 30
  practice: 10
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-cte
- sql-intermediate-aggregate-window
- sql-intermediate-value-offset-window
status: published
---

# Calendar Spine và chỉ số chuỗi thời gian

## Một ngày không có sự kiện vẫn có mặt trong báo cáo

Nhóm vận hành cần số người dùng hoạt động mỗi ngày và trong ba ngày lịch kết thúc tại ngày báo cáo. Nguồn có một dòng mỗi sự kiện. A có hai sự kiện ngày 1 và quay lại ngày 3. B có một sự kiện ngày 3. Ngày 2 không có sự kiện. Đầu ra vẫn phải có ba ngày, với số người hoạt động trong ngày là 1, 0, 2.

![Ngày 2 đến từ lịch báo cáo. Hai sự kiện của A trong ngày 1 chỉ đóng góp một người.](/images/lessons/sql-advanced-calendar-metrics.svg)

Ở ngày 3, liệt kê người xuất hiện trong cả ba ngày trước khi đếm. Tập hợp là {A, B}, nên số hoạt động trong cửa sổ là 2. Cộng các DAU cho ra 3 và tính A hai lần. Nguyên tắc này vẫn đúng khi dùng 7 hoặc 30 ngày. Định nghĩa tuần/tháng lịch và định nghĩa cửa sổ trượt phải được thống nhất trước vì mốc bắt đầu có thể khác nhau. Chẳng hạn tuần lịch ISO bắt đầu từ thứ Hai và lấy bằng `date_trunc('week', day)`. Ngày 4/5/2026 là thứ Hai, nên tuần lịch của nó mới có một ngày, trong khi cửa sổ trượt 7 ngày kết thúc ngày 4/5 đã gồm từ 28/4 đến 4/5.

## LEFT JOIN và COUNT DISTINCT

### Bắt đầu từ lịch rồi chọn người trong cửa sổ

Viết ba ngày trong calendar và thử chỉ `SELECT` từ nguồn đó. Cột `day` có kiểu `date`, và `date - integer` trả về `date`, nên `c.day - 2` là hai ngày trước ngày báo cáo. Mỗi ngày báo cáo ghép với các hoạt động trong cửa sổ. `BETWEEN c.day - 2 AND c.day` lấy cả hai đầu, nên cửa sổ của ngày 3/5 gồm đúng ba ngày 1/5, 2/5 và 3/5. Dùng `COUNT DISTINCT` có `FILTER` để tách riêng phần đúng ngày. Dự đoán giá trị tại ngày 2 trước khi chạy.

Dữ liệu sự kiện là giả định. Hãy đọc riêng hai tập người ở mỗi ngày. Ký hiệu ∅ là không có người hợp lệ trong ngày đó. Ngày 2 vẫn có dòng A khi nối theo cửa sổ ba ngày, dù hàng khớp không qua bộ lọc của DAU. Mỗi kết quả cuối phải có đúng một dòng cho một ngày trong lịch.

| day | users_on_day | users_in_window |
| --- | --- | --- |
| 2026-05-01 | A | A |
| 2026-05-02 | ∅ | A |
| 2026-05-03 | A, B | A, B |

```sql
WITH calendar(day) AS (
  VALUES (DATE '2026-05-01'), (DATE '2026-05-02'), (DATE '2026-05-03')
), events(event_day, user_id) AS (
  VALUES (DATE '2026-05-01', 'A'), (DATE '2026-05-01', 'A'),
         (DATE '2026-05-03', 'A'), (DATE '2026-05-03', 'B')
)
SELECT c.day, COUNT(DISTINCT e.user_id)
         FILTER (WHERE e.event_day = c.day) AS dau,
       COUNT(DISTINCT e.user_id) AS active_3d
FROM calendar c LEFT JOIN events e
  ON e.event_day BETWEEN c.day - 2 AND c.day
GROUP BY c.day ORDER BY c.day;
```

| day | dau | active_3d |
| --- | ---: | ---: |
| 2026-05-01 | 1 | 1 |
| 2026-05-02 | 0 | 1 |
| 2026-05-03 | 2 | 2 |

Đọc hàng ngày 2 trước. Nó phân biệt “không hoạt động hôm nay” với “không hoạt động trong ba ngày”. Viết `SUM(dau)` trên đúng ba ngày sẽ ra 3, trong khi người duy nhất trong cửa sổ chỉ có A và B.

Người vừa học aggregate window thường thử `COUNT(DISTINCT user_id) OVER (ORDER BY event_day ROWS 2 PRECEDING)`. PostgreSQL 16 từ chối câu này với lỗi `DISTINCT is not implemented for window functions`. Một frame cũng chỉ đếm dòng, không đếm ngày. Vì vậy truy vấn trên ghép mỗi ngày lịch với mọi sự kiện trong cửa sổ của nó. Sau đó `GROUP BY c.day` gom các dòng ghép được và `COUNT(DISTINCT)` đếm lại tập người của từng cửa sổ.

Ngày 2 có DAU 0 và active_3d 1 vì A từng hoạt động trong cửa sổ. Nếu đưa điều kiện đúng ngày từ `FILTER` xuống `WHERE`, ngày có 0 sự kiện sẽ mất và cột cửa sổ cũng bị thu hẹp. Khi dữ liệu gốc là timestamptz, đổi về ngày của múi giờ báo cáo trước khi nhóm, ví dụ (event_at AT TIME ZONE 'Asia/Ho_Chi_Minh')::date. Nếu so trực tiếp trên thời điểm, hãy viết khoảng nửa mở, chẳng hạn `e.event_at AT TIME ZONE 'Asia/Ho_Chi_Minh' >= c.day - 2 AND e.event_at AT TIME ZONE 'Asia/Ho_Chi_Minh' < c.day + 1`. Với `BETWEEN c.day - 2 AND c.day`, cận trên `c.day` được hiểu là 00:00 của ngày cuối, nên sự kiện lúc 15:30 ngày 3/5 bị bỏ sót. Nếu đếm theo cửa hàng, tạo trước mọi tổ hợp cửa hàng và ngày cần báo cáo.

Thêm ngày 6/5 vào lịch mà chưa thêm sự kiện. Dự đoán cả hai cột. Hãy viết hai cận cửa sổ trước, rồi xem ngày của A và B có nằm trong đó không. Cửa sổ của ngày 6/5 là từ 4/5 đến 6/5 và không có sự kiện nào, nên dòng mới là `2026-05-06 | 0 | 0`. `LEFT JOIN` vẫn giữ ngày đó với một dòng có `e.user_id` là `NULL`. `COUNT` bỏ qua `NULL`, nên trả 0 chứ không trả `NULL`. Nếu dòng ngày 6 biến mất, kiểm tra bạn có dùng `WHERE` trên ngày phía phải thay cho `FILTER` ở phép đếm hay không.

## SUM, AVG và LAG

### Điền ngày trống trước khi so sánh theo kỳ

Giờ báo cáo chuyển từ số người sang doanh thu. Ngày 1 có hai giao dịch, 6 và 4. Ngày 3 có một giao dịch 20. Lịch từ ngày 1 đến ngày 4 cho bốn dòng đầu vào của window: 10, 0, 20 và 0. Đây là doanh thu đã ghi nhận trong một cửa sổ có dữ liệu đầy đủ. Nếu nguồn chưa nạp xong, ô thiếu cần được đánh dấu riêng trước khi quy về 0.

Tổng lũy kế cộng từ đầu kỳ tới ngày đang xét. Trung bình trượt cần ba ngày lịch gần nhất, nên phải có lịch rồi mới dùng frame ba dòng. `LAG` tìm ngày liền trước trên cùng dãy đã điền ngày trống.

```sql
WITH calendar AS (
  SELECT DATE '2026-05-01' + n AS day
  FROM generate_series(0, 3) AS s(n)
), sales(day, amount) AS (
  VALUES (DATE '2026-05-01', 6), (DATE '2026-05-01', 4), (DATE '2026-05-03', 20)
), daily AS (
  SELECT c.day, COALESCE(SUM(s.amount), 0) AS revenue
  FROM calendar c LEFT JOIN sales s ON s.day = c.day
  GROUP BY c.day
)
SELECT day, revenue,
       SUM(revenue) OVER (ORDER BY day ROWS UNBOUNDED PRECEDING) AS running_total,
       ROUND(AVG(revenue) OVER (
         ORDER BY day ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ), 2) AS moving_avg,
       revenue - LAG(revenue) OVER (ORDER BY day) AS day_change
FROM daily
ORDER BY day;
```

| day | revenue | running_total | moving_avg | day_change |
| --- | ---: | ---: | ---: | ---: |
| 2026-05-01 | 10 | 10 | 10.00 | NULL |
| 2026-05-02 | 0 | 10 | 5.00 | −10 |
| 2026-05-03 | 20 | 30 | 10.00 | 20 |
| 2026-05-04 | 0 | 30 | 6.67 | −20 |

Ngày 3 tăng 20 so với ngày 2. Nếu bỏ lịch, `LAG` sẽ lấy ngày 1 và cho mức tăng 10. Trung bình ở ngày 4 là (0 + 20 + 0) / 3 vì ngày 1 đã ra khỏi frame. Hai ngày đầu chỉ tính trên số ngày có trong phạm vi báo cáo. Nếu bỏ lịch và chỉ còn hai dòng 1/5 và 3/5, `RANGE BETWEEN INTERVAL '2 days' PRECEDING AND CURRENT ROW` vẫn đo khoảng cách theo ngày lịch nên tổng ở ngày 3 vẫn là 30. Nhưng ngày 2 và ngày 4 không có dòng, còn `AVG` ở ngày 3 chia cho hai dòng có mặt và ra 15.00 thay cho 10.00. Frame `RANGE` cũng không nhận `DISTINCT`, nên không thay được lịch. Với báo cáo theo tháng, tạo một dòng mỗi tháng rồi áp dụng cùng nguyên tắc. Nếu tính phần trăm thay đổi, dùng `NULLIF(previous_revenue, 0)` để để trống tỷ lệ khi kỳ gốc bằng 0.

## DAU, WAU, MAU và Stickiness

### Đếm lại tập người khi cửa sổ đổi

Đội sản phẩm dùng cửa sổ trượt 7 và 30 ngày, tính cả ngày báo cáo. Ngày 29/5 có A hoạt động hai lần, B hoạt động ngày 28/5 và C hoạt động ngày 30/4. Theo dõi C khi ngày báo cáo chuyển từ 29/5 sang 30/5. Ngày 30/5 vẫn xuất hiện dù không có sự kiện mới.

Đọc hai cột MAU theo ngày báo cáo. Dấu ✓ đánh dấu ngày có sự kiện được tính trong cửa sổ tương ứng. Các ngày không có sự kiện ở giữa đã được lược khỏi hình để bạn dễ đối chiếu bốn mốc.

![Khi báo cáo chuyển từ 29/5 sang 30/5, C ngày 30/4 rời cửa sổ 30 ngày. Hai sự kiện A vẫn chỉ đóng góp một người.](/images/lessons/sql-active-calendar-window.svg)

C giữ trong cửa sổ 30 ngày ở ngày 29/5 nhưng nằm ngoài cả cửa sổ 7 ngày lẫn ngày hiện tại. Sang 30/5, C rời cả MAU. A và B vẫn nằm trong 7 ngày, nên WAU giữ 2. Truy vấn ghép cửa sổ dài trước rồi thu hẹp đầu vào của từng phép đếm bằng `FILTER`.

```sql
WITH calendar(day) AS (VALUES (DATE '2026-05-29'), (DATE '2026-05-30')),
events(day, user_id) AS (
  VALUES (DATE '2026-05-29', 'A'), (DATE '2026-05-29', 'A'),
         (DATE '2026-05-28', 'B'), (DATE '2026-04-30', 'C')
), active AS (
  SELECT c.day,
         COUNT(DISTINCT e.user_id) FILTER (WHERE e.day = c.day) AS dau,
         COUNT(DISTINCT e.user_id) FILTER (WHERE e.day >= c.day - 6) AS wau,
         COUNT(DISTINCT e.user_id) AS mau
  FROM calendar c LEFT JOIN events e ON e.day BETWEEN c.day - 29 AND c.day
  GROUP BY c.day
)
SELECT day, dau, wau, mau, ROUND(100.0 * dau / NULLIF(mau, 0), 2) AS stickiness_pct
FROM active
ORDER BY day;
```

| day | dau | wau | mau | stickiness_pct |
| --- | ---: | ---: | ---: | ---: |
| 2026-05-29 | 1 | 2 | 3 | 33.33 |
| 2026-05-30 | 0 | 2 | 2 | 0.00 |

Ngày 29/5, cửa sổ 30 ngày bắt đầu từ 30/4 nên còn C. Sang 30/5, cửa sổ bắt đầu từ 1/5 và C rời tập MAU. A đóng góp đúng một người mỗi khi nằm trong cửa sổ, dù có hai dòng sự kiện. Tỷ lệ `DAU / MAU` ở đây cho biết bao nhiêu phần trăm người hoạt động trong 30 ngày cũng hoạt động ngay trong ngày báo cáo. Nếu MAU bằng 0, không có tập người để làm mẫu số và tỷ lệ là NULL. Hệ số `100.0` đặt trước phép chia để PostgreSQL tính trên `numeric`. Viết `100 * dau / mau` thì cả hai vế là số nguyên và ngày 29/5 chỉ ra 33. [Bài Cohort Retention](/#/lesson/sql-advanced-cohort-retention/learn) sẽ giữ một tập người theo ngày đăng ký để trả lời câu hỏi khác: nhóm ban đầu còn quay lại sau bao lâu?
