---
schema_version: 1
id: sql-advanced-create-view
title: CREATE VIEW như một truy vấn có tên
description: Tách định nghĩa truy vấn được tái sử dụng và phân biệt view thường với
  một bản sao dữ liệu.
order: 1
estimated_minutes: 17
time_breakdown:
  reading: 15
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-32
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-cte
- sql-intermediate-join-nhieu-bang
status: published
---

# CREATE VIEW như một truy vấn có tên

Hai màn hình cần cùng danh sách đơn đã thanh toán. Đặt tên cho điều kiện chung giúp hai nơi đọc cùng một kết quả. Hãy tạo view trước, thay đổi một đơn ở bảng nguồn rồi chạy lại để xem view đọc dữ liệu ở thời điểm nào.

## CREATE VIEW

### Đọc lại đơn đã thanh toán sau khi nguồn đổi

Ta sẽ đọc cùng một view hai lần. Ở lần đầu, đơn 101 đã thanh toán và đơn 102 vẫn ở `placed`. Giữa hai lần đọc, câu `UPDATE` chỉ thay đổi trạng thái trong bảng nguồn. Để đối chiếu, khối cũng chụp kết quả view vào một bảng bằng `CREATE TABLE AS` trước khi `UPDATE` chạy. Viết trước kết quả của ba câu `SELECT`.

```sql
CREATE TEMP TABLE demo_orders (
    order_id integer PRIMARY KEY,
    status text NOT NULL,
    amount numeric(10, 2) NOT NULL
);
INSERT INTO demo_orders VALUES (101, 'paid', 30), (102, 'placed', 20);
CREATE TEMP VIEW demo_paid_orders AS
SELECT order_id, amount
FROM demo_orders
WHERE status = 'paid';
SELECT * FROM demo_paid_orders ORDER BY order_id;
CREATE TEMP TABLE demo_paid_snapshot AS
SELECT * FROM demo_paid_orders;
UPDATE demo_orders SET status = 'paid' WHERE order_id = 102;
SELECT * FROM demo_paid_orders ORDER BY order_id;
SELECT * FROM demo_paid_snapshot ORDER BY order_id;
```

```text
 order_id | amount
----------+--------
      101 |  30.00
(1 row)

 order_id | amount
----------+--------
      101 |  30.00
      102 |  20.00
(2 rows)

 order_id | amount
----------+--------
      101 |  30.00
(1 row)
```

Lần đọc đầu thấy đơn 101 và số tiền `30.00`. Sau khi đổi đơn 102 thành `paid`, lần đọc thứ hai thấy cả đơn 101 lẫn đơn 102 với số tiền `20.00`. Câu `CREATE VIEW` đã lưu quy tắc “đọc mã đơn và số tiền của các dòng `paid`”, không lưu dòng nào. Mỗi lần gọi view, PostgreSQL dùng quy tắc ấy trên dữ liệu mà truy vấn có thể nhìn thấy lúc đó. Bảng `demo_paid_snapshot` thì khác: nó đã lưu các dòng tại thời điểm tạo, nên vẫn chỉ có đơn 101 cho tới khi được tạo lại.

![Đơn 102 ban đầu nằm ngoài bộ lọc. Khi trạng thái đổi, cùng view trả thêm dòng đó.](/images/lessons/sql-advanced-32-create-view.svg)

Khối dùng `CREATE TEMP VIEW` vì `demo_orders` là bảng tạm. View tạm chỉ sống trong phiên hiện tại và mất khi phiên đóng, cùng với bảng tạm. Một view tham chiếu bảng tạm luôn thành view tạm. Nếu viết `CREATE VIEW` mà thiếu `TEMP`, PostgreSQL vẫn tạo view tạm và báo `NOTICE:  view "demo_paid_orders" will be a temporary view`. Viết `TEMP` tường minh giúp người đọc thấy ngay ý định đó.

Thử đổi trạng thái của đơn 101 ra khỏi `paid`. Lần đọc tiếp theo sẽ chỉ thấy đơn 102. Hai màn hình cùng đọc view sẽ áp dụng cùng định nghĩa mà không phải chép điều kiện riêng. Bước kế tiếp là chọn tên và danh sách cột sao cho những nơi dùng view biết rõ họ đang nhận gì.

## Cấp dòng của view

### Một dòng mỗi đơn hay một dòng mỗi món hàng

Mỗi dòng của `demo_paid_orders` là một đơn. Khi view có `JOIN`, cấp dòng đi theo phía nhiều hơn của phép nối. Thêm bảng món hàng: đơn 101 có hai món, đơn 102 có một món. Dự đoán số dòng của view mới.

```sql
CREATE TEMP TABLE demo_order_items (
    order_id integer NOT NULL REFERENCES demo_orders,
    sku text NOT NULL,
    line_amount numeric(10, 2) NOT NULL
);
INSERT INTO demo_order_items VALUES
    (101, 'PEN', 10), (101, 'BOOK', 20), (102, 'BAG', 20);
CREATE TEMP VIEW demo_paid_order_lines AS
SELECT o.order_id, i.sku, i.line_amount
FROM demo_orders AS o
JOIN demo_order_items AS i ON i.order_id = o.order_id
WHERE o.status = 'paid';
SELECT * FROM demo_paid_order_lines ORDER BY order_id, sku;
SELECT count(*) AS line_rows, count(DISTINCT order_id) AS orders
FROM demo_paid_order_lines;
```

```text
 order_id | sku  | line_amount
----------+------+-------------
      101 | BOOK |       20.00
      101 | PEN  |       10.00
      102 | BAG  |       20.00
(3 rows)

 line_rows | orders
-----------+--------
         3 |      2
(1 row)
```

Cả hai đơn đều `paid`, nhưng view trả ba dòng: mỗi dòng là một món hàng của một đơn đã thanh toán. Ai đếm `count(*)` trên view này để lấy “số đơn đã thanh toán” sẽ được 3 thay vì 2. Tên `demo_paid_order_lines` nói rõ cấp dòng. Cấp dòng là một phần của hợp đồng giữa view và bên dùng, giống như tên cột.

## Danh sách cột được cố định lúc tạo view

### `SELECT *` trong định nghĩa không theo kịp bảng nguồn

Liệt kê `order_id` và `amount` để ứng dụng đọc view biết chính xác các cột nhận được. Một câu hỏi tự nhiên là: nếu định nghĩa view dùng `SELECT *`, cột mới thêm vào bảng nguồn có tự xuất hiện không? Dự đoán trước khi chạy.

```sql
CREATE TEMP VIEW demo_orders_all AS
SELECT * FROM demo_orders;
ALTER TABLE demo_orders ADD COLUMN internal_note text;
SELECT * FROM demo_orders_all ORDER BY order_id;
```

```text
 order_id | status | amount
----------+--------+--------
      101 | paid   |  30.00
      102 | paid   |  20.00
(2 rows)
```

Không có `internal_note`. PostgreSQL mở rộng `*` thành danh sách cột ngay lúc `CREATE VIEW` và lưu danh sách ấy (`order_id, status, amount`). Vì thế, dù định nghĩa có dùng `*` hay liệt kê cột, cột mới thêm vào nguồn không tự xuất hiện trong view. Rủi ro thật nằm ở bên gọi viết `SELECT * FROM view`: khi view được thay bằng định nghĩa có thêm cột, kết quả của họ đổi hình dạng mà câu truy vấn không đổi chữ nào.

### Thay định nghĩa và dependency

`CREATE OR REPLACE VIEW` chỉ được thêm cột mới ở cuối danh sách. Nó không được bỏ cột, đổi tên hay đổi kiểu của cột đã có. Ngược lại, bảng nguồn cũng bị giữ: PostgreSQL ghi lại rằng view phụ thuộc vào bảng và các cột nó dùng (dependency). Bản ghi phiên psql dưới đây cho thấy bốn thay đổi bị từ chối trên PostgreSQL 16. Mỗi thông báo nằm ngay dưới câu lệnh của nó.

```text
CREATE OR REPLACE TEMP VIEW demo_paid_orders AS
SELECT order_id
FROM demo_orders
WHERE status = 'paid';
ERROR:  cannot drop columns from view
CREATE OR REPLACE TEMP VIEW demo_paid_orders AS
SELECT order_id, amount AS total
FROM demo_orders
WHERE status = 'paid';
ERROR:  cannot change name of view column "amount" to "total"
HINT:  Use ALTER VIEW ... RENAME COLUMN ... to change name of view column instead.
ALTER TABLE demo_orders DROP COLUMN status;
ERROR:  cannot drop column status of table demo_orders because other objects depend on it
DETAIL:  view demo_paid_orders depends on column status of table demo_orders
view demo_paid_order_lines depends on column status of table demo_orders
view demo_orders_all depends on column status of table demo_orders
HINT:  Use DROP ... CASCADE to drop the dependent objects too.
DROP TABLE demo_orders;
ERROR:  cannot drop table demo_orders because other objects depend on it
DETAIL:  view demo_paid_orders depends on table demo_orders
constraint demo_order_items_order_id_fkey on table demo_order_items depends on table demo_orders
view demo_paid_order_lines depends on table demo_orders
view demo_orders_all depends on table demo_orders
HINT:  Use DROP ... CASCADE to drop the dependent objects too.
```

`CASCADE` sẽ xóa luôn các view phụ thuộc, nên chỉ dùng khi đã biết ai đang đọc chúng. Muốn bỏ hoặc đổi kiểu một cột của view, phải `DROP VIEW` rồi tạo lại, và các view khác dựa trên nó cũng bị ảnh hưởng.

Tên cột chưa phải toàn bộ hợp đồng. Báo cáo đang gọi `SELECT order_id, amount FROM demo_paid_orders`, và `SUM(amount)` trên view đổi từ `30.00` thành `50.00` sau khi đơn 102 được thanh toán. Nếu đội đổi cách tính `amount` từ 30 tiền hàng sang 33 đã gồm phí, câu báo cáo vẫn chạy nhưng chỉ số đổi nghĩa. Người dùng view cần biết tên cột, cấp dòng, quy tắc `paid` và ý nghĩa số tiền.

## View không tự làm truy vấn nhanh

### View được thay bằng định nghĩa của nó

View không tính trước gì. Khi câu gọi nhắc tới view, bộ rewriter của PostgreSQL thay tên view bằng định nghĩa đã lưu, rồi planner lập kế hoạch cho câu đã ghép. Câu `SELECT * FROM demo_paid_orders WHERE order_id = 101` được lập kế hoạch như `SELECT order_id, amount FROM demo_orders WHERE status = 'paid' AND order_id = 101`. Hai vị từ, một từ view và một từ câu gọi, có thể cùng được đẩy xuống bước quét bảng.

```sql
EXPLAIN (COSTS OFF)
SELECT * FROM demo_paid_orders WHERE order_id = 101;
```

```text
 Index Scan using demo_orders_pkey on demo_orders
   Index Cond: (order_id = 101)
   Filter: (status = 'paid'::text)
```

Kế hoạch đo trên PostgreSQL 16.15, bảng tạm hai dòng chưa `ANALYZE`, cấu hình mặc định, `COSTS OFF`. Trong kế hoạch không có nút nào mang tên view. Vị từ của câu gọi thành `Index Cond` trên khóa chính, còn vị từ `paid` của view thành `Filter` trên cùng bước quét. Hệ quả: view nhanh hay chậm đúng bằng truy vấn đã ghép. Nếu định nghĩa chứa phép nối hay tổng hợp nặng, mỗi lần đọc đều chạy lại phần đó. Để tìm chỗ chậm, xem `EXPLAIN` của câu đọc view như với một truy vấn thường.

Nếu cần dữ liệu đã tính trước, materialized view là một lựa chọn khác. Nó lưu kết quả như bảng chụp ở trên và chỉ cập nhật khi chạy `REFRESH MATERIALIZED VIEW`, nên có thêm chi phí lưu, chi phí refresh và độ trễ dữ liệu.

## Ghi nhớ

- View thường lưu câu truy vấn, không lưu dữ liệu. Mỗi lần đọc chạy lại trên dữ liệu hiện thấy, khác với bảng chụp `CREATE TABLE AS`.
- Danh sách cột cố định lúc tạo view, kể cả khi viết `*`. `CREATE OR REPLACE VIEW` chỉ được thêm cột ở cuối. Dependency chặn việc bỏ cột hay bảng nguồn mà view đang dùng.
- Cấp dòng, quy tắc lọc và ý nghĩa cột là hợp đồng với bên dùng.
- View được thay bằng định nghĩa của nó trước khi lập kế hoạch. Nó không làm truy vấn nhanh hơn, nên hãy đo riêng khi mục tiêu là hiệu năng.

## Đọc thêm

[PostgreSQL 16: Views](https://www.postgresql.org/docs/16/tutorial-views.html) · [CREATE VIEW](https://www.postgresql.org/docs/16/sql-createview.html)
