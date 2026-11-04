# WHERE: lọc dữ liệu

*3 phút đọc*

Cửa hàng có 38 đơn hàng, nhưng sáng nay bộ phận chăm sóc khách hàng chỉ quan tâm đến những đơn **bị hủy**: họ muốn gọi lại cho từng khách để hỏi lý do. Ở bài trước, `SELECT` giúp bạn chọn **cột**. Giờ bạn cần chọn **dòng**: chỉ giữ lại những dòng thỏa một điều kiện. Đó là việc của mệnh đề `WHERE`, công cụ lọc dữ liệu mà bạn sẽ dùng nhiều không kém gì chính `SELECT`.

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
| 6 | 5 | 2024-03-21 | 450 |
| 12 | 9 | 2024-07-19 | 1290 |
| 22 | 7 | 2025-04-04 | 8990 |
| 30 | 5 | 2025-09-27 | 990 |

Chỉ còn 4 trong số 38 đơn.

## Các toán tử so sánh

Điều kiện thường là một phép so sánh:

| Toán tử | Ý nghĩa | Ví dụ |
|---|---|---|
| `=` | bằng | `status = 'cancelled'` |
| `<>` hoặc `!=` | khác | `status <> 'delivered'` |
| `<`, `>` | nhỏ hơn, lớn hơn | `salary > 20000` |
| `<=`, `>=` | nhỏ hơn hoặc bằng, lớn hơn hoặc bằng | `stock <= 10` |

**So sánh số** theo giá trị. Nhân viên có lương trên 20 triệu đồng:

```sql
SELECT full_name, salary
FROM employees
WHERE salary > 20000;
```

**Kết quả:**

| full_name | salary |
|---|---|
| Nguyễn Minh Quân | 60000 |
| Trần Thu Hà | 35000 |
| Lê Hoàng Nam | 38000 |
| Phạm Ngọc Lan | 32000 |
| Võ Đức Thịnh | 25000 |
| Hoàng Anh Tuấn | 22000 |
| Đỗ Quang Huy | 28000 |
| Lý Thanh Tâm | 28000 |

**So sánh chuỗi** đòi hỏi khớp **chính xác từng ký tự**, kể cả chữ hoa, chữ thường và dấu tiếng Việt:

```sql
SELECT full_name, city
FROM customers
WHERE city = 'Hà Nội';
```

**Kết quả:**

| full_name | city |
|---|---|
| Nguyễn Văn An | Hà Nội |
| PHẠM THỊ DUNG  | Hà Nội |
| Bùi Thị Hạnh | Hà Nội |
| Trương Thị Ngân | Hà Nội |
| Lâm Văn Sơn | Hà Nội |

**So sánh ngày** theo thời gian: ngày sau "lớn hơn" ngày trước. Các đơn đặt từ ngày 01/12/2025 trở đi:

```sql
SELECT order_id, order_date, status
FROM orders
WHERE order_date >= DATE '2025-12-01';
```

**Kết quả:**

| order_id | order_date | status |
|---|---|---|
| 35 | 2025-12-05 | shipping |
| 36 | 2025-12-18 | pending |
| 37 | 2025-12-22 | pending |
| 38 | 2025-12-28 | pending |

## Câu lệnh được xử lý như thế nào?

Lấy ví dụ câu lệnh tìm nhân viên lương trên 20000.

**Bước 1 – FROM employees.** Hệ thống lấy toàn bộ 17 nhân viên.

**Bước 2 – WHERE salary > 20000.** Điều kiện được kiểm tra trên từng dòng. Cột `dieu_kien` dưới đây cho thấy kết quả kiểm tra của mỗi người; chỉ những dòng `true` được giữ lại.

**Kết quả:**

| employee_id | full_name | salary | dieu_kien |
|---|---|---|---|
| 1 | Nguyễn Minh Quân | 60000 | true |
| 2 | Trần Thu Hà | 35000 | true |
| 3 | Lê Hoàng Nam | 38000 | true |
| 4 | Phạm Ngọc Lan | 32000 | true |
| 5 | Võ Đức Thịnh | 25000 | true |
| 6 | Đặng Thị Mai | 15000 | false |
| 7 | Bùi Văn Long | 15000 | false |
| 8 | Hoàng Anh Tuấn | 22000 | true |
| 9 | Ngô Thị Hương | 13000 | false |
| 10 | Đỗ Quang Huy | 28000 | true |
| 11 | Lý Thanh Tâm | 28000 | true |
| 12 | Trịnh Bảo Ngọc | 20000 | false |
| 13 | Phan Gia Bảo | 18000 | false |
| 14 | Mai Thùy Linh | 17000 | false |
| 15 | Huỳnh Văn Phúc | 11000 | false |
| 16 | Châu Ngọc Ánh | 11000 | false |
| 17 | Tạ Minh Khoa | 6000 | false |

**Bước 3 – SELECT full_name, salary.** Từ 8 dòng còn lại, hệ thống chỉ giữ hai cột cần hiển thị.

Thứ tự `FROM` → `WHERE` → `SELECT` mang lại hai hệ quả quan trọng.

**Thứ nhất, bạn có thể lọc theo cột không xuất hiện trong kết quả.** `WHERE` chạy trên bảng đầy đủ mọi cột, nên câu lệnh sau hoàn toàn hợp lệ dù `salary` không có trong `SELECT`:

```sql
SELECT full_name
FROM employees
WHERE salary > 20000;
```

**Kết quả:**

| full_name |
|---|
| Nguyễn Minh Quân |
| Trần Thu Hà |
| Lê Hoàng Nam |

*… và 5 dòng nữa*

**Thứ hai, alias chưa tồn tại lúc WHERE chạy.** Alias được tạo ở bước `SELECT`, tức là **sau** `WHERE`. Muốn lọc theo một biểu thức, hãy viết lại biểu thức đó trong `WHERE`:

```sql
SELECT full_name, salary * 12 AS luong_nam
FROM employees
WHERE salary * 12 > 300000;
```

**Kết quả:**

| full_name | luong_nam |
|---|---|
| Nguyễn Minh Quân | 720000 |
| Trần Thu Hà | 420000 |
| Lê Hoàng Nam | 456000 |
| Phạm Ngọc Lan | 384000 |
| Đỗ Quang Huy | 336000 |
| Lý Thanh Tâm | 336000 |

## Hai lỗi hay gặp

**Sai chữ hoa chữ thường khi so sánh chuỗi.** Dữ liệu ghi `'Hà Nội'`, nên điều kiện `'hà nội'` không khớp dòng nào. Câu lệnh không báo lỗi, chỉ lặng lẽ trả về 0 dòng:

```sql
SELECT full_name, city
FROM customers
WHERE city = 'hà nội';
```

**Kết quả:**

*(Không có dòng nào)*

| full_name | city |
|---|---|

Khi kết quả rỗng một cách bất ngờ, hãy kiểm tra lại cách viết giá trị trong dữ liệu. Bài B09 sẽ chỉ bạn cách so sánh không phân biệt hoa thường.

**Dùng alias trong WHERE.** Câu lệnh sau **chạy được** trong môi trường học, vì môi trường này "dễ tính" và tự hiểu alias:

```sql
SELECT full_name, salary * 12 AS luong_nam
FROM employees
WHERE luong_nam > 300000;
```

**Kết quả:**

| full_name | luong_nam |
|---|---|
| Nguyễn Minh Quân | 720000 |
| Trần Thu Hà | 420000 |
| Lê Hoàng Nam | 456000 |

*… và 3 dòng nữa*

Nhưng trên MySQL, PostgreSQL hay SQL Server, nó báo lỗi vì `luong_nam` chưa tồn tại ở bước `WHERE`. Hãy tập thói quen viết lại biểu thức như ở phần trên; bài B44 sẽ giải thích thêm.

> **Trên các hệ khác.** Với cấu hình mặc định, MySQL so sánh chuỗi **không** phân biệt hoa thường (và cả dấu), nên `city = 'hà nội'` trên MySQL vẫn tìm ra 5 khách. PostgreSQL và môi trường học thì phân biệt. Đừng dựa vào hành vi không phân biệt hoa thường; hãy viết đúng giá trị như trong dữ liệu.

## Kết luận

`WHERE` là bộ lọc của câu lệnh `SELECT`. Bạn đã biết:

- `WHERE điều_kiện` giữ lại những dòng mà điều kiện cho kết quả đúng;
- các toán tử so sánh: `=`, `<>` (hoặc `!=`), `<`, `>`, `<=`, `>=`;
- số so sánh theo giá trị, ngày so sánh theo thời gian, chuỗi phải khớp chính xác từng ký tự;
- thứ tự xử lý là `FROM` → `WHERE` → `SELECT`, nên có thể lọc theo cột không hiển thị, nhưng không nên dùng alias trong `WHERE`.

## Quiz

### Câu 1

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

### Câu 2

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

### Câu 3

Vì sao có thể viết `WHERE salary > 20000` trong khi `SELECT` không có cột `salary`?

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

**Kết quả:**

| order_id | customer_id | order_date | total_amount |
|---|---|---|---|
| 6 | 5 | 2024-03-21 | 450 |
| 12 | 9 | 2024-07-19 | 1290 |
| 22 | 7 | 2025-04-04 | 8990 |
| 30 | 5 | 2025-09-27 | 990 |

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

**Kết quả:**

| order_id | order_date | status | total_amount |
|---|---|---|---|
| 32 | 2025-11-11 | delivered | 1940 |
| 33 | 2025-11-11 | delivered | 2880 |
| 34 | 2025-11-28 | shipping | 600 |
| 35 | 2025-12-05 | shipping | 5990 |
| 36 | 2025-12-18 | pending | 660 |
| 37 | 2025-12-22 | pending | 150 |
| 38 | 2025-12-28 | pending | 770 |

Có 7 đơn. Trong dữ liệu hiện tại không có đơn nào đặt đúng ngày 01/11/2025, nên dùng `>` cũng ra cùng kết quả; nhưng "từ ngày … trở đi" là `>=`, và câu lệnh đúng phải đúng với cả dữ liệu ngày mai.
