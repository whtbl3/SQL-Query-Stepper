---
schema_version: 1
id: sql-intermediate-distribution-window
title: Distribution Functions
description: 'Bài 14: NTILE, PERCENT_RANK, CUME_DIST, xử lý đồng hạng.'
order: 5
estimated_minutes: 45
time_breakdown:
  reading: 30
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- products
- orders
columns_used:
  products:
  - product_id
  - unit_price
  orders:
  - order_id
  - status
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-value-offset-window
status: published
---

# Bài 14. Distribution Functions — Đọc vị trí trong phân phối

Trong bài Ranking, ta biết đơn 202 và 203 của B cùng hạng 1. Con số đó chưa giúp chia danh sách đơn cho hai người rà soát. Nó cũng chưa cho biết nhóm đồng hạng ở đầu dãy chiếm bao nhiêu phần của danh sách. Hai yêu cầu này cần hai cách đếm khác nhau. Ta sẽ bắt đầu với việc chia số dòng, rồi quay lại ý nghĩa của hạng và đồng hạng.

Vẫn dùng chín đơn đã học. Các ví dụ chứa `NTILE`, `PERCENT_RANK` và `CUME_DIST` chạy được trực tiếp trong PostgreSQL 16 với phần `WITH` đi kèm. Phép thử dựng hạng và số dòng có thể chạy ngay trên Chalkline. Bài thực hành có chấm giữ nguyên dữ liệu Chalkline Store.

## NTILE

### Chia các đơn đã sắp xếp thành những nhóm gần bằng nhau

Đội rà soát muốn nhận các đơn có giá trị cao trước. Trong mỗi khách, sắp số tiền giảm dần. Khi bằng tiền, lấy mã nhỏ trước để kết quả gán nhóm ổn định. Từ bài Ranking, ta đã biết hai thứ tự:

| customer_id | Mã đơn từ giá trị cao xuống thấp |
| --- | --- |
| A | 104, 105, 102, 103, 101 |
| B | 202, 203, 204, 201 |

Với B, chia bốn đơn thành hai nhóm cho hai dòng mỗi nhóm. A có năm đơn, đủ hai dòng mỗi nhóm rồi dư một. `NTILE(2)` đưa dòng dư vào nhóm đầu: 104, 105, 102 chung nhóm 1, còn 103 và 101 vào nhóm 2. Đó là chia **số dòng** theo vị trí. Khoảng chênh lệch giữa các mức tiền vẫn do dữ liệu quyết định.

![NTILE(2) đặt năm đơn A vào hai nhóm có 3 và 2 dòng. Bốn đơn B chia thành 2 và 2 dòng.](/images/lessons/sql-window-order-buckets.svg)

Thử đổi số nhóm thành 3. A có năm dòng, nên mỗi nhóm nhận một dòng trước và còn hai dòng dư. Hai nhóm đầu nhận thêm một dòng, thành 2, 2, 1. Với B, bốn dòng thành 2, 1, 1. Khi yêu cầu sáu nhóm mà A chỉ có năm đơn, năm nhóm đầu mỗi nhóm nhận một đơn, nhóm thứ sáu không có dòng. Áp dụng cùng cách tính cho B rồi đối chiếu các cột mang số nhóm bên dưới.

```sql
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       NTILE(2) OVER (PARTITION BY customer_id ORDER BY amount DESC, order_id) AS two_buckets,
       NTILE(3) OVER (PARTITION BY customer_id ORDER BY amount DESC, order_id) AS three_buckets,
       NTILE(6) OVER (PARTITION BY customer_id ORDER BY amount DESC, order_id) AS six_buckets
FROM window_orders
ORDER BY customer_id, amount DESC, order_id;
```

| customer_id | order_id | amount | two_buckets | three_buckets | six_buckets |
| --- | --- | --- | --- | --- | --- |
| A | 104 | 300 | 1 | 1 | 1 |
| A | 105 | 250 | 1 | 1 | 2 |
| A | 102 | 200 | 1 | 2 | 3 |
| A | 103 | 150 | 2 | 2 | 4 |
| A | 101 | 100 | 2 | 3 | 5 |
| B | 202 | 300 | 1 | 1 | 1 |
| B | 203 | 300 | 1 | 1 | 2 |
| B | 204 | 200 | 2 | 2 | 3 |
| B | 201 | 100 | 2 | 3 | 4 |

Đọc hai đơn 300 của B ở cột `two_buckets`. Chúng cùng nằm ở nhóm 1 vì nhóm đó có đủ hai chỗ. Sang `six_buckets`, mỗi nhóm có một chỗ: 202 vào nhóm 1, 203 vào nhóm 2. Cùng số tiền vẫn có thể nhận nhóm khác nhau khi đúng vào ranh giới. Mã đơn giúp việc chia lặp lại ổn định. Nếu báo cáo phải cho hai đơn cùng giá trị cùng vị trí tương đối, ta quay lại thứ tự chỉ theo số tiền và dùng hạng.

## PERCENT_RANK

### Đo vị trí bắt đầu của một mức tiền trong danh sách

Đội bán hàng muốn biết mức 200 của đơn 204 nằm ở đâu trong danh sách của B, tính từ mức cao nhất. Trước khi lấy tỷ lệ, xác định hai con số: hạng của đơn và số dòng của partition. Giữ `ORDER BY amount DESC` trong `RANK` để hai đơn 300 cùng hạng. Sắp thêm mã đơn ở câu `ORDER BY` ngoài cùng để đọc bảng dễ hơn.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id, amount,
       RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS amount_rank,
       COUNT(*) OVER (PARTITION BY customer_id) AS partition_size
FROM window_orders
WHERE customer_id = 'B'
ORDER BY amount DESC, order_id;
```

| order_id | amount | amount_rank | partition_size |
| --- | --- | --- | --- |
| 202 | 300 | 1 | 4 |
| 203 | 300 | 1 | 4 |
| 204 | 200 | 3 | 4 |
| 201 | 100 | 4 | 4 |

B có bốn dòng. Hạng 1 là mốc đầu. Hạng 3 của đơn 204 cách mốc đó hai vị trí. Với bốn dòng, khoảng cách lớn nhất từ vị trí đầu đến vị trí cuối là ba. Vì vậy vị trí tương đối của mức 200 đo theo hạng là `(3 − 1) / (4 − 1) = 2/3`. Hai đơn ở hạng 1 cùng nhận 0. Hạng 4 của đơn 201 nhận 1.

`PERCENT_RANK()` thực hiện đúng phép tính `(RANK − 1) / (số dòng − 1)` khi partition có hơn một dòng. Nếu chỉ còn một dòng trong partition, PostgreSQL trả 0. Trong ví dụ ta sắp giảm dần, nên 0 đánh dấu mức đứng đầu theo số tiền cao nhất. Đổi sang tăng dần sẽ đổi hướng đọc.

```sql
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id, amount,
       RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS amount_rank,
       ROUND(PERCENT_RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC)::numeric, 2) AS relative_rank
FROM window_orders
WHERE customer_id = 'B'
ORDER BY amount DESC, order_id;
```

| order_id | amount | amount_rank | relative_rank |
| --- | --- | --- | --- |
| 202 | 300 | 1 | 0.00 |
| 203 | 300 | 1 | 0.00 |
| 204 | 200 | 3 | 0.67 |
| 201 | 100 | 4 | 1.00 |

Giá trị 0,67 của đơn 204 đến từ **vị trí hạng bắt đầu**. Đội bán hàng còn đặt một câu hỏi khác: khi đã đọc hết các đơn có số tiền từ 200 trở lên, đã đi qua bao nhiêu phần của danh sách? Lần này ta cần đếm cả các dòng ngang hàng ở mốc đang xét.

## CUME_DIST

### Đo phần danh sách đã đi qua, kể cả nhóm đồng hạng hiện tại

Quay về đầu danh sách của B. Hai đơn 202 và 203 đều có số tiền 300, nên khi đọc hết mức 300 ta đã qua hai trong bốn dòng. Đến mức 200, đọc thêm 204 và có ba trong bốn. Đến 100, cả bốn dòng đều đã được tính.

| Mức tiền đang xét | Mã đơn đứng trước hoặc ngang hàng theo thứ tự giảm | Số dòng trên tổng số | Tỷ lệ |
| ---: | --- | --- | ---: |
| 300 | 202, 203 | 2 / 4 | 0.50 |
| 200 | 202, 203, 204 | 3 / 4 | 0.75 |
| 100 | 202, 203, 204, 201 | 4 / 4 | 1.00 |

`CUME_DIST()` trả tỷ lệ đó cho từng dòng. Hai đơn đồng hạng nhận cùng 0,50 vì cả hai đều đọc đến cuối cùng một nhóm. Cột mới tính số dòng đã đi qua theo **thứ tự** trong `OVER`; với thứ tự giảm, đó là phần có số tiền lớn hơn hoặc bằng mức đang xét.

```sql
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id, amount,
       ROUND(CUME_DIST() OVER (PARTITION BY customer_id ORDER BY amount DESC)::numeric, 2) AS cumulative_share
FROM window_orders
WHERE customer_id = 'B'
ORDER BY amount DESC, order_id;
```

| order_id | amount | cumulative_share |
| --- | --- | --- |
| 202 | 300 | 0.50 |
| 203 | 300 | 0.50 |
| 204 | 200 | 0.75 |
| 201 | 100 | 1.00 |

Đặt kết quả của hai hàm cạnh nhau ở đơn 202. `PERCENT_RANK` lấy đầu nhóm 300 làm hạng 1, cho 0. `CUME_DIST` đi đến cuối nhóm 300 và đếm hai dòng, cho 0,50. Ở đơn 204, một hàm dùng 2/3, hàm kia dùng 3/4. Trước khi đặt tên cột tỷ lệ, hãy viết rõ cần đo đầu hạng hay phần dòng đã đi qua.

**Tự thử trên cùng dữ liệu.** Giữ toàn bộ B rồi thêm mã đơn sau `amount DESC` **bên trong** hai hàm phân phối. Dự đoán giá trị nào của đơn 202 và 203 sẽ tách nhau. Sau đó thử đổi điều kiện để đầu vào chỉ còn đơn 201. Viết trước tỷ lệ tích lũy và vị trí tương đối của partition một dòng.

Kết quả để đối chiếu, khi cả hai hàm sắp theo `amount DESC, order_id`:

| order_id | amount | relative_rank | cumulative_share |
| --- | --- | --- | --- |
| 202 | 300 | 0.00 | 0.25 |
| 203 | 300 | 0.33 | 0.50 |
| 204 | 200 | 0.67 | 0.75 |
| 201 | 100 | 1.00 | 1.00 |

Đơn 202 và 203 tách nhau ở cả hai cột. Mã đơn làm khóa sắp trở thành duy nhất, nên hai đơn không còn là peer. Đơn 203 giờ có hạng 2, nên `PERCENT_RANK` là `(2 − 1)/(4 − 1) ≈ 0,33`. `CUME_DIST` của 202 chỉ đếm chính nó, được 1/4. Đơn 204 và 201 giữ nguyên giá trị. Với partition chỉ còn đơn 201, `PERCENT_RANK` = 0 và `CUME_DIST` = 1 (1/1). Nếu bỏ hẳn `ORDER BY` trong `OVER`, mọi dòng của partition là peer của nhau, nên mọi dòng nhận `PERCENT_RANK` = 0 và `CUME_DIST` = 1.

## Hàm nào dùng window frame?

Khi đọc một biểu thức có `OVER`, xác định partition trước, sau đó xác định thứ tự phục vụ phép tính. Cuối cùng hỏi hàm đang dùng có đọc frame không. Tại 103, một frame chỉ gồm dòng hiện tại đủ cho `SUM` tính ra 150. Cùng frame đó, `LAG` vẫn đi một vị trí về 102 và đọc 200. Kết quả khác nhau vì hai hàm cần hai loại đầu vào.

| Hàm | Phụ thuộc vào window frame? | Đọc gì trong ví dụ của chương? |
| --- | --- | --- |
| `SUM`, `AVG`, `COUNT`, `MIN`, `MAX` gọi với `OVER` | Có | Toàn bộ các dòng được frame chọn cho dòng đang xét |
| `FIRST_VALUE`, `LAST_VALUE`, `NTH_VALUE` | Có | Giá trị ở một vị trí tính từ hai đầu hoặc đầu frame |
| `ROW_NUMBER`, `RANK`, `DENSE_RANK` | Không | Vị trí hoặc nhóm ngang hàng trong thứ tự của partition |
| `LAG`, `LEAD` | Không | Một vị trí tương đối với dòng đang xét trong partition đã sắp |
| `NTILE`, `PERCENT_RANK`, `CUME_DIST` | Không | Các vị trí, nhóm ngang hàng và số dòng của cả partition |

**Tự giải thích trước khi làm quiz.** Chọn một dòng ở mỗi khách. Nói rõ nó thuộc partition nào, hai đơn nào có thể ngang hàng, và phải đọc những dòng nào để tính tổng đến cuối ngày. Sau đó chọn cách giữ hai đơn lớn nhất theo hai quy tắc: đúng hai chỗ và giữ mọi đơn ở hai mức tiền cao nhất. Bạn đã có đủ dữ liệu để kiểm tra từng quyết định mà chưa cần dịch chúng thành SQL.

## Tự thực hành ba cách chia và đo vị trí

Đội bán hàng muốn một báo cáo bốn đơn của B. Với mỗi đơn, ghi ba số. Thứ nhất, đơn được giao cho nhóm nào nếu chia danh sách thành hai nhóm có số dòng gần bằng nhau? Thứ hai, hạng của mức tiền này nằm ở đâu tính từ đầu danh sách? Thứ ba, khi đọc hết lượng đơn có mức tiền này hoặc cao hơn, đã đọc bao nhiêu phần danh sách?

Dùng `NTILE(2)` cho câu hỏi đầu. Nếu hai đơn cùng số tiền, xếp theo mã tăng để nhóm có thành viên xác định. Hai câu sau cần để các đơn cùng tiền ngang hàng, nên dùng `PERCENT_RANK()` và `CUME_DIST()` với thứ tự chỉ gồm `amount DESC`. Viết ba biểu thức vào chỗ `NULL` trong câu sau, rồi chạy bằng một phiên PostgreSQL. `WHERE` giữ B trước khi window tính, nên mỗi phép đo đọc đúng bốn dòng.

```sql
WITH window_orders(order_id, customer_id, amount) AS (
    VALUES (101, 'A', 100), (102, 'A', 200), (103, 'A', 150),
           (104, 'A', 300), (105, 'A', 250), (201, 'B', 100),
           (202, 'B', 300), (203, 'B', 300), (204, 'B', 200)
)
SELECT order_id, amount,
       NULL AS bucket,
       NULL AS relative_rank,
       NULL AS cumulative_share
FROM window_orders
WHERE customer_id = 'B'
ORDER BY amount DESC, order_id;
```

Nếu cần gợi ý, đọc đơn 204 với số tiền 200 trước. Nó là dòng thứ ba trong danh sách nên thuộc nhóm 2. Hai đơn 300 đã chiếm vị trí 1 và 2, vì thế hạng của 200 là 3. Mốc 200 bắt đầu ở vị trí tương đối `(3 − 1)/(4 − 1)` và kết thúc sau khi đã đi qua `3/4` tập đơn. So kết quả của bốn đơn với bảng, làm tròn hai cột cuối đến hai chữ số thập phân.

| order_id | amount | bucket | relative_rank | cumulative_share |
| ---: | ---: | ---: | ---: | ---: |
| 202 | 300 | 1 | 0.00 | 0.50 |
| 203 | 300 | 1 | 0.00 | 0.50 |
| 204 | 200 | 2 | 0.67 | 0.75 |
| 201 | 100 | 2 | 1.00 | 1.00 |

Đổi riêng `NTILE(2)` thành `NTILE(4)` để thử cách phân nhóm khác. Hai đơn 202 và 203 vào hai nhóm riêng nhưng hai cột đo vị trí vẫn bằng nhau ở hai đơn này. Cách chia nhóm dựa trên số chỗ, còn hai phép đo dựa trên các mức tiền ngang hàng.

Các hàm trong bài gắn một vị trí vào từng dòng. Khi cần chính giá trị tại một phân vị, ví dụ số tiền trung vị của B, PostgreSQL dùng hàm tổng hợp `percentile_cont` hoặc `percentile_disc` với `WITHIN GROUP (ORDER BY ...)`. Hai hàm này trả một giá trị cho cả nhóm.

[PostgreSQL 16 — Window functions](https://www.postgresql.org/docs/16/functions-window.html) · [Ordered-set aggregates](https://www.postgresql.org/docs/16/functions-aggregate.html#FUNCTIONS-ORDEREDSET-TABLE)
