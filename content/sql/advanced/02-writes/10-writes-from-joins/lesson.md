---
schema_version: 1
id: sql-advanced-writes-from-joins
title: "UPDATE qua JOIN, DELETE và TRUNCATE"
description: Kiểm tra số dòng nguồn khớp với mỗi dòng đích trước khi cập nhật hoặc
  xóa bằng quan hệ.
order: 4
estimated_minutes: 29
time_breakdown:
  reading: 21
  practice: 6
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-10
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-update
- sql-intermediate-join-nhieu-bang
status: published
---

# UPDATE qua JOIN, DELETE và TRUNCATE

Sản phẩm 1 đang có giá 10. Sản phẩm 2 đang có giá 20. Tệp nhập chỉ gửi giá mới 12 cho sản phẩm 1. Mục tiêu là đổi đúng giá của sản phẩm 1 rồi kiểm tra lại cả hai dòng.

## SELECT với JOIN

### Xem dòng nào ghép được trước khi sửa

Bảng `demo_products` giữ giá đang dùng ở cột price. Bảng `demo_prices` giữ giá từ tệp ở cột `new_price`. Cả hai cùng có `product_id`. Để biết lấy giá 12 cho sản phẩm nào, ta so hai cột mã. Hình nối **mã 1 với mã 1**, rồi đặt giá cũ và giá mới cạnh nhau ở bảng kết quả. Mã 2 chỉ có mặt ở bảng sản phẩm nên không có dòng trong kết quả `JOIN`.

![Hai bảng có tên cột. ID 1 khớp và cho một dòng với old_price là 10, new_price là 12. ID 2 không có giá mới.](/images/lessons/sql-advanced-10-writes-from-joins.svg)

```sql runnable
WITH demo_products(product_id, price) AS (
    VALUES (1, 10), (2, 20)
), demo_prices(product_id, new_price) AS (
    VALUES (1, 12)
)
SELECT p.product_id, p.price AS old_price, s.new_price
FROM demo_products AS p
JOIN demo_prices AS s ON s.product_id = p.product_id
ORDER BY p.product_id;
```

Kết quả có đúng một dòng (1, 10, 12). Đây là danh sách dự kiến sửa, chưa phải toàn bộ bảng sau khi cập nhật. Ta cần kiểm tra thêm một điều trước khi ghi. Mỗi mã đích có nhận **đúng một** giá mới hay không?

## UPDATE ... FROM

### Ghi giá 12 rồi đọc lại cả hai sản phẩm

Trong một phiên PostgreSQL thử nghiệm, tạo hai bảng tạm cùng dữ liệu. Đọc `WHERE` của `UPDATE` cạnh ON của câu `SELECT` phía trên. Cả hai tìm cặp cùng `product_id`. Sau khi cặp được tìm thấy, SET lấy s.`new_price` từ dòng tệp và ghi vào price của sản phẩm đích.

```sql
CREATE TEMP TABLE demo_products (
    product_id integer PRIMARY KEY,
    price numeric(10, 2) NOT NULL
);
CREATE TEMP TABLE demo_prices (
    product_id integer PRIMARY KEY,
    new_price numeric(10, 2) NOT NULL
);
INSERT INTO demo_products VALUES (1, 10), (2, 20);
INSERT INTO demo_prices VALUES (1, 12);

UPDATE demo_products AS p
SET price = s.new_price
FROM demo_prices AS s
WHERE s.product_id = p.product_id
RETURNING p.product_id, p.price;

SELECT product_id, price FROM demo_products ORDER BY product_id;
```

`RETURNING` chỉ hiện (1, 12.00), vì câu ghi chỉ chạm dòng 1. `SELECT` cuối vẫn có hai sản phẩm. Mã 2 giữ nguyên giá 20.00. Nếu giá của mã 2 cũng đổi, quay lại điều kiện nối theo `product_id`.

| product_id | price trước UPDATE | price sau UPDATE |
| ---: | ---: | ---: |
| 1 | 10.00 | 12.00 |
| 2 | 20.00 | 20.00 |

`UPDATE ... FROM` chọn dòng đích giống `INNER JOIN`. PostgreSQL ghép từng dòng của `demo_products` với các dòng trong `FROM`, rồi giữ các cặp thỏa `WHERE`. Dòng đích có ít nhất một cặp thì bị sửa. Dòng đích không có cặp nào, như mã 2, không xuất hiện trong phép ghép nên giữ nguyên giá trị cũ. Lệnh không đặt price của mã 2 thành NULL.

### Lỗi thường gặp: viết lại bảng đích trong FROM

Bảng đích đã có mặt sau từ `UPDATE`. Nếu thêm `demo_products` vào `FROM` một lần nữa, PostgreSQL coi đó là một bản thứ hai của cùng bảng, tức một self-join. Điều kiện nối bên dưới chỉ liên kết bản thứ hai `p2` với `demo_prices`. Không điều kiện nào liên kết `p2` với dòng đích `p`.

Ví dụ dùng `BEGIN` và `ROLLBACK` để thử rồi hủy. Ngoài giao dịch, mỗi lệnh ghi được lưu ngay khi chạy xong (autocommit). `BEGIN` mở một giao dịch, nên các thay đổi sau đó chưa được lưu hẳn. `ROLLBACK` hủy mọi thay đổi kể từ `BEGIN`, bảng trở về như lúc trước `BEGIN`. Bài COMMIT và ROLLBACK sẽ giảng kỹ hơn về giao dịch.

```sql
BEGIN;
UPDATE demo_products AS p
SET price = s.new_price
FROM demo_products AS p2
JOIN demo_prices AS s ON s.product_id = p2.product_id
RETURNING p.product_id, p.price;
ROLLBACK;
```

Phần `FROM` tạo đúng một dòng: `p2` mã 1 ghép với giá 12. Vì `p` không bị ràng buộc, dòng đó ghép với **mọi** dòng đích. `RETURNING` trả hai dòng (1, 12.00) và (2, 12.00), tức sản phẩm 2 cũng bị đổi sang giá 12. `ROLLBACK` trả lại bảng như trước, mã 2 vẫn là 20.00. Cách đúng là chỉ viết bảng nguồn trong `FROM` và nối nó với bảng đích trong `WHERE`, như ví dụ trước.

## GROUP BY và HAVING

### Phát hiện khi một mã nhận hai giá

Bảng tạm `demo_prices` có khóa chính nên chặn mã lặp lúc nạp. Tệp thô chưa qua kiểm tra có thể chứa cả (1, 12) và (1, 13). Nếu ghép tệp đó với sản phẩm, mã 1 sẽ có hai dòng dự kiến: (1, 10, 12) và (1, 10, 13). `UPDATE` chỉ có một ô price để ghi. Thử với một bảng tạm không có khóa chính, trong một giao dịch sẽ hủy.

```sql
CREATE TEMP TABLE demo_raw_prices (product_id integer, new_price numeric(10, 2));
INSERT INTO demo_raw_prices VALUES (1, 12), (1, 13);

BEGIN;
UPDATE demo_products AS p
SET price = r.new_price
FROM demo_raw_prices AS r
WHERE r.product_id = p.product_id
RETURNING p.product_id, p.price;
ROLLBACK;
```

PostgreSQL 16 không báo lỗi. Lệnh báo `UPDATE 1` và `RETURNING` chỉ có một dòng cho mã 1. Mỗi dòng đích chỉ được cập nhật **một lần**, bằng một trong hai dòng nguồn khớp. PostgreSQL không quy định dòng nào: giá ghi vào có thể là 12.00 hoặc 13.00, và kết quả có thể đổi khi dữ liệu hoặc kế hoạch thực thi đổi. Lệnh chạy "thành công" nhưng giá trị ghi vào là ngẫu nhiên theo nghĩa thực tế.

Hai lệnh ghi khác của PostgreSQL xử lý trường hợp này chặt hơn. `INSERT ... ON CONFLICT DO UPDATE` (bài UPSERT) và `MERGE` báo lỗi `cannot affect row a second time` khi cùng một dòng đích bị chạm hai lần trong một lệnh. `UPDATE ... FROM` không có phép kiểm đó, nên ta phải tự kiểm. Đếm số dòng mỗi mã ngay trên tệp để phát hiện trường hợp này.

```sql runnable
WITH incoming(product_id, new_price) AS (
    VALUES (1, 12), (1, 13), (3, 30)
)
SELECT product_id, COUNT(*) AS price_rows
FROM incoming
GROUP BY product_id
HAVING COUNT(*) > 1
ORDER BY product_id;
```

Kết quả là (1, 2): mã 1 có hai dòng giá. Mã 3 chỉ có một dòng nên bị `HAVING` loại. Bỏ trùng bằng `DISTINCT` không giải quyết được, vì `DISTINCT` chỉ gộp các dòng giống nhau ở **mọi** cột được chọn.

```sql runnable
WITH incoming(product_id, new_price) AS (
    VALUES (1, 12), (1, 13), (3, 30)
)
SELECT DISTINCT product_id, new_price
FROM incoming
ORDER BY product_id, new_price;
```

| product_id | new_price |
| ---: | ---: |
| 1 | 12 |
| 1 | 13 |
| 3 | 30 |

Hai dòng (1, 12) và (1, 13) khác nhau ở `new_price`, nên `DISTINCT` giữ cả hai và mã 1 vẫn có hai giá. Nếu tệp có ngày hiệu lực và giá 13 là mức mới đã đến ngày áp dụng, chọn dòng đó trước, rồi chạy lại câu `SELECT` ghép để xác nhận mã 1 chỉ có một giá. Nếu tệp chỉ có mã và giá, cần làm rõ dòng nào đúng trước khi ghi.

## DELETE ... USING

### Chỉ xóa đơn vừa có yêu cầu vừa còn là bản nháp

Danh sách dọn dẹp có mã 101 và 102. Bảng đơn có thêm 103. Kiểm tra hai điều kiện riêng trên từng mã để biết câu `DELETE` sẽ chọn dòng nào.

| order_id | status | Có yêu cầu dọn | Kết quả |
| ---: | --- | --- | --- |
| 101 | draft | Có | Xóa |
| 102 | paid | Có | Giữ |
| 103 | draft | Không | Giữ |

```sql
CREATE TEMP TABLE demo_order_drafts (
    order_id integer PRIMARY KEY,
    status text NOT NULL
);
CREATE TEMP TABLE demo_cleanup_requests (order_id integer PRIMARY KEY);
INSERT INTO demo_order_drafts VALUES (101, 'draft'), (102, 'paid'), (103, 'draft');
INSERT INTO demo_cleanup_requests VALUES (101), (102);

DELETE FROM demo_order_drafts AS o
USING demo_cleanup_requests AS r
WHERE r.order_id = o.order_id
  AND o.status = 'draft'
RETURNING o.order_id;
```

Lệnh trả 101. `USING` đóng vai trò như `FROM` của `UPDATE`: điều kiện nối `r.order_id = o.order_id` và điều kiện trạng thái `o.status = 'draft'` đều nằm trong `WHERE`. Thử đọc lại điều kiện nếu bỏ o.status = 'draft'. Khi đó đơn đã thanh toán 102 cũng thỏa phép nối và sẽ bị xóa.

Nếu giữ trạng thái nhưng bỏ `r.order_id = o.order_id`, `USING` không còn điều kiện nối. Mỗi đơn ghép với **mọi** dòng yêu cầu, tức tích chéo 3 × 2 = 6 cặp. Lọc `status = 'draft'` giữ lại bốn cặp:

| o.order_id | o.status | r.order_id |
| ---: | --- | ---: |
| 101 | draft | 101 |
| 101 | draft | 102 |
| 103 | draft | 101 |
| 103 | draft | 102 |

Mỗi dòng đích chỉ bị xóa một lần, nên lệnh trả 101 và 103. Đơn 103 bị xóa dù không có yêu cầu. Chỉ cần bảng yêu cầu có ít nhất một dòng, mọi đơn draft đều bị xóa.

## DELETE và TRUNCATE

### Chọn phạm vi trước khi xóa

Bảng staging lưu đơn 101 còn nháp và đơn 102 đã xác nhận. Nếu cần xóa riêng đơn nháp, hãy viết điều kiện trên trạng thái và xem mã nào được trả về. Trong cùng ví dụ, một giao dịch riêng minh họa tình huống tệp nhập bị thay hoàn toàn và cần dọn cả bảng staging.

```sql
CREATE TEMP TABLE demo_staged_orders (order_id integer, status text);
INSERT INTO demo_staged_orders VALUES (101, 'draft'), (102, 'confirmed');

DELETE FROM demo_staged_orders WHERE status = 'draft' RETURNING order_id;
BEGIN;
TRUNCATE TABLE demo_staged_orders;
SELECT COUNT(*) FROM demo_staged_orders;
ROLLBACK;
SELECT order_id FROM demo_staged_orders;
```

DELETE trả mã 101. Trong giao dịch kế tiếp, TRUNCATE bỏ mọi dòng, nên số đếm là 0. PostgreSQL hoàn tác được TRUNCATE trong giao dịch này. Sau ROLLBACK, chỉ đơn 102 trở lại, vì thao tác DELETE 101 đã chạy trước BEGIN. Lệnh DELETE đó chạy ngoài giao dịch nên đã được lưu ngay (autocommit). `ROLLBACK` chỉ hủy những gì xảy ra sau `BEGIN`.

TRUNCATE nhanh vì không duyệt và xóa từng dòng, nhưng vì thế nó cũng bỏ qua nhiều thứ DELETE làm. Bảng dưới so sánh hành vi mặc định trên PostgreSQL 16.

| Tiêu chí | DELETE | TRUNCATE |
| --- | --- | --- |
| Chọn dòng | Có `WHERE`, `USING`, `RETURNING`. Thiếu `WHERE` thì xóa mọi dòng | Không có `WHERE`. Luôn bỏ toàn bộ bảng |
| Khóa | `ROW EXCLUSIVE`. Phiên khác vẫn đọc được bảng | `ACCESS EXCLUSIVE`. Chặn mọi thao tác của phiên khác, kể cả `SELECT`, đến khi giao dịch kết thúc |
| Trigger | Kích hoạt trigger `ON DELETE` cho các dòng bị xóa | Không kích hoạt trigger `ON DELETE`. Chỉ trigger `ON TRUNCATE` chạy |
| Cột identity, sequence | Không đổi | Mặc định `CONTINUE IDENTITY`: sequence không quay lại. `RESTART IDENTITY` mới đặt lại |
| Bảng khác có FK trỏ tới | Kiểm tra từng dòng bị xóa theo khóa ngoại | Mặc định `RESTRICT`: lệnh báo lỗi nếu bảng khác có FK trỏ tới, trừ khi bảng đó cũng được truncate trong cùng lệnh. `CASCADE` truncate cả các bảng đó |
| Hoàn tác trong giao dịch | Được | Được, như ví dụ trên |

Dùng `DELETE ... USING` ở trên khi lý do xóa nằm trong bảng yêu cầu. Dùng TRUNCATE khi thực sự cần dọn cả bảng. Vì khóa `ACCESS EXCLUSIVE` chặn cả người đọc, ví dụ chỉ dùng bảng tạm của phiên.

## Đọc thêm

[PostgreSQL 16: Data manipulation](https://www.postgresql.org/docs/16/dml.html)
