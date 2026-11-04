# Thực hành: Sản phẩm theo danh mục

Danh mục sản phẩm của cửa hàng có hai cấp. Cấp trên là các danh mục gốc như Thời trang, Điện tử, Gia dụng; cấp dưới là các danh mục con như Áo, Quần, Điện thoại. Mỗi sản phẩm chỉ gắn với một danh mục **con**, và mỗi danh mục con biết danh mục cha của mình qua cột `parent_id`.

Ban Giám đốc muốn xem số liệu ở **cả hai cấp**. Để lấy tên danh mục cha, bạn sẽ cần một kỹ thuật vừa học: nối bảng `categories` với chính nó, giống như cách nối nhân viên với quản lý ở bài I07.

## Bài 1. Sản phẩm, danh mục và danh mục cha

Hiển thị mọi sản phẩm: `product_name`, `danh_muc` (tên danh mục con) và `danh_muc_cha` (tên danh mục gốc). Sắp theo danh mục cha, rồi danh mục, rồi tên sản phẩm.

Gợi ý: `categories` đóng hai vai, danh mục con (`c`) và danh mục cha (`pc`). Danh mục cha của `c` là danh mục có mã bằng `c.parent_id`.

**Lời giải**

```sql
SELECT p.product_name,
       c.category_name AS danh_muc,
       pc.category_name AS danh_muc_cha
FROM products p
JOIN categories c  ON p.category_id = c.category_id
JOIN categories pc ON c.parent_id = pc.category_id
ORDER BY danh_muc_cha, danh_muc, p.product_name;
```

**Kết quả:**

| product_name | danh_muc | danh_muc_cha |
|---|---|---|
| Bình giữ nhiệt 500ml | Nhà bếp | Gia dụng |
| Bộ dao nhà bếp | Nhà bếp | Gia dụng |
| Chảo chống dính 26cm | Nhà bếp | Gia dụng |
| Máy xay sinh tố | Nhà bếp | Gia dụng |
| Nồi chiên không dầu | Nhà bếp | Gia dụng |
| Quần jean nam | Quần | Thời trang |
| Quần short thể thao | Quần | Thời trang |
| Áo khoác gió | Áo | Thời trang |

*… và 12 dòng nữa*

Đủ 20 sản phẩm, vì sản phẩm nào cũng thuộc một danh mục con, và danh mục con nào cũng có cha. Nếu viết ngược khóa nối thành `c.category_id = pc.parent_id`, bạn sẽ nhận được 0 dòng: câu lệnh đi tìm danh mục **con của** danh mục con, mà các danh mục con thì không có con nào.

## Bài 2. Số sản phẩm theo danh mục cha

Với mỗi danh mục gốc có sản phẩm, hiển thị `danh_muc_cha`, số sản phẩm (`so_sp`), giá trung bình (`gia_tb`, làm tròn đến hàng đơn vị) và tổng tồn kho (`ton_kho`). Sắp `so_sp` giảm dần.

Gợi ý: dùng lại phép nối của Bài 1, rồi nhóm theo tên danh mục cha.

**Lời giải**

```sql
SELECT pc.category_name AS danh_muc_cha,
       COUNT(*) AS so_sp,
       ROUND(AVG(p.price), 0) AS gia_tb,
       SUM(p.stock) AS ton_kho
FROM products p
JOIN categories c  ON p.category_id = c.category_id
JOIN categories pc ON c.parent_id = pc.category_id
GROUP BY pc.category_name
ORDER BY so_sp DESC;
```

**Kết quả:**

| danh_muc_cha | so_sp | gia_tb | ton_kho |
|---|---|---|---|
| Điện tử | 9 | 2218.0 | 1295 |
| Thời trang | 6 | 304.0 | 305 |
| Gia dụng | 5 | 814.0 | 152 |

Điện tử có nhiều sản phẩm nhất (9), rồi đến Thời trang (6) và Gia dụng (5). Nếu nhóm theo `c.category_name`, bạn sẽ nhận 5 dòng ở cấp danh mục con, chứ không phải cấp danh mục cha mà Ban Giám đốc cần. Danh mục gốc Sách chưa có sản phẩm nào nên không xuất hiện.

## Bài 3. Doanh thu theo danh mục cha

Tính doanh thu từ các đơn **đã giao** theo danh mục gốc: `danh_muc_cha`, tổng số lượng (`so_luong`) và doanh thu (`doanh_thu`). Sắp `doanh_thu` giảm dần.

Gợi ý: đường đi là `order_items → orders` (lọc trạng thái) và `order_items → products → categories (con) → categories (cha)`. Doanh thu tính từ dòng hàng.

**Lời giải**

```sql
SELECT pc.category_name AS danh_muc_cha,
       SUM(oi.quantity) AS so_luong,
       SUM(oi.quantity * oi.unit_price) AS doanh_thu
FROM order_items oi
JOIN orders o      ON o.order_id = oi.order_id
JOIN products p    ON p.product_id = oi.product_id
JOIN categories c  ON p.category_id = c.category_id
JOIN categories pc ON c.parent_id = pc.category_id
WHERE o.status = 'delivered'
GROUP BY pc.category_name
ORDER BY doanh_thu DESC;
```

**Kết quả:**

| danh_muc_cha | so_luong | doanh_thu |
|---|---|---|
| Điện tử | 32 | 50830 |
| Gia dụng | 17 | 13990 |
| Thời trang | 21 | 5600 |

Năm bảng, bốn phép nối, nhưng mỗi phép nối vẫn chỉ là một bước trên đường đi. Hãy kiểm tra chéo: tổng ba dòng là 70420, khớp với tổng tiền của các đơn đã giao, nên không có nhân dòng. Nếu bạn dùng `SUM(o.total_amount)`, con số sẽ lớn hơn thực tế, vì một đơn có thể chứa sản phẩm của nhiều danh mục.

## Bài 4. Sản phẩm chưa bán theo danh mục

Với mỗi danh mục con, đếm số sản phẩm **chưa từng xuất hiện** trong đơn hàng nào (`so_sp_chua_ban`). Chỉ hiển thị những danh mục có ít nhất một sản phẩm như vậy: `danh_muc`, `so_sp_chua_ban`. Sắp theo `danh_muc`.

Gợi ý: sản phẩm chưa bán là sản phẩm không có dòng khớp nào ở `order_items`. Bạn đã thấy cách tìm những dòng như vậy ở bài I05.

**Lời giải**

```sql
SELECT c.category_name AS danh_muc, COUNT(*) AS so_sp_chua_ban
FROM products p
LEFT JOIN order_items oi ON oi.product_id = p.product_id
JOIN categories c        ON p.category_id = c.category_id
WHERE oi.product_id IS NULL
GROUP BY c.category_name
ORDER BY c.category_name;
```

**Kết quả:**

| danh_muc | so_sp_chua_ban |
|---|---|
| Phụ kiện điện tử | 1 |
| Áo | 1 |

Áo và Phụ kiện điện tử mỗi danh mục có một sản phẩm chưa bán. Đây là trường hợp điều kiện trên bảng phải nằm ở `WHERE` một cách có chủ đích: ta muốn giữ đúng những dòng không khớp. Để ý thêm: `JOIN categories` đứng sau `LEFT JOIN` nhưng không làm mất dòng nào, vì nó nối từ `products` (bảng trái), chứ không phải từ `order_items`. Nếu dùng `JOIN order_items`, bạn sẽ nhận được 0 dòng.

Danh mục hai cấp là một cây nhỏ, và bạn vừa đi từ lá lên gốc bằng một self join. Ở khóa Advanced, bạn sẽ gặp lại những cây sâu hơn, nơi số cấp không biết trước.
