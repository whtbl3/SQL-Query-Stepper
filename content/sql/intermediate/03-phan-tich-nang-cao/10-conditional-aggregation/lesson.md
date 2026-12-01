---
schema_version: 1
id: sql-intermediate-conditional-aggregation
title: Conditional Aggregation — Tổng hợp theo điều kiện
description: 'Bài 10: FILTER, SUM(CASE), COUNT và tỷ lệ.'
order: 1
estimated_minutes: 40
time_breakdown:
  reading: 25
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- orders
- products
columns_used:
  orders:
  - order_id
  - status
  - customer_id
  products:
  - product_id
  - unit_price
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-cte
status: published
---

# Bài 10. Conditional Aggregation — Tổng hợp theo điều kiện

Quản lý muốn xem tổng số đơn và số đơn hoàn tất trên cùng một dòng. Nếu lọc cả báo cáo xuống đơn hoàn tất trước, cột tổng sẽ mất các trạng thái còn lại. Hãy giữ cùng bảng đầu vào, rồi chọn những dòng đóng góp riêng cho từng phép đếm.

## SUM kết hợp CASE WHEN

Dữ liệu Chalkline Store có 120 đơn: completed 36, shipped 27, cancelled 26, placed 30, draft 1.

Chọn một đơn đã hoàn tất và một đơn mới đặt. Hãy theo từng đơn qua cột tổng và ba cột trạng thái. Cột tổng hỏi có bao nhiêu dòng. Mỗi cột trạng thái hỏi dòng này có cần cộng 1 cho chỉ số của mình hay không.

```sql runnable
SELECT COUNT(*) AS total_orders,
       SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_orders,
       SUM(CASE WHEN status = 'shipped' THEN 1 ELSE 0 END) AS shipped_orders,
       SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled_orders
FROM orders;
```

| total_orders | completed_orders | shipped_orders | cancelled_orders |
|---:|---:|---:|---:|
| 120 | 36 | 27 | 26 |

Một đơn `completed` cộng 1 vào `COUNT(*)`, 1 vào tổng completed và 0 vào hai tổng còn lại. Một đơn `placed` vẫn góp 1 cho tổng số đơn nhưng góp 0 vào cả ba cột trạng thái đang chọn. Do đó 36 + 27 + 26 chỉ là tổng của ba trạng thái ấy, còn 120 bao gồm cả `placed` và `draft`.

Nếu đặt `status = 'completed'` trong `WHERE` của cả câu truy vấn, các dòng còn lại vắng mặt trước khi tính mọi chỉ số. Bài toán cần giữ 120 ở cột tổng, nên từng điều kiện phải nằm ở phép tính tương ứng.

Ở cách viết vừa rồi, mỗi đơn đóng góp 1 hoặc 0 tùy trạng thái. PostgreSQL còn cho ta gắn điều kiện trực tiếp vào phép đếm để chọn những đơn được đưa vào phép tính.

## FILTER

### Lọc riêng cho một phép đếm

PostgreSQL hỗ trợ `FILTER (WHERE condition)`:

```sql runnable
SELECT COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders,
       COUNT(*) FILTER (WHERE status = 'shipped') AS shipped_orders,
       COUNT(*) FILTER (WHERE status = 'cancelled') AS cancelled_orders
FROM orders;
```

| total_orders | completed_orders | shipped_orders | cancelled_orders |
|---:|---:|---:|---:|
| 120 | 36 | 27 | 26 |

Kết quả giống truy vấn trước. Khác với `WHERE` ở cấp truy vấn, FILTER chỉ áp dụng cho **hàm tổng hợp đứng trước nó**, giúp tính nhiều chỉ số trong cùng tập nguồn.

Theo lại đơn `completed` và đơn `placed` ở phần trước. `COUNT(*)` ở cột đầu không có `FILTER`, nên hàm nhận mọi dòng của nhóm. Truy vấn không có `GROUP BY`, nên cả 120 đơn là một nhóm và cả hai đơn đều được đếm. Ở cột `completed_orders`, PostgreSQL tính `status = 'completed'` trên từng dòng trước khi đưa dòng đó vào hàm. Đơn completed cho `TRUE` nên được đếm. Đơn placed cho `FALSE` nên không vào hàm này, nhưng nó vẫn nằm trong đầu vào của các hàm khác trên cùng dòng kết quả. Chỉ dòng cho `TRUE` được giữ lại; điều kiện cho `FALSE` hoặc `NULL` đều khiến dòng bị bỏ qua, giống `WHERE`. Cột `status` của bảng orders không có giá trị `NULL`, nên ở đây mỗi đơn chỉ rơi vào `TRUE` hoặc `FALSE`.

### WHERE thu hẹp cả báo cáo

Giữ nguyên bốn hàm và chuyển điều kiện completed lên `WHERE`. Trước khi chạy, hãy dự đoán đơn placed còn được cột nào đếm.

```sql runnable
SELECT COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders,
       COUNT(*) FILTER (WHERE status = 'shipped') AS shipped_orders,
       COUNT(*) FILTER (WHERE status = 'cancelled') AS cancelled_orders
FROM orders
WHERE status = 'completed';
```

| total_orders | completed_orders | shipped_orders | cancelled_orders |
|---:|---:|---:|---:|
| 36 | 36 | 0 | 0 |

Không cột nào đếm đơn placed. `WHERE` loại dòng khỏi tập nguồn trước khi bất kỳ hàm tổng hợp nào nhận dòng, nên cả bốn hàm chỉ còn thấy 36 đơn completed. Cột tổng từ 120 xuống 36. Cột shipped và cancelled thành 0 vì không còn dòng nào để `FILTER` của chúng giữ lại. Đặt điều kiện ở `WHERE` khi cả báo cáo chỉ nói về phạm vi đó. Đặt ở `FILTER` khi chỉ một chỉ số cần nó.

## Tính tỷ lệ và tránh chia cho 0

Ta đã có 36 đơn hoàn tất và 120 đơn trong toàn bộ dữ liệu. Tính thử tỷ lệ bằng hai con số đó trước, sau đó xem câu SQL bảo vệ phép chia khi không có đơn nào trong phạm vi cần xem.

```sql runnable
SELECT COUNT(*) AS total_orders,
       ROUND(
           COUNT(*) FILTER (WHERE status = 'completed') * 100.0
           / NULLIF(COUNT(*), 0), 2
       ) AS completed_percentage
FROM orders;
```

| total_orders | completed_percentage |
|---:|---:|
| 120 | 30.00 |

Tử số lấy 36 dòng thỏa `FILTER`. Mẫu số đếm mọi đơn trong phạm vi hiện tại nên là 120. Phép tính `36 × 100,0 / 120` cho 30%. Điều kiện trạng thái đọc trạng thái đang lưu. Để tính tỷ lệ giao đúng hạn, phải có dữ liệu thời hạn giao và một điều kiện khác cho tử số.

Nếu phạm vi lọc trở thành rỗng, cả hai phép đếm cho 0. `NULLIF(COUNT(*), 0)` đưa `NULL` vào mẫu số để tránh phép chia cho 0. Kết quả `NULL` biểu thị không có mẫu để tính. Một phạm vi có 12 đơn và chưa đơn nào hoàn tất vẫn có tỷ lệ xác định là 0%.

## Phân loại sản phẩm theo ngưỡng giá

```sql runnable
SELECT
    COUNT(*) FILTER (WHERE unit_price >= 50) AS high_count,
    COUNT(*) FILTER (WHERE unit_price >= 20 AND unit_price < 50) AS medium_count,
    COUNT(*) FILTER (WHERE unit_price < 20) AS low_count
FROM products
WHERE product_id BETWEEN 1 AND 5;
```

| high_count | medium_count | low_count |
|---:|---:|---:|
| 2 | 2 | 1 |

Năm sản phẩm có giá 75, 30, 40, 50, 10 USD; các nhóm tương ứng 2, 2 và 1.

## GROUP BY và đếm đúng sau JOIN

```sql runnable
SELECT customer_id, COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders
FROM orders
WHERE customer_id IS NOT NULL
GROUP BY customer_id
ORDER BY customer_id
LIMIT 5;
```

| customer_id | total_orders | completed_orders |
|---:|---:|---:|
| 1 | 9 | 3 |
| 2 | 5 | 2 |
| 3 | 5 | 2 |
| 4 | 5 | 2 |
| 5 | 5 | 1 |

Mỗi dòng đại diện cho khách hàng **có đơn**. Muốn giữ cả khách chưa có đơn, cần LEFT JOIN từ customers và đếm khóa đơn `COUNT(o.order_id)`. Nếu đã JOIN order_items, số dòng có thể tăng và COUNT(*) lúc đó đếm dòng hàng, không phải đơn.

### Khách chưa có đơn sau LEFT JOIN

Để theo dấu từng dòng, phần này dùng một tập minh họa nhỏ, tự chứa trong `WITH`, không đọc bảng Chalkline Store. Có ba khách A, B và C. Khách A có bốn đơn, khách B có một đơn, khách C chưa có đơn nào.

| order_id | customer_id | status |
|---:|---|---|
| 1 | A | completed |
| 2 | A | completed |
| 3 | A | cancelled |
| 4 | A | placed |
| 5 | B | placed |

`LEFT JOIN` giữ mọi dòng của bảng bên trái. C không khớp đơn nào, nên C vẫn có một dòng, với `NULL` ở mọi cột lấy từ orders. Hãy dự đoán `COUNT(*)` và `COUNT(o.order_id)` của C trước khi chạy.

```sql runnable
WITH sample_customers(customer_id) AS (
    VALUES ('A'), ('B'), ('C')
),
sample_orders(order_id, customer_id, status) AS (
    VALUES (1, 'A', 'completed'), (2, 'A', 'completed'), (3, 'A', 'cancelled'),
           (4, 'A', 'placed'), (5, 'B', 'placed')
)
SELECT c.customer_id,
       COUNT(*) AS count_star,
       COUNT(o.order_id) AS count_order_id
FROM sample_customers c
LEFT JOIN sample_orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

| customer_id | count_star | count_order_id |
|---|---:|---:|
| A | 4 | 4 |
| B | 1 | 1 |
| C | 1 | 0 |

`COUNT(*)` đếm dòng. Sau phép nối, C có đúng một dòng nên nhận 1, dù C chưa mua gì. `COUNT(o.order_id)` chỉ đếm giá trị khác `NULL`. Dòng của C có `o.order_id` là `NULL`, nên C nhận 0. Với A và B, hai phép đếm trùng nhau vì mỗi đơn đứng trên đúng một dòng.

### Một đơn có hai dòng hàng

Nối thêm dòng hàng của từng đơn. Đơn 1 có hai sản phẩm 10 và 11. Mỗi đơn còn lại có một dòng hàng. Sau phép nối thứ hai, mỗi dòng là một dòng hàng chứ không còn là một đơn:

| customer_id | order_id | status | product_id |
|---|---:|---|---:|
| A | 1 | completed | 10 |
| A | 1 | completed | 11 |
| A | 2 | completed | 10 |
| A | 3 | cancelled | 12 |
| A | 4 | placed | 10 |
| B | 5 | placed | 11 |
| C | NULL | NULL | NULL |

Đơn 1 giờ xuất hiện trên hai dòng. Hãy dự đoán các cột của A trước khi chạy.

```sql runnable
WITH sample_customers(customer_id) AS (
    VALUES ('A'), ('B'), ('C')
),
sample_orders(order_id, customer_id, status) AS (
    VALUES (1, 'A', 'completed'), (2, 'A', 'completed'), (3, 'A', 'cancelled'),
           (4, 'A', 'placed'), (5, 'B', 'placed')
),
sample_items(order_id, product_id) AS (
    VALUES (1, 10), (1, 11), (2, 10), (3, 12), (4, 10), (5, 11)
)
SELECT c.customer_id,
       COUNT(*) AS count_star,
       COUNT(o.order_id) AS count_order_id,
       COUNT(DISTINCT o.order_id) AS distinct_orders,
       COUNT(*) FILTER (WHERE o.status = 'completed') AS completed_rows,
       COUNT(DISTINCT o.order_id) FILTER (WHERE o.status = 'completed') AS completed_orders
FROM sample_customers c
LEFT JOIN sample_orders o ON o.customer_id = c.customer_id
LEFT JOIN sample_items i ON i.order_id = o.order_id
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

| customer_id | count_star | count_order_id | distinct_orders | completed_rows | completed_orders |
|---|---:|---:|---:|---:|---:|
| A | 5 | 5 | 4 | 3 | 2 |
| B | 1 | 1 | 1 | 0 | 0 |
| C | 1 | 0 | 0 | 0 | 0 |

Với A, `COUNT(*)` là 5 và `COUNT(o.order_id)` cũng là 5. Cả hai đều đếm mã đơn 1 hai lần, vì hai dòng hàng của đơn này đều mang `order_id = 1`, một giá trị khác `NULL`. `COUNT(o.order_id)` chỉ sửa trường hợp khách chưa có đơn, không sửa hiện tượng nhân dòng. Phép đếm có điều kiện cũng bị nhân: `completed_rows` cho 3 dù A chỉ có hai đơn completed. `COUNT(DISTINCT o.order_id)` đếm mỗi mã đơn một lần nên trả 4 và 2. C vẫn nhận 0 ở mọi cột đếm theo mã đơn. Khi đơn vị của báo cáo là đơn, hãy tổng hợp ở cấp đơn trước khi nối dòng hàng, hoặc đếm mã đơn riêng biệt như trên.

## COUNT, NULL và tập rỗng

### COUNT(CASE …) có và không có ELSE

`COUNT(biểu thức)` đếm những dòng có biểu thức khác `NULL`. Nó không xét giá trị là 1 hay 0. Đặt ba cách viết cạnh nhau trên năm đơn minh họa ở phần trước.

```sql runnable
WITH sample_orders(order_id, customer_id, status) AS (
    VALUES (1, 'A', 'completed'), (2, 'A', 'completed'), (3, 'A', 'cancelled'),
           (4, 'A', 'placed'), (5, 'B', 'placed')
)
SELECT COUNT(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS count_with_else,
       COUNT(CASE WHEN status = 'completed' THEN 1 END) AS count_without_else,
       SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS sum_with_else,
       COUNT(*) FILTER (WHERE status = 'completed') AS count_filter
FROM sample_orders;
```

| count_with_else | count_without_else | sum_with_else | count_filter |
|---:|---:|---:|---:|
| 5 | 2 | 2 | 2 |

Theo đơn 3, một đơn cancelled. Có `ELSE 0`, `CASE` trả 0 cho đơn này. Số 0 khác `NULL`, nên `COUNT` vẫn đếm đơn 3, và cột đầu thành 5, bằng số dòng. Bỏ `ELSE`, khi không nhánh `WHEN` nào khớp, `CASE` mặc định trả `NULL`. `COUNT` bỏ qua `NULL` của đơn 3, 4 và 5 nên còn 2. `SUM` có `ELSE 0` cộng 1 + 1 + 0 + 0 + 0 = 2. `COUNT(*) FILTER` cho cùng kết quả mà không cần `CASE`.

Khi dùng SUM(CASE...), ELSE 0 giúp những dòng không đạt điều kiện đóng góp 0. Đừng đổi thành COUNT(CASE WHEN ... THEN 1 ELSE 0 END): COUNT vẫn đếm cả số 0 vì nó không NULL.

### Tập rỗng

COUNT(*) trả về 0 khi không có dòng. SUM trên tập rỗng thường trả về NULL, kể cả bạn đã viết ELSE 0 trong CASE mà không có dòng nào để đánh giá. Điều này quan trọng với báo cáo dùng bộ lọc động.

Lọc đơn theo `order_id` = -1 trên dữ liệu chỉ có mã dương. `COUNT`(*) trả 0. SUM(`CASE` `WHEN` status = 'completed' THEN 1 `ELSE` 0 END) trả `NULL` vì không có dòng nào để thực hiện `CASE`. Nếu định nghĩa báo cáo muốn hiện số 0, đặt COALESCE bên ngoài SUM để xử lý chính trường hợp đó.

```sql runnable
SELECT COUNT(*) AS total_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_filter,
       SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) AS completed_sum,
       COALESCE(SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END), 0) AS completed_sum_or_zero
FROM orders
WHERE order_id = -1;
```

| total_orders | completed_filter | completed_sum | completed_sum_or_zero |
|---:|---:|---:|---:|
| 0 | 0 | NULL | 0 |

Không dòng nào qua được `WHERE`. Hai phép đếm, kể cả phép đếm có `FILTER`, trả 0. `SUM` trả `NULL` dù có `ELSE 0`, vì `ELSE` chỉ chạy khi có một dòng để đánh giá. `COALESCE(..., 0)` thay đúng `NULL` đó bằng 0.

## Tỷ lệ đúng phép tính nhưng sai câu hỏi

Giả sử một khách có bốn đơn: hai completed, một cancelled và một placed. “Tỷ lệ completed trên tất cả đơn” là 2/4 = 50%. “Tỷ lệ completed trong các đơn đã kết thúc, gồm completed và cancelled” là 2/3. Phải thống nhất mẫu số trước khi chọn cú pháp.

Đó chính là khách A trong tập minh họa. Khách B có một đơn placed và chưa có đơn nào kết thúc. Truy vấn dưới đây tính cả hai tỷ lệ cho từng khách, thêm một cột chia số nguyên để thấy phần lẻ bị mất ở đâu.

```sql runnable
WITH sample_orders(order_id, customer_id, status) AS (
    VALUES (1, 'A', 'completed'), (2, 'A', 'completed'), (3, 'A', 'cancelled'),
           (4, 'A', 'placed'), (5, 'B', 'placed')
)
SELECT customer_id,
       COUNT(*) AS all_orders,
       COUNT(*) FILTER (WHERE status IN ('completed', 'cancelled')) AS closed_orders,
       ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'completed')
             / NULLIF(COUNT(*), 0), 2) AS pct_of_all,
       ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'completed')
             / NULLIF(COUNT(*) FILTER (WHERE status IN ('completed', 'cancelled')), 0), 2) AS pct_of_closed,
       100 * COUNT(*) FILTER (WHERE status = 'completed')
           / NULLIF(COUNT(*) FILTER (WHERE status IN ('completed', 'cancelled')), 0) AS int_pct_of_closed
FROM sample_orders
GROUP BY customer_id
ORDER BY customer_id;
```

| customer_id | all_orders | closed_orders | pct_of_all | pct_of_closed | int_pct_of_closed |
|---|---:|---:|---:|---:|---:|
| A | 4 | 3 | 50.00 | 66.67 | 66 |
| B | 1 | 0 | 0.00 | NULL | NULL |

Với A, tử số của hai tỷ lệ đều là 2. Chỉ mẫu số đổi: 4 khi tính trên mọi đơn, 3 khi tính trên đơn đã kết thúc. `200,0 / 4` cho 50,00. `200,0 / 3` cho 66,666…, làm tròn thành 66,67. Cột `int_pct_of_closed` dùng `100` thay cho `100.0`. Khi đó 100 × 2 = 200 là số nguyên, và PostgreSQL chia hai số nguyên bằng cách bỏ phần lẻ, nên 200 / 3 cho 66. Nhân với `100.0` đưa phép tính sang kiểu `numeric` trước khi chia, nên phần lẻ còn đến lúc `ROUND`. Thứ tự cũng quan trọng: nếu viết số đơn completed chia số đơn đã kết thúc rồi mới nhân `100.0`, phép chia nguyên 2 / 3 chạy trước và cho 0.

B có một đơn nhưng tử số bằng 0, nên `pct_of_all` là 0,00, một tỷ lệ xác định. Mẫu số của `pct_of_closed` bằng 0 vì B chưa có đơn kết thúc. `NULLIF` đổi 0 thành `NULL`, và phép chia cho `NULL` trả `NULL` thay vì báo lỗi chia cho 0.

Áp dụng mẫu số “mọi đơn” cho từng khách trên Chalkline Store:

```sql runnable
SELECT customer_id,
       COUNT(*) AS all_orders,
       COUNT(*) FILTER (WHERE status = 'completed') AS completed_orders,
       ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'completed')
             / NULLIF(COUNT(*), 0), 2) AS completed_pct
FROM orders
WHERE customer_id IS NOT NULL
GROUP BY customer_id
ORDER BY customer_id;
```

WHERE giữ phạm vi đơn có khách đăng ký. FILTER chỉ giới hạn đầu vào cho phép đếm đi kèm; nó không loại đơn khỏi các phép đếm khác. Nếu đặt `status = 'completed'` trong WHERE, cả tử lẫn mẫu chỉ còn đơn completed và tỷ lệ sẽ thành 100% cho mọi nhóm còn lại.

### Chọn chính sách khi mẫu số bằng 0

NULLIF biến mẫu số 0 thành NULL để không chia cho 0. Tuy nhiên, đó chỉ là cách diễn đạt kỹ thuật; báo cáo còn phải quyết định hiển thị “chưa có đơn” hay 0%. Hai nhãn này mang ý nghĩa khác nhau. Truy vấn trên không tạo nhóm cho khách chưa có đơn; muốn giữ họ, cần bắt đầu từ customers và LEFT JOIN.

## PIVOT và UNPIVOT

### Đổi giữa một cột mỗi kỳ và một dòng mỗi kỳ

Phần trên vừa biến nhiều trạng thái thành nhiều cột đếm trên cùng một dòng. Đó là một dạng pivot. Giả sử đội bán hàng gửi chiều ngược lại. Mỗi dòng là doanh thu một cửa hàng, với q1 và q2 là hai cột đã có sẵn. Cửa hàng 1 có 12 và 18. Cửa hàng 2 có 7 và `NULL`. Báo cáo chung cần một dòng mỗi (store_id, quarter) để nối thêm quý 3 hoặc so sánh bằng window function.

Trước khi viết SQL, ghi bốn cặp (1, Q1, 12), (1, Q2, 18), (2, Q1, 7), (2, Q2, `NULL`). Mỗi dòng nguồn phải đẻ đúng hai dòng mang nhãn quý khác nhau. `NULL` ở cửa hàng 2 vẫn là một kết quả đang thiếu số liệu. Nếu yêu cầu chỉ lấy số liệu đã biết thì mới lọc bỏ dòng đó. Dùng `VALUES` cùng LATERAL để biến hai cột của từng dòng thành hai dòng, giữ nguyên store_id.

Theo hai đường từ cửa hàng 2. Mỗi đường lấy một tên quý và một ô trên cùng dòng nguồn.

![Mỗi hàng cửa hàng sinh hai dòng quý. Cửa hàng 2 tạo Q1 bằng 7 và Q2 bằng NULL.](/images/lessons/sql-unpivot-rows.svg)

Ô Q2 vẫn sinh một dòng vì `VALUES` có sẵn cặp Q2 cho mỗi cửa hàng. Hãy giữ dòng đó nếu báo cáo cần phân biệt một quý chưa có số với một quý bị bỏ khỏi danh sách.

```sql
WITH store_revenue(store_id, q1, q2) AS (
  VALUES (1, 12, 18), (2, 7, NULL)
)
SELECT s.store_id, v.quarter, v.revenue
FROM store_revenue s
CROSS JOIN LATERAL (VALUES ('Q1', s.q1), ('Q2', s.q2)) AS v(quarter, revenue)
ORDER BY s.store_id, v.quarter;
```

Để đổi ngược, `GROUP BY` store_id và chọn một phép tổng hợp cho mỗi quý, ví dụ `SUM`(revenue) `FILTER` (`WHERE` quarter = 'Q1'). Nếu một cửa hàng có nhiều dòng trong cùng quý, phép tổng hợp sẽ gộp chúng. Hãy kiểm tra khóa (store_id, quarter) trước khi pivot để phân biệt cộng hợp lệ với việc vô tình cộng bản ghi trùng. Nếu cần giữ `NULL` là thiếu số liệu, tránh COALESCE thành 0 trước khi nghiệp vụ xác nhận hai trạng thái tương đương.

## Kết luận

Conditional Aggregation giúp tạo nhiều chỉ số bằng CASE hoặc FILTER. Hãy kiểm tra grain, mẫu số khi tính tỷ lệ và phân biệt WHERE của truy vấn với FILTER của từng hàm.
