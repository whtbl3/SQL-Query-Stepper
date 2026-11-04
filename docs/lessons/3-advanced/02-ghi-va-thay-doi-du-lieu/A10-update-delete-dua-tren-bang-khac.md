# UPDATE và DELETE dựa trên bảng khác

*4 phút đọc*

"Giảm giá 10% cho mọi sản phẩm của các nhà cung cấp ở Đà Nẵng." Câu lệnh `UPDATE` sẽ sửa bảng `products`, nhưng điều kiện "nhà cung cấp ở Đà Nẵng" lại nằm ở bảng `suppliers`. "Xóa các dòng hàng của những đơn bị hủy": câu lệnh `DELETE` xóa trong `order_items`, nhưng trạng thái đơn nằm ở `orders`. Và "cập nhật giá theo bảng giá mới mà phòng mua hàng vừa gửi": giá trị mới nằm hẳn ở một bảng khác.

Ở bài A09, bạn phải tự liệt kê mã đơn, `WHERE order_id IN (6, 12)`. Cách đó ổn với hai đơn, nhưng không thể dùng với hai nghìn đơn. Bài này cho bạn thấy cách để `UPDATE` và `DELETE` dựa vào dữ liệu của một bảng khác, trước hết bằng truy vấn con, cách viết chạy được trên mọi hệ quản trị, rồi bằng những cách viết gọn hơn mà một số hệ hỗ trợ.

## Điều kiện nằm ở bảng khác

Bạn đã biết dùng truy vấn con với `IN` trong `WHERE` của `SELECT`, ở bài I21. Trong `UPDATE` và `DELETE`, nó hoạt động y hệt. Trước hết, xem những sản phẩm sẽ được giảm giá:

```sql
SELECT product_id, product_name, price, ROUND(price * 0.9) AS gia_moi
FROM products
WHERE supplier_id IN (SELECT supplier_id FROM suppliers WHERE city = 'Đà Nẵng')
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | price | gia_moi |
|---|---|---|---|
| 12 | Nồi chiên không dầu | 1890 | 1701 |
| 13 | Bộ dao nhà bếp | 650 | 585 |
| 14 | Chảo chống dính 26cm | 320 | 288 |
| 15 | Máy xay sinh tố | 990 | 891 |

```sql
UPDATE products
SET price = ROUND(price * 0.9)
WHERE supplier_id IN (SELECT supplier_id FROM suppliers WHERE city = 'Đà Nẵng');
```

✓ Lệnh chạy thành công · 4 dòng bị ảnh hưởng.

Bốn sản phẩm được giảm giá, khớp với câu `SELECT` tập dượt. Truy vấn con tìm mã các nhà cung cấp ở Đà Nẵng; `UPDATE` sửa những sản phẩm có `supplier_id` nằm trong danh sách đó.

Xóa dòng hàng của mọi đơn bị hủy, rồi xóa chính các đơn đó, cũng theo cách tương tự:

```sql
DELETE FROM order_items
WHERE order_id IN (SELECT order_id FROM orders WHERE status = 'cancelled');

DELETE FROM orders
WHERE status = 'cancelled';
```

✓ Lệnh chạy thành công · 4 dòng bị ảnh hưởng.

Bốn dòng hàng và bốn đơn bị xóa, không phải liệt kê mã đơn nào. Thứ tự vẫn là bảng con trước, bảng cha sau; và hãy để ý câu `DELETE` thứ hai phải chạy **sau**, vì nếu xóa các đơn trước, truy vấn con của câu thứ nhất sẽ không còn tìm thấy đơn bị hủy nào.

## Giá trị mới lấy từ bảng khác

Phòng mua hàng gửi một bảng giá mới cho ba sản phẩm:

```sql
CREATE TABLE bang_gia_moi (
    product_id  INTEGER PRIMARY KEY REFERENCES products (product_id),
    gia_moi     INTEGER NOT NULL
);

INSERT INTO bang_gia_moi VALUES (1, 160), (4, 450), (9, 100);
```

✓ Lệnh chạy thành công · 3 dòng bị ảnh hưởng.

Lần này, chính **giá trị mới** nằm ở bảng khác. Bạn có thể đặt một truy vấn con tương quan, như ở bài I23, ngay trong `SET`: với mỗi sản phẩm được sửa, truy vấn con tìm giá mới của chính sản phẩm đó. Nhưng trước khi chạy trên bảng thật, hãy xem điều gì xảy ra nếu bạn quên một chi tiết, trên một bản sao:

```sql
CREATE TABLE products_thu AS SELECT * FROM products;

UPDATE products_thu
SET price = (SELECT b.gia_moi
             FROM bang_gia_moi b
             WHERE b.product_id = products_thu.product_id);
```

✓ Lệnh chạy thành công · 20 dòng bị ảnh hưởng.

```sql
SELECT COUNT(*) AS so_sp_mat_gia
FROM products_thu
WHERE price IS NULL;
```

**Kết quả:**

| so_sp_mat_gia |
|---|
| 17 |

Câu lệnh không có `WHERE`, nên sửa **cả 20 sản phẩm**. Với ba sản phẩm có trong bảng giá mới, truy vấn con trả về giá mới; với 17 sản phẩm còn lại, truy vấn con không tìm thấy dòng nào, và như bạn đã học ở bài I20, giá trị của nó là `NULL`. Kết quả: 17 sản phẩm bị **mất giá**. Đây là một trong những lỗi `UPDATE` phổ biến và tai hại nhất.

Cách sửa: thêm `WHERE` để chỉ sửa những sản phẩm **có** trong bảng giá mới.

## Câu lệnh được xử lý như thế nào?

```sql
UPDATE products
SET price = (SELECT b.gia_moi
             FROM bang_gia_moi b
             WHERE b.product_id = products.product_id)
WHERE product_id IN (SELECT product_id FROM bang_gia_moi);
```

**Bước 1 – WHERE.** Truy vấn con `SELECT product_id FROM bang_gia_moi` cho danh sách (1, 4, 9). Chỉ ba sản phẩm này được chọn để sửa; 17 sản phẩm còn lại không bị đụng tới.

**Bước 2 – Tính SET cho từng dòng được chọn.** Với mỗi sản phẩm được chọn, truy vấn con tương quan tìm dòng của chính sản phẩm đó trong bảng giá mới. Bảng dưới đặt giá hiện tại cạnh giá sẽ được đặt:

**Kết quả:**

| product_id | gia_hien_tai | gia_se_dat |
|---|---|---|
| 1 | 150 | 160 |
| 4 | 420 | 450 |
| 9 | 90 | 100 |

**Bước 3 – Kiểm tra ràng buộc và ghi.** Ba giá mới đều hợp lệ, ba dòng được sửa.

✓ Lệnh chạy thành công · 3 dòng bị ảnh hưởng.

```sql
SELECT product_id, product_name, price
FROM products
WHERE product_id IN (1, 2, 4, 9)
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 1 | Áo thun nam basic | 160 |
| 2 | Áo sơ mi nữ | 320 |
| 4 | Quần jean nam | 450 |
| 9 | Hộp đựng tai nghe | 100 |

Ba sản phẩm có giá mới; sản phẩm 2, không có trong bảng giá, giữ nguyên giá 320. Quy tắc: **khi `SET` dùng truy vấn con, `WHERE` phải giới hạn đúng những dòng mà truy vấn con tìm được giá trị**.

## Cách viết gọn: UPDATE … FROM và DELETE … USING

PostgreSQL và môi trường học cho phép viết những câu lệnh trên gọn hơn, bằng cách nối thẳng bảng khác vào câu `UPDATE` hay `DELETE`:

```sql
UPDATE products p
SET price = b.gia_moi
FROM bang_gia_moi b
WHERE b.product_id = p.product_id;
```

✓ Lệnh chạy thành công · 3 dòng bị ảnh hưởng.

`FROM bang_gia_moi b` đưa bảng giá mới vào câu lệnh, và `WHERE` đóng vai trò điều kiện nối. Chỉ những sản phẩm khớp với một dòng của bảng giá mới mới bị sửa, nên không có cái bẫy `NULL` như cách viết bằng truy vấn con. Tương tự, `DELETE … USING` nối thêm bảng vào câu `DELETE`:

```sql
DELETE FROM order_items oi
USING orders o
WHERE o.order_id = oi.order_id
  AND o.status = 'cancelled';
```

Cách viết này gọn và dễ đọc, nhưng có hai điều cần nhớ. Thứ nhất, nó không thuộc chuẩn SQL, và mỗi hệ có cú pháp riêng. Thứ hai, nếu một dòng cần sửa khớp với **nhiều** dòng của bảng kia, hệ thống sẽ lấy giá trị từ một dòng bất kỳ, và kết quả không xác định. Ở đây, `product_id` là khóa chính của `bang_gia_moi`, nên mỗi sản phẩm khớp tối đa một dòng.

> **Trên các hệ khác.** MySQL dùng cú pháp nối ngay sau `UPDATE`: `UPDATE products p JOIN bang_gia_moi b ON b.product_id = p.product_id SET p.price = b.gia_moi;`, và `DELETE oi FROM order_items oi JOIN orders o ON … WHERE …;` cho câu xóa. SQL Server viết `UPDATE p SET p.price = b.gia_moi FROM products p JOIN bang_gia_moi b ON …;`. Cách viết bằng truy vấn con với `IN` hoặc `EXISTS` chạy được trên **mọi** hệ, nên đó là cách nên học trước.

## Kết luận

`UPDATE` và `DELETE` có thể dựa vào dữ liệu của bảng khác:

- dùng truy vấn con trong `WHERE`, như `WHERE cột IN (SELECT …)`, khi điều kiện nằm ở bảng khác;
- dùng truy vấn con tương quan trong `SET` khi giá trị mới nằm ở bảng khác;
- khi `SET` dùng truy vấn con, phải có `WHERE` giới hạn đúng những dòng tìm được giá trị, nếu không các dòng còn lại sẽ bị đặt thành `NULL`;
- khi xóa theo điều kiện trên bảng cha, hãy xóa bảng con trước, và chú ý thứ tự để truy vấn con vẫn còn tìm thấy dữ liệu;
- `UPDATE … FROM` và `DELETE … USING` gọn hơn nhưng khác nhau giữa các hệ; cách viết bằng truy vấn con chạy được ở mọi nơi.

## Quiz

### Câu 1

Câu lệnh nào tăng giá 5% cho mọi sản phẩm thuộc danh mục tên là "Điện thoại"?

- A. `UPDATE products SET price = ROUND(price * 1.05) WHERE category_name = 'Điện thoại';`
- B. `UPDATE products SET price = ROUND(price * 1.05) WHERE category_id IN (SELECT category_id FROM categories WHERE category_name = 'Điện thoại');`
- C. `UPDATE categories SET price = ROUND(price * 1.05) WHERE category_name = 'Điện thoại';`
- D. `UPDATE products SET price = ROUND(price * 1.05);`

**Đáp án: B.** A báo lỗi vì `products` không có cột `category_name`; C sửa nhầm bảng; D tăng giá mọi sản phẩm.

### Câu 2

Bảng `bang_gia_moi` chỉ có giá mới của 3 trong 20 sản phẩm. Câu lệnh sau làm gì?

```sql
UPDATE products
SET price = (SELECT b.gia_moi FROM bang_gia_moi b WHERE b.product_id = products.product_id);
```

- A. Cập nhật đúng 3 sản phẩm, giữ nguyên 17 sản phẩm còn lại
- B. Cập nhật 3 sản phẩm, và đặt giá của 17 sản phẩm còn lại thành `NULL`
- C. Báo lỗi vì truy vấn con không tìm thấy dòng
- D. Không cập nhật sản phẩm nào

**Đáp án: B.** Không có `WHERE`, mọi sản phẩm đều bị sửa; với sản phẩm không có trong bảng giá mới, truy vấn con trả về `NULL`.

### Câu 3

Bạn cần xóa các đơn bị hủy và dòng hàng của chúng. Thứ tự nào đúng?

- A. `DELETE FROM orders WHERE status = 'cancelled';` rồi `DELETE FROM order_items WHERE order_id IN (SELECT order_id FROM orders WHERE status = 'cancelled');`
- B. `DELETE FROM order_items WHERE order_id IN (SELECT order_id FROM orders WHERE status = 'cancelled');` rồi `DELETE FROM orders WHERE status = 'cancelled';`
- C. Thứ tự nào cũng được
- D. Chỉ cần câu thứ nhất của A

**Đáp án: B.** Ở A, câu đầu bị khóa ngoại chặn lại; mà kể cả nếu chạy được, câu thứ hai cũng sẽ không còn tìm thấy đơn bị hủy nào để xóa dòng hàng.

### Câu 4

Điểm khác biệt quan trọng của `UPDATE products p SET price = b.gia_moi FROM bang_gia_moi b WHERE b.product_id = p.product_id;` so với cách viết bằng truy vấn con **không có** `WHERE` là gì?

- A. Cách viết `FROM` chỉ sửa những sản phẩm có trong bảng giá mới
- B. Cách viết `FROM` sửa mọi sản phẩm
- C. Cách viết `FROM` đặt giá của sản phẩm không có trong bảng giá thành 0
- D. Không có khác biệt

**Đáp án: A.** Điều kiện nối trong `WHERE` chỉ giữ những sản phẩm khớp với một dòng của bảng giá mới.

### Câu 5

Cách viết nào chạy được trên **mọi** hệ quản trị phổ biến?

- A. `UPDATE … FROM …`
- B. `UPDATE … JOIN … SET …`
- C. `DELETE … USING …`
- D. `UPDATE … SET … WHERE cột IN (SELECT …)`

**Đáp án: D.** A, B và C là cú pháp riêng của từng nhóm hệ quản trị.

## Thực hành

### Bài 1. Tăng giá hàng của nhà cung cấp TP. Hồ Chí Minh

Các nhà cung cấp ở TP. Hồ Chí Minh tăng giá nhập, và cửa hàng tăng giá bán 5% (làm tròn đến hàng đơn vị) cho mọi sản phẩm của họ. Hãy tập dượt bằng `SELECT`, chạy `UPDATE`, rồi kiểm tra lại.

Gợi ý: thành phố nằm ở bảng `suppliers`.

**Lời giải**

```sql
SELECT product_id, product_name, price, ROUND(price * 1.05) AS gia_moi
FROM products
WHERE supplier_id IN (SELECT supplier_id FROM suppliers WHERE city = 'TP. Hồ Chí Minh')
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | price | gia_moi |
|---|---|---|---|
| 6 | Điện thoại Nova 5 | 5990 | 6290 |
| 7 | Điện thoại Nova 5 Pro | 8990 | 9440 |
| 10 | Sạc nhanh 20W | 250 | 263 |
| 20 | Đồng hồ thông minh Fit | 2490 | 2615 |

```sql
UPDATE products
SET price = ROUND(price * 1.05)
WHERE supplier_id IN (SELECT supplier_id FROM suppliers WHERE city = 'TP. Hồ Chí Minh');
```

✓ Lệnh chạy thành công · 4 dòng bị ảnh hưởng.

```sql
SELECT product_id, product_name, price
FROM products
WHERE supplier_id IN (SELECT supplier_id FROM suppliers WHERE city = 'TP. Hồ Chí Minh')
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 6 | Điện thoại Nova 5 | 6290 |
| 7 | Điện thoại Nova 5 Pro | 9440 |
| 10 | Sạc nhanh 20W | 263 |
| 20 | Đồng hồ thông minh Fit | 2615 |

Bốn sản phẩm của "Điện máy Sao Mai" được tăng giá. Ba câu lệnh dùng **cùng một** điều kiện `WHERE`: tập dượt, sửa, kiểm tra. Hãy để ý "Bình giữ nhiệt 500ml", sản phẩm chưa rõ nhà cung cấp, không bị ảnh hưởng: `NULL IN (…)` là "không biết", nên dòng đó không được chọn.

### Bài 2. Giữ hàng cho đơn đang chờ

Các đơn `pending` cần được giữ hàng: trừ vào tồn kho của mỗi sản phẩm tổng số lượng của sản phẩm đó trong các đơn `pending`. Chỉ sửa những sản phẩm có mặt trong ít nhất một đơn `pending`. Kiểm tra tồn kho của các sản phẩm 1, 2, 3 và 19 trước và sau khi sửa.

Gợi ý: số lượng cần trừ là một truy vấn con tương quan nối `order_items` với `orders`. Giới hạn `WHERE` thế nào để không trừ nhầm, và không đặt tồn kho của sản phẩm khác thành `NULL`?

**Lời giải**

```sql
SELECT product_id, stock FROM products WHERE product_id IN (1, 2, 3, 19) ORDER BY product_id;
```

**Kết quả:**

| product_id | stock |
|---|---|
| 1 | 120 |
| 2 | 45 |
| 3 | 30 |
| 19 | 75 |

```sql
UPDATE products
SET stock = stock - (SELECT SUM(oi.quantity)
                     FROM order_items oi
                     JOIN orders o ON o.order_id = oi.order_id
                     WHERE o.status = 'pending'
                       AND oi.product_id = products.product_id)
WHERE product_id IN (SELECT oi.product_id
                     FROM order_items oi
                     JOIN orders o ON o.order_id = oi.order_id
                     WHERE o.status = 'pending');
```

✓ Lệnh chạy thành công · 4 dòng bị ảnh hưởng.

```sql
SELECT product_id, stock FROM products WHERE product_id IN (1, 2, 3, 19) ORDER BY product_id;
```

**Kết quả:**

| product_id | stock |
|---|---|
| 1 | 119 |
| 2 | 44 |
| 3 | 29 |
| 19 | 72 |

Bốn sản phẩm có trong đơn `pending`, và tồn kho của chúng giảm đúng bằng số lượng đang chờ: 1 chiếc với ba sản phẩm đầu, 3 chiếc với "Bình giữ nhiệt 500ml". Nếu thiếu `WHERE`, mọi sản phẩm khác sẽ có `stock - NULL`, tức `NULL`, và câu lệnh bị từ chối vì cột `stock` là `NOT NULL`. Ràng buộc đã cứu bạn lần này; với một cột cho phép `NULL`, nó sẽ không làm vậy.

### Bài 3. Tính lại tổng tiền đơn hàng

Khách của đơn 38 (đơn `pending`) gọi điện tăng số lượng "Áo sơ mi nữ" (sản phẩm 2) từ 1 lên 2 chiếc. Hãy sửa dòng hàng, rồi **tính lại** `total_amount` của đơn 38 từ các dòng hàng của nó. Kiểm tra rằng tổng tiền khớp với dòng hàng.

Gợi ý: hai câu `UPDATE`: một trên `order_items`, một trên `orders` với truy vấn con tương quan trong `SET`, giới hạn bằng `WHERE order_id = 38`.

**Lời giải**

```sql
UPDATE order_items
SET quantity = 2
WHERE order_id = 38 AND product_id = 2;

UPDATE orders
SET total_amount = (SELECT SUM(oi.quantity * oi.unit_price)
                    FROM order_items oi
                    WHERE oi.order_id = orders.order_id)
WHERE order_id = 38;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT o.order_id, o.total_amount,
       SUM(oi.quantity * oi.unit_price) AS tong_dong_hang
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_id = 38
GROUP BY o.order_id, o.total_amount;
```

**Kết quả:**

| order_id | total_amount | tong_dong_hang |
|---|---|---|
| 38 | 1090 | 1090 |

Tổng tiền của đơn 38 tăng từ 770 lên 1090, khớp với dòng hàng. Khi dữ liệu được lưu dư thừa có chủ đích, như cột `total_amount`, mỗi lần sửa nguồn (dòng hàng) đều phải đi kèm một lần cập nhật bản sao (tổng tiền đơn). Quên bước thứ hai chính là cách các con số trong database bắt đầu lệch nhau. Hãy để ý thêm rằng nếu áp dụng câu lệnh tính lại này cho một đơn **không có** dòng hàng nào, tổng tiền sẽ thành `NULL`; khi đó, `COALESCE(…, 0)` sẽ giúp bạn.
