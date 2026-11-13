# Subquery trả về một giá trị

*4 phút đọc*

Phòng nhân sự hỏi: "Những ai đang có lương cao hơn mức trung bình của công ty?" Bạn biết cách tính lương trung bình, nên làm ngay hai bước. Bước một, chạy `SELECT AVG(salary) FROM employees` và nhận được 23176.47. Bước hai, chép con số đó vào câu lệnh thứ hai: `WHERE salary > 23176.47`.

Cách này cho ra đúng kết quả, nhưng có hai vấn đề. Bạn phải chép số bằng tay, và rất dễ chép nhầm. Tệ hơn, tháng sau có người được tăng lương, mức trung bình thay đổi, và câu lệnh của bạn vẫn chạy với con số cũ, cho ra kết quả sai mà không ai hay biết. Còn nếu thử viết gọn thành `WHERE salary > AVG(salary)`, bạn sẽ gặp lại lỗi quen thuộc từ bài B43: hàm tổng hợp không được dùng trong `WHERE`.

Lời giải là đặt câu lệnh thứ nhất **vào bên trong** câu lệnh thứ hai. Một câu lệnh `SELECT` nằm trong một câu lệnh khác được gọi là **subquery** (truy vấn con).

## Đặt một câu lệnh vào trong câu lệnh khác

Đây là bước một, tính lương trung bình:

```sql
SELECT AVG(salary) AS luong_tb
FROM employees;
```

**Kết quả:**

| luong_tb |
|---|
| 23176.470588235294 |

Còn đây là câu lệnh hoàn chỉnh, với bước một nằm gọn trong dấu ngoặc ở chỗ con số từng đứng:

```sql
SELECT full_name, salary
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees)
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
| Võ Đức Thịnh | 25000 |

Có 7 người lương trên mức trung bình. Câu lệnh bên ngoài gọi là **truy vấn ngoài**, câu lệnh trong ngoặc là **truy vấn con**. Mỗi lần chạy, truy vấn con tính lại mức trung bình từ dữ liệu hiện tại, nên kết quả luôn đúng, dù lương có thay đổi bao nhiêu lần.

Truy vấn con trong ví dụ này trả về **đúng một dòng, một cột**, tức là một giá trị duy nhất. Loại truy vấn con này được gọi là **scalar subquery**, và bạn có thể đặt nó ở bất cứ chỗ nào cần một giá trị: trong `WHERE`, trong `SELECT`, hay trong `HAVING`.

> **Lưu ý.** Truy vấn con luôn phải nằm trong cặp dấu ngoặc đơn. Viết `WHERE salary > SELECT AVG(salary) FROM employees` sẽ gây lỗi cú pháp.

## Subquery trong SELECT

Đặt truy vấn con trong `SELECT` cho phép bạn so sánh mỗi dòng với một con số tổng của cả bảng. Chẳng hạn, mỗi người có lương cao hay thấp hơn mức trung bình bao nhiêu?

```sql
SELECT full_name, salary,
       ROUND(salary - (SELECT AVG(salary) FROM employees), 0) AS chenh_lech
FROM employees
ORDER BY chenh_lech DESC;
```

**Kết quả:**

| full_name | salary | chenh_lech |
|---|---|---|
| Nguyễn Minh Quân | 60000 | 36824.0 |
| Lê Hoàng Nam | 38000 | 14824.0 |
| Trần Thu Hà | 35000 | 11824.0 |
| Phạm Ngọc Lan | 32000 | 8824.0 |
| Đỗ Quang Huy | 28000 | 4824.0 |

*… và 12 dòng nữa*

Giám đốc cao hơn mức trung bình gần 37 nghìn; những người ở cuối danh sách có `chenh_lech` âm.

Một ứng dụng rất phổ biến là tính **tỷ trọng**: mỗi nhóm chiếm bao nhiêu phần trăm của tổng. Doanh thu từ các đơn đã giao chia theo phương thức thanh toán:

```sql
SELECT payment_method,
       SUM(total_amount) AS doanh_thu,
       ROUND(100.0 * SUM(total_amount)
             / (SELECT SUM(total_amount) FROM orders WHERE status = 'delivered'), 1) AS ty_le
FROM orders
WHERE status = 'delivered'
GROUP BY payment_method
ORDER BY doanh_thu DESC;
```

**Kết quả:**

| payment_method | doanh_thu | ty_le |
|---|---|---|
| card | 45540 | 64.7 |
| cod | 16550 | 23.5 |
| bank | 8330 | 11.8 |

Thanh toán bằng thẻ chiếm gần hai phần ba doanh thu, và ba tỷ lệ cộng lại đúng 100. Hãy để ý rằng truy vấn con có **cùng** điều kiện `status = 'delivered'` với truy vấn ngoài. Truy vấn con không "nhìn thấy" `WHERE` của truy vấn ngoài; nếu bạn quên điều kiện đó, mẫu số sẽ là tổng tiền của mọi đơn, và ba tỷ lệ chỉ cộng lại được khoảng 78.

> **Lưu ý.** Nhớ nhân với `100.0` chứ không phải `100` khi tính phần trăm. Trên nhiều hệ quản trị, phép chia hai số nguyên cho ra số nguyên, như bạn đã thấy ở bài B26.

## Subquery trong HAVING

Truy vấn con cũng dùng được trong `HAVING`, để so sánh mỗi **nhóm** với một con số của cả bảng. Những phòng ban nào có lương trung bình cao hơn mức trung bình của toàn công ty?

```sql
SELECT d.department_name, ROUND(AVG(e.salary), 0) AS luong_tb
FROM employees e
JOIN departments d ON e.department_id = d.department_id
GROUP BY d.department_name
HAVING AVG(e.salary) > (SELECT AVG(salary) FROM employees)
ORDER BY luong_tb DESC;
```

**Kết quả:**

| department_name | luong_tb |
|---|---|
| Ban Giám đốc | 60000.0 |
| Kỹ thuật | 28500.0 |

Chỉ Ban Giám đốc và phòng Kỹ thuật. Ở đây có hai mức trung bình khác nhau: `AVG(e.salary)` trong `HAVING` là trung bình của **từng phòng**, còn `AVG(salary)` trong truy vấn con là trung bình của **cả công ty**, vì truy vấn con chạy độc lập trên toàn bộ bảng `employees`.

## Câu lệnh được xử lý như thế nào?

Hãy xem lại câu lệnh tìm người lương trên trung bình:

```sql
SELECT full_name, salary
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees)
ORDER BY salary DESC;
```

**Bước 1 – Truy vấn con.** Hệ thống tính `SELECT AVG(salary) FROM employees` và nhận được một giá trị duy nhất, khoảng 23176.47. Truy vấn con này không phụ thuộc vào truy vấn ngoài, nên chỉ cần tính một lần.

**Kết quả:**

| luong_tb |
|---|
| 23176.470588235294 |

**Bước 2 – FROM employees.** Truy vấn ngoài lấy toàn bộ 17 nhân viên.

**Bước 3 – WHERE salary > 23176.47.** Truy vấn con giờ đã được thay bằng giá trị của nó, nên điều kiện trở thành một phép so sánh bình thường. Còn lại 7 người.

**Bước 4 – SELECT, ORDER BY.** Chọn cột và sắp lương giảm dần.

**Kết quả:**

| full_name | salary |
|---|---|
| Nguyễn Minh Quân | 60000 |
| Lê Hoàng Nam | 38000 |
| Trần Thu Hà | 35000 |
| Phạm Ngọc Lan | 32000 |
| Đỗ Quang Huy | 28000 |
| Lý Thanh Tâm | 28000 |
| Võ Đức Thịnh | 25000 |

## Khi truy vấn con không trả về đúng một giá trị

Một scalar subquery phải trả về **tối đa một dòng**, và **đúng một cột**. Nếu không, bạn sẽ gặp một trong ba tình huống sau.

**Nhiều dòng: báo lỗi.** Bạn muốn tìm người lương cao hơn nhân viên phòng Kinh doanh, nhưng phòng đó có 5 người, nên truy vấn con trả về 5 lương. Hệ thống không biết phải so sánh với giá trị nào:

```sql
SELECT full_name
FROM employees
WHERE salary > (SELECT salary FROM employees WHERE department_id = 2);
```

**Lỗi**

```text
Invalid Input Error: More than one row returned by a subquery used as an expression - scalar subqueries can only return a single row.
Use "SET scalar_subquery_error_on_multiple_rows=false" to revert to previous behavior of returning a random row.
```

Muốn so sánh với **cả một danh sách** giá trị, bạn cần những công cụ của bài sau, I21. Còn nếu ý bạn là "cao hơn người lương cao nhất phòng Kinh doanh", hãy viết rõ điều đó: `(SELECT MAX(salary) FROM employees WHERE department_id = 2)`.

**Nhiều cột: báo lỗi.** `(SELECT MIN(salary), MAX(salary) FROM employees)` trả về hai giá trị trên một dòng, và cũng không dùng được như một giá trị duy nhất.

**Không có dòng nào: giá trị là `NULL`.** Phòng Pháp chế chưa có ai, nên truy vấn con dưới đây không trả về dòng nào. Khi đó, giá trị của nó là `NULL`, phép so sánh với `NULL` là "không biết", và kết quả không có dòng nào, cũng không có lỗi nào:

```sql
SELECT full_name
FROM employees
WHERE salary > (SELECT salary FROM employees WHERE department_id = 6);
```

**Kết quả:**

*(Không có dòng nào)*

| full_name |
|---|

## Kết luận

Subquery giúp bạn dùng kết quả của một câu lệnh ngay bên trong một câu lệnh khác:

- truy vấn con là một câu `SELECT` đặt trong dấu ngoặc, nằm bên trong một câu lệnh khác;
- scalar subquery trả về đúng một giá trị, và dùng được ở mọi chỗ cần một giá trị: `WHERE`, `SELECT`, `HAVING`;
- truy vấn con tính lại từ dữ liệu hiện tại mỗi lần chạy, an toàn hơn nhiều so với chép số bằng tay;
- truy vấn con chạy độc lập, không "nhìn thấy" `WHERE` của truy vấn ngoài; điều kiện nào cần thì phải viết lại bên trong;
- trả về nhiều dòng hay nhiều cột thì báo lỗi; không có dòng nào thì giá trị là `NULL`.

## Quiz

### Câu 1

Vì sao câu lệnh sau báo lỗi?

```sql
SELECT full_name
FROM employees
WHERE salary > AVG(salary);
```

- A. Vì `AVG` chỉ dùng được với cột số thập phân
- B. Vì hàm tổng hợp không được dùng trong `WHERE`; cần tính mức trung bình bằng một truy vấn con
- C. Vì thiếu `GROUP BY`
- D. Vì `salary` có giá trị `NULL`

**Đáp án: B.** `WHERE` lọc từng dòng trước khi nhóm, nên chưa thể tính hàm tổng hợp ở bước đó. Truy vấn con `(SELECT AVG(salary) FROM employees)` tính mức trung bình riêng, rồi đưa kết quả vào phép so sánh.

**Lỗi**

```text
Binder Error: WHERE clause cannot contain aggregates!
```

### Câu 2

Một scalar subquery phải trả về gì?

- A. Đúng một dòng và một cột, hoặc không có dòng nào
- B. Một hoặc nhiều dòng, nhưng chỉ một cột
- C. Một dòng với số cột tùy ý
- D. Một bảng bất kỳ

**Đáp án: A.** Nhiều dòng hoặc nhiều cột đều gây lỗi; không có dòng nào thì giá trị của truy vấn con là `NULL`.

### Câu 3

Phòng Pháp chế (mã 6) chưa có nhân viên nào. Câu lệnh sau trả về gì?

```sql
SELECT full_name
FROM employees
WHERE salary > (SELECT MAX(salary) FROM employees WHERE department_id = 6);
```

- A. Mọi nhân viên
- B. Không có dòng nào
- C. Báo lỗi vì truy vấn con không có dòng nào
- D. Chỉ giám đốc

**Đáp án: B.** `MAX` của một tập rỗng là `NULL`, như bạn đã biết từ bài B36. So sánh với `NULL` cho kết quả "không biết", nên không dòng nào được giữ.

**Kết quả:**

*(Không có dòng nào)*

| full_name |
|---|

### Câu 4

Bạn tính tỷ trọng doanh thu của từng phương thức thanh toán, **chỉ tính đơn đã giao**:

```sql
SELECT payment_method,
       100.0 * SUM(total_amount) / (SELECT SUM(total_amount) FROM orders) AS ty_le
FROM orders
WHERE status = 'delivered'
GROUP BY payment_method;
```

Các tỷ lệ cộng lại chỉ được khoảng 78. Vì sao?

- A. Vì phải nhân với `100` thay vì `100.0`
- B. Vì truy vấn con không có điều kiện `status = 'delivered'`, nên mẫu số là tổng tiền của mọi đơn
- C. Vì `GROUP BY` làm mất một số đơn
- D. Vì `SUM` bỏ qua các đơn có `NULL`

**Đáp án: B.** Truy vấn con chạy độc lập và không dùng `WHERE` của truy vấn ngoài. Mẫu số phải được lọc giống hệt tử số.

### Câu 5

Câu lệnh nào tìm đúng những sản phẩm có giá **bằng** giá cao nhất?

- A. `SELECT product_name FROM products WHERE price = MAX(price);`
- B. `SELECT product_name FROM products WHERE price = (SELECT MAX(price) FROM products);`
- C. `SELECT product_name, MAX(price) FROM products;`
- D. `SELECT MAX(product_name) FROM products;`

**Đáp án: B.** A dùng hàm tổng hợp trong `WHERE`; C trộn cột không tổng hợp với hàm tổng hợp mà không có `GROUP BY`; D trả về tên lớn nhất theo thứ tự chữ cái, chẳng liên quan gì đến giá.

## Thực hành

### Bài 1. Sản phẩm đắt hơn mức trung bình

Liệt kê những sản phẩm có giá cao hơn giá trung bình của mọi sản phẩm: `product_name`, `price`. Sắp giá giảm dần.

Gợi ý: so sánh `price` với một truy vấn con tính `AVG(price)`.

**Lời giải**

```sql
SELECT product_name, price
FROM products
WHERE price > (SELECT AVG(price) FROM products)
ORDER BY price DESC;
```

**Kết quả:**

| product_name | price |
|---|---|
| Điện thoại Nova 5 Pro | 8990 |
| Điện thoại Nova 5 | 5990 |
| Đồng hồ thông minh Fit | 2490 |
| Nồi chiên không dầu | 1890 |

Chỉ có 4 sản phẩm, vì giá trung bình (khoảng 1345) bị kéo lên bởi hai chiếc điện thoại rất đắt. Sản phẩm chưa có giá không ảnh hưởng đến mức trung bình, vì `AVG` bỏ qua `NULL`; bản thân nó cũng không xuất hiện trong kết quả, vì `NULL > 1345` là "không biết".

### Bài 2. Đơn hàng mới nhất

Hiển thị đơn hàng được đặt gần đây nhất, kèm tên khách: `order_id`, `order_date`, `full_name`, `status`, `total_amount`.

Gợi ý: ngày đặt của đơn mới nhất là `MAX(order_date)`. Dùng nó trong `WHERE` của một câu lệnh có nối `customers`.

**Lời giải**

```sql
SELECT o.order_id, o.order_date, c.full_name, o.status, o.total_amount
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_date = (SELECT MAX(order_date) FROM orders);
```

**Kết quả:**

| order_id | order_date | full_name | status | total_amount |
|---|---|---|---|---|
| 38 | 2025-12-28 | Vũ Thị Em | pending | 770 |

Đơn 38, đặt ngày 28/12/2025, vẫn đang chờ xử lý. Bạn cũng có thể dùng `ORDER BY o.order_date DESC LIMIT 1`, nhưng cách dùng truy vấn con có một ưu điểm: nếu hai đơn cùng được đặt vào ngày mới nhất, nó trả về cả hai, còn `LIMIT 1` chỉ giữ một đơn và bỏ qua đơn kia.

### Bài 3. Tỷ trọng quỹ lương theo phòng ban

Với mỗi phòng ban, hiển thị `department_name`, quỹ lương (`quy_luong`) và tỷ trọng của nó trong tổng quỹ lương của công ty (`ty_le`, tính theo phần trăm, làm tròn một chữ số thập phân). Sắp `ty_le` giảm dần. Mọi nhân viên đều phải được tính, kể cả người chưa có phòng ban.

Gợi ý: mẫu số là một truy vấn con tính tổng lương của cả công ty. Để tính cả người chưa có phòng ban, kiểu nối nào là phù hợp?

**Lời giải**

```sql
SELECT d.department_name,
       SUM(e.salary) AS quy_luong,
       ROUND(100.0 * SUM(e.salary) / (SELECT SUM(salary) FROM employees), 1) AS ty_le
FROM employees e
LEFT JOIN departments d ON e.department_id = d.department_id
GROUP BY d.department_name
ORDER BY ty_le DESC;
```

**Kết quả:**

| department_name | quy_luong | ty_le |
|---|---|---|
| Kỹ thuật | 114000 | 28.9 |
| Kinh doanh | 100000 | 25.4 |
| Marketing | 67000 | 17.0 |
| Ban Giám đốc | 60000 | 15.2 |
| Kho vận | 47000 | 11.9 |
| NULL | 6000 | 1.5 |

Phòng Kỹ thuật chiếm tỷ trọng lớn nhất, gần 29%. Dòng cuối, với `department_name` là `NULL`, là lương của thực tập sinh chưa có phòng ban, chiếm 1,5%. Nếu dùng `JOIN`, dòng đó biến mất, và các tỷ lệ chỉ cộng lại được 98,5%. Kiểm tra xem các tỷ lệ có cộng lại thành 100 hay không là một cách rất tốt để phát hiện dữ liệu bị bỏ sót.
