# Quiz: Hàm tổng hợp

Chương này chuyển bạn từ việc tính toán trên từng dòng sang tính toán trên cả một tập dòng: đếm bằng `COUNT`, cộng bằng `SUM`, lấy trung bình bằng `AVG`, tìm giá trị nhỏ nhất và lớn nhất bằng `MIN`, `MAX`, và hiểu cách `NULL` ảnh hưởng tới tất cả những con số đó. Bài quiz gom lại câu hỏi của các bài B32 đến B36, rồi kết thúc bằng các câu hỏi tổng hợp.

## Ôn lại quiz của từng bài

### B32 · COUNT

#### Câu 1

Có 2 khách ở Nha Trang. Kết quả của câu lệnh sau có bao nhiêu **dòng**, và giá trị là gì?

```sql
SELECT COUNT(*) AS so_khach
FROM customers
WHERE city = 'Nha Trang';
```

- A. 2 dòng, mỗi dòng một khách
- B. 1 dòng, giá trị 2
- C. 1 dòng, giá trị 15
- D. 2 dòng, mỗi dòng giá trị 1

**Đáp án: B.** Hàm tổng hợp gom các dòng đã lọc thành một dòng duy nhất.

**Kết quả:**

| so_khach |
|---|
| 2 |

#### Câu 2

Không có đơn hàng nào có trạng thái `returned`. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(*) AS so_don
FROM orders
WHERE status = 'returned';
```

- A. `NULL`
- B. 0
- C. Không có dòng nào
- D. Báo lỗi

**Đáp án: B.** `COUNT(*)` luôn trả về đúng một dòng; không có gì để đếm thì kết quả là 0.

**Kết quả:**

| so_don |
|---|
| 0 |

#### Câu 3

Câu lệnh sau cho kết quả gì?

```sql
SELECT status, COUNT(*) AS so_don
FROM orders;
```

- A. 4 dòng, mỗi trạng thái một dòng
- B. 1 dòng với một trạng thái bất kỳ và số 38
- C. Thông báo lỗi
- D. 38 dòng

**Đáp án: C.** Cột `status` không nằm trong hàm tổng hợp và câu lệnh chưa có `GROUP BY`, nên hệ thống không biết hiển thị trạng thái nào cạnh con số 38.

**Lỗi**

```text
Binder Error: column "status" must appear in the GROUP BY clause or must be part of an aggregate function.
Either add it to the GROUP BY list, or use ANY_VALUE("status") if the exact value of "status" is not important.
```

#### Câu 4

Bạn muốn biết cửa hàng có bao nhiêu **đơn hàng**. Câu lệnh nào đúng?

- A. `SELECT COUNT(*) FROM order_items;`
- B. `SELECT COUNT(*) FROM orders;`
- C. `SELECT COUNT(*) FROM customers;`
- D. `SELECT COUNT(order_id) FROM products;`

**Đáp án: B.** Mỗi đơn là một dòng của `orders`. Bảng `order_items` có nhiều dòng cho một đơn, nên A cho 65 thay vì 38.

#### Câu 5

Hàm tổng hợp khác hàm thường (như `UPPER`, `ROUND`) ở điểm nào?

- A. Hàm tổng hợp chỉ dùng được với số
- B. Hàm tổng hợp tính trên nhiều dòng và trả về một giá trị, còn hàm thường tính trên từng dòng
- C. Hàm tổng hợp phải đặt trong `WHERE`
- D. Không có khác biệt

**Đáp án: B.** Đó là lý do hàm tổng hợp không đứng chung được với cột thường khi chưa có `GROUP BY`.

### B33 · COUNT(*), COUNT(cột), COUNT(DISTINCT cột)

#### Câu 1

Bảng `employees` có 17 nhân viên, trong đó 4 người chưa có số điện thoại. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(phone) AS ket_qua
FROM employees;
```

- A. 4
- B. 13
- C. 17
- D. 21

**Đáp án: B.** `COUNT(cột)` chỉ đếm các dòng mà cột có giá trị: 17 − 4 = 13.

**Kết quả:**

| ket_qua |
|---|
| 13 |

#### Câu 2

Nhân viên thuộc các phòng 1 đến 5, và một thực tập sinh chưa có phòng ban. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(DISTINCT department_id) AS ket_qua
FROM employees;
```

- A. 5
- B. 6
- C. 16
- D. 17

**Đáp án: A.** `COUNT(DISTINCT ...)` đếm số giá trị khác nhau và **không** tính `NULL`.

**Kết quả:**

| ket_qua |
|---|
| 5 |

#### Câu 3

Câu hỏi "Có bao nhiêu khách hàng đã từng đặt hàng?" nên được viết thế nào?

- A. `SELECT COUNT(*) FROM orders;`
- B. `SELECT COUNT(customer_id) FROM orders;`
- C. `SELECT COUNT(DISTINCT customer_id) FROM orders;`
- D. `SELECT COUNT(*) FROM customers;`

**Đáp án: C.** A và B đếm số đơn (38). D đếm mọi khách hàng (15), kể cả người chưa mua. Chỉ C đếm số khách **khác nhau** có mặt trong bảng đơn hàng (11).

#### Câu 4

Có 9 đơn đặt online (`employee_id` là `NULL`) trên tổng số 38 đơn. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(employee_id) AS ket_qua
FROM orders;
```

- A. 9
- B. 29
- C. 38
- D. 4

**Đáp án: B.** `COUNT(employee_id)` bỏ qua 9 dòng `NULL`: 38 − 9 = 29. Số 4 là kết quả của `COUNT(DISTINCT employee_id)`, tức là số nhân viên khác nhau phụ trách đơn hàng.

**Kết quả:**

| ket_qua |
|---|
| 29 |

#### Câu 5

Bạn muốn đếm số **khách hàng có email**. Cách nào đúng?

- A. `SELECT COUNT(*) FROM customers;`
- B. `SELECT COUNT(email) FROM customers;`
- C. `SELECT COUNT(DISTINCT customer_id) FROM customers;`
- D. `SELECT COUNT(*) FROM customers WHERE email = NULL;`

**Đáp án: B.** `COUNT(email)` bỏ qua những khách có email `NULL`. A và C đếm mọi khách; D luôn cho 0 vì so sánh `= NULL` không bao giờ đúng.

### B34 · SUM, AVG

#### Câu 1

Bảng `products` có 20 sản phẩm, cột `stock` không có `NULL`. Phát biểu nào đúng về kết quả của câu lệnh sau?

```sql
SELECT SUM(stock) AS tong_ton_kho
FROM products;
```

- A. Trả về 20 dòng, mỗi dòng là tồn kho của một sản phẩm
- B. Trả về 1 dòng, là tổng số chiếc hàng đang tồn của mọi sản phẩm
- C. Trả về 1 dòng, là số sản phẩm còn hàng
- D. Báo lỗi vì thiếu `GROUP BY`

**Đáp án: B.** `SUM` cộng giá trị `stock` của 20 dòng thành một con số: 1752 chiếc.

**Kết quả:**

| tong_ton_kho |
|---|
| 1752 |

#### Câu 2

Câu lệnh sau tạo một bảng tạm 4 dòng có cột `x`, rồi tính trung bình. Kết quả là gì?

```sql
SELECT AVG(x) AS tb
FROM (VALUES (10), (20), (30), (40)) AS t(x);
```

- A. 10.0
- B. 25.0
- C. 100
- D. 4

**Đáp án: B.** (10 + 20 + 30 + 40) / 4 = 25. C là tổng, D là số dòng.

**Kết quả:**

| tb |
|---|
| 25.0 |

#### Câu 3

Bạn muốn tính **doanh thu thực tế**, tức là chỉ các đơn đã giao. Câu lệnh nào đúng?

- A. `SELECT SUM(total_amount) FROM orders;`
- B. `SELECT SUM(total_amount) FROM orders WHERE status = 'delivered';`
- C. `SELECT SUM(total_amount) FROM orders WHERE status <> 'pending';`
- D. `SELECT COUNT(total_amount) FROM orders WHERE status = 'delivered';`

**Đáp án: B.** A tính cả đơn hủy và đơn chưa giao; C vẫn tính đơn hủy và đơn đang giao; D đếm số đơn chứ không cộng tiền.

#### Câu 4

Đơn số 1 gồm 2 chiếc giá 150 và 1 chiếc giá 180. Câu lệnh sau trả về gì?

```sql
SELECT SUM(quantity * unit_price) AS tong
FROM order_items
WHERE order_id = 1;
```

- A. 330
- B. 480
- C. 3
- D. 990

**Đáp án: B.** 2 × 150 + 1 × 180 = 480. Đáp án A quên nhân với số lượng.

**Kết quả:**

| tong |
|---|
| 480 |

#### Câu 5

Vì sao `SUM(quantity)` trên bảng `order_items` chưa phải là "số sản phẩm đã bán thành công"?

- A. Vì `SUM` không dùng được với `quantity`
- B. Vì nó cộng cả các dòng hàng thuộc đơn đã bị hủy
- C. Vì `quantity` có thể âm
- D. Vì cần dùng `COUNT` thay cho `SUM`

**Đáp án: B.** Trạng thái đơn nằm ở bảng `orders`; muốn loại đơn hủy, bạn cần nối hai bảng với nhau.

### B35 · MIN, MAX

#### Câu 1

Các phụ kiện điện tử có giá 650, 90, 250, 90, 1290, 120 và 2490. Câu lệnh sau trả về gì?

```sql
SELECT MAX(price) AS ket_qua
FROM products
WHERE category_id = 7;
```

- A. 90
- B. 1290
- C. 2490
- D. 4980

**Đáp án: C.** Đó là giá lớn nhất trong danh mục 7. D là tổng của các giá.

**Kết quả:**

| ket_qua |
|---|
| 2490 |

#### Câu 2

Bảng `products` có một sản phẩm giá `NULL`; giá thấp nhất trong các sản phẩm còn lại là 90. Câu lệnh sau trả về gì?

```sql
SELECT MIN(price) AS ket_qua
FROM products;
```

- A. `NULL`
- B. 0
- C. 90
- D. Báo lỗi

**Đáp án: C.** `MIN` bỏ qua `NULL` và tìm giá trị nhỏ nhất trong các giá trị có mặt.

**Kết quả:**

| ket_qua |
|---|
| 90 |

#### Câu 3

Câu lệnh nào cho biết **tên** của sản phẩm đắt nhất?

- A. `SELECT MAX(product_name) FROM products;`
- B. `SELECT product_name, MAX(price) FROM products;`
- C. `SELECT product_name FROM products WHERE price IS NOT NULL ORDER BY price DESC LIMIT 1;`
- D. `SELECT MAX(price) FROM products;`

**Đáp án: C.** A cho tên "lớn nhất" theo thứ tự chữ, không liên quan đến giá; B báo lỗi; D chỉ cho biết giá.

#### Câu 4

Tên khách số 3 được lưu là `'  Lê Văn Cường'`, có hai khoảng trắng ở đầu. Câu lệnh sau trả về gì?

```sql
SELECT MIN(full_name) AS ket_qua
FROM customers;
```

- A. Bùi Thị Hạnh
- B. Lê Văn Cường (có khoảng trắng ở đầu)
- C. Nguyễn Văn An
- D. trần thị bình

**Đáp án: B.** Khoảng trắng có mã nhỏ hơn mọi chữ cái, nên chuỗi bắt đầu bằng khoảng trắng là "nhỏ nhất".

**Kết quả:**

| ket_qua |
|---|
| '··Lê·Văn·Cường' |

*Dấu · biểu thị một khoảng trắng.*

#### Câu 5

Câu lệnh `SELECT MIN(hire_date), MAX(salary) FROM employees;` cho biết điều gì?

- A. Lương của người vào làm sớm nhất
- B. Ngày vào làm sớm nhất và mức lương cao nhất, có thể của hai người khác nhau
- C. Người vào làm sớm nhất và lương cao nhất là cùng một người
- D. Báo lỗi vì không được dùng hai hàm khác nhau

**Đáp án: B.** Mỗi hàm tổng hợp làm việc độc lập trên cột của nó.

### B36 · Hàm tổng hợp và NULL

#### Câu 1

Câu lệnh sau trả về gì?

```sql
SELECT AVG(x) AS tb
FROM (VALUES (100), (NULL), (200)) AS t(x);
```

- A. 100.0
- B. 150.0
- C. `NULL`
- D. 300.0

**Đáp án: B.** `AVG` bỏ qua `NULL`: (100 + 200) / 2 = 150. Nếu coi `NULL` là 0, kết quả sẽ là 100.

**Kết quả:**

| tb |
|---|
| 150.0 |

#### Câu 2

Không có đơn hàng nào có trạng thái `returned`. Câu lệnh sau trả về gì?

```sql
SELECT SUM(total_amount) AS doanh_thu
FROM orders
WHERE status = 'returned';
```

- A. 0
- B. `NULL`
- C. Không có dòng nào
- D. Báo lỗi

**Đáp án: B.** `SUM` trên tập rỗng trả về `NULL`, và kết quả vẫn có một dòng. Chỉ có `COUNT` là trả về 0.

**Kết quả:**

| doanh_thu |
|---|
| NULL |

#### Câu 3

Hàm tổng hợp nào **tính cả** các dòng có `NULL`?

- A. `COUNT(*)`
- B. `COUNT(phone)`
- C. `AVG(price)`
- D. `MAX(delivered_date)`

**Đáp án: A.** `COUNT(*)` đếm dòng, không quan tâm giá trị của cột nào. Các hàm còn lại đều bỏ qua `NULL`.

#### Câu 4

Danh mục 4 có giá 150, 320, 450 và `NULL`. Câu lệnh sau trả về gì?

```sql
SELECT SUM(price) * 1.0 / COUNT(*) AS ket_qua
FROM products
WHERE category_id = 4;
```

- A. 230.0
- B. 306.666…
- C. `NULL`
- D. 920.0

**Đáp án: A.** `SUM(price)` bỏ qua `NULL` nên bằng 920, nhưng `COUNT(*)` đếm cả 4 dòng: 920 / 4 = 230. Đây không phải là `AVG(price)`.

**Kết quả:**

| ket_qua |
|---|
| 230.0 |

#### Câu 5

Câu lệnh sau trả về gì, biết rằng mọi đơn bị hủy đều chưa có ngày giao?

```sql
SELECT MAX(delivered_date) AS ket_qua
FROM orders
WHERE status = 'cancelled';
```

- A. Ngày giao gần nhất của đơn bị hủy
- B. `NULL`
- C. 0
- D. Báo lỗi

**Đáp án: B.** Cả cột trong phạm vi tính toán đều là `NULL`, nên kết quả tổng hợp cũng là `NULL`.

**Kết quả:**

| ket_qua |
|---|
| NULL |

## Câu hỏi tổng hợp

### Câu 1

Từ ngày 01/11/2025 có 7 đơn hàng: 2 đơn đã giao, 2 đơn đang giao và 3 đơn chờ xử lý. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(*) AS a, COUNT(delivered_date) AS b, COUNT(DISTINCT status) AS c
FROM orders
WHERE order_date >= DATE '2025-11-01';
```

- A. a = 7, b = 7, c = 3
- B. a = 7, b = 2, c = 3
- C. a = 7, b = 2, c = 7
- D. a = 2, b = 2, c = 1

**Đáp án: B.** `COUNT(*)` đếm 7 dòng; chỉ 2 đơn đã giao mới có `delivered_date`; có 3 trạng thái khác nhau.

**Kết quả:**

| a | b | c |
|---|---|---|
| 7 | 2 | 3 |

### Câu 2

Danh mục 4 có giá 150, 320, 450 và `NULL`. Câu lệnh sau trả về gì?

```sql
SELECT MAX(price) - MIN(price) AS chenh_lech
FROM products
WHERE category_id = 4;
```

- A. 300
- B. 450
- C. `NULL`
- D. 920

**Đáp án: A.** `MAX` và `MIN` bỏ qua `NULL`: 450 − 150 = 300.

**Kết quả:**

| chenh_lech |
|---|
| 300 |

### Câu 3

Đơn số 5 có 5 dòng hàng với tổng số lượng 9 chiếc. Ghép mỗi câu hỏi với biểu thức đúng: (1) "Đơn 5 có bao nhiêu loại sản phẩm?" và (2) "Đơn 5 có tổng cộng bao nhiêu chiếc hàng?"

- A. (1) `SUM(quantity)`, (2) `COUNT(*)`
- B. (1) `COUNT(*)`, (2) `SUM(quantity)`
- C. Cả hai đều là `COUNT(quantity)`
- D. Cả hai đều là `SUM(quantity)`

**Đáp án: B.** Mỗi dòng của `order_items` là một sản phẩm trong đơn, nên đếm dòng cho ra số loại sản phẩm; cộng `quantity` cho ra số chiếc.

```sql
SELECT COUNT(*) AS so_loai, SUM(quantity) AS so_chiec
FROM order_items
WHERE order_id = 5;
```

**Kết quả:**

| so_loai | so_chiec |
|---|---|
| 5 | 9 |

### Câu 4

Câu lệnh nào **báo lỗi**?

- A. `SELECT COUNT(*), AVG(price) FROM products;`
- B. `SELECT category_id, AVG(price) FROM products;`
- C. `SELECT MAX(price) - MIN(price) FROM products WHERE stock > 0;`
- D. `SELECT ROUND(AVG(price), 1) FROM products WHERE category_id = 99;`

**Đáp án: B.** `category_id` không nằm trong hàm tổng hợp và chưa có `GROUP BY`. D không lỗi: danh mục 99 không tồn tại nên kết quả là `NULL`.

### Câu 5

Danh mục 4 và 5 có tổng cộng 6 sản phẩm với giá 150, 320, 450, `NULL`, 420 và 180. Câu lệnh sau trả về gì?

```sql
SELECT ROUND(AVG(price), 0) AS gia_tb
FROM products
WHERE category_id IN (4, 5);
```

- A. 253
- B. 304
- C. 1520
- D. `NULL`

**Đáp án: B.** Năm giá có mặt cộng lại được 1520, chia cho **5** (không phải 6) được 304. A là kết quả nếu coi `NULL` là 0.

**Kết quả:**

| gia_tb |
|---|
| 304.0 |
