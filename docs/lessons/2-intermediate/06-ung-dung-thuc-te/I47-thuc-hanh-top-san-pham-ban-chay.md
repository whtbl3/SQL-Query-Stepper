# Thực hành: Top sản phẩm bán chạy

Bộ phận mua hàng đang lên kế hoạch nhập hàng cho năm mới. Họ cần hiểu rõ bức tranh bán hàng của từng sản phẩm: sản phẩm nào mang lại nhiều doanh thu nhất, doanh thu có tập trung vào một vài sản phẩm hay không, thứ hạng các sản phẩm đã thay đổi thế nào giữa hai năm, và khách thường mua những sản phẩm nào cùng nhau.

Mỗi bài dưới đây là một câu hỏi thật, không kèm gợi ý về cú pháp trong đề bài. Hãy áp dụng quy trình bốn bước của bài I45: xác định mỗi dòng của kết quả là gì, tìm dữ liệu, xây từng bước bằng CTE, rồi kiểm tra. Trong cả bài, doanh thu được tính từ dòng hàng của những đơn không bị hủy.

## Bài 1. Bảng xếp hạng doanh thu

Lập bảng xếp hạng **mọi** sản phẩm theo doanh thu, kể cả sản phẩm chưa bán được: `product_name`, `category_name`, số chiếc đã bán (`so_luong`), doanh thu (`doanh_thu`) và hạng (`hang`). Sản phẩm chưa bán có số lượng và doanh thu bằng 0. Đồng doanh thu thì đồng hạng. Sắp theo hạng, rồi theo tên sản phẩm.

Gợi ý: độ chi tiết là mỗi sản phẩm một dòng. Tính doanh số trong một CTE, rồi nối vào `products` sao cho không mất sản phẩm nào.

**Lời giải**

```sql
WITH ban_hang AS (
    SELECT oi.product_id,
           SUM(oi.quantity) AS so_luong,
           SUM(oi.quantity * oi.unit_price) AS doanh_thu
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status <> 'cancelled'
    GROUP BY oi.product_id
)
SELECT p.product_name, cat.category_name,
       COALESCE(bh.so_luong, 0) AS so_luong,
       COALESCE(bh.doanh_thu, 0) AS doanh_thu,
       RANK() OVER (ORDER BY COALESCE(bh.doanh_thu, 0) DESC) AS hang
FROM products p
JOIN categories cat ON cat.category_id = p.category_id
LEFT JOIN ban_hang bh ON bh.product_id = p.product_id
ORDER BY hang, p.product_name;
```

**Kết quả:**

| product_name | category_name | so_luong | doanh_thu | hang |
|---|---|---|---|---|
| Điện thoại Nova 5 | Điện thoại | 5 | 29950 | 1 |
| Điện thoại Nova 5 Pro | Điện thoại | 2 | 17980 | 2 |
| Nồi chiên không dầu | Nhà bếp | 4 | 7560 | 3 |
| Tai nghe Bluetooth Q2 | Phụ kiện điện tử | 6 | 3900 | 4 |
| Máy xay sinh tố | Nhà bếp | 3 | 2970 | 5 |
| Tai nghe chụp tai Studio | Phụ kiện điện tử | 2 | 2580 | 6 |
| Quần jean nam | Quần | 5 | 2100 | 7 |
| Áo sơ mi nữ | Áo | 5 | 1600 | 8 |
| Bình giữ nhiệt 500ml | Nhà bếp | 7 | 1540 | 9 |
| Áo khoác gió | Áo | 3 | 1350 | 10 |
| Áo thun nam basic | Áo | 9 | 1350 | 10 |
| Bộ dao nhà bếp | Nhà bếp | 2 | 1300 | 12 |

*… và 8 dòng nữa*

Hai chiếc điện thoại đứng đầu, dù số chiếc bán được không nhiều. Ngược lại, "Áo thun nam basic" bán nhiều chiếc nhất (9 chiếc) nhưng chỉ đứng hạng 10 về doanh thu, đồng hạng với "Áo khoác gió". Hai sản phẩm chưa bán được đồng hạng 19. Để ý biểu thức trong `RANK` dùng `COALESCE(bh.doanh_thu, 0)`: nếu xếp hạng trên `bh.doanh_thu`, vốn là `NULL` với sản phẩm chưa bán, vị trí của chúng sẽ phụ thuộc vào cách mỗi hệ sắp xếp `NULL`.

## Bài 2. Doanh thu có tập trung không?

Một quy luật thường thấy trong kinh doanh là "quy tắc 80/20": một phần nhỏ sản phẩm tạo ra phần lớn doanh thu. Điều đó có đúng với cửa hàng không? Với các sản phẩm **đã bán được**, sắp theo doanh thu giảm dần, hiển thị `product_name`, `doanh_thu`, tỷ trọng trong tổng doanh thu (`ty_trong`) và tỷ trọng lũy kế (`ty_trong_luy_ke`), cả hai là phần trăm, một chữ số thập phân. Cần bao nhiêu sản phẩm để đạt 80% doanh thu?

Gợi ý: tỷ trọng lũy kế là một tổng lũy kế của doanh thu, chia cho tổng doanh thu. Cả hai đều là window function, tính trên cùng một CTE. Đồng doanh thu thì xếp theo `product_id` để lũy kế tăng từng dòng.

**Lời giải**

```sql
WITH ban_hang AS (
    SELECT oi.product_id, SUM(oi.quantity * oi.unit_price) AS doanh_thu
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status <> 'cancelled'
    GROUP BY oi.product_id
),
luy_ke AS (
    SELECT p.product_name, bh.doanh_thu,
           SUM(bh.doanh_thu) OVER (ORDER BY bh.doanh_thu DESC, p.product_id
                                   ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS dt_luy_ke,
           SUM(bh.doanh_thu) OVER () AS tong
    FROM ban_hang bh
    JOIN products p ON p.product_id = bh.product_id
)
SELECT product_name, doanh_thu,
       ROUND(100.0 * doanh_thu / tong, 1) AS ty_trong,
       ROUND(100.0 * dt_luy_ke / tong, 1) AS ty_trong_luy_ke
FROM luy_ke
ORDER BY dt_luy_ke;
```

**Kết quả:**

| product_name | doanh_thu | ty_trong | ty_trong_luy_ke |
|---|---|---|---|
| Điện thoại Nova 5 | 29950 | 38.1 | 38.1 |
| Điện thoại Nova 5 Pro | 17980 | 22.9 | 61.0 |
| Nồi chiên không dầu | 7560 | 9.6 | 70.6 |
| Tai nghe Bluetooth Q2 | 3900 | 5.0 | 75.6 |
| Máy xay sinh tố | 2970 | 3.8 | 79.3 |
| Tai nghe chụp tai Studio | 2580 | 3.3 | 82.6 |
| Quần jean nam | 2100 | 2.7 | 85.3 |
| Áo sơ mi nữ | 1600 | 2.0 | 87.3 |

*… và 10 dòng nữa*

Chỉ hai chiếc điện thoại đã chiếm 61% doanh thu, và 6 trên 18 sản phẩm, tức một phần ba, đủ để vượt mốc 80%. Hai window function trong cùng một CTE có hai cửa sổ khác nhau: `OVER (ORDER BY … ROWS …)` cho lũy kế, `OVER ()` cho tổng. Đây là cách viết gọn gàng nhất cho phân tích Pareto. Với bộ phận mua hàng, kết luận rất rõ: đừng bao giờ để hết hàng điện thoại.

## Bài 3. Thứ hạng thay đổi thế nào?

Với 5 sản phẩm có doanh thu cao nhất năm 2025, hiển thị `product_name`, doanh thu năm 2025 (`dt_2025`), hạng năm 2025 (`hang_2025`), hạng năm 2024 (`hang_2024`) và số bậc thay đổi (`thay_doi`, dương nghĩa là tăng hạng). Sản phẩm không bán được năm 2024 có hạng năm 2024 là `NULL`. Sắp theo hạng năm 2025.

Gợi ý: một CTE có độ chi tiết là (sản phẩm, năm), một CTE xếp hạng trong từng năm. Rồi đặt hạng của hai năm cạnh nhau bằng cách nối CTE xếp hạng với chính nó, theo sản phẩm. Kiểu nối nào giữ được sản phẩm không có mặt trong năm 2024?

**Lời giải**

```sql
WITH ban_hang AS (
    SELECT oi.product_id, EXTRACT(YEAR FROM o.order_date) AS nam,
           SUM(oi.quantity * oi.unit_price) AS doanh_thu
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id
    WHERE o.status <> 'cancelled'
    GROUP BY oi.product_id, EXTRACT(YEAR FROM o.order_date)
),
xep_hang AS (
    SELECT product_id, nam, doanh_thu,
           RANK() OVER (PARTITION BY nam ORDER BY doanh_thu DESC) AS hang
    FROM ban_hang
)
SELECT p.product_name,
       x25.doanh_thu AS dt_2025,
       x25.hang AS hang_2025,
       x24.hang AS hang_2024,
       x24.hang - x25.hang AS thay_doi
FROM xep_hang x25
JOIN products p ON p.product_id = x25.product_id
LEFT JOIN xep_hang x24 ON x24.product_id = x25.product_id AND x24.nam = 2024
WHERE x25.nam = 2025 AND x25.hang <= 5
ORDER BY x25.hang, p.product_name;
```

**Kết quả:**

| product_name | dt_2025 | hang_2025 | hang_2024 | thay_doi |
|---|---|---|---|---|
| Điện thoại Nova 5 | 11980 | 1 | 1 | 0 |
| Điện thoại Nova 5 Pro | 8990 | 2 | 2 | 0 |
| Nồi chiên không dầu | 3780 | 3 | 3 | 0 |
| Tai nghe chụp tai Studio | 2580 | 4 | NULL | NULL |
| Tai nghe Bluetooth Q2 | 1300 | 5 | 4 | -1 |

Ba vị trí đầu không đổi. "Tai nghe chụp tai Studio" là gương mặt mới: không bán được chiếc nào năm 2024, nhưng vào thẳng hạng 4 năm 2025. Bài này gom nhiều kỹ thuật: `RANK` theo từng năm, self join trên một CTE, và điều kiện `x24.nam = 2024` đặt trong `ON` để `LEFT JOIN` giữ được sản phẩm mới, đúng bài học của I05. Nếu đặt điều kiện đó ở `WHERE`, sản phẩm mới sẽ biến mất.

## Bài 4. Sản phẩm thường được mua cùng nhau

Để gợi ý "khách mua sản phẩm này cũng thường mua…", bộ phận mua hàng muốn biết những **cặp sản phẩm** xuất hiện cùng nhau trong ít nhất 2 đơn không bị hủy. Hiển thị `san_pham_1`, `san_pham_2` và số đơn chứa cả hai (`so_don`). Mỗi cặp chỉ xuất hiện một lần. Sắp `so_don` giảm dần, rồi theo tên hai sản phẩm.

Gợi ý: hai dòng hàng thuộc cùng một đơn tạo thành một cặp. Đây là một self join trên `order_items`, giống bài ghép cặp đồng nghiệp ở I14. Làm thế nào để mỗi cặp chỉ xuất hiện một lần, và không sản phẩm nào ghép với chính nó?

**Lời giải**

```sql
SELECT pa.product_name AS san_pham_1,
       pb.product_name AS san_pham_2,
       COUNT(*) AS so_don
FROM order_items a
JOIN order_items b ON a.order_id = b.order_id
                  AND a.product_id < b.product_id
JOIN orders o    ON o.order_id = a.order_id
JOIN products pa ON pa.product_id = a.product_id
JOIN products pb ON pb.product_id = b.product_id
WHERE o.status <> 'cancelled'
GROUP BY pa.product_name, pb.product_name
HAVING COUNT(*) >= 2
ORDER BY so_don DESC, san_pham_1, san_pham_2;
```

**Kết quả:**

| san_pham_1 | san_pham_2 | so_don |
|---|---|---|
| Bộ dao nhà bếp | Bình giữ nhiệt 500ml | 2 |
| Sạc nhanh 20W | Cáp sạc USB-C | 2 |
| Tai nghe Bluetooth Q2 | Cáp sạc USB-C | 2 |
| Tai nghe Bluetooth Q2 | Ốp lưng điện thoại | 2 |
| Áo sơ mi nữ | Áo khoác gió | 2 |
| Điện thoại Nova 5 | Sạc nhanh 20W | 2 |
| Điện thoại Nova 5 | Ốp lưng điện thoại | 2 |

Có 7 cặp, và nhiều cặp rất "hợp lý": điện thoại đi kèm sạc nhanh và ốp lưng, tai nghe đi kèm cáp sạc. Điều kiện `a.product_id < b.product_id` làm hai việc như ở bài I14: loại cặp một sản phẩm với chính nó, và giữ mỗi cặp một lần. Vì bảng `order_items` có khóa chính là (`order_id`, `product_id`), mỗi sản phẩm xuất hiện tối đa một lần trong một đơn, nên `COUNT(*)` ở đây đếm đúng số đơn chứa cả hai sản phẩm. Kiểu phân tích này có tên là **phân tích giỏ hàng**, và là nền tảng của những gợi ý "mua kèm" mà bạn thấy trên mọi trang thương mại điện tử.

Bốn câu hỏi, bốn cách nhìn khác nhau vào cùng một bảng `order_items`. Khi đã quen với quy trình bốn bước, bạn sẽ thấy hầu hết các câu hỏi kinh doanh đều có thể được chia nhỏ thành những bước mà bạn đã biết cách làm.
