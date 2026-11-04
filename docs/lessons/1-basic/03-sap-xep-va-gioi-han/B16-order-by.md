# ORDER BY

*3 phút đọc*

"Ai lương cao nhất công ty?" "Cho tôi xem các sản phẩm rẻ nhất trước." "Đơn nào đặt lâu nhất mà chưa giao?" Cả ba câu hỏi đều cần đến một thao tác: **sắp xếp**.

Có thể bạn đã để ý rằng ở các bài trước, kết quả thường hiện ra theo thứ tự dữ liệu được nhập vào bảng. Nhưng đó chỉ là tình cờ. Một sự thật quan trọng mà nhiều người dùng SQL lâu năm vẫn quên: **database không hứa sẽ trả về các dòng theo bất kỳ thứ tự nào, trừ khi bạn yêu cầu**. Và cách để yêu cầu là mệnh đề `ORDER BY`.

## Sắp xếp tăng dần và giảm dần

`ORDER BY` đứng ở cuối câu lệnh, sau `WHERE`:

```sql
SELECT ...
FROM ...
WHERE ...
ORDER BY cột [ASC | DESC];
```

- `ASC` (ascending) sắp **tăng dần**. Đây là mặc định, nên bạn có thể không viết.
- `DESC` (descending) sắp **giảm dần**.

Với số, tăng dần là từ nhỏ đến lớn. Với ngày, là từ cũ đến mới. Với chuỗi, là theo thứ tự các ký tự (bạn sẽ thấy một điểm thú vị ở cuối bài).

Danh sách nhân viên theo lương, cao nhất trước:

```sql
SELECT full_name, salary
FROM employees
ORDER BY salary DESC;
```

**Kết quả:**

| full_name | salary |
|---|---|
| Nguyễn Minh Quân | 60000 |
| Lê Hoàng Nam | 38000 |
| Trần Thu Hà | 35000 |
| Phạm Ngọc Lan | 32000 |
| Đỗ Quang Huy | 28000 |
| Lý Thanh Tâm | 28000 |

*… và 11 dòng nữa*

Các đơn hàng đang chờ xử lý, đơn cũ nhất trước:

```sql
SELECT order_id, order_date
FROM orders
WHERE status = 'pending'
ORDER BY order_date;
```

**Kết quả:**

| order_id | order_date |
|---|---|
| 36 | 2025-12-18 |
| 37 | 2025-12-22 |
| 38 | 2025-12-28 |

## Sắp xếp theo cột không hiển thị

Bạn có thể sắp xếp theo một cột không xuất hiện trong kết quả. Ví dụ, danh sách tên nhân viên theo thâm niên, người vào làm sớm nhất đứng đầu:

```sql
SELECT full_name
FROM employees
ORDER BY hire_date;
```

**Kết quả:**

| full_name |
|---|
| Nguyễn Minh Quân |
| Trần Thu Hà |
| Lê Hoàng Nam |
| Võ Đức Thịnh |

*… và 13 dòng nữa*

## Sắp xếp theo alias

Còn nhớ ở bài B05, alias chưa dùng được trong `WHERE`? Với `ORDER BY` thì khác: bạn **dùng được** alias, vì việc sắp xếp diễn ra **sau** khi `SELECT` đã tính xong các cột.

```sql
SELECT product_name, price * stock AS gia_tri_ton
FROM products
ORDER BY gia_tri_ton DESC;
```

**Kết quả:**

| product_name | gia_tri_ton |
|---|---|
| Điện thoại Nova 5 | 149750 |
| Điện thoại Nova 5 Pro | 89900 |
| Ốp lưng điện thoại | 60000 |
| Tai nghe Bluetooth Q2 | 52000 |

*… và 16 dòng nữa*

Đây là chỗ duy nhất trong một câu `SELECT` cơ bản mà alias được dùng một cách chuẩn mực trên mọi hệ quản trị.

## Câu lệnh được xử lý như thế nào?

Lấy ví dụ danh sách đồ nhà bếp, giá cao nhất trước:

```sql
SELECT product_name, price
FROM products
WHERE category_id = 8
ORDER BY price DESC;
```

**Bước 1 – FROM products.** Hệ thống lấy toàn bộ 20 sản phẩm.

**Bước 2 – WHERE category_id = 8.** Còn lại 5 sản phẩm thuộc danh mục Nhà bếp. Lúc này các dòng vẫn chưa có thứ tự nào được đảm bảo.

**Kết quả:**

| product_id | product_name | category_id | price |
|---|---|---|---|
| 12 | Nồi chiên không dầu | 8 | 1890 |
| 13 | Bộ dao nhà bếp | 8 | 650 |
| 14 | Chảo chống dính 26cm | 8 | 320 |
| 15 | Máy xay sinh tố | 8 | 990 |
| 19 | Bình giữ nhiệt 500ml | 8 | 220 |

**Bước 3 – SELECT product_name, price.** Hệ thống giữ lại hai cột.

**Bước 4 – ORDER BY price DESC.** Cuối cùng, các dòng được sắp theo giá giảm dần, "Nồi chiên không dầu" (1890) lên đầu:

**Kết quả:**

| product_name | price |
|---|---|
| Nồi chiên không dầu | 1890 |
| Máy xay sinh tố | 990 |
| Bộ dao nhà bếp | 650 |
| Chảo chống dính 26cm | 320 |
| Bình giữ nhiệt 500ml | 220 |

Thứ tự xử lý mở rộng thành `FROM` → `WHERE` → `SELECT` → `ORDER BY`. Sắp xếp là một trong những việc làm sau cùng.

## Không có ORDER BY thì không có thứ tự

Nếu không có `ORDER BY`, hệ thống được phép trả các dòng theo bất kỳ thứ tự nào thuận tiện cho nó. Thứ tự đó có thể thay đổi khi dữ liệu lớn lên, khi có dòng bị xóa, hay khi hệ thống xử lý song song trên nhiều lõi máy tính. Vì vậy, **mọi kết quả cần thứ tự đều phải có `ORDER BY`**, kể cả khi bạn thấy kết quả "tự nhiên đã đúng thứ tự".

## Sắp xếp chuỗi tiếng Việt

Hãy thử sắp danh sách khách hàng theo tên. Trong kết quả, dấu · biểu thị một khoảng trắng:

```sql
SELECT full_name
FROM customers
ORDER BY full_name;
```

**Kết quả:**

| full_name |
|---|
| '··Lê·Văn·Cường' |
| 'Bùi·Thị·Hạnh' |
| 'Dương·Thị·Lan' |
| 'Hoàng··Minh·Đức' |
| 'Hồ·Văn·Phát' |
| 'Kiều·Thị·Quyên' |
| 'Lâm·Văn·Sơn' |
| 'Lý·Văn·Minh' |
| 'Nguyễn·Văn·An' |
| 'Ngô·Quốc·Khánh' |
| 'PHẠM·THỊ·DUNG·' |
| 'Trương·Thị·Ngân' |
| 'Vũ·Thị·Em' |
| 'trần·thị·bình' |
| 'Đỗ·Văn·Giang' |

*Dấu · biểu thị một khoảng trắng.*

Kết quả có vài điều lạ: "  Lê Văn Cường" lên đầu, còn "trần thị bình" và "Đỗ Văn Giang" xuống tận cuối. Lý do là môi trường học so sánh chuỗi theo **mã của từng ký tự**: khoảng trắng có mã nhỏ hơn mọi chữ cái, chữ hoa đứng trước chữ thường, và các chữ có dấu như "Đ" đứng sau toàn bộ chữ cái không dấu. Dữ liệu được làm sạch (bài B30) sẽ khắc phục được phần lớn những điều lạ này.

> **Trên các hệ khác.** Cách một hệ quản trị so sánh và sắp xếp chuỗi được gọi là **collation**. MySQL với collation mặc định sắp xếp không phân biệt hoa thường và dấu, nên "Đỗ" đứng gần "Dương". PostgreSQL phụ thuộc vào ngôn ngữ được chọn khi tạo database. Cách khai báo collation khác nhau giữa các hệ, nên khóa học không đi sâu vào phần này.

## Kết luận

`ORDER BY` giúp kết quả có thứ tự đúng như bạn muốn. Hãy nhớ:

- `ORDER BY cột` sắp tăng dần (mặc định `ASC`), `ORDER BY cột DESC` sắp giảm dần;
- có thể sắp theo cột không có trong `SELECT`, và theo alias;
- thứ tự xử lý: `FROM` → `WHERE` → `SELECT` → `ORDER BY`;
- không có `ORDER BY` thì thứ tự kết quả không được đảm bảo;
- chuỗi được sắp theo collation của hệ quản trị; trong môi trường học là theo mã ký tự.

## Quiz

### Câu 1

Nếu không ghi `ASC` hay `DESC`, câu `ORDER BY price` sắp xếp thế nào?

- A. Giảm dần
- B. Tăng dần
- C. Theo thứ tự lưu trong bảng
- D. Ngẫu nhiên

**Đáp án: B.** `ASC` (tăng dần) là mặc định.

### Câu 2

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

### Câu 3

Thứ tự xử lý logic nào đúng?

- A. `SELECT` → `FROM` → `WHERE` → `ORDER BY`
- B. `FROM` → `SELECT` → `WHERE` → `ORDER BY`
- C. `FROM` → `WHERE` → `SELECT` → `ORDER BY`
- D. `ORDER BY` → `FROM` → `WHERE` → `SELECT`

**Đáp án: C.** Lấy nguồn dữ liệu, lọc dòng, tính các cột, rồi mới sắp xếp. Vì `ORDER BY` đứng sau `SELECT` nên nó dùng được alias.

### Câu 4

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

### Câu 5

Phát biểu nào đúng?

- A. Kết quả không có `ORDER BY` luôn theo thứ tự khóa chính
- B. Kết quả không có `ORDER BY` có thể theo thứ tự bất kỳ
- C. `ORDER BY` không dùng được alias
- D. `ORDER BY` phải đứng trước `WHERE`

**Đáp án: B.** Thứ tự chỉ được đảm bảo khi có `ORDER BY`. Alias dùng được trong `ORDER BY` (C sai), và `ORDER BY` đứng sau `WHERE` (D sai).

## Thực hành

### Bài 1. Bảng lương từ cao xuống thấp

Hiển thị `full_name`, `job_title`, `salary` của mọi nhân viên, lương cao nhất trước.

Gợi ý: sắp xếp theo `salary`, chiều giảm dần.

**Lời giải**

```sql
SELECT full_name, job_title, salary
FROM employees
ORDER BY salary DESC;
```

**Kết quả:**

| full_name | job_title | salary |
|---|---|---|
| Nguyễn Minh Quân | Giám đốc điều hành | 60000 |
| Lê Hoàng Nam | Trưởng phòng Kỹ thuật | 38000 |
| Trần Thu Hà | Trưởng phòng Kinh doanh | 35000 |
| Phạm Ngọc Lan | Trưởng phòng Marketing | 32000 |
| Đỗ Quang Huy | Kỹ sư phần mềm | 28000 |
| Lý Thanh Tâm | Kỹ sư phần mềm | 28000 |

*… và 11 dòng nữa*

Có ba cặp nhân viên cùng lương (15000, 28000 và 11000). Với những cặp như vậy, thứ tự giữa hai người không được đảm bảo; bài sau sẽ chỉ bạn cách xếp họ theo một tiêu chí thứ hai.

### Bài 2. Hàng chờ xử lý của kho

Kho xử lý các đơn đang chờ (`pending`) hoặc đang giao (`shipping`) theo nguyên tắc "đến trước làm trước". Hiển thị `order_id`, `order_date`, `status`, đơn cũ nhất trước.

Gợi ý: lọc hai trạng thái bằng `IN`; "đơn cũ nhất trước" là ngày tăng dần.

**Lời giải**

```sql
SELECT order_id, order_date, status
FROM orders
WHERE status IN ('pending', 'shipping')
ORDER BY order_date;
```

**Kết quả:**

| order_id | order_date | status |
|---|---|---|
| 34 | 2025-11-28 | shipping |
| 35 | 2025-12-05 | shipping |
| 36 | 2025-12-18 | pending |
| 37 | 2025-12-22 | pending |
| 38 | 2025-12-28 | pending |

Đơn 34 đặt ngày 28/11/2025 đứng đầu hàng chờ. Lưu ý thứ tự viết các mệnh đề: `ORDER BY` luôn đứng sau `WHERE`; viết ngược lại sẽ gây lỗi cú pháp.
