---
schema_version: 1
id: sql-intermediate-aggregate-window
title: Aggregate Window Functions
description: 'Bài 12: SUM/AVG/COUNT/MIN/MAX, frame và running/moving aggregate.'
order: 3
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
- sql-intermediate-ranking-window
status: published
---

# Bài 12. Aggregate Window Functions — Hiểu Window Frame trước khi tính lũy kế

Trong bài trước, đơn 102 giữ nguyên số tiền 200 và nhận thêm tổng chi tiêu 1000 của khách A. Bộ phận đối soát bây giờ cần hai cột khác. Cột thứ nhất ghi tổng đã phát sinh ngay sau khi xử lý từng đơn. Cột thứ hai ghi tổng đến hết ngày của đơn đó. Hai cột sẽ khác nhau vào ngày 02/06: ngày này có cả đơn 102 lẫn 103. Muốn giải thích tại sao, hãy theo dõi dữ liệu mà phép cộng được phép đọc ở từng dòng.

## PARTITION BY, ORDER BY và Window Frame

### Chọn tập dòng cho một phép tính

Hãy bắt đầu ở đơn 102. Nó thuộc khách A, nên đơn của B chưa bao giờ là đầu vào của phép cộng cho đơn này. Đó là quyết định của `PARTITION BY customer_id`. Hai partition chỉ là hai tập dòng mà truy vấn đang tính. Việc chia tập này không nói gì về cách PostgreSQL tổ chức bảng trên đĩa.

Đọc các đơn của A theo ngày, rồi theo mã đơn để dòng 102 đứng trước dòng 103. Đây là quyết định về thứ tự bên trong `OVER`. Ta đã biết đơn nào đứng trước và đơn nào đứng sau; vẫn còn phải chọn **đọc đến đâu**. Nếu cần tổng ngay sau đơn 102, phép cộng chỉ đọc 101 và 102. Nếu cần tổng đến hết ngày 02/06, ta đọc thêm 103, nhưng vẫn dừng trước 104. Tập những dòng thực sự đưa vào phép cộng cho một dòng đang xét gọi là **window frame**.

![Chín đơn chia thành hai partition. Chọn một đơn để xem những dòng được đưa vào SUM và kết quả của phép cộng.](/images/lessons/sql-window-frame-explorer.svg)

Trong hình, hai khung A và B cho biết partition. Viền quanh một đơn chỉ **dòng đang xét**. Nền tô là những dòng được đưa vào phép tính cho đơn đó. Với đơn 102 và chế độ ROWS lũy kế, hai dòng được tô có số tiền 100 và 200, tổng 300. Đơn 104 và 105 ở ngay trong partition A nhưng nằm ngoài frame. Khi chọn 103, frame có thêm 150 và tổng thành 450. Chọn 201 thì chuyển sang partition B. Tại đây chỉ có số 100 đi vào phép tính ở dòng đầu.

Ở bài Ranking, ta chỉ cần partition và thứ tự để gán vị trí. Đối với `SUM` bên trong window, hai thông tin đó chưa đủ để biết cần cộng bao nhiêu dòng. PostgreSQL có quy tắc mặc định để dùng khi ta bỏ qua phần khai báo frame.

## Default Window Frame trong PostgreSQL

### OVER () trên năm đơn của A

Trước tiên hãy giới hạn đầu vào ở khách A bằng `WHERE`. Tại cấp truy vấn này, `WHERE` đã xử lý xong trước khi `SUM` cửa sổ chạy. Năm dòng của A là toàn bộ đầu vào. `OVER ()` không chia chúng thêm và cũng không đặt thứ tự bên trong window. Mỗi dòng dùng cả năm giá trị: 100 + 200 + 150 + 300 + 250 = 1000.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id, amount, SUM(amount) OVER () AS input_total
FROM window_orders
WHERE customer_id = 'A'
ORDER BY order_id;
```

| order_id | amount | input_total |
| --- | --- | --- |
| 101 | 100 | 1000 |
| 102 | 200 | 1000 |
| 103 | 150 | 1000 |
| 104 | 300 | 1000 |
| 105 | 250 | 1000 |

Dòng 101 vẫn nhận 1000 dù nó có ngày sớm nhất. Phép tính chưa có ranh giới “đến ngày của 101”. `ORDER BY order_id` đặt bảng kết quả theo mã để dễ đọc. Chỗ quyết định frame vẫn ở bên trong `OVER`.

### Có PARTITION BY, chưa có ORDER BY trong OVER

Bây giờ đưa cả chín đơn trở lại, nhưng lần này thêm `PARTITION BY customer_id`. Muốn biết con số của đơn 203, trước hết tìm tập của B. Hãy cộng 100 + 300 + 300 + 200 trước khi mở bảng kết quả. Vì vẫn chưa sắp thứ tự trong window, PostgreSQL dùng toàn bộ partition ở mọi dòng. A nhận 1000 lặp lại trên năm dòng của A; B nhận 900 lặp lại trên bốn dòng của B.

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

### Thêm ORDER BY ngày và để PostgreSQL chọn frame

Đưa `ORDER BY order_date` vào ngay sau partition. Ta vẫn chưa tự khai báo frame, nhưng giờ PostgreSQL có một thứ tự để đặt điểm cuối. Trong PostgreSQL 16, frame mặc định khi có `ORDER BY` tương đương với dòng sau:

> `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`

`BETWEEN` mở một cặp ranh giới. `UNBOUNDED PRECEDING` đặt điểm đầu ở đầu partition, nên ở đây đơn 101 tham gia cả khi đang tính đơn 104. `RANGE` xét các giá trị của thứ tự trong window. Với nó, ranh giới cuối `CURRENT ROW` dừng ở **dòng cuối cùng cùng giá trị sắp xếp** với dòng đang xét. Vì chỉ sắp theo `order_date`, cả 102 và 103 cùng ở ngày 02/06. Dù đang đọc mã nào trong hai mã đó, phép cộng vẫn đi qua trọn ngày 02/06.

Trước khi chạy, hãy đọc bảng tính tay của riêng A. Các giá trị viết theo mã để dễ kiểm tra. Thứ tự giữa các đơn cùng ngày không ảnh hưởng phép cộng của frame này.

| order_id | amount | Các giá trị tham gia | SUM |
| ---: | ---: | --- | ---: |
| 101 | 100 | 100 | 100 |
| 102 | 200 | 100 + 200 + 150 | 450 |
| 103 | 150 | 100 + 200 + 150 | 450 |
| 104 | 300 | 100 + 200 + 150 + 300 | 750 |
| 105 | 250 | 100 + 200 + 150 + 300 + 250 | 1000 |

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_date) AS through_date
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | through_date |
| --- | --- | --- | --- |
| A | 101 | 100 | 100 |
| A | 102 | 200 | 450 |
| A | 103 | 150 | 450 |
| A | 104 | 300 | 750 |
| A | 105 | 250 | 1000 |
| B | 201 | 100 | 100 |
| B | 202 | 300 | 400 |
| B | 203 | 300 | 700 |
| B | 204 | 200 | 900 |

Số 450 ở đơn 102 có cả 150 của đơn 103. Ranh giới đang đọc **ngày** của đơn 102. Đến đơn 104 vào 03/06, điểm cuối dịch sang ngày kế và tổng tăng lên 750. Nếu báo cáo chốt theo ngày, hai giá trị 450 là điều ta cần. Nếu cần biết tổng ngay sau từng đơn, phải làm rõ ngày 02/06 có hai vị trí riêng.

## Peer Rows

### So từng biểu thức trong ORDER BY

Hai dòng là *peer rows* khi chúng bằng nhau trên **toàn bộ** biểu thức trong `ORDER BY` của window và thuộc cùng partition. Đơn 102 và 103 có cùng ngày. Chúng trở thành hai nhóm khác nhau khi thêm mã đơn vào khóa sắp xếp:

| Thứ tự của window | Khóa của đơn 102 | Khóa của đơn 103 | Nhóm ngang hàng |
| --- | --- | --- | --- |
| `ORDER BY order_date` | 2026-06-02 | 2026-06-02 | Một nhóm có cả hai đơn |
| `ORDER BY order_date, order_id` | (2026-06-02, 102) | (2026-06-02, 103) | Hai nhóm, mỗi nhóm một đơn |

Đây là cùng chín đơn, chỉ thay cách so khóa. Cùng ngày 02/06 ở khách B, đơn 202 vẫn ở partition B nên không thể ghép vào nhóm ngang hàng của A. Trong mô phỏng, chọn 102 rồi nhìn cả hai dòng được tô ở ngày 02/06 khi dùng RANGE theo ngày. Chuyển sang ROWS lũy kế để xem đơn 103 chờ đến lượt của nó. Lần chuyển này đổi **cả thứ tự lẫn cách đặt ranh giới**. Để tách hai tác động, ta cần đặt các cách tính cạnh nhau.

## ROWS và RANGE

### Tách tác động của thứ tự khỏi tác động của frame

`ROWS` dùng vị trí các dòng trong thứ tự window. Trong `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`, điểm cuối là đúng vị trí đang tính. Khi sắp theo ngày rồi mã, vị trí của 102 nằm sau 101 và trước 103, nên tổng của 102 là 100 + 200 = 300.

Thử đọc **hai cặp cột** trong bảng sau. Cặp đầu giữ cùng frame mặc định rồi đổi thứ tự từ chỉ ngày sang ngày và mã. Cặp sau giữ cùng thứ tự ngày và mã rồi đổi frame từ mặc định sang ROWS tường minh. Dự đoán cặp nào sẽ đổi số của 102.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id,
       SUM(amount) OVER (PARTITION BY customer_id) AS no_order,
       SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_date) AS range_by_date,
       SUM(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS rows_by_date_and_id,
       SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS range_by_date_and_id
FROM window_orders
WHERE customer_id = 'A'
ORDER BY order_id;
```

| order_id | no_order | range_by_date | rows_by_date_and_id | range_by_date_and_id |
| --- | --- | --- | --- | --- |
| 101 | 1000 | 100 | 100 | 100 |
| 102 | 1000 | 450 | 300 | 300 |
| 103 | 1000 | 450 | 450 | 450 |
| 104 | 1000 | 750 | 750 | 750 |
| 105 | 1000 | 1000 | 1000 | 1000 |

Hai cột `range_by_date` và `range_by_date_and_id` khác nhau tại 102: thêm mã đơn khiến nhóm ngang hàng của nó chỉ còn chính nó. Hai cột cuối giống nhau vì ngày và mã đã cho mỗi đơn một vị trí riêng. Lúc ấy RANGE dừng ở cuối nhóm một dòng, còn ROWS dừng ở vị trí hiện tại. Chúng trùng kết quả vì khóa sắp xếp của ví dụ là duy nhất.

Giữ `ROWS` nhưng bỏ mã đơn trong `OVER` để kiểm tra vấn đề còn lại:

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id,
       SUM(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS running_total
FROM window_orders
WHERE customer_id = 'A'
ORDER BY order_id;
```

PostgreSQL được phép đọc 102 trước hoặc sau 103 trong nhóm có cùng ngày. Nếu 102 được đọc trước, hai tổng theo mã 102, 103 là 300, 450. Nếu 103 được đọc trước, tổng ở 103 là 250 và ở 102 là 450. `ORDER BY order_id` ở cuối chỉ trình bày kết quả, nên không quyết định thứ tự cộng giữa hai đơn. Với yêu cầu “cộng ngay sau từng đơn”, hãy đặt quy tắc phá hòa ngay trong `OVER`.

## Ranh giới của frame

### Giữ dòng 103 và thay từng đầu mút

Ghi thứ tự của A ra trước: 101, 102, **103**, 104, 105. Ta giữ nguyên partition và thứ tự này. Trong ROWS, `1 PRECEDING` ở dòng 103 chỉ vị trí liền trước (102), còn `1 FOLLOWING` chỉ vị trí liền sau (104). `CURRENT ROW` là 103. Dùng `UNBOUNDED PRECEDING` hoặc `UNBOUNDED FOLLOWING` để chạm đầu hoặc cuối partition.

| Khai báo sau `ROWS BETWEEN` | Các đơn của A ở frame tại 103 | Phép tính |
| --- | --- | --- |
| `UNBOUNDED PRECEDING AND CURRENT ROW` | 101, 102, 103 | 100 + 200 + 150 = 450 |
| `1 PRECEDING AND CURRENT ROW` | 102, 103 | 200 + 150 = 350 |
| `1 PRECEDING AND 1 FOLLOWING` | 102, 103, 104 | 200 + 150 + 300 = 650 |
| `CURRENT ROW AND UNBOUNDED FOLLOWING` | 103, 104, 105 | 150 + 300 + 250 = 700 |
| `UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` | 101, 102, 103, 104, 105 | 100 + 200 + 150 + 300 + 250 = 1000 |

Trong ví dụ kiểm tra, năm phép cộng đọc cùng đầu vào trong `calculations`; truy vấn ngoài chỉ **hiện** dòng 103. Đặt `WHERE order_id = 103` vào trong CTE sẽ bỏ hết các đơn khác trước khi tạo frame.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
), calculations AS (
    SELECT order_id,
           SUM(amount) OVER (
               PARTITION BY customer_id ORDER BY order_date, order_id
               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
           ) AS from_start,
           SUM(amount) OVER (
               PARTITION BY customer_id ORDER BY order_date, order_id
               ROWS BETWEEN 1 PRECEDING AND CURRENT ROW
           ) AS previous_one,
           SUM(amount) OVER (
               PARTITION BY customer_id ORDER BY order_date, order_id
               ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING
           ) AS around_one,
           SUM(amount) OVER (
               PARTITION BY customer_id ORDER BY order_date, order_id
               ROWS BETWEEN CURRENT ROW AND UNBOUNDED FOLLOWING
           ) AS through_end,
           SUM(amount) OVER (
               PARTITION BY customer_id ORDER BY order_date, order_id
               ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
           ) AS whole_partition
    FROM window_orders
)
SELECT *
FROM calculations
WHERE order_id = 103;
```

| order_id | from_start | previous_one | around_one | through_end | whole_partition |
| --- | --- | --- | --- | --- | --- |
| 103 | 450 | 350 | 650 | 700 | 1000 |

Thử dự đoán khi chuyển dòng hiện tại sang 101 trong cách thứ ba. Chỉ còn 101 và 102, tổng 300, vì không có vị trí trước 101 trong A. PostgreSQL dùng phần thực sự có trong partition. Không có một dòng trống hay một số 0 được thêm vào.

## Running Total

### Ghi tổng ngay sau mỗi đơn đã xử lý

Từ phép tính thứ nhất, ta có đúng hai ranh giới cần cho báo cáo sau giao dịch. Bắt đầu ở đơn đầu tiên của mỗi khách. Dừng ở chính đơn đang tính. Lấy ngày rồi mã làm thứ tự để các đơn cùng ngày có vị trí rõ ràng. Tại A, sau 101 tổng là 100, thêm đơn 102 thành 300, thêm đơn 103 thành 450. Tại B, đơn 201 bắt đầu lại từ 100, dù A vừa kết thúc ở 1000.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, order_date, amount,
       SUM(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS running_total
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | order_date | amount | running_total |
| --- | --- | --- | --- | --- |
| A | 101 | 2026-06-01 | 100 | 100 |
| A | 102 | 2026-06-02 | 200 | 300 |
| A | 103 | 2026-06-02 | 150 | 450 |
| A | 104 | 2026-06-03 | 300 | 750 |
| A | 105 | 2026-06-04 | 250 | 1000 |
| B | 201 | 2026-06-01 | 100 | 100 |
| B | 202 | 2026-06-02 | 300 | 400 |
| B | 203 | 2026-06-03 | 300 | 700 |
| B | 204 | 2026-06-04 | 200 | 900 |

Hãy kiểm tra cột tổng ở đơn cuối của mỗi khách. Vì frame tại đây đã chạm đến cuối partition, kết quả khớp với báo cáo `GROUP BY` ở bài trước. Các dòng trước vẫn giữ con số đúng lúc xử lý từng đơn.

## Moving Average

### Lấy trung bình của ba đơn gần nhất

Tổng lũy kế trả lời đã chi bao nhiêu kể từ đầu. Để theo dõi mức tiền của các đơn gần đây, đội bán hàng muốn mỗi dòng hiển thị trung bình của **ba đơn gần nhất tính cả đơn hiện tại**. Ta đã có thứ tự xử lý. Lần này điểm đầu phải lùi tối đa hai vị trí và dịch theo dòng hiện tại. Vì dòng hiện tại được tính thêm một lần, `2 PRECEDING` cho tối đa ba dòng. `3 PRECEDING` sẽ cho tối đa bốn.

Tại đơn 101 chỉ có 100, vậy mẫu số của AVG là 1. Đơn 102 có 100 và 200, nên mẫu số là 2. Đến 103 thì đủ ba số. Khi sang 104, 101 rời frame và 104 đi vào: phép tính trở thành (200 + 150 + 300) / 3. Chọn 104 trong mô phỏng ở chế độ ba dòng để xác định ba giá trị tham gia trước khi kiểm tra AVG.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, order_date, amount,
       ROUND(AVG(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
       ), 2) AS moving_avg
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | order_date | amount | moving_avg |
| --- | --- | --- | --- | --- |
| A | 101 | 2026-06-01 | 100 | 100.00 |
| A | 102 | 2026-06-02 | 200 | 150.00 |
| A | 103 | 2026-06-02 | 150 | 150.00 |
| A | 104 | 2026-06-03 | 300 | 216.67 |
| A | 105 | 2026-06-04 | 250 | 233.33 |
| B | 201 | 2026-06-01 | 100 | 100.00 |
| B | 202 | 2026-06-02 | 300 | 200.00 |
| B | 203 | 2026-06-03 | 300 | 233.33 |
| B | 204 | 2026-06-04 | 200 | 266.67 |

Ba dòng của 104 chỉ trải trên hai ngày: 02/06 và 03/06. Với báo cáo “ba ngày gần nhất”, cần xác định khoảng ngày theo lịch và cách xử lý các ngày không có đơn. Cách đếm ba vị trí của ví dụ này sẽ không tự điền các ngày còn thiếu.

Khi cần khoảng theo lịch, dùng `RANGE` với độ lệch kiểu `INTERVAL` trên cột ngày. `SUM(amount) OVER (PARTITION BY customer_id ORDER BY order_date RANGE BETWEEN INTERVAL '1 day' PRECEDING AND CURRENT ROW)` cộng các đơn của ngày hiện tại và ngày liền trước. Tại 104 (03/06), frame gồm 102, 103 và 104, tổng 650. Tại 105 (04/06), chỉ còn 104 và 105, tổng 550. Một ngày không có đơn chỉ đơn giản là không góp dòng nào vào frame. PostgreSQL 16 còn có đơn vị `GROUPS`, đếm theo nhóm ngang hàng thay vì theo dòng, và tùy chọn `EXCLUDE` để bỏ dòng hiện tại hoặc nhóm ngang hàng của nó khỏi frame. Tài liệu PostgreSQL ở cuối bài mô tả hai tùy chọn này.

### Khi frame có ô NULL

Mẫu số ở trên là 1, 2, 3 vì đơn nào cũng có số tiền. Giả sử đơn 102 chưa ghi số tiền, nên `amount` của nó là `NULL`. Dòng 102 vẫn nằm trong frame, vì frame chọn dòng theo vị trí. Tuy nhiên `AVG`, `SUM` và `COUNT(amount)` bỏ qua giá trị `NULL`, giống `COUNT(o.order_id)` trong bài Conditional Aggregation. Chỉ `COUNT(*)` đếm mọi dòng của frame. Truy vấn dưới đây chỉ dùng năm đơn của A. Mệnh đề `WINDOW` (đã gặp ở bài Ranking) đặt tên frame `last_three` một lần để bốn cột đọc cùng một frame.

Trước khi chạy, dự đoán dòng 103: frame gồm 101, 102 và 103, nhưng chỉ có hai giá trị là 100 và 150.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', NULL),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250)
)
SELECT order_id, amount,
       ROUND(AVG(amount) OVER last_three, 2) AS moving_avg,
       SUM(amount) OVER last_three AS amount_sum,
       COUNT(amount) OVER last_three AS amount_count,
       COUNT(*) OVER last_three AS row_count
FROM window_orders
WINDOW last_three AS (
    PARTITION BY customer_id ORDER BY order_date, order_id
    ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
)
ORDER BY order_id;
```

| order_id | amount | moving_avg | amount_sum | amount_count | row_count |
| --- | --- | --- | --- | --- | --- |
| 101 | 100 | 100.00 | 100 | 1 | 1 |
| 102 | NULL | 100.00 | 100 | 1 | 2 |
| 103 | 150 | 125.00 | 250 | 2 | 3 |
| 104 | 300 | 225.00 | 450 | 2 | 3 |
| 105 | 250 | 233.33 | 700 | 3 | 3 |

Tại 103, `row_count` là 3 nhưng `amount_count` là 2, nên `AVG` bằng 250 / 2 = 125, không phải 250 / 3. Tại 102, frame có hai dòng nhưng chỉ một giá trị, nên `AVG` vẫn là 100. Tại 104, 101 rời frame; frame còn `NULL`, 150 và 300, nên `AVG` bằng 450 / 2 = 225. Đến 105, dòng `NULL` đã rời frame và mẫu số trở lại 3. Nếu báo cáo coi đơn thiếu số tiền là 0, hãy viết `COALESCE(amount, 0)` bên trong `AVG`. Khi đó mẫu số bằng số dòng của frame.

## Đọc lại frame trước khi chọn hàm

| Khai báo | Cách xác định phạm vi |
| --- | --- |
| Không có `PARTITION BY` | Một partition gồm toàn bộ các dòng đầu vào ở cấp truy vấn hiện tại |
| Có hoặc không có `PARTITION BY`, nhưng thiếu `ORDER BY` trong `OVER` | Frame mặc định bao gồm toàn bộ partition |
| Có `ORDER BY` trong `OVER`, chưa có frame tường minh | Default RANGE từ đầu partition đến hết nhóm ngang hàng của dòng đang xét |
| Có frame tường minh | Dùng đơn vị và hai ranh giới đã khai báo, giới hạn trong partition |

`SUM`, `AVG`, `COUNT`, `MIN` và `MAX` dùng các dòng trong frame khi gọi dưới dạng window. Bảng trên quy định frame; có những hàm có `OVER` lấy dữ liệu theo cách khác. Ở bài tiếp theo, ta sẽ giữ cùng thứ tự và đối chiếu `LAG` lấy một vị trí trước với `LAST_VALUE` đọc tận cùng của frame.

[PostgreSQL 16 — Window function calls](https://www.postgresql.org/docs/16/sql-expressions.html#SYNTAX-WINDOW-FUNCTIONS)
