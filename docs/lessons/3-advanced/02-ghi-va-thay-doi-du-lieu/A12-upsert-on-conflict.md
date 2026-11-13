# UPSERT: INSERT … ON CONFLICT

*4 phút đọc*

Mỗi tối, nhà cung cấp gửi cho cửa hàng một danh sách sản phẩm với giá và số lượng mới nhất. Danh sách đó lẫn lộn hai loại dòng: sản phẩm **đã có** trong database, cần được cập nhật giá và tồn kho, và sản phẩm **mới**, cần được thêm vào. Dùng `INSERT` thì những sản phẩm đã có sẽ vi phạm khóa chính, và cả câu lệnh bị từ chối. Dùng `UPDATE` thì những sản phẩm mới không được thêm.

Thứ bạn cần là "thêm nếu chưa có, sửa nếu đã có". Thao tác này phổ biến tới mức có hẳn một cái tên: **UPSERT**, ghép từ *update* và *insert*. Bài này dạy cách viết nó bằng `INSERT … ON CONFLICT`.

## ON CONFLICT DO NOTHING: bỏ qua dòng đã có

Trường hợp đơn giản nhất: thêm những dòng chưa có, và lặng lẽ bỏ qua những dòng đã có. Hãy nhớ lại bảng lưu trữ đơn hủy của bài A07:

```sql
CREATE TABLE don_huy_luu_tru (
    order_id      INTEGER PRIMARY KEY,
    customer_id   INTEGER,
    order_date    DATE,
    total_amount  INTEGER
);

INSERT INTO don_huy_luu_tru (order_id, customer_id, order_date, total_amount)
SELECT order_id, customer_id, order_date, total_amount
FROM orders
WHERE status = 'cancelled';
```

✓ Lệnh chạy thành công · 4 dòng bị ảnh hưởng.

Bốn đơn được lưu trữ. Ở bài A07, bạn đã thấy chạy lại câu `INSERT` này sẽ bị khóa chính chặn lại. Với `ON CONFLICT … DO NOTHING`, câu lệnh có thể chạy lại bao nhiêu lần cũng được:

```sql
INSERT INTO don_huy_luu_tru (order_id, customer_id, order_date, total_amount)
SELECT order_id, customer_id, order_date, total_amount
FROM orders
WHERE status = 'cancelled'
ON CONFLICT (order_id) DO NOTHING;
```

✓ Lệnh chạy thành công · 0 dòng bị ảnh hưởng.

"0 dòng bị ảnh hưởng": cả bốn đơn đã có trong bảng lưu trữ, nên đều bị bỏ qua, và không có lỗi nào. Giờ giả sử đơn 38 bị khách hủy, rồi chạy lại đúng câu lệnh đó:

```sql
UPDATE orders SET status = 'cancelled' WHERE order_id = 38;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
INSERT INTO don_huy_luu_tru (order_id, customer_id, order_date, total_amount)
SELECT order_id, customer_id, order_date, total_amount
FROM orders
WHERE status = 'cancelled'
ON CONFLICT (order_id) DO NOTHING;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

"1 dòng bị ảnh hưởng": chỉ đơn 38 được thêm. Một đoạn lệnh có thể chạy lại nhiều lần mà kết quả không đổi, ngoài việc cập nhật những gì mới, được gọi là **idempotent**. Đó là tính chất rất đáng có ở mọi đoạn lệnh nhập dữ liệu chạy định kỳ: nếu lần chạy tối qua bị gián đoạn giữa chừng, bạn chỉ cần chạy lại.

## ON CONFLICT DO UPDATE: sửa dòng đã có

Giờ đến danh sách của nhà cung cấp: "Áo thun nam basic" (đã có, mã 1) với giá mới 155 và tồn kho 130, cùng "Áo polo nam" (chưa có, mã 24) với giá 280 và tồn kho 40.

```sql
INSERT INTO products (product_id, product_name, category_id, supplier_id, price, stock)
VALUES (1, 'Áo thun nam basic', 4, 1, 155, 130),
       (24, 'Áo polo nam', 4, 1, 280, 40)
ON CONFLICT (product_id) DO UPDATE
SET price = excluded.price,
    stock = excluded.stock;
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
SELECT product_id, product_name, price, stock
FROM products
WHERE product_id IN (1, 24)
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | price | stock |
|---|---|---|---|
| 1 | Áo thun nam basic | 155 | 130 |
| 24 | Áo polo nam | 280 | 40 |

Một câu lệnh, hai kết quả khác nhau: sản phẩm 1 được **sửa** giá và tồn kho, sản phẩm 24 được **thêm** mới. Các thành phần của câu lệnh:

- `ON CONFLICT (product_id)` cho biết "trùng" nghĩa là trùng ở cột nào. Cột (hoặc nhóm cột) này phải có ràng buộc khóa chính hoặc `UNIQUE`; nếu không, câu lệnh báo lỗi.
- `DO UPDATE SET …` cho biết khi trùng thì sửa những cột nào, thành gì.
- `excluded` là tên đặc biệt chỉ **dòng vừa định thêm mà bị trùng**. `excluded.price` là giá trong danh sách của nhà cung cấp; còn `products.price` là giá hiện có trong bảng.

Hãy để ý rằng `DO UPDATE` chỉ sửa những cột được liệt kê. Tên sản phẩm, danh mục và nhà cung cấp của sản phẩm 1 giữ nguyên, dù danh sách mới cũng có những cột đó.

## Câu lệnh được xử lý như thế nào?

Hãy xem câu UPSERT ở trên xử lý từng dòng của danh sách.

**Bước 1 – Với mỗi dòng định thêm, kiểm tra xung đột.** Hệ thống tìm trong `products` một dòng có cùng `product_id`.

**Bước 2a – Không xung đột: thêm.** Không có sản phẩm 24, nên dòng "Áo polo nam" được thêm vào như một câu `INSERT` bình thường, với mọi ràng buộc được kiểm tra.

**Bước 2b – Có xung đột: sửa.** Sản phẩm 1 đã có, nên thay vì báo lỗi, hệ thống chạy phần `DO UPDATE` trên **dòng đang có**, với `excluded` là dòng vừa định thêm. Giá được sửa từ 150 thành 155, tồn kho từ 120 thành 130.

**Bước 3 – Kết quả.** "2 dòng bị ảnh hưởng": một dòng được thêm, một dòng được sửa.

## Chỉ sửa khi cần

Phần `DO UPDATE` có thể có thêm `WHERE` để quyết định có sửa hay không. Chẳng hạn, chỉ cập nhật giá khi giá mới **cao hơn** giá hiện tại, phòng khi nhà cung cấp gửi nhầm một bảng giá cũ:

```sql
INSERT INTO products (product_id, product_name, price, stock)
VALUES (1, 'Áo thun nam basic', 150, 130)
ON CONFLICT (product_id) DO UPDATE
SET price = excluded.price
WHERE excluded.price > products.price;
```

✓ Lệnh chạy thành công · 0 dòng bị ảnh hưởng.

"0 dòng bị ảnh hưởng": giá trong danh sách (150) thấp hơn giá hiện có (155), nên dòng không bị sửa, và cũng không có dòng mới nào được thêm.

> **Lưu ý.** Đừng để hai dòng có **cùng khóa** trong cùng một câu UPSERT. PostgreSQL báo lỗi vì một dòng không được sửa hai lần trong một câu lệnh, còn những hệ khác có thể xử lý theo những cách khó đoán. Nếu dữ liệu nhập có thể có dòng trùng, hãy khử trùng lặp trước khi UPSERT; bạn sẽ học cách làm ở bài A19.

> **Trên các hệ khác.** `INSERT … ON CONFLICT` có trên PostgreSQL (từ 9.5), SQLite (từ 3.24) và môi trường học. MySQL dùng cú pháp riêng: `INSERT … ON DUPLICATE KEY UPDATE price = VALUES(price);`. SQL Server và Oracle dùng câu lệnh `MERGE`, cũng là một phần của chuẩn SQL, có trên PostgreSQL từ phiên bản 15 và trên môi trường học: `MERGE INTO bảng_đích USING nguồn ON điều_kiện WHEN MATCHED THEN UPDATE … WHEN NOT MATCHED THEN INSERT …`. Một số hệ còn có `INSERT OR REPLACE` hay `REPLACE INTO`; hãy tránh chúng, vì chúng **xóa** dòng cũ rồi thêm dòng mới, làm mất những cột không được ghi lại và có thể vướng khóa ngoại.

## Kết luận

UPSERT gộp "thêm nếu chưa có" và "sửa nếu đã có" vào một câu lệnh:

- `INSERT … ON CONFLICT (cột) DO NOTHING` thêm những dòng chưa có và bỏ qua những dòng trùng;
- `INSERT … ON CONFLICT (cột) DO UPDATE SET cột = excluded.cột` sửa dòng đã có bằng giá trị của dòng vừa định thêm;
- cột trong `ON CONFLICT` phải là khóa chính hoặc có ràng buộc `UNIQUE`;
- `excluded` là dòng định thêm; tên bảng, như `products`, là dòng đang có;
- `DO UPDATE … WHERE` cho phép chỉ sửa khi thỏa điều kiện;
- UPSERT giúp các đoạn lệnh nhập dữ liệu chạy lại được nhiều lần mà không lỗi, tức là idempotent.

## Quiz

### Câu 1

Bảng `don_huy_luu_tru` đã có đơn 6, 12, 22 và 30. Câu lệnh sau thêm bao nhiêu dòng?

```sql
INSERT INTO don_huy_luu_tru (order_id, customer_id, order_date, total_amount)
VALUES (12, 9, DATE '2024-07-19', 1290),
       (38, 6, DATE '2025-12-28', 770)
ON CONFLICT (order_id) DO NOTHING;
```

- A. 0
- B. 1
- C. 2
- D. Câu lệnh báo lỗi

**Đáp án: B.** Đơn 12 đã có nên bị bỏ qua; đơn 38 chưa có nên được thêm. (Trong bài, đơn 38 đã được thêm từ trước, nên nếu chạy ở cuối bài, kết quả sẽ là 0.)

### Câu 2

Trong `ON CONFLICT (product_id) DO UPDATE SET price = excluded.price`, `excluded.price` là gì?

- A. Giá hiện có trong bảng
- B. Giá của dòng vừa định thêm mà bị trùng
- C. Giá đã bị xóa
- D. Giá trung bình của các dòng trùng

**Đáp án: B.** `excluded` chỉ dòng mà câu `INSERT` định thêm; dòng đang có trong bảng được gọi bằng tên bảng.

### Câu 3

Câu lệnh `INSERT INTO t (a, b) VALUES (1, 2) ON CONFLICT (a) DO NOTHING;` báo lỗi. Lý do nhiều khả năng nhất là gì?

- A. Cột `a` không có khóa chính hay ràng buộc `UNIQUE`
- B. `DO NOTHING` không hợp lệ
- C. Thiếu `DO UPDATE`
- D. Bảng `t` rỗng

**Đáp án: A.** Hệ thống chỉ phát hiện được "trùng" trên những cột có ràng buộc bảo đảm tính duy nhất.

### Câu 4

Sản phẩm 1 có giá 155. Câu lệnh sau làm gì?

```sql
INSERT INTO products (product_id, product_name, price, stock)
VALUES (1, 'Áo thun nam basic', 170, 130)
ON CONFLICT (product_id) DO UPDATE
SET price = excluded.price
WHERE excluded.price > products.price;
```

- A. Thêm một sản phẩm mới mã 1
- B. Sửa giá sản phẩm 1 thành 170, tồn kho giữ nguyên
- C. Sửa cả giá lẫn tồn kho
- D. Không làm gì

**Đáp án: B.** 170 lớn hơn 155, nên điều kiện đúng; chỉ cột `price` có trong `SET`, nên tồn kho không đổi.

### Câu 5

Vì sao nên tránh `INSERT OR REPLACE` hay `REPLACE INTO` khi muốn UPSERT?

- A. Vì chúng chạy chậm hơn
- B. Vì chúng xóa dòng cũ rồi thêm dòng mới, làm mất các cột không được ghi lại và có thể vướng khóa ngoại
- C. Vì chúng không thêm được dòng mới
- D. Vì chúng chỉ có trên PostgreSQL

**Đáp án: B.** UPSERT bằng `ON CONFLICT DO UPDATE` chỉ sửa những cột được liệt kê, và giữ nguyên dòng cũ.

## Thực hành

### Bài 1. Đồng bộ danh bạ khách hàng

Hệ thống chăm sóc khách hàng gửi sang ba dòng: khách 3 với số điện thoại mới `0905111222`, khách 11 với số điện thoại `0909333444`, và một khách mới mã 16, "Đinh Thị Mỹ", ở Huế, số điện thoại `0911555666`, tham gia ngày 02/01/2026. Hãy UPSERT vào bảng `customers` sao cho: khách đã có chỉ được cập nhật **số điện thoại**, khách mới được thêm với đầy đủ thông tin. Kiểm tra lại ba khách.

Gợi ý: những cột nào bắt buộc phải có khi **thêm** một khách mới? Những cột đó cũng phải có trong `VALUES`, kể cả với khách đã có.

**Lời giải**

```sql
INSERT INTO customers (customer_id, full_name, phone, city, joined_date)
VALUES (3, 'Lê Văn Cường', '0905111222', 'Đà Nẵng', DATE '2023-03-05'),
       (11, 'Lý Văn Minh', '0909333444', 'TP. Hồ Chí Minh', DATE '2024-05-20'),
       (16, 'Đinh Thị Mỹ', '0911555666', 'Huế', DATE '2026-01-02')
ON CONFLICT (customer_id) DO UPDATE
SET phone = excluded.phone;
```

✓ Lệnh chạy thành công · 3 dòng bị ảnh hưởng.

```sql
SELECT customer_id, full_name, phone, city
FROM customers
WHERE customer_id IN (3, 11, 16)
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | full_name | phone | city |
|---|---|---|---|
| 3 |   Lê Văn Cường | 0905111222 | Đà Nẵng |
| 11 | Lý Văn Minh | 0909333444 | TP. Hồ Chí Minh |
| 16 | Đinh Thị Mỹ | 0911555666 | Huế |

Khách 3 và 11 có số điện thoại mới, còn khách 16 được thêm vào. Hãy để ý tên của khách 3: trong `VALUES`, tên được viết "sạch" là `'Lê Văn Cường'`, nhưng trong bảng vẫn là tên cũ, có hai khoảng trắng ở đầu, vì `DO UPDATE` chỉ sửa cột `phone`. Nếu muốn đồng bộ cả tên, bạn phải thêm `full_name = excluded.full_name`, và nên cân nhắc kỹ: hệ thống nào là nguồn đáng tin cậy cho tên khách?

### Bài 2. Bộ đếm lượt xem

Website ghi nhận lượt xem sản phẩm theo từng đợt. Tạo bảng `luot_xem` (`product_id` là khóa chính, `so_luot` bắt buộc phải có), rồi ghi nhận ba đợt dữ liệu: đợt 1 có sản phẩm 6 được xem 1 lần; đợt 2 có sản phẩm 6 được xem 1 lần; đợt 3 có sản phẩm 6 được xem 3 lần và sản phẩm 7 được xem 2 lần. Mỗi đợt là một câu UPSERT **cộng dồn** số lượt. Cuối cùng, xem lại bảng.

Gợi ý: khi trùng, số lượt mới bằng số lượt đang có **cộng** số lượt của đợt mới. Cả ba đợt dùng cùng một khuôn câu lệnh.

**Lời giải**

```sql
CREATE TABLE luot_xem (
    product_id  INTEGER PRIMARY KEY REFERENCES products (product_id),
    so_luot     INTEGER NOT NULL
);

INSERT INTO luot_xem VALUES (6, 1)
ON CONFLICT (product_id) DO UPDATE SET so_luot = luot_xem.so_luot + excluded.so_luot;

INSERT INTO luot_xem VALUES (6, 1)
ON CONFLICT (product_id) DO UPDATE SET so_luot = luot_xem.so_luot + excluded.so_luot;

INSERT INTO luot_xem VALUES (6, 3), (7, 2)
ON CONFLICT (product_id) DO UPDATE SET so_luot = luot_xem.so_luot + excluded.so_luot;
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
SELECT * FROM luot_xem ORDER BY product_id;
```

**Kết quả:**

| product_id | so_luot |
|---|---|
| 6 | 5 |
| 7 | 2 |

Sản phẩm 6 có 5 lượt xem (1 + 1 + 3), sản phẩm 7 có 2 lượt. Ở đợt đầu, sản phẩm 6 chưa có trong bảng nên được thêm với 1 lượt; từ đợt thứ hai, nó đã có nên phần `DO UPDATE` cộng dồn. Đây là mẫu "bộ đếm" rất phổ biến: một câu lệnh duy nhất xử lý được cả lần đầu tiên lẫn những lần sau.

### Bài 3. Chỉ nhận giá mới hơn

Bảng giá của nhà cung cấp đôi khi gửi lặp lại những dòng cũ. Hãy UPSERT hai dòng sau vào `products`, chỉ cập nhật giá khi giá mới **khác** giá hiện có: sản phẩm 2 với giá 340, và sản phẩm 6 với giá 5990. Xem số dòng bị ảnh hưởng, rồi kiểm tra giá của hai sản phẩm.

Gợi ý: `DO UPDATE … WHERE excluded.price <> products.price`. Hai dòng cũng cần đủ những cột bắt buộc khi thêm mới.

**Lời giải**

```sql
INSERT INTO products (product_id, product_name, price, stock)
VALUES (2, 'Áo sơ mi nữ', 340, 45),
       (6, 'Điện thoại Nova 5', 5990, 25)
ON CONFLICT (product_id) DO UPDATE
SET price = excluded.price
WHERE excluded.price <> products.price;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT product_id, product_name, price
FROM products
WHERE product_id IN (2, 6)
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 2 | Áo sơ mi nữ | 340 |
| 6 | Điện thoại Nova 5 | 5990 |

"1 dòng bị ảnh hưởng": sản phẩm 2 được sửa giá từ 320 lên 340, còn sản phẩm 6 có giá không đổi nên bị bỏ qua. Thoạt nghe, sửa một giá thành chính nó cũng chẳng hại gì. Nhưng trên hệ thống thật, mỗi lần sửa có thể kéo theo việc ghi nhật ký, gửi thông báo "giá đã thay đổi" cho khách, hay cập nhật bộ nhớ đệm của website; bỏ qua những lần sửa không cần thiết giúp tránh tất cả những việc thừa đó.
