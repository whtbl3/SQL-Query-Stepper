# Quiz: Ghi và thay đổi dữ liệu

Chương này cho bạn những câu lệnh làm thay đổi dữ liệu: `INSERT` để thêm, `UPDATE` để sửa, `DELETE` và `TRUNCATE` để xóa, cùng những kỹ thuật dựa vào bảng khác, `CASE` trong `SET`, UPSERT với `ON CONFLICT`, và cách đọc thông báo lỗi khi dữ liệu không qua được các ràng buộc. Nhóm câu lệnh này thường được gọi chung là **DML** (Data Manipulation Language). Bài quiz này gom lại câu hỏi của từng bài, rồi kết thúc bằng vài câu hỏi tổng hợp.

## Ôn lại quiz của từng bài

### A07 · INSERT một dòng, nhiều dòng, INSERT … SELECT

#### Câu 1

Vì sao nên liệt kê rõ các cột trong câu `INSERT`?

- A. Vì không liệt kê cột thì câu lệnh luôn báo lỗi
- B. Vì câu lệnh dễ đọc hơn, và không bị hỏng khi bảng có thêm cột
- C. Vì liệt kê cột giúp câu lệnh chạy nhanh hơn
- D. Vì chỉ khi liệt kê cột mới thêm được nhiều dòng

**Đáp án: B.** Không liệt kê cột vẫn chạy được, nhưng phụ thuộc vào thứ tự và số cột của bảng tại thời điểm viết.

#### Câu 2

Bảng `products` có 6 cột, trong đó `stock` là `NOT NULL` và không có giá trị mặc định. Câu lệnh nào chạy được?

- A. `INSERT INTO products VALUES (30, 'Ô che nắng', 8, 3, 250);`
- B. `INSERT INTO products (product_id, product_name) VALUES (30, 'Ô che nắng');`
- C. `INSERT INTO products (product_id, product_name, stock) VALUES (30, 'Ô che nắng', 12);`
- D. `INSERT INTO products (product_id, stock) VALUES (30, 12);`

**Đáp án: C.** A thiếu một giá trị so với số cột của bảng; B thiếu `stock`; D thiếu `product_name`, cũng là một cột `NOT NULL`.

#### Câu 3

Câu lệnh sau thêm ba khách, trong đó khách thứ ba vi phạm khóa chính. Có bao nhiêu khách được thêm vào?

```sql
INSERT INTO customers (customer_id, full_name, joined_date)
VALUES (40, 'A', DATE '2026-01-05'),
       (41, 'B', DATE '2026-01-05'),
       (2,  'C', DATE '2026-01-05');
```

- A. 0
- B. 1
- C. 2
- D. 3

**Đáp án: A.** Cả câu lệnh bị từ chối, nên không khách nào được thêm, kể cả hai khách hợp lệ.

**Lỗi**

```text
Constraint Error: Duplicate key "customer_id: 2" violates primary key constraint.
```

#### Câu 4

Trong `INSERT INTO t (a, b) SELECT x, y FROM s;`, các cột được ghép thế nào?

- A. Theo tên: cột `a` nhận giá trị của cột cùng tên trong `s`
- B. Theo vị trí: `x` vào `a`, `y` vào `b`
- C. Ngẫu nhiên
- D. Theo kiểu dữ liệu

**Đáp án: B.** Tên cột của câu `SELECT` không quan trọng; chỉ thứ tự là quan trọng.

#### Câu 5

Bảng `don_huy_luu_tru` có khóa chính `order_id` và đã chứa bốn đơn bị hủy. Chạy lại nguyên văn câu `INSERT INTO don_huy_luu_tru … SELECT … WHERE status = 'cancelled'` thì sao?

- A. Bảng có 8 dòng
- B. Câu lệnh bị từ chối vì trùng khóa chính, bảng vẫn có 4 dòng
- C. Bốn dòng cũ bị thay bằng bốn dòng mới
- D. Bảng bị xóa sạch

**Đáp án: B.** Bốn đơn đã có trong bảng, nên lần chạy thứ hai vi phạm khóa chính. Bài A12 sẽ dạy cách thêm những dòng chưa có và bỏ qua những dòng đã có.

### A08 · UPDATE với WHERE

#### Câu 1

Bảng `customers` có 15 dòng. Câu lệnh `UPDATE customers SET city = 'Hà Nội';` sửa bao nhiêu dòng?

- A. 0
- B. 1
- C. 5
- D. 15

**Đáp án: D.** Không có `WHERE`, mọi dòng đều bị sửa: cả 15 khách đều thành người Hà Nội.

#### Câu 2

Vì sao nên chạy một câu `SELECT` với cùng điều kiện `WHERE` trước khi chạy `UPDATE`?

- A. Vì `UPDATE` cần `SELECT` để chạy được
- B. Để xem trước những dòng sẽ bị sửa và giá trị mới, mà không làm thay đổi dữ liệu
- C. Để `UPDATE` chạy nhanh hơn
- D. Không cần thiết

**Đáp án: B.** `SELECT` không làm hỏng được gì, nên là cách tập dượt an toàn.

#### Câu 3

Sản phẩm có `price` là 200. Sau câu lệnh `UPDATE products SET price = price * 2, stock = stock + 1 WHERE product_id = 5;`, giá của sản phẩm 5 là bao nhiêu?

- A. 200
- B. 400
- C. 401
- D. Câu lệnh báo lỗi

**Đáp án: B.** `price * 2` dùng giá cũ 200; phần `stock = stock + 1` chỉ sửa cột `stock`.

#### Câu 4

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

#### Câu 5

Vì sao câu lệnh `UPDATE products SET product_id = 101 WHERE product_id = 1;` bị từ chối?

- A. Vì không được sửa cột số nguyên
- B. Vì sản phẩm 1 đang được các dòng hàng tham chiếu qua khóa ngoại
- C. Vì mã 101 quá lớn
- D. Vì thiếu `SET` cho các cột khác

**Đáp án: B.** Đổi mã sẽ khiến các dòng hàng trỏ tới một sản phẩm không còn tồn tại.

### A09 · DELETE và TRUNCATE

#### Câu 1

Bảng `reviews` có 20 dòng. Câu lệnh `DELETE FROM reviews WHERE rating = 5;` xóa những dòng nào?

- A. Mọi dòng
- B. Chỉ những đánh giá 5 sao
- C. Đánh giá đầu tiên có 5 sao
- D. Không dòng nào, vì thiếu `TRUNCATE`

**Đáp án: B.** `WHERE` của `DELETE` chọn dòng theo đúng cách `WHERE` của `SELECT`.

#### Câu 2

Vì sao `DELETE FROM customers WHERE customer_id = 1;` bị từ chối?

- A. Vì không được xóa khách hàng
- B. Vì các đơn hàng của khách 1 đang tham chiếu tới khách này qua khóa ngoại
- C. Vì thiếu `TRUNCATE`
- D. Vì khách 1 có email

**Đáp án: B.** Xóa khách 1 sẽ để lại những đơn hàng trỏ tới một khách không tồn tại.

#### Câu 3

Muốn xóa đơn hàng 22 cùng các dòng hàng của nó, thứ tự nào đúng?

- A. Xóa đơn trong `orders` trước, rồi xóa dòng hàng trong `order_items`
- B. Xóa dòng hàng trong `order_items` trước, rồi xóa đơn trong `orders`
- C. Thứ tự nào cũng được
- D. Chỉ cần xóa đơn, dòng hàng tự mất theo

**Đáp án: B.** Bảng con trước, bảng cha sau. D chỉ đúng khi khóa ngoại được khai báo để tự xóa theo, điều bạn sẽ bàn ở bài A18.

#### Câu 4

Câu lệnh nào **không** hợp lệ?

- A. `DELETE FROM reviews;`
- B. `DELETE FROM reviews WHERE review_id = 3;`
- C. `TRUNCATE TABLE reviews;`
- D. `TRUNCATE TABLE reviews WHERE review_id = 3;`

**Đáp án: D.** `TRUNCATE` luôn xóa mọi dòng và không nhận `WHERE`.

#### Câu 5

Ưu điểm chính của xóa mềm so với `DELETE` là gì?

- A. Câu lệnh đọc dữ liệu đơn giản hơn
- B. Dữ liệu vẫn còn, nên có thể xem lại lịch sử hoặc khôi phục
- C. Bảng chiếm ít chỗ hơn
- D. Không cần khóa chính

**Đáp án: B.** Đổi lại, mọi câu lệnh đọc dữ liệu phải thêm điều kiện để bỏ qua những dòng đã bị đánh dấu.

### A10 · UPDATE và DELETE dựa trên bảng khác

#### Câu 1

Câu lệnh nào tăng giá 5% cho mọi sản phẩm thuộc danh mục tên là "Điện thoại"?

- A. `UPDATE products SET price = ROUND(price * 1.05) WHERE category_name = 'Điện thoại';`
- B. `UPDATE products SET price = ROUND(price * 1.05) WHERE category_id IN (SELECT category_id FROM categories WHERE category_name = 'Điện thoại');`
- C. `UPDATE categories SET price = ROUND(price * 1.05) WHERE category_name = 'Điện thoại';`
- D. `UPDATE products SET price = ROUND(price * 1.05);`

**Đáp án: B.** A báo lỗi vì `products` không có cột `category_name`; C sửa nhầm bảng; D tăng giá mọi sản phẩm.

#### Câu 2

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

#### Câu 3

Bạn cần xóa các đơn bị hủy và dòng hàng của chúng. Thứ tự nào đúng?

- A. `DELETE FROM orders WHERE status = 'cancelled';` rồi `DELETE FROM order_items WHERE order_id IN (SELECT order_id FROM orders WHERE status = 'cancelled');`
- B. `DELETE FROM order_items WHERE order_id IN (SELECT order_id FROM orders WHERE status = 'cancelled');` rồi `DELETE FROM orders WHERE status = 'cancelled';`
- C. Thứ tự nào cũng được
- D. Chỉ cần câu thứ nhất của A

**Đáp án: B.** Ở A, câu đầu bị khóa ngoại chặn lại; mà kể cả nếu chạy được, câu thứ hai cũng sẽ không còn tìm thấy đơn bị hủy nào để xóa dòng hàng.

#### Câu 4

Điểm khác biệt quan trọng của `UPDATE products p SET price = b.gia_moi FROM bang_gia_moi b WHERE b.product_id = p.product_id;` so với cách viết bằng truy vấn con **không có** `WHERE` là gì?

- A. Cách viết `FROM` chỉ sửa những sản phẩm có trong bảng giá mới
- B. Cách viết `FROM` sửa mọi sản phẩm
- C. Cách viết `FROM` đặt giá của sản phẩm không có trong bảng giá thành 0
- D. Không có khác biệt

**Đáp án: A.** Điều kiện nối trong `WHERE` chỉ giữ những sản phẩm khớp với một dòng của bảng giá mới.

#### Câu 5

Cách viết nào chạy được trên **mọi** hệ quản trị phổ biến?

- A. `UPDATE … FROM …`
- B. `UPDATE … JOIN … SET …`
- C. `DELETE … USING …`
- D. `UPDATE … SET … WHERE cột IN (SELECT …)`

**Đáp án: D.** A, B và C là cú pháp riêng của từng nhóm hệ quản trị.

### A11 · UPDATE có điều kiện với CASE

#### Câu 1

Một sản phẩm giá 280. Sau hai câu lệnh sau, chạy lần lượt, giá của nó là bao nhiêu?

```sql
UPDATE products SET price = price + 50 WHERE price < 300;
UPDATE products SET price = price + 10 WHERE price >= 300;
```

- A. 280
- B. 330
- C. 340
- D. 290

**Đáp án: C.** Câu thứ nhất đưa giá lên 330; câu thứ hai nhìn thấy giá 330, nên cộng thêm 10.

#### Câu 2

Viết lại hai câu lệnh ở Câu 1 thành một câu `UPDATE` với `CASE`, thì sản phẩm giá 280 có giá bao nhiêu?

- A. 280
- B. 330
- C. 340
- D. 290

**Đáp án: B.** Trong một câu lệnh, `CASE` dùng giá cũ 280, nên chỉ nhánh "dưới 300" được áp dụng.

#### Câu 3

Câu lệnh sau làm gì với sản phẩm có giá 2000?

```sql
UPDATE products
SET price = CASE WHEN price < 1000 THEN price + 100 END;
```

- A. Giữ nguyên giá 2000
- B. Đặt giá thành `NULL`
- C. Tăng giá thành 2100
- D. Câu lệnh báo lỗi

**Đáp án: B.** Không nhánh nào khớp và không có `ELSE`, nên `CASE` trả về `NULL`.

#### Câu 4

Trong câu lệnh sau, với một đơn đang ở trạng thái `shipping`, cột `delivered_date` nhận giá trị gì?

```sql
UPDATE orders
SET status = CASE WHEN status = 'shipping' THEN 'delivered' ELSE status END,
    delivered_date = CASE WHEN status = 'shipping' THEN DATE '2025-12-31' ELSE delivered_date END
WHERE order_id = 34;
```

- A. `DATE '2025-12-31'`, vì `CASE` thứ hai vẫn thấy trạng thái cũ `shipping`
- B. Giữ nguyên, vì `status` đã đổi thành `delivered`
- C. `NULL`
- D. Câu lệnh báo lỗi

**Đáp án: A.** Mọi biểu thức trong `SET` đều dùng giá trị trước khi sửa của dòng.

#### Câu 5

Cách nào **không** an toàn khi điều chỉnh giá theo bậc cho mọi sản phẩm?

- A. Một câu `UPDATE` với `CASE … ELSE price END`
- B. Một câu `UPDATE` với `CASE` không có `ELSE`, và không có `WHERE`
- C. Một câu `UPDATE` với `CASE` không có `ELSE`, và `WHERE` chỉ chọn những sản phẩm thuộc các nhánh của `CASE`
- D. Tập dượt bằng `SELECT` với cùng biểu thức `CASE` trước khi chạy

**Đáp án: B.** Những sản phẩm không thuộc nhánh nào sẽ bị đặt giá thành `NULL`.

### A12 · UPSERT: INSERT … ON CONFLICT

#### Câu 1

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

#### Câu 2

Trong `ON CONFLICT (product_id) DO UPDATE SET price = excluded.price`, `excluded.price` là gì?

- A. Giá hiện có trong bảng
- B. Giá của dòng vừa định thêm mà bị trùng
- C. Giá đã bị xóa
- D. Giá trung bình của các dòng trùng

**Đáp án: B.** `excluded` chỉ dòng mà câu `INSERT` định thêm; dòng đang có trong bảng được gọi bằng tên bảng.

#### Câu 3

Câu lệnh `INSERT INTO t (a, b) VALUES (1, 2) ON CONFLICT (a) DO NOTHING;` báo lỗi. Lý do nhiều khả năng nhất là gì?

- A. Cột `a` không có khóa chính hay ràng buộc `UNIQUE`
- B. `DO NOTHING` không hợp lệ
- C. Thiếu `DO UPDATE`
- D. Bảng `t` rỗng

**Đáp án: A.** Hệ thống chỉ phát hiện được "trùng" trên những cột có ràng buộc bảo đảm tính duy nhất.

#### Câu 4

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

#### Câu 5

Vì sao nên tránh `INSERT OR REPLACE` hay `REPLACE INTO` khi muốn UPSERT?

- A. Vì chúng chạy chậm hơn
- B. Vì chúng xóa dòng cũ rồi thêm dòng mới, làm mất các cột không được ghi lại và có thể vướng khóa ngoại
- C. Vì chúng không thêm được dòng mới
- D. Vì chúng chỉ có trên PostgreSQL

**Đáp án: B.** UPSERT bằng `ON CONFLICT DO UPDATE` chỉ sửa những cột được liệt kê, và giữ nguyên dòng cũ.

### A13 · Đọc lỗi dữ liệu: trùng khóa, sai kiểu, CHECK và khóa ngoại

#### Câu 1

Thông báo "Constraint Error: NOT NULL constraint failed: phieu_bao_hanh.ngay_tiep_nhan" có nghĩa là gì?

- A. Cột `ngay_tiep_nhan` không tồn tại
- B. Câu lệnh không cung cấp giá trị (hoặc cung cấp `NULL`) cho cột `ngay_tiep_nhan`, vốn là cột bắt buộc
- C. Ngày tiếp nhận sai định dạng
- D. Ngày tiếp nhận bị trùng

**Đáp án: B.** Thông báo nêu rõ loại ràng buộc và tên cột bị vi phạm.

#### Câu 2

Thông báo lỗi khóa ngoại nào xuất hiện khi bạn **xóa** một đơn hàng đang có dòng hàng tham chiếu tới?

- A. "key … does not exist in the referenced table"
- B. "key … is still referenced by a foreign key in a different table"
- C. "Duplicate key … violates primary key constraint"
- D. "CHECK constraint failed"

**Đáp án: B.** A là lỗi khi **thêm** một dòng con trỏ tới dòng cha không tồn tại.

#### Câu 3

Câu lệnh sau có hai vấn đề: tên cột `ngay_nhan` sai, và trạng thái `'hoàn tất'` không hợp lệ. Lần chạy đầu tiên báo lỗi nào?

```sql
INSERT INTO phieu_bao_hanh (ma_phieu, order_id, product_id, ngay_nhan, trang_thai)
VALUES (3, 10, 7, DATE '2026-01-06', 'hoàn tất');
```

- A. Lỗi `CHECK` về trạng thái
- B. Lỗi `Binder Error` về tên cột không tồn tại
- C. Cả hai lỗi cùng lúc
- D. Không có lỗi nào

**Đáp án: B.** Tên cột được đối chiếu ở bước 2, trước khi ràng buộc được kiểm tra ở bước 4. Sau khi sửa tên cột, lần chạy tiếp theo mới báo lỗi `CHECK`.

**Lỗi**

```text
Binder Error: Table "phieu_bao_hanh" does not have a column with name "ngay_nhan"
Did you mean: "ngay_tiep_nhan"
```

#### Câu 4

Một hệ thống khác gửi sang dữ liệu với trạng thái `'hoàn tất'`, trong khi bảng của bạn chỉ chấp nhận `'xong'`. Cách xử lý nào hợp lý nhất?

- A. Xóa ràng buộc `CHECK` để nhận mọi giá trị
- B. Chuyển `'hoàn tất'` thành `'xong'` trước khi ghi, chẳng hạn bằng `CASE`
- C. Ghi `NULL` vào cột trạng thái
- D. Bỏ qua những dòng đó

**Đáp án: B.** Ràng buộc bảo vệ quy ước dữ liệu của bạn; dữ liệu nguồn nên được chuyển cho đúng quy ước, thay vì để quy ước bị phá vỡ.

#### Câu 5

`INSERT INTO phieu_bao_hanh VALUES (3, 10, 7, DATE '2026-01-06', 'mới');` báo lỗi "table has 6 columns but 5 values were supplied". Cách sửa nào tốt nhất?

- A. Thêm một giá trị bất kỳ vào cuối
- B. Liệt kê rõ các cột cần ghi trong câu `INSERT`, hoặc cung cấp đủ giá trị cho cả 6 cột
- C. Xóa cột `chi_phi` khỏi bảng
- D. Đổi `INSERT` thành `UPDATE`

**Đáp án: B.** Như bài A07 đã khuyên, liệt kê rõ các cột giúp câu lệnh không phụ thuộc vào số cột của bảng; cột `chi_phi` không được liệt kê sẽ nhận `NULL`.

## Câu hỏi tổng hợp

### Câu 1

Bạn cần nhập một đơn hàng mới gồm hai dòng hàng, rồi sau đó lại phải xóa đơn đó vì nhập nhầm. Thứ tự nào đúng?

- A. Nhập: dòng hàng trước, đơn sau. Xóa: đơn trước, dòng hàng sau
- B. Nhập: đơn trước, dòng hàng sau. Xóa: dòng hàng trước, đơn sau
- C. Nhập: đơn trước, dòng hàng sau. Xóa: đơn trước, dòng hàng sau
- D. Thứ tự nào cũng được

**Đáp án: B.** Khi thêm, bảng cha phải có dòng trước; khi xóa, bảng con phải được dọn trước. Hai thứ tự luôn ngược nhau.

### Câu 2

Một đoạn lệnh nhập dữ liệu chạy mỗi đêm và có thể bị chạy lại nếu lần trước bị gián đoạn. Câu lệnh nào an toàn để chạy lại nhiều lần?

- A. `INSERT INTO luu_tru SELECT … FROM nguon;`
- B. `INSERT INTO luu_tru SELECT … FROM nguon ON CONFLICT (ma) DO NOTHING;`
- C. `DELETE FROM luu_tru;` rồi `INSERT INTO luu_tru SELECT … FROM nguon;`, chạy như hai câu lệnh độc lập
- D. `TRUNCATE TABLE nguon;`

**Đáp án: B.** A bị khóa chính chặn ở lần chạy thứ hai. C chạy lại được, nhưng nếu bị gián đoạn giữa hai câu lệnh, bảng lưu trữ sẽ trống trơn; bạn sẽ học cách gộp chúng thành một khối "tất cả hoặc không gì cả" ở chương Transactions. D xóa dữ liệu nguồn.

### Câu 3

Bảng `bang_gia_moi` có giá mới của 3 trong 20 sản phẩm. Câu lệnh nào **an toàn**?

- A. `UPDATE products SET price = (SELECT gia_moi FROM bang_gia_moi b WHERE b.product_id = products.product_id);`
- B. `UPDATE products SET price = (SELECT gia_moi FROM bang_gia_moi b WHERE b.product_id = products.product_id) WHERE product_id IN (SELECT product_id FROM bang_gia_moi);`
- C. `UPDATE products SET price = CASE WHEN product_id = 1 THEN 160 END;`
- D. `DELETE FROM products WHERE product_id IN (SELECT product_id FROM bang_gia_moi);`

**Đáp án: B.** A đặt giá của 17 sản phẩm thành `NULL`; C cũng vậy, vì `CASE` không có `ELSE`; D xóa sản phẩm thay vì sửa giá.

### Câu 4

Hai câu lệnh sau được chạy lần lượt trên một sản phẩm giá 280:

```sql
UPDATE products SET price = ROUND(price * 1.1) WHERE price < 300;
UPDATE products SET price = ROUND(price * 1.05) WHERE price >= 300;
```

Giá cuối cùng của sản phẩm là bao nhiêu, và vì sao?

- A. 308, vì chỉ câu thứ nhất áp dụng
- B. 323, vì sau câu thứ nhất giá thành 308, và câu thứ hai lại tăng tiếp
- C. 294, vì chỉ câu thứ hai áp dụng
- D. 280, vì hai câu triệt tiêu nhau

**Đáp án: B.** Câu thứ hai nhìn thấy giá đã bị câu thứ nhất sửa. Một câu `UPDATE` với `CASE` sẽ chỉ áp dụng một mức tăng, theo giá cũ.

### Câu 5

Câu lệnh `INSERT INTO order_items VALUES (39, 21, 2, 390);` báo lỗi "Violates foreign key constraint because key "order_id: 39" does not exist in the referenced table". Cách sửa đúng là gì?

- A. Xóa khóa ngoại của `order_items`
- B. Thêm đơn 39 vào `orders` trước, rồi mới thêm dòng hàng
- C. Đổi `INSERT` thành `UPDATE`
- D. Thêm `ON CONFLICT DO NOTHING`

**Đáp án: B.** Dòng hàng phải thuộc về một đơn có thật. D không giúp được gì: `ON CONFLICT` chỉ xử lý trùng khóa chính hay `UNIQUE`, không xử lý khóa ngoại.

### Câu 6

Bảng `nhat_ky_tam` có 10000 dòng, không bảng nào tham chiếu tới nó, và bạn muốn làm trống nó trước mỗi lần chạy thử. Câu lệnh nào phù hợp nhất?

- A. `DELETE FROM nhat_ky_tam WHERE 1 = 1;`
- B. `TRUNCATE TABLE nhat_ky_tam;`
- C. `DROP TABLE nhat_ky_tam;`
- D. `UPDATE nhat_ky_tam SET noi_dung = NULL;`

**Đáp án: B.** `TRUNCATE` được tạo ra cho đúng việc này và thường nhanh hơn `DELETE`. C xóa cả bảng, nên lần chạy thử sau sẽ không có bảng để ghi vào; D để lại 10000 dòng rỗng.
