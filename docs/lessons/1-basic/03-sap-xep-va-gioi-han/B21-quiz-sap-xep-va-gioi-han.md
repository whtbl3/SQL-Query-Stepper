# Quiz: Sắp xếp & giới hạn

Chương này đã trang bị cho bạn mọi công cụ để định hình kết quả: sắp xếp theo một hay nhiều cột, quyết định vị trí của `NULL`, lấy "Top N", phân trang ổn định, và loại bỏ dòng trùng lặp. Bài quiz này gom lại câu hỏi của các bài B16 đến B20, rồi kết thúc bằng những câu hỏi tổng hợp kết hợp nhiều kiến thức cùng lúc.

## Ôn lại quiz của từng bài

### B16 · ORDER BY

#### Câu 1

Nếu không ghi `ASC` hay `DESC`, câu `ORDER BY price` sắp xếp thế nào?

- A. Giảm dần
- B. Tăng dần
- C. Theo thứ tự lưu trong bảng
- D. Ngẫu nhiên

**Đáp án: B.** `ASC` (tăng dần) là mặc định.

#### Câu 2

Danh mục 6 có hai sản phẩm: "Điện thoại Nova 5" (5990) và "Điện thoại Nova 5 Pro" (8990). Dòng đầu tiên của kết quả là gì?

```sql
SELECT product_name, price
FROM products
WHERE category_id = 6
ORDER BY price;
```

- A. Điện thoại Nova 5
- B. Điện thoại Nova 5 Pro
- C. Không xác định được
- D. Báo lỗi vì `price` đứng sau `product_name`

**Đáp án: A.** Sắp tăng dần theo giá, sản phẩm rẻ hơn đứng trước.

**Kết quả:**

| product_name | price |
|---|---|
| Điện thoại Nova 5 | 5990 |
| Điện thoại Nova 5 Pro | 8990 |

#### Câu 3

Thứ tự xử lý logic nào đúng?

- A. `SELECT` → `FROM` → `WHERE` → `ORDER BY`
- B. `FROM` → `SELECT` → `WHERE` → `ORDER BY`
- C. `FROM` → `WHERE` → `SELECT` → `ORDER BY`
- D. `ORDER BY` → `FROM` → `WHERE` → `SELECT`

**Đáp án: C.** Lấy nguồn dữ liệu, lọc dòng, tính các cột, rồi mới sắp xếp. Vì `ORDER BY` đứng sau `SELECT` nên nó dùng được alias.

#### Câu 4

Tên khách hàng số 3 được lưu là `'  Lê Văn Cường'`, có hai khoảng trắng ở đầu. Dòng đầu tiên của kết quả là gì?

```sql
SELECT full_name
FROM customers
ORDER BY full_name;
```

- A. Bùi Thị Hạnh
- B. Lê Văn Cường (có khoảng trắng ở đầu)
- C. Nguyễn Văn An
- D. Đỗ Văn Giang

**Đáp án: B.** Khoảng trắng có mã nhỏ hơn mọi chữ cái, nên chuỗi bắt đầu bằng khoảng trắng đứng đầu. "Đỗ Văn Giang" lại đứng cuối vì "Đ" có mã lớn hơn các chữ cái không dấu.

**Kết quả:**

| full_name |
|---|
| '··Lê·Văn·Cường' |
| 'Bùi·Thị·Hạnh' |
| 'Dương·Thị·Lan' |

*… và 12 dòng nữa*

*Dấu · biểu thị một khoảng trắng.*

#### Câu 5

Phát biểu nào đúng?

- A. Kết quả không có `ORDER BY` luôn theo thứ tự khóa chính
- B. Kết quả không có `ORDER BY` có thể theo thứ tự bất kỳ
- C. `ORDER BY` không dùng được alias
- D. `ORDER BY` phải đứng trước `WHERE`

**Đáp án: B.** Thứ tự chỉ được đảm bảo khi có `ORDER BY`. Alias dùng được trong `ORDER BY` (C sai), và `ORDER BY` đứng sau `WHERE` (D sai).

### B17 · Sắp xếp nhiều cột, theo biểu thức; vị trí của NULL

#### Câu 1

Trong `ORDER BY department_id, salary DESC`, cột nào được sắp **giảm dần**?

- A. Cả hai cột
- B. Chỉ `department_id`
- C. Chỉ `salary`
- D. Không cột nào, vì `DESC` phải đứng đầu

**Đáp án: C.** `DESC` chỉ áp dụng cho cột đứng ngay trước nó; `department_id` dùng mặc định `ASC`.

#### Câu 2

Phòng 2 có 5 nhân viên với lương 35000, 22000, 15000, 15000 và 13000. Trong kết quả dưới đây, nhân viên phòng 2 nào đứng **đầu tiên** trong nhóm phòng 2?

```sql
SELECT full_name, department_id, salary
FROM employees
ORDER BY department_id, salary DESC;
```

- A. Người lương 13000
- B. Người lương 35000 (Trần Thu Hà)
- C. Người có tên đứng đầu bảng chữ cái
- D. Không xác định được

**Đáp án: B.** Trong cùng `department_id = 2`, khóa thứ hai `salary DESC` đưa người lương cao nhất lên trước.

**Kết quả:**

| full_name | department_id | salary |
|---|---|---|
| Nguyễn Minh Quân | 1 | 60000 |
| Trần Thu Hà | 2 | 35000 |
| Hoàng Anh Tuấn | 2 | 22000 |
| Đặng Thị Mai | 2 | 15000 |
| Bùi Văn Long | 2 | 15000 |
| Ngô Thị Hương | 2 | 13000 |
| Lê Hoàng Nam | 3 | 38000 |

*… và 10 dòng nữa*

#### Câu 3

Dòng đầu tiên của kết quả là sản phẩm nào?

```sql
SELECT product_name, price
FROM products
ORDER BY price NULLS FIRST;
```

- A. Sản phẩm rẻ nhất (giá 90)
- B. Sản phẩm đắt nhất
- C. "Áo len cổ lọ", sản phẩm chưa có giá
- D. Báo lỗi vì không thể sắp `NULL`

**Đáp án: C.** `NULLS FIRST` đưa các dòng có `price` là `NULL` lên đầu, trước cả sản phẩm rẻ nhất.

**Kết quả:**

| product_name | price |
|---|---|
| Áo len cổ lọ | NULL |
| Hộp đựng tai nghe | 90 |
| Cáp sạc USB-C | 90 |

*… và 17 dòng nữa*

#### Câu 4

Bạn muốn danh sách "giá giảm dần, sản phẩm chưa có giá ở cuối" cho kết quả **giống nhau trên PostgreSQL và môi trường học**. Viết thế nào?

- A. `ORDER BY price DESC`
- B. `ORDER BY price DESC NULLS LAST`
- C. `ORDER BY price NULLS LAST DESC`
- D. `ORDER BY NULLS LAST price DESC`

**Đáp án: B.** A cho kết quả khác nhau giữa hai hệ; C và D sai cú pháp, vì `NULLS LAST` phải đứng sau chiều sắp xếp.

#### Câu 5

Hai nhân viên cùng phòng, cùng lương. Với `ORDER BY department_id, salary DESC`, ai đứng trước?

- A. Người có mã nhân viên nhỏ hơn
- B. Người có tên đứng trước theo bảng chữ cái
- C. Không được đảm bảo; cần thêm một khóa sắp xếp nữa
- D. Người vào làm sớm hơn

**Đáp án: C.** Hai dòng bằng nhau ở mọi khóa sắp xếp có thể đứng theo thứ tự bất kỳ.

### B18 · LIMIT

#### Câu 1

Hai sản phẩm rẻ nhất cùng có giá 90: "Hộp đựng tai nghe" và "Cáp sạc USB-C". Kết quả gồm những sản phẩm nào?

```sql
SELECT product_name, price
FROM products
ORDER BY price
LIMIT 2;
```

- A. Chỉ "Hộp đựng tai nghe"
- B. "Hộp đựng tai nghe" và "Cáp sạc USB-C" (thứ tự giữa hai sản phẩm không được đảm bảo)
- C. "Áo len cổ lọ" và "Hộp đựng tai nghe"
- D. Hai sản phẩm bất kỳ

**Đáp án: B.** Hai sản phẩm giá 90 chiếm đúng hai chỗ. Trong môi trường học, sản phẩm chưa có giá nằm ở cuối khi sắp tăng dần nên C sai ở đây; nhưng trên MySQL, nơi `NULL` đứng đầu khi `ASC`, kết quả lại gồm "Áo len cổ lọ" và một trong hai sản phẩm giá 90.

**Kết quả:**

| product_name | price |
|---|---|
| Hộp đựng tai nghe | 90 |
| Cáp sạc USB-C | 90 |

#### Câu 2

Phát biểu nào đúng về câu lệnh `SELECT * FROM orders LIMIT 3;`?

- A. Trả về 3 đơn hàng mới nhất
- B. Trả về 3 đơn hàng có mã nhỏ nhất
- C. Trả về 3 dòng bất kỳ, không đảm bảo là dòng nào
- D. Báo lỗi vì thiếu `ORDER BY`

**Đáp án: C.** Không có `ORDER BY` thì không có thứ tự, nên "3 dòng đầu" là 3 dòng bất kỳ. Câu lệnh vẫn hợp lệ.

#### Câu 3

Trên một hệ đặt `NULL` lên đầu khi sắp `DESC` (như PostgreSQL), câu lệnh tìm sản phẩm đắt nhất trả về gì? Câu lệnh dưới đây dùng `NULLS FIRST` để mô phỏng hành vi đó trong môi trường học.

```sql
SELECT product_name, price
FROM products
ORDER BY price DESC NULLS FIRST
LIMIT 1;
```

- A. Điện thoại Nova 5 Pro (8990)
- B. Áo len cổ lọ (chưa có giá)
- C. Hộp đựng tai nghe (90)
- D. Không có dòng nào

**Đáp án: B.** `NULL` được đặt lên đầu nên chiếm luôn vị trí "đắt nhất". Đó là lý do nên thêm `WHERE price IS NOT NULL` hoặc `NULLS LAST` khi lấy top theo một cột có `NULL`.

**Kết quả:**

| product_name | price |
|---|---|
| Áo len cổ lọ | NULL |

#### Câu 4

Năm đơn mới nhất là đơn 38, 37, 36, 35 (đặt trong tháng 12/2025) và đơn 34 (đặt ngày 28/11/2025). Dòng **cuối cùng** của kết quả là đơn nào?

```sql
SELECT order_id, order_date
FROM orders
ORDER BY order_date DESC
LIMIT 5;
```

- A. 38
- B. 35
- C. 34
- D. 33

**Đáp án: C.** Sắp ngày giảm dần, 5 dòng đầu là các đơn 38, 37, 36, 35, 34.

**Kết quả:**

| order_id | order_date |
|---|---|
| 38 | 2025-12-28 |
| 37 | 2025-12-22 |
| 36 | 2025-12-18 |
| 35 | 2025-12-05 |
| 34 | 2025-11-28 |

#### Câu 5

Thứ tự xử lý nào đúng với một câu lệnh có `ORDER BY` và `LIMIT`?

- A. `LIMIT` trước, rồi `ORDER BY`
- B. `ORDER BY` trước, rồi `LIMIT`
- C. Hai mệnh đề được xử lý cùng lúc
- D. Tùy hệ quản trị

**Đáp án: B.** Kết quả được sắp xếp xong rồi mới bị cắt; nhờ vậy `ORDER BY` + `LIMIT` cho ra đúng "Top N".

### B19 · OFFSET và phân trang ổn định bằng ORDER BY

#### Câu 1

Mỗi trang có 10 dòng. Trang 3 cần `OFFSET` bao nhiêu?

- A. 3
- B. 10
- C. 20
- D. 30

**Đáp án: C.** (3 − 1) × 10 = 20: bỏ qua 20 dòng của trang 1 và trang 2.

#### Câu 2

Sắp theo giá tăng dần (khóa phụ `product_id`), 5 sản phẩm đầu tiên có mã là 9, 11, 17, 1, 5. Dòng **đầu tiên** của kết quả là sản phẩm nào?

```sql
SELECT product_id, price
FROM products
ORDER BY price NULLS LAST, product_id
LIMIT 3 OFFSET 2;
```

- A. 9
- B. 11
- C. 17
- D. 1

**Đáp án: C.** Bỏ qua 2 dòng đầu (9 và 11), rồi lấy 3 dòng tiếp theo: 17, 1, 5.

**Kết quả:**

| product_id | price |
|---|---|
| 17 | 120 |
| 1 | 150 |
| 5 | 180 |

#### Câu 3

Vì sao nên thêm `product_id` vào cuối `ORDER BY price, product_id` khi phân trang?

- A. Để câu lệnh chạy nhanh hơn
- B. Để mỗi dòng có một vị trí duy nhất, các trang không trùng lặp hay bỏ sót khi có giá bằng nhau
- C. Vì `OFFSET` bắt buộc phải có khóa chính
- D. Để sắp xếp giảm dần

**Đáp án: B.** Khi giá trùng nhau, thứ tự giữa các dòng đó không được đảm bảo giữa các lần chạy; một cột duy nhất phá thế "hòa".

#### Câu 4

Bảng `products` có 20 dòng. Câu lệnh sau cho kết quả gì?

```sql
SELECT product_id
FROM products
ORDER BY product_id
LIMIT 5 OFFSET 20;
```

- A. 5 dòng cuối cùng
- B. 0 dòng
- C. Thông báo lỗi vì vượt quá số dòng
- D. 1 dòng

**Đáp án: B.** Bỏ qua 20 dòng thì không còn dòng nào. Đây không phải lỗi.

**Kết quả:**

*(Không có dòng nào)*

| product_id |
|---|

#### Câu 5

Câu lệnh nào lấy đúng **trang 1** với 5 dòng mỗi trang?

- A. `LIMIT 5 OFFSET 1`
- B. `LIMIT 5 OFFSET 0`
- C. `LIMIT 1 OFFSET 5`
- D. `LIMIT 5 OFFSET 5`

**Đáp án: B.** Trang 1 không bỏ qua dòng nào. A bỏ mất dòng đầu tiên; D là trang 2.

### B20 · DISTINCT

#### Câu 1

Đơn hàng có 4 trạng thái: `delivered`, `shipping`, `pending`, `cancelled`. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT DISTINCT status
FROM orders;
```

- A. 1
- B. 4
- C. 38
- D. 34

**Đáp án: B.** Mỗi trạng thái xuất hiện một lần.

**Kết quả:**

| status |
|---|
| delivered |
| cancelled |
| shipping |
| pending |

#### Câu 2

Nhân viên thuộc 5 phòng ban (1 đến 5), và một thực tập sinh chưa có phòng ban. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT DISTINCT department_id
FROM employees;
```

- A. 5
- B. 6
- C. 7
- D. 17

**Đáp án: B.** 5 mã phòng ban, cộng một dòng `NULL`.

**Kết quả:**

| department_id |
|---|
| 1 |
| 2 |
| 3 |
| 4 |
| 5 |
| NULL |

#### Câu 3

Mỗi đơn hàng có một trạng thái (4 loại) và một phương thức thanh toán (3 loại). Câu lệnh sau trả về **tối đa** bao nhiêu dòng, và thực tế là bao nhiêu?

```sql
SELECT DISTINCT status, payment_method
FROM orders;
```

- A. Tối đa 7, thực tế 7
- B. Tối đa 12, thực tế 10
- C. Tối đa 12, thực tế 12
- D. Tối đa 38, thực tế 38

**Đáp án: B.** Có tối đa 4 × 3 = 12 tổ hợp, nhưng dữ liệu chỉ có 10 tổ hợp thực sự xuất hiện; ví dụ, chưa có đơn hủy nào thanh toán bằng chuyển khoản.

**Kết quả:**

| status | payment_method |
|---|---|
| delivered | cod |
| delivered | card |
| delivered | bank |
| cancelled | cod |
| cancelled | card |
| shipping | cod |
| shipping | card |
| pending | bank |
| pending | cod |
| pending | card |

#### Câu 4

Trong thứ tự xử lý logic, `DISTINCT` nằm ở đâu?

- A. Trước `WHERE`
- B. Sau `SELECT`, trước `ORDER BY`
- C. Sau `ORDER BY`, trước `LIMIT`
- D. Sau `LIMIT`

**Đáp án: B.** `DISTINCT` cần các cột đã được tính ở `SELECT`; sau đó kết quả mới được sắp xếp và giới hạn.

#### Câu 5

Câu `SELECT DISTINCT city, full_name FROM customers;` trả về bao nhiêu dòng?

- A. 6, vì có 6 thành phố
- B. 15, vì mỗi tổ hợp (thành phố, tên) đều khác nhau
- C. 1
- D. Báo lỗi vì `DISTINCT` chỉ dùng với một cột

**Đáp án: B.** `DISTINCT` loại trùng trên toàn bộ dòng; mỗi khách có tên khác nhau nên không có dòng nào trùng.

## Câu hỏi tổng hợp

### Câu 1

Khách hàng ở 6 thành phố: Cần Thơ, Hà Nội, Hải Phòng, Nha Trang, TP. Hồ Chí Minh, Đà Nẵng. Môi trường học sắp chuỗi theo mã ký tự. Kết quả của câu lệnh sau gồm những thành phố nào?

```sql
SELECT DISTINCT city
FROM customers
ORDER BY city
LIMIT 2;
```

- A. Cần Thơ, Đà Nẵng
- B. Cần Thơ, Hà Nội
- C. Hà Nội, Hà Nội
- D. Hai thành phố bất kỳ

**Đáp án: B.** `DISTINCT` chạy trước `ORDER BY` và `LIMIT`, nên không có thành phố nào lặp lại. Theo mã ký tự, "Đ" đứng sau mọi chữ cái không dấu, nên "Đà Nẵng" xếp cuối chứ không phải thứ hai.

**Kết quả:**

| city |
|---|
| Cần Thơ |
| Hà Nội |

### Câu 2

Thứ tự xử lý logic đầy đủ của một câu `SELECT` trong chương này là gì?

- A. `SELECT` → `FROM` → `WHERE` → `DISTINCT` → `ORDER BY` → `LIMIT`
- B. `FROM` → `WHERE` → `SELECT` → `DISTINCT` → `ORDER BY` → `LIMIT`/`OFFSET`
- C. `FROM` → `WHERE` → `ORDER BY` → `SELECT` → `LIMIT` → `DISTINCT`
- D. `FROM` → `SELECT` → `WHERE` → `ORDER BY` → `DISTINCT` → `LIMIT`

**Đáp án: B.** Lọc dòng, tính cột, loại trùng, sắp xếp, rồi mới cắt. Nếu `LIMIT` chạy trước `DISTINCT`, bạn có thể nhận được ít dòng hơn mong muốn.

### Câu 3

Ba sản phẩm đắt nhất là Nova 5 Pro (8990), Nova 5 (5990) và Đồng hồ thông minh Fit (2490). Câu lệnh sau trả về sản phẩm nào?

```sql
SELECT product_name, price
FROM products
ORDER BY price DESC NULLS LAST
LIMIT 1 OFFSET 2;
```

- A. Điện thoại Nova 5 Pro
- B. Điện thoại Nova 5
- C. Đồng hồ thông minh Fit
- D. Áo len cổ lọ

**Đáp án: C.** Bỏ qua 2 dòng đầu rồi lấy 1 dòng: đó là sản phẩm đắt thứ ba. `NULLS LAST` đảm bảo sản phẩm chưa có giá không chen vào đầu danh sách trên bất kỳ hệ nào.

**Kết quả:**

| product_name | price |
|---|---|
| Đồng hồ thông minh Fit | 2490 |

### Câu 4

Website phân trang sản phẩm bằng hai câu lệnh sau, cho trang 2 và trang 3. Hai sản phẩm giá 320 nằm ở vị trí 8 và 9 khi sắp theo giá. Rủi ro là gì?

```sql
SELECT product_id, price FROM products ORDER BY price LIMIT 4 OFFSET 4;
SELECT product_id, price FROM products ORDER BY price LIMIT 4 OFFSET 8;
```

- A. Không có rủi ro, vì đã có `ORDER BY price`
- B. Một sản phẩm giá 320 có thể xuất hiện ở cả hai trang, sản phẩm còn lại bị mất
- C. Câu lệnh thứ hai báo lỗi vì `OFFSET` lớn hơn `LIMIT`
- D. Trang 3 luôn rỗng

**Đáp án: B.** Hai sản phẩm bằng nhau ở khóa sắp xếp duy nhất, nên thứ tự giữa chúng có thể khác nhau giữa hai lần chạy. Cách sửa là `ORDER BY price, product_id`.

### Câu 5

Câu lệnh sau trả về gì?

```sql
SELECT DISTINCT department_id
FROM employees
ORDER BY department_id DESC NULLS FIRST
LIMIT 2;
```

- A. 5 và 4
- B. `NULL` và 5
- C. 6 và 5
- D. `NULL` và `NULL`

**Đáp án: B.** `DISTINCT` giữ một dòng `NULL`, và `NULLS FIRST` đưa nó lên đầu; sau đó là mã phòng lớn nhất đang có nhân viên (5). Phòng 6 chưa có nhân viên nên không có trong bảng `employees`.

**Kết quả:**

| department_id |
|---|
| NULL |
| 5 |
