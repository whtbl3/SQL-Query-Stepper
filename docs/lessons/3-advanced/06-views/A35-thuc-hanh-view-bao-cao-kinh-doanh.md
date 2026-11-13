# Thực hành: View báo cáo kinh doanh

Ban giám đốc muốn có một bảng điều khiển kinh doanh: doanh thu theo nhóm sản phẩm và theo tháng, hiệu quả của từng người bán, và bức tranh tổng quan về khách hàng. Thay vì viết mỗi báo cáo một câu truy vấn dài, bạn sẽ xây một **lớp view** theo từng tầng, giống như một tòa nhà:

- **tầng nền**: một view duy nhất định nghĩa "dòng bán hàng", nơi duy nhất chứa quy tắc thế nào là doanh thu;
- **tầng tổng hợp**: các view gộp tầng nền theo những góc nhìn khác nhau;
- **tầng trình bày**: những câu truy vấn ngắn đọc từ các view tổng hợp, cho bảng điều khiển.

Bài cuối sẽ thử sức chịu đựng của tòa nhà: thay đổi quy tắc doanh thu, và xem mọi tầng phía trên có tự điều chỉnh theo hay không.

## Bài 1. Tầng nền: dòng bán hàng

Tạo view `v_dong_ban_hang`, mỗi dòng là một dòng hàng của một đơn **đã giao**, gồm: `order_id`, `order_date`, `nam`, `thang`, `customer_id`, `employee_id`, `product_id`, `product_name`, `category_name`, `quantity`, `unit_price`, và `thanh_tien`. Sau đó, đối soát: tổng thành tiền của view phải bằng tổng `total_amount` của các đơn đã giao trong bảng `orders`.

Gợi ý: nối bốn bảng `order_items`, `orders`, `products`, `categories`; điều kiện trạng thái đặt trong `WHERE` của view.

**Lời giải**

```sql
CREATE VIEW v_dong_ban_hang AS
SELECT oi.order_id,
       o.order_date,
       EXTRACT(YEAR FROM o.order_date) AS nam,
       EXTRACT(MONTH FROM o.order_date) AS thang,
       o.customer_id,
       o.employee_id,
       p.product_id,
       p.product_name,
       cat.category_name,
       oi.quantity,
       oi.unit_price,
       oi.quantity * oi.unit_price AS thanh_tien
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
JOIN categories cat ON cat.category_id = p.category_id
WHERE o.status = 'delivered';
```

✓ Lệnh chạy thành công.

```sql
SELECT COUNT(*) AS so_dong,
       COUNT(DISTINCT order_id) AS so_don,
       SUM(thanh_tien) AS tong_thanh_tien,
       (SELECT SUM(total_amount)
        FROM orders
        WHERE status = 'delivered') AS tong_theo_don
FROM v_dong_ban_hang;
```

**Kết quả:**

| so_dong | so_don | tong_thanh_tien | tong_theo_don |
|---|---|---|---|
| 54 | 29 | 70420 | 70420 |

54 dòng hàng của 29 đơn, và hai cách tính cho cùng một con số, 70420. Câu đối soát này đáng được giữ lại: nếu một ngày hai con số lệch nhau, hoặc view có lỗi, hoặc dữ liệu có vấn đề, chẳng hạn một đơn có tổng tiền không khớp với các dòng hàng của nó.

## Bài 2. Doanh thu theo nhóm và tháng

Tạo view `v_doanh_thu_nhom_thang` trên `v_dong_ban_hang`, với các cột `nam`, `thang`, `category_name`, `so_luong` (tổng số sản phẩm bán ra) và `doanh_thu`. Dùng nó để trả lời hai câu hỏi: nhóm Điện thoại bán được trong những tháng nào, bao nhiêu; và tổng doanh thu của từng năm.

Gợi ý: câu hỏi thứ hai gộp tiếp kết quả của view, theo `nam`.

**Lời giải**

```sql
CREATE VIEW v_doanh_thu_nhom_thang AS
SELECT nam, thang, category_name,
       SUM(quantity) AS so_luong,
       SUM(thanh_tien) AS doanh_thu
FROM v_dong_ban_hang
GROUP BY nam, thang, category_name;
```

✓ Lệnh chạy thành công.

```sql
SELECT nam, thang, so_luong, doanh_thu
FROM v_doanh_thu_nhom_thang
WHERE category_name = 'Điện thoại'
ORDER BY nam, thang;
```

**Kết quả:**

| nam | thang | so_luong | doanh_thu |
|---|---|---|---|
| 2024 | 1 | 1 | 5990 |
| 2024 | 3 | 1 | 5990 |
| 2024 | 6 | 1 | 8990 |
| 2024 | 11 | 1 | 5990 |
| 2025 | 7 | 1 | 5990 |
| 2025 | 10 | 1 | 8990 |

```sql
SELECT nam, SUM(doanh_thu) AS doanh_thu
FROM v_doanh_thu_nhom_thang
GROUP BY nam
ORDER BY nam;
```

**Kết quả:**

| nam | doanh_thu |
|---|---|
| 2024 | 41950 |
| 2025 | 28470 |

Nhóm Điện thoại chỉ bán được trong 6 tháng, mỗi tháng đúng một chiếc, nhưng mỗi chiếc đáng giá bằng cả chục đơn hàng nhỏ. Doanh thu năm 2025 là 28470, thấp hơn năm 2024 (41950). Để ý rằng cả hai câu truy vấn đều không nhắc gì đến trạng thái đơn hàng: quy tắc đó đã nằm ở tầng nền.

## Bài 3. Hiệu quả bán hàng

Tạo view `v_hieu_qua_ban_hang` trên `v_dong_ban_hang`, cho mỗi người bán: `nguoi_ban` (tên nhân viên, hoặc `'Đặt qua website'` với những đơn không có nhân viên phụ trách), `so_don`, `doanh_thu`, và `gia_tri_tb_don` (doanh thu trung bình mỗi đơn, làm tròn tới hàng đơn vị). Liệt kê theo doanh thu giảm dần.

Gợi ý: mỗi đơn có nhiều dòng hàng, nên đếm đơn bằng `COUNT(DISTINCT order_id)`. Với phép chia, nhân trước với `1.0` để không bị chia nguyên trên những hệ như PostgreSQL, như ở bài B26.

**Lời giải**

```sql
CREATE VIEW v_hieu_qua_ban_hang AS
SELECT COALESCE(e.full_name, 'Đặt qua website') AS nguoi_ban,
       COUNT(DISTINCT d.order_id) AS so_don,
       SUM(d.thanh_tien) AS doanh_thu,
       ROUND(SUM(d.thanh_tien) * 1.0 / COUNT(DISTINCT d.order_id), 0) AS gia_tri_tb_don
FROM v_dong_ban_hang d
LEFT JOIN employees e ON e.employee_id = d.employee_id
GROUP BY COALESCE(e.full_name, 'Đặt qua website');
```

✓ Lệnh chạy thành công.

```sql
SELECT nguoi_ban, so_don, doanh_thu, gia_tri_tb_don
FROM v_hieu_qua_ban_hang
ORDER BY doanh_thu DESC;
```

**Kết quả:**

| nguoi_ban | so_don | doanh_thu | gia_tri_tb_don |
|---|---|---|---|
| Hoàng Anh Tuấn | 6 | 29900 | 4983.0 |
| Đặt qua website | 6 | 12870 | 2145.0 |
| Bùi Văn Long | 6 | 10650 | 1775.0 |
| Ngô Thị Hương | 4 | 9850 | 2463.0 |
| Đặng Thị Mai | 7 | 7150 | 1021.0 |

Hoàng Anh Tuấn dẫn đầu với 29900; giá trị trung bình mỗi đơn của người này, 4983, gần gấp năm lần của Đặng Thị Mai, 1021, dù Mai có nhiều đơn hơn. Website là "người bán" lớn thứ hai. `LEFT JOIN` ở đây là bắt buộc: với `JOIN`, 6 đơn đặt qua website, trị giá 12870, sẽ lặng lẽ biến mất khỏi báo cáo.

## Bài 4. Tổng quan khách hàng

Tạo view `v_khach_tong_quan` cho **mọi** khách hàng, kể cả những người chưa có đơn nào đã giao, gồm: `customer_id`, `ho_ten` (đã bỏ khoảng trắng ở hai đầu), `city`, `so_don`, `tong_chi`, `lan_mua_cuoi`, và `hang`: `'Vàng'` nếu tổng chi từ 10000 trở lên, `'Bạc'` nếu từ 5000, `'Đồng'` nếu có mua, `'Chưa mua'` nếu chưa có đơn nào. Sau đó, đếm số khách và tổng chi của từng hạng.

Gợi ý: gộp `v_dong_ban_hang` theo khách trong một CTE, rồi `LEFT JOIN` từ `customers`; `COALESCE` cho những khách chưa mua. Đừng nối thẳng `customers` với `v_dong_ban_hang` rồi mới gộp, nếu bạn còn định thêm thông tin từ bảng khác.

**Lời giải**

```sql
CREATE VIEW v_khach_tong_quan AS
WITH chi_tieu AS (
    SELECT customer_id,
           COUNT(DISTINCT order_id) AS so_don,
           SUM(thanh_tien) AS tong_chi,
           MAX(order_date) AS lan_mua_cuoi
    FROM v_dong_ban_hang
    GROUP BY customer_id
)
SELECT c.customer_id,
       TRIM(c.full_name) AS ho_ten,
       c.city,
       COALESCE(ct.so_don, 0) AS so_don,
       COALESCE(ct.tong_chi, 0) AS tong_chi,
       ct.lan_mua_cuoi,
       CASE WHEN ct.tong_chi >= 10000 THEN 'Vàng'
            WHEN ct.tong_chi >= 5000 THEN 'Bạc'
            WHEN ct.tong_chi > 0 THEN 'Đồng'
            ELSE 'Chưa mua'
       END AS hang
FROM customers c
LEFT JOIN chi_tieu ct ON ct.customer_id = c.customer_id;
```

✓ Lệnh chạy thành công.

```sql
SELECT hang, COUNT(*) AS so_khach, SUM(tong_chi) AS tong_chi
FROM v_khach_tong_quan
GROUP BY hang
ORDER BY tong_chi DESC;
```

**Kết quả:**

| hang | so_khach | tong_chi |
|---|---|---|
| Vàng | 3 | 34410 |
| Bạc | 3 | 23670 |
| Đồng | 5 | 12340 |
| Chưa mua | 4 | 0 |

Ba khách hạng Vàng chi tổng cộng 34410, gần một nửa doanh thu; bốn khách chưa có đơn nào đã giao. Thứ tự các nhánh `WHEN` quan trọng: nhánh `>= 10000` phải đứng trước nhánh `>= 5000`, vì `CASE` dừng ở nhánh đúng đầu tiên. Còn những khách chưa mua có `tong_chi` là `NULL` trong CTE, nên không thỏa nhánh nào và rơi vào `ELSE`.

## Bài 5. Bảng điều khiển, và một quy tắc mới

Viết câu truy vấn cho dòng "chỉ số chính" của bảng điều khiển: tổng doanh thu, số đơn, số khách đã mua, và số khách hạng Vàng, mỗi chỉ số lấy từ view phù hợp. Sau đó, ban giám đốc quyết định: đơn thanh toán khi nhận hàng (`'cod'`) chỉ được tính doanh thu khi kế toán xác nhận đã thu tiền, nên tạm thời **không** tính. Hãy áp dụng quy tắc mới và chạy lại câu truy vấn chỉ số.

Gợi ý: mỗi chỉ số là một truy vấn con vô hướng. Quy tắc mới chỉ cần sửa đúng một view.

**Lời giải**

```sql
SELECT (SELECT SUM(thanh_tien) FROM v_dong_ban_hang) AS doanh_thu,
       (SELECT COUNT(DISTINCT order_id) FROM v_dong_ban_hang) AS so_don,
       (SELECT COUNT(*) FROM v_khach_tong_quan WHERE so_don > 0) AS so_khach_mua,
       (SELECT COUNT(*) FROM v_khach_tong_quan WHERE hang = 'Vàng') AS so_khach_vang;
```

**Kết quả:**

| doanh_thu | so_don | so_khach_mua | so_khach_vang |
|---|---|---|---|
| 70420 | 29 | 11 | 3 |

Áp dụng quy tắc mới ở tầng nền:

```sql
CREATE OR REPLACE VIEW v_dong_ban_hang AS
SELECT oi.order_id,
       o.order_date,
       EXTRACT(YEAR FROM o.order_date) AS nam,
       EXTRACT(MONTH FROM o.order_date) AS thang,
       o.customer_id,
       o.employee_id,
       p.product_id,
       p.product_name,
       cat.category_name,
       oi.quantity,
       oi.unit_price,
       oi.quantity * oi.unit_price AS thanh_tien
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
JOIN categories cat ON cat.category_id = p.category_id
WHERE o.status = 'delivered'
  AND o.payment_method <> 'cod';
```

✓ Lệnh chạy thành công.

```sql
SELECT (SELECT SUM(thanh_tien) FROM v_dong_ban_hang) AS doanh_thu,
       (SELECT COUNT(DISTINCT order_id) FROM v_dong_ban_hang) AS so_don,
       (SELECT COUNT(*) FROM v_khach_tong_quan WHERE so_don > 0) AS so_khach_mua,
       (SELECT COUNT(*) FROM v_khach_tong_quan WHERE hang = 'Vàng') AS so_khach_vang;
```

**Kết quả:**

| doanh_thu | so_don | so_khach_mua | so_khach_vang |
|---|---|---|---|
| 53870 | 20 | 10 | 1 |

Doanh thu giảm từ 70420 xuống 53870, đúng bằng 16550 của 9 đơn `'cod'` đã giao; số đơn từ 29 còn 20; một khách không còn đơn nào được tính; và chỉ còn một khách hạng Vàng. Bạn chỉ sửa một view, nhưng mọi tầng phía trên đều tự điều chỉnh: `v_doanh_thu_nhom_thang`, `v_hieu_qua_ban_hang`, `v_khach_tong_quan`, và cả câu truy vấn của bảng điều khiển.

Năm view, một quy tắc ở một nơi, và một bảng điều khiển có thể tin cậy được. Khi số lượng bảng và view tăng lên, một câu hỏi mới xuất hiện: làm sao biết database đang có những bảng, view và ràng buộc nào? Chương tiếp theo cho bạn cách hỏi chính database về cấu trúc của nó.
