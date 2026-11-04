# IN, BETWEEN, LIKE, IS NULL

*4 phút đọc*

Bạn cần danh sách khách ở Hà Nội, Đà Nẵng hoặc Cần Thơ. Với những gì đã học, bạn sẽ viết `city = 'Hà Nội' OR city = 'Đà Nẵng' OR city = 'Cần Thơ'`. Chạy được, nhưng dài dòng, và càng nhiều thành phố thì càng dễ sai. Còn ô tìm kiếm trên website thì sao? Khách gõ "tai nghe", bạn phải tìm mọi sản phẩm có cụm từ đó **ở đâu đó** trong tên, dù khách gõ chữ hoa hay chữ thường.

SQL có sẵn bốn công cụ cho những tình huống rất hay gặp này: `IN`, `BETWEEN`, `LIKE` và `IS NULL`.

## IN: thuộc một danh sách

`cột IN (giá_trị_1, giá_trị_2, ...)` đúng khi giá trị của cột nằm trong danh sách. Nó tương đương một chuỗi `OR`, nhưng gọn hơn nhiều:

```sql
SELECT full_name, city
FROM customers
WHERE city IN ('Hà Nội', 'Đà Nẵng', 'Cần Thơ');
```

**Kết quả:**

| full_name | city |
|---|---|
| Nguyễn Văn An | Hà Nội |
|   Lê Văn Cường | Đà Nẵng |
| PHẠM THỊ DUNG  | Hà Nội |
| Hoàng  Minh Đức | Cần Thơ |
| Bùi Thị Hạnh | Hà Nội |
| Ngô Quốc Khánh | Đà Nẵng |
| Trương Thị Ngân | Hà Nội |
| Hồ Văn Phát | Cần Thơ |
| Lâm Văn Sơn | Hà Nội |

Ngược lại, `NOT IN (...)` lấy những dòng **không** thuộc danh sách.

## BETWEEN: trong một khoảng

`cột BETWEEN a AND b` đúng khi giá trị nằm trong khoảng từ `a` đến `b`, **tính cả hai đầu mút**. Nó tương đương `cột >= a AND cột <= b`:

```sql
SELECT product_name, price
FROM products
WHERE price BETWEEN 200 AND 500;
```

**Kết quả:**

| product_name | price |
|---|---|
| Áo sơ mi nữ | 320 |
| Áo khoác gió | 450 |
| Quần jean nam | 420 |
| Sạc nhanh 20W | 250 |
| Chảo chống dính 26cm | 320 |
| Bình giữ nhiệt 500ml | 220 |

`BETWEEN` dùng được cả với ngày: các đơn trong tháng 11/2024 là `order_date BETWEEN DATE '2024-11-01' AND DATE '2024-11-30'`. Có một quy tắc cần nhớ: **giá trị nhỏ phải đứng trước**. `BETWEEN 500 AND 200` không báo lỗi, nhưng không trả về dòng nào.

## LIKE: tìm theo mẫu

`LIKE` so sánh một chuỗi với một **mẫu**. Trong mẫu có hai ký tự đặc biệt:

- `%` khớp với **một chuỗi bất kỳ**, kể cả chuỗi rỗng;
- `_` khớp với **đúng một ký tự**.

| Mẫu | Ý nghĩa | Ví dụ khớp |
|---|---|---|
| `'Áo%'` | bắt đầu bằng "Áo" | Áo thun nam basic |
| `'%20W'` | kết thúc bằng "20W" | Sạc nhanh 20W |
| `'%tai nghe%'` | chứa "tai nghe" ở bất kỳ đâu | Hộp đựng tai nghe |
| `'_uần%'` | ký tự thứ hai đến thứ tư là "uần" | Quần jean nam |

Các sản phẩm có tên bắt đầu bằng "Áo":

```sql
SELECT product_name
FROM products
WHERE product_name LIKE 'Áo%';
```

**Kết quả:**

| product_name |
|---|
| Áo thun nam basic |
| Áo sơ mi nữ |
| Áo khoác gió |
| Áo len cổ lọ |

> **Lưu ý.** `LIKE` **phân biệt chữ hoa, chữ thường**. Để tìm không phân biệt, hãy chuyển cả cột về chữ thường bằng hàm `LOWER` (bạn sẽ học kỹ ở bài B25), rồi so với một mẫu viết thường.

Đây chính là cách làm ô tìm kiếm "tai nghe":

```sql
SELECT product_name
FROM products
WHERE LOWER(product_name) LIKE '%tai nghe%';
```

**Kết quả:**

| product_name |
|---|
| Tai nghe Bluetooth Q2 |
| Hộp đựng tai nghe |
| Tai nghe chụp tai Studio |

Nếu bỏ `LOWER`, bạn chỉ tìm thấy "Hộp đựng tai nghe", còn "Tai nghe Bluetooth Q2" và "Tai nghe chụp tai Studio" bị bỏ sót vì chữ "T" viết hoa:

```sql
SELECT product_name
FROM products
WHERE product_name LIKE '%tai nghe%';
```

**Kết quả:**

| product_name |
|---|
| Hộp đựng tai nghe |

## IS NULL: tìm ô trống

Để tìm những ô không có giá trị, dùng `IS NULL`; để tìm những ô có giá trị, dùng `IS NOT NULL`. Nhân viên chưa có số điện thoại:

```sql
SELECT full_name, phone
FROM employees
WHERE phone IS NULL;
```

**Kết quả:**

| full_name | phone |
|---|---|
| Ngô Thị Hương | NULL |
| Mai Thùy Linh | NULL |
| Châu Ngọc Ánh | NULL |
| Tạ Minh Khoa | NULL |

Vì sao không viết `phone = NULL`? Câu trả lời thú vị đến mức xứng đáng có riêng một bài, chính là bài tiếp theo.

## Câu lệnh được xử lý như thế nào?

Lấy ví dụ câu lệnh tìm sản phẩm giá từ 200 đến 500.

**Bước 1 – FROM products.** Hệ thống lấy toàn bộ 20 sản phẩm.

**Bước 2 – WHERE price BETWEEN 200 AND 500.** `BETWEEN` được kiểm tra như hai phép so sánh `price >= 200` và `price <= 500` ghép bằng `AND`. Sản phẩm có giá `NULL` cho kết quả "không biết" và bị loại.

**Kết quả:**

| product_id | product_name | price | tu_200 | den_500 | trong_khoang |
|---|---|---|---|---|---|
| 1 | Áo thun nam basic | 150 | false | true | false |
| 2 | Áo sơ mi nữ | 320 | true | true | true |
| 3 | Áo khoác gió | 450 | true | true | true |
| 4 | Quần jean nam | 420 | true | true | true |
| 5 | Quần short thể thao | 180 | false | true | false |
| 6 | Điện thoại Nova 5 | 5990 | true | false | false |
| 7 | Điện thoại Nova 5 Pro | 8990 | true | false | false |
| 8 | Tai nghe Bluetooth Q2 | 650 | true | false | false |
| 9 | Hộp đựng tai nghe | 90 | false | true | false |
| 10 | Sạc nhanh 20W | 250 | true | true | true |
| 11 | Cáp sạc USB-C | 90 | false | true | false |
| 12 | Nồi chiên không dầu | 1890 | true | false | false |
| 13 | Bộ dao nhà bếp | 650 | true | false | false |
| 14 | Chảo chống dính 26cm | 320 | true | true | true |
| 15 | Máy xay sinh tố | 990 | true | false | false |
| 16 | Tai nghe chụp tai Studio | 1290 | true | false | false |
| 17 | Ốp lưng điện thoại | 120 | false | true | false |
| 18 | Áo len cổ lọ | NULL | NULL | NULL | NULL |
| 19 | Bình giữ nhiệt 500ml | 220 | true | true | true |
| 20 | Đồng hồ thông minh Fit | 2490 | true | false | false |

**Bước 3 – SELECT product_name, price.** Còn lại 6 sản phẩm.

## Một bẫy với BETWEEN và ngày giờ

Với cột kiểu `DATE`, `BETWEEN DATE '2024-11-01' AND DATE '2024-11-30'` lấy đủ cả ngày 30/11. Nhưng nếu cột có kiểu `TIMESTAMP` (có giờ), đầu mút `2024-11-30` thực chất là `2024-11-30 00:00:00`, nên mọi đơn đặt trong ngày 30/11 sau nửa đêm đều bị bỏ sót. Với dữ liệu có giờ, cách an toàn là dùng `>= DATE '2024-11-01' AND < DATE '2024-12-01'`.

> **Trên các hệ khác.** MySQL với cấu hình mặc định so sánh `LIKE` không phân biệt hoa thường (và cả dấu), nên `LIKE '%tai nghe%'` trên MySQL tìm được cả ba sản phẩm. PostgreSQL và môi trường học có thêm toán tử `ILIKE` (LIKE không phân biệt hoa thường), nhưng MySQL và SQL Server không có. Cách `LOWER(cột) LIKE '...'` chạy được ở mọi nơi.

## Kết luận

Bốn công cụ trong bài giúp điều kiện lọc vừa gọn vừa đúng:

- `IN (...)` kiểm tra giá trị có thuộc một danh sách, thay cho chuỗi `OR` dài;
- `BETWEEN a AND b` kiểm tra một khoảng, tính cả hai đầu mút, giá trị nhỏ đứng trước;
- `LIKE` tìm theo mẫu với `%` (chuỗi bất kỳ) và `_` (một ký tự), và phân biệt hoa thường;
- `LOWER(cột) LIKE 'mẫu viết thường'` giúp tìm kiếm không phân biệt hoa thường trên mọi hệ;
- `IS NULL` và `IS NOT NULL` tìm ô trống và ô có giá trị.

## Quiz

### Câu 1

Có 2 sản phẩm giá 320, 1 sản phẩm giá 420 và 1 sản phẩm giá 450. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT product_name, price
FROM products
WHERE price BETWEEN 320 AND 450;
```

- A. 1
- B. 2
- C. 3
- D. 4

**Đáp án: D.** `BETWEEN` tính cả hai đầu mút, nên các sản phẩm giá đúng 320 và đúng 450 đều được giữ.

**Kết quả:**

| product_name | price |
|---|---|
| Áo sơ mi nữ | 320 |
| Áo khoác gió | 450 |
| Quần jean nam | 420 |
| Chảo chống dính 26cm | 320 |

### Câu 2

Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT product_name
FROM products
WHERE product_name LIKE 'Tai nghe%';
```

- A. 1
- B. 2
- C. 3
- D. 0

**Đáp án: B.** Mẫu yêu cầu tên **bắt đầu** bằng "Tai nghe" (chữ T hoa): "Tai nghe Bluetooth Q2" và "Tai nghe chụp tai Studio". "Hộp đựng tai nghe" không bắt đầu bằng cụm này.

**Kết quả:**

| product_name |
|---|
| Tai nghe Bluetooth Q2 |
| Tai nghe chụp tai Studio |

### Câu 3

Mẫu `LIKE` nào tìm tên khách hàng có chữ "Văn" ở **bất kỳ vị trí nào**?

- A. `'Văn'`
- B. `'Văn%'`
- C. `'%Văn%'`
- D. `'_Văn_'`

**Đáp án: C.** `%` ở hai bên cho phép "Văn" đứng ở đầu, giữa hay cuối. B chỉ khớp tên bắt đầu bằng "Văn"; D yêu cầu đúng một ký tự trước và sau.

### Câu 4

Có 15 khách, trong đó 5 khách ở Hà Nội và 3 khách ở TP. Hồ Chí Minh; mọi khách đều có thành phố. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT full_name, city
FROM customers
WHERE city NOT IN ('Hà Nội', 'TP. Hồ Chí Minh');
```

- A. 7
- B. 8
- C. 10
- D. 12

**Đáp án: A.** 15 − 5 − 3 = 7 khách ở các thành phố còn lại.

**Kết quả:**

| full_name | city |
|---|---|
|   Lê Văn Cường | Đà Nẵng |
| Hoàng  Minh Đức | Cần Thơ |
| Đỗ Văn Giang | Hải Phòng |
| Ngô Quốc Khánh | Đà Nẵng |
| Dương Thị Lan | Nha Trang |
| Hồ Văn Phát | Cần Thơ |
| Kiều Thị Quyên | Nha Trang |

### Câu 5

Bạn muốn tìm sản phẩm có chữ "sạc" trong tên, không phân biệt hoa thường. Điều kiện nào chạy đúng trên mọi hệ?

- A. `product_name LIKE '%sạc%'`
- B. `LOWER(product_name) LIKE '%sạc%'`
- C. `LOWER(product_name) LIKE '%Sạc%'`
- D. `product_name ILIKE '%sạc%'`

**Đáp án: B.** A bỏ sót tên viết hoa chữ đầu như "Sạc nhanh 20W"; C đã đưa tên về chữ thường nhưng mẫu lại có chữ hoa nên không khớp; D không chạy trên MySQL, SQL Server.

## Thực hành

### Bài 1. Khách hàng ở ba thành phố

Liệt kê khách hàng ở Hà Nội, Đà Nẵng hoặc Cần Thơ: `full_name`, `city`, `phone`. Dùng `IN`.

Gợi ý: tên thành phố phải viết đúng dấu như trong dữ liệu: `'Hà Nội'`, `'Đà Nẵng'`, `'Cần Thơ'`.

**Lời giải**

```sql
SELECT full_name, city, phone
FROM customers
WHERE city IN ('Hà Nội', 'Đà Nẵng', 'Cần Thơ');
```

**Kết quả:**

| full_name | city | phone |
|---|---|---|
| Nguyễn Văn An | Hà Nội | 0901234567 |
|   Lê Văn Cường | Đà Nẵng | NULL |
| PHẠM THỊ DUNG  | Hà Nội | 0987654321 |
| Hoàng  Minh Đức | Cần Thơ | 0978123456 |
| Bùi Thị Hạnh | Hà Nội | 0934567812 |
| Ngô Quốc Khánh | Đà Nẵng | 0923456781 |
| Trương Thị Ngân | Hà Nội | 0956781234 |
| Hồ Văn Phát | Cần Thơ | 0967812345 |
| Lâm Văn Sơn | Hà Nội | 0989012345 |

Cách viết bằng ba vế `OR` cũng cho cùng kết quả, nhưng `IN` gọn hơn và tránh được lỗi thứ tự ưu tiên khi điều kiện dài thêm.

### Bài 2. Đơn hàng quý 4 năm 2025

Liệt kê đơn hàng đặt trong quý 4 năm 2025 (từ 01/10/2025 đến hết 31/12/2025): `order_id`, `order_date`, `status`. Dùng `BETWEEN`.

Gợi ý: quý 4 gồm tháng 10, 11, 12; `BETWEEN` tính cả hai đầu mút và giá trị nhỏ đứng trước.

**Lời giải**

```sql
SELECT order_id, order_date, status
FROM orders
WHERE order_date BETWEEN DATE '2025-10-01' AND DATE '2025-12-31';
```

**Kết quả:**

| order_id | order_date | status |
|---|---|---|
| 31 | 2025-10-10 | delivered |
| 32 | 2025-11-11 | delivered |
| 33 | 2025-11-11 | delivered |
| 34 | 2025-11-28 | shipping |
| 35 | 2025-12-05 | shipping |
| 36 | 2025-12-18 | pending |
| 37 | 2025-12-22 | pending |
| 38 | 2025-12-28 | pending |

Có 8 đơn. Nếu đảo hai đầu mút (`BETWEEN DATE '2025-12-31' AND DATE '2025-10-01'`), kết quả sẽ rỗng.

### Bài 3. Ô tìm kiếm "tai nghe"

Mô phỏng ô tìm kiếm: tìm mọi sản phẩm có cụm "tai nghe" trong tên, **không phân biệt hoa thường**. Hiển thị `product_id`, `product_name`, `price`.

Gợi ý: chuyển tên sản phẩm về chữ thường bằng `LOWER`, và dùng mẫu có `%` ở hai bên.

**Lời giải**

```sql
SELECT product_id, product_name, price
FROM products
WHERE LOWER(product_name) LIKE '%tai nghe%';
```

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 8 | Tai nghe Bluetooth Q2 | 650 |
| 9 | Hộp đựng tai nghe | 90 |
| 16 | Tai nghe chụp tai Studio | 1290 |

Có 3 sản phẩm. Nếu quên `LOWER`, bạn chỉ thấy 1 sản phẩm; nếu có `LOWER` nhưng mẫu viết `'%Tai nghe%'`, bạn sẽ không thấy sản phẩm nào.
