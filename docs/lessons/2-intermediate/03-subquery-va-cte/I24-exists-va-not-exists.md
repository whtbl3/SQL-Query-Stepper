# EXISTS và NOT EXISTS

*4 phút đọc*

Đội marketing muốn cảm ơn những khách hàng **đã từng** viết đánh giá. Họ không cần biết mỗi khách viết bao nhiêu đánh giá, cho sản phẩm nào; họ chỉ cần biết, với mỗi khách, câu trả lời cho một câu hỏi có hoặc không: "Có tồn tại ít nhất một đánh giá của khách này không?"

Bạn đã có vài cách để trả lời: `IN` với truy vấn con, hay `JOIN` rồi `DISTINCT`. Nhưng SQL có một toán tử được tạo ra đúng cho câu hỏi "có tồn tại không": `EXISTS`. Và phiên bản phủ định của nó, `NOT EXISTS`, là cách an toàn nhất để hỏi "chưa có", không bao giờ rơi vào cái bẫy `NULL` của `NOT IN`.

## EXISTS: có ít nhất một dòng không?

`EXISTS (truy vấn con)` đúng khi truy vấn con trả về **ít nhất một dòng**, và sai khi nó không trả về dòng nào. Truy vấn con đi kèm thường là truy vấn con tương quan, như bạn đã học ở bài I23:

```sql
SELECT c.customer_id, c.full_name
FROM customers c
WHERE EXISTS (
    SELECT 1
    FROM reviews r
    WHERE r.customer_id = c.customer_id
)
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 1 | Nguyễn Văn An |
| 2 | trần thị bình |
| 3 |   Lê Văn Cường |
| 4 | PHẠM THỊ DUNG  |
| 5 | Hoàng  Minh Đức |
| 6 | Vũ Thị Em |
| 7 | Đỗ Văn Giang |
| 8 | Bùi Thị Hạnh |
| 9 | Ngô Quốc Khánh |
| 10 | Dương Thị Lan |

Có 10 khách đã từng viết đánh giá. Với mỗi khách `c`, truy vấn con tìm các đánh giá của chính khách đó; nếu tìm được ít nhất một, `EXISTS` đúng và khách được giữ lại.

Hãy để ý `SELECT 1` trong truy vấn con. `EXISTS` chỉ quan tâm truy vấn con **có dòng nào hay không**, chứ không quan tâm dòng đó chứa gì. Vì vậy, viết `SELECT 1`, `SELECT *` hay `SELECT r.review_id` đều cho cùng kết quả. `SELECT 1` là cách viết quen thuộc, để người đọc hiểu ngay rằng giá trị trả về không quan trọng.

Truy vấn con của `EXISTS` có thể có thêm điều kiện. Những khách nào có **ít nhất một đơn bị hủy**?

```sql
SELECT c.customer_id, c.full_name
FROM customers c
WHERE EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.customer_id = c.customer_id
      AND o.status = 'cancelled'
)
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 5 | Hoàng  Minh Đức |
| 7 | Đỗ Văn Giang |
| 9 | Ngô Quốc Khánh |

Đây chính là danh sách ba khách mà bạn đã tìm bằng `IN` ở bài I21. Với `EXISTS`, khách 5 có hai đơn bị hủy cũng chỉ xuất hiện một lần, vì câu trả lời cho câu hỏi "có tồn tại không" vẫn chỉ là "có".

## Câu lệnh được xử lý như thế nào?

```sql
SELECT c.customer_id, c.full_name
FROM customers c
WHERE EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.customer_id = c.customer_id
      AND o.status = 'cancelled'
)
ORDER BY c.customer_id;
```

**Bước 1 – FROM customers c.** Truy vấn ngoài lấy 15 khách hàng.

**Bước 2 – Với từng khách, kiểm tra EXISTS.** Truy vấn con tìm những đơn bị hủy của khách đang xét. Bảng dưới đây cho thấy số dòng mà truy vấn con tìm được với ba khách đại diện: khách 4 và 11 không có dòng nào, nên `EXISTS` sai; khách 5 có hai dòng, nên `EXISTS` đúng.

**Kết quả:**

| customer_id | so_dong_tim_thay |
|---|---|
| 4 | 0 |
| 5 | 2 |
| 11 | 0 |

**Bước 3 – WHERE giữ những khách có EXISTS đúng.** Còn lại 3 khách.

**Bước 4 – SELECT, ORDER BY.**

**Kết quả:**

| customer_id | full_name |
|---|---|
| 5 | Hoàng  Minh Đức |
| 7 | Đỗ Văn Giang |
| 9 | Ngô Quốc Khánh |

Bảng ở bước 2 chỉ để minh họa. Thực ra, `EXISTS` không cần đếm hết: ngay khi tìm thấy dòng đầu tiên, nó đã biết câu trả lời là "có" và có thể dừng lại. Đây là một lý do khiến `EXISTS` thường chạy hiệu quả.

## NOT EXISTS: chưa có dòng nào

`NOT EXISTS` đúng khi truy vấn con **không** trả về dòng nào. Những khách chưa từng đặt đơn:

```sql
SELECT c.customer_id, c.full_name
FROM customers c
WHERE NOT EXISTS (
    SELECT 1
    FROM orders o
    WHERE o.customer_id = c.customer_id
)
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 11 | Lý Văn Minh |
| 12 | Trương Thị Ngân |
| 13 | Hồ Văn Phát |
| 15 | Lâm Văn Sơn |

Giờ hãy quay lại câu hỏi đã làm `NOT IN` "sập bẫy" ở bài I21: những nhân viên không quản lý ai.

```sql
SELECT e.employee_id, e.full_name
FROM employees e
WHERE NOT EXISTS (
    SELECT 1
    FROM employees s
    WHERE s.manager_id = e.employee_id
)
ORDER BY e.employee_id;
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

Mười người, ngay lần đầu, không cần lọc `NULL`. Vì sao `NOT EXISTS` không gặp bẫy? Với `NOT IN`, mỗi giá trị trong danh sách được so sánh với mã nhân viên, và phép so sánh với `NULL` cho ra "không biết", lan ra cả biểu thức. Còn với `NOT EXISTS`, phép so sánh `s.manager_id = e.employee_id` nằm **bên trong** truy vấn con: dòng của giám đốc, với `manager_id` là `NULL`, đơn giản là không thỏa điều kiện, nên không được tìm thấy. `EXISTS` và `NOT EXISTS` chỉ hỏi "có dòng nào không", nên kết quả của chúng luôn là đúng hoặc sai, không bao giờ là "không biết".

## Ba cách hỏi "chưa có"

Đến đây, bạn đã biết ba cách tìm những dòng **không có** dòng tương ứng ở bảng khác:

| Cách viết | An toàn với `NULL`? | Ghi chú |
|---|---|---|
| `NOT IN (truy vấn con)` | Không | trả về 0 dòng nếu truy vấn con có `NULL`; phải nhớ lọc `IS NOT NULL` |
| `LEFT JOIN … WHERE khóa IS NULL` | Có | cần chọn đúng cột để kiểm tra `IS NULL` |
| `NOT EXISTS (truy vấn con tương quan)` | Có | đọc gần với câu hỏi tự nhiên nhất |

Lời khuyên của bài này: với câu hỏi "chưa có", hãy ưu tiên `NOT EXISTS` hoặc `LEFT JOIN … IS NULL`. Chỉ dùng `NOT IN` khi bạn chắc chắn cột trong truy vấn con không thể có `NULL`, hoặc khi danh sách được viết sẵn, như `NOT IN (2, 5)`.

> **Trên các hệ khác.** `EXISTS` và `NOT EXISTS` là một phần của chuẩn SQL từ rất lâu và có trên mọi hệ quản trị phổ biến. Bộ tối ưu của các hệ hiện đại thường xử lý `NOT EXISTS` và `LEFT JOIN … IS NULL` hiệu quả như nhau, nên bạn có thể chọn cách nào dễ đọc hơn với mình.

## Kết luận

`EXISTS` và `NOT EXISTS` trả lời những câu hỏi có hoặc không:

- `EXISTS (truy vấn con)` đúng khi truy vấn con trả về ít nhất một dòng; `NOT EXISTS` đúng khi nó không trả về dòng nào;
- truy vấn con đi kèm thường là truy vấn con tương quan, và hay được viết với `SELECT 1`, vì giá trị trả về không quan trọng;
- mỗi dòng của truy vấn ngoài được giữ tối đa một lần, dù truy vấn con tìm thấy bao nhiêu dòng;
- kết quả của `EXISTS` luôn là đúng hoặc sai, nên `NOT EXISTS` không gặp bẫy `NULL` như `NOT IN`;
- với câu hỏi "chưa có", hãy ưu tiên `NOT EXISTS` hoặc `LEFT JOIN … IS NULL`.

## Quiz

### Câu 1

`EXISTS (truy vấn con)` đúng khi nào?

- A. Khi truy vấn con trả về giá trị khác `NULL`
- B. Khi truy vấn con trả về ít nhất một dòng
- C. Khi truy vấn con trả về đúng một dòng
- D. Khi truy vấn con trả về giá trị 1

**Đáp án: B.** `EXISTS` chỉ kiểm tra có dòng nào hay không. Một dòng chứa toàn `NULL` vẫn là một dòng, và vẫn làm `EXISTS` đúng.

### Câu 2

Hai câu lệnh sau, một câu dùng `SELECT 1` và một câu dùng `SELECT *` trong truy vấn con của `EXISTS`, khác nhau thế nào về kết quả?

- A. Câu dùng `SELECT *` trả về nhiều cột hơn
- B. Câu dùng `SELECT 1` chỉ trả về những dòng có giá trị 1
- C. Không khác nhau: `EXISTS` không quan tâm truy vấn con chọn cột nào
- D. Câu dùng `SELECT *` báo lỗi

**Đáp án: C.** Các cột của truy vấn con không bao giờ xuất hiện trong kết quả; `EXISTS` chỉ dùng chúng để biết có dòng hay không.

### Câu 3

Cột `manager_id` có một giá trị `NULL`. Câu lệnh nào tìm đúng 10 nhân viên không quản lý ai?

- A. `WHERE employee_id NOT IN (SELECT manager_id FROM employees)`
- B. `WHERE NOT EXISTS (SELECT 1 FROM employees s WHERE s.manager_id = e.employee_id)`
- C. `WHERE NOT EXISTS (SELECT 1 FROM employees s WHERE s.employee_id = e.employee_id)`
- D. `WHERE EXISTS (SELECT 1 FROM employees s WHERE s.manager_id = e.employee_id)`

**Đáp án: B.** A trả về 0 dòng vì bẫy `NULL`; C luôn sai, vì ai cũng tìm thấy chính mình; D tìm những người **có** quản lý ai đó.

### Câu 4

Khách 5 có hai đơn bị hủy. Trong kết quả của câu lệnh dùng `EXISTS` để tìm khách có đơn bị hủy, khách 5 xuất hiện mấy lần?

- A. 0
- B. 1
- C. 2
- D. Tùy thứ tự các đơn

**Đáp án: B.** `EXISTS` chỉ trả lời "có" hoặc "không" cho mỗi khách. Ngược lại, nếu dùng `JOIN orders` mà không có `DISTINCT`, khách 5 sẽ xuất hiện hai lần.

### Câu 5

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

## Thực hành

### Bài 1. Khách hàng quay lại, kèm tên

Ở bài I16, bạn đã tìm 8 khách quay lại (có đơn không bị hủy ở cả năm 2024 lẫn năm 2025) bằng `INTERSECT`, nhưng kết quả chỉ có mã khách. Hãy viết lại bằng `EXISTS` để hiển thị cả `customer_id` và `full_name`. Sắp theo `customer_id`.

Gợi ý: mỗi năm là một điều kiện `EXISTS`, nối với nhau bằng `AND`.

**Lời giải**

```sql
SELECT c.customer_id, c.full_name
FROM customers c
WHERE EXISTS (
        SELECT 1 FROM orders o
        WHERE o.customer_id = c.customer_id
          AND o.status <> 'cancelled'
          AND o.order_date < DATE '2025-01-01'
      )
  AND EXISTS (
        SELECT 1 FROM orders o
        WHERE o.customer_id = c.customer_id
          AND o.status <> 'cancelled'
          AND o.order_date >= DATE '2025-01-01'
      )
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 1 | Nguyễn Văn An |
| 2 | trần thị bình |
| 3 |   Lê Văn Cường |
| 4 | PHẠM THỊ DUNG  |
| 6 | Vũ Thị Em |
| 7 | Đỗ Văn Giang |
| 8 | Bùi Thị Hạnh |
| 10 | Dương Thị Lan |

Cùng 8 khách như bài I16. Vì truy vấn ngoài đọc từ `customers`, bạn có thể hiển thị bất kỳ cột nào của khách hàng. Hai truy vấn con cùng dùng alias `o`, nhưng không xung đột, vì mỗi alias chỉ có hiệu lực bên trong truy vấn con của nó.

### Bài 2. Khách chưa từng mua điện thoại

Trong số những khách **đã từng đặt hàng**, ai chưa từng mua một chiếc điện thoại nào (danh mục 6) trong một đơn không bị hủy? Hiển thị `customer_id`, `full_name`, sắp theo `customer_id`.

Gợi ý: bài này có hai điều kiện, một `EXISTS` và một `NOT EXISTS`. Để biết một khách có mua điện thoại không, truy vấn con cần nối `orders`, `order_items` và `products`.

**Lời giải**

```sql
SELECT c.customer_id, c.full_name
FROM customers c
WHERE EXISTS (
        SELECT 1 FROM orders o
        WHERE o.customer_id = c.customer_id
      )
  AND NOT EXISTS (
        SELECT 1
        FROM orders o
        JOIN order_items oi ON oi.order_id = o.order_id
        JOIN products p     ON p.product_id = oi.product_id
        WHERE o.customer_id = c.customer_id
          AND o.status <> 'cancelled'
          AND p.category_id = 6
      )
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 1 | Nguyễn Văn An |
| 3 |   Lê Văn Cường |
| 5 | Hoàng  Minh Đức |
| 7 | Đỗ Văn Giang |
| 14 | Kiều Thị Quyên |

Có 5 khách, trong đó có khách 7: khách này từng đặt một chiếc điện thoại, nhưng đơn đó đã bị hủy. Truy vấn con có thể phức tạp bao nhiêu cũng được, kể cả có `JOIN`; `NOT EXISTS` chỉ cần biết nó có trả về dòng nào hay không. Nếu bỏ điều kiện `EXISTS` đầu tiên, kết quả sẽ có thêm bốn khách chưa từng đặt hàng.

### Bài 3. Phòng ban không có ai lương thấp

Liệt kê những phòng ban **không có** nhân viên nào lương dưới 15000: `department_id`, `department_name`, sắp theo `department_id`. Trước khi chạy, hãy đoán: phòng Pháp chế, nơi chưa có ai, có nằm trong kết quả không?

Gợi ý: "không có nhân viên nào lương dưới 15000" là `NOT EXISTS` với một truy vấn con tìm nhân viên lương dưới 15000 của phòng đó.

**Lời giải**

```sql
SELECT d.department_id, d.department_name
FROM departments d
WHERE NOT EXISTS (
    SELECT 1
    FROM employees e
    WHERE e.department_id = d.department_id
      AND e.salary < 15000
)
ORDER BY d.department_id;
```

**Kết quả:**

| department_id | department_name |
|---|---|
| 1 | Ban Giám đốc |
| 3 | Kỹ thuật |
| 4 | Marketing |
| 6 | Pháp chế |

Bốn phòng, và phòng Pháp chế có mặt! Với phòng Pháp chế, truy vấn con không tìm thấy ai lương dưới 15000, đơn giản vì phòng không có ai, nên `NOT EXISTS` đúng. Về mặt logic, câu trả lời này hoàn toàn chính xác: phòng Pháp chế đúng là không có ai lương dưới 15000. Nhưng nếu ý của người hỏi là "những phòng mà mọi người đều có lương từ 15000 trở lên", có lẽ họ không nghĩ tới một phòng trống. Khi gặp câu hỏi dạng "không có ai…", hãy tự hỏi: các nhóm rỗng có nên được tính không? Nếu không, thêm một điều kiện `EXISTS` để chỉ giữ những phòng có nhân viên.
