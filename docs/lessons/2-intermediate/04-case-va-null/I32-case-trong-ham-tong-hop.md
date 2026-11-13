# CASE trong hàm tổng hợp: đếm có điều kiện và pivot

*4 phút đọc*

Bộ phận chăm sóc khách hàng muốn một bảng tổng quan, mỗi khách hàng **một dòng**, với các cột: tổng số đơn, số đơn đã giao, số đơn bị hủy, số đơn đang xử lý. Bạn thử `GROUP BY customer_id, status`, và nhận được một bảng dài, mỗi cặp (khách, trạng thái) một dòng. Đủ số liệu, nhưng muốn biết khách 5 có bao nhiêu đơn bị hủy, người đọc phải dò qua nhiều dòng.

Thứ bộ phận chăm sóc cần là **đếm có điều kiện**: trong cùng một nhóm, đếm riêng những dòng thỏa từng điều kiện, và đặt mỗi con số vào một cột. Bạn đã có đủ hai mảnh ghép cho việc này: `CASE` từ bài trước, và các hàm tổng hợp từ khóa Basic. Bài này cho bạn thấy cách ghép chúng lại.

## Đếm có điều kiện

Ý tưởng rất đơn giản: với mỗi dòng, dùng `CASE` để tạo ra số **1** nếu dòng thỏa điều kiện và số **0** nếu không, rồi cộng các con số đó lại bằng `SUM`. Tổng của những số 1 chính là số dòng thỏa điều kiện.

```sql
SELECT customer_id,
       COUNT(*) AS so_don,
       SUM(CASE WHEN status = 'delivered' THEN 1 ELSE 0 END) AS da_giao,
       SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS da_huy,
       SUM(CASE WHEN status IN ('pending', 'shipping') THEN 1 ELSE 0 END) AS dang_xu_ly
FROM orders
GROUP BY customer_id
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | so_don | da_giao | da_huy | dang_xu_ly |
|---|---|---|---|---|
| 1 | 5 | 5 | 0 | 0 |
| 2 | 4 | 4 | 0 | 0 |
| 3 | 4 | 3 | 0 | 1 |
| 4 | 4 | 3 | 0 | 1 |
| 5 | 3 | 1 | 2 | 0 |
| 6 | 4 | 3 | 0 | 1 |

*… và 5 dòng nữa*

Mỗi khách một dòng, mỗi trạng thái một cột. Với mỗi khách, ba cột cuối cộng lại đúng bằng `so_don`, vì mỗi đơn rơi vào đúng một trong ba nhóm trạng thái. Khách 5 có 3 đơn, trong đó 2 đơn bị hủy, và giờ bạn đọc được điều đó ngay trên một dòng.

Điểm khác biệt quan trọng so với `WHERE`: `WHERE status = 'cancelled'` sẽ **loại bỏ** mọi đơn không bị hủy trước khi nhóm, nên bạn chỉ còn đếm được đơn hủy, và những khách không có đơn hủy nào biến mất khỏi kết quả. Còn `CASE` bên trong `SUM` thì **giữ lại** mọi dòng, chỉ quyết định mỗi dòng đóng góp bao nhiêu vào từng cột.

## ELSE 0 hay để trống?

Có hai cách viết phổ biến cho việc đếm có điều kiện:

- `SUM(CASE WHEN điều_kiện THEN 1 ELSE 0 END)`
- `COUNT(CASE WHEN điều_kiện THEN 1 END)`: không có `ELSE`, nên dòng không thỏa điều kiện nhận `NULL`, và `COUNT` bỏ qua `NULL`.

Cả hai đều cho kết quả đúng. Nhưng hãy cẩn thận với cách viết thứ ba, `SUM` mà **không** có `ELSE 0`:

```sql
SELECT customer_id,
       SUM(CASE WHEN status = 'cancelled' THEN 1 END) AS da_huy_sum,
       COUNT(CASE WHEN status = 'cancelled' THEN 1 END) AS da_huy_count
FROM orders
WHERE customer_id IN (1, 5)
GROUP BY customer_id
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | da_huy_sum | da_huy_count |
|---|---|---|
| 1 | NULL | 0 |
| 5 | 2 | 2 |

Khách 1 không có đơn bị hủy nào, nên mọi giá trị `CASE` của khách này đều là `NULL`. `COUNT` của những giá trị `NULL` là 0, đúng như mong đợi; nhưng `SUM` của chúng lại là `NULL`, như bạn đã học ở bài B36. Vì vậy, khi đếm bằng `SUM`, hãy luôn viết `ELSE 0`.

## Cộng có điều kiện

Thay số 1 bằng một cột số, bạn được **tổng có điều kiện**. Chẳng hạn, doanh thu từ mỗi phương thức thanh toán trong từng năm, chỉ tính đơn không bị hủy:

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       SUM(CASE WHEN payment_method = 'cod'  THEN total_amount ELSE 0 END) AS cod,
       SUM(CASE WHEN payment_method = 'card' THEN total_amount ELSE 0 END) AS card,
       SUM(CASE WHEN payment_method = 'bank' THEN total_amount ELSE 0 END) AS bank,
       SUM(total_amount) AS tong
FROM orders
WHERE status <> 'cancelled'
GROUP BY EXTRACT(YEAR FROM order_date)
ORDER BY nam;
```

**Kết quả:**

| nam | cod | card | bank | tong |
|---|---|---|---|---|
| 2024 | 13300 | 24480 | 4170 | 41950 |
| 2025 | 4000 | 27820 | 4820 | 36640 |

Một bảng hai dòng, dễ đọc hơn nhiều so với sáu dòng của `GROUP BY nam, payment_method`. Ba cột đầu cộng lại bằng cột `tong`. Bảng này cho thấy ngay một xu hướng: doanh thu thanh toán khi nhận hàng (`cod`) giảm mạnh trong năm 2025, trong khi thanh toán bằng thẻ tăng lên.

Kỹ thuật biến các **giá trị** của một cột (ở đây là `cod`, `card`, `bank`) thành các **cột** riêng như vậy được gọi là **pivot**, hay "xoay bảng". Đây là dạng bảng mà người làm báo cáo, và những người đọc báo cáo, rất ưa chuộng.

## Tính tỷ lệ

Đếm có điều kiện chia cho tổng số dòng cho ra một **tỷ lệ**. Phương thức thanh toán nào có tỷ lệ hủy đơn cao nhất?

```sql
SELECT payment_method,
       COUNT(*) AS so_don,
       SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS so_huy,
       ROUND(100.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*), 1) AS ty_le_huy
FROM orders
GROUP BY payment_method
ORDER BY ty_le_huy DESC;
```

**Kết quả:**

| payment_method | so_don | so_huy | ty_le_huy |
|---|---|---|---|
| cod | 13 | 2 | 15.4 |
| card | 17 | 2 | 11.8 |
| bank | 8 | 0 | 0.0 |

Đơn thanh toán khi nhận hàng có tỷ lệ hủy cao nhất, hơn 15%. Điều này khá dễ hiểu: khách chưa trả tiền trước thì dễ đổi ý hơn. Nhớ nhân với `100.0` để phép chia cho ra số thập phân.

## Câu lệnh được xử lý như thế nào?

Hãy đi qua câu lệnh đếm đơn theo trạng thái của từng khách, ở phần đầu bài.

**Bước 1 – FROM orders.** Hệ thống lấy 38 đơn hàng.

**Bước 2 – Tính các biểu thức CASE cho từng dòng.** Mỗi đơn nhận một số 1 ở đúng cột ứng với trạng thái của nó, và số 0 ở các cột còn lại. Bảng dưới chỉ hiện ba đơn của khách 5.

**Kết quả:**

| order_id | customer_id | status | la_da_giao | la_da_huy | la_dang_xu_ly |
|---|---|---|---|---|---|
| 6 | 5 | cancelled | 0 | 1 | 0 |
| 18 | 5 | delivered | 1 | 0 | 0 |
| 30 | 5 | cancelled | 0 | 1 | 0 |

**Bước 3 – GROUP BY customer_id.** Các đơn của cùng một khách tạo thành một nhóm.

**Bước 4 – SUM.** Cộng các số 1 và 0 trong từng cột của mỗi nhóm. Với khách 5: một đơn đã giao, hai đơn bị hủy, không đơn nào đang xử lý.

**Kết quả:**

| customer_id | so_don | da_giao | da_huy | dang_xu_ly |
|---|---|---|---|---|
| 5 | 3 | 1 | 2 | 0 |

> **Trên các hệ khác.** Chuẩn SQL có một cách viết gọn cho đếm có điều kiện: `COUNT(*) FILTER (WHERE status = 'cancelled')`. Cách này chạy được trên PostgreSQL, SQLite và môi trường học, nhưng **không** chạy được trên MySQL hay SQL Server. Một số hệ còn có câu lệnh `PIVOT` riêng để xoay bảng, nhưng cú pháp mỗi nơi một khác. `SUM(CASE …)` chạy được ở mọi nơi, nên khóa học dùng cách này.

## Kết luận

Đặt `CASE` vào trong hàm tổng hợp cho phép bạn tính nhiều con số có điều kiện trong cùng một nhóm:

- `SUM(CASE WHEN điều_kiện THEN 1 ELSE 0 END)` hoặc `COUNT(CASE WHEN điều_kiện THEN 1 END)` đếm số dòng thỏa điều kiện;
- `SUM(CASE … THEN 1 END)` không có `ELSE 0` cho ra `NULL` khi không dòng nào thỏa, nên khi đếm bằng `SUM`, hãy luôn viết `ELSE 0`;
- thay số 1 bằng một cột số để có tổng có điều kiện;
- khác với `WHERE`, `CASE` trong hàm tổng hợp giữ lại mọi dòng, nên các con số khác nhau có thể nằm cạnh nhau trên một dòng;
- biến các giá trị của một cột thành các cột riêng gọi là pivot;
- chia số đếm có điều kiện cho tổng số dòng để có tỷ lệ, và nhớ nhân với `100.0`.

## Quiz

### Câu 1

Biểu thức `SUM(CASE WHEN status = 'delivered' THEN 1 ELSE 0 END)` tính gì trong mỗi nhóm?

- A. Tổng tiền các đơn đã giao
- B. Số đơn đã giao
- C. Tỷ lệ đơn đã giao
- D. Số đơn chưa giao

**Đáp án: B.** Mỗi đơn đã giao đóng góp 1, các đơn khác đóng góp 0, nên tổng là số đơn đã giao.

### Câu 2

Khách 1 không có đơn bị hủy nào. Trong nhóm của khách 1, `SUM(CASE WHEN status = 'cancelled' THEN 1 END)` có giá trị bao nhiêu?

- A. 0
- B. 1
- C. `NULL`
- D. 5

**Đáp án: C.** Thiếu `ELSE 0`, mọi giá trị `CASE` của khách 1 đều là `NULL`, và `SUM` của toàn `NULL` là `NULL`. `COUNT(CASE … END)` thì cho ra 0.

### Câu 3

Câu lệnh nào cho ra **mỗi khách một dòng**, với cột `da_huy` là số đơn bị hủy của khách đó, kể cả khi số đó bằng 0?

- A. `SELECT customer_id, COUNT(*) AS da_huy FROM orders WHERE status = 'cancelled' GROUP BY customer_id`
- B. `SELECT customer_id, SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS da_huy FROM orders GROUP BY customer_id`
- C. `SELECT customer_id, status, COUNT(*) AS da_huy FROM orders GROUP BY customer_id, status`
- D. `SELECT customer_id, CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END AS da_huy FROM orders`

**Đáp án: B.** A làm mất những khách không có đơn hủy; C cho nhiều dòng mỗi khách; D không nhóm, nên mỗi đơn một dòng.

### Câu 4

Biểu thức nào tính đúng **tỷ lệ phần trăm** đơn bị hủy trong mỗi nhóm, trên mọi hệ quản trị?

- A. `100 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*)`
- B. `100.0 * SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) / COUNT(*)`
- C. `SUM(CASE WHEN status = 'cancelled' THEN 100 END)`
- D. `COUNT(status = 'cancelled') / COUNT(*)`

**Đáp án: B.** A có thể bị cắt phần lẻ trên những hệ chia số nguyên thành số nguyên; C không chia cho tổng số đơn; D đếm mọi dòng có `status` khác `NULL`, không phải số đơn bị hủy.

### Câu 5

"Pivot" có nghĩa là gì?

- A. Sắp xếp kết quả theo nhiều cột
- B. Biến các giá trị khác nhau của một cột thành các cột riêng trong kết quả
- C. Nối hai bảng theo khóa
- D. Loại bỏ các dòng trùng lặp

**Đáp án: B.** Chẳng hạn, mỗi phương thức thanh toán trở thành một cột doanh thu, thay vì là một dòng riêng.

## Thực hành

### Bài 1. Hồ sơ đơn hàng của mọi khách

Với **mọi** khách hàng, kể cả người chưa mua, hiển thị `customer_id`, `full_name`, tổng số đơn (`so_don`), số đơn đã giao (`da_giao`) và số đơn bị hủy (`da_huy`). Khách chưa mua phải có cả ba cột bằng 0. Sắp theo `customer_id`.

Gợi ý: `customers LEFT JOIN orders`. Với khách chưa mua, `o.status` là `NULL`, vậy `CASE WHEN o.status = 'delivered' THEN 1 ELSE 0 END` cho ra bao nhiêu? Và nên đếm tổng số đơn bằng gì?

**Lời giải**

```sql
SELECT c.customer_id, c.full_name,
       COUNT(o.order_id) AS so_don,
       SUM(CASE WHEN o.status = 'delivered' THEN 1 ELSE 0 END) AS da_giao,
       SUM(CASE WHEN o.status = 'cancelled' THEN 1 ELSE 0 END) AS da_huy
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.customer_id, c.full_name
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name | so_don | da_giao | da_huy |
|---|---|---|---|---|
| 1 | Nguyễn Văn An | 5 | 5 | 0 |
| 2 | trần thị bình | 4 | 4 | 0 |
| 3 |   Lê Văn Cường | 4 | 3 | 0 |
| 4 | PHẠM THỊ DUNG  | 4 | 3 | 0 |
| 5 | Hoàng  Minh Đức | 3 | 1 | 2 |
| 6 | Vũ Thị Em | 4 | 3 | 0 |

*… và 9 dòng nữa*

Đủ 15 khách. Với khách chưa mua, dòng ghép duy nhất có `o.status` là `NULL`, điều kiện trong `CASE` là "không biết", nên `CASE` đi tới `ELSE 0`; nhờ vậy `da_giao` và `da_huy` đều bằng 0. Còn `so_don` phải đếm `o.order_id`, như bạn đã học ở bài I03; `COUNT(*)` sẽ cho ra 1.

### Bài 2. Đơn hàng theo trạng thái và năm

Lập bảng pivot số đơn theo trạng thái, mỗi năm một dòng: `nam`, `delivered`, `shipping`, `pending`, `cancelled` và `tong`. Sắp theo năm.

Gợi ý: nhóm theo năm của `order_date`; mỗi trạng thái là một cột `SUM(CASE …)`.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       SUM(CASE WHEN status = 'delivered' THEN 1 ELSE 0 END) AS delivered,
       SUM(CASE WHEN status = 'shipping'  THEN 1 ELSE 0 END) AS shipping,
       SUM(CASE WHEN status = 'pending'   THEN 1 ELSE 0 END) AS pending,
       SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelled,
       COUNT(*) AS tong
FROM orders
GROUP BY EXTRACT(YEAR FROM order_date)
ORDER BY nam;
```

**Kết quả:**

| nam | delivered | shipping | pending | cancelled | tong |
|---|---|---|---|---|---|
| 2024 | 16 | 0 | 0 | 2 | 18 |
| 2025 | 13 | 2 | 3 | 2 | 20 |

Mọi đơn năm 2024 đều đã xử lý xong (đã giao hoặc đã hủy), còn năm 2025 có 5 đơn đang chờ hoặc đang giao, tất cả đều đặt vào cuối năm. Hãy kiểm tra: trên mỗi dòng, bốn cột trạng thái cộng lại bằng cột `tong`.

### Bài 3. Doanh thu nhóm hàng qua hai năm

Lập bảng doanh thu (đơn đã giao, tính từ dòng hàng) của mỗi nhóm hàng cha, với hai cột cho hai năm: `nhom`, `nam_2024`, `nam_2025`. Sắp theo `nhom`.

Gợi ý: đường đi `order_items → orders` (trạng thái và ngày) và `order_items → products → categories (con) → categories (cha)`. Mỗi cột năm là một `SUM(CASE WHEN … THEN oi.quantity * oi.unit_price ELSE 0 END)`.

**Lời giải**

```sql
SELECT cha.category_name AS nhom,
       SUM(CASE WHEN o.order_date < DATE '2025-01-01'
                THEN oi.quantity * oi.unit_price ELSE 0 END) AS nam_2024,
       SUM(CASE WHEN o.order_date >= DATE '2025-01-01'
                THEN oi.quantity * oi.unit_price ELSE 0 END) AS nam_2025
FROM order_items oi
JOIN orders o       ON o.order_id = oi.order_id
JOIN products p     ON p.product_id = oi.product_id
JOIN categories con ON con.category_id = p.category_id
JOIN categories cha ON cha.category_id = con.parent_id
WHERE o.status = 'delivered'
GROUP BY cha.category_name
ORDER BY nhom;
```

**Kết quả:**

| nhom | nam_2024 | nam_2025 |
|---|---|---|
| Gia dụng | 7390 | 6600 |
| Thời trang | 3600 | 2000 |
| Điện tử | 30960 | 19870 |

Cả ba nhóm đều có doanh thu đã giao năm 2025 thấp hơn năm 2024; giảm nhiều nhất về số tiền là nhóm Điện tử, hơn 11 triệu đồng. Một phần lý do là nhiều đơn cuối năm 2025 vẫn đang chờ hoặc đang giao, nên chưa được tính. Đặt hai năm cạnh nhau trên cùng một dòng là cách đơn giản nhất để người đọc so sánh, và cũng là chuẩn bị cho bài thực hành I37, nơi bạn sẽ xoay doanh thu theo quý.
