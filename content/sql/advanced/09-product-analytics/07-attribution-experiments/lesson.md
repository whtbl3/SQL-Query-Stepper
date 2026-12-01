---
schema_version: 1
id: sql-advanced-attribution-experiments
title: "Attribution và đo tỷ lệ thí nghiệm"
description: "Một chiến dịch có hai kênh X và Y"
order: 7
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
- sql-advanced-ordered-funnel
- sql-intermediate-aggregate-window
status: published
---

# Attribution và đo tỷ lệ thí nghiệm

## Quy doanh thu và so sánh tỷ lệ dùng hai nhóm dữ liệu khác nhau

Một chiến dịch có hai kênh X và Y. Khách A chạm X rồi Y trước khi mua đơn 101 trị giá 90. X xuất hiện thêm lần nữa trước lần chạm Y. Khách B mua đơn 102 trị giá 60 mà không có lượt chạm hợp lệ. Bảng đơn có một dòng mỗi đơn, bảng lượt chạm có một dòng mỗi lần tiếp xúc. Báo cáo cần doanh thu phân bổ theo kênh nhưng phải cộng lại đúng 150.

![Đơn 101 chia cho hai kênh khác nhau. Đơn 102 giữ toàn bộ 60 trong nhóm chưa quy được nguồn.](/images/lessons/sql-advanced-attribution-experiments.svg)

## DISTINCT và COUNT OVER

### Chia giá trị đúng một lần trên mỗi đơn

Với last touch, xếp lượt chạm trong phạm vi từng đơn theo thời điểm giảm dần, phá hòa bằng touch_id. Y nhận 90. Với linear attribution theo kênh, trước khi chia cần một dòng mỗi cặp đơn/kênh. X và Y nhận 45. Nếu quy tắc chia theo từng lượt chạm, ba lượt nhận 30 một lượt, X nhận 60 tổng cộng. Hãy viết ra đơn vị trước khi chọn `DISTINCT`.

```sql
WITH orders(order_id, customer_id, order_t, amount) AS (
  VALUES (101, 'A', 9, 90), (102, 'B', 9, 60)
), touches(customer_id, t, channel) AS (
  VALUES ('A', 1, 'X'), ('A', 3, 'X'), ('A', 6, 'Y')
), paths AS (
  SELECT DISTINCT o.order_id, o.amount, t.channel
  FROM orders o LEFT JOIN touches t ON t.customer_id = o.customer_id AND t.t < o.order_t
), credits AS (
  SELECT COALESCE(channel, 'unattributed') AS channel,
         amount::numeric / COUNT(*) OVER (PARTITION BY order_id) AS credit
  FROM paths
)
SELECT channel, SUM(credit) AS revenue FROM credits GROUP BY channel ORDER BY channel;
```

## GROUP BY trên người được phân nhóm

### Tính mẫu số A/B từ bảng phân nhóm

Tỷ lệ thử nghiệm trả lời câu hỏi khác. Variant A có hai người được gán, một người mua hai lần. Variant B có ba người, hai người mua. Thu gọn kết quả mua về một cờ mỗi người rồi `LEFT JOIN` từ bảng assignment. A có 1/2 và B có 2/3. Nếu bắt đầu từ bảng giao dịch, những người không mua biến mất khỏi mẫu số. Nếu một người từng thấy cả hai variant, tìm người đó bằng `COUNT`(`DISTINCT` variant) > 1 theo experiment_id và user_id. Quyết định đánh dấu hay loại khỏi phân tích cần dựa trên thiết kế thử nghiệm.

## SUM và SUM(x × x) trong thí nghiệm

### Giữ người không mua khi chuẩn bị thống kê doanh thu

Với thí nghiệm theo tài khoản, đội phân tích cần một dòng mỗi variant với số tài khoản, tổng doanh thu và tổng bình phương doanh thu mỗi tài khoản. Ví dụ A có ba tài khoản với doanh thu 0, 20 và 40. Tổng là 60. Tổng bình phương là 0 + 400 + 1.600 = 2.000. Nếu tài khoản cuối đến từ hai giao dịch 10 và 30, bình phương từng giao dịch sẽ chỉ cộng 100 + 900 thay vì 1.600. Phải gom từ giao dịch về một dòng mỗi tài khoản trước.

Trước khi tổng hợp, dự đoán có ba dòng từ bảng phân nhóm sau LEFT JOIN và dùng COALESCE cho tài khoản không có giao dịch nếu chỉ số xem họ chi tiêu 0. Ở câu cuối, GROUP BY variant rồi lấy COUNT(*), SUM(revenue) và SUM(revenue * revenue). Từ ba giá trị này, phương sai mẫu là (2.000 − 60 × 60 / 3) / (3 − 1) = 400. Khi n dưới 2, phương sai mẫu chưa xác định.
