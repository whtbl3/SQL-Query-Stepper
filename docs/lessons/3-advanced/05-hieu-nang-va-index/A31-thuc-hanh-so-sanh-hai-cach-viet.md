# Thực hành: So sánh hai cách viết bằng EXPLAIN ANALYZE

Website của cửa hàng ghi lại mỗi lần một khách mở trang của một sản phẩm. Sau một năm, bảng nhật ký `luot_xem` có 730 000 dòng, đủ lớn để những khác biệt mà trên bảng 20 dòng không thể thấy bắt đầu lộ ra. Trong bài này, bạn sẽ viết mỗi câu hỏi theo hai cách, rồi dùng `EXPLAIN ANALYZE` để so sánh công sức mà hệ quản trị phải bỏ ra.

Thước đo được dùng là **số dòng** đi qua từng thao tác, và số **khối dữ liệu** phải đọc (`Row Groups Scanned`), chứ không phải thời gian. Khi tự chạy, bạn sẽ thấy cả thời gian, nhưng thời gian dao động sau mỗi lần chạy, tùy máy và tùy lúc; số dòng thì không. Một cách viết bắt hệ quản trị xử lý ít dòng hơn gần như chắc chắn sẽ nhanh hơn khi dữ liệu lớn dần.

## Chuẩn bị dữ liệu

Câu lệnh dưới đây sinh ra dữ liệu bằng hàm `range`, một hàm riêng của môi trường học tạo ra các số từ 0 tới 729 999. Mỗi số trở thành một lượt xem: sản phẩm thay đổi theo từng lượt, khách hàng đổi sau mỗi 20 lượt, mỗi ngày có 2000 lượt xem trong suốt năm 2025, và thời gian xem trang là một số từ 5 tới 304 giây. Bạn không cần nhớ cách viết này; các hệ khác có công cụ riêng để sinh dữ liệu thử, chẳng hạn PostgreSQL có hàm `generate_series`.

```sql
CREATE TABLE luot_xem AS
SELECT CAST(i AS INTEGER) AS ma_luot,
       CAST(i % 20 + 1 AS INTEGER) AS product_id,
       CAST(FLOOR(i / 20) AS INTEGER) % 15 + 1 AS customer_id,
       CAST(DATE '2025-01-01' + CAST(FLOOR(i / 2000) AS INTEGER) AS DATE) AS ngay,
       CAST((i * 37) % 300 + 5 AS INTEGER) AS so_giay
FROM range(0, 730000) t(i);
```

```sql
SELECT COUNT(*) AS so_luot,
       COUNT(DISTINCT product_id) AS so_san_pham,
       COUNT(DISTINCT customer_id) AS so_khach,
       MIN(ngay) AS ngay_dau,
       MAX(ngay) AS ngay_cuoi
FROM luot_xem;
```

**Kết quả:**

| so_luot | so_san_pham | so_khach | ngay_dau | ngay_cuoi |
|---|---|---|---|---|
| 730000 | 20 | 15 | 2025-01-01 | 2025-12-31 |

## Bài 1. Gộp trước hay nối trước?

Bộ phận marketing cần biết mỗi sản phẩm được xem bao nhiêu lần, kèm tên sản phẩm. Viết hai câu truy vấn: cách A nối `luot_xem` với `products` rồi mới gộp nhóm; cách B gộp `luot_xem` theo `product_id` trong một truy vấn con, rồi mới nối với `products`. So sánh số dòng đi qua phép nối trong hai kế hoạch.

Gợi ý: tìm hộp `Hash Join` và đọc số dòng của nó.

**Lời giải**

```sql
EXPLAIN ANALYZE
SELECT p.product_name, COUNT(*) AS so_luot
FROM luot_xem l
JOIN products p ON p.product_id = l.product_id
GROUP BY p.product_name;
```

**Kế hoạch thực thi**

```text
╭─ Hash Group By ─────────────────────╮
│ Groups: #0                          │
│ Aggregates: count_star()            │
│ 20 rows                             │
╰──────────────────┒┎─────────────────╯
╭─ Projection ─────┚┖─────────────────╮
│ Projections: product_name           │
│ 730,000 rows                        │
╰──────────────────┒┎─────────────────╯
╭─ Hash Join ──────┚┖─────────────────╮
│ Join Type: INNER                    │
│ Conditions: product_id = product_id │
│ 730,000 rows                        │
╰──────────────────┰┰─────────────────╯
                   ┃┠───────────────────────────────────╮
╭─ Table Scan ─────┚┖─────────────────╮  ╭─ Table Scan ─┴──────────────╮
│ Table: memory.main.luot_xem         │  │ Table: memory.main.products │
│ Type: Sequential Scan               │  │ Type: Sequential Scan       │
│ Projections: product_id             │  │ Projections: product_id,    │
│ Row Groups Scanned: 6 / 6           │  │              product_name   │
│ 730,000 rows                        │  │ Row Groups Scanned: 1 / 1   │
╰─────────────────────────────────────╯  │ 20 rows                     │
                                         ╰─────────────────────────────╯
```

```sql
EXPLAIN ANALYZE
SELECT p.product_name, x.so_luot
FROM (
    SELECT product_id, COUNT(*) AS so_luot
    FROM luot_xem
    GROUP BY product_id
) x
JOIN products p ON p.product_id = x.product_id;
```

**Kế hoạch thực thi**

```text
╭─ Hash Join ─────────────────────────╮
│ Join Type: INNER                    │
│ Conditions: product_id = product_id │
│ 20 rows                             │
╰──────────────────┬──────────────────╯
                   ├────────────────────────────────────╮
╭─ Table Scan ─────┴──────────────────╮  ╭─ Perfect Hash Group By ─────╮
│ Table: memory.main.products         │  │ Groups: #0                  │
│ Type: Sequential Scan               │  │ Aggregates: count_star()    │
│ Projections: product_id,            │  │ 20 rows                     │
│              product_name           │  ╰──────────────┒┎─────────────╯
│ Row Groups Scanned: 1 / 1           │  ╭─ Projection ─┚┖─────────────╮
│ 20 rows                             │  │ Projections: product_id     │
╰─────────────────────────────────────╯  │ 730,000 rows                │
                                         ╰──────────────┒┎─────────────╯
                                         ╭─ Table Scan ─┚┖─────────────╮
                                         │ Table: memory.main.luot_xem │
                                         │ Type: Sequential Scan       │
                                         │ Projections: product_id     │
                                         │ Row Groups Scanned: 6 / 6   │
                                         │ 730,000 rows                │
                                         ╰─────────────────────────────╯
```

Cả hai cách đều phải đọc đủ 730 000 lượt xem; điều đó là không tránh khỏi. Khác biệt nằm ở phép nối. Với cách A, cả 730 000 dòng đi qua `Hash Join`, mỗi dòng được tra tên sản phẩm, rồi mới bị gộp lại. Với cách B, 730 000 dòng được gộp ngay thành 20 dòng, và phép nối chỉ còn phải xử lý 20 dòng. Kết quả của hai cách như nhau, vì mỗi lượt xem khớp với đúng một sản phẩm; nhưng cách B làm ít việc hơn hẳn, và khoảng cách đó tăng theo kích thước của bảng.

## Bài 2. EXISTS hay JOIN rồi DISTINCT?

Hãy liệt kê những khách hàng đã từng xem trang tai nghe Bluetooth Q2 (sản phẩm 8), theo hai cách: cách A nối `customers` với `luot_xem` rồi dùng `DISTINCT` để bỏ trùng; cách B dùng `EXISTS`. So sánh số dòng đi ra khỏi phép nối.

Gợi ý: với `EXISTS`, hãy để ý kiểu nối (`Join Type`) trong kế hoạch.

**Lời giải**

```sql
EXPLAIN ANALYZE
SELECT DISTINCT c.customer_id, c.full_name
FROM customers c
JOIN luot_xem l ON l.customer_id = c.customer_id
WHERE l.product_id = 8;
```

**Kế hoạch thực thi**

```text
╭─ Hash Group By ───────────────────────╮
│ Groups: #0, #1                        │
│ 15 rows                               │
╰───────────────────┒┎──────────────────╯
╭─ Projection ──────┚┖──────────────────╮
│ Projections: customer_id, full_name   │
│ 36,500 rows                           │
╰───────────────────┒┎──────────────────╯
╭─ Projection ──────┚┖──────────────────╮
│ Projections: customer_id, full_name   │
│ 36,500 rows                           │
╰───────────────────┒┎──────────────────╯
╭─ Hash Join ───────┚┖──────────────────╮
│ Join Type: INNER                      │
│ Conditions: customer_id = customer_id │
│ 36,500 rows                           │
╰───────────────────┰┰──────────────────╯
                    ┃┠─────────────────────────────────────╮
╭─ Table Scan ──────┚┖──────────────────╮  ╭─ Table Scan ──┴──────────────╮
│ Table: memory.main.luot_xem           │  │ Table: memory.main.customers │
│ Type: Sequential Scan                 │  │ Type: Sequential Scan        │
│ Projections: customer_id              │  │ Projections: customer_id,    │
│ Filters: product_id = 8               │  │              full_name       │
│ Row Groups Scanned: 6 / 6             │  │ Row Groups Scanned: 1 / 1    │
│ 36,500 rows                           │  │ 15 rows                      │
╰───────────────────────────────────────╯  ╰──────────────────────────────╯
```

```sql
EXPLAIN ANALYZE
SELECT c.customer_id, c.full_name
FROM customers c
WHERE EXISTS (SELECT 1
              FROM luot_xem l
              WHERE l.customer_id = c.customer_id
                AND l.product_id = 8);
```

**Kế hoạch thực thi**

```text
╭─ Hash Join ───────────────────────────╮
│ Join Type: RIGHT_SEMI                 │
│ Conditions: customer_id = customer_id │
│ 15 rows                               │
╰───────────────────┰┰──────────────────╯
                    ┃┠─────────────────────────────────────╮
╭─ Table Scan ──────┚┖──────────────────╮  ╭─ Table Scan ──┴──────────────╮
│ Table: memory.main.luot_xem           │  │ Table: memory.main.customers │
│ Type: Sequential Scan                 │  │ Type: Sequential Scan        │
│ Projections: customer_id              │  │ Projections: customer_id,    │
│ Filters: product_id = 8               │  │              full_name       │
│ Row Groups Scanned: 6 / 6             │  │ Row Groups Scanned: 1 / 1    │
│ 36,500 rows                           │  │ 15 rows                      │
╰───────────────────────────────────────╯  ╰──────────────────────────────╯
```

Tai nghe Bluetooth Q2 có 36 500 lượt xem, rải đều cho cả 15 khách. Với cách A, phép nối tạo ra một dòng cho **mỗi lượt xem**, tức 36 500 dòng, rồi `DISTINCT` phải gộp chúng lại thành 15. Với cách B, kiểu nối là `SEMI`: mỗi khách chỉ cần một lượt xem khớp là đủ, và phép nối đưa ra thẳng 15 dòng. Câu hỏi "có hay không" được trả lời bằng `EXISTS` thì hệ quản trị không phải đếm, cũng không phải bỏ trùng.

## Bài 3. Lọc theo tháng: chuỗi hay khoảng ngày?

Đếm số lượt xem trong tháng 3 năm 2025 theo hai cách: cách A chuyển cột `ngay` thành chuỗi rồi so với mẫu `'2025-03-%'`; cách B dùng một khoảng ngày trên cột gốc. So sánh số khối dữ liệu phải đọc.

Gợi ý: dữ liệu được ghi theo thứ tự thời gian, nên mỗi khối chứa các ngày liền nhau; hệ quản trị biết ngày nhỏ nhất và lớn nhất của từng khối.

**Lời giải**

```sql
EXPLAIN ANALYZE
SELECT COUNT(*) AS luot_thang_3
FROM luot_xem
WHERE CAST(ngay AS VARCHAR) LIKE '2025-03-%';
```

**Kế hoạch thực thi**

```text
╭─ Ungrouped Aggregate ─────────────────────╮
│ Aggregates: count_star()                  │
│ 1 row                                     │
╰─────────────────────┒┎────────────────────╯
╭─ Table Scan ────────┚┖────────────────────╮
│ Table: memory.main.luot_xem               │
│ Type: Sequential Scan                     │
│ Filters:                                  │
│ prefix(CAST(ngay AS VARCHAR), '2025-03-') │
│ Row Groups Scanned: 6 / 6                 │
│ 62,000 rows                               │
╰───────────────────────────────────────────╯
```

```sql
EXPLAIN ANALYZE
SELECT COUNT(*) AS luot_thang_3
FROM luot_xem
WHERE ngay >= DATE '2025-03-01' AND ngay < DATE '2025-04-01';
```

**Kế hoạch thực thi**

```text
╭─ Ungrouped Aggregate ────────────────────────────────────────╮
│ Aggregates: count_star()                                     │
│ 1 row                                                        │
╰───────────────────────────────┒┎─────────────────────────────╯
╭─ Table Scan ──────────────────┚┖─────────────────────────────╮
│ Table: memory.main.luot_xem                                  │
│ Type: Sequential Scan                                        │
│ Filters:                                                     │
│ (ngay >= '2025-03-01'::DATE) AND (ngay < '2025-04-01'::DATE) │
│ Row Groups Scanned: 2 / 6                                    │
│ 62,000 rows                                                  │
╰──────────────────────────────────────────────────────────────╯
```

Cả hai cách đều tìm được 62 000 lượt xem, nhưng cách A phải đọc cả 6 khối dữ liệu, còn cách B chỉ đọc 2. Với cách B, hệ quản trị so khoảng ngày cần tìm với ngày nhỏ nhất và lớn nhất của từng khối, và bỏ qua những khối chắc chắn không chứa ngày nào của tháng 3. Với cách A, nó không thể biết trước một khối có chứa chuỗi nào bắt đầu bằng `'2025-03-'` hay không, nên phải mở từng khối, chuyển từng ngày thành chuỗi rồi mới so sánh. Đây chính là quy tắc "để cột đứng một mình" của bài A29, áp dụng cho kiểu "index miễn phí" của các hệ lưu theo cột; trên một hệ cho ứng dụng, cách A còn làm cho index trên cột ngày trở nên vô dụng.

## Bài 4. Một báo cáo viết cho hiệu quả

Tìm 3 sản phẩm có **tổng thời gian xem** lớn nhất trong tháng 12 năm 2025, kèm tên sản phẩm. Hãy viết câu truy vấn áp dụng cả ba điều vừa học: lọc tháng 12 bằng khoảng ngày trên cột gốc, gộp nhóm trước khi nối với `products`, và chỉ đọc những cột cần thiết. Kiểm tra bằng `EXPLAIN ANALYZE`.

Gợi ý: `ORDER BY … DESC` và `LIMIT 3` cho 3 dòng đầu.

**Lời giải**

```sql
SELECT p.product_name, x.tong_giay
FROM (
    SELECT product_id, SUM(so_giay) AS tong_giay
    FROM luot_xem
    WHERE ngay >= DATE '2025-12-01' AND ngay < DATE '2026-01-01'
    GROUP BY product_id
) x
JOIN products p ON p.product_id = x.product_id
ORDER BY x.tong_giay DESC
LIMIT 3;
```

**Kết quả:**

| product_name | tong_giay |
|---|---|
| Tai nghe Bluetooth Q2 | 508700 |
| Máy xay sinh tố | 505200 |
| Áo sơ mi nữ | 502100 |

```sql
EXPLAIN ANALYZE
SELECT p.product_name, x.tong_giay
FROM (
    SELECT product_id, SUM(so_giay) AS tong_giay
    FROM luot_xem
    WHERE ngay >= DATE '2025-12-01' AND ngay < DATE '2026-01-01'
    GROUP BY product_id
) x
JOIN products p ON p.product_id = x.product_id
ORDER BY x.tong_giay DESC
LIMIT 3;
```

**Kế hoạch thực thi**

```text
╭─ Top N ─────────────────────────────╮
│ Top: 3                              │
│ Order By: tong_giay DESC            │
│ 3 rows                              │
╰──────────────────┬──────────────────╯
╭─ Hash Join ──────┴──────────────────╮
│ Join Type: INNER                    │
│ Conditions: product_id = product_id │
│ 20 rows                             │
╰──────────────────┬──────────────────╯
                   ├────────────────────────────────────────╮
╭─ Table Scan ─────┴──────────────────╮  ╭─ Perfect Hash Group By ─────────────╮
│ Table: memory.main.products         │  │ Groups: #0                          │
│ Type: Sequential Scan               │  │ Aggregates: sum_no_overflow(#1)     │
│ Projections: product_id,            │  │ 20 rows                             │
│              product_name           │  ╰──────────────────┒┎─────────────────╯
│ Row Groups Scanned: 1 / 1           │  ╭─ Projection ─────┚┖─────────────────╮
│ 20 rows                             │  │ Projections: product_id, so_giay    │
╰─────────────────────────────────────╯  │ 62,000 rows                         │
                                         ╰──────────────────┒┎─────────────────╯
                                         ╭─ Table Scan ─────┚┖─────────────────╮
                                         │ Table: memory.main.luot_xem         │
                                         │ Type: Sequential Scan               │
                                         │ Projections: product_id, so_giay    │
                                         │ Filters: ngay >= '2025-12-01'::DATE │
                                         │ Row Groups Scanned: 1 / 6           │
                                         │ 62,000 rows                         │
                                         ╰─────────────────────────────────────╯
```

Đọc kế hoạch từ dưới lên: hệ quản trị chỉ mở 1 trong 6 khối dữ liệu, chỉ đọc hai cột `product_id` và `so_giay`, lấy ra 62 000 lượt xem của tháng 12, gộp chúng thành 20 dòng, nối 20 dòng đó với `products`, rồi giữ lại 3 dòng đầu bằng thao tác `Top N`, không cần sắp xếp toàn bộ. Điều kiện `ngay < DATE '2026-01-01'` không còn xuất hiện trong kế hoạch: bộ tối ưu biết ngày lớn nhất của bảng là 31/12/2025, nên điều kiện đó luôn đúng và được bỏ đi. Mỗi thao tác chỉ xử lý đúng những gì nó cần, và không có thao tác nào phải xử lý 730 000 dòng.

Bốn câu hỏi, tám kế hoạch, và cùng một bài học: kết quả giống nhau không có nghĩa là công sức giống nhau. Khi một câu truy vấn chậm, hãy chạy `EXPLAIN ANALYZE`, tìm thao tác xử lý nhiều dòng nhất, rồi tự hỏi có cách viết nào giúp dòng bị loại sớm hơn, bị gộp sớm hơn, hay không phải đọc tới. Chương tiếp theo chuyển sang một công cụ giúp bạn viết những câu truy vấn tốt như thế một lần, rồi dùng lại mãi: view.
