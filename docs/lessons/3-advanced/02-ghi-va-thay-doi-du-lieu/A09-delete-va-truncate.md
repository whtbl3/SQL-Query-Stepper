# DELETE và TRUNCATE

*4 phút đọc*

Khách 15 đăng ký tài khoản từ lâu nhưng chưa từng mua gì, và vừa gửi yêu cầu xóa tài khoản. Phòng kế toán muốn dọn bỏ các đơn bị hủy từ năm 2024, sau khi đã lưu trữ chúng ở nơi khác. Một bảng nhật ký tạm cần được làm trống trước đợt chạy thử mới. Đây đều là việc **xóa dữ liệu**.

Nếu `UPDATE` sai làm hỏng dữ liệu, thì `DELETE` sai làm **mất** dữ liệu. Bài này giới thiệu `DELETE` để xóa những dòng chọn lọc, `TRUNCATE` để làm trống cả một bảng, và một cách làm khác mà nhiều hệ thống thật chọn thay cho việc xóa: đánh dấu là đã xóa.

## Cú pháp DELETE

```sql
DELETE FROM tên_bảng
WHERE điều_kiện;
```

Câu lệnh xóa mọi dòng thỏa điều kiện. Như với `UPDATE`, hãy xem trước bằng một câu `SELECT` với cùng điều kiện:

```sql
SELECT customer_id, full_name, joined_date
FROM customers
WHERE customer_id = 15;
```

**Kết quả:**

| customer_id | full_name | joined_date |
|---|---|---|
| 15 | Lâm Văn Sơn | 2025-09-09 |

```sql
DELETE FROM customers
WHERE customer_id = 15;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

Một dòng bị xóa, và khách 15 không còn trong bảng. Không có thùng rác, không có lệnh khôi phục: dữ liệu đã đi là đi hẳn.

## Dữ liệu đang được tham chiếu

Giờ thử xóa khách 1, một khách có nhiều đơn hàng:

```sql
DELETE FROM customers
WHERE customer_id = 1;
```

**Lỗi**

```text
Constraint Error: Violates foreign key constraint because key "customer_id: 1" is still referenced by a foreign key in a different table. If this is an unexpected constraint violation, please refer to our foreign key limitations in the documentation
```

Khóa ngoại của bảng `orders` chặn lại. Nếu khách 1 bị xóa, năm đơn hàng của khách sẽ trỏ tới một khách hàng không tồn tại. Muốn xóa một dòng cha, bạn phải xử lý các dòng con trước. Với đơn hàng, điều đó nghĩa là xóa các dòng hàng trước, rồi mới xóa đơn.

Bốn đơn bị hủy, mỗi đơn có một dòng hàng. Phòng kế toán muốn xóa hai đơn bị hủy của năm 2024, là đơn 6 và đơn 12. Việc đầu tiên là xóa các dòng hàng của chúng.

## Câu lệnh được xử lý như thế nào?

```sql
DELETE FROM order_items
WHERE order_id IN (6, 12);
```

**Bước 1 – Tìm các dòng thỏa WHERE.** Hai dòng hàng, mỗi đơn một dòng.

**Kết quả:**

| order_id | product_id | quantity | unit_price |
|---|---|---|---|
| 6 | 3 | 1 | 450 |
| 12 | 16 | 1 | 1290 |

**Bước 2 – Kiểm tra ràng buộc.** Không bảng nào tham chiếu tới `order_items`, nên các dòng này xóa được.

**Bước 3 – Xóa các dòng.**

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

Giờ đơn 6 và đơn 12 không còn dòng con nào, nên có thể xóa chính hai đơn đó. Lần này, ở bước 2, hệ thống kiểm tra xem còn dòng hàng nào trỏ tới hai đơn này không; câu trả lời là không, và hai đơn được xóa thành công:

```sql
DELETE FROM orders
WHERE order_id IN (6, 12);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
SELECT COUNT(*) AS so_don_con_lai FROM orders;
```

**Kết quả:**

| so_don_con_lai |
|---|
| 36 |

Còn 36 đơn hàng. Thứ tự hai câu lệnh là bắt buộc: dòng hàng (bảng con) trước, đơn hàng (bảng cha) sau. Bài A10 sẽ dạy bạn cách xóa theo điều kiện trên một bảng khác, như "các dòng hàng của những đơn bị hủy", mà không phải tự liệt kê mã đơn; còn bài A18 sẽ bàn về những cách khác để xử lý dữ liệu liên quan khi xóa.

## Khi quên WHERE

Như với `UPDATE`, thiếu `WHERE` thì `DELETE` xóa **mọi dòng**. Thử trên một bản sao:

```sql
CREATE TABLE reviews_thu AS SELECT * FROM reviews;

DELETE FROM reviews_thu;
```

✓ Lệnh chạy thành công · 20 dòng bị ảnh hưởng.

```sql
SELECT COUNT(*) FROM reviews_thu;
```

**Kết quả:**

| count_star() |
|---|
| 0 |

Cả 20 đánh giá biến mất, còn bảng thì vẫn ở đó, trống trơn. Mọi thói quen an toàn của bài A08 đều áp dụng cho `DELETE`: viết `WHERE` trước, tập dượt bằng `SELECT`, kiểm tra số dòng bị ảnh hưởng, và với những lần xóa quan trọng, dùng transaction để có thể hoàn tác.

## TRUNCATE: làm trống cả bảng

Khi thật sự muốn xóa **mọi dòng** của một bảng, `TRUNCATE` là cách viết dành riêng cho việc đó:

```sql
CREATE TABLE nhat_ky_thu (id INTEGER, noi_dung VARCHAR);

INSERT INTO nhat_ky_thu VALUES (1, 'Bắt đầu'), (2, 'Đang chạy'), (3, 'Kết thúc');

TRUNCATE TABLE nhat_ky_thu;
```

✓ Lệnh chạy thành công · 3 dòng bị ảnh hưởng.

```sql
SELECT COUNT(*) FROM nhat_ky_thu;
```

**Kết quả:**

| count_star() |
|---|
| 0 |

Kết quả giống `DELETE FROM nhat_ky_thu;`, nhưng hai câu lệnh có những điểm khác nhau:

| | `DELETE FROM bảng` | `TRUNCATE TABLE bảng` |
|---|---|---|
| Có `WHERE` không? | có thể có | không bao giờ: luôn xóa mọi dòng |
| Tốc độ trên bảng lớn | chậm hơn, xử lý từng dòng | thường nhanh hơn nhiều |
| Bảng đang được khóa ngoại tham chiếu | bị chặn nếu dòng bị xóa đang được tham chiếu | bị chặn |
| Hoàn tác trong transaction | được | tùy hệ: được trên PostgreSQL; MySQL tự lưu ngay, không hoàn tác được |

`TRUNCATE` đặc biệt hợp với bảng tạm, bảng nhật ký, hay bảng được nạp lại toàn bộ mỗi đêm. Còn với dữ liệu nghiệp vụ, hãy ưu tiên `DELETE … WHERE`, vì nó rõ ràng về những gì bị xóa.

## Xóa mềm: đánh dấu thay vì xóa

Nhiều hệ thống thật hầu như **không bao giờ** xóa dữ liệu nghiệp vụ. Thay vào đó, mỗi bảng có thêm một cột đánh dấu, như `da_xoa` hay `ngung_kinh_doanh`, và "xóa" một dòng chỉ là đặt cột đó thành `TRUE`. Cách làm này gọi là **xóa mềm** (soft delete):

```sql
CREATE TABLE products_mem AS SELECT * FROM products;

ALTER TABLE products_mem ADD COLUMN ngung_kinh_doanh BOOLEAN DEFAULT FALSE;

UPDATE products_mem
SET ngung_kinh_doanh = TRUE
WHERE product_id = 18;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT product_id, product_name
FROM products_mem
WHERE ngung_kinh_doanh = FALSE
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name |
|---|---|
| 1 | Áo thun nam basic |
| 2 | Áo sơ mi nữ |
| 3 | Áo khoác gió |

*… và 16 dòng nữa*

"Áo len cổ lọ" không còn hiện trong danh sách bán hàng, nhưng dữ liệu của nó vẫn còn: nếu một ngày cần xem lại lịch sử, hay "khôi phục" sản phẩm, chỉ cần đặt cột đánh dấu về `FALSE`. Cái giá phải trả là mọi câu lệnh đọc dữ liệu phải nhớ thêm điều kiện `WHERE ngung_kinh_doanh = FALSE`. Bài A32 sẽ cho bạn thấy cách dùng **view** để không phải nhớ điều đó.

## Kết luận

Xóa dữ liệu là thao tác không thể hoàn tác, nên cần được làm có chủ đích:

- `DELETE FROM bảng WHERE điều_kiện` xóa những dòng thỏa điều kiện; thiếu `WHERE` thì xóa mọi dòng;
- hãy xem trước bằng `SELECT` với cùng điều kiện, và kiểm tra số dòng bị ảnh hưởng;
- không thể xóa một dòng đang được khóa ngoại tham chiếu; hãy xóa dòng con trước, dòng cha sau;
- `TRUNCATE TABLE bảng` làm trống cả bảng, thường nhanh hơn, nhưng không có `WHERE`, và cách hoàn tác khác nhau giữa các hệ;
- xóa mềm đánh dấu một dòng là đã xóa thay vì xóa thật, giữ lại được lịch sử.

## Quiz

### Câu 1

Bảng `reviews` có 20 dòng. Câu lệnh `DELETE FROM reviews WHERE rating = 5;` xóa những dòng nào?

- A. Mọi dòng
- B. Chỉ những đánh giá 5 sao
- C. Đánh giá đầu tiên có 5 sao
- D. Không dòng nào, vì thiếu `TRUNCATE`

**Đáp án: B.** `WHERE` của `DELETE` chọn dòng theo đúng cách `WHERE` của `SELECT`.

### Câu 2

Vì sao `DELETE FROM customers WHERE customer_id = 1;` bị từ chối?

- A. Vì không được xóa khách hàng
- B. Vì các đơn hàng của khách 1 đang tham chiếu tới khách này qua khóa ngoại
- C. Vì thiếu `TRUNCATE`
- D. Vì khách 1 có email

**Đáp án: B.** Xóa khách 1 sẽ để lại những đơn hàng trỏ tới một khách không tồn tại.

### Câu 3

Muốn xóa đơn hàng 22 cùng các dòng hàng của nó, thứ tự nào đúng?

- A. Xóa đơn trong `orders` trước, rồi xóa dòng hàng trong `order_items`
- B. Xóa dòng hàng trong `order_items` trước, rồi xóa đơn trong `orders`
- C. Thứ tự nào cũng được
- D. Chỉ cần xóa đơn, dòng hàng tự mất theo

**Đáp án: B.** Bảng con trước, bảng cha sau. D chỉ đúng khi khóa ngoại được khai báo để tự xóa theo, điều bạn sẽ bàn ở bài A18.

### Câu 4

Câu lệnh nào **không** hợp lệ?

- A. `DELETE FROM reviews;`
- B. `DELETE FROM reviews WHERE review_id = 3;`
- C. `TRUNCATE TABLE reviews;`
- D. `TRUNCATE TABLE reviews WHERE review_id = 3;`

**Đáp án: D.** `TRUNCATE` luôn xóa mọi dòng và không nhận `WHERE`.

### Câu 5

Ưu điểm chính của xóa mềm so với `DELETE` là gì?

- A. Câu lệnh đọc dữ liệu đơn giản hơn
- B. Dữ liệu vẫn còn, nên có thể xem lại lịch sử hoặc khôi phục
- C. Bảng chiếm ít chỗ hơn
- D. Không cần khóa chính

**Đáp án: B.** Đổi lại, mọi câu lệnh đọc dữ liệu phải thêm điều kiện để bỏ qua những dòng đã bị đánh dấu.

## Thực hành

### Bài 1. Yêu cầu xóa tài khoản

Khách 13 yêu cầu xóa tài khoản. Trước khi xóa, hãy kiểm tra khách này không có đơn hàng và không có đánh giá nào. Sau đó xóa, và xác nhận khách 13 không còn trong bảng.

Gợi ý: hai bảng con có thể tham chiếu tới khách hàng là `orders` và `reviews`. Một câu `SELECT` có thể kiểm tra cả hai bằng hai truy vấn con.

**Lời giải**

```sql
SELECT (SELECT COUNT(*) FROM orders WHERE customer_id = 13) AS so_don,
       (SELECT COUNT(*) FROM reviews WHERE customer_id = 13) AS so_danh_gia;
```

**Kết quả:**

| so_don | so_danh_gia |
|---|---|
| 0 | 0 |

```sql
DELETE FROM customers WHERE customer_id = 13;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT customer_id FROM customers WHERE customer_id = 13;
```

**Kết quả:**

*(Không có dòng nào)*

| customer_id |
|---|

Khách 13 không có dòng con nào, nên được xóa thành công. Kiểm tra trước giúp bạn biết câu lệnh sẽ chạy được hay bị chặn, và quan trọng hơn, biết liệu có dữ liệu liên quan nào cần được xử lý theo quy định của công ty, như giữ lại hóa đơn cho mục đích kế toán, trước khi xóa.

### Bài 2. Dọn các đơn bị hủy còn lại

Hai đơn bị hủy của năm 2025 là đơn 22 và đơn 30. Hãy xóa chúng cùng các dòng hàng của chúng, rồi kiểm tra rằng không còn đơn nào ở trạng thái `cancelled`.

Gợi ý: hai câu `DELETE`, đúng thứ tự.

**Lời giải**

```sql
DELETE FROM order_items WHERE order_id IN (22, 30);

DELETE FROM orders WHERE order_id IN (22, 30);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
SELECT COUNT(*) AS so_don_huy FROM orders WHERE status = 'cancelled';
```

**Kết quả:**

| so_don_huy |
|---|
| 0 |

Không còn đơn bị hủy nào: hai đơn của năm 2024 đã bị xóa ở phần bài học, hai đơn của năm 2025 vừa bị xóa ở đây. Hãy nhớ rằng việc xóa này làm thay đổi mọi báo cáo về tỷ lệ hủy đơn mà bạn đã làm ở khóa Intermediate: đó chính là lý do phòng kế toán cần lưu trữ dữ liệu ở nơi khác trước khi xóa, như bạn đã làm với bảng `don_huy_luu_tru` ở bài A07.

### Bài 3. Ngừng kinh doanh một sản phẩm

"Đồng hồ thông minh Fit" (sản phẩm 20) bị ngừng kinh doanh. Trên bảng `products_mem` của bài học, hãy đánh dấu xóa mềm sản phẩm này, rồi đếm số sản phẩm còn đang kinh doanh và số sản phẩm đã ngừng.

Gợi ý: một câu `UPDATE`, rồi một câu `SELECT` đếm có điều kiện như ở bài I32.

**Lời giải**

```sql
UPDATE products_mem
SET ngung_kinh_doanh = TRUE
WHERE product_id = 20;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT SUM(CASE WHEN ngung_kinh_doanh = FALSE THEN 1 ELSE 0 END) AS dang_kinh_doanh,
       SUM(CASE WHEN ngung_kinh_doanh = TRUE THEN 1 ELSE 0 END) AS da_ngung
FROM products_mem;
```

**Kết quả:**

| dang_kinh_doanh | da_ngung |
|---|---|
| 18 | 2 |

18 sản phẩm còn kinh doanh, 2 sản phẩm đã ngừng. Với `DELETE`, bạn sẽ chỉ còn biết con số 18; với xóa mềm, bạn vẫn biết cả hai sản phẩm đã ngừng là sản phẩm nào, ngừng từ bao giờ nếu có thêm một cột ngày, và vẫn có thể báo cáo doanh thu lịch sử của chúng.
