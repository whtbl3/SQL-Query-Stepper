# WHERE: lọc dữ liệu

*3 phút đọc*

Cửa hàng có 16 đơn hàng, nhưng sáng nay bộ phận chăm sóc khách hàng chỉ quan tâm đến những đơn **bị hủy**: họ muốn gọi lại cho từng khách để hỏi lý do. Ở bài trước, `SELECT` giúp bạn chọn **cột**. Giờ bạn cần chọn **dòng**: chỉ giữ lại những dòng thỏa một điều kiện. Đó là việc của mệnh đề `WHERE`, công cụ lọc dữ liệu mà bạn sẽ dùng nhiều không kém gì chính `SELECT`.

## Cú pháp của WHERE

`WHERE` đứng sau `FROM`, theo sau là một **điều kiện**:

```sql
SELECT cột, ...
FROM tên_bảng
WHERE điều_kiện;
```

Hệ thống kiểm tra điều kiện **trên từng dòng**. Dòng nào cho kết quả đúng (`TRUE`) thì được giữ lại, dòng nào sai thì bị loại.

Danh sách đơn bị hủy cho bộ phận chăm sóc khách hàng:

```sql
SELECT order_id, customer_id, order_date, total_amount
FROM orders
WHERE status = 'cancelled';
```

**Kết quả:**

| order_id | customer_id | order_date | total_amount |
|---|---|---|---|
| 6 | 5 | 2024-06-07 | 32 |
| 12 | 6 | 2025-02-14 | 899 |

Chỉ còn 2 trong số 16 đơn.

## Các toán tử so sánh

Điều kiện thường là một phép so sánh:

| Toán tử | Ý nghĩa | Ví dụ |
|---|---|---|
| `=` | bằng | `status = 'cancelled'` |
| `<>` hoặc `!=` | khác | `status <> 'delivered'` |
| `<`, `>` | nhỏ hơn, lớn hơn | `salary > 5000` |
| `<=`, `>=` | nhỏ hơn hoặc bằng, lớn hơn hoặc bằng | `stock <= 10` |

**So sánh số** theo giá trị. Nhân viên có lương trên 5000 đô la:

```sql
SELECT full_name, salary
FROM employees
WHERE salary > 5000;
```

**Kết quả:**

| full_name | salary |
|---|---|
| Grace Hopper | 12000 |
| Henry Ford | 7000 |
| Ada Lovelace | 7600 |
| Mia Wong | 6400 |
| Sam Patel | 5600 |

**So sánh chuỗi** đòi hỏi khớp **chính xác từng ký tự**, kể cả chữ hoa và chữ thường:

```sql
SELECT full_name, city
FROM customers
WHERE city = 'New York';
```

**Kết quả:**

| full_name | city |
|---|---|
| Alice Carter | New York |
| 'DANA·LEE·' | New York |
| Hannah Scott | New York |

**So sánh ngày** theo thời gian: ngày sau "lớn hơn" ngày trước. Các đơn đặt từ ngày 01/06/2025 trở đi:

```sql
SELECT order_id, order_date, status
FROM orders
WHERE order_date >= DATE '2025-06-01';
```

**Kết quả:**

| order_id | order_date | status |
|---|---|---|
| 14 | 2025-06-19 | delivered |
| 15 | 2025-11-28 | shipping |
| 16 | 2025-12-18 | pending |

## Câu lệnh được xử lý như thế nào?

Lấy ví dụ câu lệnh tìm nhân viên lương trên 5000.

**Bước 1 – FROM employees.** Hệ thống lấy toàn bộ 12 nhân viên.

**Bước 2 – WHERE salary > 5000.** Điều kiện được kiểm tra trên từng dòng. Cột `dieu_kien` dưới đây cho thấy kết quả kiểm tra của mỗi người; chỉ những dòng `true` được giữ lại.

**Kết quả:**

| employee_id | full_name | salary | dieu_kien |
|---|---|---|---|
| 1 | Grace Hopper | 12000 | true |
| 2 | Henry Ford | 7000 | true |
| 3 | Ada Lovelace | 7600 | true |
| 4 | Mia Wong | 6400 | true |
| 5 | Omar Haddad | 5000 | false |
| 6 | Lucy Grant | 3000 | false |
| 7 | Ben Ortiz | 3000 | false |
| 8 | Tom Baker | 4400 | false |
| 9 | Ivy Chen | 2600 | false |
| 10 | Sam Patel | 5600 | true |
| 11 | Nora Kim | 4000 | false |
| 12 | Leo Russo | 1200 | false |

**Bước 3 – SELECT full_name, salary.** Từ 5 dòng còn lại, hệ thống chỉ giữ hai cột cần hiển thị.

Thứ tự `FROM` → `WHERE` → `SELECT` mang lại hai hệ quả quan trọng.

**Thứ nhất, bạn có thể lọc theo cột không xuất hiện trong kết quả.** `WHERE` chạy trên bảng đầy đủ mọi cột, nên câu lệnh sau hoàn toàn hợp lệ dù `salary` không có trong `SELECT`:

```sql
SELECT full_name
FROM employees
WHERE salary > 5000;
```

**Kết quả:**

| full_name |
|---|
| Grace Hopper |
| Henry Ford |
| Ada Lovelace |

*… và 2 dòng nữa*

**Thứ hai, alias chưa tồn tại lúc WHERE chạy.** Alias được tạo ở bước `SELECT`, tức là **sau** `WHERE`. Muốn lọc theo một biểu thức, hãy viết lại biểu thức đó trong `WHERE`:

```sql
SELECT full_name, salary * 12 AS annual_salary
FROM employees
WHERE salary * 12 > 60000;
```

**Kết quả:**

| full_name | annual_salary |
|---|---|
| Grace Hopper | 144000 |
| Henry Ford | 84000 |
| Ada Lovelace | 91200 |
| Mia Wong | 76800 |
| Sam Patel | 67200 |

## Hai lỗi hay gặp

**Sai chữ hoa chữ thường khi so sánh chuỗi.** Dữ liệu ghi `'New York'`, nên điều kiện `'new york'` không khớp dòng nào. Câu lệnh không báo lỗi, chỉ lặng lẽ trả về 0 dòng:

```sql
SELECT full_name, city
FROM customers
WHERE city = 'new york';
```

**Kết quả:**

| full_name | city |
|---|---|
*(Không có dòng nào)*

| full_name | city |
|---|---|

Khi kết quả rỗng một cách bất ngờ, hãy kiểm tra lại cách viết giá trị trong dữ liệu. Bài B09 sẽ chỉ bạn cách so sánh không phân biệt hoa thường.

**Dùng alias trong WHERE.** Câu lệnh sau **chạy được** trong môi trường học, vì môi trường này "dễ tính" và tự hiểu alias:

```sql
SELECT full_name, salary * 12 AS annual_salary
FROM employees
WHERE annual_salary > 60000;
```

**Kết quả:**

| full_name | annual_salary |
|---|---|
| Grace Hopper | 144000 |
| Henry Ford | 84000 |
| Ada Lovelace | 91200 |

*… và 2 dòng nữa*

Nhưng trên MySQL, PostgreSQL hay SQL Server, nó báo lỗi vì `annual_salary` chưa tồn tại ở bước `WHERE`. Hãy tập thói quen viết lại biểu thức như ở phần trên; bài B44 sẽ giải thích thêm.

> **Trên các hệ khác.** Với cấu hình mặc định, MySQL so sánh chuỗi **không** phân biệt hoa thường (và cả dấu), nên `city = 'new york'` trên MySQL vẫn tìm ra 3 khách. PostgreSQL và môi trường học thì phân biệt. Đừng dựa vào hành vi không phân biệt hoa thường; hãy viết đúng giá trị như trong dữ liệu.

## Kết luận

`WHERE` là bộ lọc của câu lệnh `SELECT`. Bạn đã biết:

- `WHERE điều_kiện` giữ lại những dòng mà điều kiện cho kết quả đúng;
- các toán tử so sánh: `=`, `<>` (hoặc `!=`), `<`, `>`, `<=`, `>=`;
- số so sánh theo giá trị, ngày so sánh theo thời gian, chuỗi phải khớp chính xác từng ký tự;
- thứ tự xử lý là `FROM` → `WHERE` → `SELECT`, nên có thể lọc theo cột không hiển thị, nhưng không nên dùng alias trong `WHERE`.

## Quiz

### Câu 1

Điều kiện `WHERE salary > 5000` giữ những nhân viên nào trong bảng dưới đây?

| full_name | salary |
|---|---|
| Henry Ford | 7000 |
| Omar Haddad | 5000 |
| Lucy Grant | 3000 |
| Sam Patel | 5600 |

- A. Chỉ Henry Ford
- B. Henry Ford và Sam Patel
- C. Henry Ford, Omar Haddad và Sam Patel
- D. Cả bốn người

**Đáp án: B.** Chỉ 7000 và 5600 lớn hơn 5000. Omar Haddad lương đúng 5000 nên không thỏa `> 5000`; muốn giữ cả anh ấy thì dùng `>=`.

### Câu 2

Cột `city` của bảng `customers` ghi `'New York'`. Câu lệnh sau trả về gì?

```sql
SELECT full_name
FROM customers
WHERE city = 'new york';
```

- A. Các khách hàng ở New York
- B. 0 dòng
- C. Thông báo lỗi
- D. Tất cả khách hàng

**Đáp án: B.** So sánh chuỗi phân biệt hoa thường: `'new york'` không khớp `'New York'`. Đây không phải lỗi cú pháp nên hệ thống không báo lỗi, chỉ trả về kết quả rỗng.

### Câu 3

Vì sao có thể viết `WHERE salary > 5000` trong khi `SELECT` không có cột `salary`?

- A. Vì hệ thống tự thêm `salary` vào kết quả
- B. Vì `WHERE` được xử lý trước `SELECT`, trên bảng có đầy đủ các cột
- C. Vì `salary` là khóa chính
- D. Không thể; câu lệnh sẽ báo lỗi

**Đáp án: B.** `WHERE` chạy trên dữ liệu lấy từ `FROM`, nơi có mọi cột. Sau đó `SELECT` mới chọn cột để hiển thị.

### Câu 4

Theo chuẩn SQL, toán tử nào mang nghĩa "khác"?

- A. `<>`
- B. `=!`
- C. `><`
- D. `NOT=`

**Đáp án: A.** `<>` là toán tử chuẩn; `!=` cũng được hầu hết các hệ hỗ trợ.

### Câu 5

Bạn muốn lấy các đơn đặt **từ ngày 01/11/2025 trở đi**. Điều kiện nào đúng?

- A. `order_date > DATE '2025-11-01'`
- B. `order_date >= DATE '2025-11-01'`
- C. `order_date >= 2025-11-01`
- D. `order_date = '2025-11'`

**Đáp án: B.** "Từ ngày … trở đi" bao gồm cả ngày đó, nên dùng `>=`. C thiếu nháy nên `2025-11-01` bị hiểu là phép trừ số; D so sánh với một chuỗi không phải ngày.

## Thực hành

### Bài 1. Đơn hàng bị hủy

Liệt kê các đơn hàng có trạng thái `cancelled`, gồm các cột `order_id`, `customer_id`, `order_date`, `total_amount`.

Gợi ý: giá trị trạng thái là chuỗi, đặt trong nháy đơn và viết đúng chữ thường như trong dữ liệu.

**Lời giải**

```sql
SELECT order_id, customer_id, order_date, total_amount
FROM orders
WHERE status = 'cancelled';
```

Nếu bạn viết `'Cancelled'` (chữ C hoa), kết quả sẽ rỗng. Nếu quên nháy đơn (`status = cancelled`), hệ thống sẽ hiểu `cancelled` là tên một cột và báo lỗi.

### Bài 2. Đơn hàng cuối năm 2025

Liệt kê các đơn hàng đặt từ ngày 01/11/2025 trở đi: `order_id`, `order_date`, `status`, `total_amount`.

Gợi ý: so sánh cột `order_date` với một giá trị ngày viết dạng `DATE 'năm-tháng-ngày'`.

**Lời giải**

```sql
SELECT order_id, order_date, status, total_amount
FROM orders
WHERE order_date >= DATE '2025-11-01';
```

Có 2 đơn. Trong dữ liệu hiện tại không có đơn nào đặt đúng ngày 01/11/2025, nên dùng `>` cũng ra cùng kết quả; nhưng "từ ngày … trở đi" là `>=`, và câu lệnh đúng phải đúng với cả dữ liệu ngày mai.
