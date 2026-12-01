---
schema_version: 1
id: sql-advanced-intervals
title: "Giao, hợp và độ dài khoảng thời gian"
description: "Giám sát ghi một dòng cho mỗi sự cố với server_id, thời điểm bắt đầu và kết thúc"
order: 1
estimated_minutes: 32
time_breakdown:
  reading: 22
  practice: 8
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-aggregate-window
- sql-intermediate-value-offset-window
status: published
---

# Giao, hợp và độ dài khoảng thời gian

## Đo số giờ dịch vụ thực sự bị gián đoạn

Giám sát ghi một dòng cho mỗi sự cố với server_id, thời điểm bắt đầu và kết thúc. Trên một máy, ba dòng có khoảng [1, 10), [2, 3), [9, 12). Quy ước [a, b) nhận đầu mút a và bỏ đầu mút b. Đội vận hành cần một dòng mỗi lần gián đoạn liên tục. Ba dòng này tạo một khoảng [1, 12) dài 11, vì ngày 9 vẫn nằm trong khoảng đầu.

![Dòng [2,3) được chứa trong [1,10). Để xét dòng bắt đầu tại 9, cần mút phải lớn nhất đã thấy là 10.](/images/lessons/sql-advanced-intervals.svg)

## MAX OVER và SUM OVER

### Tìm biên phải sâu nhất rồi mới mở khoảng mới

Hãy viết kết quả của `LAG`(end_at) cạnh mỗi dòng trước. Ở dòng bắt đầu tại 9, `LAG` trả 3. So 9 với 3 làm tách nhầm hai khoảng. `MAX` trên tất cả dòng đứng trước cho 10. Nếu nghiệp vụ hợp nhất cả khoảng chỉ chạm nhau, dùng start_at > prior_end để mở nhóm. Đổi sang >= khi muốn tách những khoảng chỉ chung đầu mút.

```sql
WITH incidents(id, start_at, end_at) AS (
  VALUES (1, 1, 10), (2, 2, 3), (3, 9, 12)
), edges AS (
  SELECT *, MAX(end_at) OVER (
    ORDER BY start_at, id ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
  ) AS prior_end FROM incidents
), marked AS (
  SELECT *, SUM(CASE WHEN prior_end IS NULL OR start_at > prior_end
                     THEN 1 ELSE 0 END)
      OVER (ORDER BY start_at, id ROWS UNBOUNDED PRECEDING) AS grp
  FROM edges
)
SELECT MIN(start_at) AS started_at, MAX(end_at) AS ended_at,
       MAX(end_at) - MIN(start_at) AS duration
FROM marked GROUP BY grp ORDER BY started_at;
```

Muốn phát hiện hai đặt phòng giao nhau, đọc hai điều kiện a.start < b.end và b.start < a.end. Hai khoảng [1,3) và [3,5) chỉ chạm nhau nên không giao. Muốn lấy lượng giao, tính GREATEST(0, LEAST(a.end, b.end) - GREATEST(a.start, b.start)). Với số người đồng thời, mỗi đầu mút bắt đầu thêm 1 và mỗi kết thúc trừ 1. Gộp các thay đổi cùng thời điểm rồi cộng dồn, tránh tạo đỉnh ảo khi có người rời và vào cùng lúc.

## LEAD và trung bình có trọng số thời lượng

### Cắt mỗi mức giá vào đúng cửa sổ cần báo cáo

Sàn muốn đo giá bình quân thực sự có hiệu lực trong 09:00–10:00. Báo giá lúc 08:55 là 10. Hai bản tin sau lúc 09:15 và 09:45 đưa giá lên 14 rồi xuống 8. Lấy phút từ 09:00, ba bản ghi mang t = -5, 15, 45. Mỗi bản tin giữ hiệu lực đến bản tiếp theo. Trước khi tính bình quân, viết phần nằm trong cửa sổ là 15 phút ở giá 10, 30 phút ở 14 và 15 phút ở 8. Giá trung bình có trọng số thời lượng là (150 + 420 + 120) / 60 = 11,5.

Dùng LEAD lấy mút phải, rồi GREATEST với điểm đầu và LEAST với điểm cuối cửa sổ. Hãy đọc ba độ dài trước khi nhân giá. Lọc bản tin trước 09:00 ngay ở nguồn sẽ làm mất giá đang có hiệu lực lúc mở cửa. Nếu thực sự không có báo giá đầu tiên cho một phần cửa sổ, ghi rõ phần thiếu hoặc từ chối báo cáo thay vì âm thầm chia cho 60.

```sql
WITH quotes(t, price) AS (VALUES (-5, 10), (15, 14), (45, 8)),
ranges AS (
  SELECT *, GREATEST(0, LEAST(60, LEAD(t, 1, 60) OVER (ORDER BY t))
                       - GREATEST(0, t)) AS minutes
  FROM quotes
)
SELECT SUM(minutes) AS covered_minutes,
       SUM(minutes * price)::numeric / NULLIF(SUM(minutes), 0) AS twap
FROM ranges;
```

## Tự ghép các lượt giữ khu bốc hàng

Trong Practice, ghi một dòng mỗi lượt giữ chỗ rồi sắp chúng trong từng cửa hàng. Thêm cột mút phải lớn nhất đã thấy trước mỗi dòng. Có khoảng nằm trọn trong khoảng khác, nên giữ một giá trị lớn nhất thay vì chỉ mang theo mút của dòng kề trước. Khi đã đánh dấu dòng mở nhóm, thử cộng dồn các dấu và đọc lại mã nhóm trước khi tính thời lượng.

Tự kiểm tra bằng cách đổi quy tắc để hai khoảng chỉ chạm nhau tách thành hai nhóm. Dữ liệu khởi đầu có một chỗ để kiểm tra thay đổi ấy. Nếu thư viện Interview của bạn có bài sp-intervals-03, so sánh cách gộp nhiều ngày lịch khi đề lấy cả hai đầu mút với quy ước nửa mở trong bài này.

<!-- dc:exercise id="sql-advanced-intervals-ex1" -->
