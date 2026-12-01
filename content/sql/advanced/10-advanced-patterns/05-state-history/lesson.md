---
schema_version: 1
id: sql-advanced-state-history
title: "Dựng dòng thời gian trạng thái và dữ liệu thiếu"
description: "Bảng lịch sử có một dòng mỗi khách mỗi ngày quan sát"
order: 5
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
- sql-advanced-intervals
- sql-advanced-calendar-metrics
- sql-intermediate-value-offset-window
status: published
---

# Dựng dòng thời gian trạng thái và dữ liệu thiếu

## Từ nhiều ảnh chụp thành khoảng có hiệu lực

Bảng lịch sử có một dòng mỗi khách mỗi ngày quan sát. Với A, ngày 1 và 2 là bronze, ngày 3 là gold, ngày 4 lại bronze. Đầu ra muốn một dòng cho mỗi khoảng hiệu lực liên tục. Bronze xuất hiện hai khoảng riêng. Trước khi gộp, xác định ý nghĩa ngày bị thiếu. Bảng ảnh chụp đủ ngày cho phép suy ra ngày đổi. Với bảng thưa, chỉ có thể nói lần quan sát trước và lần quan sát sau cho hai giá trị khác nhau, hoặc nêu giả định giữ trạng thái đến lần có thông tin mới.

![Bronze lần thứ hai mở khoảng mới vì giữa hai lần có gold.](/images/lessons/sql-advanced-state-history.svg)

## LAG và LEAD

### Giữ ngày bắt đầu mỗi trạng thái rồi tìm ngày kết thúc

Trước hết đọc prior_tier cạnh tier. Giữ ngày đầu tiên và mọi ngày có thay đổi. `LEAD` lấy ngày bắt đầu của khoảng tiếp theo để làm mút phải. Hãy đọc bảng starts trước khi thêm `LEAD`. Kết quả có các mút [1,3), [3,4) và [4, ∞). Khi ghép với giao dịch đúng ngày 3, chỉ khoảng gold được chọn vì mút phải bị loại.

Các ảnh chụp dưới đây là dữ liệu giả định. Đọc từng dòng trước khi gộp. Với ngày 1, `prior_tier` trống vì không có hàng trước. Cờ mở khoảng tới từ quy tắc ngày đầu, nên vẫn đúng khi ngày đầu có hạng `NULL`. Sau đó bạn chỉ cần so hạng hiện tại với hạng trước.

| customer_id | day_no | tier | prior_tier | starts |
| --- | ---: | --- | --- | --- |
| A | 1 | bronze | NULL | true |
| A | 2 | bronze | bronze | false |
| A | 3 | gold | bronze | true |
| A | 4 | bronze | gold | true |

```sql
WITH snapshots(customer_id, day_no, tier) AS (
  VALUES ('A', 1, 'bronze'), ('A', 2, 'bronze'),
         ('A', 3, 'gold'), ('A', 4, 'bronze')
), compared AS (
  SELECT *, LAG(tier) OVER (PARTITION BY customer_id ORDER BY day_no) AS prior_tier,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY day_no) AS seq
  FROM snapshots
), starts AS (
  SELECT customer_id, day_no AS valid_from, tier FROM compared
  WHERE seq = 1 OR tier IS DISTINCT FROM prior_tier
)
SELECT *, LEAD(valid_from) OVER (PARTITION BY customer_id ORDER BY valid_from) AS valid_to
FROM starts ORDER BY customer_id, valid_from;
```

| customer_id | valid_from | tier | valid_to |
| --- | ---: | --- | ---: |
| A | 1 | bronze | 3 |
| A | 3 | gold | 4 |
| A | 4 | bronze | NULL |

Một giao dịch ngày 3 thỏa `day_no >= valid_from` và `day_no < valid_to` ở khoảng gold. `NULL` ở mút phải của khoảng cuối biểu thị chưa thấy lần đổi tiếp theo. Khi ghép, kiểm tra `valid_to IS NULL OR day_no < valid_to` cùng với cận dưới. Nếu đợi tới `LEAD` rồi mới bỏ ngày 2, ngày 2 đã được tính sai thành mút phải của khoảng bronze.

`GROUP BY` tier cho một khoảng bronze từ 1 đến 4 và che mất ngày gold. Với CDC, muốn dựng trạng thái mới nhất thì xếp theo thứ tự thay đổi, lấy dòng cuối cho mỗi khóa, **rồi** mới bỏ dòng xóa. Bỏ dòng xóa trước sẽ làm sống lại bản cũ. Với forward fill, tạo trục lịch rồi tìm lần đo thật gần nhất ở phía trước hoặc chính ngày đó, sau đó lấy giá trị ở lần đo. `MAX`(value) cộng dồn sẽ giữ số lớn nhất và sai khi lần đo mới nhất thấp hơn.

## Tự tạo lịch sử hạng có giá trị NULL

Trong Practice, đọc các dòng ở cấp khách–ngày và viết hạng ngày trước cạnh hạng hiện tại. Đánh dấu ngày đầu và những lần đổi hạng. Với hai ngày liền cùng NULL, chỉ đánh dấu ngày mở đầu giai đoạn. Sau khi lọc ra các mốc mở, xác định ngày kết thúc bằng mốc mở kế tiếp của cùng khách.

Lấy một giao dịch đúng vào ngày đổi hạng để kiểm tra đầu phải loại trừ. Sau đó thử [Lịch sử hạng hội viên theo snapshot ngày](/#/practice/interviews/cl-tier-history). Đề đó dùng các lần chạy hoàn tất làm mốc quan sát. Một khách vắng khỏi một snapshot hoàn tất làm đứt giai đoạn, khác với khách có mặt nhưng hạng NULL.

<!-- dc:exercise id="sql-advanced-state-history-ex1" -->
