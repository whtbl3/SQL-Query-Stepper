---
schema_version: 1
id: sql-advanced-recursive-state
title: "Tính trạng thái lặp bằng CTE đệ quy"
description: "Cửa hàng có năm ngày với doanh thu tăng thêm nếu chạy khuyến mãi là 4, 9, 4, 7 và 3"
order: 6
estimated_minutes: 24
time_breakdown:
  reading: 22
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-recursive-cte
- sql-advanced-graph-traversal
status: published
---

# Tính trạng thái lặp bằng CTE đệ quy

## Khi đáp án ở dòng sau phụ thuộc vào phép tính ở dòng trước

Cửa hàng có năm ngày với doanh thu tăng thêm nếu chạy khuyến mãi là 4, 9, 4, 7 và 3. Không chạy hai ngày liền nhau. Báo cáo cần mức tăng tối đa. Nếu chọn ngày 2 và 4, được 16. Chọn ngày 1, 3 và 5 chỉ được 11. Ta cần biết cách chọn cho dãy dài mà không thử tay mọi lịch.

![Mỗi dòng giữ hai đáp án tính đến ngày đó. Ngày 4 được chọn trên đường 16. Ngày 5 được bỏ để giữ 16.](/images/lessons/sql-advanced-recursive-state.svg)

## WITH RECURSIVE và GREATEST

### Giữ hai trạng thái đủ để quyết định ngày kế tiếp

Nếu bỏ ngày hiện tại, lịch hôm qua có thể đã chọn hoặc đã bỏ hôm qua. Lấy giá trị lớn hơn. Nếu chọn ngày hiện tại, lịch hôm qua phải ở trạng thái bỏ, rồi cộng lợi ích hôm nay. Hãy tính tay tới ngày 3. Trạng thái skip là 9 từ chọn ngày 2. Trạng thái take là 4 từ ngày 1 cộng 4 ngày 3, bằng 8. Hai giá trị này đủ để tính ngày 4.

```sql
WITH RECURSIVE gains(day_no, gain) AS (
  VALUES (1, 4), (2, 9), (3, 4), (4, 7), (5, 3)
), states(day_no, skip_value, take_value) AS (
  SELECT 1, 0, gain FROM gains WHERE day_no = 1
  UNION ALL
  SELECT g.day_no, GREATEST(s.skip_value, s.take_value), s.skip_value + g.gain
  FROM states s JOIN gains g ON g.day_no = s.day_no + 1
)
SELECT day_no, GREATEST(skip_value, take_value) AS best_so_far
FROM states ORDER BY day_no;
```

Đọc cả hai cột trạng thái trước khi xem đáp án cuối 16. Ví dụ cần ngày đánh số liên tiếp, có thể tạo thứ tự bằng `ROW_NUMBER` từ ngày thật khi “liền nhau” nghĩa là hai dòng liên tiếp. Nếu chọn hai ngày có lợi ích lớn nhất mà không kiểm tra lịch, chúng có thể liền nhau. Một bài toán khác như voucher vẫn dùng suy nghĩ này, nhưng trạng thái là giá trị còn lại hoặc đã đạt và số voucher, không phải ngày. Với exponential smoothing, giá trị mượt ở ngày sau dùng giá trị **đã làm mượt** của hôm qua. `LAG` của số gốc chỉ trả số đo hôm qua và chưa đủ.

## Trạng thái cho mệnh giá và sức chứa

### Đổi thông tin mang theo mà vẫn dùng cùng cách suy luận

Với voucher mệnh giá 1, 3 và 4, thanh toán 6 cần ít voucher nhất. Nếu luôn lấy mệnh giá lớn nhất, được 4 + 1 + 1, mất ba voucher. Hai voucher 3 tốt hơn. Đặt trạng thái là số tiền đã đạt và số voucher đã dùng. Bắt đầu (0, 0), mỗi lượt cộng một mệnh giá nhưng không vượt 6. Đọc riêng các trạng thái đạt 6 rồi chọn số voucher nhỏ nhất. Mệnh giá phải dương để dãy tiến lên và cần giới hạn theo số tiền đích.

Với ba món (khối lượng, giá trị) lần lượt (2, 6), (3, 7), (4, 8) và túi chứa 5, đi từng món theo ID. Mỗi trạng thái cần vị trí món tiếp theo, khối lượng đã dùng và giá trị. Tạo nhánh lấy hoặc bỏ, cả hai đều tiến tới món kế tiếp. Lấy nếu tổng khối lượng không vượt 5. Đáp án 13 từ hai món đầu. Nếu sau khi lấy vẫn giữ cùng vị trí, thuật toán cho dùng một món nhiều lần và có thể trả kết quả ngoài ràng buộc. Với đầu vào lớn, cần thu gọn các trạng thái có cùng vị trí và sức chứa, giữ giá trị tốt nhất cho mỗi trạng thái.

Với voucher, UNION có thể bỏ trạng thái có cùng số tiền và số voucher. Giữ cả hai cột vì cùng số tiền nhưng dùng hai hoặc ba voucher là hai chất lượng lời giải khác nhau. Thử SELECT các dòng amount = 6 trước MIN.

```sql
WITH RECURSIVE denominations(value) AS (VALUES (1), (3), (4)),
states(amount, used) AS (
  SELECT 0, 0
  UNION
  SELECT s.amount + d.value, s.used + 1
  FROM states s CROSS JOIN denominations d
  WHERE s.amount + d.value <= 6
)
SELECT MIN(used) AS vouchers FROM states WHERE amount = 6;
```

Với túi, tạo hai lựa chọn 0 và 1 cho mỗi món. Nhánh bỏ thêm 0 vào cả khối lượng và giá trị. Nhánh lấy phải được lọc theo sức chứa. Mỗi bước tăng processed để món trước không xuất hiện lại. Trước khi chọn MAX, xem riêng các trạng thái cuối với khối lượng đúng 5 và xác nhận mức 13.

```sql
WITH RECURSIVE items(id, weight, value) AS (VALUES (1, 2, 6), (2, 3, 7), (3, 4, 8)),
choices(take) AS (VALUES (0), (1)),
states(processed, weight_used, value_got) AS (
  SELECT 0, 0, 0
  UNION
  SELECT i.id, s.weight_used + c.take * i.weight, s.value_got + c.take * i.value
  FROM states s JOIN items i ON i.id = s.processed + 1
  CROSS JOIN choices c
  WHERE s.weight_used + c.take * i.weight <= 5
)
SELECT MAX(value_got) AS best_value FROM states WHERE processed = 3;
```

| processed | states (weight_used, value_got) |
| ---: | --- |
| 0 | (0, 0) |
| 1 | (0, 0), (2, 6) |
| 2 | (0, 0), (2, 6), (3, 7), (5, 13) |
| 3 | (0, 0), (2, 6), (3, 7), (4, 8), (5, 13) |

Ở bước 2, trạng thái (5, 13) đã lấy cả hai món đầu. Sang bước 3, nhánh lấy món 3 bị loại vì khối lượng thành 9, còn nhánh bỏ vẫn giữ (5, 13). Món thứ ba chỉ tạo được trạng thái (4, 8) từ nhánh chưa lấy món nào. Hãy xem bảng trạng thái để kiểm tra cả khả năng **bỏ một món**. Nếu bỏ nhánh đó, kết quả tối ưu cũng có thể biến mất. Kết quả cuối là 13. Số trạng thái có thể tăng rất nhanh nên chỉ dùng ví dụ này để kiểm tra logic trên tập nhỏ.
