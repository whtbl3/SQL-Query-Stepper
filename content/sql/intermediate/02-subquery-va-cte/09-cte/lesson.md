---
schema_version: 1
id: sql-intermediate-cte
title: CTE — Viết truy vấn nhiều bước
description: 'Bài 09: WITH, nhiều CTE, derived table, phạm vi và anti-join trên khung lịch.'
order: 3
estimated_minutes: 55
time_breakdown:
  reading: 35
  practice: 16
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- orders
- products
- payments
columns_used:
  orders:
  - order_id
  - status
  products:
  - product_id
  - name
  - unit_price
  - stock_quantity
  payments:
  - payment_id
  - method
  - processed_at
  - type
  - status
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-subquery
- sql-intermediate-cross-join
- sql-basic-ngay-gio
status: published
---

# Bài 09. CTE — Common Table Expressions

Báo cáo chỉ cần những trạng thái có ít nhất 30 đơn. Hãy tính số đơn của từng trạng thái trước và đặt tên cho bảng kết quả tạm đó để câu truy vấn cuối có thể đọc cột số đếm. Sau khi thấy một tên giúp tách việc đếm khỏi việc lọc, ta sẽ thử một bước trung gian đọc kết quả của bước khác.

## WITH

### Đặt tên cho kết quả đếm theo trạng thái

Muốn xem trạng thái có từ 30 đơn, ta có thể viết subquery trong FROM. Hoặc viết CTE như sau:

Hãy đọc phần `WITH` trước. Nó trả một dòng cho mỗi trạng thái, với số đếm đã có tên. Khi sang câu `SELECT` chính, hãy coi `status_counts` là nguồn có hai cột `status` và `order_count`.

![status_counts có năm số đếm. SELECT cuối đọc kết quả trung gian và giữ 36, 30.](/images/lessons/sql-cte.svg)

Theo cột `order_count` từ nguồn trung gian sang bước lọc. Hình vẽ là kết quả ta dùng để suy luận về truy vấn. PostgreSQL có thể gộp CTE vào truy vấn chính khi lập kế hoạch.

```sql runnable
WITH status_counts AS (
    SELECT status, COUNT(*) AS order_count
    FROM orders
    GROUP BY status
)
SELECT status, order_count
FROM status_counts
WHERE order_count >= 30
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 36 |
| placed | 30 |

Bên trong `WITH`, `GROUP BY status` tạo năm nhóm. Sang truy vấn ngoài, mỗi dòng đã có số đếm, nên `WHERE order_count >= 30` giữ `completed = 36` và `placed = 30`. Ở đây `WHERE` có thể đọc `order_count` vì đó đã là một cột của nguồn trung gian. Nếu muốn kiểm tra bước đếm, giữ nguyên `WITH` và đọc toàn bộ `status_counts` trước khi thêm điều kiện.

Tên này có phạm vi trong câu lệnh đang chạy. Để chia một bài toán nhiều bước, ta có thể đặt thêm một tên cho kết quả đã dùng đầu ra của bước trước.

## Hai CTE phụ thuộc nhau

Giả sử muốn tính giá trị tồn kho của năm sản phẩm đầu rồi chỉ giữ sản phẩm có giá trị từ 4.000 USD:

Trước khi lọc, hãy theo giá trị tồn kho của sản phẩm 3. Bước đầu lấy giá và số lượng rồi tính thành một cột. Bước thứ hai cần đọc chính cột đó để quyết định giữ hay bỏ dòng.

```sql runnable
WITH inventory_values AS (
    SELECT product_id, name,
           unit_price * stock_quantity AS inventory_value
    FROM products
    WHERE product_id BETWEEN 1 AND 5
), high_inventory AS (
    SELECT product_id, name, inventory_value
    FROM inventory_values
    WHERE inventory_value >= 4000
)
SELECT product_id, name, inventory_value
FROM high_inventory
ORDER BY inventory_value DESC, product_id;
```

| product_id | name | inventory_value |
|---:|---|---:|
| 1 | Product 1 | 7575.00 |
| 4 | Product 4 | 5200.00 |
| 3 | Product 3 | 4120.00 |

Sản phẩm 3 có giá 40 và tồn kho 103 nên `inventory_values` trả giá trị 4.120. `high_inventory` đọc dòng ấy, so 4.120 với 4.000 rồi giữ lại. Sản phẩm 2 có giá trị 3.060, nên dừng ở bước lọc. Câu cuối đọc ba sản phẩm còn lại và sắp chúng theo giá trị tồn kho.

Nếu báo cáo đổi ngưỡng, ta chỉ đổi điều kiện ở `high_inventory`. Nếu định nghĩa giá trị hàng tồn đổi, ta sửa biểu thức ở `inventory_values` rồi kiểm tra lại những dòng vừa đi qua ngưỡng. Hai tên giúp xác định bước thay đổi.

## CTE kết hợp GROUP BY

```sql runnable
WITH selected_orders AS (
    SELECT order_id, status FROM orders WHERE order_id BETWEEN 1 AND 5
), status_counts AS (
    SELECT status, COUNT(*) AS order_count
    FROM selected_orders GROUP BY status
)
SELECT status, order_count
FROM status_counts
ORDER BY order_count DESC, status;
```

| status | order_count |
|---|---:|
| completed | 3 |
| placed | 1 |
| shipped | 1 |

Ở đây phạm vi tính là **năm đơn đầu**, không phải toàn bộ 120 đơn. Truy vấn cần ghi rõ phạm vi để tránh kết luận sai.

## CTE, Derived Table và View

Derived Table là subquery trong FROM của truy vấn. CTE là một kết quả tạm đặt tên trong phạm vi câu lệnh. **View** là đối tượng database có định nghĩa truy vấn được lưu để sử dụng lại. CTE không tự tồn tại sau khi câu lệnh kết thúc.

Giả sử cần dùng bảng `paid_counts` trong hai báo cáo. WITH `paid_counts` AS (...) đặt tên trong một câu lệnh, còn FROM (...) AS `paid_counts` đặt tên ngay tại chỗ ghép. Câu báo cáo thứ hai không tự thấy tên đó. Nếu tạo view `paid_counts`, hai báo cáo mới có thể cùng `SELECT` từ một định nghĩa lưu trong cơ sở dữ liệu.

## CTE và cách PostgreSQL chạy câu truy vấn

### Hai bước để đọc, một điều kiện có thể áp dụng ngay khi quét

Trở lại năm đơn đầu trong Chalkline Store. Hãy lấy các đơn hoàn tất trong tập này. `small_order_set` cho ta một cách đọc gồm hai bước. Trước hết giới hạn phạm vi đơn 1–5. Sau đó kiểm tra trạng thái trong phạm vi ấy.

```sql runnable
WITH small_order_set AS (
    SELECT order_id, status
    FROM orders
    WHERE order_id BETWEEN 1 AND 5
)
SELECT order_id, status
FROM small_order_set
WHERE status = 'completed'
ORDER BY order_id;
```

| order_id | status |
| ---: | --- |
| 1 | completed |
| 2 | completed |
| 3 | completed |

Ta có thể thay câu cuối bằng `SELECT * FROM small_order_set ORDER BY order_id` để xem năm dòng trước khi lọc. Cách kiểm tra đó có ích khi đọc và sửa câu SQL. Trong kế hoạch chạy, PostgreSQL có thể áp dụng cả giới hạn mã lẫn điều kiện trạng thái trực tiếp vào `orders`. Khi đó không cần tạo trước một tập năm dòng rồi đọc tập ấy để lọc. Việc đưa cách viết `WITH` vào cùng cây xử lý với câu chính thường được gọi là *gộp CTE* (*inlining*).

### Khi hai phần của báo cáo dùng chung một kết quả

Một báo cáo muốn vừa đếm tất cả đơn 1–5, vừa đếm những đơn hoàn tất. Nếu viết hai phép đếm cùng đọc `small_order_set`, phép đếm thứ nhất cần cả 5 dòng, còn phép đếm thứ hai giữ 3. Trong PostgreSQL 16, CTE dạng `SELECT` không đệ quy và không có hàm volatile mặc định được gộp khi tham chiếu một lần. Hàm *volatile* là hàm có thể trả giá trị khác nhau ở mỗi lần gọi dù đầu vào giống nhau, ví dụ `random()`. Nếu `small_order_set` có thêm cột `random() AS r`, gộp CTE có thể khiến mỗi nơi đọc gọi `random()` riêng và thấy giá trị `r` khác nhau, nên PostgreSQL không gộp CTE như vậy. Khi được tham chiếu nhiều lần, mặc định CTE được tính riêng để các nơi có thể đọc chung. Đó là *materialization*. Điều kiện riêng của một nơi đọc như `status = 'completed'` không thể thu nhỏ tập chung vì nơi còn lại vẫn cần đủ 5 dòng.

Với CTE đủ điều kiện gộp, `AS MATERIALIZED` yêu cầu tính riêng, còn `AS NOT MATERIALIZED` yêu cầu gộp vào từng nơi tham chiếu, kể cả khi CTE được đọc nhiều lần. Gộp có thể giúp đẩy một điều kiện riêng xuống bảng nguồn, nhưng cũng có thể lặp lại công việc ở hai nơi đọc. Sau bài EXPLAIN, hãy thêm `EXPLAIN` vào ví dụ trên và so kế hoạch khi đổi `AS (` thành `AS MATERIALIZED (`. Tìm xem điều kiện trạng thái nằm ở bước đọc `orders` hay ở bước đọc kết quả đã đặt tên. [PostgreSQL 16 — CTE materialization](https://www.postgresql.org/docs/16/queries-with.html#QUERIES-WITH-CTE-MATERIALIZATION)

## CTE đệ quy

PostgreSQL hỗ trợ `WITH RECURSIVE` cho cây danh mục hoặc chuỗi quản lý nhiều cấp. **Runner Chalkline chưa cho phép CTE đệ quy**, nên các bài SQL Coding tại đây chỉ dùng CTE không đệ quy.

Đội có Maya quản lý Leo, Leo quản lý Ava. Một `JOIN` theo người quản lý từ Maya tìm được Leo. Muốn tìm luôn Ava thì phải dùng kết quả Leo làm đầu vào cho lượt kế. CTE đệ quy thực hiện đúng phép lặp đó cho đến khi không có cấp dưới mới.

## CTE và kiểm tra bảng trung gian

### Tìm khách có ít nhất hai đơn hoàn tất

Đơn 101 và 102 của khách 1 đều hoàn tất. Khách 2 có một đơn hoàn tất và một đơn nháp. Đơn 105 hoàn tất nhưng là đơn vãng lai. Khi làm báo cáo cho khách có hồ sơ, trước tiên giữ 101, 102 và 103. Đếm theo khách thì mã 1 có hai đơn và mã 2 có một. Bước chọn ít nhất hai đơn giữ mã 1.

| Bước | Một dòng đại diện | Kết quả cần kiểm tra |
| --- | --- | --- |
| completed_orders | Một đơn hoàn tất có mã khách | 101, 102, 103 |
| customer_counts | Một khách có đơn hoàn tất | (1, 2), (2, 1) |
| SELECT cuối | Một khách qua ngưỡng | (1, 2) |

```sql runnable
WITH purchases(order_id, customer_id, status) AS (
    VALUES (101, 1, 'completed'), (102, 1, 'completed'),
           (103, 2, 'completed'), (104, 2, 'draft'),
           (105, NULL, 'completed')
), completed_orders AS (
    SELECT order_id, customer_id
    FROM purchases
    WHERE status = 'completed' AND customer_id IS NOT NULL
), customer_counts AS (
    SELECT customer_id, COUNT(*) AS order_count
    FROM completed_orders GROUP BY customer_id
)
SELECT customer_id, order_count
FROM customer_counts
WHERE order_count >= 2
ORDER BY customer_id;
```

Khi kết quả có thêm mã 2, tạm đổi câu cuối thành `SELECT` * `FROM` `completed_orders` `ORDER BY` `order_id`. Nếu thấy 104 thì đã lọc nhầm đơn nháp ở bước đầu. Nếu bước này đúng, đổi câu đọc sang `customer_counts` và xem số đếm. Mỗi lần đổi `SELECT` cuối vẫn cần giữ nguyên WITH phía trên vì các tên trung gian thuộc đúng một câu lệnh. Cách này cho biết lỗi ở bước nào trước khi sửa cả truy vấn.

## Generated grid và anti-join

Chalkline Store đối soát thanh toán mỗi ngày. Nhân viên muốn biết ngày nào một phương thức được theo dõi lại không có lượt thu tiền thành công. Ví dụ dưới đây dùng năm giao dịch minh họa theo các cột của `payments`. Ta cần một dòng cho mỗi **ngày UTC và phương thức bị thiếu**. Một giao dịch thất bại hoặc hoàn tiền không lấp được ô đó.

### Tạo danh sách phương thức và lịch đối soát

Một bài tìm **đối tượng thiếu** có thể hỏi phương thức nào chưa từng thu tiền. Bài này hỏi phương thức nào thiếu **trong ngày nào**. Một phương thức như chuyển khoản có thể có giao dịch hôm thứ Sáu nhưng vẫn thiếu vào thứ Năm. Ta cần đặt hai danh sách cạnh nhau trước khi đọc giao dịch.

Danh sách theo dõi do nghiệp vụ quyết định. Mỗi dòng của `methods` là một phương thức được đối soát, kể cả khi nó chưa xuất hiện trong giao dịch.

| method |
| --- |
| bank_transfer |
| card |

`calendar` là **calendar spine** của báo cáo: một dòng cho mỗi ngày dự kiến. Hai cột là đầu ngày và đầu ngày kế tiếp theo UTC. Mỗi khoảng là `[start_utc, end_utc)`: lấy đúng lúc mở ngày và để đúng lúc mở ngày kế tiếp cho khoảng sau.

| start_utc | end_utc |
| --- | --- |
| 2025-01-02 00:00+00 | 2025-01-03 00:00+00 |
| 2025-01-03 00:00+00 | 2025-01-04 00:00+00 |

### Tạo mọi ô dự kiến bằng CROSS JOIN

Ghép từng phương thức với từng ngày. Ngày 2 còn có ô chuyển khoản dù bảng giao dịch mẫu chưa có hàng chuyển khoản nào ngày 2. Nếu bắt đầu từ `payments`, ô này không tồn tại để ta kiểm tra. Với hai ngày và hai phương thức, `expected_grid` có bốn dòng. Mỗi dòng là một cặp phương thức–ngày và còn mang `end_utc` để so thời gian.

| start_utc | method |
| --- | --- |
| 2025-01-02 00:00+00 | bank_transfer |
| 2025-01-02 00:00+00 | card |
| 2025-01-03 00:00+00 | bank_transfer |
| 2025-01-03 00:00+00 | card |

### Xác định giao dịch thực tế nào có thể lấp một ô

Từ năm dòng mẫu trong truy vấn dưới, bỏ 704 vì thất bại. Các dòng còn lại là `actual_transactions`, một dòng cho mỗi lượt thu tiền thành công. Hai dòng 701 và 702 thuộc cùng một ô. Dòng 703 đứng đúng ranh giới bắt đầu ngày 3. Dòng 705 đủ điều kiện về trạng thái nhưng nằm ngoài hai ngày báo cáo.

| payment_id | method | processed_at |
| ---: | --- | --- |
| 701 | card | 2025-01-02 00:00+00 |
| 702 | card | 2025-01-02 23:59+00 |
| 703 | bank_transfer | 2025-01-03 00:00+00 |
| 705 | bank_transfer | 2025-01-04 00:00+00 |

Đặt bốn ô dự kiến bên cạnh các lượt hợp lệ. Hãy tìm ô tồn tại dù chưa hề có giao dịch. Ký hiệu ∅ chỉ ô thiếu.

![Ma trận phương thức và ngày. Ô thẻ ngày 2 có 701 và 702. Ô chuyển khoản ngày 3 có 703. Hai ô còn lại trống.](/images/lessons/sql-payment-reconciliation-grid.svg)

Ô thẻ ngày 2 vẫn là một ô dù chứa hai lượt khớp. Bước kế tiếp sẽ đọc dấu hiệu có hoặc không của từng ô.

### Dùng NOT EXISTS để tìm ô chưa có giao dịch

Đọc một ô của `expected_grid` rồi hỏi có dòng giao dịch nào khớp **cùng phương thức và cùng khoảng** hay không. Ô thẻ ngày 2 biến mất ngay khi có 701 hoặc 702. Ô chuyển khoản ngày 2 vẫn còn vì 703 bằng cận trên của ngày 2. Điều kiện `<` giữ 703 cho ngày 3. Số dòng giao dịch khớp không làm nhân dòng kết quả vì câu hỏi chỉ cần biết có tồn tại một dòng hay không.

```sql runnable
WITH methods(method) AS (
    VALUES ('card'), ('bank_transfer')
), calendar(start_utc, end_utc) AS (
    VALUES (TIMESTAMPTZ '2025-01-02 00:00:00+00', TIMESTAMPTZ '2025-01-03 00:00:00+00'),
           (TIMESTAMPTZ '2025-01-03 00:00:00+00', TIMESTAMPTZ '2025-01-04 00:00:00+00')
), payment_sample(payment_id, method, processed_at, type, status) AS (
    VALUES (701, 'card', TIMESTAMPTZ '2025-01-02 00:00:00+00', 'charge', 'succeeded'),
           (702, 'card', TIMESTAMPTZ '2025-01-02 23:59:00+00', 'charge', 'succeeded'),
           (703, 'bank_transfer', TIMESTAMPTZ '2025-01-03 00:00:00+00', 'charge', 'succeeded'),
           (704, 'card', TIMESTAMPTZ '2025-01-03 12:00:00+00', 'charge', 'failed'),
           (705, 'bank_transfer', TIMESTAMPTZ '2025-01-04 00:00:00+00', 'charge', 'succeeded')
), expected_grid AS (
    SELECT m.method, c.start_utc, c.end_utc
    FROM methods AS m CROSS JOIN calendar AS c
), actual_transactions AS (
    SELECT payment_id, method, processed_at
    FROM payment_sample
    WHERE type = 'charge' AND status = 'succeeded'
)
SELECT CAST(g.start_utc AT TIME ZONE 'UTC' AS date) AS reconciliation_day,
       g.method
FROM expected_grid AS g
WHERE NOT EXISTS (
    SELECT 1
    FROM actual_transactions AS a
    WHERE a.method = g.method
      AND a.processed_at >= g.start_utc
      AND a.processed_at < g.end_utc
)
ORDER BY reconciliation_day, g.method;
```

| reconciliation_day | method |
| --- | --- |
| 2025-01-02 | bank_transfer |
| 2025-01-03 | card |

Mỗi dòng cuối là một ô đối soát còn thiếu. `reconciliation_day` là tên cột đầu ra do SELECT cuối đặt, dùng được trong `ORDER BY`. Trong `WHERE` và các điều kiện đối chiếu, hãy đọc `g.start_utc` và `g.end_utc` từ nguồn. Muốn dùng bí danh ngày ở bước lọc khác, tạo cột đó trong CTE trước rồi đọc nó từ CTE.

### Kiểm tra cách nối và giá trị NULL

Cùng khung có thể viết bằng `LEFT JOIN` rồi tìm phía giao dịch trống. Đặt cả ba điều kiện khớp trong `ON`, sau đó kiểm tra một cột chắc chắn có giá trị trên giao dịch hợp lệ. Ở đây đó là `payment_id`.

```sql
FROM expected_grid AS g
LEFT JOIN actual_transactions AS a
    ON a.method = g.method
   AND a.processed_at >= g.start_utc
   AND a.processed_at < g.end_utc
WHERE a.payment_id IS NULL
```

Nếu chuyển điều kiện thời gian của phía phải xuống `WHERE`, dòng không ghép được có timestamp `NULL`. Phép so sánh với nó cho kết quả UNKNOWN và dòng thiếu có thể biến mất. Tương tự, thử `'card' NOT IN ('bank_transfer', NULL)`: kết quả là UNKNOWN, không qua WHERE. `NOT EXISTS` với đầy đủ khóa và khoảng thời gian diễn đạt trực tiếp câu hỏi cần trả lời.

### Đọc dấu vết của cả một ô, thay vì chỉ đếm hàng

Nếu còn phân vân giữa anti-join và một phép nối thường, giữ nguyên các CTE rồi chạy phép nối trên khóa đầy đủ, tạm bỏ `WHERE a.payment_id IS NULL`. Đây là phần thay cho SELECT cuối:

```sql
SELECT CAST(g.start_utc AT TIME ZONE 'UTC' AS date) AS reconciliation_day,
       g.method, a.payment_id
FROM expected_grid AS g
LEFT JOIN actual_transactions AS a
    ON a.method = g.method
   AND a.processed_at >= g.start_utc
   AND a.processed_at < g.end_utc
ORDER BY reconciliation_day, g.method, a.payment_id;
```

| reconciliation_day | method | payment_id |
| --- | --- | ---: |
| 2025-01-02 | bank_transfer | NULL |
| 2025-01-02 | card | 701 |
| 2025-01-02 | card | 702 |
| 2025-01-03 | bank_transfer | 703 |
| 2025-01-03 | card | NULL |

Bốn ô đầu vào trở thành năm dòng nối vì ô thẻ ngày 2 khớp hai lượt thu. Thêm lại `WHERE a.payment_id IS NULL` giữ đúng hai ô cần báo cáo. Nếu chỉ kiểm tra phương thức trong `ON`, giao dịch 703 sẽ lấp cả hai ngày chuyển khoản và 701 sẽ che mất ô thẻ ngày 3. Một cặp đầy đủ gồm **phương thức và khoảng ngày**. Khi dữ liệu đến từ bảng `payments` thật, kiểm tra giới hạn nghiệp vụ của `type` và `status` trước khi dùng cùng phép nối.

### Thử từng bước trước khi mở Practice

Giữ hai ngày và thêm `cash` vào danh sách phương thức. Trước khi sửa truy vấn, hãy đếm số ô dự kiến và xác định số ô mới thực sự thiếu.

1. Chưa cần viết anti-join. Đọc riêng `expected_grid`. Mỗi ngày có đủ ba phương thức chưa?
2. Đọc `actual_transactions`. Có giao dịch tiền mặt nào đủ điều kiện không? Có trường nào bắt buộc kiểm tra thêm ngoài thời gian?
3. Chạy SELECT cuối. Nếu một ô tiền mặt biến mất, thử xem điều kiện theo phương thức có đang tham chiếu đúng hai nguồn hay không.

Trong tab Practice, bài **Đối soát thu tiền theo ngày và phương thức** dùng bảng `payments` của Chalkline Store với một bộ ngày khác. Trong [SQL Interviews](/#/practice/interviews), bài `sp-antijoin-04` chỉ xuất hiện khi kho local được bật. Bài đó tổ chức khung theo cửa hàng và tháng, có thể dùng cách sinh lịch của môi trường Interview.

## Kết luận

CTE đặt tên các bước xử lý, giúp đọc và bảo trì truy vấn dễ hơn. Nó không thay thế mọi subquery và không phải bảng lưu trữ lâu dài.
