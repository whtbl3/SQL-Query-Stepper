# SELECT: lấy cột và dòng

*4 phút đọc*

Bảng `employees` của cửa hàng có 9 cột: mã nhân viên, họ tên, email, số điện thoại, phòng ban, chức danh, lương, ngày vào làm, người quản lý. Một buổi sáng, trưởng phòng nhân sự nhờ bạn: "Cho chị danh sách họ tên, chức danh và lương của mọi người để chị mang đi họp." Đưa nguyên bảng 9 cột thì người đọc phải dò mãi mới thấy thứ mình cần. Điều chị ấy muốn là đúng ba cột, không hơn.

Câu lệnh `SELECT` sinh ra để làm đúng việc đó: lấy ra **phần dữ liệu bạn cần** từ một bảng. Đây cũng là câu lệnh bạn sẽ viết nhiều nhất trong suốt quá trình làm việc với SQL.

## Cấu trúc của câu lệnh SELECT

Ở dạng đơn giản nhất, câu lệnh `SELECT` gồm hai phần:

```sql
SELECT danh_sách_cột
FROM tên_bảng;
```

- Sau `SELECT` là **những cột** bạn muốn thấy trong kết quả.
- Sau `FROM` là **bảng** chứa dữ liệu.

Trả lời yêu cầu của trưởng phòng nhân sự chỉ mất một câu:

```sql
SELECT full_name, job_title, salary
FROM employees;
```

**Kết quả:**

| full_name | job_title | salary |
|---|---|---|
| Nguyễn Minh Quân | Giám đốc điều hành | 60000 |
| Trần Thu Hà | Trưởng phòng Kinh doanh | 35000 |
| Lê Hoàng Nam | Trưởng phòng Kỹ thuật | 38000 |
| Phạm Ngọc Lan | Trưởng phòng Marketing | 32000 |
| Võ Đức Thịnh | Trưởng kho | 25000 |
| Đặng Thị Mai | Nhân viên kinh doanh | 15000 |

*… và 11 dòng nữa*

Kết quả có đúng 3 cột theo thứ tự bạn viết. Nếu bạn viết `SELECT salary, full_name`, cột lương sẽ đứng trước cột tên: thứ tự cột trong kết quả **không phụ thuộc** vào thứ tự cột trong bảng.

## Lấy tất cả các cột

Đôi khi bạn muốn xem cả bảng, chẳng hạn khi lần đầu khám phá một bảng lạ. Thay vì liệt kê từng cột, hãy dùng dấu sao `*`:

```sql
SELECT * FROM departments;
```

**Kết quả:**

| department_id | department_name | location |
|---|---|---|
| 1 | Ban Giám đốc | Hà Nội |
| 2 | Kinh doanh | Hà Nội |
| 3 | Kỹ thuật | TP. Hồ Chí Minh |
| 4 | Marketing | TP. Hồ Chí Minh |
| 5 | Kho vận | Đà Nẵng |
| 6 | Pháp chế | Hà Nội |

`*` nghĩa là "tất cả các cột". Tiện thật, nhưng hãy dùng nó đúng lúc:

- `SELECT *` hợp với việc **xem nhanh**, khám phá dữ liệu.
- Trong truy vấn dùng lâu dài (báo cáo, ứng dụng), hãy **liệt kê cột cụ thể**. Người đọc biết ngay kết quả có gì, hệ thống không phải đọc những cột thừa, và kết quả không tự dưng thay đổi khi ai đó thêm cột mới vào bảng.

## Còn các dòng thì sao?

Bạn có thể đã để ý: kết quả ở trên có **tất cả** 17 nhân viên. `SELECT ... FROM ...` chọn **cột**, còn **dòng** thì lấy hết. Muốn chỉ lấy những dòng thỏa một điều kiện, chẳng hạn chỉ nhân viên phòng Kinh doanh, bạn sẽ dùng mệnh đề `WHERE` ở bài B06. Muốn giới hạn số dòng, chẳng hạn chỉ 5 dòng đầu, bạn sẽ dùng `LIMIT` ở bài B18.

## Câu lệnh được xử lý như thế nào?

Bạn viết `SELECT` trước, nhưng hệ thống lại bắt đầu từ `FROM`. Hãy xem câu lệnh của trưởng phòng nhân sự được xử lý theo từng bước. (Đây là thứ tự **logic** để dễ hiểu, không phải cách hệ thống thực thi thật bên trong.)

**Bước 1 – FROM employees.** Hệ thống xác định nguồn dữ liệu là bảng `employees`, gồm 17 dòng và 9 cột. Dưới đây là 4 dòng đầu:

**Kết quả:**

| employee_id | full_name | email | phone | department_id | job_title | salary | hire_date | manager_id |
|---|---|---|---|---|---|---|---|---|
| 1 | Nguyễn Minh Quân | quan.nguyen@shop.vn | 0903000001 | 1 | Giám đốc điều hành | 60000 | 2015-03-01 | NULL |
| 2 | Trần Thu Hà | ha.tran@shop.vn | 0903000002 | 2 | Trưởng phòng Kinh doanh | 35000 | 2016-06-15 | 1 |
| 3 | Lê Hoàng Nam | nam.le@shop.vn | 0903000003 | 3 | Trưởng phòng Kỹ thuật | 38000 | 2016-09-01 | 1 |
| 4 | Phạm Ngọc Lan | lan.pham@shop.vn | 0903000004 | 4 | Trưởng phòng Marketing | 32000 | 2018-02-12 | 1 |

*… và 13 dòng nữa*

**Bước 2 – SELECT full_name, job_title, salary.** Từ bảng đó, hệ thống chỉ giữ lại 3 cột theo đúng thứ tự bạn viết. Số dòng không thay đổi, vẫn là 17, vì `SELECT` chọn cột chứ không lọc dòng.

**Kết quả:**

| full_name | job_title | salary |
|---|---|---|
| Nguyễn Minh Quân | Giám đốc điều hành | 60000 |
| Trần Thu Hà | Trưởng phòng Kinh doanh | 35000 |
| Lê Hoàng Nam | Trưởng phòng Kỹ thuật | 38000 |
| Phạm Ngọc Lan | Trưởng phòng Marketing | 32000 |

*… và 13 dòng nữa*

## Viết câu lệnh dễ đọc

Vài quy ước nhỏ giúp câu lệnh của bạn dễ đọc hơn nhiều:

- **Từ khóa SQL không phân biệt hoa thường**: `select`, `Select` và `SELECT` như nhau. Khóa học viết hoa từ khóa để dễ phân biệt với tên bảng, tên cột.
- **Khoảng trắng và xuống dòng không làm thay đổi ý nghĩa.** Viết mỗi mệnh đề (`SELECT`, `FROM`) trên một dòng giúp câu lệnh dài vẫn dễ theo dõi.
- **Dấu chấm phẩy** `;` đánh dấu kết thúc câu lệnh.

## Hai lỗi hay gặp

**Quên dấu phẩy giữa hai cột.** Câu lệnh dưới đây trông như lấy hai cột, nhưng thực tế chỉ trả về **một** cột tên là `salary`, và cột đó lại chứa… họ tên nhân viên:

```sql
SELECT full_name salary
FROM employees;
```

**Kết quả:**

| salary |
|---|
| Nguyễn Minh Quân |
| Trần Thu Hà |
| Lê Hoàng Nam |

*… và 14 dòng nữa*

Vì sao? Khi hai tên đứng cạnh nhau, hệ thống hiểu tên thứ hai là **tên mới** đặt cho cột thứ nhất (bạn sẽ học cách đặt tên này ở bài sau). Câu lệnh không báo lỗi, nên cách phát hiện duy nhất là luôn liếc qua số cột và tên cột của kết quả.

**Gõ sai tên cột.** Tên cột phải viết đúng từng ký tự, kể cả dấu gạch dưới:

```sql
SELECT fullname
FROM employees;
```

**Lỗi**

```text
Binder Error: Referenced column "fullname" not found in FROM clause!
Candidate bindings: "full_name", "phone", "salary"
```

Đừng ngại thông báo lỗi: hãy đọc nó. Ở đây, hệ thống cho biết không có cột `fullname` và gợi ý các cột có tên gần giống, trong đó có `full_name`.

> **Trên các hệ khác.** Môi trường học chấp nhận một dấu phẩy thừa ngay trước `FROM` (ví dụ `SELECT full_name, salary, FROM employees`), nhưng MySQL, PostgreSQL và SQL Server đều báo lỗi cú pháp. Đừng để dấu phẩy thừa.

## Kết luận

`SELECT` là cách bạn "hỏi" database. Trong bài này, bạn đã biết:

- câu lệnh cơ bản có dạng `SELECT danh_sách_cột FROM tên_bảng;`;
- các cột trong kết quả xuất hiện theo đúng thứ tự bạn viết;
- `SELECT *` lấy mọi cột, hợp với việc khám phá; truy vấn dùng lâu dài nên liệt kê cột cụ thể;
- `SELECT` chọn cột, còn dòng thì lấy hết; lọc dòng là việc của `WHERE`;
- hệ thống xử lý `FROM` trước rồi mới tới `SELECT`;
- quên dấu phẩy không gây lỗi nhưng cho kết quả sai, còn gõ sai tên cột thì báo lỗi.

## Quiz

### Câu 1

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

### Câu 2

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

### Câu 3

Vì sao trong truy vấn dùng lâu dài nên liệt kê cột cụ thể thay vì dùng `SELECT *`?

- A. Vì `SELECT *` đôi khi trả về thiếu dòng
- B. Vì liệt kê cột giúp câu lệnh rõ ràng, chỉ lấy dữ liệu cần thiết và không bị ảnh hưởng khi bảng thêm cột
- C. Vì `SELECT *` chỉ dùng được với bảng nhỏ
- D. Vì `SELECT *` không chạy trên một số hệ quản trị

**Đáp án: B.** `SELECT *` vẫn đúng và chạy ở mọi nơi, nhưng kém rõ ràng và dễ lấy thừa dữ liệu.

### Câu 4

Hệ thống xử lý câu lệnh `SELECT full_name FROM employees;` theo thứ tự logic nào?

- A. `SELECT` trước, `FROM` sau
- B. `FROM` trước, `SELECT` sau
- C. Hai phần được xử lý cùng lúc
- D. Tùy độ dài câu lệnh

**Đáp án: B.** Hệ thống cần biết nguồn dữ liệu (`FROM`) trước, rồi mới chọn cột (`SELECT`).

### Câu 5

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

## Thực hành

### Bài 1. Bảng giá sản phẩm

Hiển thị tên và giá của tất cả sản phẩm, đúng thứ tự cột: `product_name`, `price`.

Gợi ý: câu lệnh cần 2 cột từ bảng `products`, cách nhau bằng dấu phẩy.

**Lời giải**

```sql
SELECT product_name, price
FROM products;
```

**Kết quả:**

| product_name | price |
|---|---|
| Áo thun nam basic | 150 |
| Áo sơ mi nữ | 320 |
| Áo khoác gió | 450 |
| Quần jean nam | 420 |
| Quần short thể thao | 180 |

*… và 15 dòng nữa*

Kết quả có 20 dòng. Nếu kết quả chỉ có một cột, hãy kiểm tra lại dấu phẩy giữa hai tên cột.

### Bài 2. Danh bạ khách hàng

Lập danh bạ khách hàng gồm 3 cột theo thứ tự: họ tên, số điện thoại, email.

Gợi ý: xem lại tên các cột của bảng `customers` ở bài B02. Cột họ tên của khách là `full_name`.

**Lời giải**

```sql
SELECT full_name, phone, email
FROM customers;
```

**Kết quả:**

| full_name | phone | email |
|---|---|---|
| Nguyễn Văn An | 0901234567 | an.nguyen@mail.vn |
| trần thị bình | 0912345678 | NULL |
|   Lê Văn Cường | NULL | cuong.le@mail.vn |
| PHẠM THỊ DUNG  | 0987654321 | Dung.Pham@Mail.vn |
| Hoàng  Minh Đức | 0978123456 | duc.hoang@mail.vn |

*… và 10 dòng nữa*

Một số khách chưa có số điện thoại hoặc email, nên bạn sẽ thấy vài ô `NULL`. Đó là dữ liệu thật của cửa hàng, không phải lỗi của câu lệnh.
