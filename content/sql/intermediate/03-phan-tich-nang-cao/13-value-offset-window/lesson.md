---
schema_version: 1
id: sql-intermediate-value-offset-window
title: Value / Offset Functions
description: 'Bài 13: LAG, LEAD, FIRST_VALUE, LAST_VALUE, NTH_VALUE.'
order: 4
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
  - ordered_at
  - status
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-aggregate-window
status: published
---

# Bài 13. Value / Offset Functions — Đọc giá trị ở dòng khác

Tổng lũy kế đặt một con số cạnh mỗi đơn. Lần này đội bán hàng chỉ muốn đối chiếu hai đơn liền nhau: đơn đang xem lớn hơn hay nhỏ hơn đơn ngay trước của cùng khách? Ở đơn 103, cả 102 và 104 đều gần nó trong thứ tự. Ta cần chỉ đúng một dòng rồi đọc số tiền trên dòng đó.

Giữ chín đơn và thứ tự ngày, mã đơn của bài trước. Ngày cho biết trình tự xử lý. Mã đơn làm rõ thứ tự của 102 và 103 khi cùng ngày. Khách B vẫn có một partition riêng.

## LAG và LEAD

### Tìm đơn liền trước và đơn liền sau

Đặt con trỏ ở đơn 103. Trong dãy của A, một vị trí về trước là 102, có số tiền 200. Một vị trí về sau là 104, có số tiền 300. Đơn 103 có giá 150, thấp hơn đơn trước 50. Hình dưới đánh dấu hai hướng đọc.

![Tại đơn 103 có số tiền 150, LAG đưa về đơn 102 có số tiền 200. LEAD đưa sang đơn 104 có số tiền 300.](/images/lessons/sql-window-order-neighbors.svg)

`LAG(amount)` đọc `amount` ở dòng trước rồi đặt số đó cạnh dòng đang xét. `PARTITION BY customer_id` xác định danh sách được phép tra. Ở đầu A, đơn 101 chưa có dòng trước, nên cột mới để NULL. Sang 201, hãy dự đoán vì sao cột đó lại trống dù bảng hiển thị ngay sau 105.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       LAG(amount) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS previous_amount
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | previous_amount |
| --- | --- | --- | --- |
| A | 101 | 100 | NULL |
| A | 102 | 200 | 100 |
| A | 103 | 150 | 200 |
| A | 104 | 300 | 150 |
| A | 105 | 250 | 300 |
| B | 201 | 100 | NULL |
| B | 202 | 300 | 100 |
| B | 203 | 300 | 300 |
| B | 204 | 200 | 300 |

Ở 201, phép tra bắt đầu trong B. Đơn 105 của A nằm ngoài partition, nên không thể cung cấp giá trị trước cho 201. Thêm mã đơn vào `ORDER BY` trong `OVER` cũng có tác dụng ở đây. Nếu chỉ sắp theo ngày, PostgreSQL có thể đặt 103 trước 102. Khi đó số tiền mà `LAG` đưa đến từng dòng sẽ đổi.

Sau báo cáo đối chiếu với đơn trước, đội bán hàng muốn thấy số tiền của đơn tiếp theo. Giữ nguyên thứ tự và thay bằng `LEAD(amount)`. Ở 103 nó đọc 300. Ở 105 chỉ còn nhìn tới cuối A. Hãy thử đoán giá trị mới của 105 trước khi chạy.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT customer_id, order_id, amount,
       LEAD(amount) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS next_amount
FROM window_orders
ORDER BY customer_id, order_id;
```

| customer_id | order_id | amount | next_amount |
| --- | --- | --- | --- |
| A | 101 | 100 | 200 |
| A | 102 | 200 | 150 |
| A | 103 | 150 | 300 |
| A | 104 | 300 | 250 |
| A | 105 | 250 | NULL |
| B | 201 | 100 | 300 |
| B | 202 | 300 | 300 |
| B | 203 | 300 | 200 |
| B | 204 | 200 | NULL |

105 nhận NULL. `LEAD` đã đi đến mép của partition theo hướng ngược với `LAG`. Khi dùng hai hàm này trên dữ liệu ngày, “dòng liền trước” vẫn nghĩa là bản ghi liền trước trong thứ tự. Với 103, bản ghi đó cùng ngày 02/06. Nếu yêu cầu là “hôm qua”, trước hết cần đưa dữ liệu về một dòng mỗi ngày và xác định cách xử lý những ngày vắng.

## Offset và giá trị mặc định

### Phân biệt thiếu một vị trí với thiếu số tiền ở vị trí đó

`LAG(amount)` và `LEAD(amount)` mặc định dịch một dòng. Thêm đối số thứ hai để đổi số vị trí. Với `LAG(amount, 2)`, ở 103 ta lùi qua 102 rồi tới 101. Nếu vị trí cần tra không tồn tại, PostgreSQL trả NULL, hoặc trả đối số thứ ba nếu ta cung cấp.

Thử xử lý một trường hợp báo cáo nhập liệu. Ta lấy chính năm dòng A, nhưng trong CTE kiểm tra đặt số tiền của 102 thành NULL để mô phỏng một ô chưa được ghi. Các mã, ngày và thứ tự giữ như cũ. Cả 101 và 103 có thể gặp phép tra liên quan đến NULL, nhưng lý do khác nhau:

| Dòng đang xét | Một vị trí về trước | Kết quả với giá trị thay thế 0 |
| --- | --- | --- |
| 101 | Không có vị trí | 0 |
| 102 | Có đơn 101, amount là 100 | 100 |
| 103 | Có đơn 102, amount chưa biết | NULL |

Cột thứ hai trong phép thử lùi hai vị trí. Trước khi chạy, hãy thử tìm dòng mà cột này nhận NULL vì gặp đúng đơn 102.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
), check_input AS (
    SELECT customer_id, order_date, order_id,
           CASE WHEN order_id = 102 THEN NULL ELSE amount END AS amount_for_check
    FROM window_orders
    WHERE customer_id = 'A'
)
SELECT order_id, amount_for_check,
       LAG(amount_for_check, 1, 0) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS previous_or_zero,
       LAG(amount_for_check, 2, 0) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS two_back_or_zero
FROM check_input
ORDER BY order_id;
```

| order_id | amount_for_check | previous_or_zero | two_back_or_zero |
| --- | --- | --- | --- |
| 101 | 100 | 0 | 0 |
| 102 | NULL | 100 | 0 |
| 103 | 150 | NULL | 100 |
| 104 | 300 | 150 | NULL |
| 105 | 250 | 300 | 150 |

Với 104, hai vị trí về trước dẫn tới 102 nên kết quả vẫn NULL. Với 102, hai vị trí về trước vượt đầu partition nên nhận 0. Đối số mặc định thay thế **vị trí không tồn tại**. Nó không tự điền giá trị trong một dòng đã tìm được. Nếu doanh nghiệp cho phép coi số tiền chưa biết là 0, đó là một quyết định bổ sung khác, có thể diễn đạt bằng `COALESCE`.

## LAG và LEAD đọc ngoài frame

Trong bài trước, ta dùng frame để quyết định những dòng tham gia phép cộng. Hãy lấy frame nhỏ nhất ở đây: `ROWS BETWEEN CURRENT ROW AND CURRENT ROW`. Tại 103, frame chỉ có số 150. Nếu `LAG` cũng chỉ đọc trong frame, nó sẽ không thấy 102. Hãy đặt `LAG` và `SUM` cùng partition, thứ tự và frame để kiểm tra.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id,
       LAG(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN CURRENT ROW AND CURRENT ROW
       ) AS previous_amount,
       SUM(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN CURRENT ROW AND CURRENT ROW
       ) AS current_only_sum
FROM window_orders
WHERE customer_id = 'A'
ORDER BY order_id;
```

| order_id | previous_amount | current_only_sum |
| --- | --- | --- |
| 101 | NULL | 100 |
| 102 | 100 | 200 |
| 103 | 200 | 150 |
| 104 | 150 | 300 |
| 105 | 300 | 250 |

`SUM` ở 103 chỉ thấy 150. `LAG` vẫn đọc 200 ở 102. `LAG` và `LEAD` di chuyển theo vị trí trong **partition đã sắp**, nên giới hạn frame không ngăn phép tra. Chuyển sang bài toán tìm giá trị cuối một phạm vi thì cần một nhóm hàm dùng đúng phạm vi đó.

## FIRST_VALUE và LAST_VALUE

### Đọc đầu hay cuối của frame đang có

Đội bán hàng muốn thêm số tiền của đơn đầu và đơn cuối vào mỗi dòng A để làm mốc so sánh. Thứ tự vẫn là ngày rồi mã. Ở đơn 103, frame mặc định của PostgreSQL đi từ đầu A tới hết nhóm ngang hàng của 103. Vì ngày và mã tạo khóa duy nhất, nhóm ngang hàng chỉ có 103. Frame lúc này gồm 101, 102, 103.

`FIRST_VALUE(amount)` đọc số tiền của dòng đầu frame: 100 ở đơn 101. `LAST_VALUE(amount)` đọc dòng cuối: 150 ở đơn 103. Vì điểm cuối đang dừng ở 103, nó chưa thể thấy 250 của đơn 105. Muốn mọi đơn đọc được cùng giá trị cuối partition, đặt ranh giới cuối ở `UNBOUNDED FOLLOWING`, đồng thời giữ điểm đầu ở `UNBOUNDED PRECEDING`.

![Tại đơn 103, frame mặc định chứa 101–103 nên LAST_VALUE là 150. Frame toàn partition chứa thêm 104 và 105 nên LAST_VALUE là 250.](/images/lessons/sql-window-order-last-value.svg)

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id, amount,
       FIRST_VALUE(amount) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS first_default,
       LAST_VALUE(amount) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS last_default,
       LAST_VALUE(amount) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS last_full
FROM window_orders
WHERE customer_id = 'A'
ORDER BY order_id;
```

| order_id | amount | first_default | last_default | last_full |
| --- | --- | --- | --- | --- |
| 101 | 100 | 100 | 100 | 250 |
| 102 | 200 | 100 | 200 | 250 |
| 103 | 150 | 100 | 150 | 250 |
| 104 | 300 | 100 | 300 | 250 |
| 105 | 250 | 100 | 250 | 250 |

Đọc xuống cột `last_default`: 101 kết thúc frame ở 101 nên nhận 100; 102 dừng ở 102 nên nhận 200; 103 nhận 150; 104 nhận 300; 105 mới đọc được 250. Cột `last_full` nhận 250 ở cả năm dòng vì điểm cuối không chạy theo từng dòng. Hai cột dùng cùng dữ liệu và thứ tự. Ta chỉ thay phạm vi mà `LAST_VALUE` đọc.

Thử dự đoán nếu bỏ `order_id` khỏi thứ tự trong `LAST_VALUE` mặc định. Frame của 102 và 103 khi đó cùng chứa trọn ngày 02/06. Do thiếu quy tắc phá hòa, truy vấn chưa xác định đơn nào đứng cuối trong hai đơn cùng ngày. Chọn đủ khóa sắp xếp trước khi dùng một giá trị “cuối” làm mốc báo cáo.

## NTH_VALUE

### Lấy dòng thứ ba kể từ đầu frame

Giả sử báo cáo cần lấy đơn thứ ba của A làm mốc. `NTH_VALUE(amount, 3)` đếm từ dòng đầu của frame đang có. Ở 101, frame mặc định chỉ có một dòng. Ở 102, có hai dòng. Phải đến 103 mới có vị trí thứ ba, là đơn 103 với số tiền 150. Nếu mục tiêu là tính mốc cho cả năm đơn, ta phải cho cả năm dòng đọc frame chứa toàn bộ A.

```sql runnable
WITH window_orders(order_id, customer_id, order_date, amount) AS (
    VALUES (101, 'A', DATE '2026-06-01', 100), (102, 'A', DATE '2026-06-02', 200),
           (103, 'A', DATE '2026-06-02', 150), (104, 'A', DATE '2026-06-03', 300),
           (105, 'A', DATE '2026-06-04', 250), (201, 'B', DATE '2026-06-01', 100),
           (202, 'B', DATE '2026-06-02', 300), (203, 'B', DATE '2026-06-03', 300),
           (204, 'B', DATE '2026-06-04', 200)
)
SELECT order_id,
       NTH_VALUE(amount, 3) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS third_to_date,
       NTH_VALUE(amount, 3) OVER (
           PARTITION BY customer_id ORDER BY order_date, order_id
           ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
       ) AS third_full
FROM window_orders
WHERE customer_id = 'A'
ORDER BY order_id;
```

| order_id | third_to_date | third_full |
| --- | --- | --- |
| 101 | NULL | 150 |
| 102 | NULL | 150 |
| 103 | 150 | 150 |
| 104 | 150 | 150 |
| 105 | 150 | 150 |

Hai NULL ở đầu cột `third_to_date` cho biết frame chưa đủ ba vị trí. Chúng không nói rằng số tiền của đơn thứ ba bị thiếu. Hãy đổi sang vị trí thứ sáu: với cùng đầu vào, ngay cả frame toàn A cũng không thể cung cấp dòng thứ sáu.

Ba bài đến đây đã dùng thứ tự cho hai việc: tìm vị trí một dòng và xác định phạm vi để đọc giá trị. Sang bài cuối, đội bán hàng cần biết một đơn đứng ở đâu trong cả phân phối của khách, kể cả khi nhiều đơn cùng số tiền.
