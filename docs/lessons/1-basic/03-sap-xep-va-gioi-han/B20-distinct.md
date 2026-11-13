# DISTINCT

*3 phút đọc*

Giám đốc hỏi: "Khách hàng của mình ở những thành phố nào?" Bạn lấy cột `city` của bảng `customers` và nhận về 15 dòng, trong đó Hà Nội xuất hiện năm lần, TP. Hồ Chí Minh ba lần. Điều giám đốc cần là một danh sách **không trùng lặp**, mỗi thành phố chỉ một lần.

Từ khóa `DISTINCT` làm đúng việc đó. Bài này cũng giúp bạn hiểu `DISTINCT` hoạt động ra sao khi có nhiều cột, khi gặp `NULL`, và nó đứng ở đâu trong thứ tự xử lý của câu lệnh.

## Loại dòng trùng lặp

Đặt `DISTINCT` ngay sau `SELECT`:

```sql
SELECT DISTINCT cột_1, cột_2, ...
FROM ...;
```

```sql
SELECT DISTINCT city
FROM customers
ORDER BY city;
```

**Kết quả:**

| city |
|---|
| Cần Thơ |
| Hà Nội |
| Hải Phòng |
| Nha Trang |
| TP. Hồ Chí Minh |
| Đà Nẵng |

15 dòng ban đầu thu gọn còn 6 thành phố.

## DISTINCT áp dụng cho cả dòng

Khi có nhiều cột, `DISTINCT` không loại trùng từng cột riêng lẻ, mà loại những dòng trùng **ở mọi cột**. Nói cách khác, nó giữ mỗi **tổ hợp** giá trị một lần:

```sql
SELECT DISTINCT status, payment_method
FROM orders
ORDER BY status, payment_method;
```

**Kết quả:**

| status | payment_method |
|---|---|
| cancelled | card |
| cancelled | cod |
| delivered | bank |
| delivered | card |
| delivered | cod |
| pending | bank |
| pending | card |
| pending | cod |
| shipping | card |
| shipping | cod |

Mỗi cặp (trạng thái, phương thức thanh toán) xuất hiện đúng một lần. Không có cách viết "chỉ distinct cột đầu tiên" với `DISTINCT`.

## DISTINCT và NULL

Khi loại trùng, các giá trị `NULL` được coi là **giống nhau**, nên chỉ còn lại một dòng `NULL`:

```sql
SELECT DISTINCT department_id
FROM employees
ORDER BY department_id;
```

**Kết quả:**

| department_id |
|---|
| 1 |
| 2 |
| 3 |
| 4 |
| 5 |
| NULL |

Kết quả có 5 mã phòng ban và một dòng `NULL` (thực tập sinh chưa có phòng ban).

> **Lưu ý.** Điều này khác với phép so sánh: ở bài B10, `NULL = NULL` cho ra `NULL`, tức là "không biết". `DISTINCT` là một trong số ít chỗ mà SQL coi các `NULL` là "cùng một nhóm".

## Câu lệnh được xử lý như thế nào?

Hãy xem câu lệnh tìm các phương thức thanh toán của những đơn bị hủy:

```sql
SELECT DISTINCT payment_method
FROM orders
WHERE status = 'cancelled'
ORDER BY payment_method;
```

**Bước 1 – FROM orders.** Hệ thống lấy toàn bộ 38 đơn hàng.

**Bước 2 – WHERE status = 'cancelled'.** Còn lại 4 đơn bị hủy.

**Kết quả:**

| order_id | status | payment_method |
|---|---|---|
| 6 | cancelled | cod |
| 12 | cancelled | card |
| 22 | cancelled | cod |
| 30 | cancelled | card |

**Bước 3 – SELECT payment_method.** Chỉ giữ cột `payment_method`. Lúc này vẫn còn 4 dòng, và có trùng lặp.

**Kết quả:**

| payment_method |
|---|
| cod |
| card |
| cod |
| card |

**Bước 4 – DISTINCT.** Các dòng giống nhau được gộp lại: còn 2 giá trị.

**Bước 5 – ORDER BY payment_method.** Sắp theo thứ tự chữ cái, `card` đứng trước `cod`.

**Kết quả:**

| payment_method |
|---|
| card |
| cod |

Thứ tự xử lý đầy đủ của chương này là `FROM` → `WHERE` → `SELECT` → `DISTINCT` → `ORDER BY` → `LIMIT`. `DISTINCT` cần các cột đã được tính ở `SELECT`, và phải chạy trước `ORDER BY` và `LIMIT`. Hệ quả: khi dùng `DISTINCT`, bạn chỉ nên sắp xếp theo các cột có trong `SELECT`.

## Những điều cần cẩn thận

**Thêm cột có thể khiến DISTINCT "mất tác dụng".** Câu `SELECT DISTINCT city, full_name FROM customers` vẫn trả về đủ 15 dòng, vì mỗi khách có một tên khác nhau, nên mọi tổ hợp (thành phố, tên) đều khác nhau:

```sql
SELECT DISTINCT city, full_name
FROM customers;
```

**Kết quả:**

| city | full_name |
|---|---|
| Hà Nội | Nguyễn Văn An |
| TP. Hồ Chí Minh | trần thị bình |
| Đà Nẵng |   Lê Văn Cường |

*… và 12 dòng nữa*

**Đừng dùng DISTINCT để "chữa cháy".** Nếu kết quả có những dòng trùng lặp ngoài dự kiến, nguyên nhân thường là một lỗi logic ở chỗ khác (bạn sẽ gặp loại lỗi này khi nối nhiều bảng ở khóa Intermediate). Thêm `DISTINCT` cho kết quả trông đẹp chỉ che giấu lỗi, không sửa được nó.

**Giá trị trông giống nhau chưa chắc đã giống nhau.** Với `DISTINCT`, `'Hà Nội'`, `'hà nội'` và `'Hà Nội '` (thừa khoảng trắng ở cuối) là ba giá trị khác nhau. Dữ liệu cần được chuẩn hóa trước khi loại trùng (bài B30).

> **Trên các hệ khác.** Môi trường học cho phép viết `SELECT DISTINCT city ... ORDER BY joined_date`, tức là sắp theo một cột không có trong `SELECT`. PostgreSQL và MySQL 8 (chế độ mặc định) báo lỗi câu này, vì sau khi gộp, một thành phố có nhiều ngày tham gia khác nhau, nên không biết lấy ngày nào để sắp. Hãy chỉ sắp theo các cột có trong `SELECT DISTINCT`.

## Kết luận

`DISTINCT` giúp bạn có những danh sách gọn gàng, không trùng lặp:

- `SELECT DISTINCT` loại các dòng trùng lặp khỏi kết quả;
- `DISTINCT` áp dụng cho cả dòng, tức là cho tổ hợp của mọi cột trong `SELECT`;
- các `NULL` được coi là giống nhau, nên chỉ còn một dòng `NULL`;
- thứ tự xử lý: `FROM` → `WHERE` → `SELECT` → `DISTINCT` → `ORDER BY` → `LIMIT`;
- dữ liệu chưa chuẩn hóa có thể khiến những giá trị "trông giống nhau" vẫn bị coi là khác nhau.

## Quiz

### Câu 1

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

### Câu 2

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

### Câu 3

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

### Câu 4

Trong thứ tự xử lý logic, `DISTINCT` nằm ở đâu?

- A. Trước `WHERE`
- B. Sau `SELECT`, trước `ORDER BY`
- C. Sau `ORDER BY`, trước `LIMIT`
- D. Sau `LIMIT`

**Đáp án: B.** `DISTINCT` cần các cột đã được tính ở `SELECT`; sau đó kết quả mới được sắp xếp và giới hạn.

### Câu 5

Câu `SELECT DISTINCT city, full_name FROM customers;` trả về bao nhiêu dòng?

- A. 6, vì có 6 thành phố
- B. 15, vì mỗi tổ hợp (thành phố, tên) đều khác nhau
- C. 1
- D. Báo lỗi vì `DISTINCT` chỉ dùng với một cột

**Đáp án: B.** `DISTINCT` loại trùng trên toàn bộ dòng; mỗi khách có tên khác nhau nên không có dòng nào trùng.

## Thực hành

### Bài 1. Tổ hợp trạng thái và thanh toán năm 2024

Liệt kê các tổ hợp (trạng thái, phương thức thanh toán) **khác nhau** đã xuất hiện ở các đơn đặt trong năm 2024, sắp theo trạng thái rồi theo phương thức thanh toán.

Gợi ý: lọc năm 2024 bằng `BETWEEN` trên `order_date`, rồi `SELECT DISTINCT` hai cột.

**Lời giải**

```sql
SELECT DISTINCT status, payment_method
FROM orders
WHERE order_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31'
ORDER BY status, payment_method;
```

**Kết quả:**

| status | payment_method |
|---|---|
| cancelled | card |
| cancelled | cod |
| delivered | bank |
| delivered | card |
| delivered | cod |

Năm 2024 chỉ có 5 tổ hợp, vì mọi đơn năm 2024 hoặc đã giao, hoặc đã bị hủy. Lưu ý rằng `DISTINCT` chỉ viết một lần, ngay sau `SELECT`, và áp dụng cho cả dòng; viết `SELECT DISTINCT status, DISTINCT payment_method` sẽ gây lỗi cú pháp.

### Bài 2. Các phòng ban đang có nhân viên

Liệt kê các mã phòng ban **đang có nhân viên**, không trùng lặp, sắp tăng dần. Không tính người chưa được phân phòng ban.

Gợi ý: lấy `department_id` không trùng từ `employees`, và loại dòng `NULL`.

**Lời giải**

```sql
SELECT DISTINCT department_id
FROM employees
WHERE department_id IS NOT NULL
ORDER BY department_id;
```

**Kết quả:**

| department_id |
|---|
| 1 |
| 2 |
| 3 |
| 4 |
| 5 |

Kết quả là các phòng 1 đến 5. Phòng 6 (Pháp chế) không xuất hiện vì chưa có nhân viên nào. Nếu bạn lấy dữ liệu từ bảng `departments`, bạn sẽ nhận cả phòng 6, nhưng đó là danh sách **mọi** phòng ban, không phải danh sách phòng ban **đang có người**.
