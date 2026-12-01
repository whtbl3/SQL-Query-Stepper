---
schema_version: 1
id: sql-advanced-growth-value
title: "Churn, tăng trưởng và doanh thu theo tuổi cohort"
description: "Một dịch vụ có A và B đang hoạt động tháng 1"
order: 4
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
- sql-advanced-cohort-retention
status: published
---

# Churn, tăng trưởng và doanh thu theo tuổi cohort

## Xác định ai công ty có thể mất ở đầu kỳ

Trong bài retention, ta cố định nhóm đăng ký trước rồi mới đếm ai quay lại. Ở đây vẫn giữ nguyên mẫu số trước khi ghép. Thay vì lấy người đăng ký cùng tháng, ta lấy những người **đang hoạt động ở đầu kỳ** để hỏi trong số họ ai đã rời đi.

Một dịch vụ có A và B đang hoạt động tháng 1. Tháng 2 có A và C. Người quản lý hỏi trong hai khách đầu kỳ thì mất mấy người. Mỗi dòng trong monthly_active là một người hoạt động trong một tháng đã chốt. A có cả hai tháng, B chỉ tháng 1, C chỉ tháng 2. Tháng 2 mất B, giữ A và có thêm C. Hai tháng cùng có hai người nhưng thay đổi tập thành viên.

![A được giữ, B rời nhóm đầu kỳ, C chỉ xuất hiện ở nhóm cuối kỳ.](/images/lessons/sql-advanced-growth-value.svg)

## LEFT JOIN và tập người đầu kỳ

### Đếm churn và phân biệt người mới với người quay lại

Giữ A và B làm bên trái, ghép trên cùng người vào tháng 2. C có thể giúp tổng người mới tăng nhưng không có cơ hội rời nhóm tháng 1. Dự đoán start_count = 2, lost_count = 1, churn = 50%. Muốn phân loại C là new hay resurrected, tìm tháng hoạt động sớm nhất của C trong lịch sử. Nếu đã hoạt động tháng 12, vắng tháng 1, rồi quay lại tháng 2 thì C là resurrected. Cuối phần này có truy vấn làm phép phân loại đó.

```sql
WITH monthly_active(user_id, active_month) AS (
  VALUES ('A', DATE '2026-01-01'), ('B', DATE '2026-01-01'),
         ('A', DATE '2026-02-01'), ('C', DATE '2026-02-01')
), opening AS (
  SELECT user_id FROM monthly_active WHERE active_month = DATE '2026-01-01'
), closing AS (
  SELECT user_id FROM monthly_active WHERE active_month = DATE '2026-02-01'
)
SELECT COUNT(*) AS start_count,
       COUNT(*) FILTER (WHERE c.user_id IS NULL) AS lost_count,
       ROUND(100.0 * COUNT(*) FILTER (WHERE c.user_id IS NULL)
             / NULLIF(COUNT(*), 0), 1) AS churn_pct
FROM opening o LEFT JOIN closing c USING (user_id);
```

### Tại sao C không được tính vào mẫu số?

Đọc C trong bảng giả định bên dưới. Người này xuất hiện ở tháng 2, nhưng báo cáo churn bắt đầu từ những người đã hoạt động tháng 1. Trong kết quả nối, một dòng là một người thuộc `opening`. B có hàng với phía đóng kỳ trống nên được tính vào số mất. C vắng mặt ở tập nối vì chưa hiện diện đầu kỳ.

| user_id | in_january | in_february | counted_as_lost |
| --- | --- | --- | --- |
| A | true | true | false |
| B | true | false | true |
| C | false | true | false |

| start_count | lost_count | churn_pct |
| ---: | ---: | ---: |
| 2 | 1 | 50.0 |

Tạm đổi tháng đầu sang tháng không có người. SELECT tổng hợp vẫn trả một hàng với số đầu kỳ và số mất đều 0. Lý do là một `SELECT` chỉ có hàm tổng hợp và không có `GROUP BY` coi toàn bộ input là một nhóm, nên luôn trả đúng một dòng, kể cả khi input rỗng. Tỷ lệ là `NULL` nhờ `NULLIF`, vì không có tập đầu kỳ để tính phần trăm. Trong dữ liệu sự kiện thô, hãy tạo một dòng mỗi người–tháng trước khi làm bước nối này, nếu không một người có nhiều event có thể được đếm lặp.

Nếu dùng `INNER JOIN`, B biến mất trước phép đếm, nên tỷ lệ thành 0/1. Cần giữ cả người đã rời đi để mẫu số tiếp tục đại diện cho hai người ở đầu kỳ.

### Phân loại người ở cuối kỳ

Churn bắt đầu từ tập đầu kỳ. Câu hỏi về người mới thì bắt đầu từ tập cuối kỳ, và mỗi người hoạt động tháng 2 thuộc một trong ba loại. Người có trong tập đầu kỳ là **retained**. Người vắng tháng 1 và có tháng hoạt động sớm nhất chính là tháng 2 là **new**. Người vắng tháng 1 nhưng đã từng hoạt động trước đó là **resurrected**. Để thấy đủ ba loại, dữ liệu dưới thêm D: hoạt động tháng 12, vắng tháng 1 rồi quay lại tháng 2. Tập đầu kỳ vẫn là A và B, nên kết quả churn ở trên không đổi.

`first_month` thu toàn bộ lịch sử về một dòng mỗi người bằng `MIN(active_month)`. `closing` đứng bên trái để giữ mọi người cuối kỳ, còn `LEFT JOIN` với `opening` cho biết ai đã có mặt đầu kỳ. `CASE` xét retained trước. A cũng có tháng sớm nhất trước tháng 2, nên nếu đặt nhánh đó sau, A sẽ bị xếp nhầm vào resurrected.

```sql runnable
WITH monthly_active(user_id, active_month) AS (
  VALUES ('A', DATE '2026-01-01'), ('B', DATE '2026-01-01'),
         ('A', DATE '2026-02-01'), ('C', DATE '2026-02-01'),
         ('D', DATE '2025-12-01'), ('D', DATE '2026-02-01')
), first_month AS (
  SELECT user_id, MIN(active_month) AS first_active_month
  FROM monthly_active GROUP BY user_id
), opening AS (
  SELECT user_id FROM monthly_active WHERE active_month = DATE '2026-01-01'
), closing AS (
  SELECT user_id FROM monthly_active WHERE active_month = DATE '2026-02-01'
)
SELECT c.user_id, f.first_active_month,
       CASE WHEN o.user_id IS NOT NULL THEN 'retained'
            WHEN f.first_active_month = DATE '2026-02-01' THEN 'new'
            ELSE 'resurrected'
       END AS closing_status
FROM closing AS c
JOIN first_month AS f ON f.user_id = c.user_id
LEFT JOIN opening AS o ON o.user_id = c.user_id
ORDER BY c.user_id;
```

| user_id | first_active_month | closing_status |
| --- | --- | --- |
| A | 2026-01-01 | retained |
| C | 2026-02-01 | new |
| D | 2025-12-01 | resurrected |

C là new vì tháng sớm nhất của C là tháng 2. D là resurrected vì lịch sử của D có tháng 12. Phép phân loại này chỉ đúng khi nguồn đủ dài về quá khứ. Nếu dữ liệu chỉ bắt đầu từ tháng 1, D sẽ bị xếp nhầm là new.

## Net Revenue Retention và Gross Revenue Retention

### Giữ nguyên tập khách rồi đo số tiền còn lại

Mỗi khách trong ví dụ giờ có thêm số tiền đóng trong tháng. A và B mỗi người đóng 100 tháng 1. Sang tháng 2, A tăng lên 130, B không còn đóng, còn C đóng 200. Doanh thu cả dịch vụ tăng từ 200 lên 330. Liệu nhóm A và B cũng tăng? Hãy mở lại tập khách đầu kỳ trước khi so doanh thu.

Nhánh `opening` lấy A và B cùng số tiền tháng 1. Khi `LEFT JOIN` sang tháng 2, A nhận 130 và B nhận `NULL` vì không có dòng tháng 2. Trong mẫu này, không có dòng mang nghĩa không có doanh thu, nên `COALESCE` đổi ô của B thành 0. C không đi vào bảng vì không có ở đầu kỳ.

Cột cuối của bảng thử một cách đếm khác. Với A, chỉ giữ tối đa số tiền tháng 1 là 100. Với B, giữ 0. Khi cộng cột này, doanh thu tăng thêm của A không bù cho khoản mất ở B.

| user_id | opening_revenue | closing_revenue | capped_closing_revenue |
| --- | ---: | ---: | ---: |
| A | 100 | 130 | 100 |
| B | 100 | 0 | 0 |

*Net revenue retention* (NRR) lấy `(130 + 0) / 200 = 65%`. *Gross revenue retention* (GRR) lấy `(100 + 0) / 200 = 50%`. Điểm khác nhau là ta xử lý 30 tiền tăng ở A trước khi cộng. Cả hai phép đo vẫn chia cho 200 của chính nhóm đầu kỳ.

```sql runnable
WITH monthly_revenue(user_id, revenue_month, revenue) AS (
    VALUES ('A', DATE '2026-01-01', 100), ('B', DATE '2026-01-01', 100),
           ('A', DATE '2026-02-01', 130), ('C', DATE '2026-02-01', 200)
), opening AS (
    SELECT user_id, revenue
    FROM monthly_revenue
    WHERE revenue_month = DATE '2026-01-01'
), paired AS (
    SELECT o.user_id, o.revenue AS opening_revenue,
           COALESCE(c.revenue, 0) AS closing_revenue
    FROM opening AS o
    LEFT JOIN monthly_revenue AS c
      ON c.user_id = o.user_id AND c.revenue_month = DATE '2026-02-01'
)
SELECT SUM(opening_revenue) AS opening_revenue,
       SUM(closing_revenue) AS closing_revenue,
       ROUND(100.0 * SUM(closing_revenue)
             / NULLIF(SUM(opening_revenue), 0), 1) AS nrr_pct,
       ROUND(100.0 * SUM(CASE WHEN closing_revenue > opening_revenue
                             THEN opening_revenue ELSE closing_revenue END)
             / NULLIF(SUM(opening_revenue), 0), 1) AS grr_pct
FROM paired;
```

| opening_revenue | closing_revenue | nrr_pct | grr_pct |
| ---: | ---: | ---: | ---: |
| 200 | 130 | 65.0 | 50.0 |

Để đọc tăng trưởng doanh thu toàn dịch vụ, cộng cả 200 của C trong tháng 2. Khi đó 330 lớn hơn 200, dù NRR của nhóm cũ chỉ là 65%. Hai số giải đáp hai câu hỏi về hai phạm vi khách khác nhau.

## Doanh thu cộng dồn theo tuổi cohort

### Giữ mẫu số ở mốc thu hút khách

Giả sử A và B chính là hai người gia nhập ở tháng 1. Đối với cohort này, tháng 1 là tuổi 0 và tháng 2 là tuổi 1. Ở tuổi 0 có 200 từ A và B. Ở tuổi 1 thêm 130 từ A. B vẫn thuộc nhóm ban đầu dù không có thêm giao dịch. C gia nhập sau, nên doanh thu của C không thuộc cohort tháng 1.

Tạo hai dòng tuổi đã quan sát bằng `months`, rồi dùng `CROSS JOIN` với hai thành viên ban đầu. Mỗi tuổi lúc này có hai ô, một của A và một của B. Ghép doanh thu vào các ô với `LEFT JOIN`. Ô tuổi 1 của B trống và vẫn được giữ. `by_age` tính tổng tiền từng tuổi và đếm cả hai thành viên.

Câu cuối dùng `SUM(...) OVER` để cộng từ tuổi đầu đến tuổi đang đọc. Ở tuổi 1, tổng đã quan sát là 330. Chia cho 2 cho ra 165 doanh thu trên mỗi người ban đầu (*observed LTV* đến tuổi 1). Nếu chỉ chia số tháng 2 cho người trả tiền tháng đó, ta nhận 130, một chỉ số có mẫu số và khoảng quan sát khác.

```sql runnable
WITH monthly_revenue(user_id, revenue_month, revenue) AS (
    VALUES ('A', DATE '2026-01-01', 100), ('B', DATE '2026-01-01', 100),
           ('A', DATE '2026-02-01', 130), ('C', DATE '2026-02-01', 200)
), opening AS (
    SELECT user_id, revenue
    FROM monthly_revenue
    WHERE revenue_month = DATE '2026-01-01'
), months(cohort_age, revenue_month) AS (
    VALUES (0, DATE '2026-01-01'), (1, DATE '2026-02-01')
), by_age AS (
    SELECT m.cohort_age, COUNT(*) AS cohort_size,
           COALESCE(SUM(r.revenue), 0) AS period_revenue
    FROM months AS m CROSS JOIN opening AS o
    LEFT JOIN monthly_revenue AS r
      ON r.user_id = o.user_id AND r.revenue_month = m.revenue_month
    GROUP BY m.cohort_age
)
SELECT cohort_age, cohort_size, period_revenue,
       SUM(period_revenue) OVER (
           ORDER BY cohort_age ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS cumulative_revenue,
       ROUND(SUM(period_revenue) OVER (
           ORDER BY cohort_age ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) / cohort_size, 2) AS observed_ltv
FROM by_age
ORDER BY cohort_age;
```

| cohort_age | cohort_size | period_revenue | cumulative_revenue | observed_ltv |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 2 | 200 | 200 | 100.00 |
| 1 | 2 | 130 | 330 | 165.00 |

Phép chia `/ cohort_size` giữ được phần lẻ là nhờ kiểu dữ liệu, không phải nhờ `ROUND`. Cột `revenue` có kiểu `integer`. `SUM` của `integer` trả `bigint`, nên `period_revenue` là `bigint`. `SUM(period_revenue) OVER (...)` cộng một cột `bigint` và trả `numeric`. Chia `numeric` cho `cohort_size`, một `bigint` từ `COUNT(*)`, là phép chia thập phân, nên 330 / 2 cho 165.00. Nếu chỉ có một tầng `SUM` trên cột `integer`, phép chia là `bigint / bigint` và PostgreSQL bỏ phần lẻ trước khi làm tròn. Với doanh thu 201 cho hai người, `ROUND(SUM(revenue) / COUNT(*), 2)` in 100.00 thay vì 100.50, sai mà vẫn trông như có hai chữ số thập phân. Viết `1.0 * SUM(...)` hoặc `SUM(...)::numeric` để phép chia không phụ thuộc vào kiểu của cột nguồn, giống `100.0 *` trong bài retention.

Khi so hai cohort, lấy cùng độ tuổi đã quan sát. Ở đây báo cáo chốt hết tháng 2 nên tháng 3 chưa có trong `months`. Nếu thêm tuổi 2 và điền 0 ngay, ta đã coi tháng chưa quan sát là tháng đã qua mà không có doanh thu.

## LTV dự phóng theo kênh

### Đặt AOV, tần suất và thời gian về cùng đơn vị

Giả sử kênh X có 3 khách, 6 đơn và 300 doanh thu trong một tháng, và mô hình dùng thời gian mua dự kiến 4 tháng. AOV là 300/6 = 50 tiền mỗi đơn. Tần suất là 6/3 = 2 đơn mỗi khách mỗi tháng. Nhân 50 × 2 × 4 cho 400 tiền trên mỗi khách trong cả thời gian dự kiến. Đây là một ước lượng theo giả định tần suất và giá trị đơn tiếp tục như đã đo. Nếu thời gian dự kiến dùng năm, cần đổi cùng đơn vị với tần suất trước khi nhân.

Khi viết truy vấn, tạo ba số đầu vào theo cùng cửa sổ và kênh, kiểm tra đơn hợp lệ, rồi ghép với bảng ước lượng lifespan có một dòng mỗi kênh. Đọc AOV và tần suất trước khi nhân để thấy lỗi mẫu số. Chia 300 cho ba khách đã cho 100 mỗi khách mỗi tháng. Nếu dùng 100 làm AOV rồi nhân tiếp với 2, số đơn đã được tính hai lần.

LTV theo kênh cho biết nên đầu tư ở đâu, nhưng một dòng mỗi kênh chưa cho biết phải gửi ưu đãi cho khách nào. Để chọn người nhận ở bài RFM, ta quay lại từng đơn rồi gom số lần mua, tổng tiền và lần mua gần nhất theo từng khách.
