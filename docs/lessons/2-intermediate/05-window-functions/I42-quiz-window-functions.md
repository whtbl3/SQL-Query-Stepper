# Quiz: Window functions

Chương này giới thiệu một loại hàm hoàn toàn mới: window function, những hàm tính trên một nhóm dòng mà không gộp chúng lại. Bạn đã gặp `OVER`, `PARTITION BY` và `ORDER BY` trong cửa sổ; ba hàm xếp hạng `ROW_NUMBER`, `RANK`, `DENSE_RANK`; tổng lũy kế cùng window frame `ROWS` và `RANGE`; và cuối cùng là `LAG`, `LEAD` để so sánh một dòng với những dòng lân cận. Bài quiz này gom lại câu hỏi của từng bài, rồi kết thúc bằng vài câu hỏi tổng hợp.

## Ôn lại quiz của từng bài

### I38 · OVER, PARTITION BY, ORDER BY

#### Câu 1

Bảng `employees` có 17 dòng. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT department_id, AVG(salary) OVER (PARTITION BY department_id) AS tb
FROM employees;
```

- A. 1
- B. 6
- C. 17
- D. 5

**Đáp án: C.** Window function không gộp dòng: mỗi nhân viên vẫn là một dòng, chỉ có thêm cột `tb`. Nếu dùng `GROUP BY department_id`, bạn mới nhận được 6 dòng.

**Kết quả:**

| department_id | tb |
|---|---|
| 1 | 60000.0 |
| 2 | 20000.0 |
| 3 | 28500.0 |

*… và 14 dòng nữa*

#### Câu 2

`OVER ()` với cặp ngoặc rỗng nghĩa là gì?

- A. Câu lệnh báo lỗi vì thiếu `PARTITION BY`
- B. Cửa sổ gồm mọi dòng của kết quả
- C. Cửa sổ chỉ gồm dòng hiện tại
- D. Hàm được tính trước `WHERE`

**Đáp án: B.** Không có `PARTITION BY`, toàn bộ kết quả là một cửa sổ duy nhất.

#### Câu 3

Vì sao câu lệnh sau báo lỗi?

```sql
SELECT full_name
FROM employees
WHERE salary > AVG(salary) OVER ();
```

- A. Vì `AVG` không dùng được với `OVER`
- B. Vì window function được tính sau `WHERE`, nên không dùng được trong `WHERE`
- C. Vì thiếu `GROUP BY`
- D. Vì `OVER ()` cần có `ORDER BY`

**Đáp án: B.** Hãy tính window function trong một CTE, rồi lọc ở câu lệnh chính.

**Lỗi**

```text
Binder Error: WHERE clause cannot contain window functions!
```

#### Câu 4

Trong câu lệnh `SELECT full_name, COUNT(*) OVER (ORDER BY hire_date) FROM employees`, kết quả có được sắp theo `hire_date` không?

- A. Có, vì `ORDER BY` trong `OVER` sắp xếp cả kết quả
- B. Không chắc chắn: `ORDER BY` trong `OVER` chỉ quyết định thứ tự tính toán; muốn sắp kết quả, cần `ORDER BY` ở cuối câu lệnh
- C. Không, kết quả luôn được sắp theo `full_name`
- D. Câu lệnh báo lỗi

**Đáp án: B.** Hai `ORDER BY` có hai vai trò khác nhau. Hệ thống có thể tình cờ trả về các dòng theo thứ tự đó, nhưng chỉ `ORDER BY` cuối câu lệnh mới đảm bảo điều này.

#### Câu 5

Thực tập sinh có `department_id` là `NULL` và lương 6000. Trong kết quả của `AVG(salary) OVER (PARTITION BY department_id)`, dòng của thực tập sinh có giá trị bao nhiêu?

- A. `NULL`
- B. 6000
- C. Mức trung bình của cả công ty
- D. Dòng này bị loại khỏi kết quả

**Đáp án: B.** `PARTITION BY` coi các `NULL` là một nhóm. Thực tập sinh là người duy nhất trong phân vùng `NULL`, nên mức trung bình là chính lương của người đó.

### I39 · ROW_NUMBER, RANK, DENSE_RANK

#### Câu 1

Bốn người có lương 50, 40, 40, 30, sắp giảm dần. `RANK()` cho ra các hạng nào?

- A. 1, 2, 3, 4
- B. 1, 2, 2, 3
- C. 1, 2, 2, 4
- D. 1, 1, 2, 3

**Đáp án: C.** Hai người lương 40 đồng hạng 2, và hạng 3 bị bỏ qua. `DENSE_RANK()` sẽ cho 1, 2, 2, 3; `ROW_NUMBER()` sẽ cho 1, 2, 3, 4.

#### Câu 2

Với cùng dữ liệu ở Câu 1, `DENSE_RANK()` của người lương 30 là bao nhiêu?

- A. 2
- B. 3
- C. 4
- D. 1

**Đáp án: B.** `DENSE_RANK` không bỏ hạng: các mức lương 50, 40, 30 lần lượt có hạng 1, 2, 3.

#### Câu 3

Bạn cần lấy **đúng một** đơn hàng mới nhất của mỗi khách, kể cả khi một khách có hai đơn cùng ngày. Hàm nào phù hợp?

- A. `RANK()`
- B. `DENSE_RANK()`
- C. `ROW_NUMBER()`, với một khóa sắp xếp phụ như `order_id`
- D. `COUNT(*)`

**Đáp án: C.** `RANK` và `DENSE_RANK` cho hai đơn cùng ngày cùng hạng 1, nên lọc `hang = 1` sẽ ra hai dòng. `ROW_NUMBER` luôn cho đúng một dòng số 1 mỗi khách.

#### Câu 4

Vì sao câu lệnh sau báo lỗi?

```sql
SELECT full_name, salary
FROM employees
WHERE RANK() OVER (ORDER BY salary DESC) <= 3;
```

- A. Vì `RANK` cần tham số
- B. Vì window function không dùng được trong `WHERE`; cần tính trong CTE rồi lọc bên ngoài
- C. Vì thiếu `PARTITION BY`
- D. Vì `<= 3` phải viết thành `BETWEEN 1 AND 3`

**Đáp án: B.** Window function được tính sau `WHERE`.

**Lỗi**

```text
Binder Error: WHERE clause cannot contain window functions!
```

#### Câu 5

Câu lệnh sau trả về bao nhiêu dòng?

```sql
WITH xh AS (
    SELECT full_name,
           DENSE_RANK() OVER (ORDER BY salary DESC) AS hang
    FROM employees
)
SELECT full_name FROM xh WHERE hang <= 5;
```

Năm mức lương cao nhất là 60000, 38000, 35000, 32000 và 28000, trong đó mức 28000 có hai người.

- A. 4
- B. 5
- C. 6
- D. 7

**Đáp án: C.** Năm mức lương, nhưng mức thứ năm có hai người, nên có 6 dòng. Với `ROW_NUMBER`, bạn sẽ nhận đúng 5 dòng.

**Kết quả:**

| full_name |
|---|
| Nguyễn Minh Quân |
| Lê Hoàng Nam |
| Trần Thu Hà |
| Phạm Ngọc Lan |
| Đỗ Quang Huy |
| Lý Thanh Tâm |

### I40 · Tổng lũy kế và window frame: ROWS so với RANGE

#### Câu 1

Ba dòng có giá trị `x` lần lượt là 10, 20, 20 và được sắp theo `x`. `SUM(x) OVER (ORDER BY x)`, không ghi frame, cho ra gì?

- A. 10, 30, 50
- B. 10, 50, 50
- C. 50, 50, 50
- D. 10, 20, 20

**Đáp án: B.** Frame mặc định là `RANGE`: hai dòng có `x = 20` có cùng giá trị sắp xếp, nên cùng được tính "đến dòng hiện tại", và cùng nhận tổng 10 + 20 + 20 = 50.

#### Câu 2

Với cùng dữ liệu ở Câu 1, `SUM(x) OVER (ORDER BY x ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)` cho ra gì?

- A. 10, 30, 50
- B. 10, 50, 50
- C. 50, 50, 50
- D. 10, 20, 40

**Đáp án: A.** `ROWS` đếm theo từng dòng, nên lũy kế tăng từng bước.

#### Câu 3

Frame nào cho **trung bình trượt 3 tháng** (tháng hiện tại và hai tháng trước)?

- A. `ROWS BETWEEN 3 PRECEDING AND CURRENT ROW`
- B. `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`
- C. `ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING`
- D. `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`

**Đáp án: B.** Hai dòng trước cộng dòng hiện tại là ba dòng. A lấy bốn dòng; C lấy tháng trước, tháng này và tháng sau; D là lũy kế từ đầu.

#### Câu 4

Với frame `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`, dòng **đầu tiên** của phân vùng được tính trên bao nhiêu dòng?

- A. 0
- B. 1
- C. 2
- D. 3

**Đáp án: B.** Trước dòng đầu tiên không có dòng nào, nên frame chỉ gồm chính nó. Frame không tạo ra những dòng không tồn tại.

#### Câu 5

Bạn tính tổng lũy kế theo từng khách. Thành phần nào trong `OVER` khiến lũy kế bắt đầu lại từ đầu với mỗi khách?

- A. `ORDER BY order_date`
- B. `PARTITION BY customer_id`
- C. `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`
- D. `ORDER BY` ở cuối câu lệnh

**Đáp án: B.** `PARTITION BY` chia các dòng thành từng nhóm, và frame `UNBOUNDED PRECEDING` chỉ đi ngược về tới dòng đầu tiên **của phân vùng**.

### I41 · LAG, LEAD

#### Câu 1

Ba dòng có giá trị 10, 30, 60, sắp theo thứ tự đó. `LAG(x) OVER (ORDER BY x)` cho ra gì?

- A. 10, 30, 60
- B. `NULL`, 10, 30
- C. 30, 60, `NULL`
- D. `NULL`, 20, 30

**Đáp án: B.** Mỗi dòng nhận giá trị của dòng ngay trước nó; dòng đầu tiên không có dòng trước nên nhận `NULL`. C là kết quả của `LEAD`.

#### Câu 2

Với cùng dữ liệu, `LAG(x, 1, 0) OVER (ORDER BY x)` cho ra gì ở dòng đầu tiên?

- A. `NULL`
- B. 0
- C. 10
- D. 1

**Đáp án: B.** Tham số thứ ba là giá trị mặc định khi không có dòng ở khoảng cách đó.

#### Câu 3

Bạn tính khoảng cách giữa các lần mua của mỗi khách bằng `LAG(order_date) OVER (ORDER BY order_date)`, nhưng quên `PARTITION BY customer_id`. Điều gì xảy ra?

- A. Câu lệnh báo lỗi
- B. Mỗi đơn được so với đơn đặt ngay trước nó **của bất kỳ khách nào**, nên khoảng cách không còn ý nghĩa
- C. Kết quả vẫn đúng
- D. Mọi giá trị đều là `NULL`

**Đáp án: B.** Không có phân vùng, mọi đơn nằm trong cùng một cửa sổ, và "dòng trước" là đơn liền trước trong toàn bộ cửa hàng.

#### Câu 4

Bảng doanh thu theo tháng của bạn thiếu tháng 8 vì tháng đó không có đơn. Với dòng tháng 9, `LAG(doanh_thu) OVER (ORDER BY thang)` trả về gì?

- A. 0
- B. `NULL`
- C. Doanh thu của tháng 7
- D. Doanh thu của tháng 10

**Đáp án: C.** `LAG` lấy dòng đứng trước theo thứ tự, và trong bảng này, dòng đứng trước tháng 9 là tháng 7. Bắt đầu từ bảng lịch sẽ tránh được điều này.

#### Câu 5

Bảng doanh thu có đủ 24 tháng, từ 01/2024 đến 12/2025, sắp theo thời gian. Bạn muốn so sánh mỗi tháng của năm 2025 với cùng tháng năm 2024. Biểu thức nào đúng?

- A. `LAG(doanh_thu) OVER (ORDER BY month_start)`
- B. `LAG(doanh_thu, 12) OVER (ORDER BY month_start)`
- C. `LEAD(doanh_thu, 12) OVER (ORDER BY month_start)`
- D. `LAG(doanh_thu, 2024) OVER (ORDER BY month_start)`

**Đáp án: B.** Cùng kỳ năm trước nằm lùi 12 dòng. A là tháng liền trước; C nhìn tới 12 tháng sau.

## Câu hỏi tổng hợp

### Câu 1

Ghép mỗi yêu cầu với cách viết phù hợp nhất:

1. "Đặt lương trung bình của phòng lên dòng của từng nhân viên."
2. "Xếp hạng doanh thu các khách hàng; đồng tiền thì đồng hạng, và hạng sau bị bỏ qua."
3. "Doanh thu của tháng này chênh lệch bao nhiêu so với tháng trước?"
4. "Doanh thu lũy kế từ đầu năm đến từng tháng."

- A. 1 → `RANK()`; 2 → `AVG() OVER ()`; 3 → `LEAD`; 4 → `COUNT(*)`
- B. 1 → `AVG(salary) OVER (PARTITION BY department_id)`; 2 → `RANK()`; 3 → `LAG`; 4 → `SUM() OVER (ORDER BY … ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`
- C. 1 → `GROUP BY department_id`; 2 → `ROW_NUMBER()`; 3 → `LAG`; 4 → `SUM() OVER ()`
- D. 1 → `AVG(salary) OVER (ORDER BY salary)`; 2 → `DENSE_RANK()`; 3 → `LEAD`; 4 → `MAX() OVER ()`

**Đáp án: B.** `GROUP BY` ở C gộp mất các dòng; `ROW_NUMBER` không cho đồng hạng; `SUM() OVER ()` cho tổng cả năm trên mọi dòng, không phải lũy kế.

### Câu 2

Câu lệnh sau trả về bao nhiêu dòng, và cột `n` có giá trị gì?

```sql
SELECT full_name, COUNT(*) OVER () AS n
FROM employees
WHERE department_id = 2;
```

- A. 1 dòng, `n` bằng 5
- B. 5 dòng, `n` bằng 5 ở mọi dòng
- C. 5 dòng, `n` lần lượt là 1, 2, 3, 4, 5
- D. 17 dòng, `n` bằng 17

**Đáp án: B.** `WHERE` chạy trước, để lại 5 người; cửa sổ `OVER ()` gồm cả 5 dòng đó, và không có `ORDER BY` nên không có lũy kế. C là kết quả của `COUNT(*) OVER (ORDER BY …)` khi không có giá trị trùng.

**Kết quả:**

| full_name | n |
|---|---|
| Trần Thu Hà | 5 |
| Đặng Thị Mai | 5 |
| Bùi Văn Long | 5 |

*… và 2 dòng nữa*

### Câu 3

Bạn muốn lấy sản phẩm đắt nhất của mỗi danh mục, mỗi danh mục **đúng một** sản phẩm. Cách nào đúng?

- A. `SELECT … FROM products WHERE ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY price DESC) = 1`
- B. Tính `ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY price DESC NULLS LAST, product_id)` trong một CTE, rồi lọc `= 1` ở câu lệnh chính
- C. Tính `RANK() OVER (PARTITION BY category_id ORDER BY price DESC)` trong một CTE, rồi lọc `= 1`
- D. `SELECT category_id, MAX(product_name) FROM products GROUP BY category_id`

**Đáp án: B.** A báo lỗi vì window function nằm trong `WHERE`. C có thể trả về nhiều sản phẩm nếu đồng giá. D lấy tên lớn nhất theo thứ tự chữ cái, không phải sản phẩm đắt nhất.

### Câu 4

Hai đơn hàng cùng ngày 11/11/2025, có tổng tiền 1940 và 2880, là hai đơn đầu tiên trong cửa sổ. Biểu thức `SUM(total_amount) OVER (ORDER BY order_date)`, không ghi frame, cho ra gì ở hai dòng này?

- A. 1940 và 4820
- B. 4820 và 4820
- C. 1940 và 2880
- D. 2880 và 4820

**Đáp án: B.** Frame mặc định là `RANGE`, nên hai dòng có cùng ngày đặt được tính chung. Muốn có 1940 rồi 4820, hãy viết `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` và thêm `order_id` vào `ORDER BY` của cửa sổ.

### Câu 5

Câu lệnh sau trả về gì ở dòng của tháng 1/2025?

```sql
WITH dt AS (
    SELECT m.month_start, m.year, m.month, COALESCE(SUM(o.total_amount), 0) AS doanh_thu
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    WHERE m.year = 2025
    GROUP BY m.month_start, m.year, m.month
)
SELECT month, doanh_thu, LAG(doanh_thu) OVER (ORDER BY month_start) AS thang_truoc
FROM dt
ORDER BY month_start;
```

- A. `thang_truoc` là doanh thu tháng 12/2024
- B. `thang_truoc` là `NULL`
- C. `thang_truoc` là 0
- D. Câu lệnh báo lỗi

**Đáp án: B.** CTE đã lọc chỉ còn năm 2025, nên tháng 1/2025 là dòng đầu tiên của cửa sổ, và không có dòng nào trước nó. Muốn có doanh thu tháng 12/2024, hãy giữ cả hai năm trong CTE và chỉ lọc năm 2025 **sau** khi đã tính `LAG`.

**Kết quả:**

| month | doanh_thu | thang_truoc |
|---|---|---|
| 1 | 2190 | NULL |
| 2 | 640 | 2190 |

*… và 10 dòng nữa*
