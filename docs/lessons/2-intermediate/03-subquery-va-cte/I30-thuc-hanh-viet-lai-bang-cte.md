# Thực hành: Viết lại subquery bằng CTE và sửa bẫy nhân dòng

Bạn vừa được giao tiếp quản một thư mục câu lệnh báo cáo do một đồng nghiệp cũ để lại. Các câu lệnh đều chạy được, nhưng một số rất khó đọc, với truy vấn con lồng nhau nhiều tầng và những đoạn viết lặp lại. Tệ hơn, hai báo cáo trong đó đang cho ra những con số sai, vì rơi vào cái bẫy nhân dòng mà bạn đã gặp ở bài I09.

Bài thực hành này có hai phần. Ở phần đầu, bạn viết lại những câu lệnh khó đọc bằng CTE, sao cho kết quả **không đổi**. Ở phần sau, bạn dùng CTE để sửa hai báo cáo sai, bằng kỹ thuật "tổng hợp riêng từng phía trước, rồi mới nối" mà bài I09 đã hứa hẹn.

## Bài 1. Mức trung bình chỉ tính một lần

Câu lệnh sau tính mức lương trung bình **hai lần**, một lần trong `SELECT` và một lần trong `WHERE`:

```sql
SELECT full_name, salary,
       ROUND(salary - (SELECT AVG(salary) FROM employees), 0) AS chenh_lech
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees)
ORDER BY chenh_lech DESC;
```

Hãy viết lại sao cho mức trung bình chỉ được tính ở **một** nơi, và câu lệnh chính không còn truy vấn con nào.

Làm tròn chênh lệch (`chenh_lech`) đến hàng đơn vị.

Gợi ý: một CTE một dòng, rồi `CROSS JOIN`, như ở bài I26.

**Lời giải**

```sql
WITH tb AS (
    SELECT AVG(salary) AS luong_tb
    FROM employees
)
SELECT e.full_name, e.salary,
       ROUND(e.salary - tb.luong_tb, 0) AS chenh_lech
FROM employees e
CROSS JOIN tb
WHERE e.salary > tb.luong_tb
ORDER BY chenh_lech DESC;
```

**Kết quả:**

| full_name | salary | chenh_lech |
|---|---|---|
| Nguyễn Minh Quân | 60000 | 36824.0 |
| Lê Hoàng Nam | 38000 | 14824.0 |
| Trần Thu Hà | 35000 | 11824.0 |
| Phạm Ngọc Lan | 32000 | 8824.0 |
| Đỗ Quang Huy | 28000 | 4824.0 |
| Lý Thanh Tâm | 28000 | 4824.0 |
| Võ Đức Thịnh | 25000 | 1824.0 |

Cùng 7 người, cùng các con số như bài thực hành I28. Giờ nếu cần đổi định nghĩa "mức trung bình", chẳng hạn chỉ tính những người đã có phòng ban, bạn chỉ phải sửa ở một chỗ.

## Bài 2. Gỡ rối một câu lệnh lồng nhau

Câu lệnh sau tìm những tháng có doanh thu (đơn không bị hủy) cao hơn mức doanh thu trung bình mỗi tháng **của chính năm đó**. Đoạn tính doanh thu theo tháng bị viết lặp lại, và bảng dẫn xuất thứ hai còn chứa một bảng dẫn xuất khác bên trong:

```sql
SELECT t.nam, t.thang, t.doanh_thu, ROUND(n.dt_tb_thang, 0) AS dt_tb_thang
FROM (
    SELECT EXTRACT(YEAR FROM order_date) AS nam,
           EXTRACT(MONTH FROM order_date) AS thang,
           SUM(total_amount) AS doanh_thu
    FROM orders
    WHERE status <> 'cancelled'
    GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date)
) t
JOIN (
    SELECT nam, AVG(doanh_thu) AS dt_tb_thang
    FROM (
        SELECT EXTRACT(YEAR FROM order_date) AS nam,
               EXTRACT(MONTH FROM order_date) AS thang,
               SUM(total_amount) AS doanh_thu
        FROM orders
        WHERE status <> 'cancelled'
        GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date)
    ) t2
    GROUP BY nam
) n ON n.nam = t.nam
WHERE t.doanh_thu > n.dt_tb_thang
ORDER BY t.nam, t.thang;
```

Hãy viết lại bằng hai CTE nối tiếp, sao cho kết quả không đổi.

Làm tròn doanh thu trung bình tháng (`dt_tb_thang`) đến hàng đơn vị.

Gợi ý: CTE thứ nhất là doanh thu theo tháng; CTE thứ hai tính mức trung bình theo năm **từ** CTE thứ nhất.

**Lời giải**

```sql
WITH dt_thang AS (
    SELECT EXTRACT(YEAR FROM order_date) AS nam,
           EXTRACT(MONTH FROM order_date) AS thang,
           SUM(total_amount) AS doanh_thu
    FROM orders
    WHERE status <> 'cancelled'
    GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date)
),
tb_nam AS (
    SELECT nam, AVG(doanh_thu) AS dt_tb_thang
    FROM dt_thang
    GROUP BY nam
)
SELECT t.nam, t.thang, t.doanh_thu, ROUND(n.dt_tb_thang, 0) AS dt_tb_thang
FROM dt_thang t
JOIN tb_nam n ON n.nam = t.nam
WHERE t.doanh_thu > n.dt_tb_thang
ORDER BY t.nam, t.thang;
```

**Kết quả:**

| nam | thang | doanh_thu | dt_tb_thang |
|---|---|---|---|
| 2024 | 1 | 6590 | 3814.0 |
| 2024 | 3 | 8050 | 3814.0 |
| 2024 | 6 | 8990 | 3814.0 |
| 2024 | 11 | 7070 | 3814.0 |
| 2025 | 7 | 5990 | 3331.0 |
| 2025 | 10 | 9110 | 3331.0 |
| 2025 | 11 | 5420 | 3331.0 |
| 2025 | 12 | 7570 | 3331.0 |

Mỗi năm có 4 tháng vượt mức trung bình. Câu lệnh mới ngắn hơn hẳn, và đọc từ trên xuống đúng như cách diễn đạt yêu cầu.

Viết lại xong, bạn còn phát hiện ra một điều mà câu lệnh cũ che khuất: mỗi năm chỉ có **11** tháng trong `dt_thang`, vì tháng 8/2024 và tháng 3/2025 không có đơn nào, nên không có nhóm. Mức trung bình ở đây là trung bình của những tháng **có bán hàng**, chứ không phải của cả 12 tháng. Đây có thể đúng hoặc sai ý người hỏi; ở bài I49, bạn sẽ dùng bảng `months` để đưa cả những tháng doanh thu bằng 0 vào phép tính.

## Bài 3. Sửa báo cáo sản phẩm

Báo cáo "số đánh giá và số chiếc đã bán của mỗi sản phẩm" của đồng nghiệp cũ là câu lệnh bạn đã phân tích ở bài I09:

```sql
SELECT p.product_id,
       COUNT(r.review_id) AS so_danh_gia,
       SUM(oi.quantity) AS so_chiec
FROM products p
JOIN reviews r      ON r.product_id = p.product_id
JOIN order_items oi ON oi.product_id = p.product_id
GROUP BY p.product_id
ORDER BY p.product_id;
```

Nó có hai lỗi: các con số bị nhân chéo (sản phẩm 8 có 15 đánh giá và 18 chiếc, thay vì 3 và 6), và những sản phẩm thiếu một trong hai loại dữ liệu bị mất hẳn. Hãy viết lại để có **mọi** sản phẩm, với số đánh giá và số chiếc đã bán đúng: `product_id`, `product_name`, `so_danh_gia`, `so_chiec`. Sắp theo `product_id`.

Gợi ý: tổng hợp `reviews` theo sản phẩm trong một CTE, tổng hợp `order_items` theo sản phẩm trong một CTE khác. Sau khi tổng hợp, mỗi CTE chỉ còn **một dòng cho mỗi sản phẩm**, nên nối chúng vào `products` không thể nhân dòng được nữa.

**Lời giải**

```sql
WITH danh_gia AS (
    SELECT product_id, COUNT(*) AS so_danh_gia
    FROM reviews
    GROUP BY product_id
),
ban_hang AS (
    SELECT product_id, SUM(quantity) AS so_chiec
    FROM order_items
    GROUP BY product_id
)
SELECT p.product_id, p.product_name, dg.so_danh_gia, bh.so_chiec
FROM products p
LEFT JOIN danh_gia dg ON dg.product_id = p.product_id
LEFT JOIN ban_hang bh ON bh.product_id = p.product_id
ORDER BY p.product_id;
```

**Kết quả:**

| product_id | product_name | so_danh_gia | so_chiec |
|---|---|---|---|
| 1 | Áo thun nam basic | 2 | 9 |
| 2 | Áo sơ mi nữ | 1 | 5 |
| 3 | Áo khoác gió | NULL | 4 |
| 4 | Quần jean nam | 2 | 5 |
| 5 | Quần short thể thao | NULL | 4 |
| 6 | Điện thoại Nova 5 | 3 | 5 |
| 7 | Điện thoại Nova 5 Pro | 1 | 3 |
| 8 | Tai nghe Bluetooth Q2 | 3 | 6 |
| 9 | Hộp đựng tai nghe | NULL | 3 |
| 10 | Sạc nhanh 20W | NULL | 4 |

*… và 10 dòng nữa*

Sản phẩm 8 giờ có đúng 3 đánh giá và 6 chiếc. Hãy kiểm tra chéo: cột `so_danh_gia` cộng lại được 20, đúng bằng số dòng của bảng `reviews`, còn cột `so_chiec` cộng lại được 83, đúng bằng tổng `quantity` của bảng `order_items`. Báo cáo cũng có đủ 20 sản phẩm nhờ `LEFT JOIN`; những sản phẩm chưa có đánh giá hay chưa bán được chiếc nào hiện `NULL` ở cột tương ứng, và bài I33 sẽ chỉ bạn cách đổi chúng thành 0.

## Bài 4. Sửa hồ sơ mua hàng của khách

Báo cáo thứ hai cho biết, với mỗi khách, số đơn, tổng tiền và tổng số chiếc đã mua. Theo báo cáo này, khách 4 có 10 đơn và chi 44630, trong khi thực tế khách này chỉ có 4 đơn với tổng tiền 10570:

```sql
SELECT c.customer_id,
       COUNT(o.order_id) AS so_don,
       SUM(o.total_amount) AS tong_tien,
       SUM(oi.quantity) AS so_chiec
FROM customers c
JOIN orders o       ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

Hãy viết lại cho đúng, với mỗi khách **đã từng đặt hàng**: `customer_id`, `full_name`, `so_don`, `tong_tien`, `so_chiec`. Sắp theo `customer_id`.

Gợi ý: số đơn và tổng tiền là thông tin của **đơn hàng**, nên tính từ `orders`; số chiếc là thông tin của **dòng hàng**, nên tính từ `order_items`. Mỗi loại thông tin là một CTE, tổng hợp theo khách.

**Lời giải**

```sql
WITH don_hang AS (
    SELECT customer_id, COUNT(*) AS so_don, SUM(total_amount) AS tong_tien
    FROM orders
    GROUP BY customer_id
),
dong_hang AS (
    SELECT o.customer_id, SUM(oi.quantity) AS so_chiec
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    GROUP BY o.customer_id
)
SELECT c.customer_id, c.full_name, dh.so_don, dh.tong_tien, dg.so_chiec
FROM customers c
JOIN don_hang dh  ON dh.customer_id = c.customer_id
JOIN dong_hang dg ON dg.customer_id = c.customer_id
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name | so_don | tong_tien | so_chiec |
|---|---|---|---|---|
| 1 | Nguyễn Văn An | 5 | 5890 | 10 |
| 2 | trần thị bình | 4 | 7870 | 11 |
| 3 |   Lê Văn Cường | 4 | 4220 | 8 |
| 4 | PHẠM THỊ DUNG  | 4 | 10570 | 17 |
| 5 | Hoàng  Minh Đức | 3 | 2430 | 3 |
| 6 | Vũ Thị Em | 4 | 14310 | 7 |

*… và 5 dòng nữa*

Khách 4 giờ có đúng 4 đơn, tổng tiền 10570 và 17 chiếc. Để ý cột `so_chiec`: nó vốn đã đúng ngay cả trong báo cáo cũ, vì `quantity` là thông tin của dòng hàng, và mỗi dòng hàng chỉ xuất hiện một lần. Chỉ những cột thuộc phía "một", như số đơn và tổng tiền, mới bị nhân lên. Đó là quy tắc đáng nhớ nhất của bài này: **mỗi con số hãy tính ở đúng bảng mà nó thuộc về, rồi mới nối các kết quả lại với nhau**.

Bạn đã hoàn thành chương Subquery & CTE. Từ đây, mỗi khi gặp một câu hỏi nhiều bước, hãy chia nó thành từng CTE nhỏ, đặt cho mỗi CTE một cái tên rõ nghĩa, và kiểm tra từng bước trước khi ghép lại.
