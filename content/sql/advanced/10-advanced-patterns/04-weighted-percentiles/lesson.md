---
schema_version: 1
id: sql-advanced-weighted-percentiles
title: "Trung vị và percentile khi dữ liệu có tần suất"
description: "Một cửa hàng lưu bảng nén"
order: 4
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
- sql-intermediate-distribution-window
- sql-intermediate-aggregate-window
status: published
---

# Trung vị và percentile khi dữ liệu có tần suất

## Một dòng trong bảng tần suất có thể đại diện nhiều người

Một cửa hàng lưu bảng nén. Một đơn có 1 món, ba đơn có 2 món, và hai đơn có 5 món. Mỗi dòng là một mức số món kèm số đơn, không phải một đơn. Viết dãy bằng tay thành 1, 2, 2, 2, 5, 5. Tổng có 6 quan sát, hai vị trí giữa là 3 và 4. Cả hai là 2, nên median là 2.

![Mức hai món chiếm các vị trí 2 đến 4. Cả hai hạng giữa nằm trong cùng khoảng.](/images/lessons/sql-advanced-weighted-percentiles.svg)

## SUM OVER và MIN FILTER

### Xác định các vị trí đích qua số đếm cộng dồn

Xếp theo items rồi cộng dồn tần suất. Tập ends có cume bằng 1, 4, 6 và tổng n bằng 6. Tìm giá trị nhỏ nhất có cume đạt vị trí mong muốn. Đây là lý do dùng `MIN`(items) có `FILTER`. Công thức (n + 1) / 2 và (n + 2) / 2 dùng phép chia nguyên có chủ đích để chọn hai vị trí giữa, rồi đổi sang numeric trước khi lấy trung bình hai giá trị.

Đọc bảng giả định từ trên xuống sau khi sắp số món. Với mức 2 món, giá trị cộng dồn cũ là 1 và mới là 4, nên nó chiếm đúng ba vị trí 2, 3, 4. Trong `ends`, một hàng vẫn là một mức số món. Cột `n` giống nhau trên mọi dòng vì nó đếm tổng số đơn, không đếm số mức.

| items | n_orders | cume | n | covered_positions |
| ---: | ---: | ---: | ---: | --- |
| 1 | 1 | 1 | 6 | 1 |
| 2 | 3 | 4 | 6 | 2–4 |
| 5 | 2 | 6 | 6 | 5–6 |

```sql
WITH frequency(items, n_orders) AS (VALUES (1, 1), (2, 3), (5, 2)),
ends AS (
  SELECT items, SUM(n_orders) OVER (ORDER BY items) AS cume,
         SUM(n_orders) OVER () AS n
  FROM frequency
  WHERE n_orders > 0
)
SELECT (MIN(items) FILTER (WHERE cume >= (n + 1) / 2)
      + MIN(items) FILTER (WHERE cume >= (n + 2) / 2)) / 2.0 AS median
FROM ends;
```

| median |
| ---: |
| 2 |

Median của mẫu là 2. Một cách kiểm thử hữu ích là giữ nguyên các mức nhưng đổi số đơn thành 1, 1 và 2. Lúc ấy vị trí 2 là 2 và vị trí 3 là 5, nên median là 3.5, khác mức gần nhất theo định nghĩa discrete. Nếu mọi mức có tần suất 0, lọc trước khi cộng dồn để không còn hạng nào. `MIN` trên tập rỗng trả `NULL`. Trong dữ liệu thật, tần suất âm báo lỗi nguồn và cần kiểm tra riêng trước khi tính.

Nếu dùng AVG(items) trên ba dòng nén, ta cho các mức 1, 2 và 5 trọng số bằng nhau. Trung bình thật là (1 × 1 + 2 × 3 + 5 × 2) / 6 = 17/6. Median và mean cũng trả lời hai câu khác nhau. Percentile gần nhất dùng vị trí CEIL(p × n), còn percentile_cont có thể nội suy giữa các giá trị. Với trung vị trượt, xác định từng cửa sổ và các quan sát trong cửa sổ trước, rồi tính median trên tập đó.

## Tự tính trung vị từ nhiều bản đếm

Trong Practice, xác định cửa hàng nào có nhiều bản đếm cho cùng số món. Gom chúng trước để còn một dòng mỗi cửa hàng và mức số món. Xếp mức theo số món, cộng dồn tần suất rồi tìm thủ công hai vị trí giữa của cửa hàng 1. Đến lúc ấy mới đổi sang kết quả một dòng mỗi cửa hàng.

Thử một số lượng đơn lẻ và một cửa hàng có tổng tần suất 0. Với số lẻ, hai vị trí giữa trùng nhau. Với tổng 0, không tồn tại vị trí nào để lấy trung vị. Nếu thư viện Interview có sp-median-03, dùng cách đánh dấu vị trí cộng dồn để giải bài tần suất mà không bung một dòng cho mỗi đơn.

<!-- dc:exercise id="sql-advanced-weighted-percentiles-ex1" -->
