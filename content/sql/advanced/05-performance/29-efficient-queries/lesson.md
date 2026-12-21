---
schema_version: 1
id: sql-advanced-efficient-queries
title: Viết truy vấn hiệu quả mà vẫn đúng nghĩa
description: Loại công việc thừa bằng cách chọn đúng grain, phạm vi và dạng câu hỏi
  trước khi thay cấu trúc truy vấn.
order: 3
estimated_minutes: 26
time_breakdown:
  reading: 18
  practice: 6
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-29
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-cte
- sql-intermediate-explain-plan
status: published
---

# Viết truy vấn hiệu quả mà vẫn đúng nghĩa

Đội vận hành cần gửi thông báo một lần cho mỗi khách đã hoàn tất ít nhất một đơn. Khách 1 có hai đơn hoàn tất, 101 và 102. Khách 2 có đơn nháp 103. Khách 3 chưa đặt đơn. Dùng ba khách minh họa này để thử hai cách làm. Một cách tạo các cặp khách–đơn rồi thu lại danh sách khách. Cách còn lại hỏi trực tiếp mỗi khách có đơn phù hợp hay chưa.

## JOIN và DISTINCT

### Xem thứ gì bị bỏ đi sau khi nối

Ghép cùng mã khách và chỉ nhận đơn hoàn tất. Khách 1 tạo hai cặp. Khách 2 có mã khớp ở đơn 103 nhưng trạng thái nháp nên không tạo cặp. Khách 3 cũng không có cặp.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'), (103, 2, 'draft')
)
SELECT c.customer_id, o.order_id
FROM customers AS c
JOIN orders AS o
  ON o.customer_id = c.customer_id AND o.status = 'completed'
ORDER BY c.customer_id, o.order_id;
```

| customer_id | order_id |
| ---: | ---: |
| 1 | 101 |
| 1 | 102 |

Nếu thay danh sách cột bằng `SELECT DISTINCT c.customer_id` và chỉ sắp theo mã khách, hai dòng cùng mã 1 trở thành một. Cách đó trả đúng danh sách gửi thông báo. Nó cần bước loại trùng vì việc nối đã biểu diễn từng đơn đủ điều kiện. Thêm `order_id` vào danh sách `DISTINCT` sẽ làm hai cặp khác nhau và khách 1 lại xuất hiện hai lần.

## EXISTS

### Đặt câu hỏi có hoặc không ở ngay dòng khách

Ta không cần lấy chi tiết đơn để gửi thông báo. Với khách 1, tìm được đơn 101 đã đủ trả lời có. Đơn 102 vẫn là một lần mua hợp lệ nhưng không làm khách xuất hiện thêm lần nữa. Với khách 2 và 3, không có đơn thỏa cả mã khách và trạng thái.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'), (103, 2, 'draft')
)
SELECT c.customer_id
FROM customers AS c
WHERE EXISTS (
    SELECT 1
    FROM orders AS o
    WHERE o.customer_id = c.customer_id AND o.status = 'completed'
)
ORDER BY c.customer_id;
```

| customer_id |
| ---: |
| 1 |

![EXISTS giữ mỗi dòng khách tối đa một lần dù khách có nhiều đơn.](/images/lessons/sql-advanced-29-efficient-queries.svg)

Đọc `o.customer_id = c.customer_id` khi chuyển sang dòng khách 2. Vế phải đổi thành 2. Đơn 103 là đơn duy nhất có mã ấy, nhưng chưa hoàn tất. Nếu lỡ bỏ điều kiện mã khách, cả khách 2 và 3 cũng nhận `true` vì câu con sẽ tìm thấy đơn hoàn tất của khách 1.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'), (103, 2, 'draft')
)
SELECT c.customer_id
FROM customers AS c
WHERE EXISTS (
    SELECT 1
    FROM orders AS o
    WHERE o.status = 'completed'
)
ORDER BY c.customer_id;
```

| customer_id |
| ---: |
| 1 |
| 2 |
| 3 |

Câu con giờ không đọc gì từ dòng khách, nên với mọi dòng ngoài nó đều cho cùng một câu trả lời: có đơn hoàn tất. Cả ba khách đều qua bộ lọc. Ở cả hai dạng, thứ tự 1, 2, 3 đến từ `ORDER BY c.customer_id` ở cuối. `DISTINCT` hay `EXISTS` đều không cam kết thứ tự dòng.

## Đọc công việc thừa trong kế hoạch

Hai cách `JOIN` rồi `DISTINCT` và `EXISTS` đều có thể cho kết quả đúng cho báo cáo này. Khi đo bằng EXPLAIN, tìm xem kế hoạch có tạo các dòng chi tiết rồi loại trùng hay dùng một phép nối chỉ cần biết có cặp khớp (*semi-join*). Hai kế hoạch dưới đây được đo trên PostgreSQL 16.15 với bảng `customers` (30 khách) và `orders` (120 đơn, 36 đơn hoàn tất) của Chalkline Store. `COSTS OFF` ẩn ước lượng chi phí, còn `TIMING OFF` và `SUMMARY OFF` ẩn thời gian, nên kế hoạch chỉ còn số dòng thực tế. Đọc từ nút thụt sâu nhất lên trên. Dạng JOIN rồi DISTINCT:

```sql
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT DISTINCT c.customer_id
FROM customers AS c
JOIN orders AS o
  ON o.customer_id = c.customer_id AND o.status = 'completed';
```

```text
HashAggregate (actual rows=25 loops=1)
  Group Key: c.customer_id
  Batches: 1  Memory Usage: 24kB
  ->  Hash Join (actual rows=36 loops=1)
        Hash Cond: (o.customer_id = c.customer_id)
        ->  Seq Scan on orders o (actual rows=36 loops=1)
              Filter: (status = 'completed'::text)
              Rows Removed by Filter: 84
        ->  Hash (actual rows=30 loops=1)
              Buckets: 1024  Batches: 1  Memory Usage: 10kB
              ->  Seq Scan on customers c (actual rows=30 loops=1)
```

`Seq Scan on orders` giữ 36 đơn hoàn tất và loại 84 đơn còn lại. `Hash Join` ghép chúng với 30 khách và tạo 36 cặp khách–đơn, mỗi đơn một cặp. `HashAggregate` theo `Group Key: c.customer_id` chính là bước `DISTINCT`: nó thu 36 cặp về 25 khách. 11 dòng bị loại ở bước này là công việc thừa, sinh ra vì phép nối đã biểu diễn từng đơn trong khi báo cáo chỉ cần từng khách. Dạng `EXISTS`:

```sql
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT c.customer_id
FROM customers AS c
WHERE EXISTS (
    SELECT 1
    FROM orders AS o
    WHERE o.customer_id = c.customer_id AND o.status = 'completed'
);
```

```text
Hash Semi Join (actual rows=25 loops=1)
  Hash Cond: (c.customer_id = o.customer_id)
  ->  Seq Scan on customers c (actual rows=30 loops=1)
  ->  Hash (actual rows=36 loops=1)
        Buckets: 1024  Batches: 1  Memory Usage: 10kB
        ->  Seq Scan on orders o (actual rows=36 loops=1)
              Filter: (status = 'completed'::text)
              Rows Removed by Filter: 84
```

`Hash Semi Join` trả mỗi khách tối đa một lần ngay tại phép nối. Nó phát 25 khách và không cần nút loại trùng nào ở trên. Nút `Hash` vẫn nạp đủ 36 đơn hoàn tất, nên semi-join không đọc ít đơn hơn. Phần được bỏ là 36 cặp trung gian và bước gom 36 → 25. Đây là kế hoạch quan sát được trên phiên bản và dữ liệu này, không phải quy tắc. PostgreSQL có thể biến đổi kế hoạch. Với dữ liệu, chỉ mục hoặc phiên bản khác, hai dạng có thể cho cùng một kế hoạch, hoặc dạng JOIN có thể nhanh hơn. Quyết định cách nào nhanh hơn dựa vào số dòng và công việc đo được trong dữ liệu thực tế. Nếu yêu cầu đổi thành danh sách **từng đơn** để kiểm tra, hai dòng ở câu JOIN ban đầu lại là đầu ra cần giữ.

## LEFT JOIN khi cần cả khách có số đếm 0

Nếu người quản lý muốn thêm số đơn của mọi khách, dùng cùng dữ liệu nhưng đổi `JOIN` thành `LEFT JOIN`. Giữ điều kiện trạng thái trong `ON`. Bước nối vẫn cho khách 1 hai dòng thật. Khách 2 và 3 mỗi người có một dòng với mã đơn `NULL`. Sau `GROUP BY c.customer_id`, `COUNT(o.order_id)` cho ba số 2, 0, 0. Kiểm tra dạng kết quả này trước khi chọn cách đọc nhanh hơn.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'), (103, 2, 'draft')
)
SELECT c.customer_id, COUNT(o.order_id) AS completed_orders
FROM customers AS c
LEFT JOIN orders AS o
  ON o.customer_id = c.customer_id AND o.status = 'completed'
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

| customer_id | completed_orders |
| ---: | ---: |
| 1 | 2 |
| 2 | 0 |
| 3 | 0 |

Một lỗi “tối ưu” hay gặp là chuyển điều kiện trạng thái xuống `WHERE` cho gọn, hoặc với hy vọng lọc sớm hơn. Hãy dự đoán số dòng trước khi chạy.

```sql runnable
WITH customers(customer_id) AS (VALUES (1), (2), (3)),
orders(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'), (103, 2, 'draft')
)
SELECT c.customer_id, COUNT(o.order_id) AS completed_orders
FROM customers AS c
LEFT JOIN orders AS o
  ON o.customer_id = c.customer_id
WHERE o.status = 'completed'
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

| customer_id | completed_orders |
| ---: | ---: |
| 1 | 2 |

`ON` quyết định đơn nào được ghép với khách. Khách không có đơn nào được ghép vẫn được `LEFT JOIN` giữ lại với các cột đơn là `NULL`. `WHERE` chạy sau bước nối và lọc trên kết quả ấy. Khách 2 được ghép với đơn nháp 103, nên `o.status` là `'draft'`. Khách 3 không có đơn nào, nên `o.status` là `NULL`, và `NULL = 'completed'` cho UNKNOWN. Cả hai dòng đều bị loại, nên khách có số đếm 0 biến mất và `LEFT JOIN` cho kết quả như `JOIN` thường. Điều kiện nào trên bảng bên phải dùng để chọn dòng được ghép thì phải nằm trong `ON`.

## Generated Grid và NOT EXISTS

### Tìm ô thiếu mà không tạo cả ma trận lịch sử

Đội đối soát quay lại bảng thanh toán ở [ví dụ Generated Grid](/#/lesson/sql-intermediate-cte/learn). Báo cáo chỉ chạy cho hai phương thức đang hoạt động và hai ngày cần kiểm tra. Tạo bốn cặp phương thức–ngày đó trước, rồi dùng `NOT EXISTS` trên **cả hai khóa**. Nếu thẻ có hai giao dịch ngày 2, ô thẻ ngày 2 vẫn được lấp một lần. Giao dịch ngày 2 cũng không lấp ô thẻ ngày 3.

Trong ví dụ đó, thẻ có hai lượt thu thành công ngày 2 (701 và 702), còn chuyển khoản có một lượt đúng lúc mở ngày 3 (703). Lượt thẻ ngày 3 (704) thất bại nên không lấp ô nào. Truy vấn `NOT EXISTS` của bài CTE trả đúng hai ô thiếu:

| reconciliation_day | method |
| --- | --- |
| 2025-01-02 | bank_transfer |
| 2025-01-03 | card |

Ô thẻ ngày 2 không xuất hiện dù khớp hai giao dịch, vì `NOT EXISTS` chỉ hỏi có dòng khớp hay không. Ô thẻ ngày 3 vẫn thiếu vì điều kiện khớp gồm cả phương thức lẫn khoảng ngày, nên 701 và 702 không lấp được nó.

Khi bảng có 365 ngày, ghép lịch cả năm với hàng trăm phương thức rồi mới lọc làm truy vấn khó kiểm tra. Bắt đầu bằng hai tập phương thức và ngày thực sự nằm trong báo cáo. Đọc số dòng của grid trước: 2 × 2 = 4. Sau đó đọc [Execution Plan](/#/lesson/sql-intermediate-explain-plan/learn) để xem số dòng thực tế ở bước tạo grid và so với dự kiến. Hai bằng chứng trả lời hai câu hỏi: ta đã tạo đúng các ô chưa, và PostgreSQL đã phải xử lý bao nhiêu dòng để tìm ô thiếu?

## Ghi nhớ

Tối ưu bắt đầu từ việc yêu cầu đúng công việc cần làm. Cú pháp gọn, nhiều CTE hay có index chỉ là phương tiện; tính đúng và bằng chứng mới quyết định lựa chọn.

## Đọc thêm

[PostgreSQL 16: Using EXPLAIN](https://www.postgresql.org/docs/16/using-explain.html)
