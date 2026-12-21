---
schema_version: 1
id: sql-advanced-ordered-funnel
title: "Đo funnel theo thứ tự sự kiện"
description: "Nhóm cửa hàng muốn biết bao nhiêu người đi từ view đến cart rồi pay, theo thứ tự đó"
order: 6
estimated_minutes: 34
time_breakdown:
  reading: 22
  practice: 10
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-sessions
- sql-intermediate-left-join
status: published
---

# Đo funnel theo thứ tự sự kiện

## Từ xem hàng đến thanh toán

Nhóm cửa hàng muốn biết bao nhiêu người đi từ view đến cart rồi pay, theo thứ tự đó. Mỗi dòng nguồn là một sự kiện của một người ở một thời điểm. A xem lúc 09:00, thêm giỏ lúc 09:05 và thanh toán 09:10. B xem lúc 09:00, thanh toán 09:03 rồi mới thêm giỏ 09:05. C chỉ xem. Báo cáo đếm **người đi tới từng bước**, với 3 lượt vào, 2 tới giỏ và 1 tới thanh toán.

![A đi đủ ba bước lúc 09:00, 09:05 và 09:10. B tới giỏ lúc 09:05 nhưng ô thanh toán trống, vì khoản trả 09:03 có trước giỏ. C chỉ xem, hai ô sau đều trống.](/images/lessons/sql-advanced-ordered-funnel.svg)

## MIN và LEFT JOIN

### Lấy mốc hợp lệ sớm nhất của mỗi bước

Bắt đầu từ lần view sớm nhất mỗi người. Dựa trên mốc đó, viết `JOIN` chỉ nhận cart muộn hơn rồi lấy `MIN`. Tiếp tục từ cart tới pay. Nếu người chưa có cart, `LEFT JOIN` giữ người đó với mốc trống để vẫn đếm được ở bước view. Một người có thể thêm giỏ nhiều lần, nhưng `MIN` cùng `GROUP BY` theo `user_id` thu mọi cart hợp lệ của người đó về một mốc. Vì vậy ba `CTE` đều kết thúc ở một dòng mỗi người. Kiểm tra từng mốc trước khi chuyển sang số đếm.

Dùng tập sự kiện giả định ở trên, với `t` là số phút tính từ 09:00. Ở từng bước, hãy giữ một dòng cho mỗi người đã xem. `viewed` chỉ có lần xem. `carted` thêm mốc giỏ hợp lệ từ các lần sau view. `paid` thử tương tự với lần trả tiền sau cart. Bảng ghép các mốc cho ta kiểm bằng mắt trước khi đếm.

| user_id | t_view | t_cart | t_pay |
| --- | ---: | ---: | ---: |
| A | 0 | 5 | 10 |
| B | 0 | 5 | NULL |
| C | 0 | NULL | NULL |

```sql
WITH events(user_id, step, t) AS (
  VALUES ('A', 'view', 0), ('A', 'cart', 5), ('A', 'pay', 10),
         ('B', 'view', 0), ('B', 'pay', 3), ('B', 'cart', 5),
         ('C', 'view', 0)
), viewed AS (
  SELECT user_id, MIN(t) AS t_view FROM events WHERE step = 'view' GROUP BY user_id
), carted AS (
  SELECT v.user_id, MIN(e.t) AS t_cart
  FROM viewed v LEFT JOIN events e
    ON e.user_id = v.user_id AND e.step = 'cart' AND e.t > v.t_view
  GROUP BY v.user_id
), paid AS (
  SELECT c.user_id, MIN(e.t) AS t_pay
  FROM carted c LEFT JOIN events e
    ON e.user_id = c.user_id AND e.step = 'pay' AND e.t > c.t_cart
  GROUP BY c.user_id
)
SELECT COUNT(*) AS viewed, COUNT(t_cart) AS carted, COUNT(t_pay) AS paid
FROM carted JOIN paid USING (user_id);
```

| viewed | carted | paid |
| ---: | ---: | ---: |
| 3 | 2 | 1 |

B vẫn được tính ở giỏ vì có cart hợp lệ, dù khoản trả tiền có thật trong nguồn không khớp đường đi. C vẫn góp một người ở bước xem. Ba giá trị là số người đạt từng bước, vì thế (1 / 3) là tỷ lệ thanh toán trên người xem, còn (1 / 2) là tỷ lệ thanh toán trên người đến giỏ.

Theo dấu C để thấy một mốc trống lan sang bước sau. Ở `carted`, không event nào của C khớp điều kiện cart, nên `LEFT JOIN` giữ C với các cột của `e` là `NULL`, và `MIN(e.t)` của nhóm đó trả `NULL`. Sang `paid`, điều kiện `e.t > c.t_cart` của C thành `e.t > NULL`. So sánh với `NULL` cho UNKNOWN, không phải đúng, nên không event pay nào khớp và `t_pay` của C cũng là `NULL`. Ở `SELECT` cuối, `COUNT(*)` đếm mọi dòng, tức cả ba người đã xem. `COUNT(t_cart)` và `COUNT(t_pay)` bỏ qua `NULL`, nên chỉ đếm người có mốc ở bước đó.

Phép `>` là so sánh nghiêm ngặt. Một lần pay có cùng thời điểm với cart sẽ không được nhận. Nếu nghiệp vụ coi hai bước cùng thời điểm là đúng thứ tự, đổi thành `>=` và ghi quy ước đó cạnh báo cáo.

Điều kiện `e.step = 'cart' AND e.t > v.t_view` phải nằm trong `ON`. `ON` quyết định dòng nào của `events` được ghép vào mỗi người, và người không có dòng khớp vẫn được giữ với `NULL`. `WHERE` chạy sau phép ghép và lọc chính các dòng kết quả. Thử để lại `ON e.user_id = v.user_id` rồi chuyển hai điều kiện kia xuống `WHERE` của `carted`. Dòng ghép duy nhất của C là lần view, `e.step = 'cart'` sai, nên C bị loại khỏi `carted`. Phép đếm cuối đọc từ `carted`, vì vậy C mất luôn ở bước xem.

| Vị trí điều kiện cart | viewed | carted | paid |
| --- | ---: | ---: | ---: |
| Trong `ON` (truy vấn trên) | 3 | 2 | 1 |
| Trong `WHERE` | 2 | 2 | 1 |

Với điều kiện trong `WHERE`, tỷ lệ thanh toán trên người xem thành 1/2 thay vì 1/3, vì người chưa tới giỏ đã rời khỏi mẫu số.

Nếu chỉ viết `COUNT DISTINCT` theo mỗi event type, B được tính ở pay vì ta không còn biết trả tiền sau cart hay chưa. Nếu nghiệp vụ giới hạn hoàn thành trong một phiên, ghép thêm session_id. Nếu giới hạn từng chặng, ví dụ pay trong 10 phút sau một cart bất kỳ, cần giữ đủ các lần cart có thể làm mốc. Chọn cart sớm nhất có thể bỏ lỡ một đường đi hợp lệ qua cart muộn hơn.

### Khi mốc sớm nhất không còn đủ

Đổi yêu cầu: trả tiền trong tối đa 10 phút sau **một** lần thêm giỏ hợp lệ, tức một cart nằm sau lần xem. Khi yêu cầu chỉ ràng buộc thứ tự, cart sớm nhất là mốc an toàn, vì mọi pay sau một cart muộn hơn cũng nằm sau cart sớm nhất. Giới hạn thời gian phá vỡ lập luận đó. Tập giả định mới có hai người. A xem ở phút 0, thêm giỏ ở phút 5 và 30, trả ở phút 35. B xem ở phút 0, thêm giỏ ở phút 5 và trả ở phút 20. Nếu chỉ giữ cart 5 của A trước khi tìm pay, khoản trả cách 30 phút và A không hoàn thành. Truy vấn dưới liệt kê mọi cặp cart–pay đúng thứ tự, với cart sau mốc xem, rồi ghi khoảng cách của từng cặp.

```sql
WITH events(user_id, step, t) AS (
  VALUES ('A', 'view', 0), ('A', 'cart', 5), ('A', 'cart', 30), ('A', 'pay', 35),
         ('B', 'view', 0), ('B', 'cart', 5), ('B', 'pay', 20)
), viewed AS (
  SELECT user_id, MIN(t) AS t_view FROM events WHERE step = 'view' GROUP BY user_id
)
SELECT v.user_id, c.t AS t_cart, p.t AS t_pay, p.t - c.t AS elapsed_minutes,
       p.t - c.t <= 10 AS within_10_minutes
FROM viewed AS v
JOIN events AS c ON c.user_id = v.user_id AND c.step = 'cart' AND c.t > v.t_view
JOIN events AS p ON p.user_id = c.user_id AND p.step = 'pay' AND p.t > c.t
ORDER BY v.user_id, t_cart;
```

| user_id | t_cart | t_pay | elapsed_minutes | within_10_minutes |
| --- | ---: | ---: | ---: | --- |
| A | 5 | 35 | 30 | false |
| A | 30 | 35 | 5 | true |
| B | 5 | 20 | 15 | false |

Cặp 5→35 của A cách 30 phút nên không đạt. Cặp 30→35 cách 5 phút và đạt, nên A hoàn thành nhờ cart muộn hơn. B chỉ có một cặp, cách 15 phút, nên chưa hoàn thành. Một người có thể có nhiều cặp đạt, chẳng hạn khi A thêm giỏ lần nữa ở phút 32. Vì vậy đừng đếm số dòng của bảng cặp. Với mỗi người đã xem, hỏi xem có tồn tại ít nhất một cặp đạt hay không. `EXISTS` trả đúng khi truy vấn con có ít nhất một dòng.

```sql
WITH events(user_id, step, t) AS (
  VALUES ('A', 'view', 0), ('A', 'cart', 5), ('A', 'cart', 30), ('A', 'pay', 35),
         ('B', 'view', 0), ('B', 'cart', 5), ('B', 'pay', 20)
), viewed AS (
  SELECT user_id, MIN(t) AS t_view FROM events WHERE step = 'view' GROUP BY user_id
)
SELECT COUNT(*) AS viewed,
       COUNT(*) FILTER (WHERE EXISTS (
         SELECT 1
         FROM events AS c
         JOIN events AS p
           ON p.user_id = c.user_id AND p.step = 'pay'
          AND p.t > c.t AND p.t <= c.t + 10
         WHERE c.user_id = v.user_id AND c.step = 'cart' AND c.t > v.t_view
       )) AS paid_within_10
FROM viewed AS v;
```

| viewed | paid_within_10 |
| ---: | ---: |
| 2 | 1 |

Truy vấn con chạy cho từng dòng của `viewed` và dùng `v.user_id`, `v.t_view` của dòng đó. `FILTER (WHERE EXISTS (...))` chỉ hỏi có hay không, nên A góp đúng 1 dù có bao nhiêu cặp đạt, còn B góp 0. Cách khác là gom bảng cặp theo `user_id` rồi đếm người có ít nhất một dòng `within_10_minutes` đúng.
