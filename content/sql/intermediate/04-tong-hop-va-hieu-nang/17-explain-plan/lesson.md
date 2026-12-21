---
schema_version: 1
id: sql-intermediate-explain-plan
title: EXPLAIN và Execution Plan
description: 'Bài 17: Cost, actual rows, scan, join strategies và đo lường.'
order: 3
estimated_minutes: 50
time_breakdown:
  reading: 35
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- orders
- products
- customers
columns_used:
  orders:
  - order_id
  - customer_id
  - status
  products:
  - product_id
  - name
  - unit_price
  customers:
  - customer_id
  - name
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-index-sargable
status: published
---

# Bài 17. EXPLAIN — Đọc kế hoạch thực thi truy vấn

Một truy vấn đếm đơn hoàn tất chạy chậm khi bảng lớn lên. Trong bảng `orders` của Chalkline Store, mỗi dòng là một đơn. Báo cáo cần đúng một dòng chứa tổng số đơn hoàn tất. Bài Index đã cho thấy cùng một tập đơn có thể được lấy bằng hai đường đọc. Ở bài này, ta sẽ lần theo từng nút của kế hoạch để biết PostgreSQL đã chọn đường nào, xét bao nhiêu dòng và đưa bao nhiêu dòng đến phép đếm.

## Đọc cây kế hoạch từ nguồn đến kết quả

`SELECT COUNT(*) FROM orders WHERE status = 'completed'` trả về 36. Để tìm 36 đơn đó, PostgreSQL có thể đọc tuần tự bảng hoặc tra chỉ mục. Bộ lập kế hoạch (*planner*) ước tính chi phí của các phương án có thể thực hiện rồi chọn một phương án theo chi phí, có tính đến lượng kết quả truy vấn cần lấy. `EXPLAIN` hiển thị lựa chọn đó. Trên PostgreSQL 16, lệnh này mặc định chỉ lập kế hoạch (`ANALYZE OFF`), hiện chi phí (`COSTS ON`) và in cây dạng văn bản (`FORMAT TEXT`).

Ví dụ đếm dùng PostgreSQL 16.15 và dữ liệu mẫu Chalkline Store. Kết nối vào cơ sở dữ liệu đã chạy `datasets/sales_orders_v1/schema.sql` rồi `datasets/sales_orders_v1/seed.sql`. Chạy phần thiết lập dưới đây trong cùng phiên với các lệnh đo. `search_path` cho PostgreSQL biết cần tìm bảng `orders` trong schema `sales_orders_v1`. Hai lệnh sau đặt múi giờ UTC và thu thập thống kê của bảng. Những đoạn SELECT có nút chạy dùng được trong Chalkline.

```sql
SET search_path TO pg_catalog, sales_orders_v1;
SET TIME ZONE 'UTC';
ANALYZE orders;
```

```sql
EXPLAIN
SELECT COUNT(*) FROM orders WHERE status = 'completed';
```

```text
Aggregate  (cost=3.59..3.60 rows=1 width=8)
  ->  Seq Scan on orders  (cost=0.00..3.50 rows=36 width=0)
        Filter: (status = 'completed'::text)
```

![Nút Seq Scan lọc đơn theo completed rồi chuyển dòng khớp lên Aggregate. Aggregate trả một dòng chứa số đếm.](/images/lessons/sql-explain-plan-tree.svg)

Đọc từ nhánh thụt vào lên nút gốc. `Seq Scan on orders` đọc tuần tự bảng đơn. `Filter` kiểm tra trạng thái trên từng dòng quét được. Khi chạy hết, 120 đơn được xét, 84 đơn bị loại và 36 đơn đi theo mũi tên lên `Aggregate`. Ký hiệu “→ 1” trong hình chỉ một dòng đầu ra. Dòng đó chứa giá trị 36.

### Cost, rows và width

- `cost=0.00..3.50` là cặp `startup..total`. Số đầu ước tính công việc đến lúc trả dòng đầu tiên. Số sau ước tính công việc để lấy hết đầu ra. Planner dùng đơn vị tương đối cho `cost` và hiển thị thời gian đo bằng mili giây ở `actual time`. Chi phí ở `Aggregate` đã gồm công việc của nhánh quét.
- `rows=36` ở nút quét dự kiến 36 dòng **được phát ra sau bộ lọc** nếu nút chạy hết. `rows=1` ở nút tổng hợp dự kiến một dòng kết quả.
- `width` là số byte trung bình ước tính của một dòng đầu ra. `COUNT(*)` chỉ cần biết có dòng đi qua, nên nút quét ở đây ghi `width=0`. Nút tổng hợp trả số đếm kiểu `bigint` nên ghi `width=8`.

## Đo đúng câu đếm với EXPLAIN ANALYZE

`EXPLAIN (ANALYZE)` thực thi câu lệnh rồi in kế hoạch kèm số đo thay cho các dòng kết quả. Nếu đo `UPDATE` hoặc `DELETE`, thao tác ghi vẫn diễn ra. Trên PostgreSQL 16, khi bật `ANALYZE` thì thời gian từng nút và phần tổng kết mặc định được in. Bật thêm `BUFFERS` để thấy truy cập trang vì tùy chọn này mặc định tắt.

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT COUNT(*) FROM orders WHERE status = 'completed';
```

Đoạn trích từ lần đo đầu trong một phiên mới lược phần thống kê trang của bước lập kế hoạch.

```text
Aggregate  (cost=3.59..3.60 rows=1 width=8) (actual time=0.042..0.043 rows=1 loops=1)
  Buffers: shared read=2
  ->  Seq Scan on orders  (cost=0.00..3.50 rows=36 width=0) (actual time=0.018..0.038 rows=36 loops=1)
        Filter: (status = 'completed'::text)
        Rows Removed by Filter: 84
        Buffers: shared read=2
Planning Time: 0.940 ms
Execution Time: 0.180 ms
```

Tại `Seq Scan`, hãy đối chiếu `rows=36` ở ngoặc ước lượng với `rows=36` trong ngoặc `actual`. Cộng 36 dòng qua bộ lọc với 84 dòng ở `Rows Removed by Filter` để được 120 dòng đã xét. `loops=1` cho biết nút chạy một lượt. Khi có nhiều lượt, `rows` và hai số thời gian trong ngoặc `actual` là trung bình mỗi lượt. Kế hoạch văn bản làm tròn số dòng và số dòng bị loại.

`actual time=0.018..0.038` cho biết lượt quét mất 0,018 mili giây đến dòng đầu tiên và 0,038 mili giây để hoàn thành phần việc trong lượt đó. Thời gian tại `Aggregate` đã gồm thời gian chờ dữ liệu từ nút quét. Đọc `Planning Time` để biết thời gian lập kế hoạch và `Execution Time` để biết tổng thời gian của bước thực thi, gồm cả phần chuẩn bị và kết thúc thực thi. Dùng `TIMING OFF` khi muốn giữ số dòng và số lượt mà bỏ đo thời gian từng nút. `Execution Time` vẫn xuất hiện nếu giữ `SUMMARY` bật.

`Buffers: shared read=2` ở nút cha đã gồm hai lượt nạp trang được ghi ở nút con. Đọc tổng ở cha một lần. `shared hit` nghĩa là trang đã có trong bộ đệm của PostgreSQL. Với `shared read`, PostgreSQL phải nạp trang vào bộ đệm của mình, và hệ điều hành vẫn có thể phục vụ lượt đọc đó từ bộ đệm của nó.

### Khi nút cha chỉ lấy hai dòng

Yêu cầu xem hai mã đơn hoàn tất bất kỳ. Hãy dự đoán nút quét phải gửi lên bao nhiêu dòng khi `LIMIT 2` đặt ngay trên nó.

```sql
EXPLAIN (ANALYZE, TIMING OFF, SUMMARY OFF)
SELECT order_id FROM orders WHERE status = 'completed' LIMIT 2;
```

```text
Limit  (cost=0.00..0.19 rows=2 width=4) (actual rows=2 loops=1)
  ->  Seq Scan on orders  (cost=0.00..3.50 rows=36 width=4) (actual rows=2 loops=1)
        Filter: (status = 'completed'::text)
```

Nút quét vẫn ước tính 36 dòng nếu chạy hết. Trong lần chạy này, sau khi nhận dòng phù hợp thứ hai, `Limit` ngừng xin thêm dữ liệu. Nút quét vì vậy chỉ phát hai dòng. Hãy kiểm tra điều kiện dừng ở nút cha trước khi kết luận rằng ước lượng của nút con bị lệch. Một `ORDER BY` ngoài cùng thích hợp mới bảo đảm thứ tự và cho phép xác định *hai đơn nào* cần lấy. Việc sắp thứ tự có thể làm kế hoạch đổi.

## Cùng 28 đơn, nhiều đường đọc bảng

Dựng bảng tạm `index_orders` gồm 20.000 đơn như bài Index và giữ cùng một phiên PostgreSQL 16.15. Sau `ANALYZE index_orders`, đo lại truy vấn lấy đơn tháng 2/2026 theo UTC của khách 27, trước và sau khi thêm chỉ mục B-tree `idx_test_customer_month (customer_id, ordered_at)`. Mỗi kết quả có một dòng cho mỗi đơn. Hai trích đoạn giữ các nút thực thi và xuống dòng các điều kiện dài cho dễ đọc.

```sql
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT order_id, ordered_at
FROM index_orders
WHERE customer_id = 27
  AND ordered_at >= TIMESTAMPTZ '2026-02-01 00:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-03-01 00:00:00+00';
```

```text
Seq Scan on index_orders  (cost=0.00..478.00 rows=28 width=12) (actual rows=28 loops=1)
  Filter: ((ordered_at >= '2026-02-01 00:00:00+00'::timestamp with time zone)
      AND (ordered_at < '2026-03-01 00:00:00+00'::timestamp with time zone)
      AND (customer_id = 27))
  Rows Removed by Filter: 19972
  Buffers: local hit=128

Bitmap Heap Scan on index_orders  (cost=4.64..73.98 rows=28 width=12) (actual rows=28 loops=1)
  Recheck Cond: ((customer_id = 27)
      AND (ordered_at >= '2026-02-01 00:00:00+00'::timestamp with time zone)
      AND (ordered_at < '2026-03-01 00:00:00+00'::timestamp with time zone))
  Heap Blocks: exact=28
  Buffers: local hit=28 read=2
  ->  Bitmap Index Scan on idx_test_customer_month  (cost=0.00..4.64 rows=28 width=0) (actual rows=28 loops=1)
        Index Cond: ((customer_id = 27)
            AND (ordered_at >= '2026-02-01 00:00:00+00'::timestamp with time zone)
            AND (ordered_at < '2026-03-01 00:00:00+00'::timestamp with time zone))
        Buffers: local read=2
```

Trước khi có chỉ mục ghép, đọc `Seq Scan` cùng `Filter`. Nút quét xét 20.000 dòng, loại 19.972 và phát 28. Sau khi tạo chỉ mục, đọc từ nút con lên. `Bitmap Index Scan` dùng `Index Cond` để tạo bitmap ghi vị trí khớp, ở đây có 28 vị trí. `Bitmap Heap Scan` dùng bitmap để đến các trang chứa dòng bảng. Nó phát 28 dòng từ 28 trang bảng trong lần đo này, so với 128 trang của lượt quét tuần tự. `Recheck Cond` cho biết điều kiện từ chỉ mục mà nút có thể cần kiểm tra lại khi đọc bảng. Điều kiện lọc riêng trên dòng bảng hiện dưới `Filter`, như ở ví dụ đổi cách viết điều kiện ngày cuối bài. `local` chỉ bộ đệm của bảng tạm và chỉ mục của nó.

### Khi thấy Index Scan và Index Only Scan

Trên cùng bảng, tìm `order_id = 6227` qua chỉ mục khóa chính. Lần đầu chọn `status`. Lần sau chạy `VACUUM index_orders` rồi chỉ chọn `order_id`. Dưới đây là các nút quét đo bằng `EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)`.

```text
Index Scan using index_orders_pkey on index_orders (actual rows=1 loops=1)
  Index Cond: (order_id = 6227)

Index Only Scan using index_orders_pkey on index_orders (actual rows=1 loops=1)
  Index Cond: (order_id = 6227)
  Heap Fetches: 0
```

`Index Scan` tìm khóa trong chỉ mục rồi đến dòng trong bảng để đọc `status`. Với `Index Only Scan`, giá trị cần trả có sẵn trong chỉ mục. PostgreSQL dùng *visibility map* để xem trang bảng đã được đánh dấu là mọi dòng đều nhìn thấy được đối với mọi giao dịch hay chưa. Nếu dấu này chưa có, chẳng hạn sau một lần ghi, PostgreSQL phải kiểm tra dòng trong bảng. `Heap Fetches: 0` cho thấy lần đo sau `VACUUM` không cần lượt kiểm tra dòng bảng nào.

PostgreSQL 16 mặc định cho phép các đường đọc trên. Planner cân nhắc chỉ mục có dùng được với điều kiện hay không, độ chọn lọc dựa trên thống kê và chi phí ước tính. Quét tuần tự có thể tốn ít công hơn khi bảng nhỏ hoặc cần lấy phần lớn bảng. Kết quả SQL chỉ có thứ tự được bảo đảm khi có `ORDER BY` ngoài cùng thích hợp. [PostgreSQL 16 · Index-only scans](https://www.postgresql.org/docs/16/indexes-index-only-scans.html)

## InitPlan, SubPlan và loops

### Gắn trung bình toàn cửa hàng vào từng dòng sản phẩm

Quay lại bảng giá năm món từ bài Subquery. Lần này báo cáo cần giữ tất cả sản phẩm để đội mua hàng xem giá gốc cạnh mức trung bình. Ta sẽ đo xem PostgreSQL tính mức trung bình ở đâu và bao nhiêu lần. Mỗi khối SQL đặt tên cho bảng giá minh họa dưới đây bằng `WITH assortment AS (...)`. Trong ví dụ, `assortment` là một CTE chỉ đọc, không đệ quy và không gọi hàm volatile như `random()`. Khi truy vấn tham chiếu nhiều lần đến một CTE như vậy, PostgreSQL 16 mặc định tạo một tập kết quả dùng chung. Các nút `CTE Scan` đọc lại tập đó.

| product_id | category_id | unit_price |
| ---: | ---: | ---: |
| 101 | 10 | 20 |
| 102 | 10 | 40 |
| 103 | 10 | 60 |
| 201 | 20 | 15 |
| 202 | 20 | 25 |

`SELECT AVG(unit_price) FROM assortment` cộng năm giá được 160 rồi chia cho 5, trả về 32. Đặt câu đó trong ngoặc ở danh sách `SELECT` để mỗi dòng kết quả có thêm một ô `store_avg`.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT p.product_id, p.unit_price,
       (SELECT AVG(unit_price) FROM assortment) AS store_avg
FROM assortment AS p
ORDER BY p.product_id;
```

| product_id | unit_price | store_avg |
| ---: | ---: | ---: |
| 101 | 20 | 32 |
| 102 | 40 | 32 |
| 103 | 60 | 32 |
| 201 | 15 | 32 |
| 202 | 25 | 32 |

Khi chuyển từ dòng 101 sang 102, giá sản phẩm trong cột thứ hai thay đổi. Câu con vẫn đọc cùng năm giá, vì nó không tham chiếu cột của `p`. Ta gọi nó là *truy vấn con độc lập*. PostgreSQL có thể tính 32 một lần và dùng lại số đó ở mọi ô `store_avg`. Năm ô giống nhau trong kết quả chưa cho biết máy đã làm như vậy hay chưa. Để biết, hãy đo.

### InitPlan — tìm chỗ tính 32 một lần

Chạy câu dưới trong PostgreSQL. `ANALYZE` thực hiện truy vấn, `BUFFERS` yêu cầu thông tin về trang dữ liệu. Ta tạm ẩn ước lượng chi phí, thời gian từng nút và phần tổng kết để tập trung vào số dòng và số lượt.

```sql
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT p.product_id, p.unit_price,
       (SELECT AVG(unit_price) FROM assortment) AS store_avg
FROM assortment AS p
ORDER BY p.product_id;
```

Đoạn trích từ PostgreSQL 16.15 lược nút `Values Scan` tạo tập năm dòng một lần và nút sắp xếp đầu ra theo mã sản phẩm.

```text
  InitPlan 2 (returns $1)
    ->  Aggregate (actual rows=1 loops=1)
          ->  CTE Scan on assortment (actual rows=5 loops=1)
  ->  CTE Scan on assortment p (actual rows=5 loops=1)
```

Đọc nhánh thụt dòng dưới `InitPlan` từ dưới lên. `CTE Scan on assortment` cung cấp năm giá cho `Aggregate`. Nút `Aggregate` thực hiện `AVG` và trả một dòng. `loops=1` ở nút này cho biết phép tính chạy một lần. Ở kế hoạch này, PostgreSQL tính giá trị khi cần và dùng tham số nội bộ `$1` để truyền kết quả, như dòng `returns $1` chỉ ra. Trong báo cáo này, giá trị đó là 32. Nhánh `CTE Scan on assortment p` cung cấp năm dòng ngoài, mỗi dòng dùng cùng giá trị đã có.

### SubPlan — xác định giá trị thay đổi theo dòng ngoài

Đội mua hàng đổi yêu cầu. Thay vì so mọi món với 32, họ muốn hiện mức trung bình trong **danh mục của từng món**. Khi dòng ngoài là 103, mã `p.category_id` bằng 10. Điều kiện trong câu con lúc này chọn ba món 101, 102, 103. Phép tính là `(20 + 40 + 60) / 3 = 40`. Sang 202, mã đưa vào là 20, nên hai giá tham gia cho ra `(15 + 25) / 2 = 20`.

Dưới đây là năm lượt để đối chiếu với kế hoạch. Bảng liệt kê theo mã cho dễ đọc. Thứ tự trình bày của câu SQL đến từ `ORDER BY` cuối câu.

| Sản phẩm ngoài | Giá trị của p.category_id | Dòng qua điều kiện trong | Kết quả AVG |
| ---: | ---: | --- | ---: |
| 101 | 10 | 101, 102, 103 | 40 |
| 102 | 10 | 101, 102, 103 | 40 |
| 103 | 10 | 101, 102, 103 | 40 |
| 201 | 20 | 201, 202 | 20 |
| 202 | 20 | 201, 202 | 20 |

Giữ nguyên cách đưa một giá trị từ câu con vào danh sách `SELECT`. Thêm `WHERE s.category_id = p.category_id` vào câu con để nó nhận mã từ dòng ngoài. Ta có một *correlated subquery*, tức truy vấn con tham chiếu dữ liệu của truy vấn bao quanh.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT p.product_id, p.category_id, p.unit_price,
       (SELECT AVG(s.unit_price)
        FROM assortment AS s
        WHERE s.category_id = p.category_id) AS category_avg
FROM assortment AS p
ORDER BY p.product_id;
```

| product_id | category_id | unit_price | category_avg |
| ---: | ---: | ---: | ---: |
| 101 | 10 | 20 | 40 |
| 102 | 10 | 40 | 40 |
| 103 | 10 | 60 | 40 |
| 201 | 20 | 15 | 20 |
| 202 | 20 | 25 | 20 |

Bọc đúng câu đó bằng cùng lệnh đo như lần trước.

```sql
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT p.product_id, p.category_id, p.unit_price,
       (SELECT AVG(s.unit_price)
        FROM assortment AS s
        WHERE s.category_id = p.category_id) AS category_avg
FROM assortment AS p
ORDER BY p.product_id;
```

Trong đoạn trích này, nhánh tính trung bình nằm bên dưới `CTE Scan on assortment p`, với nhãn `SubPlan 2`.

```text
  ->  CTE Scan on assortment p (actual rows=5 loops=1)
        SubPlan 2
          ->  Aggregate (actual rows=1 loops=5)
                ->  CTE Scan on assortment s (actual rows=3 loops=5)
                      Filter: (category_id = p.category_id)
                      Rows Removed by Filter: 2
```

Đọc `Filter` trước. Nó so một mã trong `assortment s` với mã nhận từ dòng `p`. Đó là chỗ nhận 10 hoặc 20 trong bảng năm lượt. `Aggregate (actual rows=1 loops=5)` cho biết có năm lượt của nút và mỗi lượt trả trung bình một dòng. Ở đây mỗi lượt thực sự tạo một giá trị `AVG`, tổng cộng năm giá trị.

Dòng bên dưới là đầu vào của phép tính. `CTE Scan on assortment s (actual rows=3 loops=5)` hiển thị số dòng trả ra **trung bình mỗi lượt**, làm tròn khi in kế hoạch văn bản. Ba lượt danh mục 10 cho ba dòng mỗi lượt, hai lượt danh mục 20 cho hai dòng mỗi lượt. Tổng là 13 dòng đi qua điều kiện trong năm lượt, hay trung bình 2,6 dòng. Do đó lấy số 3 đã làm tròn nhân với 5 sẽ ra 15 và đếm sai.

Ở kế hoạch này, mỗi lượt quét lại cả danh sách năm món rồi mới lọc. Trong 25 lần xét giá, 13 qua điều kiện và 12 bị loại. `Rows Removed by Filter: 2` cũng là trung bình mỗi lượt đã làm tròn. Lấy 12 chia 5 được 2,4. Các lượt 101, 102 và 103 dùng cùng ba giá để tính 40. Hai lượt 201 và 202 lại dùng cùng hai giá để tính 20.

### GROUP BY và JOIN — tính ngưỡng ở cấp danh mục

Chỉ có hai danh mục. Hãy xây một bảng có **một dòng mỗi danh mục** trước. `GROUP BY category_id` xếp năm món vào hai nhóm. `AVG` lấy ba giá ở nhóm 10 và hai giá ở nhóm 20.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT category_id, AVG(unit_price) AS category_avg
FROM assortment
GROUP BY category_id
ORDER BY category_id;
```

| category_id | category_avg |
| ---: | ---: |
| 10 | 40 |
| 20 | 20 |

Kết quả vừa tính chưa có mã sản phẩm. Đặt tên cho nó là `category_prices`, rồi ghép từng món với dòng ngưỡng mang cùng mã danh mục. Dùng `LEFT JOIN` để vẫn giữ một món nếu không có khóa khớp. Mỗi khóa có tối đa một dòng trong `category_prices` nhờ phép gom nhóm. Do đó phép nối giữ đúng một dòng cho mỗi sản phẩm.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
), category_prices AS (
    SELECT category_id, AVG(unit_price) AS category_avg
    FROM assortment
    GROUP BY category_id
)
SELECT p.product_id, p.category_id, p.unit_price, g.category_avg
FROM assortment AS p
LEFT JOIN category_prices AS g ON g.category_id = p.category_id
ORDER BY p.product_id;
```

Đọc mã 103 ở kết quả. Nó nhận 40 từ dòng danh mục 10. Sang mã 202, khóa nối đưa nó đến dòng danh mục 20, lấy 20. Cả năm dòng khớp bảng kết quả vừa kiểm tra ở cách dùng truy vấn con. Thêm `EXPLAIN` trước toàn bộ truy vấn để xem PostgreSQL thực hiện phần gom nhóm và ghép như thế nào.

```sql
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
), category_prices AS (
    SELECT category_id, AVG(unit_price) AS category_avg
    FROM assortment
    GROUP BY category_id
)
SELECT p.product_id, p.category_id, p.unit_price, g.category_avg
FROM assortment AS p
LEFT JOIN category_prices AS g ON g.category_id = p.category_id
ORDER BY p.product_id;
```

Đoạn trích bắt đầu tại nút nối, dưới nút sắp xếp kết quả.

```text
  ->  Hash Left Join (actual rows=5 loops=1)
        Hash Cond: (p.category_id = g.category_id)
        ->  CTE Scan on assortment p (actual rows=5 loops=1)
        ->  Hash (actual rows=2 loops=1)
              Buckets: 1024  Batches: 1  Memory Usage: 9kB
              ->  Subquery Scan on g (actual rows=2 loops=1)
                    ->  HashAggregate (actual rows=2 loops=1)
                          Group Key: assortment.category_id
                          Batches: 1  Memory Usage: 24kB
                          ->  CTE Scan on assortment (actual rows=5 loops=1)
```

`HashAggregate` nhận năm giá ở một lượt và tạo hai dòng. `Hash` tạo bảng băm từ hai dòng ngưỡng, dùng mã danh mục làm khóa tra. Sau khi bảng băm sẵn sàng, `Hash Left Join` lấy từng dòng từ nhánh sản phẩm để dò khóa. Sản phẩm 103 đưa khóa 10 vào `Hash Cond`, tìm thấy ngưỡng 40 và phát một dòng có giá 60 cạnh giá trung bình 40. Nút nối phát tổng cộng năm dòng. Nút sắp xếp phía trên nó chuẩn bị thứ tự báo cáo.

| Công việc trong lần đo | Truy vấn con theo danh mục | GROUP BY rồi LEFT JOIN |
| --- | --- | --- |
| Đọc danh sách giá để tính ngưỡng | 5 lượt quét, mỗi lượt xét 5 dòng | 1 lượt đọc cả 5 dòng |
| Giá trị AVG được tính | 5, tính lại khi gặp cùng mã | 2, mỗi danh mục một giá trị |
| Dòng sản phẩm trả về | 5 | 5 |

### Kiểm tra một sản phẩm thiếu mã danh mục

Thêm `(401, NULL, 70)` vào `VALUES` của cả hai truy vấn theo danh mục. Hãy dự đoán dòng 401 trước khi chạy lại. `GROUP BY` tạo thêm một nhóm có `category_id = NULL` và giá trung bình 70. Khi xử lý sản phẩm 401, cả hai cách đều so khóa bằng dấu `=`. So sánh với `NULL` cho kết quả không xác định, kể cả khi hai vế đều là `NULL`.

| Phương án | Điều gì xảy ra với sản phẩm 401? | Dòng đầu ra thêm |
| --- | --- | --- |
| Truy vấn con tính `AVG` | Bộ lọc giữ 0 giá. `AVG` trên tập rỗng trả `NULL`. | `(401, NULL, 70, NULL)` |
| `GROUP BY` rồi `LEFT JOIN` | Nhóm `NULL` có ngưỡng 70, nhưng phép nối bằng `=` không khớp. `LEFT JOIN` giữ 401 và điền `NULL` cho cột ngưỡng. | `(401, NULL, 70, NULL)` |
| `GROUP BY` rồi `INNER JOIN` | 401 cần một dòng ngưỡng khớp để xuất hiện. | Không có |

## Lần theo Nested Loop và Merge Join

`INNER JOIN`, `LEFT JOIN` và `FULL JOIN` quy định những dòng nào phải giữ. Nested Loop, Hash và Merge là các thuật toán dùng để tìm dòng khớp. PostgreSQL 16 mặc định cho phép cả ba và chọn theo điều kiện nối, dữ liệu và chi phí.

Dùng lại năm sản phẩm. Lần này báo cáo liệt kê sản phẩm cho ba danh mục 10, 20 và 30, kể cả danh mục trống. Dự đoán số dòng khi một danh mục có nhiều sản phẩm khớp.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
), categories(category_id) AS (
    VALUES (10), (20), (30)
)
SELECT c.category_id, p.product_id
FROM categories AS c
LEFT JOIN assortment AS p ON p.category_id = c.category_id
ORDER BY c.category_id, p.product_id;
```

| category_id | product_id |
| ---: | ---: |
| 10 | 101 |
| 10 | 102 |
| 10 | 103 |
| 20 | 201 |
| 20 | 202 |
| 30 | NULL |

Để quan sát hai thuật toán trên cùng truy vấn, ta đo bằng `EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)` trong một giao dịch thử nghiệm. Sau `BEGIN`, đặt `SET LOCAL enable_hashjoin = off` để xem kế hoạch Merge. Sau đó đặt thêm `SET LOCAL enable_mergejoin = off` và đo lại để xem Nested Loop. `ROLLBACK` kết thúc giao dịch và bỏ hai thiết lập cục bộ. Hai đoạn trích từ PostgreSQL 16.15 dưới đây bắt đầu tại nút nối, lược bước sắp xếp cuối và chi tiết bộ nhớ. Trong cả hai cây, `"*VALUES*"` là nguồn ba danh mục, còn `"*VALUES*_1"` là nguồn năm sản phẩm.

```text
  ->  Nested Loop Left Join (actual rows=6 loops=1)
        Join Filter: ("*VALUES*_1".column2 = "*VALUES*".column1)
        Rows Removed by Join Filter: 10
        ->  Values Scan on "*VALUES*" (actual rows=3 loops=1)
        ->  Materialize (actual rows=5 loops=3)
              ->  Values Scan on "*VALUES*_1" (actual rows=5 loops=1)
```

Với **Nested Loop**, nhánh ngoài đưa ba mã danh mục vào, một mã mỗi lượt dò. Nhánh trong cấp năm sản phẩm mỗi lượt. `Materialize` giữ tập sản phẩm để đọc lại ba lượt, còn nút tạo tập năm dòng bên dưới chạy một lượt. Với 10, ba trong năm cặp đạt `Join Filter`. Với 20, hai cặp đạt. Với 30, cả năm cặp bị loại. Như vậy 10 trong 15 cặp bị loại, đúng với kế hoạch. Có năm cặp khớp và một dòng được `LEFT JOIN` giữ cho danh mục 30, tổng cộng sáu dòng.

```text
  ->  Merge Left Join (actual rows=6 loops=1)
        Merge Cond: ("*VALUES*".column1 = "*VALUES*_1".column2)
        ->  Sort (actual rows=3 loops=1)
              Sort Key: "*VALUES*".column1
              ->  Values Scan on "*VALUES*" (actual rows=3 loops=1)
        ->  Sort (actual rows=5 loops=1)
              Sort Key: "*VALUES*_1".column2
              ->  Values Scan on "*VALUES*_1" (actual rows=5 loops=1)
```

Với **Merge Join**, hai nút `Sort` chuẩn bị đầu vào theo khóa nối. Bên danh mục có khóa 10, 20, 30. Bên sản phẩm có khóa 10, 10, 10, 20, 20. Khi hai khóa khác nhau, nút có thể tiến ở phía có khóa nhỏ hơn vì phía còn lại đã đến một khóa lớn hơn. Khi hai bên gặp 10, nút ghép danh mục 10 với cả ba sản phẩm có khóa đó rồi tiến tới 20. Sau khi ghép hai sản phẩm có khóa 20, danh sách sản phẩm đã hết. Danh mục 30 vẫn đi ra với `product_id = NULL`. Trên dữ liệu bảng, một lượt đọc theo chỉ mục phù hợp cũng có thể cung cấp thứ tự mà Merge cần.

## Sort, Aggregate và WindowAgg

Câu `COUNT(*)` ở đầu bài dùng một nút `Aggregate` trên cả tập. Ngay cả khi bộ lọc không giữ dòng nào, chẳng hạn khi thêm `AND order_id = -1`, câu đếm vẫn trả một dòng, lúc đó chứa 0.

Với `GROUP BY category_id`, PostgreSQL xử lý mỗi danh mục thành một dòng. Lần đo ở phần ghép ngưỡng dùng `HashAggregate` để tra nhóm theo khóa. Đo riêng câu gom nhóm có `ORDER BY category_id` ở trên với `EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)` cho đoạn trích sau.

```text
GroupAggregate (actual rows=2 loops=1)
  Group Key: "*VALUES*".column2
  ->  Sort (actual rows=5 loops=1)
        Sort Key: "*VALUES*".column2
        ->  Values Scan on "*VALUES*" (actual rows=5 loops=1)
```

`Sort Key` là khóa mà nút `Sort` dùng để xếp đầu ra. Ở đây `column2` là `category_id`. Sau khi xếp, năm dòng vào `GroupAggregate` với các dòng cùng danh mục nằm liền nhau. Khi khóa đổi từ 10 sang 20, nút có đủ ba giá để phát `(10, 40)`. Cuối đầu vào, nó phát `(20, 20)`. Planner có thể chọn gom bằng bảng băm, dùng đầu vào vốn đã có thứ tự phù hợp hoặc chèn một nút `Sort` như lần đo này.

Giờ hãy giữ từng dòng sản phẩm và tính trung bình bằng hàm cửa sổ. `PARTITION BY category_id` đưa các sản phẩm cùng danh mục vào một tập. Khi bỏ `ORDER BY` trong `OVER`, khung mặc định là cả tập đó. Vì vậy 103 nhận 40 từ ba giá 20, 40, 60. Hãy dự đoán giá trị của 201 trước khi xem bảng.

```sql runnable
WITH assortment(product_id, category_id, unit_price) AS (
    VALUES (101, 10, 20), (102, 10, 40), (103, 10, 60),
           (201, 20, 15), (202, 20, 25)
)
SELECT product_id, category_id, unit_price,
       AVG(unit_price) OVER (PARTITION BY category_id) AS category_avg
FROM assortment
ORDER BY product_id;
```

| product_id | category_id | unit_price | category_avg |
| ---: | ---: | ---: | ---: |
| 101 | 10 | 20 | 40 |
| 102 | 10 | 40 | 40 |
| 103 | 10 | 60 | 40 |
| 201 | 20 | 15 | 20 |
| 202 | 20 | 25 | 20 |

Thêm cùng tùy chọn đo trước toàn bộ truy vấn cửa sổ. Hai đoạn trích của mục này lấy từ PostgreSQL 16.15 với dữ liệu `VALUES`, lược các dòng về bộ nhớ sắp xếp.

```text
Sort (actual rows=5 loops=1)
  Sort Key: "*VALUES*".column1
  ->  WindowAgg (actual rows=5 loops=1)
        ->  Sort (actual rows=5 loops=1)
              Sort Key: "*VALUES*".column2
              ->  Values Scan on "*VALUES*" (actual rows=5 loops=1)
```

Nút `Sort` phía dưới xếp theo `column2` (`category_id`) để `WindowAgg` nhận các dòng cùng phân vùng liền nhau. Nếu khai báo thêm thứ tự trong cửa sổ, đầu vào còn cần theo các khóa thứ tự đó sau khóa phân vùng. Ở đây `WindowAgg` nhận năm dòng và phát năm dòng kèm giá trị trung bình. Nút `Sort` phía trên xếp theo `column1` (`product_id`) cho `ORDER BY` cuối câu.

## Chẩn đoán độ lệch rồi đo lại

Trở lại đơn tháng 2/2026 của khách 27. Dùng bảng tạm với thống kê và chỉ mục ghép `idx_test_customer_month` như lúc đo cặp truy vấn quét bảng. Đo ngay sau khi thêm chỉ mục này trong bài Index, trước khi thử các chỉ mục khác. Lần này so **ngày UTC đã chuyển đổi** với hai cận tháng.

```sql
EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT order_id, ordered_at
FROM index_orders
WHERE customer_id = 27
  AND (ordered_at AT TIME ZONE 'UTC')::date >= DATE '2026-02-01'
  AND (ordered_at AT TIME ZONE 'UTC')::date < DATE '2026-03-01';
```

```text
Bitmap Heap Scan on index_orders  (cost=5.04..133.79 rows=1 width=12) (actual rows=28 loops=1)
  Recheck Cond: (customer_id = 27)
  Filter: ((((ordered_at AT TIME ZONE 'UTC'::text))::date >= '2026-02-01'::date)
      AND (((ordered_at AT TIME ZONE 'UTC'::text))::date < '2026-03-01'::date))
  Rows Removed by Filter: 72
  ->  Bitmap Index Scan on idx_test_customer_month  (cost=0.00..5.04 rows=100 width=0) (actual rows=100 loops=1)
        Index Cond: (customer_id = 27)
```

Đoạn trích lược phần tổng kết và số liệu về trang. Đọc từ dưới lên. Nút bitmap của chỉ mục ước lượng 100 và tìm đúng 100 vị trí cho khách 27. Chênh lệch xuất hiện ở nút đọc bảng. Nó ước lượng **phát 1 dòng sau lọc**, xét 100 ứng viên và loại 72, nên thực tế phát 28. Lần này nút đọc chạy hết. Cả hai cận ngày xuất hiện ở `Filter`.

Đưa hai cận UTC về thẳng cột `ordered_at` như câu truy vấn trước. Kế hoạch bitmap ở trên cho thấy cả hai cận chuyển vào `Index Cond` cùng mã khách. Số vị trí mà chỉ mục đưa lên giảm từ 100 còn 28, và hai câu trả cùng 28 mã đơn. Ví dụ `LIMIT` ở đầu bài cho một cách giải thích khác cho độ lệch. Khi nút cha dừng sớm, nút con chỉ phát số dòng được yêu cầu.

Khi áp dụng cách đọc này cho truy vấn khác, hãy làm theo thứ tự sau.

1. Kiểm tra giá trị và **cấp độ của dòng** (*grain*). Ví dụ báo cáo này cần một dòng mỗi đơn. Khi đổi truy vấn, đối chiếu các mã đơn, cả số lần mỗi mã xuất hiện.
2. Tìm nút đầu tiên có ước lượng đầu ra lệch so với số đo. Kiểm tra việc dừng sớm, điều kiện chọn lọc và số bản ghi khớp mỗi khóa nối. `ANALYZE orders` thu thập thống kê để planner dùng. `EXPLAIN (ANALYZE)` đo một lần thực thi.
3. Đo lại trên cùng phiên bản PostgreSQL, dữ liệu, tham số, thống kê và thiết lập đo. Ghi lại thay đổi chủ ý và so sánh các lượt có trạng thái bộ đệm tương đương nếu dùng thời gian. Ví dụ `VALUES` cho thấy số lượt quét và số lần tính AVG trong hai kế hoạch đã đo. Để so thời gian cho báo cáo thật, hãy dùng dữ liệu và phạm vi mà báo cáo đó cần.

Tài liệu PostgreSQL 16 mô tả thêm các trường xuất hiện trong cây kế hoạch. [EXPLAIN](https://www.postgresql.org/docs/16/sql-explain.html) · [Đọc kế hoạch](https://www.postgresql.org/docs/16/using-explain.html)
