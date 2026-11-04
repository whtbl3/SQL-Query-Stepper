# Quiz: GROUP BY & HAVING

Chương cuối của khóa Basic đưa bạn từ những con số tổng hợp đơn lẻ tới cả một bảng thống kê: chia nhóm theo một hay nhiều cột, theo biểu thức, lọc nhóm bằng `HAVING`, phân biệt `WHERE` với `HAVING`, và ghép mọi thứ thành một câu `SELECT` hoàn chỉnh. Bài quiz gom lại câu hỏi của các bài B41 đến B45, rồi kết thúc bằng các câu hỏi tổng hợp.

## Ôn lại quiz của từng bài

### B41 · GROUP BY

#### Câu 1

Đơn hàng có 4 trạng thái. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT status, COUNT(*) AS so_don
FROM orders
GROUP BY status;
```

- A. 1
- B. 4
- C. 38
- D. Báo lỗi

**Đáp án: B.** Mỗi trạng thái là một nhóm, và mỗi nhóm cho ra một dòng.

**Kết quả:**

| status | so_don |
|---|---|
| delivered | 29 |
| cancelled | 4 |
| shipping | 2 |
| pending | 3 |

#### Câu 2

Nhân viên thuộc 5 phòng ban (1 đến 5), và một thực tập sinh chưa có phòng ban. Câu lệnh sau trả về gì?

```sql
SELECT department_id, COUNT(*) AS so_nv
FROM employees
GROUP BY department_id;
```

- A. 5 dòng
- B. 6 dòng, trong đó có một nhóm `NULL`
- C. 6 dòng, gồm cả phòng 6
- D. 17 dòng

**Đáp án: B.** `NULL` tạo thành một nhóm riêng. Phòng 6 không có nhân viên nên không xuất hiện.

**Kết quả:**

| department_id | so_nv |
|---|---|
| NULL | 1 |
| 1 | 1 |
| 2 | 5 |
| 3 | 4 |
| 4 | 3 |
| 5 | 3 |

#### Câu 3

Câu lệnh nào **báo lỗi**?

- A. `SELECT city, COUNT(*) FROM customers GROUP BY city;`
- B. `SELECT city, MAX(joined_date) FROM customers GROUP BY city;`
- C. `SELECT city, email FROM customers GROUP BY city;`
- D. `SELECT COUNT(*) FROM customers GROUP BY city;`

**Đáp án: C.** `email` không có trong `GROUP BY` và không nằm trong hàm tổng hợp. D vẫn hợp lệ: có thể nhóm theo `city` mà không hiển thị `city`, dù kết quả khi đó khá khó hiểu.

#### Câu 4

Danh mục 4 có 4 sản phẩm (giá 150, 320, 450, `NULL`); danh mục 5 có 2 sản phẩm (giá 420, 180). Trong kết quả dưới đây, dòng của danh mục 4 có `so_sp` và `gia_tb` bằng bao nhiêu?

```sql
SELECT category_id, COUNT(*) AS so_sp, ROUND(AVG(price), 1) AS gia_tb
FROM products
WHERE category_id IN (4, 5)
GROUP BY category_id
ORDER BY category_id;
```

- A. 4 và 230.0
- B. 4 và 306.7
- C. 3 và 306.7
- D. 6 và 304.0

**Đáp án: B.** `COUNT(*)` đếm cả 4 sản phẩm, còn `AVG` bỏ qua giá `NULL` nên chia cho 3. D là kết quả khi không chia nhóm.

**Kết quả:**

| category_id | so_sp | gia_tb |
|---|---|---|
| 4 | 4 | 306.7 |
| 5 | 2 | 300.0 |

#### Câu 5

Phát biểu nào đúng về `GROUP BY`?

- A. `GROUP BY` tự sắp xếp kết quả theo cột nhóm
- B. `GROUP BY` tạo nhóm cho mọi giá trị có thể có, kể cả giá trị không có trong dữ liệu
- C. Mỗi nhóm cho ra đúng một dòng trong kết quả
- D. Trong `SELECT` có thể đặt bất kỳ cột nào

**Đáp án: C.** `GROUP BY` không sắp xếp (A sai), không tạo nhóm rỗng (B sai), và chỉ cho phép cột nhóm cùng hàm tổng hợp trong `SELECT` (D sai).

### B42 · Nhóm theo nhiều cột và biểu thức

#### Câu 1

Đơn hàng trải trên hai năm 2024 và 2025. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam, COUNT(*) AS so_don
FROM orders
GROUP BY EXTRACT(YEAR FROM order_date);
```

- A. 1
- B. 2
- C. 24
- D. 38

**Đáp án: B.** Mỗi năm là một nhóm.

**Kết quả:**

| nam | so_don |
|---|---|
| 2024 | 18 |
| 2025 | 20 |

#### Câu 2

Đơn hàng có mặt ở 22 trong 24 tháng của hai năm. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT EXTRACT(MONTH FROM order_date) AS thang, COUNT(*) AS so_don
FROM orders
GROUP BY EXTRACT(MONTH FROM order_date);
```

- A. 12
- B. 22
- C. 24
- D. 38

**Đáp án: A.** Câu lệnh chỉ nhóm theo tháng (1 đến 12), nên tháng 1/2024 và tháng 1/2025 bị gộp chung. Muốn có 22 nhóm theo từng tháng thực tế, phải nhóm theo cả năm và tháng.

**Kết quả:**

| thang | so_don |
|---|---|
| 1 | 4 |
| 2 | 3 |
| 3 | 2 |
| 4 | 3 |
| 5 | 4 |
| 6 | 2 |
| 7 | 3 |
| 8 | 1 |
| 9 | 4 |
| 10 | 2 |
| 11 | 5 |
| 12 | 5 |

#### Câu 3

Cách viết nào chạy được **trên mọi hệ** phổ biến?

- A. `SELECT EXTRACT(YEAR FROM order_date) AS nam, COUNT(*) FROM orders GROUP BY nam;`
- B. `SELECT EXTRACT(YEAR FROM order_date) AS nam, COUNT(*) FROM orders GROUP BY 1;`
- C. `SELECT EXTRACT(YEAR FROM order_date) AS nam, COUNT(*) FROM orders GROUP BY EXTRACT(YEAR FROM order_date);`
- D. `SELECT EXTRACT(YEAR FROM order_date) AS nam, COUNT(*) FROM orders GROUP BY ALL;`

**Đáp án: C.** Viết lại biểu thức là cách chuẩn. A và B không chạy trên SQL Server; D là cú pháp riêng của môi trường học.

#### Câu 4

Có 10 tổ hợp (trạng thái, phương thức thanh toán) khác nhau trong dữ liệu. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT status, payment_method, COUNT(*) AS so_don
FROM orders
GROUP BY status, payment_method;
```

- A. 3
- B. 4
- C. 10
- D. 12

**Đáp án: C.** Mỗi tổ hợp có mặt trong dữ liệu là một nhóm. Hai tổ hợp không xuất hiện thì không tạo dòng nào.

**Kết quả:**

| status | payment_method | so_don |
|---|---|---|
| delivered | cod | 9 |
| delivered | card | 13 |
| delivered | bank | 7 |
| cancelled | cod | 2 |
| cancelled | card | 2 |
| shipping | cod | 1 |
| shipping | card | 1 |
| pending | bank | 1 |
| pending | cod | 1 |
| pending | card | 1 |

#### Câu 5

Vì sao `GROUP BY order_date` không cho ra báo cáo "theo tháng"?

- A. Vì `order_date` có kiểu ngày
- B. Vì nó tạo một nhóm cho mỗi **ngày** khác nhau
- C. Vì `GROUP BY` không dùng được với ngày
- D. Vì cần thêm `ORDER BY`

**Đáp án: B.** Muốn theo tháng, phải nhóm theo năm và tháng tính từ `order_date`.

### B43 · HAVING

#### Câu 1

Số khách theo thành phố là: Hà Nội 5, TP. Hồ Chí Minh 3, Đà Nẵng 2, Cần Thơ 2, Nha Trang 2, Hải Phòng 1. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT city, COUNT(*) AS so_khach
FROM customers
GROUP BY city
HAVING COUNT(*) >= 3;
```

- A. 1
- B. 2
- C. 5
- D. 6

**Đáp án: B.** Chỉ Hà Nội (5) và TP. Hồ Chí Minh (3) thỏa điều kiện.

**Kết quả:**

| city | so_khach |
|---|---|
| Hà Nội | 5 |
| TP. Hồ Chí Minh | 3 |

#### Câu 2

Vì sao câu lệnh `... WHERE COUNT(*) >= 2 GROUP BY city` báo lỗi?

- A. Vì `COUNT(*)` phải có alias
- B. Vì `WHERE` chạy trước khi chia nhóm, lúc đó chưa có kết quả tổng hợp
- C. Vì `WHERE` phải đứng sau `GROUP BY`
- D. Vì `COUNT(*)` chỉ dùng được trong `SELECT`

**Đáp án: B.** Điều kiện trên hàm tổng hợp phải đặt ở `HAVING`. D sai vì `COUNT(*)` dùng được cả trong `HAVING` và `ORDER BY`.

#### Câu 3

Câu lệnh sau có báo lỗi không?

```sql
SELECT customer_id, SUM(total_amount) AS tong_tien
FROM orders
GROUP BY customer_id
HAVING COUNT(*) >= 4;
```

- A. Có, vì `COUNT(*)` không có trong `SELECT`
- B. Có, vì thiếu `ORDER BY`
- C. Không; câu lệnh trả về những khách có từ 4 đơn trở lên
- D. Không, nhưng câu lệnh trả về mọi khách hàng

**Đáp án: C.** `HAVING` dùng được hàm tổng hợp bất kỳ của nhóm, không cần hàm đó xuất hiện trong `SELECT`.

**Kết quả:**

| customer_id | tong_tien |
|---|---|
| 1 | 5890 |
| 2 | 7870 |
| 3 | 4220 |
| 4 | 10570 |
| 6 | 14310 |

#### Câu 4

Cách viết nào chạy được **trên mọi hệ** phổ biến?

- A. `... GROUP BY city HAVING so_khach >= 2`
- B. `... GROUP BY city HAVING COUNT(*) >= 2`
- C. `... HAVING COUNT(*) >= 2 GROUP BY city`
- D. `... GROUP BY city WHERE COUNT(*) >= 2`

**Đáp án: B.** A dùng alias, nên PostgreSQL và SQL Server báo lỗi; C sai thứ tự các mệnh đề; D đặt `WHERE` sau `GROUP BY` và chứa hàm tổng hợp.

#### Câu 5

Điều kiện "danh mục có từ 4 sản phẩm trở lên" nên đặt ở đâu?

- A. `WHERE COUNT(*) >= 4`
- B. `HAVING COUNT(*) >= 4`
- C. `GROUP BY COUNT(*) >= 4`
- D. `ORDER BY COUNT(*) >= 4`

**Đáp án: B.** Đây là điều kiện trên kết quả đếm của từng nhóm danh mục.

### B44 · WHERE so với HAVING; thứ tự xử lý logic của SELECT

#### Câu 1

Điều kiện "chỉ tính những đơn đã giao" nên đặt ở đâu?

- A. `WHERE`
- B. `HAVING`
- C. `ORDER BY`
- D. `SELECT`

**Đáp án: A.** Đây là điều kiện trên từng dòng, cần được áp dụng **trước** khi tổng hợp.

#### Câu 2

Điều kiện "tổng doanh thu trên 10000" nên đặt ở đâu?

- A. `WHERE`
- B. `HAVING`
- C. `GROUP BY`
- D. `LIMIT`

**Đáp án: B.** Đây là điều kiện trên kết quả tổng hợp của nhóm.

#### Câu 3

Có 9 đơn online (`employee_id` là `NULL`); nhân viên 6 phụ trách 8 đơn; nhân viên 7, 8, 9 mỗi người phụ trách 7 đơn. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT employee_id, COUNT(*) AS so_don
FROM orders
WHERE employee_id IS NOT NULL
GROUP BY employee_id
HAVING COUNT(*) >= 7;
```

- A. 1
- B. 3
- C. 4
- D. 5

**Đáp án: C.** `WHERE` loại 9 đơn online trước khi chia nhóm, nên không có nhóm `NULL`. Cả 4 nhân viên đều có từ 7 đơn trở lên.

**Kết quả:**

| employee_id | so_don |
|---|---|
| 6 | 8 |
| 7 | 7 |
| 8 | 7 |
| 9 | 7 |

#### Câu 4

Thứ tự xử lý logic nào đúng?

- A. `FROM` → `GROUP BY` → `WHERE` → `HAVING` → `SELECT` → `ORDER BY`
- B. `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY`
- C. `SELECT` → `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `ORDER BY`
- D. `FROM` → `WHERE` → `SELECT` → `GROUP BY` → `HAVING` → `ORDER BY`

**Đáp án: B.** Lọc dòng, chia nhóm, lọc nhóm, rồi mới tính các cột kết quả và sắp xếp.

#### Câu 5

Câu lệnh `SELECT salary * 12 AS luong_nam FROM employees WHERE luong_nam > 300000;` chạy được trong môi trường học. Nhận định nào đúng?

- A. Câu lệnh đúng chuẩn SQL và chạy được ở mọi nơi
- B. Câu lệnh chỉ chạy được nhờ môi trường học "nhìn trước" alias; PostgreSQL hay SQL Server sẽ báo lỗi
- C. Câu lệnh chứng tỏ `WHERE` được xử lý sau `SELECT`
- D. Câu lệnh trả về 0 dòng

**Đáp án: B.** Thứ tự xử lý không thay đổi; đây chỉ là tiện ích riêng của môi trường học. Cách viết chuẩn là `WHERE salary * 12 > 300000`.

### B45 · Câu SELECT hoàn chỉnh

#### Câu 1

Thứ tự **viết** nào đúng?

- A. `SELECT … FROM … GROUP BY … WHERE … HAVING … ORDER BY … LIMIT …`
- B. `SELECT … FROM … WHERE … GROUP BY … HAVING … ORDER BY … LIMIT …`
- C. `SELECT … FROM … WHERE … HAVING … GROUP BY … LIMIT … ORDER BY …`
- D. `FROM … WHERE … GROUP BY … HAVING … SELECT … ORDER BY … LIMIT …`

**Đáp án: B.** D gần với thứ tự **xử lý**, không phải thứ tự viết.

#### Câu 2

Yêu cầu: "Mỗi phương thức thanh toán có bao nhiêu đơn **đã giao** trong năm 2024? Chỉ hiển thị phương thức có trên 3 đơn." Điều kiện "trên 3 đơn" đặt ở đâu?

- A. `WHERE COUNT(*) > 3`
- B. `HAVING COUNT(*) > 3`
- C. `GROUP BY COUNT(*) > 3`
- D. `LIMIT 3`

**Đáp án: B.** Đây là điều kiện trên kết quả đếm của từng nhóm.

#### Câu 3

Trong năm 2025, có 4 khách đặt từ 2 đơn đã giao trở lên, với doanh thu lần lượt là 10580 (khách 9), 4070 (khách 14), 3830 (khách 1) và 1310 (khách 2). Dòng **cuối cùng** của kết quả là khách nào?

```sql
SELECT customer_id, SUM(total_amount) AS doanh_thu
FROM orders
WHERE status = 'delivered' AND order_date >= DATE '2025-01-01'
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY doanh_thu DESC
LIMIT 2;
```

- A. Khách 9
- B. Khách 14
- C. Khách 1
- D. Khách 2

**Đáp án: B.** Sắp giảm dần rồi lấy 2 dòng đầu: khách 9, rồi khách 14.

**Kết quả:**

| customer_id | doanh_thu |
|---|---|
| 9 | 10580 |
| 14 | 4070 |

#### Câu 4

Câu lệnh nào **báo lỗi**?

- A. `SELECT customer_id, SUM(total_amount) AS dt FROM orders GROUP BY customer_id ORDER BY dt DESC;`
- B. `SELECT customer_id, SUM(total_amount) AS dt FROM orders GROUP BY customer_id ORDER BY SUM(total_amount) DESC;`
- C. `SELECT customer_id, SUM(total_amount) AS dt FROM orders GROUP BY customer_id ORDER BY order_date;`
- D. `SELECT customer_id, SUM(total_amount) AS dt FROM orders GROUP BY customer_id ORDER BY customer_id;`

**Đáp án: C.** `order_date` không phải cột nhóm, cũng không nằm trong hàm tổng hợp.

#### Câu 5

Trong quy trình 7 bước, câu hỏi "Kết quả theo từng cái gì?" tương ứng với mệnh đề nào?

- A. `WHERE`
- B. `GROUP BY`
- C. `ORDER BY`
- D. `SELECT`

**Đáp án: B.** Cụm từ "theo từng…" trong yêu cầu chính là dấu hiệu của `GROUP BY`.

## Câu hỏi tổng hợp

### Câu 1

Những nhân viên lương từ 20000 trở lên được phân bố như sau: phòng 1 có 1 người, phòng 2 có 2 người, phòng 3 có 4 người, phòng 4 có 1 người, phòng 5 có 1 người. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT department_id, COUNT(*) AS so_nv
FROM employees
WHERE salary >= 20000
GROUP BY department_id
HAVING COUNT(*) >= 2;
```

- A. 1
- B. 2
- C. 5
- D. 6

**Đáp án: B.** `WHERE` lọc những người lương từ 20000 trước, rồi mới chia nhóm; chỉ phòng 2 và phòng 3 có từ 2 người như vậy.

**Kết quả:**

| department_id | so_nv |
|---|---|
| 2 | 2 |
| 3 | 4 |

### Câu 2

Bạn cần doanh thu **theo từng tháng** của hai năm 2024 và 2025. `GROUP BY` nào đúng?

- A. `GROUP BY EXTRACT(MONTH FROM order_date)`
- B. `GROUP BY order_date`
- C. `GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date)`
- D. `GROUP BY EXTRACT(YEAR FROM order_date)`

**Đáp án: C.** A gộp cùng một tháng của hai năm; B nhóm theo từng ngày; D nhóm theo năm.

### Câu 3

Câu lệnh sau cho kết quả gì?

```sql
SELECT customer_id, SUM(total_amount) AS dt
FROM orders
WHERE dt > 5000
GROUP BY customer_id;
```

- A. Những khách có tổng tiền trên 5000
- B. Mọi khách hàng
- C. Thông báo lỗi
- D. Không có dòng nào

**Đáp án: C.** `dt` là một hàm tổng hợp, và `WHERE` không được chứa hàm tổng hợp, kể cả khi viết qua alias. Điều kiện này phải đặt ở `HAVING SUM(total_amount) > 5000`.

**Lỗi**

```text
Binder Error: WHERE clause cannot contain aggregates!
```

### Câu 4

Số đơn theo trạng thái là: delivered 29, cancelled 4, pending 3, shipping 2. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT status, COUNT(*) AS so_don
FROM orders
GROUP BY status
HAVING COUNT(*) < 5;
```

- A. 1
- B. 2
- C. 3
- D. 4

**Đáp án: C.** Ba trạng thái có dưới 5 đơn: cancelled, pending và shipping.

**Kết quả:**

| status | so_don |
|---|---|
| cancelled | 4 |
| shipping | 2 |
| pending | 3 |

### Câu 5

Số khách theo thành phố: Hà Nội 5, TP. Hồ Chí Minh 3, các thành phố khác đều ít hơn. Câu lệnh sau trả về gì?

```sql
SELECT city, COUNT(*) AS so_khach
FROM customers
GROUP BY city
ORDER BY so_khach DESC
LIMIT 2;
```

- A. Hà Nội và TP. Hồ Chí Minh
- B. Hai thành phố bất kỳ
- C. Cần Thơ và Đà Nẵng
- D. Báo lỗi vì không thể dùng `LIMIT` sau `GROUP BY`

**Đáp án: A.** Chia nhóm, đếm, sắp giảm dần theo số khách, rồi lấy 2 dòng đầu. `LIMIT` luôn được xử lý sau cùng.

**Kết quả:**

| city | so_khach |
|---|---|
| Hà Nội | 5 |
| TP. Hồ Chí Minh | 3 |
