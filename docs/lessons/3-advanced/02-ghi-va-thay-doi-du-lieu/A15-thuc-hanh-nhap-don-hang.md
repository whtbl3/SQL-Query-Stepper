# Thực hành: Nhập đơn hàng

Website của cửa hàng không ghi thẳng đơn hàng vào database chính. Mỗi ngày, nó xuất ra hai bảng tạm: `don_moi` chứa các đơn mới đặt, và `dong_moi` chứa các dòng hàng của những đơn đó. Việc của bạn là viết quy trình **nhập** dữ liệu từ hai bảng tạm vào `orders` và `order_items`: đúng thứ tự, đúng giá, tính tổng tiền, giữ hàng trong kho, và xử lý được cả những ngày dữ liệu có vấn đề.

Bảng tạm (thường gọi là bảng **staging**) là cách làm rất phổ biến: dữ liệu từ bên ngoài được đổ vào một nơi riêng, được kiểm tra và làm sạch, rồi mới được chép sang các bảng chính. Nhờ đó, dữ liệu xấu không bao giờ chạm vào các bảng mà mọi báo cáo đang tin cậy.

## Chuẩn bị dữ liệu

```sql
CREATE TABLE don_moi (
    ma_don      INTEGER,
    ma_khach    INTEGER,
    ngay_dat    DATE,
    thanh_toan  VARCHAR
);

CREATE TABLE dong_moi (
    ma_don    INTEGER,
    ma_sp     INTEGER,
    so_luong  INTEGER
);

INSERT INTO don_moi VALUES
    (39, 12, DATE '2026-01-03', 'card'),
    (40, 1,  DATE '2026-01-04', 'cod');

INSERT INTO dong_moi VALUES
    (39, 8, 1), (39, 9, 2),
    (40, 4, 1), (40, 17, 3);
```

Hãy để ý rằng website không gửi đơn giá: giá bán phải lấy từ bảng `products` tại thời điểm nhập, đúng như ý nghĩa của cột `unit_price` mà bạn đã bàn ở bài A01.

## Bài 1. Nhập các đơn hàng

Chép các đơn trong `don_moi` vào `orders`. Đơn đặt qua website nên không có nhân viên phụ trách; trạng thái ban đầu là `'pending'`; tổng tiền tạm thời để trống, vì sẽ được tính ở Bài 3. Kiểm tra lại hai đơn vừa nhập.

Gợi ý: một câu `INSERT … SELECT`, với các giá trị hằng cho những cột không có trong bảng tạm. Tên cột trong `don_moi` khác tên cột trong `orders`, nên thứ tự là quan trọng.

**Lời giải**

```sql
INSERT INTO orders (order_id, customer_id, employee_id, order_date, status, payment_method, total_amount)
SELECT ma_don, ma_khach, NULL, ngay_dat, 'pending', thanh_toan, NULL
FROM don_moi;
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
SELECT order_id, customer_id, employee_id, order_date, status, payment_method, total_amount
FROM orders
WHERE order_id IN (SELECT ma_don FROM don_moi)
ORDER BY order_id;
```

**Kết quả:**

| order_id | customer_id | employee_id | order_date | status | payment_method | total_amount |
|---|---|---|---|---|---|---|
| 39 | 12 | NULL | 2026-01-03 | pending | card | NULL |
| 40 | 1 | NULL | 2026-01-04 | pending | cod | NULL |

Hai đơn được nhập. Câu `SELECT` có thể chứa giá trị hằng như `'pending'` hay `NULL`, và mỗi giá trị hằng được dùng cho mọi dòng. Đơn phải được nhập **trước** dòng hàng, vì `order_items` tham chiếu tới `orders`.

## Bài 2. Nhập các dòng hàng với giá hiện hành

Chép các dòng trong `dong_moi` vào `order_items`, với `unit_price` là giá hiện tại của sản phẩm trong bảng `products`. Kiểm tra bằng một câu `SELECT` hiện cả tên sản phẩm.

Gợi ý: câu `SELECT` trong `INSERT … SELECT` có thể có `JOIN`.

**Lời giải**

```sql
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
SELECT d.ma_don, d.ma_sp, d.so_luong, p.price
FROM dong_moi d
JOIN products p ON p.product_id = d.ma_sp;
```

✓ Lệnh chạy thành công · 4 dòng bị ảnh hưởng.

```sql
SELECT oi.order_id, p.product_name, oi.quantity, oi.unit_price
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
WHERE oi.order_id IN (39, 40)
ORDER BY oi.order_id, p.product_name;
```

**Kết quả:**

| order_id | product_name | quantity | unit_price |
|---|---|---|---|
| 39 | Hộp đựng tai nghe | 2 | 90 |
| 39 | Tai nghe Bluetooth Q2 | 1 | 650 |
| 40 | Quần jean nam | 1 | 420 |
| 40 | Ốp lưng điện thoại | 3 | 120 |

Bốn dòng hàng, mỗi dòng mang giá bán tại thời điểm nhập. Nếu ngày mai giá "Quần jean nam" thay đổi, dòng hàng của đơn 40 vẫn giữ giá 420, và doanh thu của đơn đó không bị ảnh hưởng. Hãy để ý một rủi ro: nếu một sản phẩm chưa có giá, `p.price` là `NULL`, và câu lệnh sẽ bị cột `unit_price NOT NULL` chặn lại; đó là một cách mà ràng buộc giúp bạn không bán một món hàng chưa có giá.

## Bài 3. Tính tổng tiền đơn hàng

Tính `total_amount` cho các đơn vừa nhập, từ các dòng hàng của chúng. Kiểm tra rằng tổng tiền mỗi đơn khớp với dòng hàng.

Gợi ý: một câu `UPDATE` với truy vấn con tương quan trong `SET`, như ở bài A10. `WHERE` phải giới hạn đúng những đơn vừa nhập, để không đụng tới 38 đơn cũ.

**Lời giải**

```sql
UPDATE orders
SET total_amount = (SELECT SUM(oi.quantity * oi.unit_price)
                    FROM order_items oi
                    WHERE oi.order_id = orders.order_id)
WHERE order_id IN (SELECT ma_don FROM don_moi);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
SELECT o.order_id, o.total_amount,
       SUM(oi.quantity * oi.unit_price) AS tong_dong_hang
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_id IN (39, 40)
GROUP BY o.order_id, o.total_amount
ORDER BY o.order_id;
```

**Kết quả:**

| order_id | total_amount | tong_dong_hang |
|---|---|---|
| 39 | 830 | 830 |
| 40 | 780 | 780 |

Đơn 39 có tổng 830, đơn 40 có tổng 780, khớp với dòng hàng. "2 dòng bị ảnh hưởng" xác nhận câu lệnh chỉ sửa hai đơn mới; nếu bạn thấy con số 40, nghĩa là `WHERE` đã bị bỏ quên, và tổng tiền của mọi đơn cũ vừa được tính lại, may mắn là ra đúng con số cũ.

## Bài 4. Giữ hàng trong kho

Trừ vào tồn kho của mỗi sản phẩm tổng số lượng của nó trong các dòng hàng vừa nhập. Kiểm tra tồn kho của bốn sản phẩm trước và sau.

Gợi ý: như Bài 2 của bài A10, nhưng số lượng lấy từ `dong_moi`.

**Lời giải**

```sql
SELECT product_id, product_name, stock
FROM products
WHERE product_id IN (SELECT ma_sp FROM dong_moi)
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | stock |
|---|---|---|
| 4 | Quần jean nam | 60 |
| 8 | Tai nghe Bluetooth Q2 | 80 |
| 9 | Hộp đựng tai nghe | 200 |
| 17 | Ốp lưng điện thoại | 500 |

```sql
UPDATE products
SET stock = stock - (SELECT SUM(d.so_luong)
                     FROM dong_moi d
                     WHERE d.ma_sp = products.product_id)
WHERE product_id IN (SELECT ma_sp FROM dong_moi);
```

✓ Lệnh chạy thành công · 4 dòng bị ảnh hưởng.

```sql
SELECT product_id, product_name, stock
FROM products
WHERE product_id IN (SELECT ma_sp FROM dong_moi)
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | stock |
|---|---|---|
| 4 | Quần jean nam | 59 |
| 8 | Tai nghe Bluetooth Q2 | 79 |
| 9 | Hộp đựng tai nghe | 198 |
| 17 | Ốp lưng điện thoại | 497 |

Tồn kho của bốn sản phẩm giảm đúng bằng số lượng đặt: 1 chiếc quần jean, 1 tai nghe, 2 hộp đựng tai nghe và 3 ốp lưng. Dùng `SUM` trong truy vấn con là cần thiết: nếu cùng một sản phẩm xuất hiện trong nhiều đơn của cùng một đợt nhập, mọi số lượng của nó phải được cộng lại trước khi trừ.

## Bài 5. Ngày dữ liệu có vấn đề

Hôm sau, website gửi lại đơn 40 (do lỗi đồng bộ) cùng một đơn mới, đơn 41, nhưng đơn 41 ghi mã khách là 99, một khách không tồn tại. Hãy:

1. thử nhập lại toàn bộ `don_moi` bằng `ON CONFLICT DO NOTHING`, và giải thích vì sao vẫn lỗi;
2. tìm những đơn trong `don_moi` có mã khách không tồn tại;
3. nhập những đơn hợp lệ còn lại, bỏ qua đơn trùng, và để đơn 41 lại cho bộ phận chăm sóc khách hàng kiểm tra.

```sql
DELETE FROM don_moi;

INSERT INTO don_moi VALUES
    (40, 1,  DATE '2026-01-04', 'cod'),
    (41, 99, DATE '2026-01-05', 'bank');
```

Gợi ý: `ON CONFLICT` chỉ xử lý trùng khóa; một dòng vi phạm khóa ngoại vẫn làm cả câu lệnh bị từ chối. Bạn đã học cách tìm những dòng "không có dòng tương ứng ở bảng khác" bằng `NOT EXISTS` ở bài I24.

**Lời giải**

```sql
INSERT INTO orders (order_id, customer_id, employee_id, order_date, status, payment_method)
SELECT ma_don, ma_khach, NULL, ngay_dat, 'pending', thanh_toan
FROM don_moi
ON CONFLICT (order_id) DO NOTHING;
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "customer_id: 99" does not exist in the referenced table
```

```sql
SELECT d.ma_don, d.ma_khach
FROM don_moi d
WHERE NOT EXISTS (SELECT 1 FROM customers c WHERE c.customer_id = d.ma_khach);
```

**Kết quả:**

| ma_don | ma_khach |
|---|---|
| 41 | 99 |

```sql
INSERT INTO orders (order_id, customer_id, employee_id, order_date, status, payment_method)
SELECT ma_don, ma_khach, NULL, ngay_dat, 'pending', thanh_toan
FROM don_moi d
WHERE EXISTS (SELECT 1 FROM customers c WHERE c.customer_id = d.ma_khach)
ON CONFLICT (order_id) DO NOTHING;
```

✓ Lệnh chạy thành công · 0 dòng bị ảnh hưởng.

Câu lệnh đầu bị từ chối hoàn toàn: `ON CONFLICT` bỏ qua được đơn 40 bị trùng, nhưng không cứu được đơn 41 vi phạm khóa ngoại, và vì một câu `INSERT` hoặc thành công trọn vẹn hoặc không thêm gì, cả hai đơn đều không được xử lý. Sau khi lọc bằng `EXISTS`, câu lệnh cuối chạy được, với "0 dòng bị ảnh hưởng": đơn 40 đã có nên bị bỏ qua, đơn 41 bị lọc ra. Đây chính là giá trị của bảng staging: dữ liệu xấu được phát hiện và giữ lại ở bảng tạm, trong khi dữ liệu tốt vẫn được nhập, và bảng chính không bao giờ bị "nhiễm bẩn".

Năm bước của bài này, nhập đơn, nhập dòng hàng, tính tổng, giữ hàng, xử lý dữ liệu lỗi, là khung của gần như mọi quy trình nhập dữ liệu. Nhưng còn một vấn đề chưa được giải quyết: nếu quy trình bị gián đoạn giữa bước 2 và bước 3, bạn sẽ có những đơn hàng không có tổng tiền. Chương Transactions sẽ cho bạn cách gộp cả năm bước thành một khối duy nhất.
