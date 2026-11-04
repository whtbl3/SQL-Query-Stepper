# Thực hành: Top sản phẩm đắt nhất

Đội marketing đang làm banner "Hàng cao cấp" cho trang chủ, và cần một số danh sách xếp hạng sản phẩm. Yêu cầu quan trọng nhất: mọi danh sách phải cho **cùng một kết quả** dù chạy trên hệ quản trị nào. Hãy nhớ hai cái bẫy của chương này: `NULL` có thể chiếm chỗ trong top, và `LIMIT` có thể cắt ngang các dòng bằng nhau.

## Bài 1. Năm sản phẩm đắt nhất

Hiển thị 5 sản phẩm đắt nhất: `product_name`, `price`, đắt nhất trước. Sản phẩm chưa có giá không được xuất hiện.

Gợi ý: loại sản phẩm chưa có giá trước khi xếp hạng; sắp giá giảm dần rồi giới hạn.

**Lời giải**

```sql
SELECT product_name, price
FROM products
WHERE price IS NOT NULL
ORDER BY price DESC
LIMIT 5;
```

**Kết quả:**

| product_name | price |
|---|---|
| Điện thoại Nova 5 Pro | 8990 |
| Điện thoại Nova 5 | 5990 |
| Đồng hồ thông minh Fit | 2490 |
| Nồi chiên không dầu | 1890 |
| Tai nghe chụp tai Studio | 1290 |

Viết `ORDER BY price DESC NULLS LAST LIMIT 5` cũng đúng. Còn nếu chỉ viết `ORDER BY price DESC LIMIT 5`, kết quả trong môi trường học vẫn đúng, nhưng trên PostgreSQL, "Áo len cổ lọ" chưa có giá sẽ đứng đầu danh sách.

## Bài 2. Top 3 phụ kiện đắt nhất còn hàng

Trong danh mục Phụ kiện điện tử (7), tìm 3 sản phẩm **còn hàng** đắt nhất: `product_name`, `price`, `stock`.

Gợi ý: hai điều kiện lọc (danh mục và tồn kho); lọc xong mới sắp xếp và giới hạn.

**Lời giải**

```sql
SELECT product_name, price, stock
FROM products
WHERE category_id = 7 AND stock > 0
ORDER BY price DESC
LIMIT 3;
```

**Kết quả:**

| product_name | price | stock |
|---|---|---|
| Đồng hồ thông minh Fit | 2490 | 18 |
| Tai nghe chụp tai Studio | 1290 | 12 |
| Tai nghe Bluetooth Q2 | 650 | 80 |

Kết quả là đồng hồ thông minh, tai nghe chụp tai và tai nghe Bluetooth. Nếu quên điều kiện danh mục, hai chiếc điện thoại (danh mục 6) sẽ chiếm hai vị trí đầu.

## Bài 3. Sản phẩm đắt thứ hai

Cho biết sản phẩm đắt **thứ hai** của cửa hàng: `product_name`, `price`.

Gợi ý: sắp giá giảm dần, bỏ qua sản phẩm đắt nhất, lấy một dòng.

**Lời giải**

```sql
SELECT product_name, price
FROM products
ORDER BY price DESC NULLS LAST
LIMIT 1 OFFSET 1;
```

**Kết quả:**

| product_name | price |
|---|---|
| Điện thoại Nova 5 | 5990 |

Sản phẩm đắt thứ hai là "Điện thoại Nova 5" (5990). `OFFSET` là số dòng bỏ qua, nên muốn lấy dòng thứ hai thì bỏ qua 1 dòng, không phải 2.

> **Lưu ý.** Nếu hai sản phẩm đắt nhất có **cùng giá**, cách làm này sẽ trả về chính sản phẩm cùng giá đó như "đắt thứ hai". Cách xếp hạng có xử lý đồng hạng sẽ được học ở bài I39.

## Bài 4. Ba sản phẩm có giá trị hàng tồn lớn nhất

Kho muốn biết vốn đang "nằm" nhiều nhất ở sản phẩm nào. Hiển thị 3 sản phẩm có giá trị hàng tồn (giá × tồn kho) lớn nhất: `product_name`, `price`, `stock`, `gia_tri_ton`.

Gợi ý: tính `price * stock AS gia_tri_ton` trong `SELECT`, rồi sắp theo alias đó; đừng quên vị trí của `NULL`.

**Lời giải**

```sql
SELECT product_name, price, stock, price * stock AS gia_tri_ton
FROM products
ORDER BY gia_tri_ton DESC NULLS LAST
LIMIT 3;
```

**Kết quả:**

| product_name | price | stock | gia_tri_ton |
|---|---|---|---|
| Điện thoại Nova 5 | 5990 | 25 | 149750 |
| Điện thoại Nova 5 Pro | 8990 | 10 | 89900 |
| Ốp lưng điện thoại | 120 | 500 | 60000 |

Đứng thứ ba là "Ốp lưng điện thoại": rẻ, nhưng tồn tới 500 chiếc. Sản phẩm đắt nhất chưa chắc có giá trị tồn lớn nhất. Một lưu ý nữa: `ORDER BY` dùng được alias, nhưng `WHERE gia_tri_ton IS NOT NULL` thì không nên viết; muốn lọc, hãy dùng `WHERE price IS NOT NULL`.
