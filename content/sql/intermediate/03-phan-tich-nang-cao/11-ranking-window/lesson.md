---
schema_version: 1
id: sql-intermediate-ranking-window
title: Ranking Window Functions
description: 'Bài 11: ROW_NUMBER, RANK, DENSE_RANK và Top N per Group.'
order: 2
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
- sql-intermediate-conditional-aggregation
status: published
---

# Bài 11. Window Functions — Nền tảng và xếp hạng

Đội bán hàng đang xem tổng chi tiêu theo khách. Sau khi có tổng, họ muốn mở danh sách đơn và biết từng đơn đóng góp bao nhiêu vào tổng của đúng người mua. Hai màn hình dùng cùng dữ liệu, nhưng một dòng kết quả có hai ý nghĩa khác nhau. Màn hình đầu cần một dòng mỗi khách. Màn hình thứ hai cần một dòng mỗi đơn. Ta sẽ viết báo cáo thứ nhất bằng `GROUP BY`, rồi xem nên giữ gì khi chuyển sang báo cáo thứ hai.

Cả bốn bài trong chương dùng **chín đơn hàng minh họa** sau. Khách A có năm đơn, gồm hai đơn cùng ngày 02/06. Khách B có bốn đơn, gồm hai đơn cùng số tiền 300. Mỗi ví dụ SQL định nghĩa sẵn tập mẫu `window_orders` trong `WITH`, nên có thể chạy riêng. Các bài thực hành chấm điểm cuối bài vẫn dùng Chalkline Store và bảng được nêu trong đề.

| order_id | customer_id | order_date | amount |
| --- | --- | --- | --- |
| 101 | A | 2026-06-01 | 100 |
| 102 | A | 2026-06-02 | 200 |
| 103 | A | 2026-06-02 | 150 |
| 104 | A | 2026-06-03 | 300 |
| 105 | A | 2026-06-04 | 250 |
| 201 | B | 2026-06-01 | 100 |
| 202 | B | 2026-06-02 | 300 |
| 203 | B | 2026-06-03 | 300 |
| 204 | B | 2026-06-04 | 200 |

## GROUP BY

### Tính tổng chi tiêu theo khách

Từ chín đơn, gom các dòng có cùng `customer_id`. Viết các số tiền theo nhóm để kiểm tra trước khi chạy truy vấn. Giữ lại mã đơn ở bảng nháp giúp ta biết mỗi số đến từ đâu.

| customer_id | order_id trong nhóm | Phép tính |
| --- | --- | --- |
| A | 101, 102, 103, 104, 105 | 100 + 200 + 150 + 300 + 250 = 1000 |
| B | 201, 202, 203, 204 | 100 + 300 + 300 + 200 = 900 |

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, SUM(amount) AS customer_total
FROM window_orders
GROUP BY customer_id
ORDER BY customer_id;
```

| customer_id | customer_total |
| --- | --- |
| A | 1000 |
| B | 900 |

`GROUP BY customer_id` tạo hai nhóm. `SUM(amount)` đưa mỗi nhóm về một con số, nên chín dòng đầu vào cho hai dòng đầu ra. Ta đã trả lời khách A và B chi bao nhiêu, nhưng bảng tổng hợp không còn đơn 102 hay giá 200 của đơn đó. Từ riêng dòng `A | 1000`, ta không thể tính tỷ trọng cho từng đơn.

Cách đã học vẫn giải được: gom tổng theo khách trong một CTE, sau đó `JOIN` bảng tổng đó trở lại bảng đơn bằng `customer_id`. Khi nhu cầu chỉ là gắn một phép tính từ các dòng liên quan vào mỗi đơn đang có, SQL có thể làm trực tiếp bằng `OVER`.

## OVER ()

### Giữ từng đơn và gắn tổng của cả tập

Giữ `order_id` và `amount` ở danh sách `SELECT`. Viết `SUM(amount) OVER ()` ở cột kế tiếp. `OVER` biến phép tổng hợp ở đây thành phép tính cửa sổ. PostgreSQL tính một giá trị để gắn lên **dòng đang được tính**, rồi làm tương tự cho các dòng khác trong kết quả.

Ở dấu ngoặc trống chưa có quy tắc chia khách và chưa có thứ tự trong window. Toàn bộ chín đơn đầu vào thuộc một partition và cả partition được dùng cho phép cộng. Trước khi chạy, cộng hai tổng vừa có để dự đoán đơn 101 và 201 sẽ nhận gì ở cột mới.

![GROUP BY thu chín đơn về hai dòng tổng. OVER giữ chín dòng và gắn phép tính vào từng dòng.](/images/lessons/sql-window-group-vs-detail.svg)

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       SUM(amount) OVER () AS all_orders_total
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | all_orders_total |
| --- | --- | --- | --- |
| A | 101 | 100 | 1900 |
| A | 102 | 200 | 1900 |
| A | 103 | 150 | 1900 |
| A | 104 | 300 | 1900 |
| A | 105 | 250 | 1900 |
| B | 201 | 100 | 1900 |
| B | 202 | 300 | 1900 |
| B | 203 | 300 | 1900 |
| B | 204 | 200 | 1900 |

Cả hai đơn nhận **1900**, và bảy đơn còn lại cũng vậy. Khi dòng đang xét chuyển từ 101 sang 201, tập dùng để cộng vẫn gồm chín đơn. Do đó phép tính dùng cùng các số hạng. `ORDER BY` ở cuối câu chỉ đặt bảng xuất ra theo khách và mã đơn; phần `OVER ()` vẫn rỗng.

Báo cáo cần tổng của **người mua đơn đó**. Với đơn 102, lấy 200 chia cho 1900 sẽ trả lời tỷ trọng trong tổng của cả hai khách. Muốn mẫu số là 1000, phải giới hạn những dòng liên quan đến đơn 102 trước.

## PARTITION BY

### Tính tổng riêng của người mua

Đưa `PARTITION BY customer_id` vào `OVER`. Với dòng 102, PostgreSQL đọc partition A, gồm 101–105. Chưa đặt thứ tự trong window nên cả năm đơn của A tham gia, kể cả ba đơn có ngày bằng hoặc sau ngày của 102. Khi chuyển sang dòng 202, partition là B; phép cộng dùng bốn đơn 201–204. Hai phép tính dựa trên những tập dòng trong cùng một kết quả truy vấn.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       SUM(amount) OVER (PARTITION BY customer_id) AS customer_total
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | customer_total |
| --- | --- | --- | --- |
| A | 101 | 100 | 1000 |
| A | 102 | 200 | 1000 |
| A | 103 | 150 | 1000 |
| A | 104 | 300 | 1000 |
| A | 105 | 250 | 1000 |
| B | 201 | 100 | 900 |
| B | 202 | 300 | 900 |
| B | 203 | 300 | 900 |
| B | 204 | 200 | 900 |

Cột `customer_total` có năm giá trị 1000 và bốn giá trị 900, nhưng bảng vẫn có chín đơn. `PARTITION BY` thay đổi phạm vi phép tính trên mỗi dòng. Ở ví dụ trước, `GROUP BY` thay đổi grain của bảng đầu ra thành một dòng mỗi khách.

Bây giờ có đủ tử số và mẫu số. Đọc cột `customer_total` qua một CTE rồi tính phần trăm. Dự đoán đơn 102 có tỷ trọng 20% trong A. Đơn 202 có số tiền 300 và mẫu số 900, nên tỷ trọng làm tròn là 33,33%. `NULLIF` để tỷ trọng là NULL nếu tổng bằng 0.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
), shares AS (
    SELECT customer_id, order_id, amount,
           SUM(amount) OVER (PARTITION BY customer_id) AS customer_total
    FROM window_orders
)
SELECT customer_id, order_id, amount, customer_total,
       ROUND(100.0 * amount / NULLIF(customer_total, 0), 2) AS share_pct
FROM shares
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | customer_total | share_pct |
| --- | --- | --- | --- | --- |
| A | 101 | 100 | 1000 | 10.00 |
| A | 102 | 200 | 1000 | 20.00 |
| A | 103 | 150 | 1000 | 15.00 |
| A | 104 | 300 | 1000 | 30.00 |
| A | 105 | 250 | 1000 | 25.00 |
| B | 201 | 100 | 900 | 11.11 |
| B | 202 | 300 | 900 | 33.33 |
| B | 203 | 300 | 900 | 33.33 |
| B | 204 | 200 | 900 | 22.22 |

Trong báo cáo này, cùng số tiền 300 có thể chiếm tỷ trọng khác nhau ở hai khách. Sang yêu cầu lấy đơn lớn nhất, ta cũng cần so đơn với đúng người mua. Tuy nhiên, biết tổng của partition chưa giúp ta chỉ ra đơn nào đứng đầu.

## ORDER BY trong OVER và ROW_NUMBER

### Gán vị trí cho đơn theo giá trị trong mỗi khách

Giữ `PARTITION BY customer_id`, rồi đặt `ORDER BY amount DESC` **bên trong** `OVER`. Ta muốn đọc các đơn từ số tiền lớn xuống nhỏ, riêng trong từng khách. A sẽ có thứ tự mã 104, 105, 102, 103, 101. Ở B, hai đơn 202 và 203 cùng giá 300. Nếu màn hình chỉ có một vị trí đầu, ta cần quyết định đơn nào giữ vị trí đó. Chọn quy tắc mã nhỏ đứng trước bằng cách thêm `order_id` sau `amount DESC`.

`ROW_NUMBER()` gắn 1 cho dòng đầu trong thứ tự vừa xác định, 2 cho dòng kế, rồi tiếp tục đến cuối partition. Sang B, số bắt đầu lại từ 1. Truy vấn vẫn hiển thị theo mã đơn để người đọc thấy sự khác nhau giữa thứ tự tính và thứ tự xem.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY amount DESC, order_id) AS row_num
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | row_num |
| --- | --- | --- | --- |
| A | 101 | 100 | 5 |
| A | 102 | 200 | 3 |
| A | 103 | 150 | 4 |
| A | 104 | 300 | 1 |
| A | 105 | 250 | 2 |
| B | 201 | 100 | 4 |
| B | 202 | 300 | 1 |
| B | 203 | 300 | 2 |
| B | 204 | 200 | 3 |

Đọc đơn 101 ở dòng đầu bảng. `row_num` bằng 5 vì đây là đơn nhỏ nhất của A. Đơn 104 nằm phía dưới khi hiển thị nhưng nhận số 1. Thứ tự trong `OVER` dùng để đánh số; `ORDER BY customer_id, order_id` ở ngoài dùng để trình bày bảng. Nếu bỏ `ORDER BY` cuối câu, PostgreSQL không cam kết thứ tự trả kết quả.

Bây giờ thử bỏ `order_id` khỏi `OVER` và chỉ giữ `ORDER BY amount DESC`. Với khóa sắp đó, 202 và 203 cùng có giá trị 300, nên PostgreSQL không cam kết đơn nào nhận số 1. Kết quả có thể đổi khi thứ tự dữ liệu đầu vào hoặc cách thực thi thay đổi. Trên PostgreSQL 16.15, khi `VALUES` liệt kê 202 trước 203, đơn 202 nhận 1. Đảo vị trí hai dòng đó trong `VALUES` thì 203 nhận 1. Vì vậy một lần chạy cho 202 = 1 không chứng minh khóa phụ là thừa. Thêm `order_id` biến thứ tự này thành một quy tắc xác định.

Bây giờ báo cáo đổi yêu cầu: hai đơn cùng số tiền phải được công nhận cùng hạng. Ta vẫn cần hai vị trí riêng để hiển thị ổn định, và cần một cột khác thể hiện đồng hạng.

## RANK và DENSE_RANK

### Đọc hai đơn 300 của khách B

Khi tính hạng theo số tiền, chỉ đưa `amount DESC` vào thứ tự của `RANK` và `DENSE_RANK`. Hai đơn có cùng giá trị trên **tất cả biểu thức sắp xếp trong cửa sổ đó** là các dòng ngang hàng, hay *peer rows*. Theo quy tắc này, 202 và 203 ngang hàng. Với `ROW_NUMBER`, hai đơn vẫn nhận vị trí 1, 2 nhờ khóa phụ `order_id`.

![Khách B có thứ tự 202, 203, 204, 201. Hai đơn 300 chia hạng 1; đơn 200 có RANK bằng 3 và DENSE_RANK bằng 2.](/images/lessons/sql-window-order-ranks.svg)

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY amount DESC, order_id) AS row_num,
           RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS amount_rank,
           DENSE_RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS amount_level
    FROM window_orders
ORDER BY customer_id, row_num;
```

| customer_id | order_id | amount | row_num | amount_rank | amount_level |
| --- | --- | --- | --- | --- | --- |
| A | 104 | 300 | 1 | 1 | 1 |
| A | 105 | 250 | 2 | 2 | 2 |
| A | 102 | 200 | 3 | 3 | 3 |
| A | 103 | 150 | 4 | 4 | 4 |
| A | 101 | 100 | 5 | 5 | 5 |
| B | 202 | 300 | 1 | 1 | 1 |
| B | 203 | 300 | 2 | 1 | 1 |
| B | 204 | 200 | 3 | 3 | 2 |
| B | 201 | 100 | 4 | 4 | 3 |

`RANK` lấy vị trí đầu tiên của nhóm ngang hàng làm hạng. Hai đơn 300 đứng ở vị trí 1 và 2, nên cả hai nhận hạng 1. Khi đến đơn 204 giá 200, hai dòng đã đứng trước nó. Hạng tiếp theo là 3. `DENSE_RANK` đếm số **mức tiền khác nhau** đã đi qua. Mức 300 là 1, mức 200 là 2 và mức 100 là 3. Với A, các giá trị đều khác nhau, nên ba cách cho cùng dãy số.

Thử dự đoán nếu thêm `order_id` vào `ORDER BY` của chính `RANK`. Hai khóa của 202 và 203 khi đó là `(300, 202)` và `(300, 203)`, nên hai dòng nhận hạng 1 và 2 riêng. Muốn giữ đồng hạng theo tiền, chỉ dùng mã ở `ROW_NUMBER` hoặc trong thứ tự hiển thị.

## Top N per Group

### Lọc sau khi đã biết vị trí mỗi đơn

Đội bán hàng muốn lấy tối đa hai đơn giá trị lớn nhất của mỗi khách. Từ bảng ngay trên, lấy hai dòng đầu A và hai dòng đầu B theo `row_num`. Nếu thử đặt `ROW_NUMBER() OVER (...) <= 2` trực tiếp vào `WHERE` của cùng cấp truy vấn, PostgreSQL sẽ từ chối với thông báo `ERROR: window functions are not allowed in WHERE`. Ở cấp đó, `WHERE` chọn tập đầu vào **trước** khi window tính vị trí. Chuyển phần đánh số vào CTE `ranked`, rồi dùng `WHERE` bên ngoài để lọc cột đã tính.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
), ranked AS (
    SELECT customer_id, order_id, amount,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY amount DESC, order_id) AS row_num,
           RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS amount_rank,
           DENSE_RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS amount_level
    FROM window_orders
)
SELECT customer_id, order_id, amount, row_num
FROM ranked
WHERE row_num <= 2
ORDER BY customer_id, row_num;
```

| customer_id | order_id | amount | row_num |
| --- | --- | --- | --- |
| A | 104 | 300 | 1 |
| A | 105 | 250 | 2 |
| B | 202 | 300 | 1 |
| B | 203 | 300 | 2 |

Báo cáo này lấy đúng hai dòng khi một khách có đủ hai đơn. Cùng bảng `ranked`, thử thay riêng điều kiện bên ngoài để xem tác động của quy tắc đồng hạng:

| Điều kiện ngoài CTE | Câu hỏi nghiệp vụ | Đơn của A được giữ | Đơn của B được giữ |
| --- | --- | --- | --- |
| `row_num <= 2` | Tối đa hai chỗ, dùng mã đơn nếu cùng tiền | 104, 105 | 202, 203 |
| `amount_rank <= 2` | Lấy đến hạng 2 và giữ đầy đủ các dòng đồng hạng | 104, 105 | 202, 203 |
| `amount_level <= 2` | Lấy hai mức tiền khác nhau cao nhất và mọi đơn ở các mức đó | 104, 105 | 202, 203, 204 |

Hai quy tắc đầu cho đúng cùng danh sách **với dữ liệu này**, vì B đồng hạng ở vị trí đầu và đã chiếm hai chỗ. Thử lấy riêng khách B và đổi ngưỡng thành 1: `row_num` chỉ giữ 202, còn hai cách giữ đồng hạng đều giữ 202 và 203. Hãy dự đoán số dòng trước khi đổi điều kiện.

Trong CTE `ranked`, `RANK` và `DENSE_RANK` lặp lại cùng cửa sổ `PARTITION BY customer_id ORDER BY amount DESC`. Mệnh đề `WINDOW` cho phép đặt tên cửa sổ một lần rồi gọi lại: thêm `WINDOW by_amount AS (PARTITION BY customer_id ORDER BY amount DESC)` ngay sau `FROM window_orders`, rồi viết `RANK() OVER by_amount` và `DENSE_RANK() OVER by_amount`. Kết quả không đổi. `ROW_NUMBER` vẫn giữ `OVER` riêng vì thứ tự của nó có thêm `order_id`. Một số hệ quản trị khác có mệnh đề `QUALIFY` để lọc trực tiếp theo kết quả window ở cùng cấp truy vấn. PostgreSQL 16 không có mệnh đề này và báo `syntax error`, nên ta vẫn lọc qua CTE như trên.

### Khi đồng hạng nằm ngay ở vị trí cắt

Giữ chín đơn và thử thay đúng một giá trị. Cho đơn 102 của A tăng từ 200 lên 250. Đơn 104 vẫn đứng đầu với 300. Bây giờ có hai đơn cùng cạnh tranh vị trí thứ hai, 102 và 105, đều có số tiền 250.

| order_id | amount | row_num | amount_rank | amount_level |
| ---: | ---: | ---: | ---: | ---: |
| 104 | 300 | 1 | 1 | 1 |
| 102 | 250 | 2 | 2 | 2 |
| 105 | 250 | 3 | 2 | 2 |

Trong câu SQL ngay trên, đổi giá của 102 trong `VALUES` thành 250. Với `WHERE row_num <= 2`, đơn 102 lấy chỗ cuối vì mã 102 nhỏ hơn 105. Nếu đổi thành `WHERE amount_rank <= 2`, cả 102 và 105 cùng qua ngưỡng. A có ba đơn kết quả dù yêu cầu là “đến hạng 2”. `amount_level <= 2` cũng giữ ba ở A, vì 300 và 250 là hai mức tiền đầu tiên. Ở B, hai cách dùng hạng vẫn khác nhau như bảng trước vì B đồng hạng ngay ở mức cao nhất.

Bài này chọn đơn dựa vào vị trí trong partition. Sang bài tiếp theo, bài toán chuyển thành tính tổng tiền **đến đơn đang xét**. Lúc ấy cùng một partition có thể cung cấp ít dòng hoặc nhiều dòng tùy vị trí và cách đặt ranh giới. Đó là lý do cần đọc window frame.
