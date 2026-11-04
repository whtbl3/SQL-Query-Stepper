# Quiz: CASE & NULL

Chương này cho bạn những công cụ để tự tạo ra giá trị mới từ dữ liệu: `CASE` để gắn nhãn theo điều kiện, `CASE` bên trong hàm tổng hợp để đếm, cộng có điều kiện và xoay bảng, cùng `COALESCE` và `NULLIF` để kiểm soát `NULL` và tránh phép chia cho 0. Bài quiz này gom lại câu hỏi của từng bài, rồi kết thúc bằng vài câu hỏi tổng hợp, mỗi câu cần đến kiến thức của nhiều bài cùng lúc.

## Ôn lại quiz của từng bài

### I31 · CASE WHEN

#### Câu 1

Một sản phẩm có giá 650. Biểu thức sau trả về gì?

```sql
CASE
    WHEN price < 300 THEN 'Bình dân'
    WHEN price < 1000 THEN 'Trung cấp'
    WHEN price < 5000 THEN 'Cao cấp'
    ELSE 'Siêu cao cấp'
END
```

- A. `'Bình dân'`
- B. `'Trung cấp'`
- C. `'Cao cấp'`
- D. `'Trung cấp'` và `'Cao cấp'`

**Đáp án: B.** 650 thỏa cả `price < 1000` lẫn `price < 5000`, nhưng `CASE` dừng ở điều kiện đúng đầu tiên. Một biểu thức `CASE` luôn chỉ trả về một giá trị.

#### Câu 2

Biểu thức `CASE WHEN price > 1000 THEN 'Đắt' END` trả về gì với sản phẩm giá 500?

- A. `'Đắt'`
- B. `'Rẻ'`
- C. `NULL`
- D. Báo lỗi vì thiếu `ELSE`

**Đáp án: C.** `ELSE` không bắt buộc. Khi không có `ELSE` và không điều kiện nào đúng, `CASE` trả về `NULL`.

#### Câu 3

Sản phẩm "Áo len cổ lọ" có `price` là `NULL`. Biểu thức sau trả về gì với sản phẩm này?

```sql
CASE
    WHEN price < 300 THEN 'Bình dân'
    WHEN price <= 1000 THEN 'Trung cấp'
    ELSE 'Cao cấp'
END
```

- A. `'Bình dân'`
- B. `'Trung cấp'`
- C. `'Cao cấp'`
- D. `NULL`

**Đáp án: C.** Hai điều kiện so sánh với `NULL` đều là "không biết", không phải "đúng", nên `CASE` đi tới `ELSE`. Đây là lý do nên có một nhánh `WHEN price IS NULL` riêng.

#### Câu 4

Biểu thức nào **không bao giờ** trả về `'Chưa rõ'`, kể cả khi `phone` là `NULL`?

- A. `CASE WHEN phone IS NULL THEN 'Chưa rõ' ELSE phone END`
- B. `CASE phone WHEN NULL THEN 'Chưa rõ' ELSE phone END`
- C. `CASE WHEN phone IS NOT NULL THEN phone ELSE 'Chưa rõ' END`
- D. Cả ba đều có thể trả về `'Chưa rõ'`

**Đáp án: B.** Dạng đơn giản so sánh `phone = NULL`, và phép so sánh đó luôn là "không biết". A và C đều đúng.

#### Câu 5

Bạn muốn đơn `pending` lên đầu danh sách, rồi đến `shipping`, rồi các trạng thái khác. Cách viết nào đúng?

- A. `ORDER BY status`
- B. `ORDER BY status DESC`
- C. `ORDER BY CASE status WHEN 'pending' THEN 1 WHEN 'shipping' THEN 2 ELSE 3 END`
- D. `ORDER BY 'pending', 'shipping'`

**Đáp án: C.** A và B sắp theo thứ tự chữ cái, không theo mức ưu tiên; D sắp theo hai giá trị hằng, không có tác dụng gì.

### I32 · CASE trong hàm tổng hợp: đếm có điều kiện và pivot

#### Câu 1

Biểu thức `SUM(CASE WHEN status = 'delivered' THEN 1 ELSE 0 END)` tính gì trong mỗi nhóm?

- A. Tổng tiền các đơn đã giao
- B. Số đơn đã giao
- C. Tỷ lệ đơn đã giao
- D. Số đơn chưa giao

**Đáp án: B.** Mỗi đơn đã giao đóng góp 1, các đơn khác đóng góp 0, nên tổng là số đơn đã giao.

#### Câu 2

Khách 1 không có đơn bị hủy nào. Trong nhóm của khách 1, `SUM(CASE WHEN status = 'cancelled' THEN 1 END)` có giá trị bao nhiêu?

- A. 0
- B. 1
- C. `NULL`
- D. 5

**Đáp án: C.** Thiếu `ELSE 0`, mọi giá trị `CASE` của khách 1 đều là `NULL`, và `SUM` của toàn `NULL` là `NULL`. `COUNT(CASE … END)` thì cho ra 0.

#### Câu 3

Câu lệnh nào cho ra **mỗi khách một dòng**, với cột `da_huy` là số đơn bị hủy của khách đó, kể cả khi số đó bằng 0?

- A. `SELECT customer_id, COUNT(*) AS da_huy FROM orders WHERE status = 'cancelled' GROUP BY customer_id`
- B. `SELECT customer_id, SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS da_huy FROM orders GROUP BY customer_id`
- C. `SELECT customer_id, status, COUNT(*) AS da_huy FROM orders GROUP BY customer_id, status`
- D. `SELECT customer_id, CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END AS da_huy FROM orders`

**Đáp án: B.** A làm mất những khách không có đơn hủy; C cho nhiều dòng mỗi khách; D không nhóm, nên mỗi đơn một dòng.

#### Câu 4

Biểu thức nào tính đúng **tỷ lệ phần trăm** đơn bị hủy trong mỗi nhóm, trên mọi hệ quản trị?

- A. `100 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*)`
- B. `100.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*)`
- C. `SUM(CASE WHEN status = 'cancelled' THEN 100 END)`
- D. `COUNT(status = 'cancelled') / COUNT(*)`

**Đáp án: B.** A có thể bị cắt phần lẻ trên những hệ chia số nguyên thành số nguyên; C không chia cho tổng số đơn; D đếm mọi dòng có `status` khác `NULL`, không phải số đơn bị hủy.

#### Câu 5

"Pivot" có nghĩa là gì?

- A. Sắp xếp kết quả theo nhiều cột
- B. Biến các giá trị khác nhau của một cột thành các cột riêng trong kết quả
- C. Nối hai bảng theo khóa
- D. Loại bỏ các dòng trùng lặp

**Đáp án: B.** Chẳng hạn, mỗi phương thức thanh toán trở thành một cột doanh thu, thay vì là một dòng riêng.

### I33 · COALESCE, NULLIF và phép chia cho 0

#### Câu 1

`COALESCE(NULL, NULL, 'b', 'c')` trả về gì?

- A. `NULL`
- B. `'b'`
- C. `'c'`
- D. `'bc'`

**Đáp án: B.** `COALESCE` trả về giá trị đầu tiên không phải `NULL` trong danh sách.

#### Câu 2

`NULLIF(10, 10)` và `NULLIF(10, 0)` lần lượt trả về gì?

- A. `10` và `NULL`
- B. `NULL` và `10`
- C. `0` và `10`
- D. `NULL` và `NULL`

**Đáp án: B.** `NULLIF(a, b)` trả về `NULL` khi hai giá trị bằng nhau, và trả về `a` khi chúng khác nhau.

#### Câu 3

Một báo cáo tính `doanh_thu / so_don` cho từng nhóm. Trên PostgreSQL, câu lệnh báo lỗi vì một nhóm có `so_don` bằng 0. Cách sửa nào chạy được trên mọi hệ?

- A. `doanh_thu / COALESCE(so_don, 0)`
- B. `doanh_thu / NULLIF(so_don, 0)`
- C. `NULLIF(doanh_thu / so_don, 0)`
- D. `COALESCE(doanh_thu, 0) / so_don`

**Đáp án: B.** Mẫu số bằng 0 trở thành `NULL`, và phép chia cho `NULL` cho ra `NULL` thay vì lỗi. A vẫn chia cho 0; C và D vẫn thực hiện phép chia cho 0 trước khi kịp xử lý.

#### Câu 4

Vì sao câu lệnh sau báo lỗi?

```sql
SELECT COALESCE(price, 'Chưa có giá') FROM products;
```

- A. Vì `COALESCE` chỉ nhận đúng một tham số
- B. Vì `price` là số còn `'Chưa có giá'` là chuỗi, hai kiểu không khớp nhau
- C. Vì không được dùng `COALESCE` trong `SELECT`
- D. Vì `price` không có giá trị `NULL` nào

**Đáp án: B.** Các tham số của `COALESCE` phải có kiểu tương thích. Viết `COALESCE(CAST(price AS VARCHAR), 'Chưa có giá')` để sửa.

#### Câu 5

Phòng Pháp chế chưa có nhân viên nào. Trong câu lệnh `departments d LEFT JOIN employees e … GROUP BY d.department_name`, biểu thức nào cho ra **0** với phòng này?

- A. `SUM(e.salary)`
- B. `AVG(e.salary)`
- C. `COALESCE(SUM(e.salary), 0)`
- D. `MAX(e.salary)`

**Đáp án: C.** `SUM`, `AVG` và `MAX` của một tập không có giá trị nào đều là `NULL`; `COALESCE` đổi `NULL` đó thành 0.

## Câu hỏi tổng hợp

### Câu 1

Bốn đơn bị hủy có tổng tiền lần lượt là 450, 1290, 8990 và 990. Câu lệnh sau trả về gì?

```sql
SELECT SUM(CASE WHEN status = 'cancelled' THEN total_amount ELSE 0 END) AS tien_bi_huy
FROM orders;
```

- A. 4
- B. 11720
- C. 90310
- D. `NULL`

**Đáp án: B.** Mỗi đơn bị hủy đóng góp tổng tiền của nó, các đơn khác đóng góp 0: 450 + 1290 + 8990 + 990 = 11720.

**Kết quả:**

| tien_bi_huy |
|---|
| 11720 |

### Câu 2

Có 38 đơn, trong đó 4 đơn bị hủy. Câu lệnh sau trả về khoảng bao nhiêu?

```sql
SELECT AVG(CASE WHEN status = 'cancelled' THEN 1.0 ELSE 0 END) AS ty_le_huy
FROM orders;
```

- A. 4
- B. 0.105
- C. 10.5
- D. 0.25

**Đáp án: B.** Trung bình của 4 số 1 và 34 số 0 là 4 / 38, khoảng 0.105, tức tỷ lệ hủy khoảng 10,5%. Lấy trung bình của một biểu thức 1/0 là một cách viết gọn để tính tỷ lệ.

**Kết quả:**

| ty_le_huy |
|---|
| 0.10526315789473684 |

### Câu 3

Biểu thức `COALESCE(NULLIF(x, 0), 1)` trả về gì lần lượt với `x` bằng 5, bằng 0, và là `NULL`?

- A. 5, 0, `NULL`
- B. 5, 1, 1
- C. 5, `NULL`, 1
- D. 1, 1, 1

**Đáp án: B.** Với 5, `NULLIF` giữ nguyên 5. Với 0, `NULLIF` biến nó thành `NULL`, rồi `COALESCE` thay bằng 1. Với `NULL`, `NULLIF` giữ nguyên `NULL`, rồi `COALESCE` thay bằng 1.

### Câu 4

Bạn muốn liệt kê **mọi** phòng ban cùng số nhân viên có lương từ 30000 trở lên, kể cả những phòng có 0 người. Câu lệnh nào đúng?

- A. `SELECT d.department_name, COUNT(*) FROM departments d LEFT JOIN employees e ON e.department_id = d.department_id WHERE e.salary >= 30000 GROUP BY d.department_name`
- B. `SELECT d.department_name, SUM(CASE WHEN e.salary >= 30000 THEN 1 ELSE 0 END) FROM departments d LEFT JOIN employees e ON e.department_id = d.department_id GROUP BY d.department_name`
- C. `SELECT d.department_name, SUM(CASE WHEN e.salary >= 30000 THEN 1 END) FROM departments d LEFT JOIN employees e ON e.department_id = d.department_id GROUP BY d.department_name`
- D. `SELECT d.department_name, COUNT(e.salary >= 30000) FROM departments d LEFT JOIN employees e ON e.department_id = d.department_id GROUP BY d.department_name`

**Đáp án: B.** A rơi vào bẫy của bài I05: `WHERE` loại những phòng không có ai đạt mức lương, kể cả phòng chưa có nhân viên. C cho `NULL` thay vì 0 ở những phòng không có ai đạt mức. D đếm mọi dòng có lương khác `NULL`, vì một biểu thức so sánh sai vẫn là một giá trị khác `NULL`. Một cách đúng khác là đặt điều kiện lương vào `ON`, như ở bài I05.

```sql
SELECT d.department_name,
       SUM(CASE WHEN e.salary >= 30000 THEN 1 ELSE 0 END) AS so_nv_luong_cao
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_name
ORDER BY d.department_name;
```

**Kết quả:**

| department_name | so_nv_luong_cao |
|---|---|
| Ban Giám đốc | 1 |
| Kho vận | 0 |
| Kinh doanh | 1 |
| Kỹ thuật | 1 |
| Marketing | 1 |
| Pháp chế | 0 |

### Câu 5

Sản phẩm "Áo len cổ lọ" có `price` là `NULL`. Biểu thức nào gắn đúng nhãn `'Chưa có giá'` cho sản phẩm này, và nhãn phân khúc cho các sản phẩm khác?

- A. `CASE WHEN price < 300 THEN 'Bình dân' WHEN price <= 1000 THEN 'Trung cấp' ELSE 'Cao cấp' END`
- B. `CASE WHEN price < 300 THEN 'Bình dân' WHEN price <= 1000 THEN 'Trung cấp' WHEN price IS NULL THEN 'Chưa có giá' ELSE 'Cao cấp' END`
- C. `CASE price WHEN NULL THEN 'Chưa có giá' WHEN price < 300 THEN 'Bình dân' ELSE 'Cao cấp' END`
- D. `COALESCE(price, 'Chưa có giá')`

**Đáp án: B.** Với `price` là `NULL`, hai điều kiện đầu là "không biết", nên `CASE` đi tiếp tới `WHEN price IS NULL`. A gắn nhãn "Cao cấp" cho sản phẩm chưa có giá; C dùng dạng đơn giản, không bắt được `NULL`; D báo lỗi vì hai tham số khác kiểu. Đặt `WHEN price IS NULL` lên đầu cũng đúng, và dễ đọc hơn.
