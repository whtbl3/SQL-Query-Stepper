# Quiz tổng hợp

Bạn đã đi gần hết khóa Intermediate: nối bảng, toán tử tập hợp, truy vấn con và CTE, `CASE` và `NULL`, window function, và cuối cùng là quy trình bốn bước để đi từ một câu hỏi đến một câu lệnh. Bài quiz này bắt đầu bằng câu hỏi của bài I45, rồi đến một loạt câu hỏi tổng hợp trải khắp khóa học. Mỗi câu hỏi đều cần đến kiến thức của ít nhất hai chương, giống như những câu hỏi bạn sẽ gặp trong công việc thật.

## Ôn lại quiz của bài trước

### I45 · Kết hợp các kỹ năng: từ câu hỏi đến câu lệnh

#### Câu 1

Câu hỏi "Mỗi tháng của năm 2025, doanh thu theo từng phương thức thanh toán là bao nhiêu?" có độ chi tiết (mỗi dòng của kết quả) là gì, nếu kết quả được trình bày dạng dài, không pivot?

- A. Mỗi đơn hàng một dòng
- B. Mỗi tháng một dòng
- C. Mỗi cặp (tháng, phương thức thanh toán) một dòng
- D. Mỗi phương thức thanh toán một dòng

**Đáp án: C.** Mỗi con số doanh thu ứng với một tháng **và** một phương thức. Nếu trình bày dạng pivot, mỗi tháng sẽ là một dòng, với mỗi phương thức là một cột.

#### Câu 2

Bạn cần tổng tiền theo khách hàng. Vì sao **không** nên nối thêm `order_items` "cho đủ thông tin"?

- A. Vì `order_items` không có cột `customer_id`
- B. Vì mỗi đơn sẽ bị lặp lại theo số dòng hàng, làm `SUM(o.total_amount)` bị thổi phồng
- C. Vì câu lệnh sẽ báo lỗi
- D. Vì `JOIN` chỉ dùng được với hai bảng

**Đáp án: B.** Đây là bẫy nhân dòng của bài I09: chỉ nối những bảng thật sự cần cho câu hỏi.

#### Câu 3

Báo cáo "khách chi nhiều nhất mỗi thành phố" chỉ có 5 dòng, trong khi có 6 thành phố có khách hàng. Bạn nên làm gì?

- A. Thêm `DISTINCT` cho đủ 6 dòng
- B. Tìm xem thành phố nào bị thiếu và vì sao, rồi nêu rõ điều đó trong báo cáo hoặc điều chỉnh câu lệnh nếu định nghĩa chưa đúng ý
- C. Đổi `RANK` thành `ROW_NUMBER`
- D. Bỏ qua, vì câu lệnh không báo lỗi

**Đáp án: B.** Số dòng bất thường là một tín hiệu cần kiểm tra. Ở đây, Cần Thơ không có đơn hợp lệ nào trong năm 2025: kết quả đúng với định nghĩa, nhưng người đọc cần được biết.

#### Câu 4

Cách nào là kiểm tra chéo tốt cho báo cáo doanh thu theo thành phố của năm 2025?

- A. Chạy lại câu lệnh thêm một lần nữa
- B. So sánh tổng doanh thu các thành phố với tổng tiền các đơn không bị hủy của năm 2025, tính bằng một câu lệnh độc lập
- C. Đếm số cột của kết quả
- D. Sắp xếp kết quả theo tên thành phố

**Đáp án: B.** Hai cách tính độc lập cho cùng một con số là cách đơn giản nhất để phát hiện nhân dòng hay dữ liệu bị bỏ sót.

#### Câu 5

Trong ví dụ của bài, vì sao CTE `xep_hang` có thể tính cả hạng lẫn doanh thu thành phố mà không cần `GROUP BY`?

- A. Vì window function tính trên một nhóm dòng mà không gộp các dòng lại
- B. Vì `RANK` tự nhóm dữ liệu
- C. Vì CTE không cho phép `GROUP BY`
- D. Vì dữ liệu đã được sắp xếp

**Đáp án: A.** Mỗi khách vẫn là một dòng, và hai window function với `PARTITION BY city` đặt thêm thông tin của thành phố lên từng dòng đó.

## Câu hỏi tổng hợp

### Câu 1

Bạn cần số đơn **đã giao** của **mọi** khách hàng, kể cả khách có 0 đơn. Câu lệnh nào đúng?

- A. `SELECT c.customer_id, COUNT(*) FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id AND o.status = 'delivered' GROUP BY c.customer_id`
- B. `SELECT c.customer_id, COUNT(o.order_id) FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id WHERE o.status = 'delivered' GROUP BY c.customer_id`
- C. `SELECT c.customer_id, COUNT(o.order_id) FROM customers c LEFT JOIN orders o ON o.customer_id = c.customer_id AND o.status = 'delivered' GROUP BY c.customer_id`
- D. `SELECT c.customer_id, COUNT(o.order_id) FROM customers c JOIN orders o ON o.customer_id = c.customer_id AND o.status = 'delivered' GROUP BY c.customer_id`

**Đáp án: C.** Điều kiện trên bảng phải nằm ở `ON` để giữ mọi khách, và đếm một cột của bảng phải để khách không có đơn nào được tính là 0. A đếm ra 1 cho khách không có đơn; B rơi vào bẫy `WHERE` của bài I05; D làm mất những khách không có đơn đã giao.

```sql
SELECT c.customer_id, COUNT(o.order_id) AS so_don_da_giao
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id AND o.status = 'delivered'
GROUP BY c.customer_id
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | so_don_da_giao |
|---|---|
| 1 | 5 |
| 2 | 4 |
| 3 | 3 |

*… và 12 dòng nữa*

### Câu 2

Bảng `orders` có 38 đơn của 11 khách; bảng `reviews` có 20 đánh giá của 10 khách, và cả 10 khách này đều có đơn hàng. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(*) AS so_dong
FROM (
    SELECT customer_id FROM orders
    UNION
    SELECT customer_id FROM reviews
) t;
```

- A. 58
- B. 21
- C. 11
- D. 10

**Đáp án: C.** `UNION` loại trùng, nên kết quả là số khách khác nhau xuất hiện ở ít nhất một trong hai bảng: 11 khách. Với `UNION ALL`, con số sẽ là 38 + 20 = 58.

**Kết quả:**

| so_dong |
|---|
| 11 |

### Câu 3

Câu lệnh nào **hợp lệ**?

- A. `SELECT full_name FROM employees WHERE salary > AVG(salary) OVER ()`
- B. `SELECT full_name, CASE WHEN salary > AVG(salary) OVER () THEN 'Trên' ELSE 'Dưới' END AS nhom FROM employees`
- C. `SELECT AVG(SUM(salary)) FROM employees GROUP BY department_id`
- D. `SELECT department_id, full_name FROM employees GROUP BY department_id`

**Đáp án: B.** Window function dùng được trong `SELECT`, kể cả bên trong một biểu thức `CASE`. A dùng window function trong `WHERE`; C lồng hai hàm tổng hợp; D có `full_name` không nằm trong `GROUP BY` và cũng không được tổng hợp.

### Câu 4

Khách 4 có 4 đơn với tổng tiền 10570, và 17 chiếc hàng trong 10 dòng hàng. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(DISTINCT o.order_id) AS so_don,
       SUM(oi.quantity) AS so_chiec,
       SUM(o.total_amount) AS tong_tien
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.customer_id = 4;
```

- A. 4, 17, 10570
- B. 10, 17, 44630
- C. 4, 17, 44630
- D. 4, 10, 10570

**Đáp án: C.** `COUNT(DISTINCT …)` đếm đúng số đơn, và `SUM(oi.quantity)` đúng vì số lượng là thông tin của dòng hàng. Nhưng `SUM(o.total_amount)` bị nhân dòng: mỗi đơn được cộng một lần cho mỗi dòng hàng của nó. Cách sửa là tính tổng tiền ở một CTE riêng trên bảng `orders`, như ở bài I30.

**Kết quả:**

| so_don | so_chiec | tong_tien |
|---|---|---|
| 4 | 17 | 44630 |

### Câu 5

Cột `supplier_id` của bảng `products` có một giá trị `NULL`. Hai câu lệnh sau tìm nhà cung cấp chưa có sản phẩm nào; mỗi câu trả về bao nhiêu dòng?

```sql
-- Câu lệnh (1)
SELECT supplier_name FROM suppliers
WHERE supplier_id NOT IN (SELECT supplier_id FROM products);

-- Câu lệnh (2)
SELECT s.supplier_name FROM suppliers s
WHERE NOT EXISTS (SELECT 1 FROM products p WHERE p.supplier_id = s.supplier_id);
```

- A. (1) 1 dòng, (2) 1 dòng
- B. (1) 0 dòng, (2) 1 dòng
- C. (1) 1 dòng, (2) 0 dòng
- D. (1) 0 dòng, (2) 0 dòng

**Đáp án: B.** `NOT IN` gặp một `NULL` trong danh sách thì không bao giờ đúng, nên câu (1) không trả về dòng nào. `NOT EXISTS` không bị ảnh hưởng, và tìm đúng "Linh kiện Bắc Hà".

### Câu 6

Một báo cáo tính tỷ lệ tăng trưởng bằng `COALESCE(100.0 * (a - b) / NULLIF(b, 0), 0)`. Với một sản phẩm có `b = 0` và `a = 2580`, báo cáo hiện tăng trưởng là 0%. Nhận xét nào đúng?

- A. Báo cáo đúng: sản phẩm không tăng trưởng
- B. Báo cáo gây hiểu nhầm: tăng trưởng từ 0 là không xác định, nhưng `COALESCE` đã biến nó thành 0%, trông như "đứng yên"
- C. Câu lệnh sẽ báo lỗi chia cho 0
- D. Kết quả phải là `inf`

**Đáp án: B.** `NULLIF` tránh được lỗi chia cho 0, nhưng `COALESCE` sau đó thay `NULL`, tức "không xác định", bằng một con số có nghĩa hoàn toàn khác. Hãy để `NULL`, hoặc gắn một nhãn riêng như "Sản phẩm mới" bằng `CASE`.

### Câu 7

Thực tập sinh có `department_id` là `NULL` và lương 6000. Trong câu lệnh `SELECT full_name, SUM(salary) OVER (PARTITION BY department_id) FROM employees`, dòng của thực tập sinh có giá trị bao nhiêu ở cột thứ hai?

- A. `NULL`
- B. 6000
- C. 394000
- D. Thực tập sinh không xuất hiện

**Đáp án: B.** `PARTITION BY` coi `NULL` là một nhóm, giống `GROUP BY`. Thực tập sinh là người duy nhất trong nhóm đó. Ngược lại, nếu bạn tính lương theo phòng trong một bảng dẫn xuất rồi `JOIN` theo `department_id`, thực tập sinh sẽ bị mất, vì `NULL` không nối được với giá trị nào.

### Câu 8

Bảng doanh thu theo tháng được nhóm thẳng từ `orders`, và thiếu tháng 8/2024 vì tháng đó không có đơn. Bạn tính tăng trưởng bằng `LAG(doanh_thu) OVER (ORDER BY nam, thang)`. Cách sửa nào đúng nhất?

- A. Thay `LAG` bằng `LEAD`
- B. Bắt đầu từ bảng lịch `months`, `LEFT JOIN` doanh thu vào, và `COALESCE` tháng trống thành 0 trước khi tính `LAG`
- C. Thêm `PARTITION BY nam`
- D. Dùng `RANK` thay cho `LAG`

**Đáp án: B.** `LAG` lấy dòng đứng trước, không hiểu lịch. Khi mọi tháng đều có một dòng, "dòng trước" mới đúng là "tháng trước". C chỉ làm `LAG` bắt đầu lại mỗi năm, không lấp được tháng bị thiếu.
