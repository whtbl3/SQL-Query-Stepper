# Correlated subquery

*4 phút đọc*

Phòng nhân sự muốn biết: "Ai là người có lương cao nhất **trong phòng của mình**?" Bạn đã biết cách tìm người lương cao nhất của cả công ty, bằng một truy vấn con tính `MAX(salary)`. Nhưng lần này, mức "cao nhất" thay đổi theo từng người: với nhân viên phòng Kinh doanh, đó là lương cao nhất của phòng Kinh doanh; với nhân viên phòng Kỹ thuật, đó là lương cao nhất của phòng Kỹ thuật.

Nói cách khác, truy vấn con cần **biết** nhân viên đang được xét thuộc phòng nào. Một truy vấn con dùng giá trị từ dòng hiện tại của truy vấn ngoài được gọi là **correlated subquery** (truy vấn con tương quan).

## Truy vấn con "nhìn ra" truy vấn ngoài

![Ba khách hàng 1, 2, 3 của truy vấn ngoài; với mỗi khách, truy vấn con SELECT COUNT(*) FROM orders WHERE o.customer_id bằng mã của khách đó chạy lại một lần, cho ra 5, 4 và 4 đơn](images/intermediate-23/truy-van-tuong-quan.svg)

Đây là câu lệnh trả lời câu hỏi của phòng nhân sự:

```sql
SELECT e.full_name, e.department_id, e.salary
FROM employees e
WHERE e.salary = (
    SELECT MAX(e2.salary)
    FROM employees e2
    WHERE e2.department_id = e.department_id
)
ORDER BY e.department_id;
```

**Kết quả:**

| full_name | department_id | salary |
|---|---|---|
| Nguyễn Minh Quân | 1 | 60000 |
| Trần Thu Hà | 2 | 35000 |
| Lê Hoàng Nam | 3 | 38000 |
| Phạm Ngọc Lan | 4 | 32000 |
| Võ Đức Thịnh | 5 | 25000 |

Mỗi phòng có một người lương cao nhất, và đó đều là trưởng phòng. Điểm mấu chốt nằm ở điều kiện `e2.department_id = e.department_id` bên trong truy vấn con:

- `e2` là bảng `employees` **của truy vấn con**, dùng để tìm lương cao nhất;
- `e` là bảng `employees` **của truy vấn ngoài**, tức là nhân viên đang được xét.

Với mỗi nhân viên `e`, truy vấn con chỉ xét những người cùng phòng với `e`, và trả về lương cao nhất của phòng đó. Giống như self join ở bài I07, cùng một bảng xuất hiện hai lần trong hai vai khác nhau, nên cần hai alias khác nhau.

Thực tập sinh không có trong kết quả, dù là người duy nhất "trong nhóm" của mình. Với người này, `e.department_id` là `NULL`, nên điều kiện `e2.department_id = NULL` không đúng với dòng nào, truy vấn con trả về `NULL`, và phép so sánh `6000 = NULL` là "không biết".

## Câu lệnh được xử lý như thế nào?

Có thể hình dung truy vấn con tương quan như sau: với **mỗi dòng** của truy vấn ngoài, truy vấn con được chạy lại một lần, với giá trị của dòng đó.

```sql
SELECT e.full_name, e.department_id, e.salary
FROM employees e
WHERE e.salary = (
    SELECT MAX(e2.salary)
    FROM employees e2
    WHERE e2.department_id = e.department_id
)
ORDER BY e.department_id;
```

**Bước 1 – FROM employees e.** Truy vấn ngoài lấy 17 nhân viên.

**Bước 2 – Với từng dòng, chạy truy vấn con.** Bảng dưới đây cho thấy truy vấn con trả về gì với bốn nhân viên đại diện. Với Trần Thu Hà, Đặng Thị Mai và Ngô Thị Hương, truy vấn con đều xét phòng 2 và trả về 35000. Với thực tập sinh, nó trả về `NULL`.

**Kết quả:**

| full_name | department_id | salary | luong_cao_nhat_phong |
|---|---|---|---|
| Trần Thu Hà | 2 | 35000 | 35000 |
| Đặng Thị Mai | 2 | 15000 | 35000 |
| Ngô Thị Hương | 2 | 13000 | 35000 |
| Tạ Minh Khoa | NULL | 6000 | NULL |

**Bước 3 – WHERE e.salary = giá trị vừa tính.** Trong bốn người trên, chỉ Trần Thu Hà có lương bằng lương cao nhất của phòng. Làm như vậy với cả 17 người, còn lại 5 người.

**Bước 4 – SELECT, ORDER BY.**

**Kết quả:**

| full_name | department_id | salary |
|---|---|---|
| Nguyễn Minh Quân | 1 | 60000 |
| Trần Thu Hà | 2 | 35000 |
| Lê Hoàng Nam | 3 | 38000 |
| Phạm Ngọc Lan | 4 | 32000 |
| Võ Đức Thịnh | 5 | 25000 |

Đây là điểm khác biệt lớn nhất so với truy vấn con ở bài I20: truy vấn con thường chỉ cần tính **một lần**, còn truy vấn con tương quan phụ thuộc vào từng dòng nên, về mặt ý nghĩa, phải tính lại cho **mỗi dòng**.

> **Bạn có biết?** "Chạy lại cho mỗi dòng" là cách để hiểu ý nghĩa của câu lệnh, chứ không nhất thiết là cách hệ quản trị thực sự làm. Các hệ hiện đại thường tự viết lại truy vấn con tương quan thành một phép nối hiệu quả hơn. Dù vậy, trên bảng lớn, một truy vấn con tương quan viết không khéo vẫn có thể chạy chậm; bạn sẽ học cách kiểm tra điều đó ở khóa Advanced.

## Truy vấn con tương quan trong SELECT

Truy vấn con tương quan cũng có thể đứng trong `SELECT`, để tính một con số riêng cho từng dòng. Chẳng hạn, với **mọi** khách hàng, số đơn đã đặt và ngày của đơn gần nhất:

```sql
SELECT c.customer_id, c.full_name,
       (SELECT COUNT(*) FROM orders o WHERE o.customer_id = c.customer_id) AS so_don,
       (SELECT MAX(o.order_date) FROM orders o WHERE o.customer_id = c.customer_id) AS don_gan_nhat
FROM customers c
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name | so_don | don_gan_nhat |
|---|---|---|---|
| 1 | Nguyễn Văn An | 5 | 2025-11-11 |
| 2 | trần thị bình | 4 | 2025-09-02 |
| 3 |   Lê Văn Cường | 4 | 2025-11-28 |
| 4 | PHẠM THỊ DUNG  | 4 | 2025-12-18 |
| 5 | Hoàng  Minh Đức | 3 | 2025-09-27 |
| 6 | Vũ Thị Em | 4 | 2025-12-28 |

*… và 9 dòng nữa*

Kết quả có đủ 15 khách, và bốn khách chưa mua có `so_don` bằng 0. Bạn đã từng làm báo cáo này bằng `LEFT JOIN` và `GROUP BY` ở bài I11. Cách viết bằng truy vấn con tương quan có hai điểm đáng chú ý:

- Không cần `GROUP BY`, vì mỗi dòng của truy vấn ngoài vẫn là một khách hàng; con số tổng hợp được tính riêng trong truy vấn con.
- `COUNT(*)` cho ra đúng 0 với khách chưa mua, vì truy vấn con đếm số đơn **thật** của khách đó. Không có dòng ghép `NULL` nào như khi dùng `LEFT JOIN`, nên cũng không có cái bẫy `COUNT(*)` ra 1 như ở bài I03.

## Những lỗi hay gặp

**Quên điều kiện tương quan.** Nếu bỏ `WHERE e2.department_id = e.department_id`, truy vấn con không còn phụ thuộc vào truy vấn ngoài nữa. Nó trở thành truy vấn con thường, trả về lương cao nhất của **cả công ty**, và kết quả chỉ còn mỗi giám đốc.

**Không ghi rõ tên bảng trước cột.** Lỗi này khó phát hiện hơn. Hãy xem câu lệnh sau, không dùng alias nào:

```sql
SELECT full_name, department_id, salary
FROM employees
WHERE salary = (
    SELECT MAX(salary)
    FROM employees
    WHERE department_id = department_id
);
```

**Kết quả:**

| full_name | department_id | salary |
|---|---|---|
| Nguyễn Minh Quân | 1 | 60000 |

Người viết muốn so sánh phòng của truy vấn con với phòng của truy vấn ngoài. Nhưng bên trong truy vấn con, tên cột không ghi rõ bảng sẽ được hiểu là cột của **bảng gần nhất**, tức là bảng của chính truy vấn con. Vì vậy, `department_id = department_id` chỉ so sánh một cột với chính nó, luôn đúng với mọi dòng có phòng ban, và truy vấn con lại thành lương cao nhất của cả công ty. Câu lệnh chạy được nhưng sai. Hãy luôn đặt alias cho cả hai bảng, và ghi rõ alias trước **mọi** cột trong truy vấn con tương quan.

## Kết luận

Truy vấn con tương quan giúp bạn so sánh mỗi dòng với nhóm của chính nó:

- truy vấn con tương quan dùng giá trị từ dòng hiện tại của truy vấn ngoài, như `e.department_id`;
- về ý nghĩa, nó được tính lại cho mỗi dòng, khác với truy vấn con thường chỉ cần tính một lần;
- cùng một bảng xuất hiện ở cả hai tầng thì cần hai alias khác nhau, và nên ghi rõ alias trước mọi cột;
- trong `SELECT`, nó tính một con số riêng cho từng dòng mà không cần `GROUP BY`, và `COUNT` cho ra đúng 0 khi không có dòng nào;
- quên điều kiện tương quan, hoặc không ghi rõ bảng trước cột, đều biến nó thành truy vấn con thường mà không báo lỗi.

## Quiz

### Câu 1

Điều gì làm cho một truy vấn con trở thành truy vấn con **tương quan**?

- A. Nó nằm trong `WHERE`
- B. Nó dùng một cột của bảng ở truy vấn ngoài
- C. Nó có hàm tổng hợp
- D. Nó trả về nhiều dòng

**Đáp án: B.** Truy vấn con tương quan tham chiếu tới dòng hiện tại của truy vấn ngoài, nên giá trị của nó thay đổi theo từng dòng.

### Câu 2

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

### Câu 3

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

### Câu 4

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

### Câu 5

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

## Thực hành

### Bài 1. Đơn hàng giá trị nhất của mỗi khách

Với mỗi khách hàng, tìm (các) đơn có `total_amount` lớn nhất trong số các đơn của khách đó: `order_id`, `customer_id`, `order_date`, `total_amount`. Sắp theo `customer_id`, rồi `order_id`.

Gợi ý: so sánh `total_amount` của mỗi đơn với giá trị lớn nhất trong các đơn **cùng khách**.

**Lời giải**

```sql
SELECT o.order_id, o.customer_id, o.order_date, o.total_amount
FROM orders o
WHERE o.total_amount = (
    SELECT MAX(o2.total_amount)
    FROM orders o2
    WHERE o2.customer_id = o.customer_id
)
ORDER BY o.customer_id, o.order_id;
```

**Kết quả:**

| order_id | customer_id | order_date | total_amount |
|---|---|---|---|
| 32 | 1 | 2025-11-11 | 1940 |
| 2 | 2 | 2024-01-18 | 6110 |
| 3 | 3 | 2024-02-02 | 1890 |
| 5 | 4 | 2024-03-03 | 8050 |
| 18 | 5 | 2024-12-20 | 990 |
| 30 | 5 | 2025-09-27 | 990 |

*… và 6 dòng nữa*

11 khách có đơn, nhưng kết quả có 12 dòng: khách 5 có hai đơn đồng hạng. Bạn có thể hỏi: đơn lớn nhất của khách 7 là đơn 22, một đơn đã bị hủy, có nên tính không? Nếu chỉ muốn xét đơn không bị hủy, hãy thêm điều kiện `status <> 'cancelled'` vào **cả** truy vấn ngoài lẫn truy vấn con.

### Bài 2. Đơn hàng đầu tiên của mỗi khách

Với mỗi khách đã từng đặt hàng, tìm đơn hàng **đầu tiên** của họ: `customer_id`, `order_id`, `order_date`. Sắp theo `customer_id`.

Gợi ý: đơn đầu tiên là đơn có ngày đặt nhỏ nhất trong các đơn của cùng khách.

**Lời giải**

```sql
SELECT o.customer_id, o.order_id, o.order_date
FROM orders o
WHERE o.order_date = (
    SELECT MIN(o2.order_date)
    FROM orders o2
    WHERE o2.customer_id = o.customer_id
)
ORDER BY o.customer_id;
```

**Kết quả:**

| customer_id | order_id | order_date |
|---|---|---|
| 1 | 1 | 2024-01-05 |
| 2 | 2 | 2024-01-18 |
| 3 | 3 | 2024-02-02 |
| 4 | 5 | 2024-03-03 |
| 5 | 6 | 2024-03-21 |
| 6 | 7 | 2024-04-09 |

*… và 5 dòng nữa*

11 khách, 11 đơn. Đơn đầu tiên của mỗi khách cho biết khách đó bắt đầu mua hàng từ khi nào, một thông tin rất hay dùng khi phân tích khách hàng theo "lứa": những khách bắt đầu mua trong cùng một tháng thường được theo dõi cùng nhau.

### Bài 3. Thẻ đánh giá của từng sản phẩm

Với **mọi** sản phẩm, hiển thị `product_id`, `product_name`, số lượt đánh giá (`so_danh_gia`) và điểm trung bình (`diem_tb`, làm tròn một chữ số thập phân). Sắp `so_danh_gia` giảm dần, rồi theo `product_id`.

Gợi ý: hai truy vấn con tương quan trong `SELECT`, mỗi truy vấn con tính một con số trên bảng `reviews`.

**Lời giải**

```sql
SELECT p.product_id, p.product_name,
       (SELECT COUNT(*) FROM reviews r WHERE r.product_id = p.product_id) AS so_danh_gia,
       (SELECT ROUND(AVG(r.rating), 1) FROM reviews r WHERE r.product_id = p.product_id) AS diem_tb
FROM products p
ORDER BY so_danh_gia DESC, p.product_id;
```

**Kết quả:**

| product_id | product_name | so_danh_gia | diem_tb |
|---|---|---|---|
| 6 | Điện thoại Nova 5 | 3 | 4.0 |
| 8 | Tai nghe Bluetooth Q2 | 3 | 3.7 |
| 12 | Nồi chiên không dầu | 3 | 4.7 |
| 1 | Áo thun nam basic | 2 | 4.5 |
| 4 | Quần jean nam | 2 | 3.5 |
| 15 | Máy xay sinh tố | 2 | 4.5 |

*… và 14 dòng nữa*

Đủ 20 sản phẩm. Những sản phẩm chưa có đánh giá có `so_danh_gia` bằng 0 và `diem_tb` là `NULL`: đếm một tập rỗng cho ra 0, còn trung bình của một tập rỗng thì không xác định. Khi hiển thị trên website, bạn có thể thay `NULL` đó bằng dòng chữ "Chưa có đánh giá", việc mà bạn sẽ học ở bài I33.
