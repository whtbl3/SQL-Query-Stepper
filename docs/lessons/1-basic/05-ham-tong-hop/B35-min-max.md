# MIN, MAX

*2 phút đọc*

"Đơn hàng đầu tiên của cửa hàng được đặt vào ngày nào?" "Lương cao nhất và thấp nhất chênh nhau bao nhiêu?" "Sản phẩm rẻ nhất có giá bao nhiêu?" Hai hàm `MIN` và `MAX` trả lời nhanh những câu hỏi về **khoảng giá trị** của dữ liệu. Chúng cũng là công cụ kiểm tra đầu tiên mà người làm dữ liệu hay dùng khi nhận một bảng mới: chỉ cần nhìn giá trị nhỏ nhất và lớn nhất, nhiều điều bất thường lộ ra ngay.

## MIN và MAX với số và ngày

`MIN(cột)` trả về giá trị nhỏ nhất, `MAX(cột)` trả về giá trị lớn nhất:

```sql
SELECT MIN(price) AS gia_thap_nhat,
       MAX(price) AS gia_cao_nhat,
       MAX(price) - MIN(price) AS chenh_lech
FROM products;
```

**Kết quả:**

| gia_thap_nhat | gia_cao_nhat | chenh_lech |
|---|---|---|
| 90 | 8990 | 8900 |

Với ngày, `MIN` là ngày sớm nhất và `MAX` là ngày muộn nhất:

```sql
SELECT MIN(order_date) AS don_dau_tien, MAX(order_date) AS don_gan_nhat
FROM orders;
```

**Kết quả:**

| don_dau_tien | don_gan_nhat |
|---|---|
| 2024-01-05 | 2025-12-28 |

## MIN và MAX với chuỗi

Với chuỗi, "nhỏ nhất" và "lớn nhất" được hiểu theo thứ tự sắp xếp chuỗi. Trong môi trường học, đó là thứ tự theo mã ký tự, như bạn đã thấy ở bài B16. Trong kết quả dưới đây, dấu · biểu thị một khoảng trắng:

```sql
SELECT MIN(full_name) AS ten_nho_nhat, MAX(full_name) AS ten_lon_nhat
FROM customers;
```

**Kết quả:**

| ten_nho_nhat | ten_lon_nhat |
|---|---|
| '··Lê·Văn·Cường' | 'Đỗ·Văn·Giang' |

*Dấu · biểu thị một khoảng trắng.*

Tên có khoảng trắng ở đầu là "nhỏ nhất", còn tên bắt đầu bằng chữ "Đ" là "lớn nhất". Đây cũng là một cách nhanh để phát hiện dữ liệu bẩn: nếu `MIN` của một cột tên trông lạ, nhiều khả năng có khoảng trắng hoặc ký tự thừa ở đâu đó.

## MIN, MAX cho giá trị, không cho dòng

`MAX(price)` cho biết giá cao nhất là 8990, nhưng **không** cho biết đó là sản phẩm nào. Nếu bạn viết `SELECT product_name, MAX(price) FROM products`, hệ thống sẽ báo lỗi, vì như đã học ở bài B32, cột thường không đứng chung được với hàm tổng hợp khi chưa có `GROUP BY`.

Muốn biết **sản phẩm nào** đắt nhất, hãy dùng cách bạn đã biết từ bài B18, là `ORDER BY ... LIMIT 1`. Ở khóa Intermediate, bạn sẽ học thêm một cách khác bằng subquery.

## Câu lệnh được xử lý như thế nào?

```sql
SELECT MIN(hire_date) AS vao_lam_som_nhat,
       MAX(hire_date) AS vao_lam_muon_nhat,
       MAX(salary) AS luong_cao_nhat
FROM employees
WHERE department_id = 3;
```

**Bước 1 – FROM employees, WHERE department_id = 3.** Còn lại 4 nhân viên phòng Kỹ thuật:

**Kết quả:**

| full_name | hire_date | salary |
|---|---|---|
| Lê Hoàng Nam | 2016-09-01 | 38000 |
| Đỗ Quang Huy | 2019-10-10 | 28000 |
| Lý Thanh Tâm | 2021-05-17 | 28000 |
| Trịnh Bảo Ngọc | 2022-09-05 | 20000 |

**Bước 2 – Tổng hợp.** Mỗi hàm duyệt **cột của riêng nó** trên 4 dòng đó, và tìm ngày vào làm sớm nhất, ngày vào làm muộn nhất, mức lương cao nhất:

**Kết quả:**

| vao_lam_som_nhat | vao_lam_muon_nhat | luong_cao_nhat |
|---|---|---|
| 2016-09-01 | 2022-09-05 | 38000 |

> **Lưu ý.** Ba giá trị trong kết quả có thể đến từ **ba người khác nhau**. Ở đây, người vào làm sớm nhất cũng chính là người lương cao nhất, nhưng đó chỉ là trùng hợp. Câu lệnh này không cho bạn biết "người vào làm sớm nhất có lương bao nhiêu".

Giống các hàm tổng hợp khác (trừ `COUNT(*)`), `MIN` và `MAX` **bỏ qua `NULL`**: `MIN(price)` là 90, không phải `NULL`, dù có một sản phẩm chưa có giá. Bài tiếp theo sẽ tổng kết quy tắc này.

## Kết luận

`MIN` và `MAX` cho bạn cái nhìn nhanh về khoảng giá trị của dữ liệu:

- `MIN(cột)` cho giá trị nhỏ nhất, `MAX(cột)` cho giá trị lớn nhất;
- với ngày, đó là ngày sớm nhất và muộn nhất; với chuỗi, theo thứ tự sắp xếp chuỗi;
- `MIN`, `MAX` cho **giá trị**, không cho biết **dòng** nào chứa giá trị đó;
- các giá trị `MIN`, `MAX` trong cùng một câu lệnh có thể đến từ những dòng khác nhau;
- `MIN` và `MAX` bỏ qua `NULL`.

## Quiz

### Câu 1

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

### Câu 2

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

### Câu 3

Câu lệnh nào cho biết **tên** của sản phẩm đắt nhất?

- A. `SELECT MAX(product_name) FROM products;`
- B. `SELECT product_name, MAX(price) FROM products;`
- C. `SELECT product_name FROM products WHERE price IS NOT NULL ORDER BY price DESC LIMIT 1;`
- D. `SELECT MAX(price) FROM products;`

**Đáp án: C.** A cho tên "lớn nhất" theo thứ tự chữ, không liên quan đến giá; B báo lỗi; D chỉ cho biết giá.

### Câu 4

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

### Câu 5

Câu lệnh `SELECT MIN(hire_date), MAX(salary) FROM employees;` cho biết điều gì?

- A. Lương của người vào làm sớm nhất
- B. Ngày vào làm sớm nhất và mức lương cao nhất, có thể của hai người khác nhau
- C. Người vào làm sớm nhất và lương cao nhất là cùng một người
- D. Báo lỗi vì không được dùng hai hàm khác nhau

**Đáp án: B.** Mỗi hàm tổng hợp làm việc độc lập trên cột của nó.

## Thực hành

### Bài 1. Khoảng lương của công ty

Tính lương thấp nhất (`luong_min`), lương cao nhất (`luong_max`) và chênh lệch giữa hai mức (`chenh_lech`).

Gợi ý: chênh lệch là phép trừ giữa hai hàm tổng hợp.

**Lời giải**

```sql
SELECT MIN(salary) AS luong_min,
       MAX(salary) AS luong_max,
       MAX(salary) - MIN(salary) AS chenh_lech
FROM employees;
```

**Kết quả:**

| luong_min | luong_max | chenh_lech |
|---|---|---|
| 6000 | 60000 | 54000 |

Lương cao nhất gấp 10 lần lương thấp nhất. Cẩn thận với cách viết `MAX(salary - salary)`: biểu thức bên trong luôn bằng 0, nên kết quả cũng bằng 0. Phép trừ phải diễn ra **sau** khi tổng hợp xong.

### Bài 2. Khách hàng mới của năm 2025

Trong các khách tham gia năm 2025, ngày tham gia sớm nhất và muộn nhất là ngày nào? Đặt tên cột là `som_nhat`, `muon_nhat`.

Gợi ý: lọc khách có `joined_date` từ 01/01/2025, rồi dùng `MIN`, `MAX`.

**Lời giải**

```sql
SELECT MIN(joined_date) AS som_nhat, MAX(joined_date) AS muon_nhat
FROM customers
WHERE joined_date >= DATE '2025-01-01';
```

**Kết quả:**

| som_nhat | muon_nhat |
|---|---|
| 2025-02-14 | 2025-09-09 |

Nếu quên điều kiện năm, `MIN` sẽ cho ngày 15/01/2023, ngày tham gia của khách hàng đầu tiên của cửa hàng.

### Bài 3. Đơn hàng lớn nhất năm 2025

Đơn hàng không bị hủy có giá trị lớn nhất năm 2025 là đơn nào, giá trị bao nhiêu? Hiển thị `order_id`, `total_amount`.

Gợi ý: `MAX(total_amount)` chỉ cho giá trị, không cho mã đơn; hãy sắp xếp rồi lấy dòng đầu tiên.

**Lời giải**

```sql
SELECT order_id, total_amount
FROM orders
WHERE order_date >= DATE '2025-01-01' AND status <> 'cancelled'
ORDER BY total_amount DESC
LIMIT 1;
```

**Kết quả:**

| order_id | total_amount |
|---|---|
| 31 | 9110 |

Đơn 31 với giá trị 9110 là đơn lớn nhất. Viết `SELECT order_id, MAX(total_amount) ...` sẽ báo lỗi, vì `MAX` gom mọi dòng thành một và không giữ được `order_id`.
