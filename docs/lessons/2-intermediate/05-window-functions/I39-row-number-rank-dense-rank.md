# ROW_NUMBER, RANK, DENSE_RANK

*4 phút đọc*

Phòng nhân sự muốn công bố bảng xếp hạng lương nội bộ (tất nhiên là ẩn tên). Câu hỏi đầu tiên xuất hiện ngay: hai kỹ sư cùng lương 28000 thì xếp hạng thế nào? Cùng hạng 5? Một người hạng 5, một người hạng 6? Và người đứng ngay sau họ là hạng 6 hay hạng 7?

Không có câu trả lời nào là "đúng" cho mọi tình huống: một cuộc thi, một bảng giá và một danh sách phân trang cần những cách xếp hạng khác nhau. Vì vậy, SQL có tới ba hàm xếp hạng: `ROW_NUMBER`, `RANK` và `DENSE_RANK`. Cả ba đều là window function, và đều cần `ORDER BY` trong `OVER` để biết xếp theo thứ tự nào.

## Ba cách đánh số

Đặt ba hàm cạnh nhau trên bảng lương, sắp từ cao xuống thấp:

```sql
SELECT full_name, salary,
       ROW_NUMBER() OVER (ORDER BY salary DESC, employee_id) AS so_thu_tu,
       RANK()       OVER (ORDER BY salary DESC) AS hang,
       DENSE_RANK() OVER (ORDER BY salary DESC) AS hang_lien_tuc
FROM employees
ORDER BY salary DESC, employee_id;
```

**Kết quả:**

| full_name | salary | so_thu_tu | hang | hang_lien_tuc |
|---|---|---|---|---|
| Nguyễn Minh Quân | 60000 | 1 | 1 | 1 |
| Lê Hoàng Nam | 38000 | 2 | 2 | 2 |
| Trần Thu Hà | 35000 | 3 | 3 | 3 |
| Phạm Ngọc Lan | 32000 | 4 | 4 | 4 |
| Đỗ Quang Huy | 28000 | 5 | 5 | 5 |
| Lý Thanh Tâm | 28000 | 6 | 5 | 5 |
| Võ Đức Thịnh | 25000 | 7 | 7 | 6 |
| Hoàng Anh Tuấn | 22000 | 8 | 8 | 7 |
| Trịnh Bảo Ngọc | 20000 | 9 | 9 | 8 |
| Phan Gia Bảo | 18000 | 10 | 10 | 9 |
| Mai Thùy Linh | 17000 | 11 | 11 | 10 |
| Đặng Thị Mai | 15000 | 12 | 12 | 11 |
| Bùi Văn Long | 15000 | 13 | 12 | 11 |
| Ngô Thị Hương | 13000 | 14 | 14 | 12 |

*… và 3 dòng nữa*

Hãy nhìn vào hai kỹ sư lương 28000 ở dòng 5 và 6:

- **`ROW_NUMBER`** đánh số liên tục 1, 2, 3… và không bao giờ trùng: hai kỹ sư nhận số 5 và 6. Ai nhận số nào phụ thuộc vào khóa sắp xếp phụ, ở đây là `employee_id`.
- **`RANK`** cho những dòng bằng nhau **cùng hạng**, rồi **bỏ qua** các hạng tiếp theo: hai kỹ sư cùng hạng 5, và người tiếp theo là hạng **7**. Đây là cách xếp hạng trong thể thao: hai vận động viên đồng hạng nhì thì không có ai hạng ba.
- **`DENSE_RANK`** cũng cho những dòng bằng nhau cùng hạng, nhưng **không bỏ** hạng nào: người tiếp theo là hạng **6**. Hạng cuối cùng, vì vậy, bằng số mức lương khác nhau.

Cả ba hàm đều có cặp ngoặc rỗng `()`, vì chúng không nhận tham số nào: chúng chỉ cần biết thứ tự sắp xếp trong `OVER`.

## Xếp hạng trong từng nhóm

Thêm `PARTITION BY`, việc xếp hạng bắt đầu lại từ 1 trong mỗi phân vùng. Mỗi người đứng thứ mấy về lương **trong phòng của mình**?

```sql
SELECT full_name, department_id, salary,
       RANK() OVER (PARTITION BY department_id ORDER BY salary DESC) AS hang_trong_phong
FROM employees
WHERE department_id IS NOT NULL
ORDER BY department_id, hang_trong_phong, full_name;
```

**Kết quả:**

| full_name | department_id | salary | hang_trong_phong |
|---|---|---|---|
| Nguyễn Minh Quân | 1 | 60000 | 1 |
| Trần Thu Hà | 2 | 35000 | 1 |
| Hoàng Anh Tuấn | 2 | 22000 | 2 |
| Bùi Văn Long | 2 | 15000 | 3 |
| Đặng Thị Mai | 2 | 15000 | 3 |
| Ngô Thị Hương | 2 | 13000 | 5 |
| Lê Hoàng Nam | 3 | 38000 | 1 |
| Lý Thanh Tâm | 3 | 28000 | 2 |
| Đỗ Quang Huy | 3 | 28000 | 2 |
| Trịnh Bảo Ngọc | 3 | 20000 | 4 |

*… và 6 dòng nữa*

Mỗi phòng có một người hạng 1, là trưởng phòng. Phòng Kinh doanh có hai người đồng hạng 3 với lương 15000, nên người tiếp theo là hạng 5.

## Câu lệnh được xử lý như thế nào?

Hãy xem kỹ phòng Kỹ thuật trong câu lệnh trên.

**Bước 1 – FROM, WHERE.** Giữ 16 nhân viên đã có phòng ban.

**Bước 2 – Chia phân vùng theo department_id.** Phòng Kỹ thuật là một phân vùng gồm 4 người.

**Bước 3 – Sắp xếp trong phân vùng theo salary DESC, rồi đánh hạng.** Lê Hoàng Nam (38000) hạng 1; hai kỹ sư cùng 28000 đồng hạng 2; Trịnh Bảo Ngọc (20000) là người thứ tư trong thứ tự sắp xếp, nên `RANK` cho hạng 4.

**Kết quả:**

| full_name | salary | vi_tri | hang |
|---|---|---|---|
| Lê Hoàng Nam | 38000 | 1 | 1 |
| Đỗ Quang Huy | 28000 | 2 | 2 |
| Lý Thanh Tâm | 28000 | 3 | 2 |
| Trịnh Bảo Ngọc | 20000 | 4 | 4 |

Cột `vi_tri` cho thấy cách `RANK` thực sự được tính: hạng của một dòng là **vị trí của dòng đầu tiên** có cùng giá trị. Hai kỹ sư ở vị trí 2 và 3, cùng lương, nên cùng nhận hạng 2; người ở vị trí 4 nhận hạng 4.

**Bước 4 – SELECT, ORDER BY.** Ghép lại các phân vùng và sắp xếp kết quả cuối cùng.

## Chọn hàm nào?

| Hàm | Khi có đồng hạng | Dùng khi |
|---|---|---|
| `ROW_NUMBER` | mỗi dòng một số khác nhau | cần **đúng N dòng**: lấy đúng một dòng mỗi nhóm, phân trang, đánh số thứ tự |
| `RANK` | cùng hạng, bỏ qua hạng sau | xếp hạng kiểu thi đấu: "hạng 1, đồng hạng 2, hạng 4" |
| `DENSE_RANK` | cùng hạng, không bỏ hạng | lấy **N mức giá trị** cao nhất, như "ba mức lương cao nhất" |

Với `ROW_NUMBER`, hãy luôn thêm một **khóa sắp xếp phụ** không trùng, như `employee_id`. Nếu không, khi có hai dòng bằng nhau, hệ thống được phép đánh số theo bất kỳ thứ tự nào, và kết quả có thể thay đổi giữa hai lần chạy. Một báo cáo mà mỗi lần chạy lại cho ra một kết quả khác là một báo cáo không ai tin được.

## Lọc theo hạng

Xếp hạng thường đi kèm với lọc: "hai người lương cao nhất mỗi phòng", "sản phẩm bán chạy nhất mỗi danh mục". Nhưng như bạn đã biết từ bài I38, window function không dùng được trong `WHERE`. Hãy tính hạng trong một CTE, rồi lọc ở câu lệnh chính:

```sql
WITH xep_hang AS (
    SELECT full_name, department_id, salary,
           DENSE_RANK() OVER (PARTITION BY department_id ORDER BY salary DESC) AS hang
    FROM employees
    WHERE department_id IS NOT NULL
)
SELECT full_name, department_id, salary, hang
FROM xep_hang
WHERE hang <= 2
ORDER BY department_id, hang, full_name;
```

**Kết quả:**

| full_name | department_id | salary | hang |
|---|---|---|---|
| Nguyễn Minh Quân | 1 | 60000 | 1 |
| Trần Thu Hà | 2 | 35000 | 1 |
| Hoàng Anh Tuấn | 2 | 22000 | 2 |
| Lê Hoàng Nam | 3 | 38000 | 1 |
| Lý Thanh Tâm | 3 | 28000 | 2 |
| Đỗ Quang Huy | 3 | 28000 | 2 |
| Phạm Ngọc Lan | 4 | 32000 | 1 |
| Phan Gia Bảo | 4 | 18000 | 2 |

*… và 3 dòng nữa*

Câu hỏi là "hai **mức lương** cao nhất mỗi phòng", nên `DENSE_RANK` là lựa chọn phù hợp. Phòng Kỹ thuật và phòng Kho vận có 3 người trong kết quả, vì có hai người cùng một mức lương; Ban Giám đốc chỉ có 1 người. Nếu câu hỏi là "đúng hai người mỗi phòng", bạn sẽ dùng `ROW_NUMBER`, và phải tự quyết định ai được giữ lại khi đồng hạng.

> **Trên các hệ khác.** Khi cột sắp xếp có `NULL`, mỗi hệ đặt `NULL` ở một chỗ khác nhau. Trong môi trường học, `NULL` luôn đứng cuối, dù sắp tăng hay giảm. Trên PostgreSQL và Oracle, khi sắp **giảm dần**, `NULL` lại đứng **đầu**: một sản phẩm chưa có giá sẽ được xếp hạng 1 trong danh sách "đắt nhất"! Như bạn đã học ở bài B17, hãy viết rõ `NULLS LAST` hoặc `NULLS FIRST` ngay trong `OVER`, chẳng hạn `RANK() OVER (ORDER BY price DESC NULLS LAST)`.

## Kết luận

Ba hàm xếp hạng khác nhau ở cách xử lý những dòng bằng nhau:

- `ROW_NUMBER()` đánh số liên tục, không trùng; hãy thêm khóa sắp xếp phụ để kết quả luôn cố định;
- `RANK()` cho đồng hạng và bỏ qua hạng sau (1, 2, 2, 4); `DENSE_RANK()` cho đồng hạng nhưng không bỏ hạng (1, 2, 2, 3);
- cả ba đều cần `ORDER BY` trong `OVER`; thêm `PARTITION BY` để xếp hạng lại từ 1 trong mỗi nhóm;
- chọn `ROW_NUMBER` khi cần đúng N dòng, `RANK` cho xếp hạng kiểu thi đấu, `DENSE_RANK` khi cần N mức giá trị;
- muốn lọc theo hạng, hãy tính hạng trong một CTE rồi lọc ở câu lệnh chính;
- viết rõ `NULLS LAST` hoặc `NULLS FIRST` khi cột sắp xếp có thể có `NULL`.

## Quiz

### Câu 1

Bốn người có lương 50, 40, 40, 30, sắp giảm dần. `RANK()` cho ra các hạng nào?

- A. 1, 2, 3, 4
- B. 1, 2, 2, 3
- C. 1, 2, 2, 4
- D. 1, 1, 2, 3

**Đáp án: C.** Hai người lương 40 đồng hạng 2, và hạng 3 bị bỏ qua. `DENSE_RANK()` sẽ cho 1, 2, 2, 3; `ROW_NUMBER()` sẽ cho 1, 2, 3, 4.

### Câu 2

Với cùng dữ liệu ở Câu 1, `DENSE_RANK()` của người lương 30 là bao nhiêu?

- A. 2
- B. 3
- C. 4
- D. 1

**Đáp án: B.** `DENSE_RANK` không bỏ hạng: các mức lương 50, 40, 30 lần lượt có hạng 1, 2, 3.

### Câu 3

Bạn cần lấy **đúng một** đơn hàng mới nhất của mỗi khách, kể cả khi một khách có hai đơn cùng ngày. Hàm nào phù hợp?

- A. `RANK()`
- B. `DENSE_RANK()`
- C. `ROW_NUMBER()`, với một khóa sắp xếp phụ như `order_id`
- D. `COUNT(*)`

**Đáp án: C.** `RANK` và `DENSE_RANK` cho hai đơn cùng ngày cùng hạng 1, nên lọc `hang = 1` sẽ ra hai dòng. `ROW_NUMBER` luôn cho đúng một dòng số 1 mỗi khách.

### Câu 4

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

### Câu 5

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

## Thực hành

### Bài 1. Bảng xếp hạng giá

Xếp hạng mọi sản phẩm theo giá từ cao xuống thấp, bằng cả `RANK` (`hang`) và `DENSE_RANK` (`hang_lien_tuc`). Sản phẩm chưa có giá phải đứng cuối, trên **mọi** hệ quản trị. Hiển thị `product_name`, `price`, `hang`, `hang_lien_tuc`; sắp theo giá giảm dần (chưa có giá ở cuối), rồi theo tên.

Gợi ý: viết `NULLS LAST` cả trong `OVER` lẫn trong `ORDER BY` cuối câu lệnh.

**Lời giải**

```sql
SELECT product_name, price,
       RANK()       OVER (ORDER BY price DESC NULLS LAST) AS hang,
       DENSE_RANK() OVER (ORDER BY price DESC NULLS LAST) AS hang_lien_tuc
FROM products
ORDER BY price DESC NULLS LAST, product_name;
```

**Kết quả:**

| product_name | price | hang | hang_lien_tuc |
|---|---|---|---|
| Điện thoại Nova 5 Pro | 8990 | 1 | 1 |
| Điện thoại Nova 5 | 5990 | 2 | 2 |
| Đồng hồ thông minh Fit | 2490 | 3 | 3 |
| Nồi chiên không dầu | 1890 | 4 | 4 |
| Tai nghe chụp tai Studio | 1290 | 5 | 5 |
| Máy xay sinh tố | 990 | 6 | 6 |
| Bộ dao nhà bếp | 650 | 7 | 7 |
| Tai nghe Bluetooth Q2 | 650 | 7 | 7 |
| Áo khoác gió | 450 | 9 | 8 |
| Quần jean nam | 420 | 10 | 9 |
| Chảo chống dính 26cm | 320 | 11 | 10 |
| Áo sơ mi nữ | 320 | 11 | 10 |

*… và 8 dòng nữa*

Có ba cặp đồng giá: 650, 320 và 90. Ở cuối bảng, `hang` của "Áo len cổ lọ" là 20, còn `hang_lien_tuc` là 17, vì 20 sản phẩm chỉ có 17 mức giá khác nhau (kể cả "chưa có giá"). Khoảng cách giữa hai cột cho biết có bao nhiêu chỗ đồng hạng.

### Bài 2. Bảng xếp hạng khách hàng

Xếp hạng các khách hàng theo tổng tiền các đơn đã giao: `full_name`, `tong_tien`, `hang`. Sắp theo hạng.

Gợi ý: một CTE tính tổng tiền theo khách, rồi `RANK()` trên CTE đó và nối với `customers` để lấy tên. Window function có thể dùng ngay trên kết quả của `GROUP BY`, nhưng tách thành CTE sẽ dễ đọc hơn.

**Lời giải**

```sql
WITH chi_tieu AS (
    SELECT customer_id, SUM(total_amount) AS tong_tien
    FROM orders
    WHERE status = 'delivered'
    GROUP BY customer_id
)
SELECT c.full_name, ct.tong_tien,
       RANK() OVER (ORDER BY ct.tong_tien DESC) AS hang
FROM chi_tieu ct
JOIN customers c ON c.customer_id = ct.customer_id
ORDER BY hang;
```

**Kết quả:**

| full_name | tong_tien | hang |
|---|---|---|
| Vũ Thị Em | 13540 | 1 |
| Ngô Quốc Khánh | 10580 | 2 |
| Bùi Thị Hạnh | 10290 | 3 |
| PHẠM THỊ DUNG  | 9910 | 4 |
| trần thị bình | 7870 | 5 |
| Nguyễn Văn An | 5890 | 6 |

*… và 5 dòng nữa*

Khách 6, Vũ Thị Em, đứng đầu. Không có đồng hạng nên ba hàm xếp hạng cho cùng kết quả ở đây; nhưng dùng `RANK` vẫn là lựa chọn an toàn cho một bảng xếp hạng công khai, vì nếu sau này có hai khách bằng tiền nhau, họ sẽ được xếp đồng hạng một cách công bằng.

### Bài 3. Người lương cao nhất mỗi phòng, đúng một người

Với mỗi phòng ban, chọn **đúng một** người có lương cao nhất. Nếu có đồng hạng, chọn người có `employee_id` nhỏ hơn. Hiển thị `department_id`, `full_name`, `salary`, sắp theo `department_id`. Không tính người chưa có phòng ban.

Gợi ý: `ROW_NUMBER()` trong một CTE, với `PARTITION BY department_id` và một khóa sắp xếp phụ.

**Lời giải**

```sql
WITH xep_hang AS (
    SELECT department_id, full_name, salary,
           ROW_NUMBER() OVER (PARTITION BY department_id
                              ORDER BY salary DESC, employee_id) AS so_thu_tu
    FROM employees
    WHERE department_id IS NOT NULL
)
SELECT department_id, full_name, salary
FROM xep_hang
WHERE so_thu_tu = 1
ORDER BY department_id;
```

**Kết quả:**

| department_id | full_name | salary |
|---|---|---|
| 1 | Nguyễn Minh Quân | 60000 |
| 2 | Trần Thu Hà | 35000 |
| 3 | Lê Hoàng Nam | 38000 |
| 4 | Phạm Ngọc Lan | 32000 |
| 5 | Võ Đức Thịnh | 25000 |

Năm phòng, năm người, mỗi phòng đúng một dòng. Ở đây không phòng nào có đồng hạng ở vị trí cao nhất, nên kết quả trùng với cách dùng `RANK`. Nhưng hãy thử đổi `salary DESC` thành `salary` (lương **thấp** nhất mỗi phòng): phòng Kho vận có hai người cùng lương thấp nhất 11000, và chỉ nhờ khóa phụ `employee_id` mà `ROW_NUMBER` luôn chọn cùng một người. Mẫu "`ROW_NUMBER` trong CTE, lọc bằng `= 1`" là một trong những mẫu câu lệnh hữu ích nhất bạn sẽ học, và bạn sẽ dùng nó ở bài thực hành I43.
