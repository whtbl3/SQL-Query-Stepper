# UPDATE với WHERE

*4 phút đọc*

Dữ liệu không đứng yên. Khách hàng đổi số điện thoại, đơn hàng chuyển từ "đang giao" sang "đã giao", nhà cung cấp tăng giá nhập nên cửa hàng phải tăng giá bán. Mỗi thay đổi như vậy là một lần **sửa** những dòng đã có, và câu lệnh để làm việc đó là `UPDATE`.

`UPDATE` có lẽ là câu lệnh nguy hiểm nhất mà bạn học cho tới giờ. Một câu `SELECT` viết sai chỉ cho ra kết quả sai; một câu `UPDATE` viết sai sẽ **làm hỏng dữ liệu**, có khi trên hàng nghìn dòng cùng lúc. Bài này dạy bạn cách viết `UPDATE`, và quan trọng hơn, những thói quen để không bao giờ phải hối hận vì nó.

## Cú pháp

```sql
UPDATE tên_bảng
SET cột_1 = giá_trị_1,
    cột_2 = giá_trị_2
WHERE điều_kiện;
```

`SET` cho biết sửa cột nào thành giá trị gì; `WHERE` cho biết sửa **những dòng nào**, theo đúng cách `WHERE` lọc dòng trong `SELECT`. Khách 3 vừa cung cấp số điện thoại:

```sql
UPDATE customers
SET phone = '0905123456'
WHERE customer_id = 3;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

"1 dòng bị ảnh hưởng": đúng một khách được sửa. Con số này là thông tin đầu tiên bạn nên nhìn sau mỗi câu `UPDATE`. Nếu bạn định sửa một khách mà con số là 15, có điều gì đó đã sai.

Một câu `UPDATE` có thể sửa nhiều cột cùng lúc. Đơn 34 vừa được giao ngày 30/12/2025:

```sql
UPDATE orders
SET status = 'delivered',
    delivered_date = DATE '2025-12-30'
WHERE order_id = 34;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT order_id, status, delivered_date FROM orders WHERE order_id = 34;
```

**Kết quả:**

| order_id | status | delivered_date |
|---|---|---|
| 34 | delivered | 2025-12-30 |

## Giá trị mới tính từ giá trị cũ

Vế phải của `SET` có thể là một biểu thức dùng chính các cột của dòng đang được sửa. Nhà cung cấp tăng giá điện thoại, và cửa hàng tăng giá bán 10%:

```sql
SELECT product_id, product_name, price, ROUND(price * 1.1) AS gia_moi
FROM products
WHERE category_id = 6;
```

**Kết quả:**

| product_id | product_name | price | gia_moi |
|---|---|---|---|
| 6 | Điện thoại Nova 5 | 5990 | 6589 |
| 7 | Điện thoại Nova 5 Pro | 8990 | 9889 |

```sql
UPDATE products
SET price = ROUND(price * 1.1)
WHERE category_id = 6;
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

Hãy để ý thứ tự làm việc ở đây: **chạy `SELECT` với đúng điều kiện `WHERE` trước**, xem những dòng nào sẽ bị sửa và giá trị mới sẽ là bao nhiêu, rồi mới chạy `UPDATE`. Đây là thói quen quan trọng nhất của bài: một câu `SELECT` không làm hỏng được gì, nên hãy dùng nó để "tập dượt" trước mỗi lần sửa dữ liệu.

```sql
SELECT product_id, product_name, price
FROM products
WHERE category_id = 6;
```

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 6 | Điện thoại Nova 5 | 6589 |
| 7 | Điện thoại Nova 5 Pro | 9889 |

## Câu lệnh được xử lý như thế nào?

Hãy xem kỹ câu lệnh tăng giá ở trên.

**Bước 1 – Tìm các dòng thỏa WHERE.** Trong 20 sản phẩm, có 2 sản phẩm thuộc danh mục 6.

**Bước 2 – Tính giá trị mới cho từng dòng.** Biểu thức `ROUND(price * 1.1)` được tính với giá **cũ** của chính dòng đó: 5990 thành 6589, 8990 thành 9889.

**Bước 3 – Kiểm tra ràng buộc.** Giá mới phải hợp lệ với kiểu `INTEGER` của cột và mọi ràng buộc khác. Nếu một dòng vi phạm, cả câu lệnh bị từ chối và không dòng nào bị sửa.

**Bước 4 – Ghi giá trị mới.** Hai dòng được sửa; những dòng không thỏa `WHERE` giữ nguyên.

Một chi tiết của bước 2: mọi biểu thức trong `SET` đều dùng giá trị **trước khi sửa**. Vì vậy `SET a = b, b = a` hoán đổi giá trị của hai cột, chứ không làm hai cột bằng nhau.

## Khi quên WHERE

`WHERE` không bắt buộc, và đó chính là điều đáng sợ. Một câu `UPDATE` không có `WHERE` sửa **mọi dòng** của bảng. Để thấy rõ mà không làm hỏng bảng thật, hãy thử trên một bản sao:

```sql
CREATE TABLE products_thu AS SELECT * FROM products;

UPDATE products_thu SET stock = 0;
```

✓ Lệnh chạy thành công · 20 dòng bị ảnh hưởng.

Người viết định đặt tồn kho của **một** sản phẩm về 0, nhưng quên dòng `WHERE product_id = …`, và cả 20 sản phẩm đều "hết hàng". Trên một website thật, mọi sản phẩm sẽ lập tức hiện chữ "Tạm hết hàng", và không có lệnh nào khôi phục được dữ liệu cũ, trừ khi có bản sao lưu.

Vài thói quen giúp bạn tránh tai nạn này:

- **Viết `WHERE` trước, rồi mới viết `SET`.** Khi soạn câu lệnh, hãy gõ `UPDATE bảng WHERE …` trước, rồi chèn `SET` vào giữa.
- **Tập dượt bằng `SELECT`** với đúng điều kiện `WHERE`, như ở phần trên.
- **Xem số dòng bị ảnh hưởng** ngay sau khi chạy.
- **Dùng transaction** để có thể hoàn tác nếu con số không đúng. Bạn sẽ học cách làm điều này ở chương Transactions.

## Ràng buộc vẫn được kiểm tra

Mọi ràng buộc đã học ở chương trước vẫn có hiệu lực khi sửa dữ liệu. Không thể đặt tồn kho về `NULL`, vì cột `stock` là `NOT NULL`:

```sql
UPDATE products SET stock = NULL WHERE product_id = 1;
```

**Lỗi**

```text
Constraint Error: NOT NULL constraint failed: products.stock
```

Cũng không thể đổi mã của một sản phẩm đã có trong đơn hàng, vì các dòng hàng đang tham chiếu tới mã cũ:

```sql
UPDATE products SET product_id = 101 WHERE product_id = 1;
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "product_id: 1" is still referenced by a foreign key in a different table. If this is an unexpected constraint violation, please refer to our foreign key limitations in the documentation
```

Nói chung, **đừng sửa khóa chính**. Khóa chính là danh tính của một dòng; nếu nó có thể thay đổi, nó không phải là một lựa chọn khóa tốt.

> **Trên các hệ khác.** Phép hoán đổi `SET a = b, b = a` cho kết quả khác nhau giữa các hệ. PostgreSQL, SQL Server và môi trường học tính mọi biểu thức với giá trị cũ, nên hai cột được hoán đổi. MySQL tính lần lượt từ trái sang phải: sau `a = b`, giá trị mới của `a` được dùng cho `b = a`, nên cả hai cột đều bằng giá trị cũ của `b`. Nếu cần viết câu lệnh chạy giống nhau ở mọi nơi, đừng để một biểu thức trong `SET` phụ thuộc vào một cột vừa được sửa trong cùng câu lệnh.

## Kết luận

`UPDATE` sửa dữ liệu đã có, và cần được dùng cẩn trọng:

- `UPDATE bảng SET cột = giá_trị, … WHERE điều_kiện` sửa những dòng thỏa điều kiện;
- giá trị mới có thể tính từ giá trị cũ của chính dòng đó, như `price = ROUND(price * 1.1)`;
- thiếu `WHERE`, mọi dòng của bảng đều bị sửa;
- hãy tập dượt bằng một câu `SELECT` với cùng `WHERE`, và luôn kiểm tra số dòng bị ảnh hưởng;
- ràng buộc vẫn được kiểm tra; vi phạm ở một dòng thì cả câu lệnh bị từ chối;
- tránh sửa khóa chính, đặc biệt là khóa đang được bảng khác tham chiếu.

## Quiz

### Câu 1

Bảng `customers` có 15 dòng. Câu lệnh `UPDATE customers SET city = 'Hà Nội';` sửa bao nhiêu dòng?

- A. 0
- B. 1
- C. 5
- D. 15

**Đáp án: D.** Không có `WHERE`, mọi dòng đều bị sửa: cả 15 khách đều thành người Hà Nội.

### Câu 2

Vì sao nên chạy một câu `SELECT` với cùng điều kiện `WHERE` trước khi chạy `UPDATE`?

- A. Vì `UPDATE` cần `SELECT` để chạy được
- B. Để xem trước những dòng sẽ bị sửa và giá trị mới, mà không làm thay đổi dữ liệu
- C. Để `UPDATE` chạy nhanh hơn
- D. Không cần thiết

**Đáp án: B.** `SELECT` không làm hỏng được gì, nên là cách tập dượt an toàn.

### Câu 3

Sản phẩm có `price` là 200. Sau câu lệnh `UPDATE products SET price = price * 2, stock = stock + 1 WHERE product_id = 5;`, giá của sản phẩm 5 là bao nhiêu?

- A. 200
- B. 400
- C. 401
- D. Câu lệnh báo lỗi

**Đáp án: B.** `price * 2` dùng giá cũ 200; phần `stock = stock + 1` chỉ sửa cột `stock`.

### Câu 4

Câu lệnh sau báo "0 dòng bị ảnh hưởng". Lý do nhiều khả năng nhất là gì?

```sql
UPDATE products SET stock = stock - 2 WHERE product_name = 'Tai nghe';
```

- A. Cột `stock` là `NOT NULL`
- B. Không có sản phẩm nào có tên **chính xác** là `'Tai nghe'`
- C. `UPDATE` không dùng được với `WHERE` trên cột chuỗi
- D. Bảng `products` bị khóa

**Đáp án: B.** Các sản phẩm tên là "Tai nghe Bluetooth Q2" hay "Tai nghe chụp tai Studio". "0 dòng bị ảnh hưởng" không phải là lỗi, nên rất dễ bị bỏ qua; đây là lý do phải luôn nhìn vào con số đó.

✓ Lệnh chạy thành công · 0 dòng bị ảnh hưởng.

### Câu 5

Vì sao câu lệnh `UPDATE products SET product_id = 101 WHERE product_id = 1;` bị từ chối?

- A. Vì không được sửa cột số nguyên
- B. Vì sản phẩm 1 đang được các dòng hàng tham chiếu qua khóa ngoại
- C. Vì mã 101 quá lớn
- D. Vì thiếu `SET` cho các cột khác

**Đáp án: B.** Đổi mã sẽ khiến các dòng hàng trỏ tới một sản phẩm không còn tồn tại.

## Thực hành

### Bài 1. Cập nhật thông tin liên hệ

Khách 7 vừa cung cấp email `giang.do@mail.vn` và số điện thoại `0911222333`. Hãy cập nhật, rồi xem lại `customer_id`, `full_name`, `email`, `phone` của khách này.

Gợi ý: một câu `UPDATE`, hai cột trong `SET`, và một điều kiện `WHERE` trên khóa chính.

**Lời giải**

```sql
UPDATE customers
SET email = 'giang.do@mail.vn',
    phone = '0911222333'
WHERE customer_id = 7;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT customer_id, full_name, email, phone FROM customers WHERE customer_id = 7;
```

**Kết quả:**

| customer_id | full_name | email | phone |
|---|---|---|---|
| 7 | Đỗ Văn Giang | giang.do@mail.vn | 0911222333 |

Điều kiện trên khóa chính là cách an toàn nhất để sửa đúng **một** dòng: khóa chính không bao giờ trùng, nên câu lệnh không thể vô tình sửa nhầm khách khác. Khách 7 giờ không còn là "khách không có cách liên lạc" trong bảng kiểm tra chất lượng dữ liệu của bài I50.

### Bài 2. Tăng lương cho phòng Kho vận

Công ty tăng lương 5% cho mọi nhân viên phòng Kho vận (mã phòng 5), làm tròn đến hàng đơn vị. Hãy tập dượt bằng một câu `SELECT` hiển thị `full_name`, lương hiện tại và lương mới, rồi chạy `UPDATE`, rồi kiểm tra lại.

Gợi ý: biểu thức lương mới giống nhau trong cả `SELECT` lẫn `UPDATE`.

**Lời giải**

```sql
SELECT full_name, salary, ROUND(salary * 1.05) AS luong_moi
FROM employees
WHERE department_id = 5
ORDER BY salary DESC, full_name;
```

**Kết quả:**

| full_name | salary | luong_moi |
|---|---|---|
| Võ Đức Thịnh | 25000 | 26250 |
| Châu Ngọc Ánh | 11000 | 11550 |
| Huỳnh Văn Phúc | 11000 | 11550 |

```sql
UPDATE employees
SET salary = ROUND(salary * 1.05)
WHERE department_id = 5;
```

✓ Lệnh chạy thành công · 3 dòng bị ảnh hưởng.

```sql
SELECT full_name, salary
FROM employees
WHERE department_id = 5
ORDER BY salary DESC, full_name;
```

**Kết quả:**

| full_name | salary |
|---|---|
| Võ Đức Thịnh | 26250 |
| Châu Ngọc Ánh | 11550 |
| Huỳnh Văn Phúc | 11550 |

Ba người được tăng lương, khớp với ba dòng của câu `SELECT` tập dượt, và "3 dòng bị ảnh hưởng" khớp với con số đó. Lương mới trong bảng đúng bằng cột `luong_moi` đã xem trước. Ba con số khớp nhau là dấu hiệu bạn đã sửa đúng những gì định sửa.

### Bài 3. Tìm và sửa câu lệnh không có tác dụng

Kho vừa xuất 2 tai nghe Bluetooth để thay thế hàng lỗi cho khách, và một đồng nghiệp chạy câu lệnh trừ tồn kho ở Câu 4 của Quiz, nhận được "0 dòng bị ảnh hưởng". Hãy tìm đúng tên sản phẩm, rồi viết lại câu lệnh cho đúng. Tồn kho của tai nghe Bluetooth đang là bao nhiêu sau khi sửa?

Gợi ý: tìm sản phẩm bằng `LIKE` trước; rồi sửa theo khóa chính, không theo tên.

**Lời giải**

```sql
SELECT product_id, product_name, stock
FROM products
WHERE LOWER(product_name) LIKE '%tai nghe%'
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | stock |
|---|---|---|
| 8 | Tai nghe Bluetooth Q2 | 80 |
| 9 | Hộp đựng tai nghe | 200 |
| 16 | Tai nghe chụp tai Studio | 12 |

```sql
UPDATE products
SET stock = stock - 2
WHERE product_id = 8;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT stock FROM products WHERE product_id = 8;
```

**Kết quả:**

| stock |
|---|
| 78 |

Có ba sản phẩm có chữ "tai nghe" trong tên, và sản phẩm cần sửa là "Tai nghe Bluetooth Q2", mã 8. Tồn kho giảm từ 80 xuống 78. Sửa theo khóa chính thay vì theo tên giúp tránh cả hai loại lỗi: không tìm thấy dòng nào vì tên không khớp chính xác, và sửa nhầm nhiều dòng vì nhiều sản phẩm có tên gần giống nhau.
