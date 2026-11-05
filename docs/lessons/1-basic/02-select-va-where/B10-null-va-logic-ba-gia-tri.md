# NULL và logic ba giá trị: vì sao `= NULL` không đúng

*4 phút đọc*

Kế toán hỏi bạn: "Cửa hàng có bao nhiêu sản phẩm có giá khác 150?" Bạn viết `WHERE price <> 150`, đếm kết quả, và trả lời: 18. Nhưng cửa hàng có 20 sản phẩm, và chỉ đúng một sản phẩm giá 150. Vậy sản phẩm thứ hai mươi đi đâu? Nó biến mất vì nó **chưa có giá**.

`NULL` là một trong những khái niệm dễ gây nhầm lẫn nhất trong SQL, và là nguồn gốc của rất nhiều con số sai mà không ai phát hiện. Hiểu rõ nó ngay từ bây giờ sẽ giúp bạn tránh được cả một lớp lỗi trong suốt quá trình làm việc với dữ liệu.

## NULL nghĩa là "không biết"

`NULL` đánh dấu một ô **không có giá trị**: số điện thoại chưa được cập nhật, sản phẩm chưa được định giá, đơn hàng chưa giao nên chưa có ngày giao.

Điều quan trọng là `NULL` **khác** số 0 và **khác** chuỗi rỗng `''`. Số 0 nghĩa là "đã biết, và giá trị là không". Chuỗi rỗng nghĩa là "đã biết, và nó trống". Còn `NULL` nghĩa là "không biết".

```sql
SELECT '' IS NULL AS chuoi_rong_la_null;
```

**Kết quả:**

| chuoi_rong_la_null |
|---|
| false |

## So sánh với NULL cho ra "không biết"

Nếu không biết giá của một sản phẩm, thì câu hỏi "giá có bằng 150 không?" cũng không có câu trả lời. Vì vậy, **mọi phép so sánh với `NULL` đều cho kết quả `NULL`**, kể cả khi so sánh `NULL` với chính nó:

```sql
SELECT 1 = 1 AS mot_bang_mot,
       NULL = 1 AS null_bang_mot,
       NULL = NULL AS null_bang_null,
       NULL <> 150 AS null_khac_150;
```

**Kết quả:**

| mot_bang_mot | null_bang_mot | null_bang_null | null_khac_150 |
|---|---|---|---|
| true | NULL | NULL | NULL |

Hai giá trị "không biết" có bằng nhau không? Cũng không biết.

## WHERE chỉ giữ những dòng TRUE

Đây là mảnh ghép quan trọng nhất: `WHERE` chỉ giữ những dòng có điều kiện **đúng** (`TRUE`). Dòng có điều kiện **sai** bị loại, và dòng có điều kiện **không biết** (`NULL`) **cũng bị loại**.

Hệ quả là câu lệnh `WHERE phone = NULL` **luôn** trả về 0 dòng: với mọi dòng, phép so sánh đều cho `NULL`. Câu lệnh không báo lỗi, nên rất khó phát hiện.

Cách đúng để tìm ô trống là dùng `IS NULL` và `IS NOT NULL`. Hai toán tử này luôn trả về `TRUE` hoặc `FALSE`, không bao giờ trả về "không biết":

```sql
SELECT full_name, phone
FROM employees
WHERE phone IS NULL;
```

**Kết quả:**

| full_name | phone |
|---|---|
| Ngô Thị Hương | NULL |
| Mai Thùy Linh | NULL |
| Châu Ngọc Ánh | NULL |
| Tạ Minh Khoa | NULL |

## Câu lệnh được xử lý như thế nào?

Hãy đặt hai cách viết cạnh nhau để thấy sự khác biệt.

**Bước 1 – FROM employees.** Hệ thống lấy toàn bộ 17 nhân viên.

**Bước 2 – WHERE.** Bảng dưới tính cả hai điều kiện trên từng dòng. Cột `bang_null` (`phone = NULL`) là `NULL` ở **mọi** dòng, nên nếu dùng nó, không dòng nào được giữ. Cột `is_null` (`phone IS NULL`) luôn là `true` hoặc `false`.

**Kết quả:**

| employee_id | full_name | phone | bang_null | is_null |
|---|---|---|---|---|
| 1 | Nguyễn Minh Quân | 0903000001 | NULL | false |
| 2 | Trần Thu Hà | 0903000002 | NULL | false |
| 3 | Lê Hoàng Nam | 0903000003 | NULL | false |
| 4 | Phạm Ngọc Lan | 0903000004 | NULL | false |
| 5 | Võ Đức Thịnh | 0903000005 | NULL | false |
| 6 | Đặng Thị Mai | 0903000006 | NULL | false |
| 7 | Bùi Văn Long | 0903000007 | NULL | false |
| 8 | Hoàng Anh Tuấn | 0903000008 | NULL | false |
| 9 | Ngô Thị Hương | NULL | NULL | true |
| 10 | Đỗ Quang Huy | 0903000010 | NULL | false |
| 11 | Lý Thanh Tâm | 0903000011 | NULL | false |
| 12 | Trịnh Bảo Ngọc | 0903000012 | NULL | false |
| 13 | Phan Gia Bảo | 0903000013 | NULL | false |
| 14 | Mai Thùy Linh | NULL | NULL | true |
| 15 | Huỳnh Văn Phúc | 0903000015 | NULL | false |
| 16 | Châu Ngọc Ánh | NULL | NULL | true |
| 17 | Tạ Minh Khoa | NULL | NULL | true |

**Bước 3 – SELECT full_name, phone.** Với `IS NULL`, có 4 dòng được giữ.

## Logic ba giá trị

![Bảng AND và OR với TRUE, FALSE và NULL: FALSE AND NULL là FALSE, TRUE OR NULL là TRUE, các ô còn lại có NULL thì ra NULL; WHERE chỉ giữ dòng có điều kiện là TRUE](images/basic-10/logic-ba-gia-tri.svg)

Khi có `NULL`, mỗi điều kiện có thể nhận **ba** giá trị: `TRUE`, `FALSE` hoặc `NULL`. Bảng chân trị ở bài B07 cần được mở rộng. Cách suy luận dễ nhớ: thay `NULL` bằng "có thể đúng, có thể sai", rồi hỏi xem kết quả có chắc chắn không.

| Biểu thức | Kết quả | Vì sao |
|---|---|---|
| `TRUE AND NULL` | `NULL` | kết quả phụ thuộc vào vế chưa biết |
| `FALSE AND NULL` | `FALSE` | một vế đã sai thì `AND` chắc chắn sai |
| `TRUE OR NULL` | `TRUE` | một vế đã đúng thì `OR` chắc chắn đúng |
| `FALSE OR NULL` | `NULL` | kết quả phụ thuộc vào vế chưa biết |
| `NOT NULL` | `NULL` | đảo "không biết" vẫn là "không biết" |

```sql
SELECT TRUE AND NULL AS t_and_n,
       FALSE AND NULL AS f_and_n,
       TRUE OR NULL AS t_or_n,
       FALSE OR NULL AS f_or_n,
       NOT NULL AS not_n;
```

**Kết quả:**

| t_and_n | f_and_n | t_or_n | f_or_n | not_n |
|---|---|---|---|---|
| NULL | false | true | NULL | NULL |

## Bí ẩn của sản phẩm thứ hai mươi

Giờ bạn đã có đủ công cụ để giải câu đố ở đầu bài:

```sql
SELECT product_name, price
FROM products
WHERE price <> 150;
```

**Kết quả:**

| product_name | price |
|---|---|
| Áo sơ mi nữ | 320 |
| Áo khoác gió | 450 |
| Quần jean nam | 420 |

*… và 15 dòng nữa*

Sản phẩm giá 150 bị loại vì điều kiện **sai**, điều đó đúng ý. Nhưng "Áo len cổ lọ" chưa có giá cũng bị loại, vì `NULL <> 150` là **không biết**. Nếu bạn muốn giữ cả sản phẩm chưa có giá, hãy nói rõ điều đó với hệ thống:

```sql
SELECT product_name, price
FROM products
WHERE price <> 150 OR price IS NULL;
```

**Kết quả:**

| product_name | price |
|---|---|
| Áo sơ mi nữ | 320 |
| Áo khoác gió | 450 |
| Quần jean nam | 420 |

*… và 16 dòng nữa*

Bài học rút ra: mỗi khi viết một điều kiện **phủ định** (`<>`, `NOT`, `NOT IN`), hãy tự hỏi: "cột này có `NULL` không, và tôi có muốn giữ những dòng đó không?"

> **Trên các hệ khác.** Oracle coi chuỗi rỗng `''` là `NULL`; các hệ khác như MySQL, PostgreSQL, SQL Server và môi trường học thì không. Chuẩn SQL còn có `a IS DISTINCT FROM b` để so sánh mà coi hai `NULL` là bằng nhau (có trên PostgreSQL và môi trường học); MySQL dùng toán tử riêng `<=>`. Trong khóa học, chúng ta dùng `IS NULL` kết hợp `OR` để chạy được ở mọi nơi.

## Kết luận

`NULL` không phải một giá trị, mà là sự **vắng mặt** của giá trị. Hãy nhớ:

- `NULL` nghĩa là "không biết", khác với 0 và chuỗi rỗng;
- mọi phép so sánh với `NULL`, kể cả `NULL = NULL`, đều cho `NULL`;
- `WHERE` chỉ giữ dòng `TRUE`, nên dòng có điều kiện `NULL` bị loại;
- tìm ô trống bằng `IS NULL` và `IS NOT NULL`, không bao giờ dùng `= NULL`;
- logic ba giá trị: `FALSE AND NULL` là `FALSE`, `TRUE OR NULL` là `TRUE`, còn lại thường là `NULL`;
- điều kiện phủ định (`<>`, `NOT`) bỏ sót những dòng `NULL`; muốn giữ chúng, thêm `OR cột IS NULL`.

## Quiz

### Câu 1

Câu lệnh sau trả về gì?

```sql
SELECT NULL = NULL AS kq;
```

- A. `true`
- B. `false`
- C. `NULL`
- D. Báo lỗi

**Đáp án: C.** Hai giá trị không biết có bằng nhau không? Không biết. So sánh với `NULL` luôn cho `NULL`.

**Kết quả:**

| kq |
|---|
| NULL |

### Câu 2

Có 4 nhân viên chưa có số điện thoại. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT full_name
FROM employees
WHERE phone = NULL;
```

- A. 0
- B. 4
- C. 13
- D. Báo lỗi

**Đáp án: A.** `phone = NULL` cho kết quả `NULL` với mọi dòng, và `WHERE` chỉ giữ dòng `TRUE`. Muốn tìm 4 nhân viên đó, phải viết `phone IS NULL`.

**Kết quả:**

*(Không có dòng nào)*

| full_name |
|---|

### Câu 3

Bảng `products` có 20 sản phẩm: 1 sản phẩm giá 150 và 1 sản phẩm chưa có giá. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT product_name
FROM products
WHERE price <> 150;
```

- A. 20
- B. 19
- C. 18
- D. 1

**Đáp án: C.** Sản phẩm giá 150 bị loại vì điều kiện sai; sản phẩm chưa có giá bị loại vì điều kiện là "không biết".

**Kết quả:**

| product_name |
|---|
| Áo sơ mi nữ |
| Áo khoác gió |
| Quần jean nam |

*… và 15 dòng nữa*

### Câu 4

Biểu thức nào cho kết quả `TRUE`?

- A. `NULL = NULL`
- B. `TRUE AND NULL`
- C. `TRUE OR NULL`
- D. `NOT NULL`

**Đáp án: C.** Một vế của `OR` đã đúng thì cả biểu thức chắc chắn đúng, bất kể vế kia. Ba biểu thức còn lại đều cho `NULL`.

### Câu 5

Phát biểu nào đúng về `NULL`?

- A. `NULL` bằng số 0
- B. `NULL` bằng chuỗi rỗng `''`
- C. `NULL` nghĩa là không có giá trị, khác với cả 0 và chuỗi rỗng
- D. `NULL` chỉ xuất hiện ở cột kiểu chuỗi

**Đáp án: C.** `NULL` có thể xuất hiện ở cột thuộc mọi kiểu dữ liệu, và luôn mang nghĩa "không biết".

## Thực hành

### Bài 1. Nhân viên chưa có số điện thoại

Phòng nhân sự cần bổ sung số điện thoại còn thiếu. Liệt kê `employee_id`, `full_name`, `email` của những nhân viên chưa có số điện thoại.

Gợi ý: "chưa có" nghĩa là ô `phone` không có giá trị; đừng dùng `= NULL`.

**Lời giải**

```sql
SELECT employee_id, full_name, email
FROM employees
WHERE phone IS NULL;
```

**Kết quả:**

| employee_id | full_name | email |
|---|---|---|
| 9 | Ngô Thị Hương | huong.ngo@shop.vn |
| 14 | Mai Thùy Linh | linh.mai@shop.vn |
| 16 | Châu Ngọc Ánh | NULL |
| 17 | Tạ Minh Khoa | khoa.ta@shop.vn |

Có 4 nhân viên. Nếu bạn viết `phone = ''`, kết quả cũng rỗng, vì ô trống trong dữ liệu là `NULL` chứ không phải chuỗi rỗng.

### Bài 2. Sản phẩm giá khác 150, kể cả chưa có giá

Liệt kê `product_id`, `product_name`, `price` của các sản phẩm **không** có giá 150, **bao gồm cả** sản phẩm chưa có giá.

Gợi ý: `price <> 150` một mình sẽ bỏ sót một sản phẩm. Hãy thêm một vế để giữ các dòng có giá `NULL`.

**Lời giải**

```sql
SELECT product_id, product_name, price
FROM products
WHERE price <> 150 OR price IS NULL;
```

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 2 | Áo sơ mi nữ | 320 |
| 3 | Áo khoác gió | 450 |
| 4 | Quần jean nam | 420 |
| 5 | Quần short thể thao | 180 |
| 6 | Điện thoại Nova 5 | 5990 |

*… và 14 dòng nữa*

Có 19 sản phẩm. Viết `NOT price = 150` thay cho `price <> 150` cũng không giúp gì: `NOT` của "không biết" vẫn là "không biết", và bạn vẫn chỉ nhận được 18 dòng.
