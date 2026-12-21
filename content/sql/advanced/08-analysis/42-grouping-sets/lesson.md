---
schema_version: 1
id: sql-advanced-grouping-sets
title: GROUPING SETS, CUBE và NULL của dòng tổng
description: Chọn chính xác các lát cắt cần phân tích và gắn nhãn cấp tổng mà không
  nhập nhằng với dữ liệu thiếu.
order: 2
estimated_minutes: 22
time_breakdown:
  reading: 20
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-42
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-rollup
status: published
---

# GROUPING SETS, CUBE và NULL của dòng tổng

Báo cáo mới cần tổng theo khu vực, tổng theo kênh và một tổng chung. Hãy liệt kê ba cấp trước khi đọc SQL. Một khu vực trong dữ liệu còn thiếu tên, vì vậy sau khi tính ta cũng phải biết ô `NULL` nào là dữ liệu gốc và ô nào xuất hiện do gộp toàn bộ.

## GROUPING SETS

### Giữ ba cấp tổng cần cho báo cáo

Đánh dấu hàng có số tiền 5 ở kênh `web` và khu vực chưa biết. Hàng này cần đóng góp vào một tổng theo khu vực, một tổng theo kênh và tổng chung. Chú ý cột `region` trông ra sao ở mỗi cấp.

```sql
WITH sales(region, channel, amount) AS (
    VALUES ('North', 'web', 10), ('North', 'store', 20),
           (NULL, 'web', 5)
)
SELECT CASE
         WHEN GROUPING(region) = 1 THEN 'All regions'
         WHEN region IS NULL THEN 'Unknown region'
         ELSE region
       END AS region_label,
       channel, SUM(amount) AS revenue,
       GROUPING(region) AS region_total,
       GROUPING(channel) AS channel_total
FROM sales
GROUP BY GROUPING SETS ((region), (channel), ())
ORDER BY region_total, region_label, channel_total, channel;
```

| region_label | channel | revenue | region_total | channel_total |
| --- | --- | ---: | ---: | ---: |
| North | NULL | 30 | 0 | 1 |
| Unknown region | NULL | 5 | 0 | 1 |
| All regions | store | 20 | 1 | 0 |
| All regions | web | 15 | 1 | 0 |
| All regions | NULL | 35 | 1 | 1 |

So dòng `Unknown region` với dòng tổng 35. Cả hai có `channel = NULL`, nhưng cặp cờ khác nhau. Nhờ đọc cấp từ cặp cờ, ứng dụng có thể phân biệt vùng chưa được ghi với báo cáo đã gộp mọi vùng, kể cả khi nhãn hiển thị đổi ngôn ngữ.

Ở cấp `(region)`, hàng 5 vào nhóm khu vực chưa biết. Vì cột vẫn được dùng làm khóa nhóm, `GROUPING(region)` là 0 và nhãn là `Unknown region`. Ở cấp `(channel)`, nó cộng với 10 của North để ra tổng `web` là 15. Lúc này bỏ chiều khu vực nên cờ bằng 1 và nhãn là `All regions`. Ở cấp `()`, cả ba số tiền được cộng để ra 35.

![Hai chiều được tổng hợp độc lập. Mỗi dòng chọn đúng một grouping set; không có cấp chi tiết theo cặp.](/images/lessons/sql-advanced-42-grouping-sets.svg)

Hai cấp đầu đều có thể để trống một ô trong kết quả, nên dùng cờ `GROUPING` trước khi kiểm tra `IS NULL`. Một ô trống từ nguồn và một ô trống do bỏ chiều phân tích dẫn người đọc đến hai cách hiểu khác nhau.

## CUBE có bao nhiêu cấp?

CUBE(a, b) tạo (a,b), (a), (b), (). Với n chiều độc lập, số tổ hợp cấp là 2 mũ n. Đây là số grouping sets, không phải số dòng cuối: mỗi set còn có các nhóm giá trị thực tế. Nhiều chiều có thể tạo một đầu ra lớn và khó đọc nếu người dùng không cần mọi lát cắt.

Với North có web 10 và store 20, CUBE(region, channel) thêm hai dòng chi tiết (North, web, 10) và (North, store, 20) so với ba cấp được chọn ở ví dụ trên. Khi xuất một báo cáo chỉ hỏi tổng vùng và tổng kênh, hai dòng chi tiết này là cấp ngoài yêu cầu. Viết ra bốn tập (region, channel), (region), (channel) và () trước khi chọn CUBE.

## Một nhãn tổng là dữ liệu trình bày

Đừng dùng string 'All regions' làm dấu hiệu kỹ thuật duy nhất vì dữ liệu thật cũng có thể có cùng text. Giữ cờ GROUPING hoặc một cột level riêng để xử lý phía sau. Nhãn giúp người đọc; cờ cấp giúp chương trình phân biệt chắc chắn.

Trong dữ liệu mẫu, giao dịch 5 có vùng `NULL` và vẫn thuộc cấp (region). Nếu thay mọi region `NULL` bằng 'All regions', nó nhận cùng nhãn với dòng tổng 35. Kiểm tra `GROUPING`(region) trước. Dòng 5 có cờ 0 nên gắn 'Unknown region'. Dòng 35 ở tập () có cờ 1 nên mới gắn 'All regions'.

## GROUPING SETS so với CUBE

### Chọn đúng những lát cắt cần báo cáo

Viết ba câu hỏi nghiệp vụ ở đây. Bao nhiêu theo vùng? Bao nhiêu theo kênh? Tổng cả hai là bao nhiêu? Từ đó viết các tập (region), (channel) và (). Với North, hai giao dịch 10 và 20 ra 30. Ở tập theo kênh, web nhận 10 ở North cộng 5 vùng thiếu thành 15. Ở tổng chung, tất cả là 35. Kiểm tra cấp theo kênh trước khi hiển thị nhãn tổng.

Đổi sang CUBE(region, channel) còn có thêm cấp chi tiết theo cặp. Nếu dùng ROLLUP(region, channel), thay vào đó sẽ có chi tiết và tổng theo vùng, thiếu tổng theo kênh. Đặt hai yêu cầu cạnh nhau và viết ra danh sách tập gom trước khi chọn cú pháp. Với vùng `NULL`, dùng GROUPING(region) để phân biệt dòng chưa rõ vùng với dòng đang gộp mọi vùng.

## Ghi nhớ

Chọn GROUPING SETS theo các câu hỏi báo cáo, dùng CUBE khi mọi tổ hợp thật sự có ích và giữ NULL của dữ liệu riêng với NULL của cấu trúc tổng hợp.

## Đọc thêm

[PostgreSQL 16: Queries](https://www.postgresql.org/docs/16/queries.html)
