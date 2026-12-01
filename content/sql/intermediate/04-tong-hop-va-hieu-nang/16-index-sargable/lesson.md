---
schema_version: 1
id: sql-intermediate-index-sargable
title: Index và SARGable Predicates
description: 'Bài 16: B-tree, selectivity, expression/composite index.'
order: 2
estimated_minutes: 54
time_breakdown:
  reading: 39
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- products
- customers
- orders
columns_used:
  products:
  - product_id
  - name
  - unit_price
  customers:
  - customer_id
  - name
  orders:
  - order_id
  - customer_id
  - ordered_at
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-advanced-grouping
status: published
---

# Bài 16. Index — Viết truy vấn có thể tìm kiếm hiệu quả

Bộ phận hỗ trợ thường mở lịch sử của **một khách trong một tháng**. Bảng nguồn có một dòng mỗi đơn. Màn hình cần một dòng cho mỗi đơn thỏa điều kiện, gồm mã đơn và thời điểm đặt. Dùng lại `WHERE` và cách đặt cận tháng theo UTC đã học. Sau đó, chạy cùng câu truy vấn trên 20.000 đơn trước và sau khi tạo index. Hãy dự đoán mã đơn nào sẽ xuất hiện trong kết quả và đọc kế hoạch để xem PostgreSQL tìm đến chúng bằng cách nào.

## B-tree và phạm vi cần tìm

### Chọn đúng hai mốc của tháng

Ta cần đơn tháng 2 năm 2026 của khách 27 theo UTC. Đơn đúng 00:00 ngày 1 tháng 2 thuộc báo cáo. Đơn đúng 00:00 ngày 1 tháng 3 thuộc kỳ sau. Dùng `>=` cho đầu tháng 2 và `<` cho đầu tháng 3. Nhờ đó hai kỳ liền nhau chỉ tính đơn ở ranh giới một lần. Hai cận bên dưới có kiểu `timestamptz` và ghi rõ độ lệch `+00`. Nếu báo cáo theo giờ địa phương, hãy xác định hai mốc đầu tháng theo múi giờ báo cáo trước khi so với `ordered_at`.

**Index** là một cấu trúc lưu riêng. Index **B-tree** sắp xếp các giá trị dùng để tìm kiếm, gọi là *khóa*, rồi gắn mỗi mục khóa với một vị trí dòng trong vùng lưu dữ liệu chính của bảng, gọi là *heap*. Với cặp khóa `(customer_id, ordered_at)`, PostgreSQL có thể tìm đến nhóm có mã khách bằng 27 rồi duyệt khoảng thời gian trong nhóm ấy.

![Vùng tra của khách 27 trong B-tree. Đơn 6227 ở đúng đầu tháng 2, đơn 11627 vẫn trong khoảng, còn đơn 11827 ở đầu tháng 3 nên bị loại.](/images/lessons/sql-index-customer-month.svg)

Trong hình, `customer_id` và `ordered_at` là hai khóa. Cột `order_id` ghi mã của dòng bảng được tham chiếu. Theo dấu ba đơn. **6226** nằm trong tháng 2 nhưng thuộc khách 26, nên vùng tra của khách 27 bỏ qua đơn này. **6227** thuộc khách 27 và nằm đúng cận dưới được tính vào tháng. **11827** cũng thuộc khách 27 nhưng nằm đúng cận trên bị loại, nơi lượt duyệt dừng lại.

## EXPLAIN ANALYZE trước và sau khi tạo index

### Cùng 28 đơn, hai cách lấy dữ liệu

Chạy các khối SQL theo thứ tự trong cùng một phiên PostgreSQL thử nghiệm, thực thi riêng từng câu lệnh. Bảng tạm có 200 khách, mỗi khách đặt một đơn mỗi ngày trong 100 ngày từ ngày 1 tháng 1 năm 2026. Tất cả đơn ngày 1 tháng 1 mang trạng thái `paid`. Mẫu này lặp lại sau mỗi 10 ngày. Khách 27 có 28 đơn tháng 2, từ đơn 6227 ngày 1 tháng 2 đến đơn 11627 ngày 28 tháng 2.

```sql
SET TIME ZONE 'UTC';


CREATE TEMP TABLE index_orders (
    order_id integer PRIMARY KEY,
    customer_id integer NOT NULL,
    ordered_at timestamptz NOT NULL,
    status text NOT NULL
);


INSERT INTO index_orders
SELECT n,
       (n - 1) % 200 + 1,
       TIMESTAMPTZ '2026-01-01 00:00:00+00' + ((n - 1) / 200) * INTERVAL '24 hours',
       CASE WHEN ((n - 1) / 200) % 10 = 0 THEN 'paid' ELSE 'placed' END
FROM generate_series(1, 20000) AS seq(n);


ANALYZE index_orders;
```

`PRIMARY KEY` đã tạo B-tree duy nhất trên `order_id`. Câu đọc lịch sử lọc theo hai giá trị khác là mã khách và thời điểm đặt. `ANALYZE index_orders` thu thập thống kê dữ liệu cho planner, bộ phận ước lượng chi phí của từng cách đọc. **Selectivity** của điều kiện là tỷ lệ dòng thỏa điều kiện đó. Hai điều kiện về khách và tháng cùng giữ lại `28 / 20.000 = 0,14%` số dòng.

Trong PostgreSQL 16, `EXPLAIN` mặc định chỉ hiện kế hoạch đã chọn. Tùy chọn `ANALYZE` thực thi câu truy vấn để có số dòng đo được. `BUFFERS` mặc định tắt. Bật tùy chọn này để xem các lượt truy cập trang. `TIMING OFF` bỏ đo thời gian từng nút để ta tập trung vào số dòng và số trang. Mỗi nút là một thao tác trong kế hoạch.

```sql
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT order_id, ordered_at
FROM index_orders
WHERE customer_id = 27
  AND ordered_at >= TIMESTAMPTZ '2026-02-01 00:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-03-01 00:00:00+00';
```

Giờ tạo index cho câu đọc lịch sử. `CREATE INDEX` mặc định dùng B-tree khi bỏ `USING` và cho phép trùng giá trị khóa khi bỏ `UNIQUE`.

```sql
CREATE INDEX idx_test_customer_month
ON index_orders (customer_id, ordered_at);
```

Chạy lại nguyên câu `EXPLAIN` sau khi tạo index. Các đoạn trích bên dưới đo trên PostgreSQL 16.15 với thiết lập planner mặc định. Những điều kiện dài được xuống dòng cho dễ đọc.

```text
Seq Scan on index_orders  (cost=0.00..478.00 rows=28 width=12) (actual rows=28 loops=1)
  Filter: ((ordered_at >= '2026-02-01 00:00:00+00'::timestamp with time zone)
            AND (ordered_at < '2026-03-01 00:00:00+00'::timestamp with time zone)
            AND (customer_id = 27))
  Rows Removed by Filter: 19972
  Buffers: local hit=128
```

Trước khi có index ghép, `Seq Scan` quét bảng tuần tự. `Filter` kiểm tra đủ ba điều kiện. Lượt quét trả 28 đơn và loại 19.972 đơn, cộng lại đúng 20.000 dòng.

```text
Bitmap Heap Scan on index_orders  (cost=4.64..73.98 rows=28 width=12) (actual rows=28 loops=1)
  Heap Blocks: exact=28
  Buffers: local hit=28 read=2
  ->  Bitmap Index Scan on idx_test_customer_month  (cost=0.00..4.64 rows=28 width=0) (actual rows=28 loops=1)
        Index Cond: ((customer_id = 27)
                      AND (ordered_at >= '2026-02-01 00:00:00+00'::timestamp with time zone)
                      AND (ordered_at < '2026-03-01 00:00:00+00'::timestamp with time zone))
        Buffers: local read=2
```

Đọc nút con thụt vào trước. `Index Cond` ghi các điều kiện được kiểm tra trong index. `Bitmap Index Scan` gom được 28 vị trí dòng phù hợp. `Bitmap Heap Scan` dùng các vị trí đó để đến 28 trang bảng và lấy hai cột đầu ra. Hai kế hoạch trả cùng 28 đơn. Nếu màn hình cần thứ tự hiển thị cố định, dùng `ORDER BY ordered_at, order_id`. Thứ tự khóa mô tả cách xếp các mục bên trong B-tree.

`local` đếm lượt truy cập buffer cho bảng và index tạm. `hit` nghĩa là trang đã có trong buffer của PostgreSQL. `read` là lượt đọc trang do PostgreSQL không tìm thấy trang trong buffer. Số ở nút cha bao gồm các lượt truy cập của nút con. Ở đây công việc đổi từ quét 128 trang bảng thành đọc hai trang index và đến 28 trang bảng. Số lượt và cách đọc có thể thay đổi theo dữ liệu, thiết lập và trạng thái buffer.

## Index Cond, Filter và SARGable

### Tách điều kiện tra khóa khỏi điều kiện lọc trên dòng đã lấy

Giờ bộ phận hỗ trợ chỉ cần đơn đã thanh toán. Thêm `AND status = 'paid'` và dự đoán kết quả. Index đang có vẫn gồm hai khóa `customer_id` và `ordered_at`. PostgreSQL có thể kiểm tra trạng thái ở bước nào?

```sql
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT order_id, ordered_at
FROM index_orders
WHERE customer_id = 27
  AND ordered_at >= TIMESTAMPTZ '2026-02-01 00:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-03-01 00:00:00+00'
  AND status = 'paid';
```

```text
Bitmap Heap Scan on index_orders (actual rows=2 loops=1)
  Filter: (status = 'paid'::text)
  Rows Removed by Filter: 26
  ->  Bitmap Index Scan on idx_test_customer_month (actual rows=28 loops=1)
```

Bước tra index vẫn đưa ra 28 vị trí dòng. Sau khi đến các trang bảng, nút `Bitmap Heap Scan` áp dụng `Filter` để kiểm tra trạng thái và loại 26 dòng. Để xem hai dòng kết quả, bỏ dòng `EXPLAIN` rồi thêm `ORDER BY ordered_at, order_id` trước dấu chấm phẩy.

| order_id | ordered_at (UTC) |
| ---: | --- |
| 8027 | 2026-02-10 00:00:00+00 |
| 10027 | 2026-02-20 00:00:00+00 |

Một điều kiện được gọi là **SARGable** khi có thể dùng để tra trên khóa của một index cụ thể bằng toán tử mà index hỗ trợ. Planner vẫn chọn cách đọc theo chi phí ước lượng. Quay lại câu đọc tất cả trạng thái. Thử lọc tháng bằng cách đổi thời điểm đặt của mỗi đơn sang ngày theo UTC rồi mới so cận. Index gốc lưu thời điểm đặt, nên PostgreSQL có thể tra mã khách 27 rồi tính và kiểm tra ngày trên từng dòng lấy được.

```sql
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT order_id, ordered_at
FROM index_orders
WHERE customer_id = 27
  AND (ordered_at AT TIME ZONE 'UTC')::date >= DATE '2026-02-01'
  AND (ordered_at AT TIME ZONE 'UTC')::date < DATE '2026-03-01';
```

```text
Bitmap Heap Scan on index_orders (actual rows=28 loops=1)
  Filter: ((((ordered_at AT TIME ZONE 'UTC'::text))::date >= '2026-02-01'::date)
            AND (((ordered_at AT TIME ZONE 'UTC'::text))::date < '2026-03-01'::date))
  Rows Removed by Filter: 72
  ->  Bitmap Index Scan on idx_test_customer_month (actual rows=100 loops=1)
        Index Cond: (customer_id = 27)
```

| Câu đọc trên index ghép gốc | Vị trí lấy từ index | Dòng trả về sau khi đọc bảng |
| --- | ---: | ---: |
| Mã khách và hai cận so với thời điểm đặt | 28 | 28 |
| Cùng hai cận, thêm `status = 'paid'` | 28 | 2 |
| Mã khách và hai cận so với ngày UTC đã tính | 100 | 28 |

Kế hoạch cuối đến 100 trang bảng rồi áp dụng `Filter` để loại 72 đơn ngoài tháng 2. Hai cách lọc tháng cần trả cùng tập mã đơn. Kiểm tra cả hai chiều bằng `FULL JOIN` trên mã đơn duy nhất. Một mã chỉ có ở một phía sẽ có NULL ở phía kia, nên số mã khác biệt bên dưới phải bằng **0**.

```sql
WITH timestamp_bounds AS (
    SELECT order_id
    FROM index_orders
    WHERE customer_id = 27
      AND ordered_at >= TIMESTAMPTZ '2026-02-01 00:00:00+00'
      AND ordered_at < TIMESTAMPTZ '2026-03-01 00:00:00+00'
), utc_dates AS (
    SELECT order_id
    FROM index_orders
    WHERE customer_id = 27
      AND (ordered_at AT TIME ZONE 'UTC')::date >= DATE '2026-02-01'
      AND (ordered_at AT TIME ZONE 'UTC')::date < DATE '2026-03-01'
)
SELECT COUNT(*) AS differing_orders
FROM timestamp_bounds
FULL JOIN utc_dates USING (order_id)
WHERE timestamp_bounds.order_id IS NULL OR utc_dates.order_id IS NULL;
```

### Kiểm tra tác động của múi giờ phiên

Độ lệch `+00` cố định hai cận theo UTC. Khi một literal `timestamptz` thiếu độ lệch, PostgreSQL diễn giải giờ đã ghi theo thiết lập `TimeZone` của phiên. Ép trực tiếp `timestamptz` sang `date` cũng dùng múi giờ của phiên. Thử với thời điểm cách đầu tháng 3 đúng một micro giây, khi phiên đang ở UTC.

```sql
WITH sample(ordered_at) AS (
    VALUES (TIMESTAMPTZ '2026-02-28 23:59:59.999999+00')
)
SELECT (ordered_at AT TIME ZONE 'UTC')::date AS utc_day,
       ordered_at::date AS session_day,
       TIMESTAMPTZ '2026-03-01 00:00:00' AT TIME ZONE 'UTC' AS implicit_bound_utc
FROM sample;
```

Chạy riêng `SET TIME ZONE 'Asia/Ho_Chi_Minh';` rồi chạy lại cùng câu `SELECT`. Cột cuối hiển thị giờ UTC của literal được viết thiếu độ lệch.

| `TimeZone` của phiên | utc_day | session_day | implicit_bound_utc |
| --- | --- | --- | --- |
| `UTC` | 2026-02-28 | 2026-02-28 | 2026-03-01 00:00:00 |
| `Asia/Ho_Chi_Minh` | 2026-02-28 | 2026-03-01 | 2026-02-28 17:00:00 |

Với phiên theo giờ Việt Nam, phép ép trực tiếp đưa thời điểm mẫu sang tháng 3. Nếu bỏ độ lệch, cận cuối của báo cáo UTC sẽ sớm hơn bảy giờ. Chạy lại câu đối chiếu mã đơn trong phiên này để thấy hai cách ghi rõ UTC vẫn cho 0 mã khác biệt. Chạy lại `SET TIME ZONE 'UTC';` trước ví dụ tiếp theo.

### Lưu ngày đã tính vào index trên biểu thức

Ta có thể dùng chính điều kiện trên ngày UTC để tra khóa. **Index trên biểu thức** lưu giá trị đã tính làm khóa. Với đơn 6227, khóa mới là `(27, 2026-02-01)`, trong đó thành phần thứ hai có kiểu `date`. PostgreSQL yêu cầu các hàm và toán tử trong định nghĩa index phải là `IMMUTABLE`, tức luôn cho cùng kết quả với cùng đầu vào. Ngay cả sau `SET TIME ZONE 'UTC'`, lệnh như `CREATE INDEX idx_test_session_day ON index_orders ((ordered_at::date));` vẫn báo `functions in index expression must be marked IMMUTABLE`. Một phiên khác có thể ép cùng thời điểm thành ngày khác. Hãy cố định múi giờ ngay trong biểu thức của index.

```sql
CREATE INDEX idx_test_customer_utc_day
ON index_orders (customer_id, ((ordered_at AT TIME ZONE 'UTC')::date));
```

Chạy lại nguyên câu `EXPLAIN` dùng hai cận trên ngày UTC đã tính. Giờ cả hai cận ngày đều nằm trong `Index Cond`.

```text
Index Scan using idx_test_customer_utc_day on index_orders (actual rows=28 loops=1)
  Index Cond: ((customer_id = 27)
                AND (((ordered_at AT TIME ZONE 'UTC'::text))::date >= '2026-02-01'::date)
                AND (((ordered_at AT TIME ZONE 'UTC'::text))::date < '2026-03-01'::date))
```

Lượt tra chỉ còn 28 ứng viên so với 100 ở lần trước và trả đúng 28 đơn cũ. Cách tra này dùng được với biểu thức tương ứng. Lưu khóa đã tính chiếm thêm chỗ và PostgreSQL phải duy trì các giá trị đó khi ghi mục index tương ứng.

## Thứ tự cột trong index ghép

B-tree mặc định xếp tăng dần theo từng khóa, theo thứ tự khai báo. Trong PostgreSQL 16, các điều kiện bằng trên dãy khóa liên tiếp ở đầu và các cận trên khóa kế tiếp xác định vùng cần duyệt. Với `(customer_id, ordered_at)`, vùng cần tra là 28 khóa tháng 2 liền nhau của khách 27. Đổi vị trí các vế `AND` giữ nguyên thứ tự khóa của index.

Để thử thứ tự còn lại trên cùng dữ liệu, xóa hai index thử rồi tạo index đặt thời gian trước. Quay lại câu `EXPLAIN` đầu tiên với khách 27 và hai cận trên thời điểm đặt.

```sql
DROP INDEX idx_test_customer_utc_day;
DROP INDEX idx_test_customer_month;

CREATE INDEX idx_test_month_customer ON index_orders (ordered_at, customer_id);
```

```text
Index Scan using idx_test_month_customer on index_orders (actual rows=28 loops=1)
  Index Cond: ((ordered_at >= '2026-02-01 00:00:00+00'::timestamp with time zone)
                AND (ordered_at < '2026-03-01 00:00:00+00'::timestamp with time zone)
                AND (customer_id = 27))
```

Xét ba đơn đặt cùng lúc vào 00:00 ngày 1 tháng 2 theo UTC. Khi thời gian đứng trước, mã khách quyết định thứ tự giữa ba khóa trùng thời điểm. Ba mục liền nhau theo thứ tự sau.

| order_id | customer_id | Khách đứng trước | Thời gian đứng trước |
| ---: | ---: | --- | --- |
| 6226 | 26 | Ngoài vùng của khách 27 | Trong vùng tháng 2. Index loại khách 26. |
| 6227 | 27 | Trong vùng 28 khóa | Trong vùng tháng 2. Index giữ khách 27. |
| 6228 | 28 | Ngoài vùng của khách 27 | Trong vùng tháng 2. Index loại khách 28. |

Khi thời gian đứng trước, lượt tra đi qua vùng tháng 2 gồm `28 × 200 = 5.600` khóa. Điều kiện khách được kiểm tra ngay trong index nên chỉ 28 đơn khớp được lấy từ bảng. `actual rows=28` trong đoạn trích đếm số dòng nút trả ra. Độ rộng của vùng duyệt được suy ra từ thứ tự khóa và dữ liệu.

Để lập báo cáo cho mọi khách, chỉ giữ hai phép so sánh thời điểm trong `WHERE`. Với hai cận tháng 2, index đặt thời gian trước khoanh đúng vùng báo cáo. Lần đo dùng kế hoạch bitmap và trả 5.600 đơn. Giữ câu truy vấn đó rồi mở rộng khoảng từ ngày 2 tháng 1 đến hết ngày 10 tháng 4, với cận trên loại ngày 11 tháng 4.

```sql
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT order_id, ordered_at
FROM index_orders
WHERE ordered_at >= TIMESTAMPTZ '2026-01-02 00:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-04-11 00:00:00+00';
```

```text
Seq Scan on index_orders (actual rows=19800 loops=1)
  Filter: ((ordered_at >= '2026-01-02 00:00:00+00'::timestamp with time zone)
            AND (ordered_at < '2026-04-11 00:00:00+00'::timestamp with time zone))
  Rows Removed by Filter: 200
```

Khoảng này giữ 19.800 trong 20.000 đơn, tức 99%. Vì cần đến gần như mọi trang, planner ước lượng quét tuần tự có chi phí thấp hơn đi qua index.

## Partial index và INCLUDE

### Chỉ đưa đơn đã thanh toán vào index

Khi bỏ `WHERE`, `CREATE INDEX` lập index trên toàn bảng. **Partial index** là index có `WHERE` trong định nghĩa và chỉ chứa mục cho các dòng thỏa điều kiện đó. Mười ngày có trạng thái `paid` cho `10 × 200 = 2.000` mục. Khôi phục index ghép đầy đủ ban đầu rồi thêm index dành cho đơn paid.

```sql
DROP INDEX idx_test_month_customer;

CREATE INDEX idx_test_customer_month
ON index_orders (customer_id, ordered_at);

CREATE INDEX idx_test_paid_customer_month
ON index_orders (customer_id, ordered_at)
INCLUDE (order_id)
WHERE status = 'paid';
```

Chạy lại hai câu đọc dùng cận thời điểm đặt của khách 27. **Ngay lúc lập kế hoạch**, planner kiểm tra xem điều kiện trong câu đọc có bảo đảm điều kiện trong định nghĩa partial index hay không. Vế `status = 'paid'` trong câu đọc đơn paid bảo đảm điều đó. Câu đọc mọi trạng thái còn cần đơn `placed` như 6227, vốn không có mục trong partial index.

| Điều kiện thêm vào cùng mã khách và hai cận thời điểm | Kết quả | Index dùng trong lần đo trước `VACUUM` |
| --- | --- | --- |
| `AND status = 'paid'` | 2 đơn, 8027 và 10027 | `idx_test_paid_customer_month` |
| Không thêm | 28 đơn, gồm đơn `placed` 6227 | `idx_test_customer_month` |

### Trả mã đơn ngay từ index

Index ghép gốc thiếu giá trị `order_id`. `INCLUDE (order_id)` lưu thêm mã đơn để trả ra và giữ nguyên hai khóa tra cứu `customer_id` và `ordered_at`. Hai cột đầu ra đều có trong index cho đơn paid, còn điều kiện trạng thái đã được bảo đảm bởi các mục của index. Nhờ vậy PostgreSQL có thể chọn `Index Only Scan`.

Trước `VACUUM`, câu đọc đơn paid vẫn dùng kế hoạch bitmap trong lần đo này. Partial index đưa ra đúng hai vị trí và nút đọc bảng đến hai trang chứa chúng.

```text
Bitmap Heap Scan on index_orders (actual rows=2 loops=1)
  Heap Blocks: exact=2
  ->  Bitmap Index Scan on idx_test_paid_customer_month (actual rows=2 loops=1)
```

PostgreSQL còn phải xác nhận câu truy vấn đang chạy có nhìn thấy dòng hay không. Nó kiểm tra **visibility map**, nơi lưu trạng thái nhìn thấy cho từng trang bảng. Nếu trang được đánh dấu *all-visible*, `Index Only Scan` có thể dùng các giá trị từ index và bỏ qua việc đọc dòng bảng để xác nhận. `VACUUM` có thể đánh dấu trang khi tất cả dòng trên trang đủ điều kiện. Chạy riêng lệnh này bên ngoài khối giao dịch rồi chạy lại đúng câu `EXPLAIN` cho đơn paid.

```sql
VACUUM index_orders;
```

```text
Index Only Scan using idx_test_paid_customer_month on index_orders (actual rows=2 loops=1)
  Heap Fetches: 0
```

Kết quả vẫn là hai đơn cũ. Lần này `Heap Fetches: 0` cho biết nút đã không cần vào bảng để xác nhận dòng còn nhìn thấy. Ghi dữ liệu vào trang có thể xóa dấu *all-visible*, nên lần đọc sau có thể vẫn phải vào bảng. Khi so index cho các câu đọc thực tế, hãy kiểm tra mã đơn trả về, điều kiện tra và số lượt truy cập buffer. Tính thêm chỗ lưu và công duy trì index.

## Đọc khoảng thời gian trên Chalkline Store

Câu đọc sau chạy trong trình soạn bài học và chọn đơn tháng 3 năm 2024 theo UTC. Các lệnh tạo bảng tạm và đo kế hoạch ở trên chạy trong phiên PostgreSQL thử nghiệm riêng.

```sql runnable
SELECT order_id, ordered_at
FROM orders
WHERE ordered_at >= TIMESTAMPTZ '2024-03-01 00:00:00+00'
  AND ordered_at <  TIMESTAMPTZ '2024-04-01 00:00:00+00'
ORDER BY ordered_at, order_id;
```

Dự đoán kết quả cho đơn 3 ngày 29 tháng 2 và đơn 5 ngày 1 tháng 4. Cả hai đều ngoài khoảng. Đơn đặt ngày 31 tháng 3 thỏa cả hai cận.

| order_id | ordered_at (UTC) |
| ---: | --- |
| 4 | 2024-03-31 10:00:00+00 |

[PostgreSQL 16 — CREATE INDEX](https://www.postgresql.org/docs/16/sql-createindex.html)

[PostgreSQL 16 — EXPLAIN](https://www.postgresql.org/docs/16/sql-explain.html)

[PostgreSQL 16 — B-tree nhiều cột](https://www.postgresql.org/docs/16/indexes-multicolumn.html)

[PostgreSQL 16 — Partial index](https://www.postgresql.org/docs/16/indexes-partial.html)

[PostgreSQL 16 — Index-only scans](https://www.postgresql.org/docs/16/indexes-index-only-scans.html)
