# INSERT một dòng, nhiều dòng, INSERT … SELECT

*4 phút đọc*

Sáng nay, cửa hàng nhận về một mặt hàng mới: sạc dự phòng 10000mAh. Hai khách hàng mới vừa đăng ký tài khoản. Và bộ phận kế toán muốn lưu riêng danh sách các đơn bị hủy vào một bảng lưu trữ. Ba việc khác nhau, nhưng đều là **thêm dữ liệu** vào database.

Ở chương trước, bạn đã dùng `INSERT` vài lần để có dữ liệu thử. Bài này đi sâu vào câu lệnh đó: cách viết an toàn nhất, cách thêm nhiều dòng cùng lúc, chuyện gì xảy ra khi một dòng bị lỗi, và cách thêm dữ liệu lấy từ kết quả của một truy vấn.

## Thêm một dòng, liệt kê rõ các cột

```sql
INSERT INTO tên_bảng (cột_1, cột_2, …)
VALUES (giá_trị_1, giá_trị_2, …);
```

Thêm sản phẩm mới:

```sql
INSERT INTO products (product_id, product_name, category_id, supplier_id, price, stock)
VALUES (21, 'Sạc dự phòng 10000mAh', 7, 4, 390, 60);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

Kết quả "1 dòng bị ảnh hưởng" cho biết một dòng đã được thêm vào. Danh sách cột sau tên bảng không bắt buộc: bạn có thể viết `INSERT INTO products VALUES (21, …)`, khi đó các giá trị phải theo **đúng thứ tự** và **đủ số** cột của bảng. Nhưng hãy luôn liệt kê cột, vì hai lý do:

- **Dễ đọc và khó nhầm.** Người đọc thấy ngay giá trị nào vào cột nào, không phải đếm thứ tự.
- **Không hỏng khi bảng thay đổi.** Nếu sau này bảng có thêm một cột, câu `INSERT` không liệt kê cột sẽ báo lỗi vì thiếu giá trị, còn câu có liệt kê cột vẫn chạy bình thường.

Khi liệt kê cột, bạn cũng có thể **bỏ qua** những cột chưa có thông tin. Chúng sẽ nhận giá trị mặc định của cột, hoặc `NULL` nếu không có mặc định:

```sql
INSERT INTO products (product_id, product_name, stock)
VALUES (22, 'Gối tựa lưng', 0);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT * FROM products WHERE product_id IN (21, 22) ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | category_id | supplier_id | price | stock |
|---|---|---|---|---|---|
| 21 | Sạc dự phòng 10000mAh | 7 | 4 | 390 | 60 |
| 22 | Gối tựa lưng | NULL | NULL | NULL | 0 |

"Gối tựa lưng" chưa có danh mục, nhà cung cấp và giá, nên ba cột đó là `NULL`. Nhưng bạn không thể bỏ qua một cột `NOT NULL`, như `stock`:

```sql
INSERT INTO products (product_id, product_name)
VALUES (23, 'Thiếu số lượng tồn');
```

**Lỗi**

```text
Constraint Error: NOT NULL constraint failed: products.stock
```

## Thêm nhiều dòng trong một câu lệnh

Viết nhiều cặp ngoặc sau `VALUES`, cách nhau bằng dấu phẩy:

```sql
INSERT INTO customers (customer_id, full_name, email, city, joined_date)
VALUES (16, 'Đinh Thị Mỹ', 'my.dinh@mail.vn', 'Huế', DATE '2026-01-02'),
       (17, 'Tô Văn Nghĩa', NULL, 'Hà Nội', DATE '2026-01-02');
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

Hai khách mới được thêm cùng lúc. Một điều quan trọng: một câu `INSERT` nhiều dòng hoặc thành công **trọn vẹn**, hoặc không thêm **dòng nào**. Thử thêm hai khách, trong đó khách thứ hai có mã trùng với một khách đã có:

```sql
INSERT INTO customers (customer_id, full_name, city, joined_date)
VALUES (18, 'Khách hợp lệ', 'Huế', DATE '2026-01-03'),
       (1, 'Khách trùng mã', 'Huế', DATE '2026-01-03');
```

**Lỗi**

```text
Constraint Error: Duplicate key "customer_id: 1" violates primary key constraint.
```

```sql
SELECT COUNT(*) AS so_khach FROM customers;
```

**Kết quả:**

| so_khach |
|---|
| 17 |

Vẫn là 17 khách: khách 18, dù hoàn toàn hợp lệ, cũng không được thêm, vì cả câu lệnh bị từ chối. Tính chất "tất cả hoặc không gì cả" này giúp dữ liệu không bao giờ rơi vào trạng thái "thêm được một nửa". Bạn sẽ gặp lại nó ở mức rộng hơn trong chương Transactions.

## INSERT … SELECT: thêm dữ liệu từ một truy vấn

Thay vì `VALUES`, bạn có thể đặt một câu `SELECT`: mọi dòng của kết quả sẽ được thêm vào bảng. Bộ phận kế toán muốn lưu trữ các đơn bị hủy:

```sql
CREATE TABLE don_huy_luu_tru (
    order_id      INTEGER PRIMARY KEY,
    customer_id   INTEGER,
    order_date    DATE,
    total_amount  INTEGER
);
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO don_huy_luu_tru (order_id, customer_id, order_date, total_amount)
SELECT order_id, customer_id, order_date, total_amount
FROM orders
WHERE status = 'cancelled';
```

✓ Lệnh chạy thành công · 4 dòng bị ảnh hưởng.

Bốn đơn bị hủy được chép sang bảng lưu trữ trong một câu lệnh. Các cột của câu `SELECT` được ghép với danh sách cột theo **vị trí**, giống như với `UNION` ở bài I15, nên hãy viết hai danh sách theo cùng thứ tự. Câu `SELECT` có thể phức tạp bao nhiêu cũng được: có `JOIN`, `GROUP BY`, truy vấn con, hay bất cứ thứ gì bạn đã học.

## Câu lệnh được xử lý như thế nào?

Hãy xem kỹ câu `INSERT … SELECT` ở trên.

**Bước 1 – Chạy câu SELECT.** Hệ thống tìm các đơn bị hủy, được 4 dòng.

**Kết quả:**

| order_id | customer_id | order_date | total_amount |
|---|---|---|---|
| 6 | 5 | 2024-03-21 | 450 |
| 12 | 9 | 2024-07-19 | 1290 |
| 22 | 7 | 2025-04-04 | 8990 |
| 30 | 5 | 2025-09-27 | 990 |

**Bước 2 – Ghép từng cột theo vị trí.** Cột thứ nhất của kết quả vào `order_id`, cột thứ hai vào `customer_id`, và cứ thế.

**Bước 3 – Kiểm tra từng dòng.** Kiểu dữ liệu, khóa chính và mọi ràng buộc khác của bảng đích được kiểm tra với từng dòng. Chỉ một dòng vi phạm là cả câu lệnh bị từ chối.

**Bước 4 – Ghi các dòng vào bảng.**

**Kết quả:**

| order_id | customer_id | order_date | total_amount |
|---|---|---|---|
| 6 | 5 | 2024-03-21 | 450 |
| 12 | 9 | 2024-07-19 | 1290 |
| 22 | 7 | 2025-04-04 | 8990 |
| 30 | 5 | 2025-09-27 | 990 |

Hãy để ý rằng bảng lưu trữ là một **bản chụp**: nếu sau này có thêm đơn bị hủy, bạn phải chạy lại câu lệnh để chép thêm. Và nếu chạy lại nguyên văn câu lệnh trên, khóa chính sẽ chặn bốn đơn đã có; bài A12 sẽ dạy bạn cách "thêm nếu chưa có".

> **Trên các hệ khác.** PostgreSQL và môi trường học có thêm mệnh đề `RETURNING` để trả về ngay những dòng vừa được thêm, rất tiện khi mã được sinh tự động: `INSERT INTO … VALUES (…) RETURNING customer_id;`. SQL Server có cách tương tự với `OUTPUT`, còn MySQL không có. Ngoài ra, MySQL cho phép một số cách viết riêng như `INSERT … SET cột = giá_trị`, không chạy được ở nơi khác.

## Kết luận

`INSERT` thêm dữ liệu mới, và luôn tuân theo mọi ràng buộc của bảng:

- `INSERT INTO bảng (cột, …) VALUES (…)` thêm một dòng; luôn liệt kê rõ các cột;
- những cột không được liệt kê nhận giá trị mặc định, hoặc `NULL`; cột `NOT NULL` không có mặc định thì bắt buộc phải có giá trị;
- nhiều cặp ngoặc sau `VALUES` thêm nhiều dòng trong một câu lệnh;
- một câu `INSERT` hoặc thêm trọn vẹn mọi dòng, hoặc không thêm dòng nào;
- `INSERT INTO bảng (cột, …) SELECT …` thêm mọi dòng của một kết quả truy vấn, ghép cột theo vị trí.

## Quiz

### Câu 1

Vì sao nên liệt kê rõ các cột trong câu `INSERT`?

- A. Vì không liệt kê cột thì câu lệnh luôn báo lỗi
- B. Vì câu lệnh dễ đọc hơn, và không bị hỏng khi bảng có thêm cột
- C. Vì liệt kê cột giúp câu lệnh chạy nhanh hơn
- D. Vì chỉ khi liệt kê cột mới thêm được nhiều dòng

**Đáp án: B.** Không liệt kê cột vẫn chạy được, nhưng phụ thuộc vào thứ tự và số cột của bảng tại thời điểm viết.

### Câu 2

Bảng `products` có 6 cột, trong đó `stock` là `NOT NULL` và không có giá trị mặc định. Câu lệnh nào chạy được?

- A. `INSERT INTO products VALUES (30, 'Ô che nắng', 8, 3, 250);`
- B. `INSERT INTO products (product_id, product_name) VALUES (30, 'Ô che nắng');`
- C. `INSERT INTO products (product_id, product_name, stock) VALUES (30, 'Ô che nắng', 12);`
- D. `INSERT INTO products (product_id, stock) VALUES (30, 12);`

**Đáp án: C.** A thiếu một giá trị so với số cột của bảng; B thiếu `stock`; D thiếu `product_name`, cũng là một cột `NOT NULL`.

### Câu 3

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

### Câu 4

Trong `INSERT INTO t (a, b) SELECT x, y FROM s;`, các cột được ghép thế nào?

- A. Theo tên: cột `a` nhận giá trị của cột cùng tên trong `s`
- B. Theo vị trí: `x` vào `a`, `y` vào `b`
- C. Ngẫu nhiên
- D. Theo kiểu dữ liệu

**Đáp án: B.** Tên cột của câu `SELECT` không quan trọng; chỉ thứ tự là quan trọng.

### Câu 5

Bảng `don_huy_luu_tru` có khóa chính `order_id` và đã chứa bốn đơn bị hủy. Chạy lại nguyên văn câu `INSERT INTO don_huy_luu_tru … SELECT … WHERE status = 'cancelled'` thì sao?

- A. Bảng có 8 dòng
- B. Câu lệnh bị từ chối vì trùng khóa chính, bảng vẫn có 4 dòng
- C. Bốn dòng cũ bị thay bằng bốn dòng mới
- D. Bảng bị xóa sạch

**Đáp án: B.** Bốn đơn đã có trong bảng, nên lần chạy thứ hai vi phạm khóa chính. Bài A12 sẽ dạy cách thêm những dòng chưa có và bỏ qua những dòng đã có.

## Thực hành

### Bài 1. Nhà cung cấp mới và sản phẩm đầu tiên

Thêm nhà cung cấp mới: mã 7, tên "Thiết bị số Minh Long", người liên hệ "Vũ Đức Minh", ở Hà Nội, chưa có số điện thoại. Sau đó thêm sản phẩm đầu tiên của nhà cung cấp này: mã 23, "Bàn phím không dây", danh mục 7, giá 550, tồn kho 25. Kiểm tra bằng một câu `SELECT` nối hai bảng.

Gợi ý: thứ tự hai câu `INSERT` có quan trọng không, khi `products` có khóa ngoại tham chiếu tới `suppliers`?

**Lời giải**

```sql
INSERT INTO suppliers (supplier_id, supplier_name, contact_name, city)
VALUES (7, 'Thiết bị số Minh Long', 'Vũ Đức Minh', 'Hà Nội');

INSERT INTO products (product_id, product_name, category_id, supplier_id, price, stock)
VALUES (23, 'Bàn phím không dây', 7, 7, 550, 25);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT p.product_name, p.price, s.supplier_name, s.phone
FROM products p
JOIN suppliers s ON s.supplier_id = p.supplier_id
WHERE p.product_id = 23;
```

**Kết quả:**

| product_name | price | supplier_name | phone |
|---|---|---|---|
| Bàn phím không dây | 550 | Thiết bị số Minh Long | NULL |

Nhà cung cấp phải được thêm **trước**, vì khóa ngoại của `products` yêu cầu nhà cung cấp 7 đã tồn tại. Cột `phone` không được liệt kê nên nhận `NULL`, đúng với "chưa có số điện thoại".

### Bài 2. Một đơn hàng mới

Khách 12 đặt đơn hàng đầu tiên, online, ngày 03/01/2026, thanh toán bằng thẻ: 2 chiếc sạc dự phòng (sản phẩm 21, giá 390) và 1 cáp sạc USB-C (sản phẩm 11, giá 90). Đơn đang ở trạng thái `pending`. Hãy thêm đơn (mã 39, với tổng tiền đúng) và các dòng hàng của nó, rồi kiểm tra rằng tổng tiền của đơn khớp với tổng các dòng hàng.

Gợi ý: đơn online thì cột nào để trống? Bảng nào phải được thêm trước?

**Lời giải**

```sql
INSERT INTO orders (order_id, customer_id, employee_id, order_date, status, payment_method, total_amount)
VALUES (39, 12, NULL, DATE '2026-01-03', 'pending', 'card', 870);

INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES (39, 21, 2, 390),
       (39, 11, 1, 90);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
SELECT o.order_id, o.total_amount,
       SUM(oi.quantity * oi.unit_price) AS tong_dong_hang
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_id = 39
GROUP BY o.order_id, o.total_amount;
```

**Kết quả:**

| order_id | total_amount | tong_dong_hang |
|---|---|---|
| 39 | 870 | 870 |

Tổng tiền 870 khớp với hai dòng hàng: 2 × 390 + 90. Đơn phải có trước dòng hàng, vì `order_items` tham chiếu tới `orders`. `employee_id` để `NULL` vì đơn đặt online, còn `delivered_date` không được liệt kê nên cũng là `NULL`, đúng với một đơn chưa giao. Phép kiểm tra cuối chính là kiểm tra số 6 trong bảng kiểm tra chất lượng dữ liệu của bài I50: mỗi khi ghi dữ liệu, hãy kiểm tra lại những quy tắc mà các báo cáo đang tin cậy.

### Bài 3. Bảng khách hàng thân thiết

Tạo bảng `khach_than_thiet` gồm `customer_id` (khóa chính), `full_name` và `so_don`, rồi thêm vào đó những khách có **từ 3 đơn không bị hủy trở lên**, bằng một câu `INSERT … SELECT`. Kiểm tra số dòng của bảng.

Gợi ý: câu `SELECT` cần `JOIN`, `GROUP BY` và `HAVING`.

**Lời giải**

```sql
CREATE TABLE khach_than_thiet (
    customer_id  INTEGER PRIMARY KEY,
    full_name    VARCHAR,
    so_don       INTEGER
);

INSERT INTO khach_than_thiet (customer_id, full_name, so_don)
SELECT c.customer_id, c.full_name, COUNT(*) AS so_don
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
WHERE o.status <> 'cancelled'
GROUP BY c.customer_id, c.full_name
HAVING COUNT(*) >= 3;
```

✓ Lệnh chạy thành công · 7 dòng bị ảnh hưởng.

```sql
SELECT * FROM khach_than_thiet ORDER BY customer_id;
```

**Kết quả:**

| customer_id | full_name | so_don |
|---|---|---|
| 1 | Nguyễn Văn An | 5 |
| 2 | trần thị bình | 4 |
| 3 |   Lê Văn Cường | 4 |
| 4 | PHẠM THỊ DUNG  | 4 |
| 6 | Vũ Thị Em | 4 |
| 8 | Bùi Thị Hạnh | 3 |
| 10 | Dương Thị Lan | 3 |

Bảy khách thân thiết. Mọi kỹ năng truy vấn của hai khóa trước đều có thể đặt vào sau `INSERT INTO`. Đơn 39 mới thêm ở Bài 2 không ảnh hưởng tới kết quả: khách 12 mới có một đơn.
