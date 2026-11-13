# BEGIN, COMMIT, ROLLBACK và lỗi giữa chừng

*4 phút đọc*

Ở bài A22, transaction bảo vệ bạn khỏi những sự cố từ bên ngoài: ứng dụng bị treo, mất kết nối, máy chủ sập. Nhưng trong thực tế, nguyên nhân phổ biến hơn nhiều lại đến từ bên trong: một câu lệnh **bị lỗi** giữa transaction. Một mã sản phẩm gõ nhầm, một dòng hàng bị trùng, một số lượng vi phạm `CHECK`. Khi đó, những câu lệnh đã chạy thành công trước câu lỗi sẽ ra sao? Và nếu bạn vẫn gõ `COMMIT`, điều gì được lưu?

Câu trả lời không giống nhau giữa các hệ quản trị, và hiểu sai nó là nguồn gốc của những lỗi rất khó phát hiện. Bài này đi qua vòng đời đầy đủ của một transaction, với một ví dụ quen thuộc: ghi một đơn hàng mới.

## Vòng đời của một transaction

Một phiên làm việc với database luôn ở một trong hai trạng thái:

| Trạng thái | Cách vào | Mỗi câu lệnh được lưu khi nào? |
|---|---|---|
| Không có transaction (autocommit) | mặc định, hoặc sau `COMMIT`, `ROLLBACK` | ngay khi chạy xong |
| Đang trong một transaction | `BEGIN TRANSACTION` | khi transaction được `COMMIT` |

Từ đó suy ra vài quy tắc. Không thể mở một transaction khi đang ở trong một transaction khác. Và `COMMIT`, `ROLLBACK` chỉ có nghĩa khi đang có một transaction để kết thúc:

```sql
COMMIT;
```

**Lỗi**

```text
TransactionContext Error: cannot commit - no transaction is active
```

Thông báo lỗi nói đúng điều đó: không có transaction nào đang mở để xác nhận.

## Một đơn hàng, bốn câu lệnh

Khách hàng số 12 đặt một tai nghe Bluetooth Q2 (sản phẩm 8, giá 650) và hai hộp đựng tai nghe (sản phẩm 9, giá 90). Ghi đơn hàng này gồm bốn việc: thêm đơn vào `orders`, thêm hai dòng hàng vào `order_items`, và trừ tồn kho của hai sản phẩm. Bốn việc phải cùng thành công:

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO orders (order_id, customer_id, employee_id, order_date,
                    status, payment_method, total_amount)
VALUES (39, 12, NULL, DATE '2026-01-03', 'pending', 'card', 830);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES (39, 8, 1, 650),
       (39, 9, 2, 90);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
UPDATE products
SET stock = stock - CASE product_id WHEN 8 THEN 1 WHEN 9 THEN 2 END
WHERE product_id IN (8, 9);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

Trước khi xác nhận, hãy kiểm tra. Bên trong transaction, bạn nhìn thấy mọi thay đổi của chính mình, nên đây là lúc tốt nhất để so tổng tiền đã ghi với tổng của các dòng hàng:

```sql
SELECT o.total_amount,
       SUM(oi.quantity * oi.unit_price) AS tong_dong_hang
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_id = 39
GROUP BY o.total_amount;
```

**Kết quả:**

| total_amount | tong_dong_hang |
|---|---|
| 830 | 830 |

Hai con số khớp nhau, nên có thể xác nhận:

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

Đơn hàng 39 giờ đã được lưu vĩnh viễn, cùng hai dòng hàng, và tồn kho tai nghe giảm từ 80 xuống 79.

## Câu lệnh được xử lý như thế nào?

Ngay sau đó, khách hàng số 1 đặt một quần jean nam (sản phẩm 4, giá 420) và một bình giữ nhiệt 500ml (sản phẩm 19, giá 220). Nhân viên gõ nhầm mã bình giữ nhiệt thành 99. Hãy theo dõi transaction này qua từng bước.

**Bước 1 – Mở transaction.**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

**Bước 2 – Thêm đơn hàng.** Câu lệnh thành công, như ở đơn trước.

```sql
INSERT INTO orders (order_id, customer_id, employee_id, order_date,
                    status, payment_method, total_amount)
VALUES (40, 1, NULL, DATE '2026-01-04', 'pending', 'cod', 640);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

**Bước 3 – Thêm dòng hàng, và một lỗi.** Sản phẩm 99 không tồn tại, nên khóa ngoại từ chối câu lệnh. Như bạn đã biết từ bài A07, cả câu lệnh bị từ chối, kể cả dòng hàng hợp lệ của sản phẩm 4.

```sql
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES (40, 4, 1, 420),
       (40, 99, 1, 220);
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "product_id: 99" does not exist in the referenced table
```

Nhưng hậu quả không dừng ở câu lệnh đó: **cả transaction** bị đánh dấu là hỏng.

**Bước 4 – Transaction hỏng từ chối mọi câu lệnh.** Kể cả một câu `SELECT` vô hại cũng không chạy được:

```sql
SELECT order_id, status FROM orders WHERE order_id = 40;
```

**Lỗi**

```text
TransactionContext Error: Current transaction is aborted (please ROLLBACK)
```

Thông báo lỗi chỉ cho bạn lối ra duy nhất: kết thúc transaction bằng `ROLLBACK`.

**Bước 5 – Nếu bạn vẫn gõ COMMIT?** Câu lệnh báo thành công:

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

**Bước 6 – Kiểm tra.** Đơn hàng 40 không hề tồn tại:

```sql
SELECT COUNT(*) AS so_don_40 FROM orders WHERE order_id = 40;
```

**Kết quả:**

| so_don_40 |
|---|
| 0 |

Một transaction hỏng không thể được xác nhận. `COMMIT` lúc này thực chất là `ROLLBACK`: mọi thay đổi, kể cả câu `INSERT` thành công ở bước 2, đều bị hủy. Đây là một cái bẫy: dòng "Lệnh chạy thành công" dễ khiến bạn tưởng đơn hàng đã được lưu. Khi có lỗi, hãy luôn viết `ROLLBACK` một cách tường minh, rồi kiểm tra lại.

## Làm lại cho đúng

Sau một transaction thất bại, database trở về đúng trạng thái trước `BEGIN TRANSACTION`. Không có gì phải dọn dẹp: bạn chỉ cần sửa lỗi và chạy lại cả transaction từ đầu.

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO orders (order_id, customer_id, employee_id, order_date,
                    status, payment_method, total_amount)
VALUES (40, 1, NULL, DATE '2026-01-04', 'pending', 'cod', 640);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES (40, 4, 1, 420),
       (40, 19, 1, 220);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
UPDATE products SET stock = stock - 1 WHERE product_id IN (4, 19);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

```sql
SELECT oi.product_id, p.product_name, oi.quantity, p.stock
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
WHERE oi.order_id = 40
ORDER BY oi.product_id;
```

**Kết quả:**

| product_id | product_name | quantity | stock |
|---|---|---|---|
| 4 | Quần jean nam | 1 | 59 |
| 19 | Bình giữ nhiệt 500ml | 1 | 74 |

Lần này, đơn hàng 40 có đủ hai dòng hàng, và tồn kho của hai sản phẩm đều giảm 1.

> **Lưu ý.** Trong môi trường học, một số lỗi được phát hiện **trước khi** câu lệnh chạy, chẳng hạn gõ sai tên bảng hay tên cột, không làm hỏng transaction; còn lỗi khi đang chạy, như vi phạm ràng buộc hay sai kiểu dữ liệu, thì có. PostgreSQL coi mọi lỗi như nhau. Đừng xây dựng thói quen dựa vào sự khác biệt đó: có lỗi là `ROLLBACK`.

> **Trên các hệ khác.** PostgreSQL xử lý giống môi trường học: transaction hỏng từ chối mọi câu lệnh cho tới khi kết thúc, và `COMMIT` khi đó trả về `ROLLBACK`. MySQL (InnoDB) thì khác hẳn: với phần lớn các lỗi, như trùng khóa hay vi phạm khóa ngoại, chỉ **câu lệnh lỗi** bị hủy, transaction vẫn tiếp tục, và `COMMIT` sẽ lưu mọi câu lệnh đã thành công. Với đơn hàng 40, MySQL sẽ lưu một đơn hàng không có dòng hàng nào. SQL Server với thiết lập mặc định cũng thường chỉ hủy câu lệnh lỗi, trừ khi bật `SET XACT_ABORT ON`. Vì vậy, ở bất kỳ hệ nào, quy tắc an toàn vẫn là: phát hiện lỗi, rồi tự `ROLLBACK`. Một khác biệt nữa: trên MySQL và Oracle, các câu lệnh tạo hay sửa cấu trúc bảng (`CREATE TABLE`, `ALTER TABLE`…) tự động `COMMIT` transaction đang mở, nên không thể hủy chúng bằng `ROLLBACK`.

## Kết luận

Viết transaction đúng là biết cách kết thúc nó, nhất là khi có lỗi:

- ngoài transaction, mỗi câu lệnh được lưu ngay (autocommit); `BEGIN TRANSACTION` chuyển sang chế độ "chỉ lưu khi `COMMIT`";
- không lồng transaction; `COMMIT` hay `ROLLBACK` khi không có transaction nào đang mở sẽ báo lỗi;
- bên trong transaction, bạn thấy mọi thay đổi của mình: hãy kiểm tra trước khi `COMMIT`;
- một câu lệnh lỗi làm transaction **hỏng**: mọi câu lệnh sau đó bị từ chối, và `COMMIT` thực chất là `ROLLBACK`;
- khi có lỗi, hãy `ROLLBACK` tường minh, sửa lỗi, rồi chạy lại cả transaction từ đầu;
- MySQL chỉ hủy câu lệnh lỗi và `COMMIT` sẽ lưu phần còn lại, nên tự `ROLLBACK` là thói quen bắt buộc.

## Quiz

### Câu 1

Bạn chạy `BEGIN TRANSACTION;` rồi lại chạy `BEGIN TRANSACTION;` lần nữa. Chuyện gì xảy ra?

- A. Một transaction con được mở bên trong transaction đầu
- B. Câu lệnh thứ hai báo lỗi, vì đã có một transaction đang mở
- C. Transaction đầu được `COMMIT`, rồi một transaction mới được mở
- D. Không có gì xảy ra

**Đáp án: B.** Transaction không lồng nhau được; cần kết thúc transaction đang mở trước.

### Câu 2

Trong một transaction, câu `INSERT` thứ hai vi phạm khóa chính. Ngay sau đó, bạn chạy một câu `SELECT`. Trong môi trường học, kết quả là gì?

- A. `SELECT` chạy bình thường
- B. `SELECT` bị từ chối, vì transaction đã hỏng
- C. `SELECT` chỉ thấy dữ liệu trước transaction
- D. Transaction tự động được `COMMIT`

**Đáp án: B.** Sau một lỗi, transaction chỉ còn một lối ra là `ROLLBACK`.

### Câu 3

Một transaction gồm: `INSERT` đơn hàng (thành công), `INSERT` dòng hàng (lỗi khóa ngoại), `COMMIT`. Trong môi trường học hay PostgreSQL, điều gì được lưu?

- A. Đơn hàng, không có dòng hàng
- B. Không có gì cả
- C. Đơn hàng và các dòng hàng hợp lệ
- D. `COMMIT` báo lỗi và chờ bạn sửa

**Đáp án: B.** Transaction hỏng không thể được xác nhận; `COMMIT` khi đó hủy mọi thay đổi, mà không báo lỗi.

### Câu 4

Cùng transaction như Câu 3, nhưng chạy trên MySQL (InnoDB). Điều gì được lưu?

- A. Không có gì cả
- B. Đơn hàng, vì MySQL chỉ hủy câu lệnh bị lỗi
- C. Đơn hàng và dòng hàng lỗi
- D. MySQL không cho chạy `COMMIT` sau lỗi

**Đáp án: B.** Đây là lý do phải tự `ROLLBACK` khi có lỗi, thay vì trông chờ vào hành vi của hệ quản trị.

### Câu 5

Cách nào là thói quen tốt nhất khi viết một transaction?

- A. Luôn `COMMIT` ở cuối, dù có lỗi hay không
- B. Sau mỗi câu lệnh, kiểm tra lỗi; có lỗi thì `ROLLBACK`; trước khi `COMMIT`, kiểm tra lại kết quả
- C. Gộp mọi câu lệnh trong ngày vào một transaction lớn
- D. Không dùng transaction, mà sửa tay khi có lỗi

**Đáp án: B.** C giữ transaction mở quá lâu và làm mất toàn bộ công việc trong ngày nếu có một lỗi; bài A24 sẽ cho thấy thêm một lý do để giữ transaction thật ngắn.

## Thực hành

### Bài 1. Ghi một đơn hàng hoàn chỉnh

Khách hàng số 5 đặt một áo sơ mi nữ (sản phẩm 2) và hai ốp lưng điện thoại (sản phẩm 17) ngày 05/01/2026, thanh toán `'bank'`. Trong một transaction, hãy: thêm đơn 41 với trạng thái `'pending'` và tổng tiền để trống; thêm hai dòng hàng với đơn giá **lấy từ bảng `products`**; tính tổng tiền của đơn từ các dòng hàng; trừ tồn kho. Kiểm tra tổng tiền trước khi `COMMIT`.

Gợi ý: `INSERT … SELECT` lấy được đơn giá từ `products`, như ở bài A15; tổng tiền là một `UPDATE` với truy vấn con.

**Lời giải**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO orders (order_id, customer_id, employee_id, order_date,
                    status, payment_method, total_amount)
VALUES (41, 5, NULL, DATE '2026-01-05', 'pending', 'bank', NULL);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
SELECT 41, product_id,
       CASE product_id WHEN 2 THEN 1 WHEN 17 THEN 2 END,
       price
FROM products
WHERE product_id IN (2, 17);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
UPDATE orders
SET total_amount = (SELECT SUM(quantity * unit_price)
                    FROM order_items
                    WHERE order_id = 41)
WHERE order_id = 41;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE products
SET stock = stock - CASE product_id WHEN 2 THEN 1 WHEN 17 THEN 2 END
WHERE product_id IN (2, 17);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
SELECT total_amount FROM orders WHERE order_id = 41;
```

**Kết quả:**

| total_amount |
|---|
| 560 |

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

Tổng tiền là 560 (320 + 2 × 120), đúng như mong đợi, nên đơn hàng được xác nhận. Nếu tổng tiền là `NULL`, chẳng hạn vì câu `INSERT` dòng hàng không thêm được dòng nào, đó là lúc để `ROLLBACK` thay vì `COMMIT`.

### Bài 2. Một dòng hàng bị nhập hai lần

Khách hàng số 8 đặt một sạc nhanh 20W (sản phẩm 10, giá 250) ngày 06/01/2026, thanh toán `'cod'`. Nhân viên thêm đơn 42 và dòng hàng, rồi khách xin đổi thành 3 chiếc, và nhân viên lại thêm **một dòng hàng nữa** cho sản phẩm 10 với số lượng 3. Hãy chạy đúng các bước đó trong một transaction, quan sát lỗi, kết thúc transaction đúng cách, và kiểm tra rằng không có gì được lưu. Sau đó, ghi lại đơn hàng cho đúng, với một dòng hàng duy nhất gồm 3 chiếc.

Gợi ý: khóa chính của `order_items` là cặp `(order_id, product_id)`.

**Lời giải**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO orders (order_id, customer_id, employee_id, order_date,
                    status, payment_method, total_amount)
VALUES (42, 8, NULL, DATE '2026-01-06', 'pending', 'cod', 250);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES (42, 10, 1, 250);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES (42, 10, 3, 250);
```

**Lỗi**

```text
Constraint Error: PRIMARY KEY or UNIQUE constraint violation: duplicate key "42, 10"
```

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

```sql
SELECT COUNT(*) AS so_dong FROM order_items WHERE order_id = 42;
```

**Kết quả:**

| so_dong |
|---|
| 0 |

Dòng hàng thứ hai vi phạm khóa chính, transaction bị hỏng, và `ROLLBACK` hủy cả đơn hàng lẫn dòng hàng đầu tiên. Giờ hãy ghi lại cho đúng:

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO orders (order_id, customer_id, employee_id, order_date,
                    status, payment_method, total_amount)
VALUES (42, 8, NULL, DATE '2026-01-06', 'pending', 'cod', 750);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES (42, 10, 3, 250);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE products SET stock = stock - 3 WHERE product_id = 10;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

```sql
SELECT o.order_id, o.total_amount, oi.quantity
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_id = 42;
```

**Kết quả:**

| order_id | total_amount | quantity |
|---|---|---|
| 42 | 750 | 3 |

Trên MySQL, nếu bạn `COMMIT` thay vì `ROLLBACK` sau lỗi, đơn hàng 42 sẽ được lưu với 1 chiếc sạc và tổng tiền 250, trong khi khách muốn 3 chiếc. Câu `ROLLBACK` tường minh cho cùng một kết quả an toàn trên mọi hệ.

### Bài 3. Lưới an toàn cho một câu UPDATE

Cửa hàng hủy các đơn hàng còn ở trạng thái `'pending'` được đặt **trước ngày 20/12/2025**. Một đồng nghiệp đã viết câu lệnh nhưng quên điều kiện ngày. Hãy chạy câu lệnh đó trong một transaction, kiểm tra số đơn bị ảnh hưởng, nhận ra sai sót, hủy, rồi chạy lại với điều kiện đúng.

Gợi ý: đếm số đơn đã bị đổi thành `'cancelled'` ngay trong transaction; trong dữ liệu gốc chỉ có 4 đơn bị hủy.

**Lời giải**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE orders SET status = 'cancelled' WHERE status = 'pending';
```

✓ Lệnh chạy thành công · 7 dòng bị ảnh hưởng.

```sql
SELECT COUNT(*) AS so_don_huy FROM orders WHERE status = 'cancelled';
```

**Kết quả:**

| so_don_huy |
|---|
| 11 |

Mười một đơn bị hủy: 4 đơn cũ, cộng 7 đơn vừa bị đổi, gồm cả những đơn bạn vừa ghi trong bài này. Rõ ràng có gì đó sai. May mắn là chưa có gì được lưu:

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE orders SET status = 'cancelled'
WHERE status = 'pending' AND order_date < DATE '2025-12-20';
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT order_id, order_date, status
FROM orders
WHERE status = 'cancelled' AND order_date >= DATE '2025-12-01';
```

**Kết quả:**

| order_id | order_date | status |
|---|---|---|
| 36 | 2025-12-18 | cancelled |

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

Chỉ đơn 36 bị hủy, đúng như yêu cầu. Bài A08 khuyên bạn chạy thử một câu `SELECT` trước mỗi câu `UPDATE`; transaction cho bạn thêm một lớp bảo vệ nữa: chạy thật, nhìn kết quả thật, rồi mới quyết định giữ hay hủy.
