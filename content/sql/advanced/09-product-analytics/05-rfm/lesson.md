---
schema_version: 1
id: sql-advanced-rfm
title: "Chấm điểm và phân nhóm khách bằng RFM"
description: "Marketing cần tìm khách từng mua nhiều nhưng đã lâu chưa quay lại, tại ngày 01-07-2026"
order: 5
estimated_minutes: 39
time_breakdown:
  reading: 24
  practice: 13
  quiz: 2
dataset_id: sales_orders_v1
tables_used: [orders]
columns_used:
  orders: [order_id, customer_id, ordered_at, status, total]
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-basic-ham-tong-hop
- sql-intermediate-distribution-window
status: published
---

# Chấm điểm và phân nhóm khách bằng RFM

## Từ tổng hợp đơn hàng đến phân nhóm khách

Bạn đã dùng `GROUP BY` để tính số đơn và doanh thu theo khách. Khi Chalkline Store chuẩn bị một chiến dịch giữ chân, hai tổng đó chỉ trả lời được ai từng mua nhiều. Một người đã mua ba lần rồi biến mất hai tháng và một người mua ba lần đến tận hôm qua cần được nhìn khác nhau. Ta bổ sung **Recency** (R), số ngày từ lần đặt gần nhất đến ngày tham chiếu. Số đơn là **Frequency** (F) và giá trị mua cộng lại là **Monetary** (M).

Đội marketing muốn một bảng có đúng một dòng mỗi khách để lọc danh sách gửi ưu đãi. Hãy giữ mục tiêu ấy trong đầu khi đọc dữ liệu. Bảng nguồn có một dòng mỗi đơn, nên ta cần chọn đúng các đơn rồi mới thu lại thành một dòng mỗi khách. Các chỉ số thô sẽ cho bạn biết khách đã mua ra sao. Từ đó ta mới tính điểm, rồi đặt nhãn.
## Orders và điều kiện của chiến dịch

Nhóm marketing muốn phân loại khách đã mua để quyết định ai nên nhận ưu đãi giữ chân. Ta dùng một lát cắt minh họa của Chalkline Store với ngày và tiền đã rút gọn. Bảng thật `orders` có một dòng mỗi `order_id`, lưu ngày giờ ở `ordered_at` và giá trị đơn ở `total` (USD). Trong ví dụ, các ngày dưới đây là ngày UTC của `ordered_at`.

| order_id | customer_id | order_day | status | total (USD) |
| ---: | ---: | --- | --- | ---: |
| 101 | 1 | 2026-06-14 | completed | 20 |
| 102 | 1 | 2026-06-28 | completed | 40 |
| 103 | 1 | 2026-07-03 | cancelled | 900 |
| 104 | 2 | 2026-06-15 | completed | 25 |
| 105 | 2 | 2026-06-28 | completed | 35 |
| 106 | 3 | 2026-05-01 | completed | 10 |
| 107 | 3 | 2026-06-01 | completed | 10 |
| 108 | 3 | 2026-06-29 | completed | 10 |
| 109 | 4 | 2026-05-30 | completed | 90 |
| 110 | 5 | 2026-04-04 | completed | 10 |
| 111 | 5 | 2026-06-18 | completed | 20 |
| 112 | 5 | 2026-06-30 | completed | 70 |
| 113 | 6 | 2026-06-25 | cancelled | 200 |

Ở đây Monetary là tổng giá trị đơn đủ điều kiện theo `orders.total`, trước hoàn tiền. Chiến dịch dùng ngưỡng cố định ở cuối bài đặt điều kiện trên tiền sau hoàn trả. Dữ liệu nhỏ ở đó coi cột `amount` là giá trị đơn sau hoàn trả, nên SQL chỉ cộng `amount`. Nếu nghiệp vụ của bạn dùng tiền thực thu, hãy tổng hợp `payments` đã thành công theo `order_id`: cộng giao dịch thu tiền, trừ giao dịch hoàn tiền và xử lý đơn chưa thu tiền theo chính sách báo cáo. Chỉ ghép kết quả một dòng mỗi đơn với `orders`. Nếu ghép từng giao dịch thanh toán hoặc từng mặt hàng vào trước khi đếm, một đơn có hai dòng ghép sẽ bị đếm hai lần.

### Từ `ordered_at` đến `order_day`

Cột `order_day` trong ví dụ đã có kiểu `date`. Trên bảng thật, `ordered_at` có kiểu `timestamptz`, một thời điểm tuyệt đối mà ngày của nó tùy vào múi giờ dùng để đọc. Bài này lấy ngày theo UTC bằng `(ordered_at AT TIME ZONE 'UTC')::date`. `AT TIME ZONE 'UTC'` trả giờ đồng hồ ở UTC dưới dạng `timestamp`, rồi `::date` bỏ phần giờ. Nếu viết thẳng `ordered_at::date`, PostgreSQL đổi theo TimeZone của phiên, nên kết quả có thể khác giữa các máy chủ hoặc công cụ.

Khi lọc một kỳ trên cột thời điểm, dùng hai mốc nửa mở: `ordered_at >= TIMESTAMPTZ '2026-06-01 00:00:00+00' AND ordered_at < TIMESTAMPTZ '2026-07-01 00:00:00+00'`. Mốc dưới được tính, mốc trên thì không, nên một đơn đúng nửa đêm 01-07 thuộc kỳ sau. Phần `+00` đặt mốc ở nửa đêm UTC. Thiếu phần này, chuỗi được hiểu theo TimeZone của phiên. Cách viết `<= '2026-06-30 23:59:59'` bỏ sót đơn trong giây cuối có phần lẻ của giây.

Ba đơn dưới nằm sát ranh giới. Trước khi chạy, đoán ngày UTC của đơn 202, được ghi theo giờ UTC+7.

```sql runnable
WITH orders(order_id, ordered_at) AS (
  VALUES (201, TIMESTAMPTZ '2026-06-30 23:30:00+00'),
         (202, TIMESTAMPTZ '2026-07-01 06:00:00+07'),
         (203, TIMESTAMPTZ '2026-07-01 00:00:00+00')
)
SELECT order_id,
       ordered_at AT TIME ZONE 'UTC' AS utc_time,
       (ordered_at AT TIME ZONE 'UTC')::date AS order_day,
       ordered_at >= TIMESTAMPTZ '2026-06-01 00:00:00+00'
         AND ordered_at < TIMESTAMPTZ '2026-07-01 00:00:00+00' AS in_june_utc,
       DATE '2026-07-01' - (ordered_at AT TIME ZONE 'UTC')::date AS days_before_cutoff
FROM orders
ORDER BY order_id;
```

| order_id | utc_time | order_day | in_june_utc | days_before_cutoff |
| ---: | --- | --- | --- | ---: |
| 201 | 2026-06-30 23:30:00 | 2026-06-30 | true | 1 |
| 202 | 2026-06-30 23:00:00 | 2026-06-30 | true | 1 |
| 203 | 2026-07-01 00:00:00 | 2026-07-01 | false | 0 |

Đơn 202 ghi 06:00 ngày 01-07 theo UTC+7, tức 23:00 ngày 30-06 theo UTC, nên vẫn thuộc tháng 6. Đơn 203 đúng nửa đêm UTC nên nằm ngoài kỳ. Cột cuối trừ hai giá trị `date` và trả số ngày kiểu `integer`. Trừ hai giá trị `timestamptz` thì PostgreSQL trả `interval`, ví dụ `3 days 05:00:00`, nên hãy đổi sang ngày trước khi trừ. Bài tập Practice trên Chalkline Store cần đúng hai thao tác này: lọc kỳ bằng hai mốc `+00` và lấy ngày UTC của lần đặt gần nhất.

### Eligible orders

Giữ đơn `completed` có mã khách. Với bảng thật, đơn khách vãng lai có thể mang `customer_id IS NULL`. Các đơn đó nằm ngoài chiến dịch gửi ưu đãi theo từng khách. Kết quả vẫn có **một dòng mỗi đơn đủ điều kiện**. Đơn 103 bị loại dù mới hơn đơn 102 của cùng khách. Nếu chọn ngày lớn nhất trước khi lọc, đơn 103 có thể làm khách 1 trông vừa mua hoặc đẩy ngày tham chiếu của mọi khách tới sai mốc.

Chạy truy vấn ngắn này trước. Bạn sẽ thấy 11 dòng đủ điều kiện. Dùng `order_id` để kiểm tra chính xác hai đơn đã mất.

```sql runnable
WITH orders(order_id, customer_id, order_day, status, total) AS (
  VALUES (101, 1, DATE '2026-06-14', 'completed', 20),
         (102, 1, DATE '2026-06-28', 'completed', 40),
         (103, 1, DATE '2026-07-03', 'cancelled', 900),
         (104, 2, DATE '2026-06-15', 'completed', 25),
         (105, 2, DATE '2026-06-28', 'completed', 35),
         (106, 3, DATE '2026-05-01', 'completed', 10),
         (107, 3, DATE '2026-06-01', 'completed', 10),
         (108, 3, DATE '2026-06-29', 'completed', 10),
         (109, 4, DATE '2026-05-30', 'completed', 90),
         (110, 5, DATE '2026-04-04', 'completed', 10),
         (111, 5, DATE '2026-06-18', 'completed', 20),
         (112, 5, DATE '2026-06-30', 'completed', 70),
         (113, 6, DATE '2026-06-25', 'cancelled', 200)
)
SELECT order_id, customer_id, order_day, total
FROM orders
WHERE status = 'completed' AND customer_id IS NOT NULL
ORDER BY order_id;
```

| order_id | customer_id | order_day | total |
| ---: | ---: | --- | ---: |
| 101 | 1 | 2026-06-14 | 20 |
| 102 | 1 | 2026-06-28 | 40 |
| 104 | 2 | 2026-06-15 | 25 |
| 105 | 2 | 2026-06-28 | 35 |
| 106 | 3 | 2026-05-01 | 10 |
| 107 | 3 | 2026-06-01 | 10 |
| 108 | 3 | 2026-06-29 | 10 |
| 109 | 4 | 2026-05-30 | 90 |
| 110 | 5 | 2026-04-04 | 10 |
| 111 | 5 | 2026-06-18 | 20 |
| 112 | 5 | 2026-06-30 | 70 |

## As-of date và Raw RFM

Ngày tham chiếu là ngày ta đứng tại đó để đo khách đã vắng bao lâu. Mốc cố định như `DATE '2026-07-01'` phù hợp khi cần chạy lại cùng một kỳ báo cáo. Hãy ghi rõ biên: ví dụ dùng ngưỡng cố định ở cuối bài dùng các ngày **trước** ngày chốt. Mốc động trong ví dụ dưới đây là **ngày sau ngày mua lớn nhất trong tập đơn đủ điều kiện**. Toàn bộ đơn đủ điều kiện trong lần chạy đều nằm trước mốc này. Nếu dữ liệu tiếp nhận một đơn hoàn tất mới hơn, lần chạy sau sẽ dịch mốc.

Đặt 11 dòng vừa lọc vào CTE `eligible_orders`. Biểu thức dưới đây đọc chính tập đó và thu về một dòng. Phép cộng `1` trên kiểu `date` dịch sang ngày kế tiếp.

```sql
SELECT MAX(order_day) AS latest_eligible_day,
         MAX(order_day) + 1 AS as_of_date
  FROM eligible_orders;
```

| latest_eligible_day | as_of_date |
| --- | --- |
| 2026-06-30 | 2026-07-01 |

Bảng lọc đã bỏ hai đơn hủy nhưng vẫn giữ nguyên grain theo đơn. Đơn 112 ngày 30-06 là dòng mới nhất trong bảng đó, nên ngày mốc là 01-07. Bảng mốc có **một dòng cho cả lần chấm điểm**. Ghép nó với mỗi đơn để mọi khách dùng chung mốc. Nếu không có đơn đủ điều kiện, `MAX(order_day)` và ngày tham chiếu động đều là `NULL`, và không có dòng khách để chấm điểm. Với báo cáo phải hiện cả khách chưa từng mua, hãy bắt đầu từ `customers` và ghép kết quả theo khách, giữ R là `NULL` và đặt F, M bằng 0 nếu đó là quy ước báo cáo.

### Raw RFM

Bây giờ mỗi đơn đã dùng chung ngày 01-07. Ta mới đổi grain, vì bảng mà marketing cần chỉ có một dòng cho mỗi khách. `GROUP BY customer_id` gom nhiều đơn của cùng khách. R là ngày tham chiếu trừ ngày đặt gần nhất, một phép trừ `date - date` cho số ngày nguyên. F là `COUNT(*)` vì mỗi dòng đang là một đơn, còn M là `SUM(total)` theo định nghĩa vừa chốt. Với khách 1, lấy ngày 28-06 để ra 3 ngày, đếm hai đơn và cộng 20 + 40 = 60. Khách 6 không có dòng raw vì đơn duy nhất bị loại.

Đặt ngày mốc vào `cutoff`. `CROSS JOIN` với bảng một dòng đưa ngày chốt vào từng đơn, nên không nhân số đơn. `GROUP BY` mới gom đơn của từng khách.

```sql
SELECT o.customer_id, MAX(o.order_day) AS last_order_day,
         c.as_of_date - MAX(o.order_day) AS recency_days,
         COUNT(*) AS frequency, SUM(o.total) AS monetary
  FROM eligible_orders o
  CROSS JOIN cutoff c
  GROUP BY o.customer_id, c.as_of_date;
```

| customer_id | last_order_day | recency_days | frequency | monetary |
| ---: | --- | ---: | ---: | ---: |
| 1 | 2026-06-28 | 3 | 2 | 60 |
| 2 | 2026-06-28 | 3 | 2 | 60 |
| 3 | 2026-06-29 | 2 | 3 | 30 |
| 4 | 2026-05-30 | 32 | 1 | 90 |
| 5 | 2026-06-30 | 1 | 3 | 100 |

## NTILE(3) và CASE WHEN

Từ bảng raw, ta thấy khách 3 mua nhiều hơn khách 1 nhưng chi ít hơn. Một thứ tự duy nhất sẽ che mất khác biệt ấy. Ta giữ ba thứ tự độc lập để có thể nói một khách thuộc nhóm nào trên từng chỉ số. Theo quy ước của bài Practice **RFM scoring**, điểm cao hơn nghĩa là tốt hơn. `NTILE(3)` đánh số nhóm theo thứ tự đã sắp xếp, bắt đầu từ 1. Vì thế R sắp **giảm dần** (vắng lâu đến mua gần), còn F và M sắp **tăng dần** (mua ít đến nhiều, chi ít đến nhiều). Cả ba thứ tự thêm `customer_id ASC` để khách bằng chỉ số có vị trí xác định khi chạy lại. Với năm khách, ba nhóm lần lượt có 2, 2 và 1 dòng.

| Chỉ số | Nhóm 1 | Nhóm 2 | Nhóm 3 |
| --- | --- | --- | --- |
| R | 4, 1 | 2, 3 | 5 |
| F | 4, 1 | 2, 3 | 5 |
| M | 3, 1 | 2, 4 | 5 |

Khách 1 và 2 có cùng cả ba chỉ số thô nhưng nằm hai bên ranh giới nhóm. Mã khách chỉ giúp xếp thứ tự ổn định giữa các dòng đồng hạng. Nếu nghiệp vụ buộc các giá trị bằng nhau nhận cùng điểm, dùng ngưỡng dựa trên giá trị. Khách 3 mua ba lần với tổng giá trị 30, vì thế F và M rơi vào hai nhóm khác nhau. Điểm vẫn ở **grain một dòng mỗi khách**.

Đọc `raw_rfm` một lần, rồi đặt ba thứ tự cửa sổ bên cạnh nhau. Bảng điểm bên dưới là cùng năm khách, vẫn sắp theo mã để tra lại bảng chỉ số thô.

```sql
SELECT customer_id,
         NTILE(3) OVER (ORDER BY recency_days DESC, customer_id ASC) AS r_score,
         NTILE(3) OVER (ORDER BY frequency ASC, customer_id ASC) AS f_score,
         NTILE(3) OVER (ORDER BY monetary ASC, customer_id ASC) AS m_score
  FROM raw_rfm;
```

| customer_id | r_score | f_score | m_score |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 1 |
| 2 | 2 | 2 | 2 |
| 3 | 2 | 2 | 1 |
| 4 | 1 | 1 | 2 |
| 5 | 3 | 3 | 3 |

Một lỗi hay gặp là nghĩ “R thấp thì tốt” rồi xếp R tăng dần, đồng thời vẫn dùng số nhóm cao làm điểm tốt. Chạy trên cùng bảng `raw_rfm`, hai thứ tự cho hai kết quả khác nhau. Hãy so khách 4 và 5 sau khi đọc đoạn kiểm tra.

```sql
SELECT customer_id, recency_days,
       NTILE(3) OVER (ORDER BY recency_days ASC, customer_id ASC) AS wrong_score,
       NTILE(3) OVER (ORDER BY recency_days DESC, customer_id ASC) AS r_score
FROM raw_rfm
ORDER BY customer_id;
```

| customer_id | recency_days | wrong_score | r_score |
| ---: | ---: | ---: | ---: |
| 1 | 3 | 2 | 1 |
| 2 | 3 | 2 | 2 |
| 3 | 2 | 1 | 2 |
| 4 | 32 | 3 | 1 |
| 5 | 1 | 1 | 3 |

Dòng khách 5 (R = 1 ngày) tụt từ điểm đúng 3 xuống điểm sai 1. Khách 4 (R = 32 ngày) nhận nhầm điểm 3. Cần đặt những khách vắng lâu nhất đầu dãy để nhóm 1 thực sự mang nghĩa điểm thấp.

Nếu chỉ có một khách, cả ba điểm đều là 1. Hai khách chỉ nhận nhóm 1 và 2. Điểm 3 lúc này vắng mặt vì không đủ dòng. Các nhóm đầu nhận phần dư, nên `4 - NTILE(3)` theo chiều đối diện có thể cho kết quả khác. Chẳng hạn, với năm giá trị khác nhau, tính trực tiếp theo thứ tự kém đến tốt cho `1, 1, 2, 2, 3`. Tính theo thứ tự tốt đến kém rồi lấy 4 trừ số nhóm, đọc lại theo thứ tự kém đến tốt, sẽ cho `1, 2, 2, 3, 3`. Công thức đảo nhãn đặt thêm khách vào nhóm điểm 3. Hãy viết chiều sắp xếp theo đúng quy ước của bài đang giải.

### CASE WHEN

Ba cột điểm đã đủ để so từng chỉ số. Đội gửi chiến dịch cần đúng một nhãn để tránh đưa cùng một khách vào hai danh sách. Đội marketing muốn nhãn `Champions` cho khách có R và F đều bằng 3, `Loyal` nếu R và F đều từ 2 trở lên, `New` nếu R bằng 3 và F bằng 1, `At Risk` nếu R bằng 1 và F từ 2 trở lên, còn lại là `Lost`. Điểm M vẫn được xuất để so sánh giá trị mua hàng. Hãy thử khách 5 có R = 3 và F = 3. Cả hai điều kiện đầu đều đúng, nên đặt `Champions` trước `Loyal`. Đảo hai nhánh thì cùng một khách sẽ nhận nhãn `Loyal`.

Tra điểm R theo hàng và điểm F theo cột. Giao của hai điểm chỉ tới một nhãn mà `CASE` phải trả.

![Ma trận R theo hàng, F theo cột. Ô R = 3, F = 3 là Champions. Ô R = 2, F = 3 là Loyal.](/images/lessons/sql-rfm-segment-matrix.svg)

Khách 5 đi tới ô góc phải dưới, `Champions`. Ô phía trên có F bằng 3 nhưng R bằng 2, nên là `Loyal`. M được giữ để so doanh thu, còn luật gán nhãn của ví dụ này dùng hai trục R và F.

Thử chạy hai thứ tự `CASE` trên đúng dòng của khách 5. Nhánh rộng trước trả `Loyal`. Nhánh cụ thể trước trả `Champions`. Dùng kết quả cột nhãn thứ hai để đối chiếu với bảng phân nhóm bên dưới.

```sql runnable
WITH scored(customer_id, r_score, f_score) AS (
  VALUES (5, 3, 3)
)
SELECT customer_id,
       CASE WHEN r_score >= 2 AND f_score >= 2 THEN 'Loyal'
            WHEN r_score = 3 AND f_score = 3 THEN 'Champions'
            ELSE 'Other'
       END AS broad_rule_first,
       CASE WHEN r_score = 3 AND f_score = 3 THEN 'Champions'
            WHEN r_score >= 2 AND f_score >= 2 THEN 'Loyal'
            ELSE 'Other'
       END AS specific_rule_first
FROM scored;
```

| customer_id | broad_rule_first | specific_rule_first |
| ---: | --- | --- |
| 5 | Loyal | Champions |

Áp dụng nhánh cụ thể trước cho cả năm khách để được bảng phân nhóm sau.

| customer_id | r_score | f_score | m_score | segment |
| ---: | ---: | ---: | ---: | --- |
| 1 | 1 | 1 | 1 | Lost |
| 2 | 2 | 2 | 2 | Loyal |
| 3 | 2 | 2 | 1 | Loyal |
| 4 | 1 | 1 | 2 | Lost |
| 5 | 3 | 3 | 3 | Champions |

Kết quả có **một dòng mỗi khách đủ điều kiện**, gồm điểm và đúng một nhãn. Đội marketing có thể chọn cách giữ chân `Champions` và gửi chiến dịch quay lại cho `At Risk`. Khi đo khách chuyển nhóm giữa hai kỳ, hãy dùng cùng quy tắc chọn đơn và cùng độ dài cửa sổ, rồi ghép hai kỳ bằng `customer_id`. Điểm tương đối của một khách có thể đổi vì các khách khác mua khác trước. Nếu muốn nhãn chỉ thay đổi khi khách vượt một ngưỡng nghiệp vụ, dùng lại cùng bộ ngưỡng cố định ở cả hai kỳ.

## Ghép các bước trong PostgreSQL

Ghép các truy vấn đã xây thành bốn CTE, theo thứ tự bảng nào tạo đầu vào cho bảng nào. `eligible_orders` và `cutoff` đưa số liệu về cùng kỳ. `raw_rfm` mới đổi từ đơn sang khách. Hai bước cuối giữ nguyên năm khách, chỉ thêm ba điểm và một nhãn. Đoạn hoàn chỉnh dưới đây dùng PostgreSQL 16. Trình chạy bài học chỉ hỗ trợ các hàm cửa sổ trong danh sách cho phép, nên khối có `NTILE` dùng để đọc và đối chiếu.

```sql
WITH orders(order_id, customer_id, order_day, status, total) AS (
  VALUES (101, 1, DATE '2026-06-14', 'completed', 20),
         (102, 1, DATE '2026-06-28', 'completed', 40),
         (103, 1, DATE '2026-07-03', 'cancelled', 900),
         (104, 2, DATE '2026-06-15', 'completed', 25),
         (105, 2, DATE '2026-06-28', 'completed', 35),
         (106, 3, DATE '2026-05-01', 'completed', 10),
         (107, 3, DATE '2026-06-01', 'completed', 10),
         (108, 3, DATE '2026-06-29', 'completed', 10),
         (109, 4, DATE '2026-05-30', 'completed', 90),
         (110, 5, DATE '2026-04-04', 'completed', 10),
         (111, 5, DATE '2026-06-18', 'completed', 20),
         (112, 5, DATE '2026-06-30', 'completed', 70),
         (113, 6, DATE '2026-06-25', 'cancelled', 200)
), eligible_orders AS (
  SELECT order_id, customer_id, order_day, total
  FROM orders
  WHERE status = 'completed' AND customer_id IS NOT NULL
), cutoff AS (
  SELECT MAX(order_day) AS latest_eligible_day,
         MAX(order_day) + 1 AS as_of_date
  FROM eligible_orders
), raw_rfm AS (
  SELECT o.customer_id, MAX(o.order_day) AS last_order_day,
         c.as_of_date - MAX(o.order_day) AS recency_days,
         COUNT(*) AS frequency, SUM(o.total) AS monetary
  FROM eligible_orders o
  CROSS JOIN cutoff c
  GROUP BY o.customer_id, c.as_of_date
), scored AS (
  SELECT customer_id,
         NTILE(3) OVER (ORDER BY recency_days DESC, customer_id ASC) AS r_score,
         NTILE(3) OVER (ORDER BY frequency ASC, customer_id ASC) AS f_score,
         NTILE(3) OVER (ORDER BY monetary ASC, customer_id ASC) AS m_score
  FROM raw_rfm
)
SELECT customer_id, r_score, f_score, m_score,
       CASE WHEN r_score = 3 AND f_score = 3 THEN 'Champions'
            WHEN r_score >= 2 AND f_score >= 2 THEN 'Loyal'
            WHEN r_score = 3 AND f_score = 1 THEN 'New'
            WHEN r_score = 1 AND f_score >= 2 THEN 'At Risk'
            ELSE 'Lost'
       END AS segment
FROM scored
ORDER BY customer_id;
```

### Thử lại khi tập khách quá nhỏ để đủ ba nhóm

Trong truy vấn hoàn chỉnh, giữ cách chọn đơn hoàn tất và thêm điều kiện `AND customer_id IN (...)` ngay trong `eligible_orders`. Chạy lần lượt với mã 6, mã 1, rồi mã 1 và 5. Nhìn mốc động trong `cutoff` và đếm dòng kết quả trước khi diễn giải điểm. Các dòng dưới ghi mỗi lần chạy. Dấu gạch ở lần đầu biểu thị không có hàng từ truy vấn chấm điểm.

| eligible_customer_ids | as_of_date | returned_customer | recency_days | frequency | monetary | r_score | f_score | m_score |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 only | NULL | — | — | — | — | — | — | — |
| 1 only | 2026-06-29 | 1 | 1 | 2 | 60 | 1 | 1 | 1 |
| 1, 5 | 2026-07-01 | 1 | 3 | 2 | 60 | 1 | 1 | 1 |
| 1, 5 | 2026-07-01 | 5 | 1 | 3 | 100 | 2 | 2 | 2 |

Khách 6 chỉ có đơn hủy. `cutoff` có một hàng với ngày `NULL`, còn `raw_rfm` rỗng. Chỉ giữ khách 1 làm ngày mốc lùi về 29/6 vì lần mua gần nhất của **tập đang chấm** là 28/6. Với hai khách, điểm 2 là điểm cao nhất có mặt. Nếu chiến dịch giữ mốc 01/07 từ bên ngoài, hai đơn của khách 1 vẫn cho `recency_days = 3`. Hãy quyết định bỏ khách trước khi tính ngày mốc hay lọc danh sách sau khi chấm, tùy câu hỏi.

## Khi một chiến dịch cần ngưỡng cố định

Nhãn theo điểm tương đối để so khách cùng kỳ. Với một chiến dịch khác của Chalkline Store, hãy xác định đến 01-07-2026, ai có ít nhất hai đơn, tổng tiền sau hoàn trả ít nhất 100 và đã hơn 30 ngày chưa đặt lại? Ta dùng bộ dữ liệu nhỏ dưới đây để giữ F và M của A, C bằng nhau, nhờ đó chỉ còn R quyết định khách nào qua ngưỡng. Cột `amount` là giá trị đơn sau hoàn trả.

Đọc hình từ mốc 01-07 lùi đến lần mua cuối của A và C. Đối chiếu hai khoảng cách đó với điều kiện hơn 30 ngày trước khi xem SQL.

![R được tính tại ngày 01-07. A và C cùng số đơn và chi tiêu, nhưng lần mua cuối của C đã cách 60 ngày.](/images/lessons/sql-advanced-rfm.svg)

Khoảng của A là 3 ngày và khoảng của C là 60 ngày. Chỉ C vượt 30 ngày. Nếu lấy trung bình số ngày từ mọi lần mua, A sẽ bị coi là vắng lâu dù mới đặt ngày 28-06. Chọn ngày lớn nhất của các đơn trước mốc. Nếu bắt đầu từ dòng hàng, hãy trả về một dòng mỗi đơn trước khi đếm F. Quy tắc chiến dịch ở đây là ít nhất hai đơn, ít nhất 100 tiền và R trên 30 ngày. Hãy chọn khách đủ cả ba điều kiện trước khi đọc SQL.

### GROUP BY và CASE

```sql
WITH orders(customer_id, order_id, order_day, amount) AS (
  VALUES ('A', 101, DATE '2026-05-20', 40), ('A', 102, DATE '2026-06-28', 60),
         ('B', 103, DATE '2026-06-30', 25), ('C', 104, DATE '2026-05-01', 90),
         ('C', 105, DATE '2026-05-02', 10)
), measures AS (
  SELECT customer_id, DATE '2026-07-01' - MAX(order_day) AS recency_days,
         COUNT(*) AS frequency, SUM(amount) AS monetary
  FROM orders WHERE order_day < DATE '2026-07-01' GROUP BY customer_id
)
SELECT *, CASE WHEN recency_days > 30 AND frequency >= 2 AND monetary >= 100
               THEN 'win_back' ELSE 'other' END AS segment
FROM measures ORDER BY customer_id;
```

| customer_id | recency_days | frequency | monetary | segment |
| --- | ---: | ---: | ---: | --- |
| A | 3 | 2 | 100 | other |
| B | 1 | 1 | 25 | other |
| C | 60 | 2 | 100 | win_back |

Chỉ C nhận `win_back`. Đây là một tiêu chí chiến dịch dùng **ngưỡng cố định**. Tổng tiền 100 có cùng ý nghĩa với mọi khách, dù nhóm đang phân tích có ba người hay ba nghìn người. Khi cần so khách với những người cùng kỳ, ta dùng các chỉ số thô đó để tính điểm tương đối. Các phần trước của bài đã làm đúng như vậy: đi từ đơn hàng đến điểm rồi mới chọn nhãn.

## Thực hành

### Tự thử trước với thay đổi nhỏ

Từ bảng Raw RFM, giả sử khách 3 có thêm một đơn hoàn tất ngày 29-06 trị giá 85 USD. Mốc tham chiếu có đổi không? Hãy tính lại ba chỉ số của khách 3, sau đó chia lại ba dãy điểm. Cuối cùng, kiểm tra ai còn vào `Champions` và tại sao. Bạn có thể thử mỗi bước riêng trước khi ghép thành một truy vấn.

1. **Gợi ý về grain.** Thêm đúng một dòng vào tập đơn. Vẫn có năm khách để chia nhóm.
2. **Gợi ý về cách tính.** So ngày của đơn mới với ngày 30-06 trong bảng mốc. Sau đó sửa F và M của khách 3 rồi sắp lại dãy khách theo riêng từng chỉ số.
3. **Gợi ý về cú pháp.** Khi kiểm tra chỉ số nào thay đổi điểm của khách 3 hoặc 5, chọn bảng `scored` và sắp theo chỉ số đang đối chiếu. So `CASE` từ trên xuống sau khi đã có điểm mới.

### Giải độc lập với dữ liệu Chalkline Store

Ở tab **Practice** của bài này, hãy tính điểm theo ngưỡng cố định cho đơn đã hoàn tất trong năm 2024. Cùng một quy trình lọc và gom đơn sẽ tạo bảng raw, nhưng mức điểm được quyết định bằng `CASE`. Khi thư viện Interview có các bài bổ sung, tìm **RFM scoring** (`sp-cohort-02`) và **RFM segment labels** (`sp-cohort-05`) để tự viết bản dùng `NTILE(3)`. **Raw R, F, M metrics** (`sp-rfm-01`) chấp nhận đơn ngay ngày chốt và cho R = 0 trong trường hợp đó. **RFM with fixed thresholds** (`sp-cohort-06`) giữ cả khách chưa mua. **Revenue share by RFM segment** (`sp-cohort-07`) và **RFM segment migration between two snapshots** (`sp-cohort-08`) lần lượt mở rộng sang kết quả theo nhóm và theo khách qua hai kỳ. Đọc quy tắc của từng đề trước khi chọn mốc và grain đầu ra.

[Hàm cửa sổ trong PostgreSQL 16](https://www.postgresql.org/docs/16/functions-window.html) · [Biểu thức CASE trong PostgreSQL 16](https://www.postgresql.org/docs/16/functions-conditional.html)
