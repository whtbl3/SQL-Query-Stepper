# Thực hành: Top 3 sản phẩm mỗi danh mục

Trang chủ của website sắp có một khu vực mới: với mỗi danh mục, hiển thị vài sản phẩm nổi bật nhất. Đội website cần bạn chuẩn bị dữ liệu: sản phẩm đắt nhất, sản phẩm bán chạy nhất, và sản phẩm mang lại nhiều doanh thu nhất của từng nhóm hàng.

Tất cả đều là bài toán **top N mỗi nhóm**, một trong những bài toán phổ biến nhất khi làm việc với dữ liệu. Công thức chung bạn đã gặp ở bài I39:

1. Trong một CTE, xếp hạng các dòng bằng một hàm xếp hạng, với `PARTITION BY` là nhóm và `ORDER BY` là tiêu chí.
2. Ở câu lệnh chính, lọc những dòng có hạng nhỏ hơn hoặc bằng N.

Điều cần suy nghĩ kỹ ở mỗi bài là **chọn hàm xếp hạng nào**, vì đồng hạng sẽ xuất hiện.

## Bài 1. Ba sản phẩm đắt nhất mỗi danh mục

Với mỗi danh mục con, liệt kê **đúng ba** sản phẩm đắt nhất (ít hơn nếu danh mục không đủ ba sản phẩm). Sản phẩm chưa có giá không được xếp trên sản phẩm có giá; đồng giá thì ưu tiên `product_id` nhỏ hơn. Hiển thị `category_id`, `hang`, `product_name`, `price`; sắp theo `category_id`, rồi `hang`.

Gợi ý: "đúng ba" nghĩa là cần `ROW_NUMBER`. Đừng quên `NULLS LAST` và khóa sắp xếp phụ trong `OVER`.

**Lời giải**

```sql
WITH xep_hang AS (
    SELECT category_id, product_name, price,
           ROW_NUMBER() OVER (PARTITION BY category_id
                              ORDER BY price DESC NULLS LAST, product_id) AS hang
    FROM products
)
SELECT category_id, hang, product_name, price
FROM xep_hang
WHERE hang <= 3
ORDER BY category_id, hang;
```

**Kết quả:**

| category_id | hang | product_name | price |
|---|---|---|---|
| 4 | 1 | Áo khoác gió | 450 |
| 4 | 2 | Áo sơ mi nữ | 320 |
| 4 | 3 | Áo thun nam basic | 150 |
| 5 | 1 | Quần jean nam | 420 |
| 5 | 2 | Quần short thể thao | 180 |
| 6 | 1 | Điện thoại Nova 5 Pro | 8990 |
| 6 | 2 | Điện thoại Nova 5 | 5990 |
| 7 | 1 | Đồng hồ thông minh Fit | 2490 |

*… và 5 dòng nữa*

13 dòng: danh mục Quần và Điện thoại chỉ có hai sản phẩm, nên mỗi danh mục chỉ có hai dòng. "Áo len cổ lọ" chưa có giá đứng cuối danh mục Áo, ở vị trí thứ tư, nên không xuất hiện. Nếu thiếu `NULLS LAST`, trên PostgreSQL nó sẽ được xếp hạng 1, và trang chủ sẽ giới thiệu một sản phẩm chưa có giá là "đắt nhất".

## Bài 2. Sản phẩm bán chạy nhất mỗi danh mục

Với mỗi danh mục con, tìm sản phẩm bán được nhiều chiếc nhất (đơn không bị hủy). Viết hai phiên bản: một bằng `ROW_NUMBER` (đồng hạng thì ưu tiên `product_id` nhỏ hơn), một bằng `RANK`. Hai phiên bản khác nhau ở đâu? Hiển thị `category_id`, `product_name`, `so_luong`; sắp theo `category_id`, rồi `product_name`.

Gợi ý: cần hai CTE: một CTE tính số lượng bán theo sản phẩm, một CTE xếp hạng trong từng danh mục.

**Lời giải**

Phiên bản dùng `RANK`:

```sql
WITH ban_hang AS (
    SELECT oi.product_id, SUM(oi.quantity) AS so_luong
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status <> 'cancelled'
    GROUP BY oi.product_id
),
xep_hang AS (
    SELECT p.category_id, p.product_name, bh.so_luong,
           RANK() OVER (PARTITION BY p.category_id ORDER BY bh.so_luong DESC) AS hang
    FROM ban_hang bh
    JOIN products p ON p.product_id = bh.product_id
)
SELECT category_id, product_name, so_luong
FROM xep_hang
WHERE hang = 1
ORDER BY category_id, product_name;
```

**Kết quả:**

| category_id | product_name | so_luong |
|---|---|---|
| 4 | Áo thun nam basic | 9 |
| 5 | Quần jean nam | 5 |
| 6 | Điện thoại Nova 5 | 5 |
| 7 | Cáp sạc USB-C | 6 |
| 7 | Tai nghe Bluetooth Q2 | 6 |
| 8 | Bình giữ nhiệt 500ml | 7 |

Năm danh mục nhưng có 6 dòng: ở danh mục Phụ kiện điện tử, "Tai nghe Bluetooth Q2" và "Cáp sạc USB-C" cùng bán được 6 chiếc, nên cùng hạng 1. Phiên bản dùng `ROW_NUMBER() OVER (PARTITION BY p.category_id ORDER BY bh.so_luong DESC, p.product_id)` cho đúng 5 dòng, và chọn "Tai nghe Bluetooth Q2" vì có `product_id` nhỏ hơn.

Cách nào đúng? Đó là câu hỏi về nghiệp vụ, không phải về SQL. Nếu ô hiển thị trên trang chủ chỉ có chỗ cho đúng một sản phẩm, bạn cần `ROW_NUMBER`, và nên báo cho đội website biết quy tắc chọn khi đồng hạng. Nếu đó là một danh sách "bán chạy nhất", việc bỏ đi một sản phẩm bán chạy ngang bằng là không công bằng, và `RANK` phù hợp hơn.

## Bài 3. Top 2 bán chạy: ba hàm, ba câu trả lời

Vẫn với số lượng bán của Bài 2, giờ đội website muốn **top 2** mỗi danh mục. Hãy tính cả ba cột hạng `ROW_NUMBER` (`rn`), `RANK` (`rk`) và `DENSE_RANK` (`dr`) cho các sản phẩm của hai danh mục 7 và 8, rồi trả lời: lọc `<= 2` theo từng cột thì mỗi danh mục còn bao nhiêu sản phẩm? Hiển thị `category_id`, `product_name`, `so_luong`, `rn`, `rk`, `dr`; sắp theo `category_id`, rồi `rn`.

Gợi ý: dùng lại hai CTE của Bài 2, thêm ba hàm xếp hạng với cùng `PARTITION BY` và `ORDER BY`.

**Lời giải**

```sql
WITH ban_hang AS (
    SELECT oi.product_id, SUM(oi.quantity) AS so_luong
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status <> 'cancelled'
    GROUP BY oi.product_id
)
SELECT p.category_id, p.product_name, bh.so_luong,
       ROW_NUMBER() OVER (PARTITION BY p.category_id ORDER BY bh.so_luong DESC, p.product_id) AS rn,
       RANK()       OVER (PARTITION BY p.category_id ORDER BY bh.so_luong DESC) AS rk,
       DENSE_RANK() OVER (PARTITION BY p.category_id ORDER BY bh.so_luong DESC) AS dr
FROM ban_hang bh
JOIN products p ON p.product_id = bh.product_id
WHERE p.category_id IN (7, 8)
ORDER BY p.category_id, rn;
```

**Kết quả:**

| category_id | product_name | so_luong | rn | rk | dr |
|---|---|---|---|---|---|
| 7 | Tai nghe Bluetooth Q2 | 6 | 1 | 1 | 1 |
| 7 | Cáp sạc USB-C | 6 | 2 | 1 | 1 |
| 7 | Ốp lưng điện thoại | 5 | 3 | 3 | 2 |
| 7 | Sạc nhanh 20W | 4 | 4 | 4 | 3 |
| 7 | Hộp đựng tai nghe | 3 | 5 | 5 | 4 |
| 7 | Tai nghe chụp tai Studio | 2 | 6 | 6 | 5 |
| 8 | Bình giữ nhiệt 500ml | 7 | 1 | 1 | 1 |
| 8 | Nồi chiên không dầu | 4 | 2 | 2 | 2 |
| 8 | Chảo chống dính 26cm | 4 | 3 | 2 | 2 |
| 8 | Máy xay sinh tố | 3 | 4 | 4 | 3 |
| 8 | Bộ dao nhà bếp | 2 | 5 | 5 | 4 |

Đọc bảng kết quả, bạn thấy:

- Danh mục 7: hai sản phẩm đồng hạng 1. Lọc `rn <= 2` và `rk <= 2` đều được 2 sản phẩm; nhưng `dr <= 2` được **3**, vì "Ốp lưng điện thoại" có `DENSE_RANK` là 2.
- Danh mục 8: hai sản phẩm đồng hạng 2. Lọc `rn <= 2` được 2 sản phẩm; `rk <= 2` và `dr <= 2` đều được **3**.

Trên cả năm danh mục, top 2 theo `ROW_NUMBER`, `RANK` và `DENSE_RANK` lần lượt có 10, 11 và 12 sản phẩm. Ba con số khác nhau cho cùng một yêu cầu "top 2", chỉ vì cách xử lý đồng hạng. Khi nhận một yêu cầu "top N", hãy luôn hỏi lại: "nếu có đồng hạng ở vị trí thứ N thì sao?"

## Bài 4. Sản phẩm dẫn đầu doanh thu mỗi nhóm hàng

Với mỗi nhóm hàng **cha** (Thời trang, Điện tử, Gia dụng), tìm một sản phẩm có doanh thu cao nhất (đơn không bị hủy, tính từ dòng hàng). Hiển thị `nhom`, `product_name`, `doanh_thu`; sắp theo `nhom`.

Gợi ý: phân vùng lần này là danh mục **cha**, nên cần nối `products` với `categories` hai lần, như ở bài I12.

**Lời giải**

```sql
WITH doanh_thu_sp AS (
    SELECT oi.product_id, SUM(oi.quantity * oi.unit_price) AS doanh_thu
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status <> 'cancelled'
    GROUP BY oi.product_id
),
xep_hang AS (
    SELECT cha.category_name AS nhom, p.product_name, d.doanh_thu,
           ROW_NUMBER() OVER (PARTITION BY cha.category_id
                              ORDER BY d.doanh_thu DESC, p.product_id) AS hang
    FROM doanh_thu_sp d
    JOIN products p     ON p.product_id = d.product_id
    JOIN categories con ON con.category_id = p.category_id
    JOIN categories cha ON cha.category_id = con.parent_id
)
SELECT nhom, product_name, doanh_thu
FROM xep_hang
WHERE hang = 1
ORDER BY nhom;
```

**Kết quả:**

| nhom | product_name | doanh_thu |
|---|---|---|
| Gia dụng | Nồi chiên không dầu | 7560 |
| Thời trang | Quần jean nam | 2100 |
| Điện tử | Điện thoại Nova 5 | 29950 |

"Điện thoại Nova 5" dẫn đầu nhóm Điện tử với gần 30 triệu đồng, gấp hơn mười lần sản phẩm dẫn đầu nhóm Thời trang. Hãy để ý rằng `PARTITION BY` không nhất thiết phải là một cột của bảng gốc: ở đây, nó là cột của bảng `categories` được nối vào. Bất kỳ cột nào có mặt sau các phép `JOIN` đều có thể dùng để chia phân vùng.

> **Trên các hệ khác.** Một số hệ quản trị, trong đó có môi trường học, có mệnh đề `QUALIFY` để lọc trực tiếp theo window function mà không cần CTE, chẳng hạn `… QUALIFY ROW_NUMBER() OVER (…) = 1`. Cách viết này gọn, nhưng PostgreSQL, MySQL và SQL Server không có `QUALIFY`. Mẫu "CTE rồi `WHERE`" chạy được ở mọi nơi, nên khóa học dùng mẫu đó.

Top N mỗi nhóm luôn có cùng một khung: tính chỉ số trong CTE đầu, xếp hạng trong CTE thứ hai, lọc ở câu lệnh chính. Phần còn lại là quyết định cách xử lý đồng hạng, và quyết định đó nên được nói rõ cùng với kết quả.
