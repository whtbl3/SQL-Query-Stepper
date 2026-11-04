# COUNT(*), COUNT(cột), COUNT(DISTINCT cột)

*2 phút đọc*

"Công ty có bao nhiêu nhân viên?" "Bao nhiêu người đã cập nhật số điện thoại?" "Nhân viên đang làm ở bao nhiêu phòng ban?" Ba câu hỏi, cùng một bảng `employees`, nhưng là ba cách đếm hoàn toàn khác nhau. Dùng nhầm cách đếm, bạn sẽ báo cáo một con số sai mà rất có thể không ai nhận ra.

Bài này giúp bạn phân biệt ba dạng của `COUNT`, và chọn đúng dạng cho từng câu hỏi.

## Ba cách đếm

| Cách viết | Đếm gì | Có tính dòng có `NULL` không? |
|---|---|---|
| `COUNT(*)` | số **dòng** | có |
| `COUNT(cột)` | số dòng mà `cột` **có giá trị** | không |
| `COUNT(DISTINCT cột)` | số **giá trị khác nhau** của `cột` | không |

Hãy đặt cả ba cạnh nhau trên bảng `employees`:

```sql
SELECT COUNT(*) AS so_nhan_vien,
       COUNT(phone) AS co_so_dien_thoai,
       COUNT(department_id) AS co_phong_ban,
       COUNT(DISTINCT department_id) AS so_phong_ban
FROM employees;
```

**Kết quả:**

| so_nhan_vien | co_so_dien_thoai | co_phong_ban | so_phong_ban |
|---|---|---|---|
| 17 | 13 | 16 | 5 |

Kết quả kể cho bạn bốn điều:

- công ty có 17 nhân viên;
- 13 người đã có số điện thoại, vì 4 người có `phone` là `NULL` không được đếm;
- 16 người đã có phòng ban, vì thực tập sinh chưa được phân phòng;
- các nhân viên thuộc 5 phòng ban khác nhau.

## COUNT(DISTINCT) trả lời câu hỏi "bao nhiêu loại"

"Có bao nhiêu khách hàng **đã từng đặt hàng**?" Bảng `orders` có 38 đơn, nhưng một khách có thể đặt nhiều đơn, nên đếm số đơn không trả lời được câu hỏi này. Bạn cần đếm số **khách khác nhau** xuất hiện trong bảng đơn hàng:

```sql
SELECT COUNT(*) AS so_don, COUNT(DISTINCT customer_id) AS so_khach_da_mua
FROM orders;
```

**Kết quả:**

| so_don | so_khach_da_mua |
|---|---|
| 38 | 11 |

38 đơn hàng đến từ 11 khách hàng khác nhau.

## Câu lệnh được xử lý như thế nào?

```sql
SELECT COUNT(*) AS so_dong,
       COUNT(email) AS co_email,
       COUNT(DISTINCT city) AS so_thanh_pho
FROM customers
WHERE joined_date < DATE '2024-01-01';
```

**Bước 1 – FROM customers, WHERE joined_date < DATE '2024-01-01'.** Còn lại 8 khách tham gia năm 2023.

**Kết quả:**

| customer_id | email | city |
|---|---|---|
| 1 | an.nguyen@mail.vn | Hà Nội |
| 2 | NULL | TP. Hồ Chí Minh |
| 3 | cuong.le@mail.vn | Đà Nẵng |
| 4 | Dung.Pham@Mail.vn | Hà Nội |
| 5 | duc.hoang@mail.vn | Cần Thơ |
| 6 | em.vu@mail.vn | TP. Hồ Chí Minh |
| 7 | NULL | Hải Phòng |
| 8 | hanh.bui@mail.vn | Hà Nội |

**Bước 2 – Tổng hợp.** Ba hàm đếm theo ba cách khác nhau trên cùng 8 dòng đó. `COUNT(*)` đếm cả 8 dòng. `COUNT(email)` bỏ qua 2 dòng có email là `NULL` (khách 2 và khách 7), nên còn 6. `COUNT(DISTINCT city)` đếm số thành phố khác nhau: Hà Nội, TP. Hồ Chí Minh, Đà Nẵng, Cần Thơ và Hải Phòng, tức là 5.

**Kết quả:**

| so_dong | co_email | so_thanh_pho |
|---|---|---|
| 8 | 6 | 5 |

## Những nhầm lẫn hay gặp

**Dùng COUNT(cột) để đếm số dòng.** `COUNT(email)` không phải là "số khách hàng" mà là "số khách hàng **có email**". Muốn đếm số khách, hãy dùng `COUNT(*)`, hoặc đếm một cột không bao giờ `NULL` như khóa chính.

**Đếm đơn online bằng COUNT(employee_id).** Đơn online là đơn có `employee_id` là `NULL`, tức là chính những dòng mà `COUNT(employee_id)` **bỏ qua**. Cách đúng là lọc bằng `WHERE employee_id IS NULL`, rồi đếm bằng `COUNT(*)`.

**Tưởng COUNT(DISTINCT) đếm cả NULL.** Ở bài B20, `SELECT DISTINCT department_id` trả về 6 dòng, trong đó có một dòng `NULL`. Nhưng `COUNT(DISTINCT department_id)` chỉ cho ra 5, vì nó không đếm `NULL`.

> **Trên các hệ khác.** MySQL cho phép viết `COUNT(DISTINCT a, b)` để đếm số tổ hợp khác nhau của hai cột. PostgreSQL, SQL Server và môi trường học không hỗ trợ cách viết này. Bạn sẽ học một cách đếm tổ hợp chạy được ở mọi nơi khi gặp subquery ở khóa Intermediate.

## Kết luận

Ba dạng của `COUNT` trả lời ba câu hỏi khác nhau:

- `COUNT(*)` đếm số dòng, bất kể giá trị;
- `COUNT(cột)` đếm số dòng mà cột có giá trị, bỏ qua `NULL`;
- `COUNT(DISTINCT cột)` đếm số giá trị khác nhau, cũng bỏ qua `NULL`;
- trước khi đếm, hãy tự hỏi: "mình đang đếm dòng, đếm giá trị có mặt, hay đếm số loại?".

## Quiz

### Câu 1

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

### Câu 2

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

### Câu 3

Câu hỏi "Có bao nhiêu khách hàng đã từng đặt hàng?" nên được viết thế nào?

- A. `SELECT COUNT(*) FROM orders;`
- B. `SELECT COUNT(customer_id) FROM orders;`
- C. `SELECT COUNT(DISTINCT customer_id) FROM orders;`
- D. `SELECT COUNT(*) FROM customers;`

**Đáp án: C.** A và B đếm số đơn (38). D đếm mọi khách hàng (15), kể cả người chưa mua. Chỉ C đếm số khách **khác nhau** có mặt trong bảng đơn hàng (11).

### Câu 4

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

### Câu 5

Bạn muốn đếm số **khách hàng có email**. Cách nào đúng?

- A. `SELECT COUNT(*) FROM customers;`
- B. `SELECT COUNT(email) FROM customers;`
- C. `SELECT COUNT(DISTINCT customer_id) FROM customers;`
- D. `SELECT COUNT(*) FROM customers WHERE email = NULL;`

**Đáp án: B.** `COUNT(email)` bỏ qua những khách có email `NULL`. A và C đếm mọi khách; D luôn cho 0 vì so sánh `= NULL` không bao giờ đúng.

## Thực hành

### Bài 1. Số nhân viên phụ trách đơn hàng

Có bao nhiêu nhân viên **khác nhau** đã từng phụ trách ít nhất một đơn hàng? Đặt tên cột kết quả là `so_nhan_vien_ban_hang`.

Gợi ý: thông tin nằm ở cột `employee_id` của bảng `orders`; một nhân viên phụ trách nhiều đơn, nên cần đếm giá trị khác nhau.

**Lời giải**

```sql
SELECT COUNT(DISTINCT employee_id) AS so_nhan_vien_ban_hang
FROM orders;
```

**Kết quả:**

| so_nhan_vien_ban_hang |
|---|
| 4 |

Có 4 nhân viên. Đơn online có `employee_id` là `NULL` không ảnh hưởng tới kết quả, vì `COUNT(DISTINCT ...)` không đếm `NULL`. Nếu bạn dùng `COUNT(employee_id)`, bạn sẽ nhận con số 29, là số đơn có nhân viên phụ trách.

### Bài 2. Số đơn đặt online

Có bao nhiêu đơn được đặt online, tức là không có nhân viên phụ trách? Đặt tên cột kết quả là `so_don_online`.

Gợi ý: đơn online có `employee_id IS NULL`; hãy nghĩ xem vì sao `COUNT(employee_id)` không dùng được ở đây.

**Lời giải**

```sql
SELECT COUNT(*) AS so_don_online
FROM orders
WHERE employee_id IS NULL;
```

**Kết quả:**

| so_don_online |
|---|
| 9 |

Có 9 đơn online. Một lỗi khá tinh vi là viết `SELECT COUNT(employee_id) FROM orders WHERE employee_id IS NULL`: bạn đã lọc đúng những dòng `NULL`, nhưng `COUNT(employee_id)` lại không đếm `NULL`, nên kết quả là 0.

### Bài 3. Hồ sơ liên lạc của khách hàng

Trong một câu lệnh, hãy tính tổng số khách (`so_khach`), số khách có email (`co_email`), số khách có số điện thoại (`co_sdt`) và số thành phố khác nhau (`so_thanh_pho`).

Gợi ý: bốn hàm `COUNT` trong cùng một `SELECT`, mỗi cột một cách đếm.

**Lời giải**

```sql
SELECT COUNT(*) AS so_khach,
       COUNT(email) AS co_email,
       COUNT(phone) AS co_sdt,
       COUNT(DISTINCT city) AS so_thanh_pho
FROM customers;
```

**Kết quả:**

| so_khach | co_email | co_sdt | so_thanh_pho |
|---|---|---|---|
| 15 | 12 | 12 | 6 |

Kết quả là 15 khách, 12 người có email, 12 người có số điện thoại, ở 6 thành phố. Nếu bạn dùng `COUNT(city)` cho cột cuối, bạn sẽ nhận 15, là số khách có thành phố, chứ không phải số thành phố khác nhau.
