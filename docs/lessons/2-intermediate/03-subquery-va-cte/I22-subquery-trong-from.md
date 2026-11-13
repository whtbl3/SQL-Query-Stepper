# Subquery trong FROM

*4 phút đọc*

Đội marketing hỏi một câu tưởng như rất đơn giản: "Trung bình mỗi khách hàng đã chi bao nhiêu tiền?" Bạn suy nghĩ một chút và nhận ra câu hỏi này cần **hai lần** tổng hợp: trước hết cộng tiền của từng khách (`SUM` theo khách), rồi lấy trung bình của những con số tổng đó (`AVG`).

Bạn thử viết gộp cả hai vào một chỗ:

```sql
SELECT AVG(SUM(total_amount))
FROM orders
WHERE status = 'delivered'
GROUP BY customer_id;
```

**Lỗi**

```text
Binder Error: aggregate function calls cannot be nested
```

Câu lệnh báo lỗi: không được lồng một hàm tổng hợp vào trong một hàm tổng hợp khác. Mỗi câu `SELECT` chỉ có một lần nhóm và tổng hợp. Muốn tổng hợp hai lần, bạn cần **hai** câu `SELECT`, và câu thứ hai phải đọc kết quả của câu thứ nhất như đọc một bảng. Đó chính là truy vấn con trong `FROM`.

## Kết quả của một câu lệnh cũng là một bảng

Mọi câu `SELECT` đều trả về một bảng: có cột, có dòng. Vì vậy, bạn có thể đặt cả một câu `SELECT` vào chỗ của tên bảng trong `FROM`, và truy vấn ngoài sẽ đọc kết quả đó như đọc một bảng bình thường. Bảng tạm thời này thường được gọi là **bảng dẫn xuất** (derived table).

Bước một, tổng tiền các đơn đã giao của từng khách:

```sql
SELECT customer_id, SUM(total_amount) AS tong_tien
FROM orders
WHERE status = 'delivered'
GROUP BY customer_id
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | tong_tien |
|---|---|
| 1 | 5890 |
| 2 | 7870 |
| 3 | 3620 |
| 4 | 9910 |
| 5 | 990 |

*… và 6 dòng nữa*

Bước hai, đặt câu lệnh trên vào `FROM`, đặt tên cho nó, rồi lấy trung bình cột `tong_tien`:

```sql
SELECT ROUND(AVG(tong_tien), 1) AS chi_tieu_tb,
       COUNT(*) AS so_khach
FROM (
    SELECT customer_id, SUM(total_amount) AS tong_tien
    FROM orders
    WHERE status = 'delivered'
    GROUP BY customer_id
) chi_tieu;
```

**Kết quả:**

| chi_tieu_tb | so_khach |
|---|---|
| 6401.8 | 11 |

Trung bình mỗi khách đã chi khoảng 6,4 triệu đồng, tính trên 11 khách có đơn đã giao. Truy vấn ngoài chỉ nhìn thấy bảng `chi_tieu` với hai cột `customer_id` và `tong_tien`; nó không cần biết bảng đó được tạo ra như thế nào.

Có ba điều cần nhớ khi viết truy vấn con trong `FROM`:

- **Luôn đặt tên** cho bảng dẫn xuất, như `chi_tieu` ở trên. Truy vấn ngoài dùng tên này để gọi các cột của nó.
- **Đặt alias cho mọi cột tính toán** trong truy vấn con, như `tong_tien`. Đó là tên duy nhất để truy vấn ngoài gọi đến cột này.
- **Không cần `ORDER BY` bên trong.** Thứ tự dòng của bảng dẫn xuất không có ý nghĩa với truy vấn ngoài; nếu cần sắp xếp, hãy sắp ở truy vấn ngoài cùng.

> **Trên các hệ khác.** Môi trường học và các phiên bản PostgreSQL mới cho phép bỏ tên bảng dẫn xuất, nhưng MySQL và các phiên bản PostgreSQL cũ thì báo lỗi, kiểu như "mọi bảng dẫn xuất phải có alias". Hãy luôn đặt tên để câu lệnh chạy được ở mọi nơi.

## Câu lệnh được xử lý như thế nào?

Hãy đi qua câu lệnh tính chi tiêu trung bình:

```sql
SELECT ROUND(AVG(tong_tien), 1) AS chi_tieu_tb,
       COUNT(*) AS so_khach
FROM (
    SELECT customer_id, SUM(total_amount) AS tong_tien
    FROM orders
    WHERE status = 'delivered'
    GROUP BY customer_id
) chi_tieu;
```

**Bước 1 – Truy vấn con trong FROM.** Hệ thống chạy truy vấn con trước, đi qua đủ các bước quen thuộc: `FROM orders`, `WHERE`, `GROUP BY`, `SELECT`. Kết quả là bảng `chi_tieu` có 11 dòng, mỗi khách một dòng.

**Kết quả:**

| customer_id | tong_tien |
|---|---|
| 1 | 5890 |
| 2 | 7870 |
| 3 | 3620 |
| 4 | 9910 |

*… và 7 dòng nữa*

**Bước 2 – FROM chi_tieu.** Truy vấn ngoài nhận bảng `chi_tieu` làm dữ liệu đầu vào, giống như nhận một bảng có sẵn trong database.

**Bước 3 – SELECT AVG(tong_tien), COUNT(*).** Không có `GROUP BY`, nên cả 11 dòng tạo thành một nhóm duy nhất. `AVG(tong_tien)` lấy trung bình của 11 con số tổng, còn `COUNT(*)` đếm 11 khách.

**Kết quả:**

| chi_tieu_tb | so_khach |
|---|---|
| 6401.8 | 11 |

Hãy để ý con số 6401.8 **không** phải là giá trị trung bình của một đơn hàng. Trung bình một đơn đã giao là khoảng 2428, vì mỗi khách có nhiều đơn. Hai câu hỏi "trung bình mỗi đơn" và "trung bình mỗi khách" nghe giống nhau nhưng cho ra hai con số rất khác nhau, và chỉ câu thứ hai cần đến truy vấn con.

## Nối bảng dẫn xuất với bảng khác

Bảng dẫn xuất không chỉ dùng để tổng hợp tiếp. Bạn còn có thể `JOIN` nó với bảng khác, như với một bảng bình thường. Chẳng hạn, những ai có lương cao hơn mức trung bình của **chính phòng mình**? Đầu tiên tính lương trung bình của từng phòng trong một bảng dẫn xuất, rồi nối nó với `employees` theo mã phòng:

```sql
SELECT e.full_name, e.department_id, e.salary,
       ROUND(pb.luong_tb_phong, 0) AS luong_tb_phong
FROM employees e
JOIN (
    SELECT department_id, AVG(salary) AS luong_tb_phong
    FROM employees
    GROUP BY department_id
) pb ON pb.department_id = e.department_id
WHERE e.salary > pb.luong_tb_phong
ORDER BY e.department_id, e.salary DESC;
```

**Kết quả:**

| full_name | department_id | salary | luong_tb_phong |
|---|---|---|---|
| Trần Thu Hà | 2 | 35000 | 20000.0 |
| Hoàng Anh Tuấn | 2 | 22000 | 20000.0 |
| Lê Hoàng Nam | 3 | 38000 | 28500.0 |
| Phạm Ngọc Lan | 4 | 32000 | 22333.0 |
| Võ Đức Thịnh | 5 | 25000 | 15667.0 |

Có năm người. Phòng nào cũng có ít nhất một người lương cao hơn mức trung bình của phòng, trừ Ban Giám đốc, nơi chỉ có một người và lương của người đó đúng bằng mức trung bình. Thực tập sinh không xuất hiện, vì `department_id` của người này là `NULL` và không nối được với dòng nào. Sau khi nối, mỗi nhân viên có thêm cột `luong_tb_phong` ngay trên dòng của mình, nên `WHERE` có thể so sánh hai cột như mọi phép so sánh bình thường.

Mẫu "tổng hợp trước trong một bảng dẫn xuất, rồi nối vào" rất quan trọng. Ở bài I30, bạn sẽ dùng chính mẫu này để sửa cái bẫy nhân dòng của bài I09.

## Đếm kết quả của một câu lệnh khác

Truy vấn con trong `FROM` còn giúp bạn trả lời những câu hỏi "có bao nhiêu" về kết quả của một câu lệnh bất kỳ, kể cả câu lệnh có toán tử tập hợp. Ở bài I15, bạn đã tìm các thành phố có khách hàng hoặc nhà cung cấp. Có bao nhiêu thành phố như vậy?

```sql
SELECT COUNT(*) AS so_thanh_pho
FROM (
    SELECT city FROM customers
    UNION
    SELECT city FROM suppliers
) tp;
```

**Kết quả:**

| so_thanh_pho |
|---|
| 7 |

## Kết luận

Truy vấn con trong `FROM` cho phép bạn xử lý dữ liệu theo nhiều tầng:

- kết quả của một câu `SELECT` là một bảng, nên có thể đặt vào chỗ của tên bảng trong `FROM`;
- truy vấn con chạy trước, tạo ra một bảng dẫn xuất; truy vấn ngoài đọc bảng đó như một bảng bình thường;
- luôn đặt tên cho bảng dẫn xuất và alias cho mọi cột tính toán bên trong nó;
- dùng khi cần tổng hợp hai lần, như "trung bình của các tổng", vì không thể lồng hàm tổng hợp;
- bảng dẫn xuất có thể được `JOIN` với bảng khác: tổng hợp trước, rồi nối vào để so sánh từng dòng với số liệu của nhóm.

## Quiz

### Câu 1

Vì sao câu lệnh sau báo lỗi?

```sql
SELECT MAX(COUNT(*))
FROM orders
GROUP BY customer_id;
```

- A. Vì `COUNT(*)` không dùng được với `GROUP BY`
- B. Vì không được lồng hàm tổng hợp vào trong hàm tổng hợp khác
- C. Vì thiếu `WHERE`
- D. Vì `MAX` chỉ dùng được với cột ngày

**Đáp án: B.** Mỗi câu `SELECT` chỉ tổng hợp một lần. Muốn tìm số đơn lớn nhất của một khách, hãy đếm theo khách trong một truy vấn con trong `FROM`, rồi lấy `MAX` ở truy vấn ngoài.

**Lỗi**

```text
Binder Error: aggregate function calls cannot be nested
```

### Câu 2

Câu lệnh sau trả về gì?

```sql
SELECT MAX(so_don) AS nhieu_nhat
FROM (
    SELECT customer_id, COUNT(*) AS so_don
    FROM orders
    GROUP BY customer_id
) t;
```

- A. Mã của khách có nhiều đơn nhất
- B. Số đơn của khách có nhiều đơn nhất
- C. Tổng số đơn hàng
- D. Số khách hàng

**Đáp án: B.** Truy vấn con đếm số đơn của từng khách; truy vấn ngoài lấy giá trị lớn nhất của cột đó. Khách 1 có nhiều đơn nhất, với 5 đơn.

**Kết quả:**

| nhieu_nhat |
|---|
| 5 |

### Câu 3

Trong câu lệnh ở Câu 2, nếu bỏ alias `AS so_don` trong truy vấn con thì sao?

- A. Không sao, truy vấn ngoài vẫn gọi được `so_don`
- B. Truy vấn ngoài không còn tên `so_don` để gọi, nên `MAX(so_don)` báo lỗi
- C. Kết quả thành `NULL`
- D. Kết quả thành tổng số đơn

**Đáp án: B.** Truy vấn ngoài chỉ biết các cột của bảng dẫn xuất qua tên của chúng. Cột tính toán không có alias thì không có cái tên `so_don` nào để gọi.

### Câu 4

Vì sao "chi tiêu trung bình mỗi khách" (khoảng 6402) lớn hơn nhiều so với "giá trị trung bình mỗi đơn" (khoảng 2428)?

- A. Vì một trong hai câu lệnh bị nhân dòng
- B. Vì mỗi khách có thể có nhiều đơn, nên tổng tiền của một khách thường lớn hơn giá trị một đơn
- C. Vì `AVG` bỏ qua các đơn có `NULL`
- D. Vì hai con số dùng hai loại tiền khác nhau

**Đáp án: B.** Hai câu hỏi lấy trung bình trên hai đơn vị khác nhau: một bên là khách hàng, một bên là đơn hàng.

### Câu 5

Bạn muốn liệt kê những sản phẩm có giá cao hơn giá trung bình **của danh mục mình**. Cách nào hợp lý?

- A. `WHERE price > AVG(price)`
- B. `WHERE price > (SELECT AVG(price) FROM products)`
- C. Tính giá trung bình theo `category_id` trong một bảng dẫn xuất, nối với `products` theo `category_id`, rồi so sánh
- D. `GROUP BY category_id HAVING price > AVG(price)`

**Đáp án: C.** A báo lỗi; B so sánh với giá trung bình của **mọi** sản phẩm; D không hợp lệ vì `price` không phải cột nhóm. C đưa giá trung bình của từng danh mục lên đúng dòng của từng sản phẩm.

## Thực hành

### Bài 1. Số đơn trung bình mỗi khách

Trong số những khách đã từng đặt hàng, trung bình mỗi khách có bao nhiêu đơn (mọi trạng thái)? Hiển thị `so_don_tb`, làm tròn hai chữ số thập phân.

Gợi ý: đếm số đơn theo khách trong truy vấn con, rồi lấy trung bình ở truy vấn ngoài.

**Lời giải**

```sql
SELECT ROUND(AVG(so_don), 2) AS so_don_tb
FROM (
    SELECT customer_id, COUNT(*) AS so_don
    FROM orders
    GROUP BY customer_id
) t;
```

**Kết quả:**

| so_don_tb |
|---|
| 3.45 |

Trung bình mỗi khách có khoảng 3,45 đơn, tức là 38 đơn chia cho 11 khách. Để ý rằng con số này chỉ tính những khách **đã** đặt hàng, vì bảng `orders` không có dòng nào cho bốn khách chưa mua. Nếu muốn tính trên cả 15 khách, bạn phải bắt đầu từ `customers` và dùng `LEFT JOIN`.

### Bài 2. Phân bố khách hàng theo số đơn

Có bao nhiêu khách đặt 2 đơn, bao nhiêu khách đặt 3 đơn, và cứ thế? Hiển thị `so_don` và số khách tương ứng (`so_khach`), sắp theo `so_don`. Chỉ tính những khách đã từng đặt hàng.

Gợi ý: lần nhóm thứ nhất theo khách để có số đơn của từng người; lần nhóm thứ hai theo chính con số đó.

**Lời giải**

```sql
SELECT so_don, COUNT(*) AS so_khach
FROM (
    SELECT customer_id, COUNT(*) AS so_don
    FROM orders
    GROUP BY customer_id
) t
GROUP BY so_don
ORDER BY so_don;
```

**Kết quả:**

| so_don | so_khach |
|---|---|
| 2 | 1 |
| 3 | 5 |
| 4 | 4 |
| 5 | 1 |

Phần lớn khách có 3 hoặc 4 đơn; chỉ một khách có 5 đơn. Truy vấn ngoài có `GROUP BY` riêng của nó, trên cột `so_don` của bảng dẫn xuất. Bảng phân bố kiểu này rất hay dùng để hiểu hành vi khách hàng, và cũng là dữ liệu cho một biểu đồ cột.

### Bài 3. Sản phẩm đắt hơn mức trung bình của danh mục

Liệt kê những sản phẩm có giá cao hơn giá trung bình **của danh mục mình**: `product_name`, `category_id`, `price` và `gia_tb_danh_muc` (làm tròn đến hàng đơn vị). Sắp theo `category_id`, rồi giá giảm dần.

Gợi ý: tính giá trung bình theo danh mục trong một bảng dẫn xuất, rồi nối nó với `products`.

**Lời giải**

```sql
SELECT p.product_name, p.category_id, p.price,
       ROUND(dm.gia_tb, 0) AS gia_tb_danh_muc
FROM products p
JOIN (
    SELECT category_id, AVG(price) AS gia_tb
    FROM products
    GROUP BY category_id
) dm ON dm.category_id = p.category_id
WHERE p.price > dm.gia_tb
ORDER BY p.category_id, p.price DESC;
```

**Kết quả:**

| product_name | category_id | price | gia_tb_danh_muc |
|---|---|---|---|
| Áo khoác gió | 4 | 450 | 307.0 |
| Áo sơ mi nữ | 4 | 320 | 307.0 |
| Quần jean nam | 5 | 420 | 300.0 |
| Điện thoại Nova 5 Pro | 6 | 8990 | 7490.0 |
| Đồng hồ thông minh Fit | 7 | 2490 | 711.0 |
| Tai nghe chụp tai Studio | 7 | 1290 | 711.0 |
| Nồi chiên không dầu | 8 | 1890 | 814.0 |
| Máy xay sinh tố | 8 | 990 | 814.0 |

Có 8 sản phẩm. So với bài I20, nơi chỉ có 4 sản phẩm đắt hơn mức trung bình của **mọi** sản phẩm, kết quả này công bằng hơn với những danh mục rẻ: một chiếc áo khoác 450 nghìn không thể so với điện thoại, nhưng lại đắt hơn hẳn mức trung bình của danh mục Áo.
