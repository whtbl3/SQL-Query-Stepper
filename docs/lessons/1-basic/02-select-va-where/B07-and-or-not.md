# AND, OR, NOT

*3 phút đọc*

Câu hỏi ngoài đời hiếm khi chỉ có một điều kiện. "Cho tôi danh sách nhân viên phòng Kinh doanh **và** có lương từ 15 triệu." "Liệt kê khách ở Hà Nội **hoặc** Đà Nẵng." "Những đơn hàng **không** phải đã giao." Để diễn đạt những câu như vậy, SQL có ba toán tử logic: `AND`, `OR` và `NOT`.

Nghe đơn giản, nhưng ghép điều kiện sai là một trong những lỗi phổ biến nhất của người mới học SQL. Lý do rất đáng sợ: câu lệnh vẫn chạy bình thường, chỉ có kết quả là sai.

## AND: cả hai điều kiện đều đúng

`điều_kiện_1 AND điều_kiện_2` chỉ đúng khi **cả hai** điều kiện cùng đúng. Nhân viên phòng Kinh doanh (`department_id = 2`) **và** có lương từ 15000 trở lên:

```sql
SELECT full_name, department_id, salary
FROM employees
WHERE department_id = 2 AND salary >= 15000;
```

**Kết quả:**

| full_name | department_id | salary |
|---|---|---|
| Trần Thu Hà | 2 | 35000 |
| Đặng Thị Mai | 2 | 15000 |
| Bùi Văn Long | 2 | 15000 |
| Hoàng Anh Tuấn | 2 | 22000 |

Phòng Kinh doanh có 5 người, nhưng một người lương 13000 nên bị loại.

## OR: ít nhất một điều kiện đúng

`điều_kiện_1 OR điều_kiện_2` đúng khi **ít nhất một** trong hai điều kiện đúng. Khách hàng ở Hà Nội **hoặc** Đà Nẵng:

```sql
SELECT full_name, city
FROM customers
WHERE city = 'Hà Nội' OR city = 'Đà Nẵng';
```

**Kết quả:**

| full_name | city |
|---|---|
| Nguyễn Văn An | Hà Nội |
|   Lê Văn Cường | Đà Nẵng |
| PHẠM THỊ DUNG  | Hà Nội |
| Bùi Thị Hạnh | Hà Nội |
| Ngô Quốc Khánh | Đà Nẵng |
| Trương Thị Ngân | Hà Nội |
| Lâm Văn Sơn | Hà Nội |

> **Lưu ý.** Trong lời nói hằng ngày, ta hay nói "danh sách khách ở Hà Nội **và** Đà Nẵng". Nhưng trong SQL, đó là `OR`, vì không một khách nào ở cả hai thành phố cùng lúc.

## NOT: đảo ngược điều kiện

`NOT điều_kiện` đúng khi điều kiện **sai**, và ngược lại. Các đơn hàng **không** ở trạng thái đã giao:

```sql
SELECT order_id, status
FROM orders
WHERE NOT status = 'delivered';
```

**Kết quả:**

| order_id | status |
|---|---|
| 6 | cancelled |
| 12 | cancelled |
| 22 | cancelled |
| 30 | cancelled |
| 34 | shipping |
| 35 | shipping |
| 36 | pending |
| 37 | pending |
| 38 | pending |

`NOT status = 'delivered'` tương đương với `status <> 'delivered'`. Bạn có thể chọn cách viết nào mình thấy dễ đọc hơn.

## Bảng chân trị

Cách `AND`, `OR`, `NOT` kết hợp các giá trị đúng/sai được tóm tắt trong bảng sau:

| A | B | A AND B | A OR B | NOT A |
|---|---|---|---|---|
| TRUE | TRUE | TRUE | TRUE | FALSE |
| TRUE | FALSE | FALSE | TRUE | FALSE |
| FALSE | TRUE | FALSE | TRUE | TRUE |
| FALSE | FALSE | FALSE | FALSE | TRUE |

Khi dữ liệu có `NULL`, có thêm một giá trị thứ ba là "không biết". Bài B10 sẽ bổ sung bảng này cho trường hợp đó.

## Câu lệnh được xử lý như thế nào?

Hãy xem lại câu lệnh tìm nhân viên phòng Kinh doanh có lương từ 15000.

**Bước 1 – FROM employees.** Hệ thống lấy toàn bộ 17 nhân viên.

**Bước 2 – WHERE department_id = 2 AND salary >= 15000.** Với từng dòng, hệ thống tính **từng vế** của điều kiện, rồi ghép chúng bằng `AND`. Chỉ những dòng có cột `ca_hai` là `true` mới được giữ.

**Kết quả:**

| employee_id | full_name | department_id | salary | phong_2 | luong_tu_15000 | ca_hai |
|---|---|---|---|---|---|---|
| 1 | Nguyễn Minh Quân | 1 | 60000 | false | true | false |
| 2 | Trần Thu Hà | 2 | 35000 | true | true | true |
| 3 | Lê Hoàng Nam | 3 | 38000 | false | true | false |
| 4 | Phạm Ngọc Lan | 4 | 32000 | false | true | false |
| 5 | Võ Đức Thịnh | 5 | 25000 | false | true | false |
| 6 | Đặng Thị Mai | 2 | 15000 | true | true | true |
| 7 | Bùi Văn Long | 2 | 15000 | true | true | true |
| 8 | Hoàng Anh Tuấn | 2 | 22000 | true | true | true |
| 9 | Ngô Thị Hương | 2 | 13000 | true | false | false |
| 10 | Đỗ Quang Huy | 3 | 28000 | false | true | false |
| 11 | Lý Thanh Tâm | 3 | 28000 | false | true | false |
| 12 | Trịnh Bảo Ngọc | 3 | 20000 | false | true | false |
| 13 | Phan Gia Bảo | 4 | 18000 | false | true | false |
| 14 | Mai Thùy Linh | 4 | 17000 | false | true | false |
| 15 | Huỳnh Văn Phúc | 5 | 11000 | false | false | false |
| 16 | Châu Ngọc Ánh | 5 | 11000 | false | false | false |
| 17 | Tạ Minh Khoa | NULL | 6000 | NULL | false | false |

Hãy để ý nhân viên "Tạ Minh Khoa": nhân viên này chưa được phân phòng ban (`department_id` là `NULL`), nên vế `phong_2` không phải `true` cũng không phải `false`, mà là `NULL`, nghĩa là "không biết". Dòng này không được giữ. Bài B10 sẽ giải thích quy tắc này.

**Bước 3 – SELECT full_name, department_id, salary.** Còn lại 4 nhân viên với 3 cột cần hiển thị.

## Hai lỗi hay gặp

**Viết tắt điều kiện OR như văn nói.** "Thành phố là Hà Nội hoặc Đà Nẵng" nghe rất tự nhiên, nên nhiều người viết:

```sql
SELECT full_name, city
FROM customers
WHERE city = 'Hà Nội' OR 'Đà Nẵng';
```

**Lỗi**

```text
Conversion Error: Could not convert string 'Đà Nẵng' to BOOL
```

Hệ thống cố hiểu `'Đà Nẵng'` như một giá trị đúng/sai, và báo lỗi vì không thể. Trong SQL, **mỗi vế phải là một điều kiện đầy đủ**: `city = 'Hà Nội' OR city = 'Đà Nẵng'`. (Ở bài B09, bạn sẽ có một cách viết gọn hơn với `IN`.)

**Dùng AND khi ý là OR.** Câu lệnh dưới đây chạy được, nhưng luôn trả về 0 dòng, vì một khách không thể ở hai thành phố cùng lúc:

```sql
SELECT full_name, city
FROM customers
WHERE city = 'Hà Nội' AND city = 'Đà Nẵng';
```

**Kết quả:**

*(Không có dòng nào)*

| full_name | city |
|---|---|

## Kết luận

Ba toán tử logic giúp bạn diễn đạt những điều kiện phức tạp hơn. Hãy nhớ:

- `AND` đúng khi cả hai vế đều đúng;
- `OR` đúng khi ít nhất một vế đúng; một dòng thỏa cả hai vế vẫn chỉ xuất hiện một lần;
- `NOT` đảo ngược kết quả của điều kiện;
- mỗi vế của `AND`, `OR` phải là một điều kiện đầy đủ;
- "khách ở Hà Nội và Đà Nẵng" trong lời nói thường là `OR` trong SQL.

## Quiz

### Câu 1

Phòng Kỹ thuật (`department_id = 3`) có 4 nhân viên với lương 38000, 28000, 28000 và 20000. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT full_name
FROM employees
WHERE department_id = 3 AND salary > 25000;
```

- A. 1
- B. 2
- C. 3
- D. 4

**Đáp án: C.** Ba người lương 38000, 28000, 28000 thỏa cả hai điều kiện; người lương 20000 bị loại.

**Kết quả:**

| full_name |
|---|
| Lê Hoàng Nam |
| Đỗ Quang Huy |
| Lý Thanh Tâm |

### Câu 2

Có 2 sản phẩm giá dưới 100 (cùng giá 90, tồn kho 200 và 300) và 2 sản phẩm tồn kho trên 200 (tồn kho 300 và 500). Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT product_name, price, stock
FROM products
WHERE price < 100 OR stock > 200;
```

- A. 2
- B. 3
- C. 4
- D. 5

**Đáp án: B.** Sản phẩm giá 90 với tồn kho 300 thỏa **cả hai** điều kiện, nhưng chỉ xuất hiện **một lần**: 2 + 2 − 1 = 3.

**Kết quả:**

| product_name | price | stock |
|---|---|---|
| Hộp đựng tai nghe | 90 | 200 |
| Cáp sạc USB-C | 90 | 300 |
| Ốp lưng điện thoại | 120 | 500 |

### Câu 3

Điều kiện nào tương đương với `NOT payment_method = 'cod'`?

- A. `payment_method = NOT 'cod'`
- B. `payment_method <> 'cod'`
- C. `payment_method = 'card'`
- D. `NOT payment_method`

**Đáp án: B.** `NOT` đảo kết quả của phép so sánh. C chỉ đúng nếu cửa hàng có hai phương thức thanh toán, nhưng thực tế có ba: `cod`, `card`, `bank`.

### Câu 4

Câu lệnh sau cho kết quả gì?

```sql
SELECT full_name
FROM customers
WHERE city = 'Hà Nội' OR 'Đà Nẵng';
```

- A. 7 khách ở Hà Nội và Đà Nẵng
- B. 5 khách ở Hà Nội
- C. 0 dòng
- D. Thông báo lỗi

**Đáp án: D.** Vế sau của `OR` phải là một điều kiện. `'Đà Nẵng'` chỉ là một chuỗi, không thể chuyển thành đúng/sai.

**Lỗi**

```text
Conversion Error: Could not convert string 'Đà Nẵng' to BOOL
```

### Câu 5

Yêu cầu "liệt kê đơn hàng thanh toán bằng thẻ hoặc chuyển khoản" nên viết thế nào?

- A. `WHERE payment_method = 'card' AND payment_method = 'bank'`
- B. `WHERE payment_method = 'card' OR payment_method = 'bank'`
- C. `WHERE payment_method = 'card' OR 'bank'`
- D. `WHERE NOT payment_method = 'card'`

**Đáp án: B.** Một đơn chỉ có một phương thức thanh toán, nên A luôn rỗng; C báo lỗi; D lấy cả đơn chuyển khoản lẫn đơn trả khi nhận hàng.

## Thực hành

### Bài 1. Kỹ sư vào làm gần đây

Tìm nhân viên phòng Kỹ thuật (`department_id = 3`) vào làm từ ngày 01/01/2020 trở đi. Hiển thị `full_name`, `job_title`, `hire_date`.

Gợi ý: có hai điều kiện và cả hai đều phải đúng; điều kiện ngày viết dạng `hire_date >= DATE '2020-01-01'`.

**Lời giải**

```sql
SELECT full_name, job_title, hire_date
FROM employees
WHERE department_id = 3 AND hire_date >= DATE '2020-01-01';
```

**Kết quả:**

| full_name | job_title | hire_date |
|---|---|---|
| Lý Thanh Tâm | Kỹ sư phần mềm | 2021-05-17 |
| Trịnh Bảo Ngọc | Kỹ sư kiểm thử | 2022-09-05 |

Nếu dùng `OR`, bạn sẽ nhận về 11 dòng, gồm cả nhân viên phòng khác vào làm từ năm 2020 và các kỹ sư vào làm trước năm 2020.

### Bài 2. Đơn hàng chưa giao xong

Liệt kê các đơn hàng đang giao (`shipping`) hoặc chờ xử lý (`pending`): `order_id`, `customer_id`, `order_date`, `status`.

Gợi ý: một đơn chỉ có một trạng thái, nên cần "hoặc"; mỗi vế là một điều kiện đầy đủ trên cột `status`.

**Lời giải**

```sql
SELECT order_id, customer_id, order_date, status
FROM orders
WHERE status = 'shipping' OR status = 'pending';
```

**Kết quả:**

| order_id | customer_id | order_date | status |
|---|---|---|---|
| 34 | 3 | 2025-11-28 | shipping |
| 35 | 10 | 2025-12-05 | shipping |
| 36 | 4 | 2025-12-18 | pending |
| 37 | 7 | 2025-12-22 | pending |
| 38 | 6 | 2025-12-28 | pending |

Có 5 đơn. Viết `NOT (status = 'delivered' OR status = 'cancelled')` cũng cho cùng kết quả; dấu ngoặc trong cách viết đó quan trọng thế nào, bạn sẽ thấy ở bài tiếp theo.
