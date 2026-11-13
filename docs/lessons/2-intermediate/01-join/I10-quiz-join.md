# Quiz: JOIN

Bạn vừa đi qua chín bài học về `JOIN`: các kiểu quan hệ giữa bảng và khóa nối, `INNER JOIN`, `LEFT JOIN` và `RIGHT JOIN`, cái bẫy `ON` so với `WHERE`, nối nhiều bảng, self join, `CROSS JOIN`, và cuối cùng là bẫy nhân dòng. Bài quiz này gom lại câu hỏi của từng bài để bạn ôn tập, rồi kết thúc bằng vài câu hỏi tổng hợp, mỗi câu cần đến kiến thức của nhiều bài cùng lúc.

## Ôn lại quiz của từng bài

### I01 · Quan hệ một–nhiều, nhiều–nhiều; khóa nối

#### Câu 1

Quan hệ giữa `customers` và `orders` là gì?

- A. Một–một
- B. Một–nhiều: một khách có nhiều đơn hàng
- C. Nhiều–nhiều
- D. Không có quan hệ

**Đáp án: B.** Mỗi đơn thuộc về đúng một khách, qua cột `orders.customer_id`; một khách có thể có nhiều đơn.

#### Câu 2

Khóa ngoại của quan hệ "phòng ban – nhân viên" nằm ở bảng nào?

- A. `departments`
- B. `employees`
- C. Cả hai bảng
- D. Một bảng trung gian

**Đáp án: B.** Khóa ngoại nằm ở phía "nhiều": mỗi nhân viên ghi `department_id` của phòng mình.

#### Câu 3

Quan hệ nhiều–nhiều giữa `orders` và `products` được lưu như thế nào?

- A. Bằng cột `product_id` trong bảng `orders`
- B. Bằng cột `order_id` trong bảng `products`
- C. Bằng bảng trung gian `order_items`, có cả `order_id` và `product_id`
- D. Không lưu được trong database

**Đáp án: C.** Cách A chỉ lưu được một sản phẩm cho mỗi đơn; cách B chỉ lưu được một đơn cho mỗi sản phẩm. Bảng trung gian lưu được mọi cặp.

#### Câu 4

Sản phẩm 8 xuất hiện trong 5 dòng hàng, mỗi dòng thuộc một đơn khác nhau. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(DISTINCT order_id) AS so_don
FROM order_items
WHERE product_id = 8;
```

- A. 1
- B. 5
- C. 6
- D. 38

**Đáp án: B.** Có 5 đơn khác nhau chứa sản phẩm 8. Số 6 là tổng số chiếc bán ra, vì có một đơn mua 2 chiếc.

**Kết quả:**

| so_don |
|---|
| 5 |

#### Câu 5

Vì sao không nên lưu tên và email của khách hàng trực tiếp trong mỗi dòng của bảng `orders`?

- A. Vì bảng `orders` không có chỗ cho cột chuỗi
- B. Vì thông tin sẽ bị lặp lại ở nhiều đơn, và khi cần sửa, rất dễ sửa sót gây mâu thuẫn
- C. Vì làm vậy thì không đếm được số đơn
- D. Vì SQL không cho phép

**Đáp án: B.** Tách thông tin khách hàng ra bảng riêng giúp mỗi sự thật chỉ được lưu một lần.

### I02 · INNER JOIN

#### Câu 1

Mỗi đơn hàng thuộc về đúng một khách, và có tất cả 38 đơn. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT o.order_id, c.full_name
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id;
```

- A. 15
- B. 38
- C. 570
- D. 11

**Đáp án: B.** Mỗi đơn được ghép với đúng một khách, nên số dòng bằng số đơn. Con số 570 = 38 × 15 là kết quả khi ghép mọi đơn với mọi khách, như bạn sẽ thấy ở bài I08.

**Kết quả:**

| order_id | full_name |
|---|---|
| 1 | Nguyễn Văn An |
| 2 | trần thị bình |
| 3 |   Lê Văn Cường |

*… và 35 dòng nữa*

#### Câu 2

Câu lệnh nối `orders` và `customers` báo lỗi "Ambiguous reference to column name customer_id". Cách sửa nào đúng?

- A. Đổi tên cột trong bảng
- B. Ghi rõ `o.customer_id` hoặc `c.customer_id`
- C. Bỏ điều kiện `ON`
- D. Dùng `SELECT *`

**Đáp án: B.** Hai bảng cùng có cột `customer_id`, nên hệ thống cần biết bạn muốn cột nào.

#### Câu 3

Khách hàng số 11 chưa có đơn nào. Trong kết quả của `orders o JOIN customers c ON o.customer_id = c.customer_id`, khách 11 xuất hiện bao nhiêu lần?

- A. 0
- B. 1, với các cột đơn hàng là `NULL`
- C. 38
- D. Báo lỗi

**Đáp án: A.** `INNER JOIN` chỉ giữ những cặp dòng khớp nhau. Khách 11 không khớp với đơn nào nên không xuất hiện. Cách B là hành vi của `LEFT JOIN`, bài tiếp theo.

#### Câu 4

Danh mục 6 (Điện thoại) có 2 sản phẩm. Câu lệnh sau trả về gì?

```sql
SELECT p.product_name, c.category_name
FROM products p
JOIN categories c ON p.category_id = c.category_id
WHERE c.category_name = 'Điện thoại';
```

- A. 1 dòng "Điện thoại"
- B. 2 dòng, mỗi dòng một điện thoại kèm tên danh mục
- C. 20 dòng
- D. Báo lỗi vì lọc theo cột của bảng thứ hai

**Đáp án: B.** Sau khi nối, `WHERE` lọc được theo cột của bất kỳ bảng nào trong bảng ghép.

**Kết quả:**

| product_name | category_name |
|---|---|
| Điện thoại Nova 5 | Điện thoại |
| Điện thoại Nova 5 Pro | Điện thoại |

#### Câu 5

Câu lệnh `... JOIN customers c ON o.order_id = c.customer_id` chạy được và trả về 15 dòng. Nhận định nào đúng?

- A. Câu lệnh đúng, vì không báo lỗi
- B. Câu lệnh sai: nó ghép đơn với khách theo mã đơn, không theo người mua
- C. Câu lệnh đúng nhưng chậm
- D. Câu lệnh tương đương với nối theo `customer_id`

**Đáp án: B.** Khóa nối phải là cặp cột có cùng ý nghĩa. Hệ thống không phát hiện được lỗi logic này.

### I03 · LEFT JOIN

#### Câu 1

Có 15 khách hàng; 11 khách có tổng cộng 38 đơn, 4 khách chưa có đơn nào. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT c.customer_id, o.order_id
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id;
```

- A. 15
- B. 38
- C. 42
- D. 570

**Đáp án: C.** 38 dòng ghép cho các đơn hàng, cộng 4 dòng cho 4 khách chưa mua, với `order_id` là `NULL`.

**Kết quả:**

| customer_id | order_id |
|---|---|
| 1 | 1 |
| 2 | 2 |
| 3 | 3 |

*… và 39 dòng nữa*

#### Câu 2

Khách 11 chưa có đơn nào. Trong kết quả dưới đây, `a` và `b` bằng bao nhiêu?

```sql
SELECT c.customer_id, COUNT(*) AS a, COUNT(o.order_id) AS b
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE c.customer_id = 11
GROUP BY c.customer_id;
```

- A. a = 0, b = 0
- B. a = 1, b = 0
- C. a = 1, b = 1
- D. a = 0, b = 1

**Đáp án: B.** Khách 11 có một dòng ghép, toàn `NULL` ở phía đơn hàng: `COUNT(*)` đếm dòng đó, còn `COUNT(o.order_id)` thì bỏ qua `NULL`.

**Kết quả:**

| customer_id | a | b |
|---|---|---|
| 11 | 1 | 0 |

#### Câu 3

Bạn muốn danh sách **mọi sản phẩm** kèm tên nhà cung cấp, kể cả sản phẩm chưa rõ nhà cung cấp. Câu lệnh nào đúng?

- A. `FROM suppliers s LEFT JOIN products p ON p.supplier_id = s.supplier_id`
- B. `FROM products p LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id`
- C. `FROM products p JOIN suppliers s ON p.supplier_id = s.supplier_id`
- D. `FROM products p LEFT JOIN suppliers s ON p.product_id = s.supplier_id`

**Đáp án: B.** Bảng cần giữ đủ (`products`) phải đứng trước. A giữ đủ nhà cung cấp; C làm mất sản phẩm chưa rõ nhà cung cấp; D sai khóa nối.

#### Câu 4

Với `departments LEFT JOIN employees`, thực tập sinh chưa được phân phòng có xuất hiện trong kết quả không?

- A. Có, với tên phòng là `NULL`
- B. Không, vì bảng được giữ đủ là `departments`
- C. Có, và được ghép với mọi phòng
- D. Tùy hệ quản trị

**Đáp án: B.** `LEFT JOIN` giữ đủ dòng của bảng trái. Một nhân viên không khớp với phòng nào thì không có chỗ trong kết quả.

#### Câu 5

Sau `customers c LEFT JOIN orders o`, biểu thức nào đếm đúng số đơn của mỗi khách, kể cả những khách có 0 đơn?

- A. `COUNT(*)`
- B. `COUNT(c.customer_id)`
- C. `COUNT(o.order_id)`
- D. `SUM(o.order_id)`

**Đáp án: C.** Chỉ cột của bảng phải mới là `NULL` ở những khách chưa mua. A và B đều cho ra 1 với những khách này.

### I04 · RIGHT JOIN và khi nào đổi chiều thành LEFT JOIN

#### Câu 1

`orders o RIGHT JOIN customers c ON o.customer_id = c.customer_id` tương đương với câu nào?

- A. `orders o LEFT JOIN customers c ON o.customer_id = c.customer_id`
- B. `customers c LEFT JOIN orders o ON o.customer_id = c.customer_id`
- C. `customers c JOIN orders o ON o.customer_id = c.customer_id`
- D. `orders o JOIN customers c ON o.customer_id = c.customer_id`

**Đáp án: B.** Đổi chỗ hai bảng và đổi `RIGHT` thành `LEFT`; điều kiện `ON` giữ nguyên.

#### Câu 2

16 nhân viên có phòng ban, 1 thực tập sinh chưa có phòng, và phòng Pháp chế chưa có ai. Câu lệnh sau trả về gì?

```sql
SELECT e.full_name, d.department_name
FROM employees e
RIGHT JOIN departments d ON e.department_id = d.department_id;
```

- A. 16 dòng
- B. 17 dòng, có dòng Pháp chế với `full_name` là `NULL`
- C. 17 dòng, có thực tập sinh với `department_name` là `NULL`
- D. 18 dòng

**Đáp án: B.** Giữ đủ phòng ban: 16 dòng ghép, cộng 1 dòng cho phòng Pháp chế. Thực tập sinh bị bỏ, vì không khớp với phòng nào.

**Kết quả:**

| full_name | department_name |
|---|---|
| Nguyễn Minh Quân | Ban Giám đốc |
| Trần Thu Hà | Kinh doanh |
| Lê Hoàng Nam | Kỹ thuật |

*… và 14 dòng nữa*

#### Câu 3

Vì sao khóa học khuyên dùng `LEFT JOIN` thay vì `RIGHT JOIN`?

- A. Vì `RIGHT JOIN` chạy chậm hơn
- B. Vì `RIGHT JOIN` cho kết quả sai
- C. Vì đặt bảng cần giữ đủ lên đầu giúp câu lệnh dễ đọc, nhất là khi có nhiều bảng
- D. Vì `RIGHT JOIN` không có trong chuẩn SQL

**Đáp án: C.** Khi viết đúng, hai cách cho cùng một kết quả; lý do là để dễ đọc và dễ bảo trì. `RIGHT JOIN` có trong chuẩn SQL.

#### Câu 4

Đổi `FROM reviews r RIGHT JOIN products p ON r.product_id = p.product_id` sang `LEFT JOIN`:

- A. `FROM reviews r LEFT JOIN products p ON r.product_id = p.product_id`
- B. `FROM products p LEFT JOIN reviews r ON r.product_id = p.product_id`
- C. `FROM products p LEFT JOIN reviews r ON r.review_id = p.product_id`
- D. `FROM reviews r LEFT JOIN products p ON p.product_id = r.review_id`

**Đáp án: B.** Bảng được giữ đủ là `products`, nên nó được đưa lên đầu; khóa nối giữ nguyên.

#### Câu 5

Câu lệnh `A LEFT JOIN B ON ... RIGHT JOIN C ON ...` cuối cùng giữ đủ dòng của bảng nào?

- A. A
- B. B
- C. C
- D. Cả ba bảng

**Đáp án: C.** Các phép nối được xử lý từ trái sang phải; phép `RIGHT JOIN` sau cùng giữ đủ C, và có thể làm mất dòng của A.

### I05 · Bẫy LEFT JOIN: ON hay WHERE?

#### Câu 1

Vì sao câu lệnh `customers c LEFT JOIN orders o ON … WHERE o.status = 'delivered'` làm mất những khách chưa mua?

- A. Vì `LEFT JOIN` không giữ được những khách chưa mua
- B. Vì với những khách đó, `o.status` là `NULL`, điều kiện `WHERE` không đúng nên dòng bị loại
- C. Vì `WHERE` chạy trước `JOIN`
- D. Vì phải dùng `HAVING` thay cho `WHERE`

**Đáp án: B.** `JOIN` chạy trước và có giữ những khách chưa mua, với các cột đơn hàng là `NULL`; sau đó `WHERE` loại họ. C sai vì `WHERE` chạy **sau** `JOIN`.

#### Câu 2

Có 20 sản phẩm; 7 sản phẩm có ít nhất một đánh giá 5 sao. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT p.product_id, COUNT(r.review_id) AS so_5_sao
FROM products p
LEFT JOIN reviews r ON r.product_id = p.product_id
WHERE r.rating = 5
GROUP BY p.product_id;
```

- A. 20
- B. 7
- C. 13
- D. 0

**Đáp án: B.** `WHERE r.rating = 5` loại mọi sản phẩm không có đánh giá 5 sao, kể cả những sản phẩm chưa có đánh giá nào. `LEFT JOIN` lúc này hoạt động như `INNER JOIN`.

**Kết quả:**

| product_id | so_5_sao |
|---|---|
| 1 | 1 |
| 6 | 1 |
| 7 | 1 |

*… và 4 dòng nữa*

#### Câu 3

Vẫn dữ liệu như Câu 2, nhưng điều kiện chuyển lên `ON`. Kết quả là gì?

```sql
SELECT p.product_id, COUNT(r.review_id) AS so_5_sao
FROM products p
LEFT JOIN reviews r ON r.product_id = p.product_id AND r.rating = 5
GROUP BY p.product_id;
```

- A. 20 dòng, trong đó 13 sản phẩm có `so_5_sao` bằng 0
- B. 7 dòng
- C. 20 dòng, mọi sản phẩm có `so_5_sao` ít nhất là 1
- D. 27 dòng

**Đáp án: A.** Mọi sản phẩm được giữ, nhưng chỉ đánh giá 5 sao mới được ghép. 13 sản phẩm không có đánh giá 5 sao nào có số đếm bằng 0.

**Kết quả:**

| product_id | so_5_sao |
|---|---|
| 1 | 1 |
| 2 | 0 |
| 3 | 0 |

*… và 17 dòng nữa*

#### Câu 4

Bạn chỉ muốn lấy những khách ở **Hà Nội** cùng số đơn của họ, kể cả khách có 0 đơn. Điều kiện `c.city = 'Hà Nội'` nên đặt ở đâu?

- A. Trong `ON`
- B. Trong `WHERE`
- C. Đặt ở `ON` hay `WHERE` đều cho cùng kết quả
- D. Không cần điều kiện, vì `LEFT JOIN` tự lọc

**Đáp án: B.** Đây là điều kiện trên bảng **trái**. Đặt ở `ON` thì mọi khách vẫn xuất hiện, và khách ngoài Hà Nội bị tính sai thành 0 đơn.

#### Câu 5

Với `INNER JOIN`, chuyển một điều kiện trên bảng phải từ `WHERE` lên `ON` thì sao?

- A. Kết quả không đổi
- B. Kết quả có thêm các dòng `NULL`
- C. Kết quả ít dòng hơn
- D. Câu lệnh báo lỗi

**Đáp án: A.** `INNER JOIN` bỏ mọi dòng không ghép được, nên điều kiện ở `ON` hay ở `WHERE` đều loại cùng những dòng ấy.

#### Câu 6

Câu lệnh nào liệt kê đúng những sản phẩm **chưa có đánh giá nào**?

- A. `FROM products p JOIN reviews r ON r.product_id = p.product_id WHERE r.review_id IS NULL`
- B. `FROM products p LEFT JOIN reviews r ON r.product_id = p.product_id WHERE r.review_id IS NULL`
- C. `FROM products p LEFT JOIN reviews r ON r.product_id = p.product_id AND r.review_id IS NULL`
- D. `FROM products p LEFT JOIN reviews r ON r.product_id = p.product_id WHERE r.review_id = NULL`

**Đáp án: B.** Ta muốn giữ đúng những dòng không khớp, nên `IS NULL` đặt ở `WHERE`. A trả về 0 dòng vì `INNER JOIN` không có dòng `NULL`; C giữ mọi sản phẩm; D so sánh với `NULL` bằng `=`, luôn là "không biết".

### I06 · JOIN nhiều bảng

#### Câu 1

Để tính doanh thu theo **nhà cung cấp**, chỉ tính các đơn đã giao, bạn cần những bảng nào?

- A. `orders`, `suppliers`
- B. `order_items`, `products`, `suppliers`
- C. `order_items`, `orders`, `products`, `suppliers`
- D. `orders`, `customers`, `suppliers`

**Đáp án: C.** Tiền nằm ở `order_items`, trạng thái ở `orders`, nhà cung cấp của sản phẩm ở `products`, tên nhà cung cấp ở `suppliers`. Phương án B thiếu bảng để lọc trạng thái.

#### Câu 2

Đơn 5 có 5 dòng hàng. Câu lệnh sau trả về gì?

```sql
SELECT o.order_id, c.full_name, oi.product_id
FROM orders o
JOIN customers c    ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_id = 5;
```

- A. 1 dòng
- B. 5 dòng, tên khách lặp lại trên mỗi dòng
- C. 5 dòng, tên khách chỉ có ở dòng đầu
- D. 25 dòng

**Đáp án: B.** Nối sang `order_items`, phía "nhiều", tạo một dòng cho mỗi dòng hàng; dữ liệu của phía "một" được lặp lại.

**Kết quả:**

| order_id | full_name | product_id |
|---|---|---|
| 5 | PHẠM THỊ DUNG  | 17 |
| 5 | PHẠM THỊ DUNG  | 11 |
| 5 | PHẠM THỊ DUNG  | 10 |

*… và 2 dòng nữa*

#### Câu 3

Trong câu lệnh `customers c LEFT JOIN orders o … JOIN order_items oi ON oi.order_id = o.order_id`, những khách chưa mua có xuất hiện trong kết quả không?

- A. Có, với các cột đơn hàng là `NULL`
- B. Không, vì `JOIN order_items` loại những dòng có `o.order_id` là `NULL`
- C. Có, và được ghép với mọi dòng hàng
- D. Tùy vào thứ tự các cột trong `SELECT`

**Đáp án: B.** `JOIN` cần một dòng khớp, mà `NULL` không khớp với giá trị nào. Muốn giữ những khách này, `order_items` cũng phải được nối bằng `LEFT JOIN`.

#### Câu 4

Vì sao doanh thu theo danh mục nên tính bằng `SUM(oi.quantity * oi.unit_price)` thay vì `SUM(o.total_amount)`?

- A. Vì `total_amount` có thể là `NULL`
- B. Vì một đơn có thể có sản phẩm của nhiều danh mục, mà `total_amount` là tiền của **cả đơn**
- C. Vì `SUM` không dùng được với `total_amount`
- D. Hai cách cho cùng kết quả

**Đáp án: B.** Đơn 5 có cả điện thoại, tai nghe lẫn đồ sạc. Nếu cộng `total_amount` của nó vào từng danh mục, mỗi danh mục sẽ nhận trọn 8050, và tổng các danh mục sẽ vượt xa doanh thu thật. Bài I09 sẽ phân tích kỹ hiện tượng này.

#### Câu 5

Câu lệnh sau báo lỗi. Vì sao?

```sql
SELECT oi.order_id, p.product_name, cat.category_name
FROM order_items oi
JOIN categories cat ON cat.category_id = p.category_id
JOIN products p     ON p.product_id = oi.product_id;
```

- A. Vì không được nối quá ba bảng
- B. Vì điều kiện `ON` của `categories` dùng bảng `p`, mà lúc đó `p` chưa được nối vào
- C. Vì alias `cat` dài hơn ba ký tự
- D. Vì thiếu `WHERE`

**Đáp án: B.** Các `JOIN` được thêm vào lần lượt, nên điều kiện `ON` chỉ được dùng những bảng đã xuất hiện phía trước. Đổi chỗ hai dòng `JOIN`, đúng theo đường đi `order_items → products → categories`, là câu lệnh chạy được.

**Lỗi**

```text
Binder Error: Referenced table "p" not found!
Candidate tables: "cat"
```

### I07 · SELF JOIN: nhân viên và quản lý

#### Câu 1

Khóa nối nào cho ra các cặp (nhân viên, quản lý của nhân viên đó)?

- A. `e.employee_id = m.employee_id`
- B. `e.manager_id = m.employee_id`
- C. `e.employee_id = m.manager_id`
- D. `e.manager_id = m.manager_id`

**Đáp án: B.** Quản lý của `e` là người có mã bằng `e.manager_id`. C cho ra cặp (quản lý, cấp dưới); D ghép những đồng nghiệp có cùng quản lý; A ghép mỗi người với chính mình.

#### Câu 2

Có 17 nhân viên, và chỉ giám đốc không có quản lý. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT e.full_name, m.full_name AS quan_ly
FROM employees e
JOIN employees m ON e.manager_id = m.employee_id;
```

- A. 17
- B. 16
- C. 7
- D. 289

**Đáp án: B.** `JOIN` loại giám đốc, vì giám đốc không ghép được với quản lý nào. Dùng `LEFT JOIN` thì có đủ 17 dòng.

**Kết quả:**

| full_name | quan_ly |
|---|---|
| Trần Thu Hà | Nguyễn Minh Quân |
| Lê Hoàng Nam | Nguyễn Minh Quân |
| Phạm Ngọc Lan | Nguyễn Minh Quân |

*… và 13 dòng nữa*

#### Câu 3

Câu lệnh sau báo lỗi. Vì sao?

```sql
SELECT full_name
FROM employees
JOIN employees ON manager_id = employee_id;
```

- A. Vì không được nối một bảng với chính nó
- B. Vì hai bản sao của bảng không có tên riêng, nên hệ thống không biết mỗi cột thuộc bản nào
- C. Vì thiếu `WHERE`
- D. Vì `manager_id` có giá trị `NULL`

**Đáp án: B.** Self join hoàn toàn hợp lệ, nhưng mỗi bản sao cần một alias riêng, và mỗi cột cần ghi rõ thuộc alias nào.

**Lỗi**

```text
Binder Error: Ambiguous reference to column name "manager_id" (use: 'memory.main.employees.manager_id' or 'memory.main.employees.manager_id')
```

#### Câu 4

Bốn trưởng phòng có quản lý là giám đốc, thuộc phòng khác; thực tập sinh chưa có phòng ban; những người còn lại cùng phòng với quản lý của mình. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT e.full_name
FROM employees e
JOIN employees m ON e.manager_id = m.employee_id
WHERE e.department_id <> m.department_id;
```

- A. 4
- B. 5
- C. 16
- D. 0

**Đáp án: A.** Thực tập sinh có `department_id` là `NULL`, nên điều kiện là "không biết" và dòng bị loại. Muốn tính cả người đó, cần thêm `OR e.department_id IS NULL`.

**Kết quả:**

| full_name |
|---|
| Trần Thu Hà |
| Lê Hoàng Nam |
| Phạm Ngọc Lan |
| Võ Đức Thịnh |

#### Câu 5

Bạn muốn đếm số người dưới quyền trực tiếp của mỗi quản lý. Nên nhóm theo gì?

- A. `e.employee_id`
- B. `m.employee_id` (và `m.full_name` nếu hiển thị tên)
- C. `e.manager_id, e.employee_id`
- D. Không cần `GROUP BY`

**Đáp án: B.** Mỗi dòng ghép là một cặp (nhân viên, quản lý). Nhóm theo vai quản lý thì mỗi nhóm gồm đúng những cấp dưới của người đó. Nhóm theo `e.employee_id` thì mỗi nhóm chỉ có một dòng.

### I08 · CROSS JOIN: tạo mọi tổ hợp

#### Câu 1

Có 6 phòng ban và 9 danh mục. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(*) AS so_dong
FROM departments
CROSS JOIN categories;
```

- A. 6
- B. 9
- C. 15
- D. 54

**Đáp án: D.** Tích chéo cho 6 × 9 = 54 dòng.

**Kết quả:**

| so_dong |
|---|
| 54 |

#### Câu 2

Vì sao cần `CROSS JOIN` để làm báo cáo "số đơn mỗi nhân viên mỗi tháng" có cả những ô bằng 0?

- A. Vì `GROUP BY` không đếm được
- B. Vì `GROUP BY` chỉ tạo nhóm cho những tổ hợp có trong dữ liệu, còn `CROSS JOIN` tạo sẵn đủ mọi tổ hợp
- C. Vì `LEFT JOIN` không dùng được với bảng `months`
- D. Vì `CROSS JOIN` chạy nhanh hơn

**Đáp án: B.** Một ô (tháng, nhân viên) không có đơn nào sẽ không tự xuất hiện. Lưới tạo sẵn các ô, rồi `LEFT JOIN` điền số liệu vào.

#### Câu 3

Câu lệnh sau trả về gì?

```sql
SELECT COUNT(*) AS so_dong
FROM orders, customers;
```

- A. 38
- B. 15
- C. 570
- D. Báo lỗi vì thiếu điều kiện nối

**Đáp án: C.** Với cách viết dùng dấu phẩy, thiếu điều kiện nối sẽ tạo ra tích chéo 38 × 15, không báo lỗi.

**Kết quả:**

| so_dong |
|---|
| 570 |

#### Câu 4

Trong lưới tháng × nhân viên, điều kiện `o.status <> 'cancelled'` nên đặt ở đâu?

- A. `WHERE`
- B. `ON` của `LEFT JOIN orders`
- C. `GROUP BY`
- D. Đặt ở đâu cũng được

**Đáp án: B.** Đây là điều kiện trên bảng phải của `LEFT JOIN`. Đặt ở `WHERE` sẽ xóa mất những ô không có đơn nào, như bạn đã thấy ở bài I05.

#### Câu 5

Trong lưới tháng × nhân viên ở trên, nếu thay `COUNT(o.order_id)` bằng `COUNT(*)`, những ô không có đơn nào sẽ có giá trị bao nhiêu?

- A. 0
- B. 1
- C. `NULL`
- D. 15

**Đáp án: B.** Mỗi ô của lưới là một dòng ghép, kể cả khi phía `orders` toàn `NULL`. `COUNT(*)` đếm dòng đó, nên ra 1.

### I09 · Bẫy nhân dòng khi JOIN rồi SUM

#### Câu 1

Vì sao `SUM(o.total_amount)` sau khi nối `orders` với `order_items` lại cho kết quả sai?

- A. Vì `total_amount` có giá trị `NULL`
- B. Vì mỗi đơn xuất hiện một lần cho mỗi dòng hàng, nên `total_amount` bị cộng lặp
- C. Vì `JOIN` làm mất một số đơn
- D. Vì `SUM` không dùng được sau `JOIN`

**Đáp án: B.** Nối sang phía "nhiều" lặp lại dữ liệu của phía "một", và `SUM` cộng tất cả các bản lặp đó.

#### Câu 2

Đơn 5 có `total_amount` là 8050 và có 5 dòng hàng. Câu lệnh sau trả về gì?

```sql
SELECT SUM(o.total_amount) AS ket_qua
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_id = 5;
```

- A. 8050
- B. 40250
- C. 1610
- D. 5

**Đáp án: B.** 8050 bị cộng 5 lần, mỗi lần cho một dòng hàng.

**Kết quả:**

| ket_qua |
|---|
| 40250 |

#### Câu 3

Sau khi nối `orders` với `order_items`, biểu thức nào đếm đúng **số đơn**?

- A. `COUNT(*)`
- B. `COUNT(oi.product_id)`
- C. `COUNT(DISTINCT o.order_id)`
- D. `SUM(1)`

**Đáp án: C.** Mỗi dòng sau khi nối là một dòng hàng, nên A, B và D đều đếm số dòng hàng.

#### Câu 4

Sản phẩm 12 có 3 đánh giá và nằm trong 4 dòng hàng. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(*) AS so_dong
FROM products p
JOIN reviews r      ON r.product_id = p.product_id
JOIN order_items oi ON oi.product_id = p.product_id
WHERE p.product_id = 12;
```

- A. 3
- B. 4
- C. 7
- D. 12

**Đáp án: D.** Hai phía "nhiều" độc lập nhân chéo với nhau: 3 × 4 = 12 dòng.

**Kết quả:**

| so_dong |
|---|
| 12 |

#### Câu 5

Một đồng nghiệp sửa báo cáo tổng tiền theo khách bằng cách thay `SUM(o.total_amount)` thành `SUM(DISTINCT o.total_amount)`. Nhận xét nào đúng?

- A. Cách sửa đúng trong mọi trường hợp
- B. Cách sửa sai khi một khách có hai đơn trùng tổng tiền, vì chúng chỉ được cộng một lần
- C. Câu lệnh sẽ báo lỗi
- D. Kết quả không thay đổi

**Đáp án: B.** `DISTINCT` bỏ các giá trị trùng nhau, dù chúng thuộc về những đơn khác nhau. Cách đúng là không nối `order_items` khi không cần, hoặc tính tiền từ dòng hàng.

## Câu hỏi tổng hợp

### Câu 1

Có 15 khách hàng. Trong 4 đơn bị hủy, khách 5 có 2 đơn, khách 7 và khách 9 mỗi người 1 đơn. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT c.customer_id, o.order_id
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id AND o.status = 'cancelled';
```

- A. 4
- B. 15
- C. 16
- D. 38

**Đáp án: C.** Điều kiện trạng thái nằm ở `ON`, nên mọi khách đều được giữ. Khách 5 có 2 dòng, khách 7 và 9 mỗi người 1 dòng, 12 khách còn lại mỗi người 1 dòng `NULL`: 2 + 1 + 1 + 12 = 16.

**Kết quả:**

| customer_id | order_id |
|---|---|
| 5 | 30 |
| 7 | 22 |
| 9 | 12 |

*… và 13 dòng nữa*

### Câu 2

Bạn cần danh sách **mọi sản phẩm, kể cả sản phẩm chưa từng bán**, kèm tổng số chiếc đã bán. Cách nối nào đúng?

- A. `FROM order_items oi JOIN products p ON p.product_id = oi.product_id`
- B. `FROM products p LEFT JOIN order_items oi ON oi.product_id = p.product_id`
- C. `FROM products p JOIN order_items oi ON oi.product_id = p.product_id`
- D. `FROM products p CROSS JOIN order_items oi`

**Đáp án: B.** Bảng cần giữ đủ là `products`, nên nó đứng trước `LEFT JOIN`. A và C làm mất những sản phẩm chưa bán; D ghép mọi sản phẩm với mọi dòng hàng.

```sql
SELECT p.product_id, p.product_name, SUM(oi.quantity) AS so_chiec
FROM products p
LEFT JOIN order_items oi ON oi.product_id = p.product_id
GROUP BY p.product_id, p.product_name
ORDER BY p.product_id;
```

**Kết quả:**

| product_id | product_name | so_chiec |
|---|---|---|
| 1 | Áo thun nam basic | 9 |
| 2 | Áo sơ mi nữ | 5 |
| 3 | Áo khoác gió | 4 |

*… và 17 dòng nữa*

### Câu 3

Giám đốc là người duy nhất không có quản lý, và có 4 trưởng phòng báo cáo trực tiếp cho giám đốc. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(*) AS so_nguoi
FROM employees e
JOIN employees m ON e.manager_id = m.employee_id
WHERE m.manager_id IS NULL;
```

- A. 1
- B. 4
- C. 16
- D. 17

**Đáp án: B.** `m` là quản lý của `e`. Điều kiện `m.manager_id IS NULL` nghĩa là quản lý đó không có quản lý nào, tức là giám đốc. Vậy câu lệnh đếm những người báo cáo trực tiếp cho giám đốc.

**Kết quả:**

| so_nguoi |
|---|
| 4 |

### Câu 4

Có ba đơn `pending`: đơn 36 (660, một dòng hàng), đơn 37 (150, một dòng hàng) và đơn 38 (770, hai dòng hàng). Tổng tiền đúng là 1580. Câu lệnh sau trả về gì?

```sql
SELECT SUM(o.total_amount) AS ket_qua
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.status = 'pending';
```

- A. 1580
- B. 2350
- C. 3160
- D. 770

**Đáp án: B.** Đơn 38 xuất hiện hai lần trong bảng ghép, nên bị cộng hai lần: 660 + 150 + 770 × 2 = 2350.

**Kết quả:**

| ket_qua |
|---|
| 2350 |

### Câu 5

Câu lệnh sau trả về gì?

```sql
SELECT COUNT(*) AS so_dong
FROM months m
CROSS JOIN departments d
WHERE m.year = 2025;
```

- A. 6
- B. 12
- C. 72
- D. 144

**Đáp án: C.** 12 tháng của năm 2025 × 6 phòng ban = 72 dòng. `WHERE` chỉ lọc trên `months`, nên mọi phòng ban vẫn được giữ.

**Kết quả:**

| so_dong |
|---|
| 72 |

### Câu 6

Bạn muốn liệt kê **mọi** phòng ban cùng tên các nhân viên và tên quản lý của từng nhân viên. Phòng Pháp chế chưa có ai. Câu lệnh nào giữ được phòng Pháp chế?

- A. `FROM departments d LEFT JOIN employees e ON … JOIN employees m ON e.manager_id = m.employee_id`
- B. `FROM departments d LEFT JOIN employees e ON … LEFT JOIN employees m ON e.manager_id = m.employee_id`
- C. `FROM departments d JOIN employees e ON … LEFT JOIN employees m ON e.manager_id = m.employee_id`
- D. Cả A và B

**Đáp án: B.** Phòng Pháp chế chỉ có một dòng với `e.manager_id` là `NULL`. Ở A, phép `JOIN` thứ hai loại dòng đó; ở C, phép nối đầu tiên đã loại nó. Sau một `LEFT JOIN`, các bảng nối tiếp từ đó cũng phải là `LEFT JOIN`.

```sql
SELECT d.department_name, e.full_name AS nhan_vien, m.full_name AS quan_ly
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
LEFT JOIN employees m ON e.manager_id = m.employee_id
WHERE d.department_id = 6;
```

**Kết quả:**

| department_name | nhan_vien | quan_ly |
|---|---|---|
| Pháp chế | NULL | NULL |
