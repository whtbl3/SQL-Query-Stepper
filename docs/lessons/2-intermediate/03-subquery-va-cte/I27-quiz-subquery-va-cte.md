# Quiz: Subquery & CTE

Chương này đã cho bạn một khả năng hoàn toàn mới: dùng kết quả của một câu lệnh ngay bên trong một câu lệnh khác. Bạn đã gặp truy vấn con trả về một giá trị, truy vấn con trả về cả một danh sách cùng các toán tử `IN`, `ANY`, `ALL`, bảng dẫn xuất trong `FROM`, truy vấn con tương quan, `EXISTS` và `NOT EXISTS`, và cuối cùng là CTE để viết những câu lệnh nhiều bước. Bài quiz này gom lại câu hỏi của từng bài, rồi kết thúc bằng vài câu hỏi tổng hợp, nơi bạn phải chọn đúng loại truy vấn con cho từng tình huống.

## Ôn lại quiz của từng bài

### I20 · Subquery trả về một giá trị

#### Câu 1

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

#### Câu 2

Một scalar subquery phải trả về gì?

- A. Đúng một dòng và một cột, hoặc không có dòng nào
- B. Một hoặc nhiều dòng, nhưng chỉ một cột
- C. Một dòng với số cột tùy ý
- D. Một bảng bất kỳ

**Đáp án: A.** Nhiều dòng hoặc nhiều cột đều gây lỗi; không có dòng nào thì giá trị của truy vấn con là `NULL`.

#### Câu 3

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

#### Câu 4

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

#### Câu 5

Câu lệnh nào tìm đúng những sản phẩm có giá **bằng** giá cao nhất?

- A. `SELECT product_name FROM products WHERE price = MAX(price);`
- B. `SELECT product_name FROM products WHERE price = (SELECT MAX(price) FROM products);`
- C. `SELECT product_name, MAX(price) FROM products;`
- D. `SELECT MAX(product_name) FROM products;`

**Đáp án: B.** A dùng hàm tổng hợp trong `WHERE`; C trộn cột không tổng hợp với hàm tổng hợp mà không có `GROUP BY`; D trả về tên lớn nhất theo thứ tự chữ cái, chẳng liên quan gì đến giá.

### I21 · Subquery nhiều dòng: IN, ANY, ALL

#### Câu 1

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

#### Câu 2

Câu lệnh nào **tương đương** với `WHERE customer_id IN (SELECT customer_id FROM orders)`?

- A. `WHERE customer_id = ALL (SELECT customer_id FROM orders)`
- B. `WHERE customer_id = ANY (SELECT customer_id FROM orders)`
- C. `WHERE customer_id > ANY (SELECT customer_id FROM orders)`
- D. `WHERE customer_id <> ALL (SELECT customer_id FROM orders)`

**Đáp án: B.** `= ANY` nghĩa là bằng ít nhất một phần tử, đúng như `IN`. D tương đương với `NOT IN`.

#### Câu 3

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

#### Câu 4

Lương của phòng Kinh doanh là 35000, 15000, 15000, 22000 và 13000. Điều kiện `salary > ANY (SELECT salary FROM employees WHERE department_id = 2)` tương đương với điều kiện nào?

- A. `salary > 35000`
- B. `salary > 13000`
- C. `salary > 20000`
- D. `salary IN (35000, 15000, 22000, 13000)`

**Đáp án: B.** Lớn hơn **ít nhất một** phần tử là lớn hơn phần tử nhỏ nhất. A tương đương với `> ALL`.

#### Câu 5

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

### I22 · Subquery trong FROM

#### Câu 1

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

#### Câu 2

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

#### Câu 3

Trong câu lệnh ở Câu 2, nếu bỏ alias `AS so_don` trong truy vấn con thì sao?

- A. Không sao, truy vấn ngoài vẫn gọi được `so_don`
- B. Truy vấn ngoài không còn tên `so_don` để gọi, nên `MAX(so_don)` báo lỗi
- C. Kết quả thành `NULL`
- D. Kết quả thành tổng số đơn

**Đáp án: B.** Truy vấn ngoài chỉ biết các cột của bảng dẫn xuất qua tên của chúng. Cột tính toán không có alias thì không có cái tên `so_don` nào để gọi.

#### Câu 4

Vì sao "chi tiêu trung bình mỗi khách" (khoảng 6402) lớn hơn nhiều so với "giá trị trung bình mỗi đơn" (khoảng 2428)?

- A. Vì một trong hai câu lệnh bị nhân dòng
- B. Vì mỗi khách có thể có nhiều đơn, nên tổng tiền của một khách thường lớn hơn giá trị một đơn
- C. Vì `AVG` bỏ qua các đơn có `NULL`
- D. Vì hai con số dùng hai loại tiền khác nhau

**Đáp án: B.** Hai câu hỏi lấy trung bình trên hai đơn vị khác nhau: một bên là khách hàng, một bên là đơn hàng.

#### Câu 5

Bạn muốn liệt kê những sản phẩm có giá cao hơn giá trung bình **của danh mục mình**. Cách nào hợp lý?

- A. `WHERE price > AVG(price)`
- B. `WHERE price > (SELECT AVG(price) FROM products)`
- C. Tính giá trung bình theo `category_id` trong một bảng dẫn xuất, nối với `products` theo `category_id`, rồi so sánh
- D. `GROUP BY category_id HAVING price > AVG(price)`

**Đáp án: C.** A báo lỗi; B so sánh với giá trung bình của **mọi** sản phẩm; D không hợp lệ vì `price` không phải cột nhóm. C đưa giá trung bình của từng danh mục lên đúng dòng của từng sản phẩm.

### I23 · Correlated subquery

#### Câu 1

Điều gì làm cho một truy vấn con trở thành truy vấn con **tương quan**?

- A. Nó nằm trong `WHERE`
- B. Nó dùng một cột của bảng ở truy vấn ngoài
- C. Nó có hàm tổng hợp
- D. Nó trả về nhiều dòng

**Đáp án: B.** Truy vấn con tương quan tham chiếu tới dòng hiện tại của truy vấn ngoài, nên giá trị của nó thay đổi theo từng dòng.

#### Câu 2

Câu lệnh sau trả về gì?

```sql
SELECT o.order_id, o.customer_id, o.total_amount
FROM orders o
WHERE o.total_amount = (
    SELECT MAX(o2.total_amount)
    FROM orders o2
    WHERE o2.customer_id = o.customer_id
);
```

- A. Đơn hàng có giá trị lớn nhất của cả cửa hàng
- B. Với mỗi khách, (các) đơn hàng có giá trị lớn nhất của khách đó
- C. Mọi đơn hàng
- D. Báo lỗi vì bảng `orders` xuất hiện hai lần

**Đáp án: B.** Truy vấn con tìm giá trị lớn nhất trong các đơn của **cùng khách** với đơn đang xét.

#### Câu 3

Trong câu lệnh của Câu 2, khách 5 có hai đơn cùng giá trị 990, cũng là giá trị lớn nhất trong các đơn của khách này. Khách 5 xuất hiện mấy lần trong kết quả?

- A. 0
- B. 1
- C. 2
- D. 3

**Đáp án: C.** Cả hai đơn đều có `total_amount` bằng giá trị lớn nhất, nên cả hai đều thỏa điều kiện. Khi có đồng hạng, cách viết này giữ lại mọi dòng đồng hạng.

```sql
SELECT o.order_id, o.customer_id, o.total_amount
FROM orders o
WHERE o.total_amount = (
    SELECT MAX(o2.total_amount)
    FROM orders o2
    WHERE o2.customer_id = o.customer_id
)
AND o.customer_id = 5;
```

**Kết quả:**

| order_id | customer_id | total_amount |
|---|---|---|
| 18 | 5 | 990 |
| 30 | 5 | 990 |

#### Câu 4

Khách 11 chưa có đơn nào. Trong câu lệnh dưới đây, `so_don` của khách 11 là bao nhiêu?

```sql
SELECT c.customer_id,
       (SELECT COUNT(*) FROM orders o WHERE o.customer_id = c.customer_id) AS so_don
FROM customers c;
```

- A. 0
- B. 1
- C. `NULL`
- D. Khách 11 không xuất hiện trong kết quả

**Đáp án: A.** Truy vấn con đếm số đơn thật của khách 11, và không có đơn nào. Truy vấn ngoài lấy từ `customers`, nên khách 11 vẫn có mặt.

#### Câu 5

Vì sao câu lệnh sau chỉ trả về giám đốc, thay vì người lương cao nhất của mỗi phòng?

```sql
SELECT full_name
FROM employees
WHERE salary = (SELECT MAX(salary) FROM employees WHERE department_id = department_id);
```

- A. Vì `MAX` bỏ qua `NULL`
- B. Vì trong truy vấn con, cả hai vế `department_id` đều được hiểu là cột của bảng trong truy vấn con, nên điều kiện luôn đúng
- C. Vì thiếu `GROUP BY department_id`
- D. Vì giám đốc là người duy nhất có phòng ban

**Đáp án: B.** Tên cột không ghi rõ bảng được gán cho bảng gần nhất. Cần đặt alias cho hai bảng và viết `e2.department_id = e.department_id`.

### I24 · EXISTS và NOT EXISTS

#### Câu 1

`EXISTS (truy vấn con)` đúng khi nào?

- A. Khi truy vấn con trả về giá trị khác `NULL`
- B. Khi truy vấn con trả về ít nhất một dòng
- C. Khi truy vấn con trả về đúng một dòng
- D. Khi truy vấn con trả về giá trị 1

**Đáp án: B.** `EXISTS` chỉ kiểm tra có dòng nào hay không. Một dòng chứa toàn `NULL` vẫn là một dòng, và vẫn làm `EXISTS` đúng.

#### Câu 2

Hai câu lệnh sau, một câu dùng `SELECT 1` và một câu dùng `SELECT *` trong truy vấn con của `EXISTS`, khác nhau thế nào về kết quả?

- A. Câu dùng `SELECT *` trả về nhiều cột hơn
- B. Câu dùng `SELECT 1` chỉ trả về những dòng có giá trị 1
- C. Không khác nhau: `EXISTS` không quan tâm truy vấn con chọn cột nào
- D. Câu dùng `SELECT *` báo lỗi

**Đáp án: C.** Các cột của truy vấn con không bao giờ xuất hiện trong kết quả; `EXISTS` chỉ dùng chúng để biết có dòng hay không.

#### Câu 3

Cột `manager_id` có một giá trị `NULL`. Câu lệnh nào tìm đúng 10 nhân viên không quản lý ai?

- A. `WHERE employee_id NOT IN (SELECT manager_id FROM employees)`
- B. `WHERE NOT EXISTS (SELECT 1 FROM employees s WHERE s.manager_id = e.employee_id)`
- C. `WHERE NOT EXISTS (SELECT 1 FROM employees s WHERE s.employee_id = e.employee_id)`
- D. `WHERE EXISTS (SELECT 1 FROM employees s WHERE s.manager_id = e.employee_id)`

**Đáp án: B.** A trả về 0 dòng vì bẫy `NULL`; C luôn sai, vì ai cũng tìm thấy chính mình; D tìm những người **có** quản lý ai đó.

#### Câu 4

Khách 5 có hai đơn bị hủy. Trong kết quả của câu lệnh dùng `EXISTS` để tìm khách có đơn bị hủy, khách 5 xuất hiện mấy lần?

- A. 0
- B. 1
- C. 2
- D. Tùy thứ tự các đơn

**Đáp án: B.** `EXISTS` chỉ trả lời "có" hoặc "không" cho mỗi khách. Ngược lại, nếu dùng `JOIN orders` mà không có `DISTINCT`, khách 5 sẽ xuất hiện hai lần.

#### Câu 5

Câu lệnh sau trả về gì?

```sql
SELECT d.department_name
FROM departments d
WHERE NOT EXISTS (
    SELECT 1
    FROM employees e
    WHERE e.department_id = d.department_id
);
```

- A. Những phòng ban có nhân viên
- B. Những phòng ban chưa có nhân viên nào
- C. Những nhân viên chưa có phòng ban
- D. Mọi phòng ban

**Đáp án: B.** Với mỗi phòng, truy vấn con tìm nhân viên của phòng đó; phòng nào không tìm thấy ai thì được giữ lại. Ở đây chỉ có phòng Pháp chế.

**Kết quả:**

| department_name |
|---|
| Pháp chế |

### I25 · CTE với WITH

#### Câu 1

Ưu điểm chính của CTE so với bảng dẫn xuất là gì?

- A. CTE luôn chạy nhanh hơn
- B. CTE được đặt tên trước và có thể dùng nhiều lần, giúp câu lệnh dễ đọc và không phải viết lặp lại
- C. CTE được lưu vào database để dùng lại sau
- D. CTE cho phép lồng hàm tổng hợp

**Đáp án: B.** CTE không lưu vào database (C sai), và không phải lúc nào cũng nhanh hơn (A sai). Lợi ích chính là sự rõ ràng và tránh lặp lại.

#### Câu 2

Câu lệnh sau trả về gì?

```sql
WITH so_don_khach AS (
    SELECT customer_id, COUNT(*) AS so_don
    FROM orders
    GROUP BY customer_id
)
SELECT MAX(so_don) AS nhieu_nhat
FROM so_don_khach;
```

- A. 38
- B. 11
- C. 5
- D. 1

**Đáp án: C.** CTE đếm số đơn của từng khách; câu lệnh chính lấy giá trị lớn nhất, là 5 đơn của khách 1.

**Kết quả:**

| nhieu_nhat |
|---|
| 5 |

#### Câu 3

Ngay sau câu lệnh ở Câu 2, bạn chạy một câu lệnh mới: `SELECT * FROM so_don_khach;`. Điều gì xảy ra?

- A. Trả về 11 dòng
- B. Trả về 1 dòng
- C. Báo lỗi, vì CTE chỉ tồn tại trong câu lệnh chứa nó
- D. Trả về 0 dòng

**Đáp án: C.** CTE không được lưu lại sau khi câu lệnh kết thúc.

#### Câu 4

Trong câu lệnh sau, CTE `chi_tieu` được dùng mấy lần?

```sql
WITH chi_tieu AS (
    SELECT customer_id, SUM(total_amount) AS tong_tien
    FROM orders
    GROUP BY customer_id
)
SELECT customer_id
FROM chi_tieu
WHERE tong_tien > (SELECT AVG(tong_tien) FROM chi_tieu);
```

- A. 0
- B. 1
- C. 2
- D. 3

**Đáp án: C.** Một lần trong `FROM` của câu lệnh chính, một lần trong truy vấn con tính mức trung bình. Phần định nghĩa sau `WITH` không phải là một lần dùng.

#### Câu 5

Câu lệnh nào viết đúng cú pháp CTE?

- A. `SELECT * FROM t WITH t AS (SELECT 1 AS x);`
- B. `WITH t AS (SELECT 1 AS x) SELECT * FROM t;`
- C. `WITH (SELECT 1 AS x) AS t SELECT * FROM t;`
- D. `CTE t = (SELECT 1 AS x); SELECT * FROM t;`

**Đáp án: B.** `WITH` đứng đầu câu lệnh, tiếp theo là tên CTE, từ khóa `AS`, truy vấn trong ngoặc, rồi mới đến câu lệnh chính.

### I26 · Nhiều CTE nối tiếp

#### Câu 1

Câu lệnh nào viết đúng cú pháp với hai CTE?

- A. `WITH a AS (SELECT 1 AS x) WITH b AS (SELECT 2 AS y) SELECT * FROM a, b;`
- B. `WITH a AS (SELECT 1 AS x), b AS (SELECT 2 AS y) SELECT * FROM a, b;`
- C. `WITH a AS (SELECT 1 AS x); b AS (SELECT 2 AS y); SELECT * FROM a, b;`
- D. `WITH a, b AS (SELECT 1 AS x, 2 AS y) SELECT * FROM a, b;`

**Đáp án: B.** Một từ `WITH`, các CTE cách nhau bằng dấu phẩy, rồi đến câu lệnh chính.

#### Câu 2

Trong một câu lệnh có ba CTE theo thứ tự `a`, `b`, `c`, CTE `b` được dùng những CTE nào?

- A. Chỉ `a`
- B. `a` và `c`
- C. Chỉ `c`
- D. Không được dùng CTE nào

**Đáp án: A.** Một CTE chỉ được dùng những CTE đứng trước nó. `c` có thể dùng cả `a` và `b`.

#### Câu 3

CTE `trung_binh` có đúng một dòng. Câu lệnh `SELECT … FROM doanh_so CROSS JOIN trung_binh` có bao nhiêu dòng, nếu `doanh_so` có 4 dòng?

- A. 1
- B. 4
- C. 5
- D. 16

**Đáp án: B.** Tích chéo cho 4 × 1 = 4 dòng. Mỗi dòng của `doanh_so` có thêm cột của `trung_binh`.

#### Câu 4

Báo cáo nhiều CTE của bạn cho kết quả sai. Cách nào giúp tìm ra bước gây lỗi nhanh nhất?

- A. Viết lại toàn bộ câu lệnh bằng bảng dẫn xuất
- B. Giữ phần `WITH`, tạm thay câu lệnh chính bằng `SELECT * FROM` từng CTE để xem kết quả trung gian
- C. Thêm `DISTINCT` vào mọi CTE
- D. Đổi thứ tự các CTE

**Đáp án: B.** Kiểm tra từng bước giúp khoanh vùng lỗi. A làm câu lệnh khó đọc hơn; C có thể che giấu lỗi; D có thể làm câu lệnh báo lỗi.

#### Câu 5

Vì sao CTE `doanh_so` trong bài cần điều kiện `employee_id IS NOT NULL`?

- A. Vì `SUM` không cộng được khi có `NULL`
- B. Vì các đơn online không có nhân viên sẽ tạo thành một nhóm `NULL`, và nhóm đó sẽ bị tính vào mức trung bình như một nhân viên
- C. Vì `GROUP BY` không nhóm được cột có `NULL`
- D. Không cần điều kiện đó; kết quả vẫn như nhau

**Đáp án: B.** `GROUP BY` coi mọi `NULL` là một nhóm, như bạn đã thấy ở bài B43. Nhóm này không phải một nhân viên, nên không thuộc về mức trung bình của các nhân viên kinh doanh.

## Câu hỏi tổng hợp

### Câu 1

Ghép mỗi câu hỏi với cách viết phù hợp nhất:

1. "Ai có lương cao hơn mức trung bình của **cả công ty**?"
2. "Ai có lương cao hơn mức trung bình của **phòng mình**?"
3. "Khách nào **chưa** có đơn nào?"

- A. 1 → truy vấn con tương quan; 2 → truy vấn con thường; 3 → `IN`
- B. 1 → truy vấn con trả về một giá trị; 2 → truy vấn con tương quan (hoặc nối với bảng dẫn xuất); 3 → `NOT EXISTS`
- C. 1 → `EXISTS`; 2 → `UNION`; 3 → `INTERSECT`
- D. 1 → `NOT IN`; 2 → `ALL`; 3 → `ANY`

**Đáp án: B.** Mức trung bình của cả công ty là một giá trị duy nhất, chỉ cần tính một lần. Mức trung bình của phòng thay đổi theo từng người, nên cần truy vấn con tương quan, hoặc tính trước theo phòng trong một bảng dẫn xuất rồi nối vào. Câu hỏi "chưa có" an toàn nhất với `NOT EXISTS`.

### Câu 2

Cột `manager_id` có một giá trị `NULL`. Hai câu lệnh sau trả về bao nhiêu dòng?

```sql
-- Câu lệnh (1)
SELECT COUNT(*) FROM employees e
WHERE e.employee_id NOT IN (SELECT manager_id FROM employees);

-- Câu lệnh (2)
SELECT COUNT(*) FROM employees e
WHERE NOT EXISTS (SELECT 1 FROM employees s WHERE s.manager_id = e.employee_id);
```

- A. (1) đếm được 10, (2) đếm được 10
- B. (1) đếm được 0, (2) đếm được 10
- C. (1) đếm được 10, (2) đếm được 0
- D. Cả hai đều báo lỗi

**Đáp án: B.** Mỗi câu lệnh trả về một dòng chứa con số đếm. `NOT IN` gặp `NULL` trong danh sách nên không giữ được dòng nào, và câu (1) đếm được 0. `NOT EXISTS` không bị ảnh hưởng, nên câu (2) đếm đúng 10 người không quản lý ai.

### Câu 3

Câu lệnh sau trả về gì?

```sql
WITH luong_phong AS (
    SELECT department_id, AVG(salary) AS luong_tb
    FROM employees
    GROUP BY department_id
)
SELECT COUNT(*) AS so_dong
FROM luong_phong;
```

Có 5 phòng ban có nhân viên, và một thực tập sinh chưa có phòng.

- A. 5
- B. 6
- C. 17
- D. 1

**Đáp án: B.** Năm phòng có nhân viên, cộng một nhóm `NULL` của thực tập sinh. `GROUP BY` coi `NULL` là một nhóm riêng, nên CTE có 6 dòng.

**Kết quả:**

| so_dong |
|---|
| 6 |

### Câu 4

Hai câu lệnh sau có cho cùng kết quả không?

```sql
-- Câu lệnh (1)
SELECT AVG(tong_tien)
FROM (
    SELECT customer_id, SUM(total_amount) AS tong_tien
    FROM orders
    GROUP BY customer_id
) t;

-- Câu lệnh (2)
WITH t AS (
    SELECT customer_id, SUM(total_amount) AS tong_tien
    FROM orders
    GROUP BY customer_id
)
SELECT AVG(tong_tien)
FROM t;
```

- A. Có: CTE và bảng dẫn xuất chỉ là hai cách viết của cùng một việc
- B. Không: CTE loại trùng, bảng dẫn xuất thì không
- C. Không: câu (2) báo lỗi vì thiếu alias
- D. Không: câu (1) báo lỗi vì lồng hàm tổng hợp

**Đáp án: A.** Mọi bảng dẫn xuất đều có thể viết lại thành CTE, và ngược lại. D sai vì `SUM` và `AVG` nằm ở hai câu `SELECT` khác nhau, không lồng vào nhau.

### Câu 5

Với mỗi khách hàng, bạn muốn hiển thị số đơn đã đặt, kể cả những khách có 0 đơn. Cách nào **sai**?

- A. `SELECT c.customer_id, (SELECT COUNT(*) FROM orders o WHERE o.customer_id = c.customer_id) FROM customers c`
- B. `SELECT c.customer_id, COUNT(o.order_id) FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id GROUP BY c.customer_id`
- C. `SELECT c.customer_id, COUNT(*) FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id GROUP BY c.customer_id`
- D. A và B đều đúng

**Đáp án: C.** Sau `LEFT JOIN`, khách chưa mua vẫn có một dòng ghép toàn `NULL` ở phía đơn hàng, nên `COUNT(*)` cho ra 1 thay vì 0. A đếm trực tiếp trong truy vấn con tương quan, B đếm một cột của bảng phải; cả hai đều cho ra 0.
