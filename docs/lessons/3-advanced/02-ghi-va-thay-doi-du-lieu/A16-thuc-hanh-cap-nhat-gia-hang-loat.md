# Thực hành: Cập nhật giá hàng loạt

Đầu năm 2026, cửa hàng điều chỉnh giá: nhóm Thời trang tăng đồng loạt 8%, nhóm Điện tử tăng theo bậc. Ban Giám đốc đặt ra một yêu cầu quan trọng: **mọi lần đổi giá phải được ghi lại**, gồm giá cũ, giá mới, ngày áp dụng và lý do, để sau này có thể tra cứu, báo cáo, và nếu cần, hoàn tác.

Bảng `products` chỉ giữ giá **hiện tại**; một khi giá đã bị sửa, giá cũ biến mất. Vì vậy, quy trình đổi giá an toàn luôn có hai bước: ghi lịch sử **trước**, rồi mới sửa giá. Cả hai bước phải chọn **đúng cùng một tập** sản phẩm, nên bạn sẽ viết cùng một điều kiện `WHERE` hai lần, và kiểm tra rằng số dòng của hai bước khớp nhau.

## Chuẩn bị dữ liệu

```sql
CREATE TABLE lich_su_gia (
    product_id    INTEGER REFERENCES products (product_id),
    ngay_ap_dung  DATE,
    gia_cu        INTEGER,
    gia_moi       INTEGER,
    ly_do         VARCHAR,
    PRIMARY KEY (product_id, ngay_ap_dung)
);
```

Khóa chính (`product_id`, `ngay_ap_dung`) bảo đảm mỗi sản phẩm chỉ có một lần đổi giá trong một ngày, và nhờ đó, một quy trình lỡ chạy hai lần trong cùng ngày sẽ bị chặn lại ngay ở bước ghi lịch sử.

## Bài 1. Tăng giá nhóm Thời trang

Tăng giá 8% (làm tròn đến hàng đơn vị) cho mọi sản phẩm **đã có giá** thuộc nhóm Thời trang, tức các danh mục con của danh mục 1. Ngày áp dụng là 10/01/2026, lý do là "Tăng giá thời trang". Ghi lịch sử trước, rồi sửa giá, rồi kiểm tra.

Gợi ý: điều kiện chọn sản phẩm cần một truy vấn con trên `categories`. Câu ghi lịch sử là một `INSERT … SELECT`, tính giá mới bằng đúng biểu thức sẽ dùng trong `UPDATE`.

**Lời giải**

```sql
INSERT INTO lich_su_gia (product_id, ngay_ap_dung, gia_cu, gia_moi, ly_do)
SELECT product_id, DATE '2026-01-10', price, ROUND(price * 1.08), 'Tăng giá thời trang'
FROM products
WHERE category_id IN (SELECT category_id FROM categories WHERE parent_id = 1)
  AND price IS NOT NULL;
```

✓ Lệnh chạy thành công · 5 dòng bị ảnh hưởng.

```sql
UPDATE products
SET price = ROUND(price * 1.08)
WHERE category_id IN (SELECT category_id FROM categories WHERE parent_id = 1)
  AND price IS NOT NULL;
```

✓ Lệnh chạy thành công · 5 dòng bị ảnh hưởng.

```sql
SELECT l.product_id, p.product_name, l.gia_cu, l.gia_moi, p.price AS gia_hien_tai
FROM lich_su_gia l
JOIN products p ON p.product_id = l.product_id
ORDER BY l.product_id;
```

**Kết quả:**

| product_id | product_name | gia_cu | gia_moi | gia_hien_tai |
|---|---|---|---|---|
| 1 | Áo thun nam basic | 150 | 162 | 162 |
| 2 | Áo sơ mi nữ | 320 | 346 | 346 |
| 3 | Áo khoác gió | 450 | 486 | 486 |
| 4 | Quần jean nam | 420 | 454 | 454 |
| 5 | Quần short thể thao | 180 | 194 | 194 |

Cả hai câu lệnh đều báo "5 dòng bị ảnh hưởng", và cột `gia_moi` trong lịch sử khớp với `gia_hien_tai` của từng sản phẩm. Điều kiện `price IS NOT NULL` loại "Áo len cổ lọ" khỏi cả hai bước: tăng giá một sản phẩm chưa có giá là vô nghĩa, và một dòng lịch sử với giá cũ `NULL` cũng chẳng giúp ích gì. Nếu điều kiện này chỉ có ở một trong hai câu lệnh, số dòng của hai bước sẽ lệch nhau, và đó là dấu hiệu bạn cần dừng lại kiểm tra.

## Bài 2. Điều chỉnh nhóm Điện tử theo bậc

Với nhóm Điện tử (các danh mục con của danh mục 2), cùng ngày 10/01/2026, lý do "Điều chỉnh điện tử": sản phẩm dưới 500 tăng 10%, sản phẩm từ 500 đến 3000 tăng 5%, còn sản phẩm trên 3000 giữ nguyên giá, và **không** ghi lịch sử cho chúng. Ghi lịch sử, sửa giá, rồi kiểm tra.

Gợi ý: một biểu thức `CASE`, dùng giống hệt nhau trong cả hai bước, như ở bài A11. Những sản phẩm giữ nguyên giá nên được loại ngay từ `WHERE`, để không xuất hiện trong lịch sử.

**Lời giải**

```sql
INSERT INTO lich_su_gia (product_id, ngay_ap_dung, gia_cu, gia_moi, ly_do)
SELECT product_id, DATE '2026-01-10', price,
       CASE WHEN price < 500 THEN ROUND(price * 1.1)
            ELSE ROUND(price * 1.05)
       END,
       'Điều chỉnh điện tử'
FROM products
WHERE category_id IN (SELECT category_id FROM categories WHERE parent_id = 2)
  AND price <= 3000;
```

✓ Lệnh chạy thành công · 7 dòng bị ảnh hưởng.

```sql
UPDATE products
SET price = CASE WHEN price < 500 THEN ROUND(price * 1.1)
                 ELSE ROUND(price * 1.05)
            END
WHERE category_id IN (SELECT category_id FROM categories WHERE parent_id = 2)
  AND price <= 3000;
```

✓ Lệnh chạy thành công · 7 dòng bị ảnh hưởng.

```sql
SELECT l.product_id, p.product_name, l.gia_cu, l.gia_moi, p.price AS gia_hien_tai
FROM lich_su_gia l
JOIN products p ON p.product_id = l.product_id
WHERE l.ly_do = 'Điều chỉnh điện tử'
ORDER BY l.product_id;
```

**Kết quả:**

| product_id | product_name | gia_cu | gia_moi | gia_hien_tai |
|---|---|---|---|---|
| 8 | Tai nghe Bluetooth Q2 | 650 | 683 | 683 |
| 9 | Hộp đựng tai nghe | 90 | 99 | 99 |
| 10 | Sạc nhanh 20W | 250 | 275 | 275 |
| 11 | Cáp sạc USB-C | 90 | 99 | 99 |
| 16 | Tai nghe chụp tai Studio | 1290 | 1355 | 1355 |
| 17 | Ốp lưng điện thoại | 120 | 132 | 132 |
| 20 | Đồng hồ thông minh Fit | 2490 | 2615 | 2615 |

Bảy sản phẩm được điều chỉnh; hai chiếc điện thoại trên 3000 không bị đụng tới, nên cũng không có trong lịch sử. Vì `WHERE` đã giới hạn `price <= 3000`, biểu thức `CASE` chỉ cần hai nhánh, và nhánh `ELSE` an toàn vì mọi dòng đi tới đó đều có giá từ 500 đến 3000.

## Bài 3. Báo cáo các lần đổi giá

Từ bảng lịch sử, lập báo cáo theo nhóm hàng cha: số sản phẩm được đổi giá (`so_sp`), mức tăng trung bình tính bằng phần trăm (`tang_tb`, một chữ số thập phân) và tổng số tiền tăng trên mỗi đơn vị sản phẩm (`tong_tang`). Sắp theo tên nhóm.

Gợi ý: nối lịch sử với `products` và hai lần với `categories`. Mức tăng phần trăm của một dòng là (giá mới − giá cũ) / giá cũ × 100.

**Lời giải**

```sql
SELECT cha.category_name AS nhom,
       COUNT(*) AS so_sp,
       ROUND(AVG(100.0 * (l.gia_moi - l.gia_cu) / NULLIF(l.gia_cu, 0)), 1) AS tang_tb,
       SUM(l.gia_moi - l.gia_cu) AS tong_tang
FROM lich_su_gia l
JOIN products p     ON p.product_id = l.product_id
JOIN categories con ON con.category_id = p.category_id
JOIN categories cha ON cha.category_id = con.parent_id
GROUP BY cha.category_name
ORDER BY nhom;
```

**Kết quả:**

| nhom | so_sp | tang_tb | tong_tang |
|---|---|---|---|
| Thời trang | 5 | 8.0 | 122 |
| Điện tử | 7 | 7.9 | 278 |

Mức tăng trung bình của nhóm Thời trang đúng bằng 8%, còn nhóm Điện tử khoảng 7,9%, trung hòa giữa hai mức 10% và 5%. Bảng lịch sử biến những lần sửa dữ liệu thành dữ liệu để phân tích. Không có nó, sau khi `UPDATE` chạy xong, sẽ không ai trả lời được câu hỏi "giá đã tăng bao nhiêu?".

## Bài 4. Hoàn tác một lần đổi giá

Hai ngày sau, Ban Giám đốc quyết định **hủy** đợt tăng giá thời trang vì sức mua giảm. Hãy đưa giá của các sản phẩm thời trang trở về giá cũ, dùng dữ liệu trong bảng lịch sử. Ghi lại lần hoàn tác này vào lịch sử với ngày 12/01/2026 và lý do "Hủy tăng giá thời trang". Kiểm tra giá của năm sản phẩm thời trang.

Gợi ý: giá cần khôi phục chính là `gia_cu` của những dòng lịch sử có lý do "Tăng giá thời trang". Ghi lịch sử của lần hoàn tác trước, như mọi lần đổi giá khác: giá cũ của lần này là giá hiện tại, giá mới là `gia_cu` của lần trước.

**Lời giải**

```sql
INSERT INTO lich_su_gia (product_id, ngay_ap_dung, gia_cu, gia_moi, ly_do)
SELECT p.product_id, DATE '2026-01-12', p.price, l.gia_cu, 'Hủy tăng giá thời trang'
FROM products p
JOIN lich_su_gia l ON l.product_id = p.product_id
WHERE l.ly_do = 'Tăng giá thời trang';

UPDATE products
SET price = (SELECT l.gia_cu
             FROM lich_su_gia l
             WHERE l.product_id = products.product_id
               AND l.ly_do = 'Tăng giá thời trang')
WHERE product_id IN (SELECT product_id FROM lich_su_gia WHERE ly_do = 'Tăng giá thời trang');
```

✓ Lệnh chạy thành công · 5 dòng bị ảnh hưởng.

```sql
SELECT product_id, product_name, price
FROM products
WHERE product_id IN (SELECT product_id FROM lich_su_gia WHERE ly_do = 'Tăng giá thời trang')
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 1 | Áo thun nam basic | 150 |
| 2 | Áo sơ mi nữ | 320 |
| 3 | Áo khoác gió | 450 |
| 4 | Quần jean nam | 420 |
| 5 | Quần short thể thao | 180 |

Năm sản phẩm thời trang trở về đúng giá ban đầu: 150, 320, 450, 420 và 180. Chính bảng lịch sử đã làm được điều mà không lệnh nào khác làm được: "nhớ" lại giá cũ. Hãy để ý cách làm: lần hoàn tác **không xóa** dòng lịch sử của lần tăng giá, mà được ghi thêm như một lần đổi giá mới. Nhờ vậy, lịch sử kể lại trọn vẹn câu chuyện: giá đã tăng ngày 10, rồi được hủy ngày 12. Một bảng lịch sử chỉ được **thêm**, không bao giờ bị sửa hay xóa, là một nguyên tắc thiết kế rất phổ biến cho dữ liệu cần kiểm toán.

Ba lần đổi giá, mỗi lần hai bước khớp nhau, cộng một bảng lịch sử kể lại mọi thứ. Bạn đã có đủ kỹ năng để thay đổi dữ liệu một cách có kiểm soát. Chương tiếp theo sẽ giúp database tự bảo vệ mình tốt hơn nữa, bằng những ràng buộc chặt chẽ hơn trên chính dữ liệu.
