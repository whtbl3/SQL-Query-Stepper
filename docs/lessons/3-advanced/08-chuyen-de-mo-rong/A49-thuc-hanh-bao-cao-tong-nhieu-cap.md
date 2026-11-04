# Thực hành: Báo cáo tổng nhiều cấp

Cuộc họp tổng kết năm của ban giám đốc cần một bộ báo cáo doanh thu theo đúng thứ bậc của doanh nghiệp: từ tổng cộng, xuống từng mảng kinh doanh, từng nhóm sản phẩm, tới từng sản phẩm; và theo thời gian, từ cả hai năm xuống từng quý. Mỗi con số tổng phải khớp tuyệt đối với các con số chi tiết bên dưới nó, và người đọc phải nhận ra ngay một dòng là chi tiết hay là tổng.

Trong bài này, bạn sẽ dựng bộ báo cáo đó bằng `ROLLUP`, `CUBE` và hàm `GROUPING()` của bài A41 và A42. Mọi báo cáo chỉ tính các đơn đã giao.

## Bài 1. Báo cáo ba cấp sản phẩm

Lập báo cáo doanh thu theo ba cấp: nhóm cha, nhóm sản phẩm, sản phẩm. Thêm cột `loai_dong` cho biết mỗi dòng là `'Sản phẩm'`, `'Tổng nhóm'`, `'Tổng nhóm cha'` hay `'Tổng cộng'`. Sắp xếp sao cho mỗi dòng tổng đứng ngay sau các dòng mà nó tổng hợp, và trong mỗi nhóm, sản phẩm có doanh thu cao đứng trước.

Gợi ý: với `ROLLUP` ba cột, tổng `GROUPING()` của ba cột cho biết dòng đang ở cấp nào: 0 là chi tiết, 3 là tổng cộng. Sắp xếp theo từng cặp `GROUPING(cột), cột`, từ cấp cao xuống cấp thấp.

**Lời giải**

```sql
SELECT CASE GROUPING(cha.category_name) + GROUPING(con.category_name)
            + GROUPING(p.product_name)
            WHEN 0 THEN 'Sản phẩm'
            WHEN 1 THEN 'Tổng nhóm'
            WHEN 2 THEN 'Tổng nhóm cha'
            ELSE 'Tổng cộng'
       END AS loai_dong,
       cha.category_name AS nhom_cha,
       con.category_name AS nhom,
       p.product_name AS san_pham,
       SUM(oi.quantity * oi.unit_price) AS doanh_thu
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
JOIN categories con ON con.category_id = p.category_id
JOIN categories cha ON cha.category_id = con.parent_id
WHERE o.status = 'delivered'
GROUP BY ROLLUP (cha.category_name, con.category_name, p.product_name)
ORDER BY GROUPING(cha.category_name), cha.category_name,
         GROUPING(con.category_name), con.category_name,
         GROUPING(p.product_name), doanh_thu DESC;
```

**Kết quả:**

| loai_dong | nhom_cha | nhom | san_pham | doanh_thu |
|---|---|---|---|---|
| Sản phẩm | Gia dụng | Nhà bếp | Nồi chiên không dầu | 7560 |
| Sản phẩm | Gia dụng | Nhà bếp | Máy xay sinh tố | 2970 |
| Sản phẩm | Gia dụng | Nhà bếp | Bộ dao nhà bếp | 1300 |
| Sản phẩm | Gia dụng | Nhà bếp | Chảo chống dính 26cm | 1280 |
| Sản phẩm | Gia dụng | Nhà bếp | Bình giữ nhiệt 500ml | 880 |
| Tổng nhóm | Gia dụng | Nhà bếp | NULL | 13990 |
| Tổng nhóm cha | Gia dụng | NULL | NULL | 13990 |
| Sản phẩm | Thời trang | Quần | Quần jean nam | 1680 |
| Sản phẩm | Thời trang | Quần | Quần short thể thao | 540 |
| Tổng nhóm | Thời trang | Quần | NULL | 2220 |
| Sản phẩm | Thời trang | Áo | Áo sơ mi nữ | 1280 |
| Sản phẩm | Thời trang | Áo | Áo thun nam basic | 1200 |
| Sản phẩm | Thời trang | Áo | Áo khoác gió | 900 |
| Tổng nhóm | Thời trang | Áo | NULL | 3380 |
| Tổng nhóm cha | Thời trang | NULL | NULL | 5600 |
| Sản phẩm | Điện tử | Phụ kiện điện tử | Tai nghe Bluetooth Q2 | 3900 |
| Sản phẩm | Điện tử | Phụ kiện điện tử | Tai nghe chụp tai Studio | 2580 |
| Sản phẩm | Điện tử | Phụ kiện điện tử | Sạc nhanh 20W | 1000 |
| Sản phẩm | Điện tử | Phụ kiện điện tử | Ốp lưng điện thoại | 600 |
| Sản phẩm | Điện tử | Phụ kiện điện tử | Cáp sạc USB-C | 540 |
| Sản phẩm | Điện tử | Phụ kiện điện tử | Hộp đựng tai nghe | 270 |
| Tổng nhóm | Điện tử | Phụ kiện điện tử | NULL | 8890 |
| Sản phẩm | Điện tử | Điện thoại | Điện thoại Nova 5 | 23960 |
| Sản phẩm | Điện tử | Điện thoại | Điện thoại Nova 5 Pro | 17980 |
| Tổng nhóm | Điện tử | Điện thoại | NULL | 41940 |
| Tổng nhóm cha | Điện tử | NULL | NULL | 50830 |
| Tổng cộng | NULL | NULL | NULL | 70420 |

Hai mươi bảy dòng: 18 sản phẩm có doanh thu, 5 dòng tổng nhóm, 3 dòng tổng nhóm cha và 1 dòng tổng cộng. Ở mỗi cấp, dòng tổng đứng ngay sau những gì nó cộng lại, nhờ cặp `GROUPING(cột), cột` trong `ORDER BY`: các dòng có `GROUPING` bằng 0 của một nhánh đứng trước dòng tổng của nhánh đó. Điện thoại Nova 5 một mình mang về 23960, hơn cả mảng Gia dụng và Thời trang cộng lại.

## Bài 2. Chỉ giữ các dòng tổng

Ban giám đốc không cần xem từng sản phẩm trong buổi họp, chỉ cần các dòng tổng. Hãy viết lại báo cáo Bài 1 sao cho chỉ còn các dòng tổng nhóm, tổng nhóm cha và tổng cộng, mà không bỏ cột `p.product_name` ra khỏi `ROLLUP`.

Gợi ý: điều kiện trên `GROUPING()` là điều kiện trên kết quả gộp nhóm, nên đặt trong `HAVING`.

**Lời giải**

```sql
SELECT CASE GROUPING(cha.category_name) + GROUPING(con.category_name)
            + GROUPING(p.product_name)
            WHEN 1 THEN 'Tổng nhóm'
            WHEN 2 THEN 'Tổng nhóm cha'
            ELSE 'Tổng cộng'
       END AS loai_dong,
       cha.category_name AS nhom_cha,
       con.category_name AS nhom,
       SUM(oi.quantity * oi.unit_price) AS doanh_thu
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
JOIN categories con ON con.category_id = p.category_id
JOIN categories cha ON cha.category_id = con.parent_id
WHERE o.status = 'delivered'
GROUP BY ROLLUP (cha.category_name, con.category_name, p.product_name)
HAVING GROUPING(p.product_name) = 1
ORDER BY GROUPING(cha.category_name), cha.category_name,
         GROUPING(con.category_name), con.category_name;
```

**Kết quả:**

| loai_dong | nhom_cha | nhom | doanh_thu |
|---|---|---|---|
| Tổng nhóm | Gia dụng | Nhà bếp | 13990 |
| Tổng nhóm cha | Gia dụng | NULL | 13990 |
| Tổng nhóm | Thời trang | Quần | 2220 |
| Tổng nhóm | Thời trang | Áo | 3380 |
| Tổng nhóm cha | Thời trang | NULL | 5600 |
| Tổng nhóm | Điện tử | Phụ kiện điện tử | 8890 |
| Tổng nhóm | Điện tử | Điện thoại | 41940 |
| Tổng nhóm cha | Điện tử | NULL | 50830 |
| Tổng cộng | NULL | NULL | 70420 |

Chín dòng tổng, đúng bằng 27 trừ đi 18 dòng sản phẩm. Ở đây, cách viết ngắn hơn là bỏ hẳn `p.product_name` khỏi `ROLLUP`; nhưng `HAVING` với `GROUPING()` cho phép **cùng một** câu truy vấn phục vụ nhiều mức chi tiết, chỉ bằng cách đổi điều kiện, chẳng hạn khi câu truy vấn nằm trong một view dùng chung cho nhiều báo cáo.

## Bài 3. Tỷ trọng của từng nhóm

Với báo cáo hai cấp, nhóm cha và nhóm sản phẩm, hãy thêm cột `ty_trong`: phần trăm doanh thu của dòng đó trên tổng doanh thu, làm tròn một chữ số thập phân. Dòng tổng cộng phải ghi đúng 100.

Gợi ý: tổng doanh thu là một giá trị duy nhất, lấy bằng một truy vấn con vô hướng; nhân với `100.0` trước khi chia, như ở bài B26.

**Lời giải**

```sql
SELECT CASE WHEN GROUPING(cha.category_name) = 1 THEN 'Tổng cộng'
            ELSE cha.category_name
       END AS nhom_cha,
       CASE WHEN GROUPING(cha.category_name) = 1 THEN NULL
            WHEN GROUPING(con.category_name) = 1 THEN '(cả nhóm cha)'
            ELSE con.category_name
       END AS nhom,
       SUM(oi.quantity * oi.unit_price) AS doanh_thu,
       ROUND(100.0 * SUM(oi.quantity * oi.unit_price)
             / (SELECT SUM(total_amount) FROM orders WHERE status = 'delivered'), 1) AS ty_trong
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
JOIN categories con ON con.category_id = p.category_id
JOIN categories cha ON cha.category_id = con.parent_id
WHERE o.status = 'delivered'
GROUP BY ROLLUP (cha.category_name, con.category_name)
ORDER BY GROUPING(cha.category_name), cha.category_name,
         GROUPING(con.category_name), con.category_name;
```

**Kết quả:**

| nhom_cha | nhom | doanh_thu | ty_trong |
|---|---|---|---|
| Gia dụng | Nhà bếp | 13990 | 19.9 |
| Gia dụng | (cả nhóm cha) | 13990 | 19.9 |
| Thời trang | Quần | 2220 | 3.2 |
| Thời trang | Áo | 3380 | 4.8 |
| Thời trang | (cả nhóm cha) | 5600 | 8.0 |
| Điện tử | Phụ kiện điện tử | 8890 | 12.6 |
| Điện tử | Điện thoại | 41940 | 59.6 |
| Điện tử | (cả nhóm cha) | 50830 | 72.2 |
| Tổng cộng | NULL | 70420 | 100.0 |

Mảng Điện tử chiếm 72.2% doanh thu, riêng nhóm Điện thoại 59.6%. Dòng tổng cộng ghi đúng 100.0, một phép kiểm tra miễn phí: nó chỉ đúng khi tổng của các dòng hàng khớp với tổng tiền của các đơn đã giao, điều mà bạn đã đối soát ở bài A35. Nếu một ngày dòng này ghi 99.7, dữ liệu đang có vấn đề.

## Bài 4. Bảng tổng hợp theo thời gian

Lập bảng doanh thu theo năm và quý với **đủ** các loại tổng: theo năm, theo quý của cả hai năm, và tổng cộng. Thêm cột `cap` cho biết số chiều đã được cuộn lại (0, 1 hay 2). Quý nào mạnh nhất khi cộng cả hai năm, và quý đó có mạnh nhất trong từng năm không?

Gợi ý: `CUBE` của hai biểu thức; `cap` là tổng `GROUPING()` của chúng.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       EXTRACT(QUARTER FROM order_date) AS quy,
       SUM(total_amount) AS doanh_thu,
       GROUPING(EXTRACT(YEAR FROM order_date))
         + GROUPING(EXTRACT(QUARTER FROM order_date)) AS cap
FROM orders
WHERE status = 'delivered'
GROUP BY CUBE (EXTRACT(YEAR FROM order_date), EXTRACT(QUARTER FROM order_date))
ORDER BY GROUPING(EXTRACT(YEAR FROM order_date)), nam,
         GROUPING(EXTRACT(QUARTER FROM order_date)), quy;
```

**Kết quả:**

| nam | quy | doanh_thu | cap |
|---|---|---|---|
| 2024 | 1 | 17270 | 0 |
| 2024 | 2 | 11490 | 0 |
| 2024 | 3 | 4040 | 0 |
| 2024 | 4 | 9150 | 0 |
| 2024 | NULL | 41950 | 1 |
| 2025 | 1 | 2830 | 0 |
| 2025 | 2 | 4660 | 0 |
| 2025 | 3 | 7050 | 0 |
| 2025 | 4 | 13930 | 0 |
| 2025 | NULL | 28470 | 1 |
| NULL | 1 | 20100 | 1 |
| NULL | 2 | 16150 | 1 |
| NULL | 3 | 11090 | 1 |
| NULL | 4 | 23080 | 1 |
| NULL | NULL | 70420 | 2 |

Cộng cả hai năm, quý 4 mạnh nhất với 23080. Nhưng nhìn từng năm, câu chuyện khác hẳn: năm 2024, quý 1 dẫn đầu với 17270; chỉ năm 2025 mới có quý 4 dẫn đầu, với 13930. Đó là lý do một bảng tổng hợp đầy đủ cần cả hai loại dòng tổng: các dòng `cap` bằng 1 theo quý cho bức tranh chung, còn các dòng chi tiết cho thấy bức tranh đó được tạo nên thế nào. Mười lăm dòng: 8 dòng chi tiết, 2 dòng tổng theo năm, 4 dòng tổng theo quý, 1 dòng tổng cộng.

Bốn báo cáo, một nguyên tắc: mọi dòng tổng được tính từ cùng một lần đọc dữ liệu, nên chúng không bao giờ lệch nhau, và `GROUPING()` cho người đọc biết chính xác mình đang nhìn vào cấp nào. Bài cuối cùng của khóa học sẽ ghép mọi thứ bạn đã học thành một dự án hoàn chỉnh.
