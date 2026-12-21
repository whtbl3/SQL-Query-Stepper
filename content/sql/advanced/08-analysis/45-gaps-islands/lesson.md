---
schema_version: 1
id: sql-advanced-gaps-islands
title: Chuỗi liên tiếp và khoảng trống
description: Định nghĩa tính liên tiếp, loại trùng ở đúng cấp và dùng khóa đảo hoặc
  LAG để nhận diện các đoạn.
order: 5
estimated_minutes: 33
time_breakdown:
  reading: 25
  practice: 6
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-45
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-ranking-window
- sql-intermediate-value-offset-window
status: published
---

# Chuỗi liên tiếp và khoảng trống

Một khách có hoạt động ngày 1, 2, 4 và 5. Báo cáo cần hai đoạn liền nhau, vì ngày 3 để trống. Ta sẽ đánh số các ngày theo thứ tự rồi theo dấu một phép trừ. Chỗ kết quả đổi giá trị chính là nơi bắt đầu đoạn sau.

## DISTINCT và ROW_NUMBER

### Giữ một dòng cho mỗi ngày hoạt động

Nguồn có năm sự kiện. Hai sự kiện cùng ở ngày 02/01. Báo cáo tính ngày có hoạt động, nên `SELECT DISTINCT customer_id, active_date` thu chúng về cùng một dòng. Còn bốn ngày là 01/01, 02/01, 04/01 và 05/01. Nếu nguồn là cột `timestamptz` như `event_at`, hãy đổi sang ngày theo múi giờ báo cáo trước khi `DISTINCT`, chẳng hạn `SELECT DISTINCT customer_id, (event_at AT TIME ZONE 'Asia/Ho_Chi_Minh')::date AS active_date`. `DISTINCT` trên chính thời điểm giữ lại 08:00 và 20:00 cùng ngày thành hai dòng, nên số thứ tự lại tăng hai lần trong một ngày. Bây giờ mới dùng `ROW_NUMBER()` để đánh số các ngày của từng khách.

Hai ngày đầu có một đặc điểm. Từ 01/01 sang 02/01, lịch đi tới một ngày và số thứ tự tăng từ 1 lên 2. Hãy lấy ngày trừ đi số thứ tự tính bằng ngày. 01/01 trừ 1 ngày về 31/12. 02/01 trừ 2 ngày cũng về 31/12. Hai hiệu bằng nhau vì cả hai thứ cùng tăng một.

Từ 02/01 sang 04/01 thì khác. Lịch đi tới hai ngày vì 03/01 vắng, còn số thứ tự chỉ tăng từ 2 lên 3. Hiệu vì vậy đổi sang 01/01. Hãy theo hết bốn dòng trước khi chọn cách gom nhóm.

| customer_id | active_date | row_num | island_key |
| ---: | --- | ---: | --- |
| 1 | 2026-01-01 | 1 | 2025-12-31 |
| 1 | 2026-01-02 | 2 | 2025-12-31 |
| 1 | 2026-01-04 | 3 | 2026-01-01 |
| 1 | 2026-01-05 | 4 | 2026-01-01 |

![Khi ngày tăng một và số thứ tự tăng một, hiệu giữ nguyên. Ngày 03 vắng làm hiệu đổi ở ngày 04.](/images/lessons/sql-advanced-45-gaps-islands.svg)

Trong hình, đoạn thứ nhất giữ cùng hiệu 31/12 và đoạn thứ hai giữ cùng hiệu 01/01. Hai ngày hiệu này là **khóa gom nhóm** (*island key*). Ngày 31/12 đi vào cột khóa vì phép trừ lùi qua đầu năm, dù khách chưa hề hoạt động vào ngày đó. Khóa chỉ là một nhãn chung cho các ngày cùng đoạn, không phải một ngày có hoạt động. Ta sẽ không bao giờ in nó ra như ngày bắt đầu.

### Gom theo khóa và trả ngày thực

`days` giữ một dòng cho mỗi khách và ngày. `numbered` tính khóa vừa thử bằng tay. `ROW_NUMBER()` trả kiểu `bigint`, còn PostgreSQL chỉ có phép `date - integer`. Bỏ `CAST(... AS integer)` thì PostgreSQL 16 báo `operator does not exist: date - bigint`, nên phải ép số thứ tự về `integer` trước khi trừ. Câu cuối gom theo **cả** mã khách và khóa để hai khách cùng có khóa 31/12 vẫn thuộc hai nhóm riêng. Trong mỗi nhóm, dùng `MIN(active_date)` và `MAX(active_date)` để trở lại hai ngày thật. `COUNT(*)` đếm số ngày vì bước đầu đã bỏ trùng.

```sql runnable
WITH activity(customer_id, active_date) AS (
    VALUES (1, DATE '2026-01-01'), (1, DATE '2026-01-02'),
           (1, DATE '2026-01-02'), (1, DATE '2026-01-04'),
           (1, DATE '2026-01-05')
), days AS (
    SELECT DISTINCT customer_id, active_date FROM activity
), numbered AS (
    SELECT customer_id, active_date,
           active_date - CAST(ROW_NUMBER() OVER (
               PARTITION BY customer_id ORDER BY active_date
           ) AS integer) AS island_key
    FROM days
)
SELECT customer_id, MIN(active_date) AS start_date,
       MAX(active_date) AS end_date, COUNT(*) AS active_days
FROM numbered
GROUP BY customer_id, island_key
ORDER BY customer_id, start_date;
```

| customer_id | start_date | end_date | active_days |
| ---: | --- | --- | ---: |
| 1 | 2026-01-01 | 2026-01-02 | 2 |
| 1 | 2026-01-04 | 2026-01-05 | 2 |

### Hai khách cùng một khóa

Thêm khách 2 chỉ hoạt động ngày 01/01. Đây là ngày đầu tiên của khách 2, nên số thứ tự là 1 và khóa cũng là 31/12, trùng với đoạn đầu của khách 1. Dự đoán kết quả trước khi chạy.

```sql runnable
WITH activity(customer_id, active_date) AS (
    VALUES (1, DATE '2026-01-01'), (1, DATE '2026-01-02'),
           (1, DATE '2026-01-02'), (1, DATE '2026-01-04'),
           (1, DATE '2026-01-05'), (2, DATE '2026-01-01')
), days AS (
    SELECT DISTINCT customer_id, active_date FROM activity
), numbered AS (
    SELECT customer_id, active_date,
           active_date - CAST(ROW_NUMBER() OVER (
               PARTITION BY customer_id ORDER BY active_date
           ) AS integer) AS island_key
    FROM days
)
SELECT customer_id, island_key, MIN(active_date) AS start_date,
       MAX(active_date) AS end_date, COUNT(*) AS active_days
FROM numbered
GROUP BY customer_id, island_key
ORDER BY customer_id, start_date;
```

| customer_id | island_key | start_date | end_date | active_days |
| ---: | --- | --- | --- | ---: |
| 1 | 2025-12-31 | 2026-01-01 | 2026-01-02 | 2 |
| 1 | 2026-01-01 | 2026-01-04 | 2026-01-05 | 2 |
| 2 | 2025-12-31 | 2026-01-01 | 2026-01-01 | 1 |

Khách 2 có một đoạn chỉ một ngày, nên `start_date` bằng `end_date`. Bây giờ bỏ `customer_id` khỏi `GROUP BY` và khỏi `SELECT`, chỉ giữ khóa.

```sql runnable
WITH activity(customer_id, active_date) AS (
    VALUES (1, DATE '2026-01-01'), (1, DATE '2026-01-02'),
           (1, DATE '2026-01-02'), (1, DATE '2026-01-04'),
           (1, DATE '2026-01-05'), (2, DATE '2026-01-01')
), days AS (
    SELECT DISTINCT customer_id, active_date FROM activity
), numbered AS (
    SELECT customer_id, active_date,
           active_date - CAST(ROW_NUMBER() OVER (
               PARTITION BY customer_id ORDER BY active_date
           ) AS integer) AS island_key
    FROM days
)
SELECT island_key, MIN(active_date) AS start_date,
       MAX(active_date) AS end_date, COUNT(*) AS active_days
FROM numbered
GROUP BY island_key
ORDER BY start_date;
```

| island_key | start_date | end_date | active_days |
| --- | --- | --- | ---: |
| 2025-12-31 | 2026-01-01 | 2026-01-02 | 3 |
| 2026-01-01 | 2026-01-04 | 2026-01-05 | 2 |

Ngày 01/01 của khách 2 đã nhập vào đoạn đầu của khách 1. Đoạn hai ngày giờ báo 3 ngày hoạt động, còn đoạn một ngày của khách 2 biến mất. `PARTITION BY customer_id` chỉ làm số thứ tự bắt đầu lại ở mỗi khách. Khóa của hai khách vẫn có thể trùng nhau, nên `GROUP BY` phải có cả mã khách.

### Hai lần ghi cùng ngày có thể gom nhầm hai đoạn

Nếu bỏ `DISTINCT`, hai dòng 02/01 nhận hai số thứ tự liên tiếp. Ngày vẫn đứng nguyên nhưng số thứ tự tăng. Hãy tính lại để xem lỗi lan tới đâu.

| active_date | row_num | island_key |
| --- | ---: | --- |
| 2026-01-01 | 1 | 2025-12-31 |
| 2026-01-02 | 2 | 2025-12-31 |
| 2026-01-02 | 3 | 2025-12-30 |
| 2026-01-04 | 4 | 2025-12-31 |
| 2026-01-05 | 5 | 2025-12-31 |

Ngày 01/01 và 04/01 bây giờ cùng mang khóa 31/12. Khi gom theo khóa, SQL ghép chúng vào một nhóm dù giữa chúng thiếu ngày 03/01. Dòng 02/01 còn lại bị tách riêng cùng khóa 30/12. Đây là lý do phải làm đúng cấp dữ liệu *một dòng mỗi khách và ngày* trước khi đánh số.

### Khi lịch của cửa hàng quyết định thế nào là liền nhau

Cửa hàng đóng cuối tuần thì thứ Sáu 10/01 và thứ Hai 13/01 có thể là hai ngày làm việc liên tiếp. Theo ngày lịch, chúng vẫn cách ba ngày. Nếu báo cáo cần chuỗi ngày **làm việc**, hãy ghép bảng lịch để đổi chúng thành hai vị trí làm việc liên tiếp, chẳng hạn 8 và 9, rồi trừ số thứ tự từ vị trí đó. Nếu muốn mở đoạn theo một ngưỡng khoảng cách, hãy dùng `LAG` để so mỗi ngày với ngày hoạt động liền trước của cùng khách. Khoảng cách lớn hơn 1 ngày thì dòng đó mở đoạn mới và nhận cờ 1. Tổng tích lũy của cờ cho số thứ tự đoạn. Chạy trên cùng dữ liệu của khách 1:

```sql runnable
WITH activity(customer_id, active_date) AS (
    VALUES (1, DATE '2026-01-01'), (1, DATE '2026-01-02'),
           (1, DATE '2026-01-02'), (1, DATE '2026-01-04'),
           (1, DATE '2026-01-05')
), days AS (
    SELECT DISTINCT customer_id, active_date FROM activity
), prev AS (
    SELECT customer_id, active_date,
           LAG(active_date) OVER (
               PARTITION BY customer_id ORDER BY active_date
           ) AS prev_date
    FROM days
), flagged AS (
    SELECT *, CASE WHEN prev_date IS NULL OR active_date - prev_date > 1
                   THEN 1 ELSE 0 END AS starts_run
    FROM prev
)
SELECT customer_id, active_date, prev_date, starts_run,
       SUM(starts_run) OVER (
           PARTITION BY customer_id ORDER BY active_date
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS run_no
FROM flagged
ORDER BY customer_id, active_date;
```

| customer_id | active_date | prev_date | starts_run | run_no |
| ---: | --- | --- | ---: | ---: |
| 1 | 2026-01-01 | NULL | 1 | 1 |
| 1 | 2026-01-02 | 2026-01-01 | 0 | 1 |
| 1 | 2026-01-04 | 2026-01-02 | 1 | 2 |
| 1 | 2026-01-05 | 2026-01-04 | 0 | 2 |

Dòng đầu không có ngày trước nên `prev_date` là `NULL` và mở đoạn 1. Ngày 04/01 cách 02/01 hai ngày nên mở đoạn 2. Gom theo `customer_id, run_no` sẽ cho lại hai đoạn 2+2 như cách dùng khóa. Ưu điểm của `LAG` là ngưỡng nằm trong một điều kiện. Đổi `> 1` thành `> 2` thì khoảng trống đúng 2 ngày không còn làm đứt chuỗi, và cả bốn ngày thuộc đoạn 1. [Bài Sessionization](/#/lesson/sql-advanced-sessions/learn) dùng cùng mẫu này với ngưỡng 30 phút giữa các sự kiện.

## Ghi nhớ

Mẫu SQL đi sau định nghĩa liên tiếp. Kiểm tra ngày trùng, một ngày đơn lẻ, khoảng trống đúng ngưỡng và nhiều khách; một công thức đẹp trên dãy sạch chưa đủ chứng minh kết quả đúng với dữ liệu thật.

## Đọc thêm

[PostgreSQL 16: Queries](https://www.postgresql.org/docs/16/queries.html)

## Tự gom các ngày đặt hàng thành chuỗi

Mở tab Practice và đọc các dòng của hai khách. Trước khi dùng cửa sổ, ghi số dòng ở cấp khách–ngày sau khi bỏ trùng. Chọn một ngày đứng ngay sau khoảng trống rồi so hiệu ngày trừ số thứ tự với dòng trước. Trong kết quả cuối, mỗi dòng có một khách và một đoạn, dù khách đó có nhiều đoạn.

Sau khi viết xong, kiểm tra bằng một khách có duy nhất một ngày. Ngày bắt đầu và kết thúc của đoạn đó phải bằng nhau. Với [Chuỗi ngày hết hàng](/#/practice/interviews/cl-stockout-stretches), hãy chọn lần nhập mới nhất cho mỗi ngày trước. Một ngày vắng snapshot là chưa biết và làm đứt chuỗi.
