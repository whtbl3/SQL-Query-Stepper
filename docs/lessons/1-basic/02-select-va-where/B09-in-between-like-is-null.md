# IN, BETWEEN, LIKE, IS NULL

*4 phút đọc*

Bạn cần danh sách khách ở New York, Chicago hoặc Austin. Với những gì đã học, bạn sẽ viết `city = 'New York' OR city = 'Chicago' OR city = 'Austin'`. Chạy được, nhưng dài dòng, và càng nhiều thành phố thì càng dễ sai. Còn ô tìm kiếm trên website thì sao? Khách gõ "phone", bạn phải tìm mọi sản phẩm có cụm từ đó **ở đâu đó** trong tên, dù khách gõ chữ hoa hay chữ thường.

SQL có sẵn bốn công cụ cho những tình huống rất hay gặp này: `IN`, `BETWEEN`, `LIKE` và `IS NULL`.

## IN: thuộc một danh sách

`cột IN (giá_trị_1, giá_trị_2, ...)` đúng khi giá trị của cột nằm trong danh sách. Nó tương đương một chuỗi `OR`, nhưng gọn hơn nhiều:

```sql
SELECT full_name, city
FROM customers
WHERE city IN ('New York', 'Chicago', 'Austin');
```

**Kết quả:**

| full_name | city |
|---|---|
| Alice Carter | New York |
| bob martin | Chicago |
| 'DANA·LEE·' | New York |
| 'Evan··Brooks' | Austin |
| Julia Adams | Austin |

Ngược lại, `NOT IN (...)` lấy những dòng **không** thuộc danh sách.

## BETWEEN: trong một khoảng

`cột BETWEEN a AND b` đúng khi giá trị nằm trong khoảng từ `a` đến `b`, **tính cả hai đầu mút**. Nó tương đương `cột >= a AND cột <= b`:

```sql
SELECT product_name, price
FROM products
WHERE price BETWEEN 40 AND 90;
```

**Kết quả:**

| product_name | price |
|---|---|
| Rain Jacket | 45 |
| Denim Jeans | 42 |

`BETWEEN` dùng được cả với ngày: các đơn trong tháng 11/2024 là `order_date BETWEEN DATE '2024-11-01' AND DATE '2024-11-30'`. Có một quy tắc cần nhớ: **giá trị nhỏ phải đứng trước**. `BETWEEN 90 AND 40` không báo lỗi, nhưng không trả về dòng nào.

## LIKE: tìm theo mẫu

`LIKE` so sánh một chuỗi với một **mẫu**. Trong mẫu có hai ký tự đặc biệt:

- `%` khớp với **một chuỗi bất kỳ**, kể cả chuỗi rỗng;
- `_` khớp với **đúng một ký tự**.

| Mẫu | Ý nghĩa | Ví dụ khớp |
|---|---|---|
| `'Nova%'` | bắt đầu bằng "Nova" | Nova Phone |
| `'%Jeans'` | kết thúc bằng "Jeans" | Denim Jeans |
| `'%Shirt%'` | chứa "Shirt" ở bất kỳ đâu | Linen Shirt |
| `'_ain%'` | ký tự thứ hai đến thứ tư là "ain" | Rain Jacket |

Các sản phẩm có tên bắt đầu bằng "Nova":

```sql
SELECT product_name
FROM products
WHERE product_name LIKE 'Nova%';
```

**Kết quả:**

| product_name |
|---|
| Nova Phone |

> **Lưu ý.** `LIKE` **phân biệt chữ hoa, chữ thường**. Để tìm không phân biệt, hãy chuyển cả cột về chữ thường bằng hàm `LOWER` (bạn sẽ học kỹ ở bài B25), rồi so với một mẫu viết thường.

Đây chính là cách làm ô tìm kiếm "phone":

```sql
SELECT product_name
FROM products
WHERE LOWER(product_name) LIKE '%phone%';
```

**Kết quả:**

| product_name |
|---|
| Nova Phone |
| Phone Case |

Nếu bỏ `LOWER`, bạn không tìm thấy sản phẩm nào, vì trong cả hai tên "Nova Phone" và "Phone Case", chữ "P" đều viết hoa:

```sql
SELECT product_name
FROM products
WHERE product_name LIKE '%phone%';
```

**Kết quả:**

| product_name |
|---|

*(Không có dòng nào)*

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
| Nora Kim | NULL |
| Leo Russo | NULL |

Vì sao không viết `phone = NULL`? Câu trả lời thú vị đến mức xứng đáng có riêng một bài, chính là bài tiếp theo.

## Câu lệnh được xử lý như thế nào?

Lấy ví dụ câu lệnh tìm sản phẩm giá từ 40 đến 90.

**Bước 1 – FROM products.** Hệ thống lấy toàn bộ 8 sản phẩm.

**Bước 2 – WHERE price BETWEEN 40 AND 90.** `BETWEEN` được kiểm tra như hai phép so sánh `price >= 40` và `price <= 90` ghép bằng `AND`. Sản phẩm có giá `NULL` cho kết quả "không biết" và bị loại.

**Kết quả:**

| product_id | product_name | price | from_40 | to_90 | in_range |
|---|---|---|---|---|---|
| 1 | Basic T-Shirt | 15 | false | true | false |
| 2 | Linen Shirt | 32 | false | true | false |
| 3 | Rain Jacket | 45 | true | true | true |
| 4 | Denim Jeans | 42 | true | true | true |
| 5 | Nova Phone | 599 | true | false | false |
| 6 | Phone Case | 12 | false | true | false |
| 7 | USB-C Cable | 9 | false | true | false |
| 8 | Wool Sweater | NULL | NULL | NULL | NULL |

**Bước 3 – SELECT product_name, price.** Còn lại 2 sản phẩm.

## Một bẫy với BETWEEN và ngày giờ

Với cột kiểu `DATE`, `BETWEEN DATE '2024-11-01' AND DATE '2024-11-30'` lấy đủ cả ngày 30/11. Nhưng nếu cột có kiểu `TIMESTAMP` (có giờ), đầu mút `2024-11-30` thực chất là `2024-11-30 00:00:00`, nên mọi đơn đặt trong ngày 30/11 sau nửa đêm đều bị bỏ sót. Với dữ liệu có giờ, cách an toàn là dùng `>= DATE '2024-11-01' AND < DATE '2024-12-01'`.

> **Trên các hệ khác.** MySQL với cấu hình mặc định so sánh `LIKE` không phân biệt hoa thường (và cả dấu), nên `LIKE '%phone%'` trên MySQL tìm được cả hai sản phẩm. PostgreSQL và môi trường học có thêm toán tử `ILIKE` (LIKE không phân biệt hoa thường), nhưng MySQL và SQL Server không có. Cách `LOWER(cột) LIKE '...'` chạy được ở mọi nơi.

## Kết luận

Bốn công cụ trong bài giúp điều kiện lọc vừa gọn vừa đúng:

- `IN (...)` kiểm tra giá trị có thuộc một danh sách, thay cho chuỗi `OR` dài;
- `BETWEEN a AND b` kiểm tra một khoảng, tính cả hai đầu mút, giá trị nhỏ đứng trước;
- `LIKE` tìm theo mẫu với `%` (chuỗi bất kỳ) và `_` (một ký tự), và phân biệt hoa thường;
- `LOWER(cột) LIKE 'mẫu viết thường'` giúp tìm kiếm không phân biệt hoa thường trên mọi hệ;
- `IS NULL` và `IS NOT NULL` tìm ô trống và ô có giá trị.

## Quiz

### Câu 1

Điều kiện `WHERE price BETWEEN 32 AND 45` giữ những sản phẩm nào trong bảng dưới đây?

| product_name | price |
|---|---|
| Basic T-Shirt | 15 |
| Linen Shirt | 32 |
| Denim Jeans | 42 |
| Rain Jacket | 45 |

- A. Chỉ Denim Jeans
- B. Denim Jeans và Rain Jacket
- C. Linen Shirt, Denim Jeans và Rain Jacket
- D. Cả bốn sản phẩm

**Đáp án: C.** `BETWEEN` tính cả hai đầu mút: 32 và 45 đều được giữ, chỉ 15 nằm ngoài khoảng.

### Câu 2

Điều kiện `WHERE product_name LIKE 'Phone%'` giữ sản phẩm nào trong bảng dưới đây?

| product_name |
|---|
| Nova Phone |
| Phone Case |
| USB-C Cable |

- A. Cả ba
- B. Chỉ "Phone Case"
- C. "Nova Phone" và "Phone Case"
- D. Không sản phẩm nào

**Đáp án: B.** Mẫu `'Phone%'` yêu cầu tên **bắt đầu** bằng "Phone". Tên "Nova Phone" có "Phone" ở cuối, còn "USB-C Cable" không có; muốn tìm ở bất kỳ vị trí nào thì dùng `'%Phone%'`.

### Câu 3

Mẫu `LIKE` nào tìm tên khách hàng có chữ "Lee" ở **bất kỳ vị trí nào**?

- A. `'Lee'`
- B. `'Lee%'`
- C. `'%Lee%'`
- D. `'_Lee_'`

**Đáp án: C.** `%` ở hai bên cho phép "Lee" đứng ở đầu, giữa hay cuối. B chỉ khớp tên bắt đầu bằng "Lee"; D yêu cầu đúng một ký tự trước và sau.

### Câu 4

Khách hàng sống ở New York, Chicago, Boston và Austin; ai cũng có thành phố. Điều kiện `WHERE city NOT IN ('New York', 'Chicago')` giữ khách ở đâu?

- A. New York và Chicago
- B. Boston và Austin
- C. Chỉ Boston
- D. Không ai cả

**Đáp án: B.** `NOT IN` lấy những dòng **không** thuộc danh sách: mọi thành phố trừ New York và Chicago.

### Câu 5

Bạn muốn tìm sản phẩm có chữ "case" trong tên, không phân biệt hoa thường. Điều kiện nào chạy đúng trên mọi hệ?

- A. `product_name LIKE '%case%'`
- B. `LOWER(product_name) LIKE '%case%'`
- C. `LOWER(product_name) LIKE '%Case%'`
- D. `product_name ILIKE '%case%'`

**Đáp án: B.** A bỏ sót tên viết hoa như "Phone Case"; C đã đưa tên về chữ thường nhưng mẫu lại có chữ hoa nên không khớp; D không chạy trên MySQL, SQL Server.

## Thực hành

### Bài 1. Khách hàng ở ba thành phố

Liệt kê khách hàng ở New York, Chicago hoặc Austin: `full_name`, `city`, `phone`. Dùng `IN`.

Gợi ý: tên thành phố phải viết đúng hoa thường như trong dữ liệu: `'New York'`, `'Chicago'`, `'Austin'`.

**Lời giải**

```sql
SELECT full_name, city, phone
FROM customers
WHERE city IN ('New York', 'Chicago', 'Austin');
```

Cách viết bằng ba vế `OR` cũng cho cùng kết quả, nhưng `IN` gọn hơn và tránh được lỗi thứ tự ưu tiên khi điều kiện dài thêm.

### Bài 2. Đơn hàng quý 4 năm 2024

Liệt kê đơn hàng đặt trong quý 4 năm 2024 (từ 01/10/2024 đến hết 31/12/2024): `order_id`, `order_date`, `status`. Dùng `BETWEEN`.

Gợi ý: quý 4 gồm tháng 10, 11, 12; `BETWEEN` tính cả hai đầu mút và giá trị nhỏ đứng trước.

**Lời giải**

```sql
SELECT order_id, order_date, status
FROM orders
WHERE order_date BETWEEN DATE '2024-10-01' AND DATE '2024-12-31';
```

Có 3 đơn. Nếu đảo hai đầu mút (`BETWEEN DATE '2024-12-31' AND DATE '2024-10-01'`), kết quả sẽ rỗng.

### Bài 3. Ô tìm kiếm "phone"

Mô phỏng ô tìm kiếm: tìm mọi sản phẩm có chữ "phone" trong tên, **không phân biệt hoa thường**. Hiển thị `product_id`, `product_name`, `price`.

Gợi ý: chuyển tên sản phẩm về chữ thường bằng `LOWER`, và dùng mẫu có `%` ở hai bên.

**Lời giải**

```sql
SELECT product_id, product_name, price
FROM products
WHERE LOWER(product_name) LIKE '%phone%';
```

Có 2 sản phẩm. Nếu quên `LOWER`, bạn không thấy sản phẩm nào; nếu có `LOWER` nhưng mẫu viết `'%Phone%'`, bạn cũng không thấy sản phẩm nào.
