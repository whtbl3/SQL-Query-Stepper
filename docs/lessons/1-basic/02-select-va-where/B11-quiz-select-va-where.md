# Quiz: SELECT & WHERE

Bạn vừa đi qua bảy bài học đầu tiên về `SELECT` và `WHERE`: chọn cột, tính toán và đặt tên cột, lọc dòng bằng các phép so sánh, ghép điều kiện bằng `AND`, `OR`, `NOT`, dùng dấu ngoặc, các toán tử `IN`, `BETWEEN`, `LIKE`, và cuối cùng là `NULL`. Bài quiz này gom lại toàn bộ câu hỏi của chương để bạn ôn tập, rồi kết thúc bằng vài câu hỏi tổng hợp, mỗi câu cần đến kiến thức của nhiều bài cùng lúc.

## Ôn lại quiz của từng bài

### B04 · SELECT: lấy cột và dòng

#### Câu 1

Bảng `products` có 20 dòng. Kết quả của câu lệnh sau có kích thước thế nào?

```sql
SELECT product_name, price
FROM products;
```

- A. 2 cột, 20 dòng
- B. 2 cột, 2 dòng
- C. 6 cột, 20 dòng
- D. 20 cột, 2 dòng

**Đáp án: A.** `SELECT` chọn 2 cột; không có điều kiện lọc nên vẫn giữ đủ 20 dòng.

**Kết quả:**

| product_name | price |
|---|---|
| Áo thun nam basic | 150 |
| Áo sơ mi nữ | 320 |
| Áo khoác gió | 450 |

*… và 17 dòng nữa*

#### Câu 2

Câu lệnh sau trả về gì?

```sql
SELECT full_name job_title
FROM employees;
```

- A. Hai cột `full_name` và `job_title`
- B. Một cột tên `job_title`, chứa họ tên nhân viên
- C. Báo lỗi cú pháp
- D. Một cột tên `full_name`, chứa chức danh

**Đáp án: B.** Thiếu dấu phẩy nên `job_title` trở thành tên mới của cột `full_name`.

**Kết quả:**

| job_title |
|---|
| Nguyễn Minh Quân |
| Trần Thu Hà |
| Lê Hoàng Nam |

*… và 14 dòng nữa*

#### Câu 3

Vì sao trong truy vấn dùng lâu dài nên liệt kê cột cụ thể thay vì dùng `SELECT *`?

- A. Vì `SELECT *` đôi khi trả về thiếu dòng
- B. Vì liệt kê cột giúp câu lệnh rõ ràng, chỉ lấy dữ liệu cần thiết và không bị ảnh hưởng khi bảng thêm cột
- C. Vì `SELECT *` chỉ dùng được với bảng nhỏ
- D. Vì `SELECT *` không chạy trên một số hệ quản trị

**Đáp án: B.** `SELECT *` vẫn đúng và chạy ở mọi nơi, nhưng kém rõ ràng và dễ lấy thừa dữ liệu.

#### Câu 4

Hệ thống xử lý câu lệnh `SELECT full_name FROM employees;` theo thứ tự logic nào?

- A. `SELECT` trước, `FROM` sau
- B. `FROM` trước, `SELECT` sau
- C. Hai phần được xử lý cùng lúc
- D. Tùy độ dài câu lệnh

**Đáp án: B.** Hệ thống cần biết nguồn dữ liệu (`FROM`) trước, rồi mới chọn cột (`SELECT`).

#### Câu 5

Câu lệnh sau cho kết quả gì?

```sql
SELECT fullname
FROM employees;
```

- A. Cột họ tên của nhân viên
- B. Một bảng rỗng
- C. Thông báo lỗi vì không có cột `fullname`
- D. Tất cả các cột

**Đáp án: C.** Cột thật tên là `full_name`. Hệ thống không tự đoán tên cột mà báo lỗi và gợi ý tên gần đúng.

**Lỗi**

```text
Binder Error: Referenced column "fullname" not found in FROM clause!
Candidate bindings: "full_name", "phone", "salary"
```

### B05 · Biểu thức và alias trong SELECT

#### Câu 1

Cột thứ hai trong kết quả của câu lệnh sau có tên là gì?

```sql
SELECT product_name, price * 2 AS gia_gap_doi
FROM products;
```

- A. `price`
- B. `price * 2`
- C. `gia_gap_doi`
- D. `product_name`

**Đáp án: C.** Alias `gia_gap_doi` thay thế cho tên tự động của biểu thức.

**Kết quả:**

| product_name | gia_gap_doi |
|---|---|
| Áo thun nam basic | 300 |
| Áo sơ mi nữ | 640 |
| Áo khoác gió | 900 |

*… và 17 dòng nữa*

#### Câu 2

Sản phẩm "Áo len cổ lọ" có `price` là `NULL` và `stock` là 50. Câu lệnh sau trả về gì?

```sql
SELECT NULL * 50 AS gia_tri_ton;
```

- A. `0`
- B. `50`
- C. `NULL`
- D. Báo lỗi

**Đáp án: C.** Phép tính có một vế là `NULL` thì kết quả là `NULL`. Hệ thống không tự thay `NULL` bằng 0.

**Kết quả:**

| gia_tri_ton |
|---|
| NULL |

#### Câu 3

Alias nào hợp lệ theo chuẩn SQL?

- A. `AS gia tri`
- B. `AS "Giá trị"`
- C. `AS gia_tri`
- D. Cả B và C

**Đáp án: D.** Tên không dấu nối bằng gạch dưới và tên đặt trong nháy kép đều hợp lệ. A báo lỗi vì có khoảng trắng mà không có nháy kép.

#### Câu 4

Giám đốc có lương tháng 60000 (nghìn đồng). Trong kết quả dưới đây, `luong_nam` của giám đốc bằng bao nhiêu?

```sql
SELECT full_name, salary * 12 AS luong_nam
FROM employees;
```

- A. 60000
- B. 72000
- C. 720000
- D. 5000

**Đáp án: C.** 60000 × 12 = 720000 nghìn đồng, tức 720 triệu đồng một năm.

**Kết quả:**

| full_name | luong_nam |
|---|---|
| Nguyễn Minh Quân | 720000 |
| Trần Thu Hà | 420000 |
| Lê Hoàng Nam | 456000 |

*… và 14 dòng nữa*

#### Câu 5

Vì sao alias dùng được trong `ORDER BY` nhưng không nên dùng trong `WHERE`?

- A. Vì `WHERE` không chấp nhận chữ thường
- B. Vì theo thứ tự xử lý, `WHERE` diễn ra trước `SELECT`, còn `ORDER BY` diễn ra sau
- C. Vì `ORDER BY` không phân biệt hoa thường
- D. Vì alias chỉ dùng được với số

**Đáp án: B.** Alias được tạo ở bước `SELECT`; lúc `WHERE` chạy, alias chưa tồn tại.

### B06 · WHERE: lọc dữ liệu

#### Câu 1

Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT full_name
FROM employees
WHERE salary > 20000;
```

- A. 7
- B. 8
- C. 9
- D. 17

**Đáp án: B.** Có 8 nhân viên lương trên 20000. Nhân viên lương đúng 20000 không thỏa điều kiện `> 20000`.

**Kết quả:**

| full_name |
|---|
| Nguyễn Minh Quân |
| Trần Thu Hà |
| Lê Hoàng Nam |
| Phạm Ngọc Lan |
| Võ Đức Thịnh |
| Hoàng Anh Tuấn |
| Đỗ Quang Huy |
| Lý Thanh Tâm |

#### Câu 2

Câu lệnh sau trả về gì?

```sql
SELECT full_name
FROM customers
WHERE city = 'hà nội';
```

- A. 5 khách hàng ở Hà Nội
- B. 0 dòng
- C. Thông báo lỗi
- D. Tất cả 15 khách hàng

**Đáp án: B.** Dữ liệu ghi `Hà Nội` với chữ H viết hoa, nên không dòng nào khớp `hà nội`. Đây không phải lỗi cú pháp nên hệ thống không báo lỗi.

**Kết quả:**

*(Không có dòng nào)*

| full_name |
|---|

#### Câu 3

Vì sao có thể viết `WHERE salary > 20000` trong khi `SELECT` không có cột `salary`?

- A. Vì hệ thống tự thêm `salary` vào kết quả
- B. Vì `WHERE` được xử lý trước `SELECT`, trên bảng có đầy đủ các cột
- C. Vì `salary` là khóa chính
- D. Không thể; câu lệnh sẽ báo lỗi

**Đáp án: B.** `WHERE` chạy trên dữ liệu lấy từ `FROM`, nơi có mọi cột. Sau đó `SELECT` mới chọn cột để hiển thị.

#### Câu 4

Theo chuẩn SQL, toán tử nào mang nghĩa "khác"?

- A. `<>`
- B. `=!`
- C. `><`
- D. `NOT=`

**Đáp án: A.** `<>` là toán tử chuẩn; `!=` cũng được hầu hết các hệ hỗ trợ.

#### Câu 5

Bạn muốn lấy các đơn đặt **từ ngày 01/11/2025 trở đi**. Điều kiện nào đúng?

- A. `order_date > DATE '2025-11-01'`
- B. `order_date >= DATE '2025-11-01'`
- C. `order_date >= 2025-11-01`
- D. `order_date = '2025-11'`

**Đáp án: B.** "Từ ngày … trở đi" bao gồm cả ngày đó, nên dùng `>=`. C thiếu nháy nên `2025-11-01` bị hiểu là phép trừ số; D so sánh với một chuỗi không phải ngày.

### B07 · AND, OR, NOT

#### Câu 1

Phòng Kỹ thuật (`department_id = 3`) có 4 nhân viên với lương 38000, 28000, 28000 và 20000. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT full_name
FROM employees
WHERE department_id = 3 AND salary > 25000;
```

- A. 1
- B. 2
- C. 3
- D. 4

**Đáp án: C.** Ba người lương 38000, 28000, 28000 thỏa cả hai điều kiện; người lương 20000 bị loại.

**Kết quả:**

| full_name |
|---|
| Lê Hoàng Nam |
| Đỗ Quang Huy |
| Lý Thanh Tâm |

#### Câu 2

Có 2 sản phẩm giá dưới 100 (cùng giá 90, tồn kho 200 và 300) và 2 sản phẩm tồn kho trên 200 (tồn kho 300 và 500). Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT product_name, price, stock
FROM products
WHERE price < 100 OR stock > 200;
```

- A. 2
- B. 3
- C. 4
- D. 5

**Đáp án: B.** Sản phẩm giá 90 với tồn kho 300 thỏa **cả hai** điều kiện, nhưng chỉ xuất hiện **một lần**: 2 + 2 − 1 = 3.

**Kết quả:**

| product_name | price | stock |
|---|---|---|
| Hộp đựng tai nghe | 90 | 200 |
| Cáp sạc USB-C | 90 | 300 |
| Ốp lưng điện thoại | 120 | 500 |

#### Câu 3

Điều kiện nào tương đương với `NOT payment_method = 'cod'`?

- A. `payment_method = NOT 'cod'`
- B. `payment_method <> 'cod'`
- C. `payment_method = 'card'`
- D. `NOT payment_method`

**Đáp án: B.** `NOT` đảo kết quả của phép so sánh. C chỉ đúng nếu cửa hàng có hai phương thức thanh toán, nhưng thực tế có ba: `cod`, `card`, `bank`.

#### Câu 4

Câu lệnh sau cho kết quả gì?

```sql
SELECT full_name
FROM customers
WHERE city = 'Hà Nội' OR 'Đà Nẵng';
```

- A. 7 khách ở Hà Nội và Đà Nẵng
- B. 5 khách ở Hà Nội
- C. 0 dòng
- D. Thông báo lỗi

**Đáp án: D.** Vế sau của `OR` phải là một điều kiện. `'Đà Nẵng'` chỉ là một chuỗi, không thể chuyển thành đúng/sai.

**Lỗi**

```text
Conversion Error: Could not convert string 'Đà Nẵng' to BOOL
```

#### Câu 5

Yêu cầu "liệt kê đơn hàng thanh toán bằng thẻ hoặc chuyển khoản" nên viết thế nào?

- A. `WHERE payment_method = 'card' AND payment_method = 'bank'`
- B. `WHERE payment_method = 'card' OR payment_method = 'bank'`
- C. `WHERE payment_method = 'card' OR 'bank'`
- D. `WHERE NOT payment_method = 'card'`

**Đáp án: B.** Một đơn chỉ có một phương thức thanh toán, nên A luôn rỗng; C báo lỗi; D lấy cả đơn chuyển khoản lẫn đơn trả khi nhận hàng.

### B08 · Thứ tự ưu tiên và dấu ngoặc

#### Câu 1

Điều kiện `a OR b AND c` được hiểu là gì?

- A. `(a OR b) AND c`
- B. `a OR (b AND c)`
- C. `(a AND c) OR (b AND c)`
- D. Báo lỗi vì thiếu ngoặc

**Đáp án: B.** `AND` được tính trước `OR`.

#### Câu 2

Danh mục 4 có 4 sản phẩm (giá 150, 320, 450 và `NULL`); danh mục 5 có 2 sản phẩm (giá 420 và 180). Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT product_name
FROM products
WHERE category_id = 4 OR category_id = 5 AND price < 300;
```

- A. 2
- B. 3
- C. 5
- D. 6

**Đáp án: C.** Câu lệnh được hiểu là `category_id = 4 OR (category_id = 5 AND price < 300)`: cả 4 sản phẩm danh mục 4, cộng 1 sản phẩm danh mục 5 có giá 180.

**Kết quả:**

| product_name |
|---|
| Áo thun nam basic |
| Áo sơ mi nữ |
| Áo khoác gió |
| Quần short thể thao |
| Áo len cổ lọ |

#### Câu 3

Vẫn dữ liệu như Câu 2, nhưng có thêm dấu ngoặc. Câu lệnh trả về bao nhiêu dòng?

```sql
SELECT product_name
FROM products
WHERE (category_id = 4 OR category_id = 5) AND price < 300;
```

- A. 2
- B. 3
- C. 5
- D. 6

**Đáp án: A.** Chỉ hai sản phẩm giá 150 và 180 vừa thuộc danh mục 4 hoặc 5, vừa có giá dưới 300.

**Kết quả:**

| product_name |
|---|
| Áo thun nam basic |
| Quần short thể thao |

#### Câu 4

Điều kiện nào tương đương với `NOT (status = 'delivered' OR status = 'cancelled')`?

- A. `status <> 'delivered' OR status <> 'cancelled'`
- B. `status <> 'delivered' AND status <> 'cancelled'`
- C. `NOT status = 'delivered' OR status = 'cancelled'`
- D. `status = 'shipping'`

**Đáp án: B.** "Không phải (A hoặc B)" là "không phải A và không phải B". A luôn đúng với mọi đơn; C thiếu ngoặc nên `NOT` chỉ áp dụng cho vế đầu; D bỏ sót trạng thái `pending`.

#### Câu 5

Bạn cần nhân viên phòng 2 **hoặc** phòng 4, có lương trên 16000. Cách viết nào đúng?

- A. `WHERE department_id = 2 OR department_id = 4 AND salary > 16000`
- B. `WHERE (department_id = 2 OR department_id = 4) AND salary > 16000`
- C. `WHERE department_id = 2 AND department_id = 4 AND salary > 16000`
- D. `WHERE (department_id = 2 OR department_id = 4 AND salary > 16000)`

**Đáp án: B.** Ngoặc phải bao quanh phần "hoặc". A và D cùng được hiểu là "phòng 2, hoặc (phòng 4 và lương trên 16000)"; C luôn rỗng.

### B09 · IN, BETWEEN, LIKE, IS NULL

#### Câu 1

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

#### Câu 2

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

#### Câu 3

Mẫu `LIKE` nào tìm tên khách hàng có chữ "Văn" ở **bất kỳ vị trí nào**?

- A. `'Văn'`
- B. `'Văn%'`
- C. `'%Văn%'`
- D. `'_Văn_'`

**Đáp án: C.** `%` ở hai bên cho phép "Văn" đứng ở đầu, giữa hay cuối. B chỉ khớp tên bắt đầu bằng "Văn"; D yêu cầu đúng một ký tự trước và sau.

#### Câu 4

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

#### Câu 5

Bạn muốn tìm sản phẩm có chữ "sạc" trong tên, không phân biệt hoa thường. Điều kiện nào chạy đúng trên mọi hệ?

- A. `product_name LIKE '%sạc%'`
- B. `LOWER(product_name) LIKE '%sạc%'`
- C. `LOWER(product_name) LIKE '%Sạc%'`
- D. `product_name ILIKE '%sạc%'`

**Đáp án: B.** A bỏ sót tên viết hoa chữ đầu như "Sạc nhanh 20W"; C đã đưa tên về chữ thường nhưng mẫu lại có chữ hoa nên không khớp; D không chạy trên MySQL, SQL Server.

### B10 · NULL và logic ba giá trị: vì sao `= NULL` không đúng

#### Câu 1

Câu lệnh sau trả về gì?

```sql
SELECT NULL = NULL AS kq;
```

- A. `true`
- B. `false`
- C. `NULL`
- D. Báo lỗi

**Đáp án: C.** Hai giá trị không biết có bằng nhau không? Không biết. So sánh với `NULL` luôn cho `NULL`.

**Kết quả:**

| kq |
|---|
| NULL |

#### Câu 2

Có 4 nhân viên chưa có số điện thoại. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT full_name
FROM employees
WHERE phone = NULL;
```

- A. 0
- B. 4
- C. 13
- D. Báo lỗi

**Đáp án: A.** `phone = NULL` cho kết quả `NULL` với mọi dòng, và `WHERE` chỉ giữ dòng `TRUE`. Muốn tìm 4 nhân viên đó, phải viết `phone IS NULL`.

**Kết quả:**

*(Không có dòng nào)*

| full_name |
|---|

#### Câu 3

Bảng `products` có 20 sản phẩm: 1 sản phẩm giá 150 và 1 sản phẩm chưa có giá. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT product_name
FROM products
WHERE price <> 150;
```

- A. 20
- B. 19
- C. 18
- D. 1

**Đáp án: C.** Sản phẩm giá 150 bị loại vì điều kiện sai; sản phẩm chưa có giá bị loại vì điều kiện là "không biết".

**Kết quả:**

| product_name |
|---|
| Áo sơ mi nữ |
| Áo khoác gió |
| Quần jean nam |

*… và 15 dòng nữa*

#### Câu 4

Biểu thức nào cho kết quả `TRUE`?

- A. `NULL = NULL`
- B. `TRUE AND NULL`
- C. `TRUE OR NULL`
- D. `NOT NULL`

**Đáp án: C.** Một vế của `OR` đã đúng thì cả biểu thức chắc chắn đúng, bất kể vế kia. Ba biểu thức còn lại đều cho `NULL`.

#### Câu 5

Phát biểu nào đúng về `NULL`?

- A. `NULL` bằng số 0
- B. `NULL` bằng chuỗi rỗng `''`
- C. `NULL` nghĩa là không có giá trị, khác với cả 0 và chuỗi rỗng
- D. `NULL` chỉ xuất hiện ở cột kiểu chuỗi

**Đáp án: C.** `NULL` có thể xuất hiện ở cột thuộc mọi kiểu dữ liệu, và luôn mang nghĩa "không biết".

## Câu hỏi tổng hợp

### Câu 1

Phòng 3 có các mức lương 38000, 28000, 28000, 20000; phòng 4 có 32000, 18000, 17000. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT full_name, salary * 12 AS luong_nam
FROM employees
WHERE department_id IN (3, 4) AND salary * 12 >= 300000;
```

- A. 2
- B. 3
- C. 4
- D. 7

**Đáp án: C.** Lương năm từ 300000 trở lên tương đương lương tháng từ 25000 trở lên: 38000, 28000, 28000 (phòng 3) và 32000 (phòng 4). Điều kiện được viết lại bằng biểu thức `salary * 12` vì alias `luong_nam` chưa tồn tại ở bước `WHERE`.

**Kết quả:**

| full_name | luong_nam |
|---|---|
| Lê Hoàng Nam | 456000 |
| Phạm Ngọc Lan | 384000 |
| Đỗ Quang Huy | 336000 |
| Lý Thanh Tâm | 336000 |

### Câu 2

Bạn muốn tìm các **phụ kiện điện tử** (`category_id = 7`) đang **hết hàng hoặc có giá trên 1000**. Câu lệnh nào đúng ý?

- A. `WHERE category_id = 7 AND stock = 0 OR price > 1000`
- B. `WHERE category_id = 7 AND (stock = 0 OR price > 1000)`
- C. `WHERE (category_id = 7 AND stock = 0) OR price > 1000`
- D. `WHERE category_id = 7 OR stock = 0 AND price > 1000`

**Đáp án: B.** Phần "hết hàng hoặc giá trên 1000" phải được tính trước rồi mới ghép với điều kiện danh mục. A và C thực chất giống nhau (`AND` được tính trước `OR`) và lấy cả điện thoại giá trên 1000; D lấy mọi phụ kiện.

```sql
SELECT product_name, category_id, price, stock
FROM products
WHERE category_id = 7 AND (stock = 0 OR price > 1000);
```

**Kết quả:**

| product_name | category_id | price | stock |
|---|---|---|---|
| Tai nghe chụp tai Studio | 7 | 1290 | 12 |
| Đồng hồ thông minh Fit | 7 | 2490 | 18 |

### Câu 3

Bảng `employees` có 17 nhân viên; 4 người chưa có số điện thoại, 13 người còn lại có số bắt đầu bằng `0903`. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT full_name, phone
FROM employees
WHERE phone LIKE '0903%';
```

- A. 17
- B. 13
- C. 4
- D. 0

**Đáp án: B.** Với 4 nhân viên có `phone` là `NULL`, phép `LIKE` cho kết quả "không biết", nên họ bị loại.

**Kết quả:**

| full_name | phone |
|---|---|
| Nguyễn Minh Quân | 0903000001 |
| Trần Thu Hà | 0903000002 |
| Lê Hoàng Nam | 0903000003 |

*… và 10 dòng nữa*

### Câu 4

Lương của 17 nhân viên là: 60000, 35000, 38000, 32000, 25000, 15000, 15000, 22000, 13000, 28000, 28000, 20000, 18000, 17000, 11000, 11000, 6000. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT full_name, salary
FROM employees
WHERE salary NOT BETWEEN 15000 AND 30000;
```

- A. 6
- B. 8
- C. 9
- D. 11

**Đáp án: B.** `BETWEEN` tính cả hai đầu, nên hai người lương đúng 15000 nằm **trong** khoảng và bị `NOT` loại. Ngoài khoảng là 60000, 35000, 38000, 32000 (trên 30000) và 13000, 11000, 11000, 6000 (dưới 15000).

**Kết quả:**

| full_name | salary |
|---|---|
| Nguyễn Minh Quân | 60000 |
| Trần Thu Hà | 35000 |
| Lê Hoàng Nam | 38000 |
| Phạm Ngọc Lan | 32000 |
| Ngô Thị Hương | 13000 |
| Huỳnh Văn Phúc | 11000 |
| Châu Ngọc Ánh | 11000 |
| Tạ Minh Khoa | 6000 |

### Câu 5

Phát biểu nào **đúng** về thứ tự xử lý `FROM` → `WHERE` → `SELECT`?

- A. `WHERE` chỉ lọc được theo các cột có trong `SELECT`
- B. Theo chuẩn SQL, alias đặt trong `SELECT` dùng được ngay trong `WHERE`
- C. `WHERE` lọc dòng trên dữ liệu từ `FROM`, sau đó `SELECT` mới chọn cột và tính biểu thức
- D. `SELECT` chạy đầu tiên để biết cần lấy cột nào

**Đáp án: C.** Vì `WHERE` chạy trước, nó thấy được mọi cột của bảng (A sai) nhưng chưa thấy alias của `SELECT` (B sai).
