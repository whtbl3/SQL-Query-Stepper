# COALESCE, NULLIF và phép chia cho 0

*5 phút đọc*

Báo cáo sản phẩm bạn sửa ở bài I30 cuối cùng đã cho ra những con số đúng. Nhưng khi đội website đưa nó lên trang quản trị, những ô `NULL` hiện ra thành chữ "NULL" trơ trọi bên cạnh những sản phẩm chưa có đánh giá. Người xem không biết đó là "0 đánh giá", là "lỗi dữ liệu", hay là "chưa tính xong".

Cùng lúc đó, một báo cáo tăng trưởng doanh thu theo sản phẩm lại hiện ra một con số lạ: `inf`. Hai chuyện tưởng như không liên quan, nhưng đều xoay quanh `NULL`. Bài này giới thiệu hai hàm nhỏ mà bạn sẽ dùng hằng ngày: `COALESCE` để **thay** `NULL` bằng một giá trị khác, và `NULLIF` để **biến** một giá trị thành `NULL`, cùng với cách dùng nó để tránh phép chia cho 0.

## COALESCE: thay NULL bằng một giá trị khác

`COALESCE(a, b, c, …)` trả về giá trị **đầu tiên không phải `NULL`** trong danh sách. Với hai tham số, `COALESCE(cột, giá_trị_mặc_định)` nghĩa là: "lấy giá trị của cột, nếu nó là `NULL` thì lấy giá trị mặc định".

Với nhiều tham số, `COALESCE` thử lần lượt từng giá trị. Bộ phận chăm sóc khách hàng muốn có một cách liên lạc cho mỗi khách: ưu tiên số điện thoại, không có thì dùng email:

```sql
SELECT customer_id, full_name, phone, email,
       COALESCE(phone, email, 'Không có cách liên lạc') AS lien_lac
FROM customers
WHERE customer_id IN (2, 3, 7)
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | full_name | phone | email | lien_lac |
|---|---|---|---|---|
| 2 | trần thị bình | 0912345678 | NULL | 0912345678 |
| 3 |   Lê Văn Cường | NULL | cuong.le@mail.vn | cuong.le@mail.vn |
| 7 | Đỗ Văn Giang | NULL | NULL | Không có cách liên lạc |

Khách 2 có số điện thoại; khách 3 không có số điện thoại nên dùng email; khách 7 không có cả hai, nên nhận giá trị cuối cùng trong danh sách.

`COALESCE` đặc biệt hữu ích sau `LEFT JOIN` và sau các hàm tổng hợp trên một tập rỗng. Chẳng hạn, quỹ lương của một phòng chưa có ai là `NULL`, như bạn đã thấy ở bài I03, nhưng trên báo cáo, nó nên là 0:

```sql
SELECT d.department_name,
       COUNT(e.employee_id) AS so_nv,
       SUM(e.salary) AS quy_luong,
       COALESCE(SUM(e.salary), 0) AS quy_luong_bao_cao
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
GROUP BY d.department_name
ORDER BY d.department_name;
```

**Kết quả:**

| department_name | so_nv | quy_luong | quy_luong_bao_cao |
|---|---|---|---|
| Ban Giám đốc | 1 | 60000 | 60000 |
| Kho vận | 3 | 47000 | 47000 |
| Kinh doanh | 5 | 100000 | 100000 |
| Kỹ thuật | 4 | 114000 | 114000 |
| Marketing | 3 | 67000 | 67000 |
| Pháp chế | 0 | NULL | 0 |

Dòng của phòng Pháp chế cho thấy rõ sự khác biệt: `quy_luong` là `NULL`, còn `quy_luong_bao_cao` là 0.

> **Lưu ý.** Chỉ dùng `COALESCE` khi `NULL` thật sự có nghĩa là 0, hay "không có". Quỹ lương của một phòng không có ai đúng là 0 đồng. Nhưng giá của "Áo len cổ lọ" là `NULL` vì **chưa biết**, chứ không phải vì sản phẩm được tặng miễn phí. Thay nó bằng 0 sẽ khiến giá trung bình bị kéo xuống, và có khi còn khiến website bán sản phẩm với giá 0 đồng.

## Kiểu dữ liệu phải khớp nhau

Mọi tham số của `COALESCE` phải có **cùng kiểu**, hoặc kiểu tương thích. Thử hiện chữ "Chưa có giá" thay cho giá `NULL`:

```sql
SELECT product_name, COALESCE(price, 'Chưa có giá') AS gia
FROM products
WHERE product_id = 18;
```

**Lỗi**

```text
Conversion Error: Could not convert string 'Chưa có giá' to INT32
```

Cột `price` là số nguyên, còn `'Chưa có giá'` là chuỗi, nên hệ thống không biết kết quả nên có kiểu gì. Muốn hiện chữ, hãy chuyển giá sang chuỗi trước, bằng `CAST` mà bạn đã học ở bài B28:

```sql
SELECT product_name, COALESCE(CAST(price AS VARCHAR), 'Chưa có giá') AS gia
FROM products
WHERE product_id = 18;
```

**Kết quả:**

| product_name | gia |
|---|---|
| Áo len cổ lọ | Chưa có giá |

## NULLIF: biến một giá trị thành NULL

`NULLIF(a, b)` làm điều ngược lại với `COALESCE`: nó trả về `NULL` nếu `a` **bằng** `b`, và trả về `a` nếu không.

```sql
SELECT NULLIF(5, 0) AS a, NULLIF(0, 0) AS b, NULLIF('', '') AS c;
```

**Kết quả:**

| a | b | c |
|---|---|---|
| 5 | NULL | NULL |

Nghe có vẻ lạ: ai lại muốn tạo ra `NULL`? Thực ra, có hai tình huống rất phổ biến. Thứ nhất, khi làm sạch dữ liệu: một ô nhập liệu bị bỏ trống thường được lưu thành chuỗi rỗng `''` thay vì `NULL`, và `NULLIF(TRIM(cột), '')` đưa chúng về `NULL` để `IS NULL` và `COUNT` xử lý đúng. Thứ hai, và quan trọng hơn: tránh phép chia cho 0.

## Phép chia cho 0

Đây là báo cáo tăng trưởng doanh thu từ năm 2024 sang năm 2025 của ba sản phẩm, chỉ tính đơn không bị hủy:

```sql
WITH dt AS (
    SELECT p.product_id, p.product_name,
           SUM(CASE WHEN o.order_date < DATE '2025-01-01'
                    THEN oi.quantity * oi.unit_price ELSE 0 END) AS dt_2024,
           SUM(CASE WHEN o.order_date >= DATE '2025-01-01'
                    THEN oi.quantity * oi.unit_price ELSE 0 END) AS dt_2025
    FROM order_items oi
    JOIN orders o   ON o.order_id = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.status <> 'cancelled'
    GROUP BY p.product_id, p.product_name
)
SELECT product_name, dt_2024, dt_2025,
       ROUND(100.0 * (dt_2025 - dt_2024) / dt_2024, 1) AS tang_truong
FROM dt
WHERE product_id IN (3, 6, 16)
ORDER BY product_id;
```

**Kết quả:**

| product_name | dt_2024 | dt_2025 | tang_truong |
|---|---|---|---|
| Áo khoác gió | 450 | 900 | 100.0 |
| Điện thoại Nova 5 | 17970 | 11980 | -33.3 |
| Tai nghe chụp tai Studio | 0 | 2580 | inf |

"Áo khoác gió" tăng 100%, điện thoại Nova 5 giảm 33,3%. Còn "Tai nghe chụp tai Studio" chưa bán được chiếc nào trong năm 2024, nên mẫu số bằng 0, và kết quả là `inf`, tức "vô cực". Con số này không sai về mặt toán học, nhưng vô nghĩa trên một báo cáo, và nếu bạn tính tiếp, chẳng hạn lấy trung bình tăng trưởng của mọi sản phẩm, nó sẽ làm hỏng cả phép tính.

> **Trên các hệ khác.** Mỗi hệ quản trị xử lý phép chia cho 0 theo một cách. Trong môi trường học, chia một số khác 0 cho 0 cho ra `inf`, còn `0 / 0` cho ra `nan` ("không phải là số"). PostgreSQL và SQL Server **báo lỗi**, và cả câu lệnh dừng lại, chỉ vì một dòng có mẫu số bằng 0. MySQL thì trả về `NULL`. Cách duy nhất để câu lệnh cho cùng một kết quả ở mọi nơi là tự mình xử lý mẫu số bằng 0.

Cách xử lý chuẩn là bọc mẫu số trong `NULLIF(mẫu_số, 0)`. Khi mẫu số bằng 0, nó trở thành `NULL`; và một phép chia cho `NULL` cho ra `NULL`, chứ không gây lỗi hay vô cực:

```sql
WITH dt AS (
    SELECT p.product_id, p.product_name,
           SUM(CASE WHEN o.order_date < DATE '2025-01-01'
                    THEN oi.quantity * oi.unit_price ELSE 0 END) AS dt_2024,
           SUM(CASE WHEN o.order_date >= DATE '2025-01-01'
                    THEN oi.quantity * oi.unit_price ELSE 0 END) AS dt_2025
    FROM order_items oi
    JOIN orders o   ON o.order_id = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.status <> 'cancelled'
    GROUP BY p.product_id, p.product_name
)
SELECT product_name, dt_2024, dt_2025,
       ROUND(100.0 * (dt_2025 - dt_2024) / NULLIF(dt_2024, 0), 1) AS tang_truong
FROM dt
ORDER BY tang_truong DESC NULLS LAST, product_name;
```

**Kết quả:**

| product_name | dt_2024 | dt_2025 | tang_truong |
|---|---|---|---|
| Chảo chống dính 26cm | 320 | 960 | 200.0 |
| Quần short thể thao | 180 | 540 | 200.0 |
| Hộp đựng tai nghe | 90 | 180 | 100.0 |
| Áo khoác gió | 450 | 900 | 100.0 |
| Bình giữ nhiệt 500ml | 660 | 880 | 33.3 |
| Bộ dao nhà bếp | 650 | 650 | 0.0 |

*… và 12 dòng nữa*

Giờ "Tai nghe chụp tai Studio" có `tang_truong` là `NULL`, và nằm cuối danh sách nhờ `NULLS LAST`. `NULL` ở đây mang đúng ý nghĩa: tăng trưởng từ con số 0 là **không xác định**. Nếu muốn, bạn có thể gắn thêm cho nó một nhãn riêng như "Sản phẩm mới" bằng `CASE`.

## Câu lệnh được xử lý như thế nào?

Hãy xem riêng phép chia của câu lệnh trên với ba sản phẩm.

**Bước 1 – CTE dt.** Doanh thu năm 2024 và 2025 của từng sản phẩm đã bán.

**Bước 2 – Tính NULLIF(dt_2024, 0) cho từng dòng.** Với sản phẩm có doanh thu 2024 khác 0, mẫu số giữ nguyên; với "Tai nghe chụp tai Studio", mẫu số trở thành `NULL`.

**Kết quả:**

| product_name | dt_2024 | mau_so |
|---|---|---|
| Áo khoác gió | 450 | 450 |
| Điện thoại Nova 5 | 17970 | 17970 |
| Tai nghe chụp tai Studio | 0 | NULL |

**Bước 3 – Phép chia.** Chia cho một số khác 0 cho ra tỷ lệ bình thường; chia cho `NULL` cho ra `NULL`.

**Bước 4 – ORDER BY tang_truong DESC NULLS LAST.** Những sản phẩm có tăng trưởng xác định được sắp từ cao xuống thấp; sản phẩm có tăng trưởng không xác định nằm cuối.

> **Bạn có biết?** Nhiều hệ quản trị có hàm hai tham số làm việc giống `COALESCE`: `IFNULL(a, b)` trên MySQL và SQLite, `ISNULL(a, b)` trên SQL Server, `NVL(a, b)` trên Oracle. Chúng chỉ chạy được trên hệ của mình, còn `COALESCE` là chuẩn SQL, chạy được ở mọi nơi và nhận bao nhiêu tham số cũng được.

## Kết luận

`COALESCE` và `NULLIF` giúp bạn kiểm soát `NULL` thay vì để nó tự xuất hiện:

- `COALESCE(a, b, …)` trả về giá trị đầu tiên không phải `NULL`; rất hay dùng sau `LEFT JOIN` và sau hàm tổng hợp trên tập rỗng;
- chỉ thay `NULL` bằng 0 khi `NULL` thật sự có nghĩa là 0, chứ không phải "chưa biết";
- các tham số của `COALESCE` phải cùng kiểu; muốn hiện chữ thay cho một số, hãy `CAST` số sang chuỗi trước;
- `NULLIF(a, b)` trả về `NULL` khi `a = b`, và trả về `a` nếu không;
- mỗi hệ xử lý phép chia cho 0 một kiểu (vô cực, báo lỗi, hay `NULL`); hãy luôn viết `x / NULLIF(mẫu_số, 0)` khi mẫu số có thể bằng 0.

## Quiz

### Câu 1

`COALESCE(NULL, NULL, 'b', 'c')` trả về gì?

- A. `NULL`
- B. `'b'`
- C. `'c'`
- D. `'bc'`

**Đáp án: B.** `COALESCE` trả về giá trị đầu tiên không phải `NULL` trong danh sách.

### Câu 2

`NULLIF(10, 10)` và `NULLIF(10, 0)` lần lượt trả về gì?

- A. `10` và `NULL`
- B. `NULL` và `10`
- C. `0` và `10`
- D. `NULL` và `NULL`

**Đáp án: B.** `NULLIF(a, b)` trả về `NULL` khi hai giá trị bằng nhau, và trả về `a` khi chúng khác nhau.

### Câu 3

Một báo cáo tính `doanh_thu / so_don` cho từng nhóm. Trên PostgreSQL, câu lệnh báo lỗi vì một nhóm có `so_don` bằng 0. Cách sửa nào chạy được trên mọi hệ?

- A. `doanh_thu / COALESCE(so_don, 0)`
- B. `doanh_thu / NULLIF(so_don, 0)`
- C. `NULLIF(doanh_thu / so_don, 0)`
- D. `COALESCE(doanh_thu, 0) / so_don`

**Đáp án: B.** Mẫu số bằng 0 trở thành `NULL`, và phép chia cho `NULL` cho ra `NULL` thay vì lỗi. A vẫn chia cho 0; C và D vẫn thực hiện phép chia cho 0 trước khi kịp xử lý.

### Câu 4

Vì sao câu lệnh sau báo lỗi?

```sql
SELECT COALESCE(price, 'Chưa có giá') FROM products;
```

- A. Vì `COALESCE` chỉ nhận đúng một tham số
- B. Vì `price` là số còn `'Chưa có giá'` là chuỗi, hai kiểu không khớp nhau
- C. Vì không được dùng `COALESCE` trong `SELECT`
- D. Vì `price` không có giá trị `NULL` nào

**Đáp án: B.** Các tham số của `COALESCE` phải có kiểu tương thích. Viết `COALESCE(CAST(price AS VARCHAR), 'Chưa có giá')` để sửa.

### Câu 5

Phòng Pháp chế chưa có nhân viên nào. Trong câu lệnh `departments d LEFT JOIN employees e … GROUP BY d.department_name`, biểu thức nào cho ra **0** với phòng này?

- A. `SUM(e.salary)`
- B. `AVG(e.salary)`
- C. `COALESCE(SUM(e.salary), 0)`
- D. `MAX(e.salary)`

**Đáp án: C.** `SUM`, `AVG` và `MAX` của một tập không có giá trị nào đều là `NULL`; `COALESCE` đổi `NULL` đó thành 0.

## Thực hành

### Bài 1. Danh bạ liên lạc khách hàng

Với mọi khách hàng, hiển thị `customer_id`, `full_name`, một cách liên lạc (`lien_lac`: số điện thoại nếu có, không thì email, không có cả hai thì `'Không có'`) và kênh liên lạc (`kenh`: `'Điện thoại'`, `'Email'` hoặc `'Không có'`). Sắp theo `customer_id`.

Gợi ý: `lien_lac` là một `COALESCE` ba tham số; `kenh` cần một `CASE` kiểm tra lần lượt từng cột.

**Lời giải**

```sql
SELECT customer_id, full_name,
       COALESCE(phone, email, 'Không có') AS lien_lac,
       CASE
           WHEN phone IS NOT NULL THEN 'Điện thoại'
           WHEN email IS NOT NULL THEN 'Email'
           ELSE 'Không có'
       END AS kenh
FROM customers
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | full_name | lien_lac | kenh |
|---|---|---|---|
| 1 | Nguyễn Văn An | 0901234567 | Điện thoại |
| 2 | trần thị bình | 0912345678 | Điện thoại |
| 3 |   Lê Văn Cường | cuong.le@mail.vn | Email |
| 4 | PHẠM THỊ DUNG  | 0987654321 | Điện thoại |
| 5 | Hoàng  Minh Đức | 0978123456 | Điện thoại |
| 6 | Vũ Thị Em | 0965432187 | Điện thoại |
| 7 | Đỗ Văn Giang | Không có | Không có |
| 8 | Bùi Thị Hạnh | 0934567812 | Điện thoại |

*… và 7 dòng nữa*

Mười hai khách liên lạc được bằng điện thoại, hai khách bằng email, và chỉ khách 7 không có cách liên lạc nào. Để ý thứ tự các `WHEN` trong `CASE` khớp với thứ tự các tham số trong `COALESCE`, nên hai cột luôn nhất quán với nhau.

### Bài 2. Báo cáo sản phẩm hoàn chỉnh

Hoàn thiện báo cáo sản phẩm của bài I30 để đưa lên trang quản trị: với mọi sản phẩm, hiển thị `product_name`, số đánh giá (`so_danh_gia`, là 0 nếu chưa có), số chiếc đã bán (`so_chiec`, là 0 nếu chưa bán), và điểm trung bình (`diem`, làm tròn một chữ số thập phân, hoặc chữ `'Chưa có đánh giá'`). Sắp theo `product_id`.

Gợi ý: hai CTE như bài I30, rồi `COALESCE` cho ba cột cuối. Cột `diem` cần `CAST` sang chuỗi trước khi đặt cạnh một dòng chữ.

**Lời giải**

```sql
WITH danh_gia AS (
    SELECT product_id, COUNT(*) AS so_danh_gia, AVG(rating) AS diem_tb
    FROM reviews
    GROUP BY product_id
),
ban_hang AS (
    SELECT product_id, SUM(quantity) AS so_chiec
    FROM order_items
    GROUP BY product_id
)
SELECT p.product_name,
       COALESCE(dg.so_danh_gia, 0) AS so_danh_gia,
       COALESCE(bh.so_chiec, 0) AS so_chiec,
       COALESCE(CAST(ROUND(dg.diem_tb, 1) AS VARCHAR), 'Chưa có đánh giá') AS diem
FROM products p
LEFT JOIN danh_gia dg ON dg.product_id = p.product_id
LEFT JOIN ban_hang bh ON bh.product_id = p.product_id
ORDER BY p.product_id;
```

**Kết quả:**

| product_name | so_danh_gia | so_chiec | diem |
|---|---|---|---|
| Áo thun nam basic | 2 | 9 | 4.5 |
| Áo sơ mi nữ | 1 | 5 | 4.0 |
| Áo khoác gió | 0 | 4 | Chưa có đánh giá |
| Quần jean nam | 2 | 5 | 3.5 |
| Quần short thể thao | 0 | 4 | Chưa có đánh giá |
| Điện thoại Nova 5 | 3 | 5 | 4.0 |
| Điện thoại Nova 5 Pro | 1 | 3 | 5.0 |
| Tai nghe Bluetooth Q2 | 3 | 6 | 3.7 |

*… và 12 dòng nữa*

Không còn ô `NULL` nào trên báo cáo. Hãy để ý cách xử lý khác nhau cho từng cột: số đánh giá và số chiếc đã bán chưa có thì đúng là 0, nên thay bằng 0; còn điểm trung bình của một sản phẩm chưa có đánh giá **không phải** là 0 sao, nên được thay bằng một dòng chữ.

### Bài 3. Tỷ lệ hủy đơn của từng khách, an toàn với số 0

Với mọi khách hàng, hiển thị `customer_id`, số đơn (`so_don`) và tỷ lệ phần trăm đơn bị hủy (`ty_le_huy`, một chữ số thập phân). Khách chưa có đơn nào phải có `ty_le_huy` là `NULL`. Sắp `ty_le_huy` giảm dần, đưa `NULL` xuống cuối, rồi theo `customer_id`.

Gợi ý: số đơn bị hủy là một `SUM(CASE …)`, như ở bài I32. Với khách chưa mua, mẫu số `COUNT(o.order_id)` bằng 0. Thử chạy câu lệnh **không** có `NULLIF` trước, và quan sát những khách chưa mua.

**Lời giải**

```sql
SELECT c.customer_id,
       COUNT(o.order_id) AS so_don,
       ROUND(100.0 * SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END)
             / NULLIF(COUNT(o.order_id), 0), 1) AS ty_le_huy
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id
ORDER BY ty_le_huy DESC NULLS LAST, c.customer_id;
```

**Kết quả:**

| customer_id | so_don | ty_le_huy |
|---|---|---|
| 5 | 3 | 66.7 |
| 7 | 3 | 33.3 |
| 9 | 3 | 33.3 |
| 1 | 5 | 0.0 |
| 2 | 4 | 0.0 |
| 3 | 4 | 0.0 |

*… và 9 dòng nữa*

Khách 5 có tỷ lệ hủy cao nhất, hai trên ba đơn. Nếu bỏ `NULLIF`, bốn khách chưa mua sẽ có phép chia `0 / 0`: trong môi trường học, kết quả là `nan`, một giá trị còn khó hiểu hơn cả `inf`, và trên PostgreSQL, cả câu lệnh sẽ báo lỗi. Với `NULLIF`, câu trả lời là `NULL`, đúng với ý nghĩa "không có đơn nào để tính tỷ lệ".
