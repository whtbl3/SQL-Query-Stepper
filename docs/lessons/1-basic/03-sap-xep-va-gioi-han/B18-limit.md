# LIMIT

*3 phút đọc*

Trang chủ website chỉ hiện "3 sản phẩm đắt nhất". Báo cáo buổi sáng chỉ cần "5 đơn hàng mới nhất". Bạn không cần, và cũng không nên, lấy hết cả bảng rồi tự cắt bằng tay. Với bảng có hàng triệu dòng, việc đó vừa chậm vừa lãng phí.

Mệnh đề `LIMIT` giúp bạn chỉ lấy đúng số dòng cần thiết. Kết hợp với `ORDER BY`, nó trở thành công cụ "Top N" mà bạn sẽ dùng rất thường xuyên.

## Cú pháp

`LIMIT n` đứng ở **cuối cùng** của câu lệnh:

```sql
SELECT ...
FROM ...
WHERE ...
ORDER BY ...
LIMIT n;
```

`LIMIT n` giữ lại **n dòng đầu tiên** của kết quả. Thứ tự xử lý mở rộng thành `FROM` → `WHERE` → `SELECT` → `ORDER BY` → `LIMIT`: dữ liệu được lọc, tính toán, sắp xếp xong xuôi rồi mới bị cắt.

## Top N = ORDER BY + LIMIT

5 đơn hàng mới nhất:

```sql
SELECT order_id, order_date, status
FROM orders
ORDER BY order_date DESC
LIMIT 5;
```

**Kết quả:**

| order_id | order_date | status |
|---|---|---|
| 38 | 2025-12-28 | pending |
| 37 | 2025-12-22 | pending |
| 36 | 2025-12-18 | pending |
| 35 | 2025-12-05 | shipping |
| 34 | 2025-11-28 | shipping |

3 sản phẩm đắt nhất:

```sql
SELECT product_name, price
FROM products
WHERE price IS NOT NULL
ORDER BY price DESC
LIMIT 3;
```

**Kết quả:**

| product_name | price |
|---|---|
| Điện thoại Nova 5 Pro | 8990 |
| Điện thoại Nova 5 | 5990 |
| Đồng hồ thông minh Fit | 2490 |

Vì sao lại có `WHERE price IS NOT NULL`? Nhớ lại bài trước: trên PostgreSQL, `ORDER BY price DESC` đặt `NULL` lên đầu. Nếu không loại sản phẩm chưa có giá (hoặc ghi `NULLS LAST`), nó sẽ chiếm mất một chỗ trong top 3.

## LIMIT không có ORDER BY

`LIMIT 3` mà không có `ORDER BY` trả về 3 dòng **bất kỳ**. Câu lệnh vẫn chạy, nhưng "3 dòng đầu" không mang ý nghĩa gì, và có thể khác nhau giữa các lần chạy. Chỉ dùng cách này khi bạn muốn xem nhanh vài dòng mẫu của một bảng lạ.

## Câu lệnh được xử lý như thế nào?

Hãy xem câu lệnh tìm 3 sản phẩm đắt nhất được xử lý theo từng bước.

**Bước 1 – FROM products.** Hệ thống lấy 20 sản phẩm.

**Bước 2 – WHERE price IS NOT NULL.** "Áo len cổ lọ" chưa có giá bị loại, còn 19 sản phẩm.

**Bước 3 – SELECT product_name, price.** Hệ thống giữ hai cột.

**Bước 4 – ORDER BY price DESC.** Toàn bộ 19 dòng được sắp theo giá giảm dần. Dưới đây là 5 dòng đầu:

**Kết quả:**

| product_name | price |
|---|---|
| Điện thoại Nova 5 Pro | 8990 |
| Điện thoại Nova 5 | 5990 |
| Đồng hồ thông minh Fit | 2490 |
| Nồi chiên không dầu | 1890 |
| Tai nghe chụp tai Studio | 1290 |

*… và 14 dòng nữa*

**Bước 5 – LIMIT 3.** Chỉ 3 dòng đầu của kết quả đã sắp xếp được giữ lại.

**Kết quả:**

| product_name | price |
|---|---|
| Điện thoại Nova 5 Pro | 8990 |
| Điện thoại Nova 5 | 5990 |
| Đồng hồ thông minh Fit | 2490 |

## Khi LIMIT cắt ngang các dòng bằng nhau

"Cho tôi 5 nhân viên lương cao nhất":

```sql
SELECT full_name, salary
FROM employees
ORDER BY salary DESC
LIMIT 5;
```

**Kết quả:**

| full_name | salary |
|---|---|
| Nguyễn Minh Quân | 60000 |
| Lê Hoàng Nam | 38000 |
| Trần Thu Hà | 35000 |
| Phạm Ngọc Lan | 32000 |
| Đỗ Quang Huy | 28000 |

Có **hai** kỹ sư cùng lương 28000, nhưng chỉ còn **một** chỗ thứ năm. Ai được chọn là không xác định, và lần chạy sau có thể chọn người kia. Nếu bạn cần kết quả cố định, hãy thêm khóa phụ (`ORDER BY salary DESC, full_name`). Còn nếu muốn lấy **cả** những người đồng hạng, bạn sẽ cần đến kỹ thuật xếp hạng ở khóa Intermediate (bài I39).

> **Lưu ý.** `LIMIT` luôn là mệnh đề cuối cùng. Viết `LIMIT 3` trước `ORDER BY` sẽ gây lỗi cú pháp.

> **Trên các hệ khác.** `LIMIT n` chạy được trên MySQL, PostgreSQL, SQLite và môi trường học. SQL Server dùng `SELECT TOP 3 ...`. Chuẩn SQL quy định cách viết `FETCH FIRST 3 ROWS ONLY` đặt sau `ORDER BY`; cách này được PostgreSQL, Oracle (từ bản 12c), SQL Server (từ bản 2012, đi kèm `OFFSET`) và môi trường học hỗ trợ.

## Kết luận

`LIMIT` giúp kết quả gọn và đúng trọng tâm. Hãy nhớ:

- `LIMIT n` giữ n dòng đầu tiên và luôn đứng cuối câu lệnh;
- "Top N" là `ORDER BY` kết hợp `LIMIT`; không có `ORDER BY` thì n dòng đầu là n dòng bất kỳ;
- loại `NULL` (hoặc dùng `NULLS LAST`) để `NULL` không chiếm chỗ trong top;
- `LIMIT` có thể cắt ngang các dòng bằng nhau; thêm khóa phụ nếu cần kết quả cố định.

## Quiz

### Câu 1

Hai sản phẩm rẻ nhất cùng có giá 90: "Hộp đựng tai nghe" và "Cáp sạc USB-C". Kết quả gồm những sản phẩm nào?

```sql
SELECT product_name, price
FROM products
ORDER BY price
LIMIT 2;
```

- A. Chỉ "Hộp đựng tai nghe"
- B. "Hộp đựng tai nghe" và "Cáp sạc USB-C" (thứ tự giữa hai sản phẩm không được đảm bảo)
- C. "Áo len cổ lọ" và "Hộp đựng tai nghe"
- D. Hai sản phẩm bất kỳ

**Đáp án: B.** Hai sản phẩm giá 90 chiếm đúng hai chỗ. Trong môi trường học, sản phẩm chưa có giá nằm ở cuối khi sắp tăng dần nên C sai ở đây; nhưng trên MySQL, nơi `NULL` đứng đầu khi `ASC`, kết quả lại gồm "Áo len cổ lọ" và một trong hai sản phẩm giá 90.

**Kết quả:**

| product_name | price |
|---|---|
| Hộp đựng tai nghe | 90 |
| Cáp sạc USB-C | 90 |

### Câu 2

Phát biểu nào đúng về câu lệnh `SELECT * FROM orders LIMIT 3;`?

- A. Trả về 3 đơn hàng mới nhất
- B. Trả về 3 đơn hàng có mã nhỏ nhất
- C. Trả về 3 dòng bất kỳ, không đảm bảo là dòng nào
- D. Báo lỗi vì thiếu `ORDER BY`

**Đáp án: C.** Không có `ORDER BY` thì không có thứ tự, nên "3 dòng đầu" là 3 dòng bất kỳ. Câu lệnh vẫn hợp lệ.

### Câu 3

Trên một hệ đặt `NULL` lên đầu khi sắp `DESC` (như PostgreSQL), câu lệnh tìm sản phẩm đắt nhất trả về gì? Câu lệnh dưới đây dùng `NULLS FIRST` để mô phỏng hành vi đó trong môi trường học.

```sql
SELECT product_name, price
FROM products
ORDER BY price DESC NULLS FIRST
LIMIT 1;
```

- A. Điện thoại Nova 5 Pro (8990)
- B. Áo len cổ lọ (chưa có giá)
- C. Hộp đựng tai nghe (90)
- D. Không có dòng nào

**Đáp án: B.** `NULL` được đặt lên đầu nên chiếm luôn vị trí "đắt nhất". Đó là lý do nên thêm `WHERE price IS NOT NULL` hoặc `NULLS LAST` khi lấy top theo một cột có `NULL`.

**Kết quả:**

| product_name | price |
|---|---|
| Áo len cổ lọ | NULL |

### Câu 4

Năm đơn mới nhất là đơn 38, 37, 36, 35 (đặt trong tháng 12/2025) và đơn 34 (đặt ngày 28/11/2025). Dòng **cuối cùng** của kết quả là đơn nào?

```sql
SELECT order_id, order_date
FROM orders
ORDER BY order_date DESC
LIMIT 5;
```

- A. 38
- B. 35
- C. 34
- D. 33

**Đáp án: C.** Sắp ngày giảm dần, 5 dòng đầu là các đơn 38, 37, 36, 35, 34.

**Kết quả:**

| order_id | order_date |
|---|---|
| 38 | 2025-12-28 |
| 37 | 2025-12-22 |
| 36 | 2025-12-18 |
| 35 | 2025-12-05 |
| 34 | 2025-11-28 |

### Câu 5

Thứ tự xử lý nào đúng với một câu lệnh có `ORDER BY` và `LIMIT`?

- A. `LIMIT` trước, rồi `ORDER BY`
- B. `ORDER BY` trước, rồi `LIMIT`
- C. Hai mệnh đề được xử lý cùng lúc
- D. Tùy hệ quản trị

**Đáp án: B.** Kết quả được sắp xếp xong rồi mới bị cắt; nhờ vậy `ORDER BY` + `LIMIT` cho ra đúng "Top N".

## Thực hành

### Bài 1. Ba nhân viên thâm niên nhất

Tìm 3 nhân viên vào làm sớm nhất: `full_name`, `job_title`, `hire_date`, người vào sớm nhất trước.

Gợi ý: "sớm nhất" là `hire_date` nhỏ nhất; sắp tăng dần rồi lấy 3 dòng đầu.

**Lời giải**

```sql
SELECT full_name, job_title, hire_date
FROM employees
ORDER BY hire_date
LIMIT 3;
```

**Kết quả:**

| full_name | job_title | hire_date |
|---|---|---|
| Nguyễn Minh Quân | Giám đốc điều hành | 2015-03-01 |
| Trần Thu Hà | Trưởng phòng Kinh doanh | 2016-06-15 |
| Lê Hoàng Nam | Trưởng phòng Kỹ thuật | 2016-09-01 |

Nếu sắp `DESC`, bạn sẽ nhận về ba người vào làm **gần đây** nhất.

### Bài 2. Năm đơn đã giao giá trị lớn nhất

Tìm 5 đơn hàng **đã giao** có tổng tiền lớn nhất: `order_id`, `customer_id`, `total_amount`, lớn nhất trước.

Gợi ý: lọc trạng thái trước, rồi sắp xếp, rồi giới hạn.

**Lời giải**

```sql
SELECT order_id, customer_id, total_amount
FROM orders
WHERE status = 'delivered'
ORDER BY total_amount DESC
LIMIT 5;
```

**Kết quả:**

| order_id | customer_id | total_amount |
|---|---|---|
| 31 | 9 | 9110 |
| 10 | 8 | 8990 |
| 5 | 4 | 8050 |
| 16 | 6 | 6240 |
| 2 | 2 | 6110 |

Kết quả gồm các đơn 31, 10, 5, 16 và 2. Nếu quên lọc trạng thái, đơn 22 (8990) đã bị hủy sẽ chen vào danh sách.
