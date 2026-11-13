# Subquery nhiều dòng: IN, ANY, ALL

*5 phút đọc*

Bộ phận chăm sóc khách hàng muốn gọi điện cho những khách từng **hủy đơn**, để hỏi lý do. Danh sách mã khách có đơn bị hủy nằm trong bảng `orders`, còn tên và số điện thoại của họ nằm trong bảng `customers`.

Ở bài trước, truy vấn con trả về một giá trị duy nhất, như mức lương trung bình. Lần này, truy vấn con `SELECT customer_id FROM orders WHERE status = 'cancelled'` trả về **cả một danh sách** mã khách. Bạn không thể so sánh một mã khách với cả danh sách bằng dấu `=`, nhưng bạn có thể hỏi: "mã khách này có **nằm trong** danh sách đó không?". Bài này giới thiệu các toán tử để đặt những câu hỏi như vậy: `IN`, `NOT IN`, `ANY` và `ALL`.

## IN với truy vấn con

Ở khóa Basic, bạn đã dùng `IN` với một danh sách viết sẵn, như `department_id IN (2, 5)`. Giờ danh sách đó có thể được tạo ra bởi một truy vấn con:

```sql
SELECT customer_id, full_name, phone
FROM customers
WHERE customer_id IN (SELECT customer_id FROM orders WHERE status = 'cancelled')
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | full_name | phone |
|---|---|---|
| 5 | Hoàng  Minh Đức | 0978123456 |
| 7 | Đỗ Văn Giang | NULL |
| 9 | Ngô Quốc Khánh | 0923456781 |

Ba khách cần gọi. Truy vấn con trả về danh sách mã khách có đơn bị hủy, còn truy vấn ngoài giữ lại những khách có mã nằm trong danh sách đó. Truy vấn con dùng với `IN` có thể trả về bao nhiêu dòng cũng được, nhưng phải có **đúng một cột**.

Bạn cũng có thể lồng truy vấn con vào bên trong một truy vấn con khác. Chẳng hạn, mọi sản phẩm thuộc nhóm Điện tử, tức là thuộc một danh mục con của danh mục "Điện tử":

```sql
SELECT product_name, category_id
FROM products
WHERE category_id IN (
    SELECT category_id
    FROM categories
    WHERE parent_id = (SELECT category_id FROM categories WHERE category_name = 'Điện tử')
)
ORDER BY product_name;
```

**Kết quả:**

| product_name | category_id |
|---|---|
| Cáp sạc USB-C | 7 |
| Hộp đựng tai nghe | 7 |
| Sạc nhanh 20W | 7 |
| Tai nghe Bluetooth Q2 | 7 |
| Tai nghe chụp tai Studio | 7 |

*… và 4 dòng nữa*

Hãy đọc từ trong ra ngoài: truy vấn trong cùng tìm mã của danh mục "Điện tử" (là 2), truy vấn ở giữa tìm các danh mục con của nó (6 và 7), và truy vấn ngoài cùng lấy các sản phẩm thuộc những danh mục đó.

## IN hay JOIN?

Câu hỏi "khách nào từng hủy đơn" cũng có thể trả lời bằng `JOIN`. Nhưng hãy để ý: khách 5 có **hai** đơn bị hủy, nên `customers JOIN orders` sẽ cho khách này hai dòng, và bạn phải thêm `DISTINCT`. Với `IN`, mỗi khách chỉ xuất hiện một lần, dù mã của họ có mặt bao nhiêu lần trong danh sách.

Quy tắc chọn rất đơn giản: nếu bạn cần **hiển thị** cột của bảng kia (như ngày đặt của đơn bị hủy), hãy dùng `JOIN`. Nếu bảng kia chỉ dùng để **lọc**, `IN` thường gọn hơn và không bao giờ làm nhân dòng.

## Câu lệnh được xử lý như thế nào?

```sql
SELECT customer_id, full_name, phone
FROM customers
WHERE customer_id IN (SELECT customer_id FROM orders WHERE status = 'cancelled')
ORDER BY customer_id;
```

**Bước 1 – Truy vấn con.** Hệ thống tìm mã khách của các đơn bị hủy. Danh sách có 4 phần tử, trong đó mã 5 xuất hiện hai lần.

**Kết quả:**

| customer_id |
|---|
| 5 |
| 5 |
| 7 |
| 9 |

**Bước 2 – FROM customers.** Truy vấn ngoài lấy 15 khách hàng.

**Bước 3 – WHERE customer_id IN (5, 5, 7, 9).** Mỗi khách được kiểm tra xem mã của mình có nằm trong danh sách không. Mã 5 xuất hiện hai lần trong danh sách, nhưng câu trả lời vẫn chỉ là "có", nên khách 5 chỉ được giữ một lần.

**Bước 4 – SELECT, ORDER BY.**

**Kết quả:**

| customer_id | full_name | phone |
|---|---|---|
| 5 | Hoàng  Minh Đức | 0978123456 |
| 7 | Đỗ Văn Giang | NULL |
| 9 | Ngô Quốc Khánh | 0923456781 |

## NOT IN và cái bẫy NULL

`NOT IN` giữ lại những dòng **không** nằm trong danh sách. Những khách chưa từng đặt đơn nào:

```sql
SELECT customer_id, full_name
FROM customers
WHERE customer_id NOT IN (SELECT customer_id FROM orders)
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 11 | Lý Văn Minh |
| 12 | Trương Thị Ngân |
| 13 | Hồ Văn Phát |
| 15 | Lâm Văn Sơn |

Bốn khách, đúng như bạn đã tìm được bằng `LEFT JOIN … IS NULL`. Giờ hãy thử một câu hỏi tương tự: những nhân viên **không quản lý ai**, tức là mã của họ không xuất hiện trong cột `manager_id`:

```sql
SELECT employee_id, full_name
FROM employees
WHERE employee_id NOT IN (SELECT manager_id FROM employees);
```

**Kết quả:**

*(Không có dòng nào)*

| employee_id | full_name |
|---|---|

Không có dòng nào! Rõ ràng có rất nhiều người không quản lý ai, vậy chuyện gì đã xảy ra?

Thủ phạm là giám đốc. Giám đốc không có quản lý, nên danh sách `manager_id` có chứa một giá trị `NULL`. Hãy xem `NOT IN` thực chất làm gì: `x NOT IN (1, 2, NULL)` có nghĩa là `x <> 1 AND x <> 2 AND x <> NULL`. Vế cuối `x <> NULL` luôn là "không biết", nên cả biểu thức không bao giờ có thể **đúng**: nó chỉ có thể sai hoặc "không biết". Và như bạn đã biết từ bài B10, `WHERE` chỉ giữ những dòng mà điều kiện **đúng**. Chỉ cần một `NULL` trong danh sách là `NOT IN` loại sạch mọi dòng.

Cách sửa: loại `NULL` ngay trong truy vấn con.

```sql
SELECT employee_id, full_name
FROM employees
WHERE employee_id NOT IN (SELECT manager_id FROM employees WHERE manager_id IS NOT NULL)
ORDER BY employee_id;
```

**Kết quả:**

| employee_id | full_name |
|---|---|
| 6 | Đặng Thị Mai |
| 7 | Bùi Văn Long |
| 9 | Ngô Thị Hương |
| 11 | Lý Thanh Tâm |
| 12 | Trịnh Bảo Ngọc |
| 13 | Phan Gia Bảo |
| 14 | Mai Thùy Linh |
| 15 | Huỳnh Văn Phúc |
| 16 | Châu Ngọc Ánh |
| 17 | Tạ Minh Khoa |

Mười người không quản lý ai. Câu lệnh tìm khách chưa mua ở trên không gặp vấn đề, chỉ vì cột `customer_id` của bảng `orders` không có `NULL`. Nhưng bạn không nên dựa vào may mắn: mỗi khi dùng `NOT IN` với truy vấn con, hãy tự hỏi "cột này có thể có `NULL` không?". Ở bài I24, bạn sẽ học `NOT EXISTS`, một cách viết không bao giờ gặp bẫy này.

> **Lưu ý.** `IN` không gặp vấn đề tương tự. `x IN (1, 2, NULL)` nghĩa là `x = 1 OR x = 2 OR x = NULL`; chỉ cần một vế đúng là cả biểu thức đúng. Bẫy `NULL` là của riêng `NOT IN`.

## ANY và ALL

`IN` hỏi "có **bằng** một phần tử nào trong danh sách không?". Hai toán tử `ANY` và `ALL` cho phép bạn dùng những phép so sánh khác, như `>` hay `<`:

- `x > ANY (danh sách)`: x lớn hơn **ít nhất một** phần tử;
- `x > ALL (danh sách)`: x lớn hơn **mọi** phần tử.

Những ai có lương cao hơn **mọi** nhân viên phòng Kinh doanh?

```sql
SELECT full_name, salary
FROM employees
WHERE salary > ALL (SELECT salary FROM employees WHERE department_id = 2)
ORDER BY salary DESC;
```

**Kết quả:**

| full_name | salary |
|---|---|
| Nguyễn Minh Quân | 60000 |
| Lê Hoàng Nam | 38000 |

Chỉ hai người: giám đốc và trưởng phòng Kỹ thuật, những người có lương cao hơn cả mức 35000 của trưởng phòng Kinh doanh. Nếu đổi `ALL` thành `ANY`, điều kiện trở thành "cao hơn ít nhất một người phòng Kinh doanh", tức là cao hơn mức 13000 thấp nhất của phòng, và kết quả có 13 người.

Bạn có thể nhận ra rằng `> ALL` chính là "lớn hơn giá trị lớn nhất", còn `> ANY` là "lớn hơn giá trị nhỏ nhất". Trong thực tế, nhiều người viết bằng `MAX` và `MIN` cho dễ đọc, và cách đó còn an toàn hơn, như bạn sẽ thấy ngay sau đây. Ngoài ra, `= ANY` tương đương với `IN`, còn `<> ALL` tương đương với `NOT IN`, kể cả cái bẫy `NULL` của nó.

**Hai cái bẫy của ALL.** Thứ nhất, `ALL` gặp `NULL` cũng giống `NOT IN`: chỉ cần danh sách có một `NULL`, phép so sánh với phần tử đó là "không biết", và không dòng nào được giữ. Thứ hai, nếu danh sách **rỗng**, `ALL` luôn đúng, vì không có phần tử nào để làm nó sai. Chẳng hạn, phòng Pháp chế chưa có ai, nên `salary > ALL (SELECT salary FROM employees WHERE department_id = 6)` giữ lại cả 17 người. Ngược lại, `(SELECT MAX(salary) … WHERE department_id = 6)` là `NULL`, và phép so sánh với nó không giữ lại ai.

> **Trên các hệ khác.** `IN`, `NOT IN` với truy vấn con có ở mọi hệ quản trị. `ANY` và `ALL` có trên PostgreSQL, MySQL, SQL Server, Oracle và môi trường học, nhưng SQLite không hỗ trợ. Một lý do nữa để quen với cách viết bằng `MAX` và `MIN`.

## Kết luận

Khi truy vấn con trả về nhiều dòng, bạn so sánh với cả danh sách bằng những toán tử riêng:

- `IN (truy vấn con)` giữ những dòng có giá trị nằm trong danh sách; truy vấn con phải có đúng một cột;
- `IN` không làm nhân dòng như `JOIN`; hãy dùng nó khi bảng kia chỉ để lọc;
- `NOT IN` trả về 0 dòng nếu danh sách có `NULL`; hãy lọc `IS NOT NULL` trong truy vấn con;
- `> ANY` là lớn hơn ít nhất một phần tử, `> ALL` là lớn hơn mọi phần tử; `= ANY` giống `IN`, `<> ALL` giống `NOT IN`;
- `ALL` cũng gặp bẫy `NULL`, và luôn đúng với danh sách rỗng; viết bằng `MAX`, `MIN` thường dễ đọc và an toàn hơn.

## Quiz

### Câu 1

Cột `manager_id` của bảng `employees` có một giá trị `NULL` (của giám đốc). Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT full_name
FROM employees
WHERE employee_id NOT IN (SELECT manager_id FROM employees);
```

- A. 0
- B. 7
- C. 10
- D. 17

**Đáp án: A.** Danh sách có `NULL`, nên với mọi nhân viên, `NOT IN` cho kết quả sai hoặc "không biết", không bao giờ đúng. Lọc `manager_id IS NOT NULL` trong truy vấn con thì sẽ được 10 dòng.

**Kết quả:**

*(Không có dòng nào)*

| full_name |
|---|

### Câu 2

Câu lệnh nào **tương đương** với `WHERE customer_id IN (SELECT customer_id FROM orders)`?

- A. `WHERE customer_id = ALL (SELECT customer_id FROM orders)`
- B. `WHERE customer_id = ANY (SELECT customer_id FROM orders)`
- C. `WHERE customer_id > ANY (SELECT customer_id FROM orders)`
- D. `WHERE customer_id <> ALL (SELECT customer_id FROM orders)`

**Đáp án: B.** `= ANY` nghĩa là bằng ít nhất một phần tử, đúng như `IN`. D tương đương với `NOT IN`.

### Câu 3

Khách 5 có hai đơn bị hủy. Trong kết quả của câu lệnh sau, khách 5 xuất hiện mấy lần?

```sql
SELECT customer_id, full_name
FROM customers
WHERE customer_id IN (SELECT customer_id FROM orders WHERE status = 'cancelled');
```

- A. 0
- B. 1
- C. 2
- D. 4

**Đáp án: B.** `IN` chỉ hỏi "có nằm trong danh sách không", nên mỗi khách được giữ tối đa một lần, dù mã của họ lặp lại trong danh sách.

**Kết quả:**

| customer_id | full_name |
|---|---|
| 5 | Hoàng  Minh Đức |
| 7 | Đỗ Văn Giang |
| 9 | Ngô Quốc Khánh |

### Câu 4

Lương của phòng Kinh doanh là 35000, 15000, 15000, 22000 và 13000. Điều kiện `salary > ANY (SELECT salary FROM employees WHERE department_id = 2)` tương đương với điều kiện nào?

- A. `salary > 35000`
- B. `salary > 13000`
- C. `salary > 20000`
- D. `salary IN (35000, 15000, 22000, 13000)`

**Đáp án: B.** Lớn hơn **ít nhất một** phần tử là lớn hơn phần tử nhỏ nhất. A tương đương với `> ALL`.

### Câu 5

Phòng Pháp chế (mã 6) chưa có nhân viên nào. Câu lệnh sau trả về bao nhiêu trong số 17 nhân viên?

```sql
SELECT full_name
FROM employees
WHERE salary > ALL (SELECT salary FROM employees WHERE department_id = 6);
```

- A. 0
- B. 1
- C. 17
- D. Báo lỗi vì truy vấn con không có dòng nào

**Đáp án: C.** Với danh sách rỗng, `ALL` luôn đúng, vì không có phần tử nào làm nó sai. Đây là điểm khác với cách viết `> (SELECT MAX(salary) …)`, vốn so sánh với `NULL` và không giữ lại ai.

**Kết quả:**

| full_name |
|---|
| Nguyễn Minh Quân |
| Trần Thu Hà |
| Lê Hoàng Nam |

*… và 14 dòng nữa*

## Thực hành

### Bài 1. Khách hàng chưa từng đánh giá

Đội marketing muốn gửi lời mời viết đánh giá tới những khách hàng **chưa từng** đánh giá sản phẩm nào: `customer_id`, `full_name`, `email`. Sắp theo `customer_id`.

Gợi ý: danh sách những khách đã đánh giá nằm trong bảng `reviews`. Trước khi dùng `NOT IN`, hãy kiểm tra: cột bạn đưa vào truy vấn con có thể là `NULL` không?

**Lời giải**

```sql
SELECT customer_id, full_name, email
FROM customers
WHERE customer_id NOT IN (SELECT customer_id FROM reviews)
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | full_name | email |
|---|---|---|
| 11 | Lý Văn Minh | minh.ly@mail.vn |
| 12 | Trương Thị Ngân | ngan.truong@mail.vn |
| 13 | Hồ Văn Phát | NULL |
| 14 | Kiều Thị Quyên | quyen.kieu@mail.vn |
| 15 | Lâm Văn Sơn | son.lam@mail.vn |

Có 5 khách. Ở đây `NOT IN` an toàn, vì cột `customer_id` của bảng `reviews` được khai báo `NOT NULL`: đánh giá nào cũng phải thuộc về một khách hàng. Để ý thêm rằng khách 14 có mua hàng nhưng chưa viết đánh giá nào, còn khách 13 không có email, nên đội marketing sẽ cần liên hệ khách này theo cách khác.

### Bài 2. Sản phẩm đắt hơn mọi món đồ thời trang

Liệt kê những sản phẩm có giá cao hơn **mọi** sản phẩm thời trang (danh mục 4 và 5): `product_name`, `price`. Sắp giá giảm dần. Bạn hãy thử cả hai cách: dùng `ALL`, và dùng `MAX`. Hai cách có cho cùng kết quả không? Vì sao?

Gợi ý: trong số sản phẩm thời trang có một sản phẩm chưa có giá.

**Lời giải**

```sql
SELECT product_name, price
FROM products
WHERE price > (SELECT MAX(price) FROM products WHERE category_id IN (4, 5))
ORDER BY price DESC;
```

**Kết quả:**

| product_name | price |
|---|---|
| Điện thoại Nova 5 Pro | 8990 |
| Điện thoại Nova 5 | 5990 |
| Đồng hồ thông minh Fit | 2490 |
| Nồi chiên không dầu | 1890 |
| Tai nghe chụp tai Studio | 1290 |
| Máy xay sinh tố | 990 |
| Tai nghe Bluetooth Q2 | 650 |
| Bộ dao nhà bếp | 650 |

Với `MAX`, kết quả có 8 sản phẩm đắt hơn 450, giá cao nhất của đồ thời trang. Còn cách viết `price > ALL (SELECT price FROM products WHERE category_id IN (4, 5))` lại trả về **0 dòng**: sản phẩm "Áo len cổ lọ" chưa có giá, nên danh sách có một `NULL`, và phép so sánh với `NULL` khiến `ALL` không bao giờ đúng. `MAX` bỏ qua `NULL`, nên không gặp vấn đề này. Muốn dùng `ALL`, bạn phải thêm `AND price IS NOT NULL` vào truy vấn con.

### Bài 3. Tìm lỗi: nhà cung cấp không có sản phẩm

Một đồng nghiệp muốn tìm những nhà cung cấp chưa cung cấp sản phẩm nào, và viết:

```sql
SELECT supplier_id, supplier_name
FROM suppliers
WHERE supplier_id NOT IN (SELECT supplier_id FROM products);
```

Câu lệnh trả về 0 dòng, trong khi bạn biết chắc "Linh kiện Bắc Hà" chưa có sản phẩm nào. Lỗi ở đâu? Hãy sửa lại.

Gợi ý: có sản phẩm nào chưa rõ nhà cung cấp không?

**Lời giải**

```sql
SELECT supplier_id, supplier_name
FROM suppliers
WHERE supplier_id NOT IN (SELECT supplier_id FROM products WHERE supplier_id IS NOT NULL);
```

**Kết quả:**

| supplier_id | supplier_name |
|---|---|
| 6 | Linh kiện Bắc Hà |

Sản phẩm "Bình giữ nhiệt 500ml" chưa rõ nhà cung cấp, nên cột `supplier_id` của bảng `products` có một giá trị `NULL`, và `NOT IN` loại sạch mọi dòng. Đây đúng là cái bẫy của bài: dữ liệu chỉ cần thay đổi một chút, như có thêm một sản phẩm chưa rõ nhà cung cấp, là một câu lệnh vốn đang chạy đúng bỗng trả về 0 dòng.
