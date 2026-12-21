---
schema_version: 1
id: sql-advanced-chapter-lab-49
title: "Lập báo cáo doanh số nhiều cấp"
description: "Hiển thị tổng vùng và tổng toàn bộ kể cả khi thiếu dữ liệu kênh bán."
order: 9
estimated_minutes: 10
time_breakdown:
  reading: 3
  practice: 7
  quiz: 0
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-49
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-chapter-lab-48
status: published
---

# Lập báo cáo doanh số nhiều cấp

Báo cáo cần số tiền theo vùng và kênh bán, tổng từng vùng và tổng toàn bộ. Một giao dịch chưa có thông tin kênh. Nếu chỉ nhìn cột `channel`, ta sẽ thấy `NULL` ở cả dòng thiếu dữ liệu lẫn dòng tổng vùng. Hai dòng này cần hai nhãn khác nhau.

## ROLLUP và GROUPING

### Phân biệt giá trị thiếu với dòng tổng

```sql
WITH sales(region, channel, amount) AS (
  VALUES ('North', 'web', 60), ('North', NULL, 40), ('South', 'web', 30)
)
SELECT
  CASE WHEN GROUPING(region) = 1 THEN 'ALL'
       ELSE region END AS region_label,
  CASE WHEN GROUPING(channel) = 1 THEN 'ALL'
       ELSE COALESCE(channel, 'UNKNOWN') END AS channel_label,
  SUM(amount) AS amount,
  GROUPING(region, channel) AS grouping_mask
FROM sales
GROUP BY ROLLUP (region, channel)
ORDER BY GROUPING(region, channel), region_label, channel_label;
```

Tìm hai dòng thuộc `North` có nhãn kênh `UNKNOWN` và `ALL`. Dòng thứ nhất mang số tiền 40 với mã nhóm 0 vì SQL vẫn đang gom theo kênh. Dòng thứ hai mang số tiền 100 với mã nhóm 1 vì kênh đã được bỏ khỏi cấp nhóm. Dòng tổng toàn bộ mang 130 và mã nhóm 3 vì cả vùng lẫn kênh đều được bỏ khỏi cấp nhóm.

![Hai dòng North đều có thể mang channel NULL trước khi gắn nhãn. Cờ nhóm giải thích NULL đó đến từ đâu.](/images/lessons/sql-advanced-49-chapter-lab.svg)

Nếu kế toán chỉ cần các dòng chi tiết và tổng toàn bộ, hãy đổi phần gom nhóm thành `GROUPING SETS ((region, channel), ())`. Chạy lại và kiểm tra rằng hai dòng tổng vùng biến mất, còn giao dịch thiếu kênh vẫn giữ số tiền 40.

**Kết quả trước khi đổi điều kiện**

| region_label | channel_label | amount | grouping_mask |
| --- | --- | --- | --- |
| North | UNKNOWN | 40 | 0 |
| North | web | 60 | 0 |
| South | web | 30 | 0 |
| North | ALL | 100 | 1 |
| South | ALL | 30 | 1 |
| ALL | ALL | 130 | 3 |

## GROUPING và đối chiếu tổng

### Nhận diện cấp của từng dòng trước khi trình bày

Viết đầu ra North trước khi chạy. North web là 60, North với kênh thiếu là 40, tổng North là 100. Nếu viết COALESCE(channel, 'ALL'), cả 40 và 100 đều được gắn ALL, dù chúng có ý nghĩa khác nhau. Đọc GROUPING(channel) trước. Nếu bằng 1, kênh đã rời khỏi cấp tổng. Nếu bằng 0, kênh vẫn là chiều của dòng và `NULL` đến từ nguồn.

Khi thay ROLLUP bằng `GROUPING SETS`, hãy xác định số dòng ở từng cấp rồi mới so tổng tiền. Bỏ tổng theo vùng vẫn phải giữ ba dòng chi tiết và tổng 130. Nếu 40 cũng biến mất, tìm bộ lọc đã bỏ dữ liệu `NULL` trước bước tổng hợp.
