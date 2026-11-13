# OVER, PARTITION BY, ORDER BY

*5 phút đọc*

Ở chương trước, để đặt lương trung bình của phòng bên cạnh lương của từng người, bạn đã phải tính trước lương trung bình theo phòng trong một bảng dẫn xuất, rồi nối nó trở lại với `employees`. Cách đó chạy được, nhưng hơi vòng vèo: bạn gộp các dòng lại bằng `GROUP BY`, rồi lại phải "trải" kết quả ra từng dòng bằng `JOIN`.

Điều bạn thật sự muốn là một hàm tổng hợp **không gộp dòng**: tính trung bình trên một nhóm dòng, nhưng vẫn giữ nguyên từng dòng và đặt kết quả lên mỗi dòng đó. SQL có đúng công cụ này: **window function** (hàm cửa sổ). Chỉ cần thêm từ khóa `OVER` sau một hàm tổng hợp quen thuộc.

## Hàm tổng hợp không gộp dòng

So sánh hai câu lệnh. Câu thứ nhất, `SELECT AVG(salary) FROM employees`, gộp 17 nhân viên thành **một** dòng. Câu thứ hai thêm `OVER ()`:

```sql
SELECT full_name, department_id, salary,
       ROUND(AVG(salary) OVER (), 0) AS luong_tb_cong_ty
FROM employees
ORDER BY employee_id;
```

**Kết quả:**

| full_name | department_id | salary | luong_tb_cong_ty |
|---|---|---|---|
| Nguyễn Minh Quân | 1 | 60000 | 23176.0 |
| Trần Thu Hà | 2 | 35000 | 23176.0 |
| Lê Hoàng Nam | 3 | 38000 | 23176.0 |
| Phạm Ngọc Lan | 4 | 32000 | 23176.0 |

*… và 13 dòng nữa*

Vẫn đủ 17 dòng, và mỗi dòng có thêm cột lương trung bình của cả công ty. `OVER ()` nói với hệ thống: "hãy tính `AVG` trên một **cửa sổ** dòng, nhưng đừng gộp các dòng lại". Cặp ngoặc rỗng nghĩa là cửa sổ gồm **mọi** dòng của kết quả.

Kết quả này giống hệt khi bạn dùng một truy vấn con `(SELECT AVG(salary) FROM employees)` trong `SELECT`, như ở bài I20. Sức mạnh thật sự của window function bắt đầu khi bạn chia cửa sổ thành nhiều phần.

## PARTITION BY: mỗi nhóm một cửa sổ

`PARTITION BY` chia các dòng thành từng nhóm, gọi là **phân vùng**, và hàm được tính riêng trong từng phân vùng. Lương trung bình của **phòng mình**, đặt cạnh lương của từng người:

```sql
SELECT full_name, department_id, salary,
       ROUND(AVG(salary) OVER (PARTITION BY department_id), 0) AS luong_tb_phong,
       ROUND(salary - AVG(salary) OVER (PARTITION BY department_id), 0) AS chenh_lech
FROM employees
ORDER BY department_id NULLS LAST, salary DESC, full_name;
```

**Kết quả:**

| full_name | department_id | salary | luong_tb_phong | chenh_lech |
|---|---|---|---|---|
| Nguyễn Minh Quân | 1 | 60000 | 60000.0 | 0.0 |
| Trần Thu Hà | 2 | 35000 | 20000.0 | 15000.0 |
| Hoàng Anh Tuấn | 2 | 22000 | 20000.0 | 2000.0 |
| Bùi Văn Long | 2 | 15000 | 20000.0 | -5000.0 |
| Đặng Thị Mai | 2 | 15000 | 20000.0 | -5000.0 |
| Ngô Thị Hương | 2 | 13000 | 20000.0 | -7000.0 |
| Lê Hoàng Nam | 3 | 38000 | 28500.0 | 9500.0 |
| Lý Thanh Tâm | 3 | 28000 | 28500.0 | -500.0 |

*… và 9 dòng nữa*

Đây là bảng mà bài thực hành I28 phải dùng một CTE và một phép `JOIN` mới làm được. Với window function, chỉ cần một cụm `OVER (PARTITION BY department_id)`. Hãy để ý dòng cuối: thực tập sinh chưa có phòng ban vẫn có mặt. Giống `GROUP BY`, `PARTITION BY` coi mọi `NULL` là một nhóm, nên thực tập sinh nằm trong một phân vùng của riêng mình, với lương trung bình bằng chính lương của người đó. Với cách nối bảng dẫn xuất ở bài I22, người này đã bị mất, vì `NULL` không nối được với dòng nào.

`PARTITION BY` hoạt động với mọi hàm tổng hợp. Mỗi người chiếm bao nhiêu phần trăm quỹ lương của phòng Kinh doanh?

```sql
SELECT full_name, salary,
       ROUND(100.0 * salary / SUM(salary) OVER (PARTITION BY department_id), 1) AS ty_trong_phong
FROM employees
WHERE department_id = 2
ORDER BY salary DESC, full_name;
```

**Kết quả:**

| full_name | salary | ty_trong_phong |
|---|---|---|
| Trần Thu Hà | 35000 | 35.0 |
| Hoàng Anh Tuấn | 22000 | 22.0 |
| Bùi Văn Long | 15000 | 15.0 |
| Đặng Thị Mai | 15000 | 15.0 |
| Ngô Thị Hương | 13000 | 13.0 |

Quỹ lương phòng Kinh doanh là 100000, nên các tỷ trọng ở đây trùng với lương chia cho 1000. Hãy để ý rằng `WHERE` chạy **trước** window function: cửa sổ chỉ gồm những dòng còn lại sau khi lọc.

## ORDER BY bên trong OVER

Trong `OVER`, bạn còn có thể viết `ORDER BY` để sắp các dòng **bên trong cửa sổ**. Khi có `ORDER BY`, hàm tổng hợp không còn tính trên cả cửa sổ nữa, mà tính **từ dòng đầu tiên đến dòng hiện tại**. Chẳng hạn, đến ngày mỗi người vào làm, công ty đã có bao nhiêu nhân viên?

```sql
SELECT full_name, hire_date,
       COUNT(*) OVER (ORDER BY hire_date) AS so_nguoi_den_luc_do
FROM employees
ORDER BY hire_date;
```

**Kết quả:**

| full_name | hire_date | so_nguoi_den_luc_do |
|---|---|---|
| Nguyễn Minh Quân | 2015-03-01 | 1 |
| Trần Thu Hà | 2016-06-15 | 2 |
| Lê Hoàng Nam | 2016-09-01 | 3 |
| Võ Đức Thịnh | 2017-11-20 | 4 |
| Phạm Ngọc Lan | 2018-02-12 | 5 |
| Hoàng Anh Tuấn | 2018-08-01 | 6 |

*… và 11 dòng nữa*

Con số tăng dần từ 1 đến 17: mỗi dòng đếm những người vào làm từ ngày sớm nhất đến ngày của chính dòng đó. Đây là ý tưởng của **tổng lũy kế**, và bài I40 sẽ đi sâu vào nó, kể cả một điểm tinh tế khi có hai dòng cùng giá trị sắp xếp.

Có một điều dễ nhầm: `ORDER BY` trong `OVER` chỉ quyết định thứ tự **tính toán** của hàm cửa sổ. Nó **không** sắp xếp kết quả cuối cùng. Muốn kết quả được sắp xếp, bạn vẫn cần `ORDER BY` ở cuối câu lệnh, như mọi khi.

Cú pháp đầy đủ của cửa sổ, vì vậy, là:

```sql
hàm(...) OVER (
    PARTITION BY cột_chia_nhóm   -- tùy chọn
    ORDER BY cột_sắp_xếp         -- tùy chọn
)
```

## Câu lệnh được xử lý như thế nào?

Window function có một vị trí riêng trong thứ tự xử lý câu lệnh. Thứ tự đầy đủ giờ là:

1. `FROM`, `JOIN`
2. `WHERE`
3. `GROUP BY`
4. `HAVING`
5. **Window function**
6. `SELECT` (và `DISTINCT`)
7. `ORDER BY`
8. `LIMIT`

Hãy đi qua câu lệnh tỷ trọng quỹ lương ở trên:

```sql
SELECT full_name, salary,
       ROUND(100.0 * salary / SUM(salary) OVER (PARTITION BY department_id), 1) AS ty_trong_phong
FROM employees
WHERE department_id = 2
ORDER BY salary DESC, full_name;
```

**Bước 1 – FROM employees.** Lấy 17 nhân viên.

**Bước 2 – WHERE department_id = 2.** Còn 5 người của phòng Kinh doanh.

**Bước 3 – Window function.** Các dòng còn lại được chia theo `department_id`; ở đây chỉ có một phân vùng. `SUM(salary)` của phân vùng là 100000, và giá trị này được đặt lên **mỗi** dòng, không dòng nào bị gộp.

**Kết quả:**

| full_name | department_id | salary | quy_luong_phong |
|---|---|---|---|
| Trần Thu Hà | 2 | 35000 | 100000 |
| Đặng Thị Mai | 2 | 15000 | 100000 |
| Bùi Văn Long | 2 | 15000 | 100000 |
| Hoàng Anh Tuấn | 2 | 22000 | 100000 |
| Ngô Thị Hương | 2 | 13000 | 100000 |

**Bước 4 – SELECT, ORDER BY.** Tính tỷ trọng từ hai cột trên cùng một dòng, rồi sắp xếp.

**Kết quả:**

| full_name | salary | ty_trong_phong |
|---|---|---|
| Trần Thu Hà | 35000 | 35.0 |
| Hoàng Anh Tuấn | 22000 | 22.0 |
| Bùi Văn Long | 15000 | 15.0 |
| Đặng Thị Mai | 15000 | 15.0 |
| Ngô Thị Hương | 13000 | 13.0 |

Thứ tự này giải thích một quy tắc quan trọng: **không được dùng window function trong `WHERE`**. Khi `WHERE` chạy ở bước 2, các giá trị của cửa sổ chưa được tính:

```sql
SELECT full_name
FROM employees
WHERE salary > AVG(salary) OVER (PARTITION BY department_id);
```

**Lỗi**

```text
Binder Error: WHERE clause cannot contain window functions!
```

Muốn lọc theo kết quả của một window function, hãy tính nó trong một CTE, rồi lọc ở câu lệnh chính:

```sql
WITH luong AS (
    SELECT full_name, department_id, salary,
           AVG(salary) OVER (PARTITION BY department_id) AS luong_tb_phong
    FROM employees
)
SELECT full_name, department_id, salary, ROUND(luong_tb_phong, 0) AS luong_tb_phong
FROM luong
WHERE salary > luong_tb_phong
ORDER BY department_id, salary DESC;
```

**Kết quả:**

| full_name | department_id | salary | luong_tb_phong |
|---|---|---|---|
| Trần Thu Hà | 2 | 35000 | 20000.0 |
| Hoàng Anh Tuấn | 2 | 22000 | 20000.0 |
| Lê Hoàng Nam | 3 | 38000 | 28500.0 |
| Phạm Ngọc Lan | 4 | 32000 | 22333.0 |
| Võ Đức Thịnh | 5 | 25000 | 15667.0 |

Cùng 5 người như bài I22. Mẫu "tính trong CTE, lọc ở ngoài" là mẫu bạn sẽ dùng rất nhiều với window function, đặc biệt ở bài thực hành I43.

> **Bạn có biết?** Vì window function chạy **sau** `GROUP BY`, nó có thể dùng kết quả của hàm tổng hợp. Chẳng hạn, `SUM(SUM(total_amount)) OVER ()` nghĩa là "tổng của các tổng theo nhóm", và `100.0 * SUM(total_amount) / SUM(SUM(total_amount)) OVER ()` cho ra tỷ trọng của từng nhóm mà không cần truy vấn con nào. Cách viết này hợp lệ, nhưng khá khó đọc với người mới; một truy vấn con hay một CTE thường dễ hiểu hơn.

> **Trên các hệ khác.** Window function là chuẩn SQL và có trên PostgreSQL, SQL Server, Oracle và môi trường học. SQLite hỗ trợ từ phiên bản 3.25, MySQL từ phiên bản 8.0; các phiên bản cũ hơn của hai hệ này không có.

## Kết luận

Window function tính trên một nhóm dòng mà không gộp các dòng lại:

- thêm `OVER (…)` sau một hàm tổng hợp để biến nó thành window function; mọi dòng được giữ nguyên;
- `OVER ()` lấy cửa sổ là mọi dòng; `PARTITION BY` chia cửa sổ thành từng phân vùng, mỗi phân vùng tính riêng;
- `ORDER BY` trong `OVER` khiến hàm tính từ dòng đầu đến dòng hiện tại, nhưng không sắp xếp kết quả cuối cùng;
- window function chạy sau `WHERE`, `GROUP BY` và `HAVING`, trước `SELECT` và `ORDER BY`;
- không dùng được window function trong `WHERE`; muốn lọc theo nó, hãy tính trong một CTE rồi lọc bên ngoài.

## Quiz

### Câu 1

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

### Câu 2

`OVER ()` với cặp ngoặc rỗng nghĩa là gì?

- A. Câu lệnh báo lỗi vì thiếu `PARTITION BY`
- B. Cửa sổ gồm mọi dòng của kết quả
- C. Cửa sổ chỉ gồm dòng hiện tại
- D. Hàm được tính trước `WHERE`

**Đáp án: B.** Không có `PARTITION BY`, toàn bộ kết quả là một cửa sổ duy nhất.

### Câu 3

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

### Câu 4

Trong câu lệnh `SELECT full_name, COUNT(*) OVER (ORDER BY hire_date) FROM employees`, kết quả có được sắp theo `hire_date` không?

- A. Có, vì `ORDER BY` trong `OVER` sắp xếp cả kết quả
- B. Không chắc chắn: `ORDER BY` trong `OVER` chỉ quyết định thứ tự tính toán; muốn sắp kết quả, cần `ORDER BY` ở cuối câu lệnh
- C. Không, kết quả luôn được sắp theo `full_name`
- D. Câu lệnh báo lỗi

**Đáp án: B.** Hai `ORDER BY` có hai vai trò khác nhau. Hệ thống có thể tình cờ trả về các dòng theo thứ tự đó, nhưng chỉ `ORDER BY` cuối câu lệnh mới đảm bảo điều này.

### Câu 5

Thực tập sinh có `department_id` là `NULL` và lương 6000. Trong kết quả của `AVG(salary) OVER (PARTITION BY department_id)`, dòng của thực tập sinh có giá trị bao nhiêu?

- A. `NULL`
- B. 6000
- C. Mức trung bình của cả công ty
- D. Dòng này bị loại khỏi kết quả

**Đáp án: B.** `PARTITION BY` coi các `NULL` là một nhóm. Thực tập sinh là người duy nhất trong phân vùng `NULL`, nên mức trung bình là chính lương của người đó.

## Thực hành

### Bài 1. Giá so với danh mục

Với mọi sản phẩm, hiển thị `product_name`, `category_id`, `price` và giá trung bình của danh mục chứa nó (`gia_tb_danh_muc`, làm tròn đến hàng đơn vị). Sắp theo `category_id`, rồi giá giảm dần (sản phẩm chưa có giá ở cuối mỗi danh mục).

Gợi ý: một window function với `PARTITION BY category_id`.

**Lời giải**

```sql
SELECT product_name, category_id, price,
       ROUND(AVG(price) OVER (PARTITION BY category_id), 0) AS gia_tb_danh_muc
FROM products
ORDER BY category_id, price DESC NULLS LAST;
```

**Kết quả:**

| product_name | category_id | price | gia_tb_danh_muc |
|---|---|---|---|
| Áo khoác gió | 4 | 450 | 307.0 |
| Áo sơ mi nữ | 4 | 320 | 307.0 |
| Áo thun nam basic | 4 | 150 | 307.0 |
| Áo len cổ lọ | 4 | NULL | 307.0 |
| Quần jean nam | 5 | 420 | 300.0 |
| Quần short thể thao | 5 | 180 | 300.0 |
| Điện thoại Nova 5 Pro | 6 | 8990 | 7490.0 |
| Điện thoại Nova 5 | 6 | 5990 | 7490.0 |

*… và 12 dòng nữa*

Đủ 20 sản phẩm. "Áo len cổ lọ" chưa có giá vẫn có mặt, với giá trung bình của danh mục Áo là 307, vì `AVG` bỏ qua giá `NULL` của chính nó. So với bài thực hành I22, câu lệnh ngắn hơn hẳn, và giữ được mọi sản phẩm thay vì chỉ những sản phẩm thỏa điều kiện lọc.

### Bài 2. Mỗi đơn chiếm bao nhiêu trong chi tiêu của khách

Với các đơn đã giao của khách 1 và khách 4, hiển thị `order_id`, `customer_id`, `total_amount`, tổng tiền các đơn đã giao của khách đó (`tong_cua_khach`) và tỷ trọng của đơn trong tổng đó (`ty_trong`, phần trăm, một chữ số thập phân). Sắp theo `customer_id`, rồi `order_id`.

Gợi ý: cửa sổ được chia theo khách. Điều kiện về trạng thái và mã khách đặt ở `WHERE`, và chúng được áp dụng trước khi cửa sổ được tính.

**Lời giải**

```sql
SELECT order_id, customer_id, total_amount,
       SUM(total_amount) OVER (PARTITION BY customer_id) AS tong_cua_khach,
       ROUND(100.0 * total_amount / SUM(total_amount) OVER (PARTITION BY customer_id), 1) AS ty_trong
FROM orders
WHERE status = 'delivered'
  AND customer_id IN (1, 4)
ORDER BY customer_id, order_id;
```

**Kết quả:**

| order_id | customer_id | total_amount | tong_cua_khach | ty_trong |
|---|---|---|---|---|
| 1 | 1 | 480 | 5890 | 8.1 |
| 4 | 1 | 740 | 5890 | 12.6 |
| 13 | 1 | 840 | 5890 | 14.3 |
| 23 | 1 | 1890 | 5890 | 32.1 |
| 32 | 1 | 1940 | 5890 | 32.9 |
| 5 | 4 | 8050 | 9910 | 81.2 |
| 15 | 4 | 1090 | 9910 | 11.0 |
| 25 | 4 | 770 | 9910 | 7.8 |

Chi tiêu của khách 1 trải khá đều qua 5 đơn, còn khách 4 dồn hơn 80% vào một đơn duy nhất. Hai khách có tổng tiền gần nhau, nhưng hành vi mua hàng rất khác, và chỉ khi đặt từng đơn cạnh tổng của khách, bạn mới thấy được điều đó.

### Bài 3. Người lương cao nhất mỗi phòng, viết bằng window function

Ở bài I23, bạn đã tìm người lương cao nhất của mỗi phòng bằng truy vấn con tương quan. Hãy viết lại bằng window function: `full_name`, `department_id`, `salary`. Sắp theo `department_id`.

Gợi ý: tính `MAX(salary) OVER (PARTITION BY department_id)` trong một CTE, rồi giữ những dòng có lương bằng giá trị đó. Thực tập sinh có nằm trong kết quả không?

**Lời giải**

```sql
WITH luong AS (
    SELECT full_name, department_id, salary,
           MAX(salary) OVER (PARTITION BY department_id) AS luong_cao_nhat_phong
    FROM employees
)
SELECT full_name, department_id, salary
FROM luong
WHERE salary = luong_cao_nhat_phong
ORDER BY department_id NULLS LAST;
```

**Kết quả:**

| full_name | department_id | salary |
|---|---|---|
| Nguyễn Minh Quân | 1 | 60000 |
| Trần Thu Hà | 2 | 35000 |
| Lê Hoàng Nam | 3 | 38000 |
| Phạm Ngọc Lan | 4 | 32000 |
| Võ Đức Thịnh | 5 | 25000 |
| Tạ Minh Khoa | NULL | 6000 |

Có 6 người, nhiều hơn bài I23 một người: thực tập sinh! Với truy vấn con tương quan, điều kiện `e2.department_id = e.department_id` không khớp với `NULL`, nên thực tập sinh bị loại. Với window function, thực tập sinh là người duy nhất, và vì thế cũng là người lương cao nhất, trong phân vùng `NULL` của mình. Kết quả nào đúng tùy vào câu hỏi: nếu "phòng" chỉ gồm những phòng ban thật, hãy thêm `WHERE department_id IS NOT NULL`. Đây là một ví dụ nữa cho thấy hai cách viết trông tương đương vẫn có thể xử lý `NULL` khác nhau.
