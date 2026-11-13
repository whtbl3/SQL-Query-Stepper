# Bài tổng hợp cuối khóa: Báo cáo tổng kết năm 2025

Năm 2025 đã khép lại, và công ty tổ chức buổi họp tổng kết. Giám đốc giao cho bạn chuẩn bị toàn bộ phần số liệu, gồm năm phần: doanh thu theo quý so với năm trước, tình hình các nhóm hàng, hiệu suất đội kinh doanh, danh sách khách hàng cần chăm sóc trong năm mới, và một bảng kiểm tra chất lượng dữ liệu để mọi người tin vào các con số còn lại.

Đây là bài cuối cùng của khóa Intermediate, và cũng là bài khó nhất. Mỗi phần cần đến kiến thức của nhiều chương. Đề bài chỉ nói **cần gì**, không nói **dùng gì**; gợi ý ở mỗi phần chỉ nhắc lại những điểm dễ sai. Hãy làm theo quy trình bốn bước của bài I45: hiểu câu hỏi, tìm dữ liệu, xây từng bước bằng CTE, rồi kiểm tra. Trong cả bài, "doanh thu" là tổng tiền các đơn không bị hủy, và ngày 31/12/2025 là "hôm nay".

## Phần 1. Doanh thu theo quý so với cùng kỳ

Với mỗi quý của năm 2025, hiển thị `quarter`, doanh thu (`doanh_thu`), doanh thu cùng quý năm 2024 (`cung_ky`) và tăng trưởng so với cùng kỳ (`tang_truong`, phần trăm, một chữ số thập phân). Sắp theo quý.

Gợi ý: bảng `months` có sẵn cột `quarter`. Có 8 quý trong hai năm, vậy cùng kỳ năm trước cách bao nhiêu dòng?

**Lời giải**

```sql
WITH dt_quy AS (
    SELECT m.year, m.quarter,
           COALESCE(SUM(o.total_amount), 0) AS doanh_thu
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    GROUP BY m.year, m.quarter
),
so_sanh AS (
    SELECT year, quarter, doanh_thu,
           LAG(doanh_thu, 4) OVER (ORDER BY year, quarter) AS cung_ky
    FROM dt_quy
)
SELECT quarter, doanh_thu, cung_ky,
       ROUND(100.0 * (doanh_thu - cung_ky) / NULLIF(cung_ky, 0), 1) AS tang_truong
FROM so_sanh
WHERE year = 2025
ORDER BY quarter;
```

**Kết quả:**

| quarter | doanh_thu | cung_ky | tang_truong |
|---|---|---|---|
| 1 | 2830 | 17270 | -83.6 |
| 2 | 4660 | 11490 | -59.4 |
| 3 | 7050 | 4040 | 74.5 |
| 4 | 22100 | 9150 | 141.5 |

Hai quý đầu năm 2025 giảm mạnh so với năm trước, nhưng hai quý cuối tăng trưởng ấn tượng, quý 4 tăng hơn 140%. Thông điệp cho buổi họp: năm 2025 "khởi đầu chậm, về đích mạnh". `LAG(doanh_thu, 4)` chỉ đúng vì bảng `months` đảm bảo đủ 8 quý; và điều kiện `year = 2025` đặt ở câu lệnh chính, sau khi `LAG` đã nhìn thấy dữ liệu năm 2024.

## Phần 2. Các nhóm hàng

Với mỗi nhóm hàng cha, hiển thị doanh thu năm 2024 (`dt_2024`) và năm 2025 (`dt_2025`, cả hai tính từ dòng hàng), tăng trưởng (`tang_truong`) và tỷ trọng của nhóm trong doanh thu năm 2025 (`ty_trong_2025`), cả hai là phần trăm, một chữ số thập phân. Sắp `dt_2025` giảm dần.

Gợi ý: hai cột năm là một pivot. Tỷ trọng cần tổng doanh thu năm 2025 của mọi nhóm, đặt trên từng dòng.

**Lời giải**

```sql
WITH dt_nhom AS (
    SELECT cha.category_name AS nhom,
           SUM(CASE WHEN o.order_date < DATE '2025-01-01'
                    THEN oi.quantity * oi.unit_price ELSE 0 END) AS dt_2024,
           SUM(CASE WHEN o.order_date >= DATE '2025-01-01'
                    THEN oi.quantity * oi.unit_price ELSE 0 END) AS dt_2025
    FROM order_items oi
    JOIN orders o       ON o.order_id = oi.order_id
    JOIN products p     ON p.product_id = oi.product_id
    JOIN categories con ON con.category_id = p.category_id
    JOIN categories cha ON cha.category_id = con.parent_id
    WHERE o.status <> 'cancelled'
    GROUP BY cha.category_name
)
SELECT nhom, dt_2024, dt_2025,
       ROUND(100.0 * (dt_2025 - dt_2024) / NULLIF(dt_2024, 0), 1) AS tang_truong,
       ROUND(100.0 * dt_2025 / SUM(dt_2025) OVER (), 1) AS ty_trong_2025
FROM dt_nhom
ORDER BY dt_2025 DESC;
```

**Kết quả:**

| nhom | dt_2024 | dt_2025 | tang_truong | ty_trong_2025 |
|---|---|---|---|---|
| Điện tử | 30960 | 25860 | -16.5 | 70.6 |
| Gia dụng | 7390 | 7260 | -1.8 | 19.8 |
| Thời trang | 3600 | 3520 | -2.2 | 9.6 |

Nhóm Điện tử chiếm hơn 70% doanh thu năm 2025, và cũng là nhóm giảm nhiều nhất. Hai nhóm còn lại gần như đi ngang. `SUM(dt_2025) OVER ()` đặt tổng của cả ba nhóm lên mọi dòng, nên tỷ trọng chỉ còn là một phép chia; ba tỷ trọng cộng lại bằng 100. Kiểm tra chéo: cột `dt_2025` cộng lại được 36640, đúng bằng doanh thu năm 2025 ở Phần 1.

## Phần 3. Hiệu suất đội kinh doanh

Với **mọi** nhân viên phòng Kinh doanh, kể cả người không có đơn nào, hiển thị cho năm 2025: số đơn (`so_don`), doanh số (`doanh_so`, 0 nếu không có đơn), số đơn đã giao (`da_giao`), số đơn giao chậm từ 7 ngày trở lên (`giao_cham`), tỷ lệ giao chậm trên số đơn đã giao (`ty_le_cham`, phần trăm, một chữ số thập phân) và hạng theo doanh số (`hang`, đồng doanh số thì đồng hạng). Sắp theo hạng, rồi theo tên.

Gợi ý: những điều kiện nào thuộc về bảng nhân viên, và những điều kiện nào thuộc về bảng đơn hàng? Với người không có đơn đã giao nào, tỷ lệ giao chậm phải là `NULL`, không phải lỗi hay `nan`.

**Lời giải**

```sql
WITH doanh_so AS (
    SELECT e.employee_id, e.full_name,
           COUNT(o.order_id) AS so_don,
           COALESCE(SUM(o.total_amount), 0) AS doanh_so,
           SUM(CASE WHEN o.status = 'delivered' THEN 1 ELSE 0 END) AS da_giao,
           SUM(CASE WHEN o.status = 'delivered'
                     AND DATE_DIFF('day', o.order_date, o.delivered_date) >= 7
                    THEN 1 ELSE 0 END) AS giao_cham
    FROM employees e
    LEFT JOIN orders o
           ON o.employee_id = e.employee_id
          AND o.status <> 'cancelled'
          AND o.order_date >= DATE '2025-01-01'
          AND o.order_date < DATE '2026-01-01'
    WHERE e.department_id = 2
    GROUP BY e.employee_id, e.full_name
)
SELECT full_name, so_don, doanh_so, da_giao, giao_cham,
       ROUND(100.0 * giao_cham / NULLIF(da_giao, 0), 1) AS ty_le_cham,
       RANK() OVER (ORDER BY doanh_so DESC) AS hang
FROM doanh_so
ORDER BY hang, full_name;
```

**Kết quả:**

| full_name | so_don | doanh_so | da_giao | giao_cham | ty_le_cham | hang |
|---|---|---|---|---|---|---|
| Hoàng Anh Tuấn | 4 | 12430 | 3 | 0 | 0.0 | 1 |
| Ngô Thị Hương | 3 | 8700 | 2 | 0 | 0.0 | 2 |
| Bùi Văn Long | 3 | 7390 | 2 | 1 | 50.0 | 3 |
| Đặng Thị Mai | 4 | 3680 | 3 | 0 | 0.0 | 4 |
| Trần Thu Hà | 0 | 0 | 0 | 0 | NULL | 5 |

Hoàng Anh Tuấn dẫn đầu với hơn 12 triệu đồng và không có đơn nào giao chậm. Bùi Văn Long có một trong hai đơn đã giao bị chậm: tỷ lệ 50% nghe đáng lo, nhưng đó chỉ là một đơn. Trưởng phòng Trần Thu Hà có mọi con số bằng 0 và `ty_le_cham` là `NULL`. Phần này gom gần như mọi bẫy của khóa học: điều kiện trên bảng phải ở `ON` (I05), đếm có điều kiện với `ELSE 0` (I32), `COALESCE` cho tổng rỗng và `NULLIF` cho mẫu số bằng 0 (I33), và `RANK` cho đồng hạng (I39).

## Phần 4. Danh sách khách hàng cần chăm sóc

Đội chăm sóc khách hàng cần một danh sách hành động cho đầu năm mới. Trong số những khách **đã từng mua**, chọn ra ba loại khách, mỗi khách kèm một cách liên lạc (`lien_lac`: số điện thoại, không có thì email, không có cả hai thì `'Không có'`) và lý do (`ly_do`):

- `'Rời bỏ'`: có mua năm 2024 nhưng không mua năm 2025;
- `'Khách mới'`: chỉ mua năm 2025;
- `'Giá trị cao, lâu chưa mua'`: tổng tiền cao hơn mức trung bình của những khách đã mua, và lần mua gần nhất cách hôm nay hơn 90 ngày.

Mỗi khách chỉ xuất hiện một lần. Hiển thị `customer_id`, `full_name`, `lien_lac`, `ly_do`; khách giá trị cao lên đầu, rồi đến khách rời bỏ, cuối cùng là khách mới; trong mỗi nhóm, sắp theo `customer_id`.

Gợi ý: một CTE hồ sơ, mỗi khách đã mua một dòng, với số đơn từng năm, tổng tiền và lần mua gần nhất; một CTE phân loại bằng `CASE`, với nhánh nào không thỏa thì để `NULL`; câu lệnh chính lọc những khách có lý do. Thứ tự sắp xếp theo lý do cần thêm một `CASE` nữa.

**Lời giải**

```sql
WITH ho_so AS (
    SELECT c.customer_id, c.full_name, c.phone, c.email,
           SUM(CASE WHEN o.order_date < DATE '2025-01-01' THEN 1 ELSE 0 END) AS don_2024,
           SUM(CASE WHEN o.order_date >= DATE '2025-01-01' THEN 1 ELSE 0 END) AS don_2025,
           SUM(o.total_amount) AS tong_tien,
           MAX(o.order_date) AS lan_mua_cuoi
    FROM customers c
    JOIN orders o
      ON o.customer_id = c.customer_id
     AND o.status <> 'cancelled'
    GROUP BY c.customer_id, c.full_name, c.phone, c.email
),
phan_loai AS (
    SELECT customer_id, full_name,
           COALESCE(phone, email, 'Không có') AS lien_lac,
           CASE
               WHEN don_2025 = 0 THEN 'Rời bỏ'
               WHEN don_2024 = 0 THEN 'Khách mới'
               WHEN tong_tien > (SELECT AVG(tong_tien) FROM ho_so)
                AND DATE_DIFF('day', lan_mua_cuoi, DATE '2025-12-31') > 90
                   THEN 'Giá trị cao, lâu chưa mua'
           END AS ly_do
    FROM ho_so
)
SELECT customer_id, full_name, lien_lac, ly_do
FROM phan_loai
WHERE ly_do IS NOT NULL
ORDER BY CASE ly_do
             WHEN 'Giá trị cao, lâu chưa mua' THEN 1
             WHEN 'Rời bỏ' THEN 2
             ELSE 3
         END,
         customer_id;
```

**Kết quả:**

| customer_id | full_name | lien_lac | ly_do |
|---|---|---|---|
| 2 | trần thị bình | 0912345678 | Giá trị cao, lâu chưa mua |
| 8 | Bùi Thị Hạnh | 0934567812 | Giá trị cao, lâu chưa mua |
| 5 | Hoàng  Minh Đức | 0978123456 | Rời bỏ |
| 9 | Ngô Quốc Khánh | 0923456781 | Khách mới |
| 14 | Kiều Thị Quyên | 0978901234 | Khách mới |

Năm khách, năm cuộc gọi. `CASE` không có `ELSE` nên những khách không thuộc nhóm nào nhận `NULL` và được lọc ra ở câu lệnh chính; mỗi khách chỉ nhận **một** lý do, là lý do đầu tiên khớp. Một khách vừa rời bỏ vừa có tổng tiền cao sẽ chỉ được ghi là "Rời bỏ"; nếu đội chăm sóc muốn ưu tiên khác, chỉ cần đổi thứ tự các nhánh. Kiểm tra chéo với những bài trước: khách 5 rời bỏ và khách 9, 14 là khách mới như ở bài I16; khách 2 và 8 là hai khách giá trị cao lâu chưa mua của bài I48.

## Phần 5. Kiểm tra chất lượng dữ liệu

Trước khi trình bày, giám đốc muốn biết dữ liệu có "sạch" không. Lập một bảng kiểm tra, mỗi kiểm tra một dòng: `kiem_tra` (tên kiểm tra) và `so_dong` (số dòng vi phạm). Gồm sáu kiểm tra:

1. Sản phẩm chưa có giá.
2. Sản phẩm chưa rõ nhà cung cấp.
3. Khách hàng không có cả số điện thoại lẫn email.
4. Nhân viên chưa có phòng ban.
5. Đơn đã giao nhưng thiếu ngày giao.
6. Đơn có tổng tiền khác với tổng tiền các dòng hàng của nó.

Gợi ý: mỗi kiểm tra là một câu `SELECT` trả về một dòng, gồm một tên viết sẵn và một `COUNT(*)`; xếp chồng chúng bằng `UNION ALL`. Kiểm tra số 6 cần so sánh mỗi đơn với tổng các dòng hàng của nó, rồi đếm số đơn bị lệch.

**Lời giải**

```sql
SELECT 'Sản phẩm chưa có giá' AS kiem_tra, COUNT(*) AS so_dong
FROM products WHERE price IS NULL
UNION ALL
SELECT 'Sản phẩm chưa rõ nhà cung cấp', COUNT(*)
FROM products WHERE supplier_id IS NULL
UNION ALL
SELECT 'Khách không có cách liên lạc', COUNT(*)
FROM customers WHERE phone IS NULL AND email IS NULL
UNION ALL
SELECT 'Nhân viên chưa có phòng ban', COUNT(*)
FROM employees WHERE department_id IS NULL
UNION ALL
SELECT 'Đơn đã giao nhưng thiếu ngày giao', COUNT(*)
FROM orders WHERE status = 'delivered' AND delivered_date IS NULL
UNION ALL
SELECT 'Đơn có tổng tiền lệch với dòng hàng', COUNT(*)
FROM (
    SELECT o.order_id
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    GROUP BY o.order_id, o.total_amount
    HAVING o.total_amount <> SUM(oi.quantity * oi.unit_price)
) lech;
```

**Kết quả:**

| kiem_tra | so_dong |
|---|---|
| Sản phẩm chưa có giá | 1 |
| Sản phẩm chưa rõ nhà cung cấp | 1 |
| Khách không có cách liên lạc | 1 |
| Nhân viên chưa có phòng ban | 1 |
| Đơn đã giao nhưng thiếu ngày giao | 0 |
| Đơn có tổng tiền lệch với dòng hàng | 0 |

Bốn kiểm tra đầu mỗi kiểm tra có đúng một dòng vi phạm: đó chính là những ô `NULL` mà bạn đã gặp xuyên suốt khóa học, từ "Áo len cổ lọ" chưa có giá đến thực tập sinh chưa có phòng ban. Chúng không làm sai các báo cáo ở trên, vì bạn đã xử lý `NULL` cẩn thận, nhưng nên được bổ sung. Hai kiểm tra cuối bằng 0: tổng tiền mọi đơn khớp với dòng hàng, và mọi đơn đã giao đều có ngày giao. Nhờ đó, cả năm phần của báo cáo có thể yên tâm dùng `orders.total_amount` và `order_items` thay cho nhau. Một bảng kiểm tra như thế này nên được chạy lại trước mỗi kỳ báo cáo.

## Học gì tiếp?

Chúc mừng bạn đã hoàn thành khóa Intermediate! Giờ bạn đã có thể trả lời hầu hết các câu hỏi phân tích bằng SQL: nối nhiều bảng, gộp và so sánh danh sách, xây những câu lệnh nhiều bước bằng CTE, gắn nhãn và xoay bảng bằng `CASE`, xếp hạng và so sánh theo thời gian bằng window function.

Tất cả những câu lệnh đó đều **đọc** dữ liệu. Khóa Advanced sẽ đưa bạn sang phía bên kia: thiết kế bảng, ghi và sửa dữ liệu một cách an toàn, ràng buộc để dữ liệu luôn đúng, transaction, chỉ mục để câu lệnh chạy nhanh, view để tái sử dụng, và những kỹ thuật báo cáo nâng cao như tổng nhiều cấp và truy vấn đệ quy. Phần kiểm tra chất lượng dữ liệu ở trên chính là một gợi ý: thay vì phát hiện dữ liệu sai sau khi nó đã vào database, khóa Advanced sẽ dạy bạn cách ngăn nó từ đầu.
