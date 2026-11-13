# HAVING

*2 phút đọc*

"Những thành phố nào có từ 2 khách hàng trở lên?" "Khách nào đã đặt từ 4 đơn hàng?" Những câu hỏi này có một điểm chung: điều kiện lọc không nằm trên **từng dòng**, mà nằm trên **kết quả của cả nhóm**. Số khách của một thành phố, số đơn của một khách hàng, đều chỉ có được **sau khi** đã chia nhóm và đếm.

`WHERE` không làm được việc này, vì lúc `WHERE` chạy, các nhóm còn chưa được tạo ra. Bạn cần một mệnh đề mới: `HAVING`.

## Cú pháp

`HAVING` đứng ngay sau `GROUP BY`:

```sql
SELECT cột_nhóm, HÀM_TỔNG_HỢP(...)
FROM bảng
GROUP BY cột_nhóm
HAVING điều_kiện_trên_hàm_tổng_hợp;
```

`HAVING` kiểm tra điều kiện **trên từng nhóm**, sau khi các hàm tổng hợp đã được tính. Nhóm nào thỏa điều kiện thì được giữ lại.

Những thành phố có từ 2 khách hàng trở lên:

```sql
SELECT city, COUNT(*) AS so_khach
FROM customers
GROUP BY city
HAVING COUNT(*) >= 2
ORDER BY so_khach DESC, city;
```

**Kết quả:**

| city | so_khach |
|---|---|
| Hà Nội | 5 |
| TP. Hồ Chí Minh | 3 |
| Cần Thơ | 2 |
| Nha Trang | 2 |
| Đà Nẵng | 2 |

Hải Phòng chỉ có một khách hàng nên bị loại khỏi kết quả.

## HAVING dùng được hàm tổng hợp không có trong SELECT

Điều kiện trong `HAVING` có thể dùng bất kỳ hàm tổng hợp nào của nhóm, kể cả khi hàm đó không xuất hiện trong `SELECT`. Ví dụ, những khách đã đặt từ 4 đơn trở lên, nhưng chỉ hiển thị mã khách và tổng tiền:

```sql
SELECT customer_id, SUM(total_amount) AS tong_tien
FROM orders
GROUP BY customer_id
HAVING COUNT(*) >= 4
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | tong_tien |
|---|---|
| 1 | 5890 |
| 2 | 7870 |
| 3 | 4220 |
| 4 | 10570 |
| 6 | 14310 |

## Không đặt hàm tổng hợp trong WHERE

Nếu bạn thử đặt điều kiện trên `COUNT(*)` vào `WHERE`, hệ thống sẽ báo lỗi ngay:

```sql
SELECT city, COUNT(*) AS so_khach
FROM customers
WHERE COUNT(*) >= 2
GROUP BY city;
```

**Lỗi**

```text
Binder Error: WHERE clause cannot contain aggregates!
```

Lý do là `WHERE` chạy **trước** khi chia nhóm, nên lúc đó chưa có gì để đếm.

> **Lưu ý.** Trong `HAVING`, hãy viết lại hàm tổng hợp, chẳng hạn `HAVING COUNT(*) >= 2`, thay vì dùng alias như `HAVING so_khach >= 2`. Môi trường học và MySQL chấp nhận alias ở đây, nhưng PostgreSQL và SQL Server thì không.

## Câu lệnh được xử lý như thế nào?

```sql
SELECT city, COUNT(*) AS so_khach
FROM customers
GROUP BY city
HAVING COUNT(*) >= 2
ORDER BY so_khach DESC, city;
```

**Bước 1 – FROM customers.** Hệ thống lấy 15 khách hàng.

**Bước 2 – GROUP BY city.** 15 dòng được chia thành 6 nhóm thành phố. Bảng dưới cho thấy giá trị `COUNT(*)` của từng nhóm:

**Kết quả:**

| nhom | dem |
|---|---|
| Cần Thơ | 2 |
| Hà Nội | 5 |
| Hải Phòng | 1 |
| Nha Trang | 2 |
| TP. Hồ Chí Minh | 3 |
| Đà Nẵng | 2 |

**Bước 3 – HAVING COUNT(\*) >= 2.** Điều kiện được kiểm tra trên từng nhóm: nhóm Hải Phòng chỉ có 1 khách nên bị loại, còn lại 5 nhóm.

**Bước 4 – SELECT, rồi ORDER BY.** Mỗi nhóm còn lại cho ra một dòng, được sắp theo số khách giảm dần:

**Kết quả:**

| city | so_khach |
|---|---|
| Hà Nội | 5 |
| TP. Hồ Chí Minh | 3 |
| Cần Thơ | 2 |
| Nha Trang | 2 |
| Đà Nẵng | 2 |

## Hai điều cần cẩn thận

**Thứ tự viết các mệnh đề.** Thứ tự **viết** luôn là `WHERE`, rồi `GROUP BY`, rồi `HAVING`, rồi `ORDER BY`. Đặt `HAVING` trước `GROUP BY` sẽ gây lỗi cú pháp:

```sql
SELECT city, COUNT(*) AS so_khach
FROM customers
HAVING COUNT(*) >= 2
GROUP BY city;
```

**Lỗi**

```text
Parser Error: syntax error at or near "GROUP"
```

**Nhóm NULL có thể lọt vào kết quả.** Thử tìm những nhân viên phụ trách từ 8 đơn hàng trở lên:

```sql
SELECT employee_id, COUNT(*) AS so_don
FROM orders
GROUP BY employee_id
HAVING COUNT(*) >= 8
ORDER BY employee_id NULLS FIRST;
```

**Kết quả:**

| employee_id | so_don |
|---|---|
| NULL | 9 |
| 6 | 8 |

Nhóm `NULL` (9 đơn đặt online) lại là nhóm "đông" nhất, nhưng nó không phải một nhân viên nào cả. Bài tiếp theo sẽ chỉ bạn cách loại nhóm này ngay từ đầu.

## Kết luận

`HAVING` hoàn thiện khả năng lọc của SQL:

- `HAVING` lọc **nhóm**, sau khi các hàm tổng hợp đã được tính;
- điều kiện trong `HAVING` có thể dùng bất kỳ hàm tổng hợp nào, kể cả hàm không có trong `SELECT`;
- `WHERE` không được chứa hàm tổng hợp, vì nó chạy trước khi chia nhóm;
- trong `HAVING`, viết lại hàm tổng hợp thay vì dùng alias;
- thứ tự viết: `WHERE` → `GROUP BY` → `HAVING` → `ORDER BY`.

## Quiz

### Câu 1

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

### Câu 2

Vì sao câu lệnh `... WHERE COUNT(*) >= 2 GROUP BY city` báo lỗi?

- A. Vì `COUNT(*)` phải có alias
- B. Vì `WHERE` chạy trước khi chia nhóm, lúc đó chưa có kết quả tổng hợp
- C. Vì `WHERE` phải đứng sau `GROUP BY`
- D. Vì `COUNT(*)` chỉ dùng được trong `SELECT`

**Đáp án: B.** Điều kiện trên hàm tổng hợp phải đặt ở `HAVING`. D sai vì `COUNT(*)` dùng được cả trong `HAVING` và `ORDER BY`.

### Câu 3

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

### Câu 4

Cách viết nào chạy được **trên mọi hệ** phổ biến?

- A. `... GROUP BY city HAVING so_khach >= 2`
- B. `... GROUP BY city HAVING COUNT(*) >= 2`
- C. `... HAVING COUNT(*) >= 2 GROUP BY city`
- D. `... GROUP BY city WHERE COUNT(*) >= 2`

**Đáp án: B.** A dùng alias, nên PostgreSQL và SQL Server báo lỗi; C sai thứ tự các mệnh đề; D đặt `WHERE` sau `GROUP BY` và chứa hàm tổng hợp.

### Câu 5

Điều kiện "danh mục có từ 4 sản phẩm trở lên" nên đặt ở đâu?

- A. `WHERE COUNT(*) >= 4`
- B. `HAVING COUNT(*) >= 4`
- C. `GROUP BY COUNT(*) >= 4`
- D. `ORDER BY COUNT(*) >= 4`

**Đáp án: B.** Đây là điều kiện trên kết quả đếm của từng nhóm danh mục.

## Thực hành

### Bài 1. Danh mục nhiều sản phẩm

Liệt kê các danh mục có từ 4 sản phẩm trở lên: `category_id`, `so_sp`, sắp `so_sp` giảm dần.

Gợi ý: nhóm theo `category_id`, đếm sản phẩm, và đặt điều kiện trên số đếm ở `HAVING`.

**Lời giải**

```sql
SELECT category_id, COUNT(*) AS so_sp
FROM products
GROUP BY category_id
HAVING COUNT(*) >= 4
ORDER BY so_sp DESC;
```

**Kết quả:**

| category_id | so_sp |
|---|---|
| 7 | 7 |
| 8 | 5 |
| 4 | 4 |

Ba danh mục thỏa điều kiện: 7, 8 và 4.

### Bài 2. Năm tuyển dụng nhiều người

Những năm nào công ty tuyển từ 2 nhân viên trở lên? Hiển thị `nam` và `so_nguoi`, sắp theo năm.

Gợi ý: nhóm theo năm của `hire_date`, viết lại biểu thức năm trong `GROUP BY`, và lọc nhóm bằng `HAVING COUNT(*) >= 2`.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM hire_date) AS nam, COUNT(*) AS so_nguoi
FROM employees
GROUP BY EXTRACT(YEAR FROM hire_date)
HAVING COUNT(*) >= 2
ORDER BY nam;
```

**Kết quả:**

| nam | so_nguoi |
|---|---|
| 2016 | 2 |
| 2018 | 2 |
| 2019 | 2 |
| 2020 | 2 |
| 2021 | 2 |
| 2022 | 2 |
| 2023 | 2 |

Có 7 năm như vậy. Viết `HAVING so_nguoi >= 2` vẫn chạy trong môi trường học, nhưng PostgreSQL sẽ báo lỗi.

### Bài 3. Sản phẩm bán chạy theo số lượng

Trên bảng `order_items`, tìm các sản phẩm có tổng số lượng bán ra từ 6 chiếc trở lên: `product_id` và `tong_so_luong`, sắp giảm dần. Số liệu ở đây tính trên mọi dòng hàng, kể cả của đơn bị hủy; cách loại đơn hủy cần đến JOIN, bạn sẽ học ở khóa Intermediate.

Gợi ý: nhóm theo `product_id`; tổng số lượng là `SUM(quantity)`, không phải `COUNT(*)`.

**Lời giải**

```sql
SELECT product_id, SUM(quantity) AS tong_so_luong
FROM order_items
GROUP BY product_id
HAVING SUM(quantity) >= 6
ORDER BY tong_so_luong DESC, product_id;
```

**Kết quả:**

| product_id | tong_so_luong |
|---|---|
| 1 | 9 |
| 19 | 7 |
| 8 | 6 |
| 11 | 6 |

Bốn sản phẩm bán được từ 6 chiếc trở lên. Nếu bạn viết `HAVING COUNT(*) >= 6`, bạn sẽ không nhận được dòng nào: `COUNT(*)` là số dòng hàng, tức số đơn chứa sản phẩm, chứ không phải số chiếc bán ra.
