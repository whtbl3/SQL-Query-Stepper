# INNER JOIN

*4 phút đọc*

Bộ phận chăm sóc khách hàng muốn gọi điện cho những khách có đơn bị hủy, và họ cần biết: đơn nào bị hủy, của khách nào, khách đó ở thành phố nào? Thông tin đơn hàng nằm ở bảng `orders`; tên và thành phố của khách nằm ở bảng `customers`. Hai bảng liên kết với nhau qua `customer_id`, như bạn đã thấy ở bài trước.

`JOIN` ghép hai bảng đó thành **một bảng kết quả duy nhất**, trong đó mỗi đơn hàng đứng cạnh thông tin của chính khách đã đặt nó. Đây là phép nối bạn sẽ dùng nhiều nhất.

## Cú pháp

```sql
SELECT ...
FROM bảng_A a
JOIN bảng_B b ON a.khóa = b.khóa;
```

- `a` và `b` là **alias của bảng**: những tên viết tắt mà bạn dùng trong suốt câu lệnh.
- `ON` chỉ ra **điều kiện ghép**: một dòng của A được ghép với một dòng của B khi điều kiện đó đúng.
- `JOIN` và `INNER JOIN` là một; từ `INNER` có thể viết hoặc không.

Danh sách đơn bị hủy, kèm tên và thành phố của khách:

```sql
SELECT o.order_id, o.order_date, c.full_name, c.city
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.status = 'cancelled'
ORDER BY o.order_id;
```

**Kết quả:**

| order_id | order_date | full_name | city |
|---|---|---|---|
| 6 | 2024-03-21 | Hoàng  Minh Đức | Cần Thơ |
| 12 | 2024-07-19 | Ngô Quốc Khánh | Đà Nẵng |
| 22 | 2025-04-04 | Đỗ Văn Giang | Hải Phòng |
| 30 | 2025-09-27 | Hoàng  Minh Đức | Cần Thơ |

## Ghi rõ cột thuộc bảng nào

Khi hai bảng có những cột trùng tên, như `customer_id` có ở cả `orders` lẫn `customers`, bạn phải viết rõ `o.customer_id` hay `c.customer_id`. Nếu viết trơn `customer_id`, hệ thống không biết bạn muốn cột của bảng nào và báo lỗi "mơ hồ":

```sql
SELECT customer_id, full_name
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id;
```

**Lỗi**

```text
Binder Error: Ambiguous reference to column name "customer_id" (use: 'o.customer_id' or 'c.customer_id')
```

> **Thói quen tốt.** Khi câu lệnh có từ hai bảng trở lên, hãy ghi alias trước **mọi** cột, kể cả những cột không trùng tên. Người đọc sẽ biết ngay mỗi cột đến từ đâu.

## INNER JOIN chỉ giữ những dòng khớp

Mỗi đơn hàng được ghép với đúng một khách. Nhưng những khách **chưa có đơn nào**, như khách 11, 12, 13 và 15, thì không có dòng nào để ghép, nên họ **không xuất hiện** trong kết quả của `orders JOIN customers`. Đó là bản chất của `INNER JOIN`: chỉ giữ lại những cặp dòng khớp nhau ở cả hai bảng. Bài tiếp theo sẽ chỉ bạn cách giữ lại cả những khách chưa mua hàng.

## Kết hợp JOIN với GROUP BY

Một khi đã nối xong, bạn có thể dùng mọi thứ đã học ở khóa Basic trên bảng ghép. Ví dụ, doanh thu từ các đơn đã giao **theo thành phố của khách**, thông tin mà bảng `orders` không có:

```sql
SELECT c.city, COUNT(*) AS so_don, SUM(o.total_amount) AS doanh_thu
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.status = 'delivered'
GROUP BY c.city
ORDER BY doanh_thu DESC;
```

**Kết quả:**

| city | so_don | doanh_thu |
|---|---|---|
| Hà Nội | 11 | 26090 |
| TP. Hồ Chí Minh | 7 | 21410 |
| Đà Nẵng | 5 | 14200 |
| Nha Trang | 4 | 6990 |
| Cần Thơ | 1 | 990 |
| Hải Phòng | 1 | 740 |

Thứ tự xử lý của câu `SELECT` được mở rộng thêm một chút: `FROM` cùng với `JOIN` tạo ra bảng ghép trước, rồi mới đến `WHERE`, `GROUP BY`, `HAVING`, `SELECT`, `ORDER BY` và `LIMIT`.

## Câu lệnh được xử lý như thế nào?

Hãy đi lại câu lệnh tìm đơn bị hủy ở đầu bài.

**Bước 1 – FROM orders o.** Hệ thống lấy 38 đơn hàng. Dưới đây là 5 dòng đầu, với các cột liên quan:

**Kết quả:**

| order_id | customer_id | order_date | status |
|---|---|---|---|
| 1 | 1 | 2024-01-05 | delivered |
| 2 | 2 | 2024-01-18 | delivered |
| 3 | 3 | 2024-02-02 | delivered |
| 4 | 1 | 2024-02-14 | delivered |
| 5 | 4 | 2024-03-03 | delivered |

*… và 33 dòng nữa*

**Bước 2 – JOIN customers c ON o.customer_id = c.customer_id.** Mỗi đơn được ghép với dòng khách có cùng `customer_id`. Bảng ghép vẫn có 38 dòng, vì mỗi đơn có đúng một khách, nhưng giờ có thêm các cột của `customers`:

**Kết quả:**

| order_id | o_customer_id | status | c_customer_id | full_name | city |
|---|---|---|---|---|---|
| 1 | 1 | delivered | 1 | Nguyễn Văn An | Hà Nội |
| 2 | 2 | delivered | 2 | trần thị bình | TP. Hồ Chí Minh |
| 3 | 3 | delivered | 3 |   Lê Văn Cường | Đà Nẵng |
| 4 | 1 | delivered | 1 | Nguyễn Văn An | Hà Nội |
| 5 | 4 | delivered | 4 | PHẠM THỊ DUNG  | Hà Nội |

*… và 33 dòng nữa*

**Bước 3 – WHERE o.status = 'cancelled'.** Còn lại 4 dòng.

**Bước 4 – SELECT, ORDER BY o.order_id.** Hệ thống giữ 4 cột cần hiển thị và sắp theo mã đơn.

## Nối sai khóa: lỗi không báo lỗi

Câu lệnh dưới đây chạy được, và trả về 15 dòng trông rất "hợp lý":

```sql
SELECT o.order_id, c.full_name
FROM orders o
JOIN customers c ON o.order_id = c.customer_id;
```

**Kết quả:**

| order_id | full_name |
|---|---|
| 1 | Nguyễn Văn An |
| 2 | trần thị bình |
| 3 |   Lê Văn Cường |

*… và 12 dòng nữa*

Nhưng nó hoàn toàn sai: câu lệnh ghép đơn số 1 với khách số 1, đơn số 2 với khách số 2… theo **mã đơn**, chứ không theo người mua thật sự. Hệ thống không thể biết bạn nối nhầm, vì về mặt cú pháp mọi thứ đều đúng. Luôn kiểm tra rằng khóa nối là cặp cột **có cùng ý nghĩa**.

> **Trên các hệ khác.** Khi hai cột nối có cùng tên, bạn có thể viết gọn `JOIN customers USING (customer_id)`; cách này chạy trên PostgreSQL, MySQL, Oracle và môi trường học, nhưng không chạy trên SQL Server. Bạn cũng có thể gặp cách viết cũ `FROM orders o, customers c WHERE o.customer_id = c.customer_id`; nó vẫn chạy ở mọi nơi, nhưng rất dễ quên điều kiện nối (bài I08 sẽ cho bạn thấy hậu quả). Cuối cùng, Oracle không cho viết `AS` trước alias **bảng**, nên khóa học viết `FROM orders o` thay vì `FROM orders AS o`.

## Kết luận

`INNER JOIN` là phép nối cơ bản nhất, và cũng được dùng nhiều nhất:

- `JOIN bảng b ON a.khóa = b.khóa` ghép mỗi dòng của bảng này với dòng khớp ở bảng kia;
- alias bảng giúp câu lệnh gọn; hãy ghi alias trước mọi cột khi có từ hai bảng trở lên;
- `INNER JOIN` chỉ giữ những dòng khớp ở cả hai bảng;
- sau khi nối, mọi kỹ thuật của khóa Basic (`WHERE`, `GROUP BY`, `ORDER BY`…) đều dùng được trên bảng ghép;
- nối sai khóa không báo lỗi, nên hãy luôn kiểm tra ý nghĩa của khóa nối.

## Quiz

### Câu 1

Mỗi đơn hàng thuộc về đúng một khách, và có tất cả 38 đơn. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT o.order_id, c.full_name
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id;
```

- A. 15
- B. 38
- C. 570
- D. 11

**Đáp án: B.** Mỗi đơn được ghép với đúng một khách, nên số dòng bằng số đơn. Con số 570 = 38 × 15 là kết quả khi ghép mọi đơn với mọi khách, như bạn sẽ thấy ở bài I08.

**Kết quả:**

| order_id | full_name |
|---|---|
| 1 | Nguyễn Văn An |
| 2 | trần thị bình |
| 3 |   Lê Văn Cường |

*… và 35 dòng nữa*

### Câu 2

Câu lệnh nối `orders` và `customers` báo lỗi "Ambiguous reference to column name customer_id". Cách sửa nào đúng?

- A. Đổi tên cột trong bảng
- B. Ghi rõ `o.customer_id` hoặc `c.customer_id`
- C. Bỏ điều kiện `ON`
- D. Dùng `SELECT *`

**Đáp án: B.** Hai bảng cùng có cột `customer_id`, nên hệ thống cần biết bạn muốn cột nào.

### Câu 3

Khách hàng số 11 chưa có đơn nào. Trong kết quả của `orders o JOIN customers c ON o.customer_id = c.customer_id`, khách 11 xuất hiện bao nhiêu lần?

- A. 0
- B. 1, với các cột đơn hàng là `NULL`
- C. 38
- D. Báo lỗi

**Đáp án: A.** `INNER JOIN` chỉ giữ những cặp dòng khớp nhau. Khách 11 không khớp với đơn nào nên không xuất hiện. Cách B là hành vi của `LEFT JOIN`, bài tiếp theo.

### Câu 4

Danh mục 6 (Điện thoại) có 2 sản phẩm. Câu lệnh sau trả về gì?

```sql
SELECT p.product_name, c.category_name
FROM products p
JOIN categories c ON p.category_id = c.category_id
WHERE c.category_name = 'Điện thoại';
```

- A. 1 dòng "Điện thoại"
- B. 2 dòng, mỗi dòng một điện thoại kèm tên danh mục
- C. 20 dòng
- D. Báo lỗi vì lọc theo cột của bảng thứ hai

**Đáp án: B.** Sau khi nối, `WHERE` lọc được theo cột của bất kỳ bảng nào trong bảng ghép.

**Kết quả:**

| product_name | category_name |
|---|---|
| Điện thoại Nova 5 | Điện thoại |
| Điện thoại Nova 5 Pro | Điện thoại |

### Câu 5

Câu lệnh `... JOIN customers c ON o.order_id = c.customer_id` chạy được và trả về 15 dòng. Nhận định nào đúng?

- A. Câu lệnh đúng, vì không báo lỗi
- B. Câu lệnh sai: nó ghép đơn với khách theo mã đơn, không theo người mua
- C. Câu lệnh đúng nhưng chậm
- D. Câu lệnh tương đương với nối theo `customer_id`

**Đáp án: B.** Khóa nối phải là cặp cột có cùng ý nghĩa. Hệ thống không phát hiện được lỗi logic này.

## Thực hành

### Bài 1. Danh sách đơn hàng kèm khách

Hiển thị mọi đơn hàng: `order_id`, `order_date`, `status`, tên khách (`full_name`) và thành phố (`city`). Sắp theo `order_id`.

Gợi ý: nối `orders` với `customers` theo `customer_id`, đặt alias `o` và `c`.

**Lời giải**

```sql
SELECT o.order_id, o.order_date, o.status, c.full_name, c.city
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
ORDER BY o.order_id;
```

**Kết quả:**

| order_id | order_date | status | full_name | city |
|---|---|---|---|---|
| 1 | 2024-01-05 | delivered | Nguyễn Văn An | Hà Nội |
| 2 | 2024-01-18 | delivered | trần thị bình | TP. Hồ Chí Minh |
| 3 | 2024-02-02 | delivered |   Lê Văn Cường | Đà Nẵng |
| 4 | 2024-02-14 | delivered | Nguyễn Văn An | Hà Nội |
| 5 | 2024-03-03 | delivered | PHẠM THỊ DUNG  | Hà Nội |

*… và 33 dòng nữa*

Kết quả có 38 dòng, mỗi đơn một dòng. Nếu bạn chỉ nhận được 15 dòng, rất có thể bạn đã nối nhầm `o.order_id = c.customer_id`.

### Bài 2. Sản phẩm cao cấp và danh mục

Hiển thị các sản phẩm giá trên 1000, kèm tên danh mục: `product_name`, `price`, `category_name`, sắp giá giảm dần.

Gợi ý: nối `products` với `categories` theo `category_id`, rồi lọc giá trong `WHERE`.

**Lời giải**

```sql
SELECT p.product_name, p.price, c.category_name
FROM products p
JOIN categories c ON p.category_id = c.category_id
WHERE p.price > 1000
ORDER BY p.price DESC;
```

**Kết quả:**

| product_name | price | category_name |
|---|---|---|
| Điện thoại Nova 5 Pro | 8990 | Điện thoại |
| Điện thoại Nova 5 | 5990 | Điện thoại |
| Đồng hồ thông minh Fit | 2490 | Phụ kiện điện tử |
| Nồi chiên không dầu | 1890 | Nhà bếp |
| Tai nghe chụp tai Studio | 1290 | Phụ kiện điện tử |

Có 5 sản phẩm cao cấp, thuộc ba danh mục khác nhau.

### Bài 3. Doanh thu theo thành phố

Tính doanh thu từ các đơn **đã giao** theo thành phố của khách: `city`, `so_don`, `doanh_thu`, sắp `doanh_thu` giảm dần.

Gợi ý: thành phố nằm ở `customers`, tiền nằm ở `orders`, nên cần nối; lọc đơn đã giao trước khi nhóm theo `c.city`.

**Lời giải**

```sql
SELECT c.city, COUNT(*) AS so_don, SUM(o.total_amount) AS doanh_thu
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.status = 'delivered'
GROUP BY c.city
ORDER BY doanh_thu DESC;
```

**Kết quả:**

| city | so_don | doanh_thu |
|---|---|---|
| Hà Nội | 11 | 26090 |
| TP. Hồ Chí Minh | 7 | 21410 |
| Đà Nẵng | 5 | 14200 |
| Nha Trang | 4 | 6990 |
| Cần Thơ | 1 | 990 |
| Hải Phòng | 1 | 740 |

Nếu bạn nhóm theo `o.customer_id`, bạn sẽ nhận doanh thu theo từng **khách**, không phải theo thành phố: nhiều khách cùng một thành phố cần được gộp chung.
