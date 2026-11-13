# Câu SELECT hoàn chỉnh

*3 phút đọc*

Yêu cầu ngoài đời thường gom nhiều ý trong một câu: *"Cho tôi 3 khách hàng mang lại nhiều doanh thu nhất trong năm 2025, chỉ tính các đơn đã giao, và chỉ xét những khách đã đặt từ 2 đơn trở lên."* Nếu cố viết cả câu lệnh trong một lần, bạn rất dễ rối. Nhưng nếu đi theo từng bước, gần như không thể sai.

Bài này ghép mọi mảnh ghép của khóa Basic thành một câu `SELECT` hoàn chỉnh, và giới thiệu một quy trình 7 bước giúp bạn chuyển bất kỳ yêu cầu nào thành câu lệnh.

## Khung đầy đủ của câu SELECT

```sql
SELECT    cột_nhóm, HÀM_TỔNG_HỢP(...) AS ten
FROM      bảng
WHERE     điều_kiện_trên_dòng
GROUP BY  cột_nhóm
HAVING    điều_kiện_trên_nhóm
ORDER BY  ...
LIMIT     n;
```

Thứ tự **viết** các mệnh đề là cố định như trên. Viết sai thứ tự, chẳng hạn đặt `ORDER BY` trước `HAVING`, sẽ gây lỗi cú pháp. Không phải câu lệnh nào cũng cần đủ mọi mệnh đề, nhưng những mệnh đề có mặt luôn phải theo đúng thứ tự này.

## Quy trình 7 bước

Đọc yêu cầu, rồi lần lượt trả lời 7 câu hỏi:

1. **Dữ liệu nằm ở bảng nào?** Đó là `FROM`.
2. **Những dòng nào được tính?** Đó là `WHERE`.
3. **Kết quả "theo từng" cái gì?** Đó là `GROUP BY`.
4. **Những nhóm nào được giữ lại?** Đó là `HAVING`.
5. **Cần hiển thị những cột nào?** Đó là `SELECT`.
6. **Sắp xếp thế nào?** Đó là `ORDER BY`.
7. **Lấy bao nhiêu dòng?** Đó là `LIMIT`.

Hãy để ý rằng thứ tự của các câu hỏi gần với thứ tự **xử lý** của câu lệnh, không phải thứ tự viết. Nghĩ theo thứ tự xử lý giúp bạn hiểu dữ liệu biến đổi qua từng bước.

## Áp dụng vào yêu cầu ở đầu bài

1. Dữ liệu đơn hàng nằm ở bảng `orders`: `FROM orders`.
2. Chỉ tính các đơn đã giao trong năm 2025: `WHERE status = 'delivered' AND order_date >= DATE '2025-01-01'`.
3. Kết quả theo từng khách hàng: `GROUP BY customer_id`.
4. Chỉ xét những khách có từ 2 đơn: `HAVING COUNT(*) >= 2`.
5. Hiển thị mã khách, số đơn, doanh thu: `SELECT customer_id, COUNT(*) AS so_don, SUM(total_amount) AS doanh_thu`.
6. Doanh thu cao nhất trước: `ORDER BY doanh_thu DESC`.
7. Lấy 3 khách: `LIMIT 3`.

Ghép lại theo đúng thứ tự viết:

```sql
SELECT customer_id, COUNT(*) AS so_don, SUM(total_amount) AS doanh_thu
FROM orders
WHERE status = 'delivered'
  AND order_date >= DATE '2025-01-01'
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY doanh_thu DESC
LIMIT 3;
```

**Kết quả:**

| customer_id | so_don | doanh_thu |
|---|---|---|
| 9 | 2 | 10580 |
| 14 | 2 | 4070 |
| 1 | 2 | 3830 |

## Câu lệnh được xử lý như thế nào?

**Bước 1 – FROM orders.** Hệ thống lấy 38 đơn hàng.

**Bước 2 – WHERE.** Còn lại 13 đơn đã giao trong năm 2025:

**Kết quả:**

| order_id | customer_id | total_amount |
|---|---|---|
| 23 | 1 | 1890 |
| 32 | 1 | 1940 |
| 19 | 2 | 720 |
| 29 | 2 | 590 |
| 21 | 3 | 640 |
| 25 | 4 | 770 |
| 27 | 6 | 5990 |
| 28 | 8 | 470 |
| 20 | 9 | 1470 |
| 31 | 9 | 9110 |
| 24 | 10 | 810 |
| 26 | 14 | 1190 |
| 33 | 14 | 2880 |

**Bước 3 – GROUP BY customer_id.** 13 đơn được chia thành 9 nhóm khách hàng:

**Kết quả:**

| nhom | so_don | doanh_thu |
|---|---|---|
| 1 | 2 | 3830 |
| 2 | 2 | 1310 |
| 3 | 1 | 640 |
| 4 | 1 | 770 |
| 6 | 1 | 5990 |
| 8 | 1 | 470 |
| 9 | 2 | 10580 |
| 10 | 1 | 810 |
| 14 | 2 | 4070 |

**Bước 4 – HAVING COUNT(\*) >= 2.** Chỉ 4 nhóm có từ 2 đơn trở lên: khách 1, 2, 9 và 14.

**Kết quả:**

| nhom | so_don | doanh_thu |
|---|---|---|
| 1 | 2 | 3830 |
| 2 | 2 | 1310 |
| 9 | 2 | 10580 |
| 14 | 2 | 4070 |

**Bước 5 và 6 – SELECT, ORDER BY doanh_thu DESC.** Bốn nhóm được sắp theo doanh thu giảm dần.

**Bước 7 – LIMIT 3.** Ba dòng đầu được giữ lại: khách 9, 14 và 1.

**Kết quả:**

| customer_id | so_don | doanh_thu |
|---|---|---|
| 9 | 2 | 10580 |
| 14 | 2 | 4070 |
| 1 | 2 | 3830 |

## Mẹo kiểm tra từng phần

Khi kết quả "trông lạ", đừng sửa mò. Hãy chạy lại từng phần của câu lệnh, đúng như các bước ở trên: trước hết chỉ `FROM` và `WHERE` với `SELECT *`, để xem những dòng nào được tính; rồi thêm `GROUP BY` và các hàm tổng hợp; cuối cùng mới thêm `HAVING`, `ORDER BY`, `LIMIT`. Lỗi gần như luôn lộ ra ở một bước cụ thể.

## Những lỗi hay gặp

**Viết sai thứ tự mệnh đề.** `ORDER BY` trước `HAVING`, hay `LIMIT` trước `ORDER BY`, đều gây lỗi cú pháp.

**Sắp xếp theo cột không có trong nhóm.** Sau `GROUP BY customer_id`, sắp theo `order_date` sẽ báo lỗi, vì mỗi nhóm có nhiều ngày đặt khác nhau. Chỉ sắp theo cột nhóm, hàm tổng hợp, hoặc alias của chúng:

```sql
SELECT customer_id, SUM(total_amount) AS doanh_thu
FROM orders
GROUP BY customer_id
ORDER BY order_date;
```

**Lỗi**

```text
Binder Error: column "order_date" must appear in the GROUP BY clause or must be part of an aggregate function.
Either add it to the GROUP BY list, or use ANY_VALUE("order_date") if the exact value of "order_date" is not important.
```

**Thêm DISTINCT vào câu đã có GROUP BY.** `SELECT DISTINCT customer_id, ... GROUP BY customer_id` là thừa: mỗi nhóm vốn đã là một dòng duy nhất.

## Kết luận

Bạn đã có trong tay một câu `SELECT` đầy đủ, và một cách tư duy để viết nó:

- thứ tự viết: `SELECT` → `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `ORDER BY` → `LIMIT`;
- quy trình 7 bước: bảng nào, dòng nào, theo từng cái gì, nhóm nào, cột nào, sắp thế nào, lấy bao nhiêu;
- khi kết quả lạ, chạy lại từng phần của câu lệnh theo thứ tự xử lý;
- sau `GROUP BY`, chỉ sắp xếp theo cột nhóm và hàm tổng hợp.

## Quiz

### Câu 1

Thứ tự **viết** nào đúng?

- A. `SELECT … FROM … GROUP BY … WHERE … HAVING … ORDER BY … LIMIT …`
- B. `SELECT … FROM … WHERE … GROUP BY … HAVING … ORDER BY … LIMIT …`
- C. `SELECT … FROM … WHERE … HAVING … GROUP BY … LIMIT … ORDER BY …`
- D. `FROM … WHERE … GROUP BY … HAVING … SELECT … ORDER BY … LIMIT …`

**Đáp án: B.** D gần với thứ tự **xử lý**, không phải thứ tự viết.

### Câu 2

Yêu cầu: "Mỗi phương thức thanh toán có bao nhiêu đơn **đã giao** trong năm 2024? Chỉ hiển thị phương thức có trên 3 đơn." Điều kiện "trên 3 đơn" đặt ở đâu?

- A. `WHERE COUNT(*) > 3`
- B. `HAVING COUNT(*) > 3`
- C. `GROUP BY COUNT(*) > 3`
- D. `LIMIT 3`

**Đáp án: B.** Đây là điều kiện trên kết quả đếm của từng nhóm.

### Câu 3

Trong năm 2025, có 4 khách đặt từ 2 đơn đã giao trở lên, với doanh thu lần lượt là 10580 (khách 9), 4070 (khách 14), 3830 (khách 1) và 1310 (khách 2). Dòng **cuối cùng** của kết quả là khách nào?

```sql
SELECT customer_id, SUM(total_amount) AS doanh_thu
FROM orders
WHERE status = 'delivered' AND order_date >= DATE '2025-01-01'
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY doanh_thu DESC
LIMIT 2;
```

- A. Khách 9
- B. Khách 14
- C. Khách 1
- D. Khách 2

**Đáp án: B.** Sắp giảm dần rồi lấy 2 dòng đầu: khách 9, rồi khách 14.

**Kết quả:**

| customer_id | doanh_thu |
|---|---|
| 9 | 10580 |
| 14 | 4070 |

### Câu 4

Câu lệnh nào **báo lỗi**?

- A. `SELECT customer_id, SUM(total_amount) AS dt FROM orders GROUP BY customer_id ORDER BY dt DESC;`
- B. `SELECT customer_id, SUM(total_amount) AS dt FROM orders GROUP BY customer_id ORDER BY SUM(total_amount) DESC;`
- C. `SELECT customer_id, SUM(total_amount) AS dt FROM orders GROUP BY customer_id ORDER BY order_date;`
- D. `SELECT customer_id, SUM(total_amount) AS dt FROM orders GROUP BY customer_id ORDER BY customer_id;`

**Đáp án: C.** `order_date` không phải cột nhóm, cũng không nằm trong hàm tổng hợp.

### Câu 5

Trong quy trình 7 bước, câu hỏi "Kết quả theo từng cái gì?" tương ứng với mệnh đề nào?

- A. `WHERE`
- B. `GROUP BY`
- C. `ORDER BY`
- D. `SELECT`

**Đáp án: B.** Cụm từ "theo từng…" trong yêu cầu chính là dấu hiệu của `GROUP BY`.

## Thực hành

### Bài 1. Phương thức thanh toán phổ biến năm 2024

Với các đơn **đã giao** đặt trong năm 2024, hiển thị 2 phương thức thanh toán có **nhiều đơn nhất**: `payment_method`, `so_don`, `doanh_thu`.

Gợi ý: đi theo quy trình 7 bước; bài này không cần `HAVING`, và nên thêm khóa phụ khi sắp xếp.

**Lời giải**

```sql
SELECT payment_method, COUNT(*) AS so_don, SUM(total_amount) AS doanh_thu
FROM orders
WHERE status = 'delivered'
  AND order_date BETWEEN DATE '2024-01-01' AND DATE '2024-12-31'
GROUP BY payment_method
ORDER BY so_don DESC, payment_method
LIMIT 2;
```

**Kết quả:**

| payment_method | so_don | doanh_thu |
|---|---|---|
| card | 6 | 24480 |
| cod | 6 | 13300 |

Đề bài hỏi "nhiều đơn nhất", nên sắp theo số đơn chứ không phải theo doanh thu.

### Bài 2. Danh mục có giá trung bình cao

Chỉ xét những sản phẩm **còn hàng**. Liệt kê các danh mục có giá trung bình trên 500: `category_id`, `so_sp`, `gia_tb` (làm tròn 1 chữ số), sắp `gia_tb` giảm dần.

Gợi ý: "còn hàng" là điều kiện trên dòng; "giá trung bình trên 500" là điều kiện trên nhóm.

**Lời giải**

```sql
SELECT category_id, COUNT(*) AS so_sp, ROUND(AVG(price), 1) AS gia_tb
FROM products
WHERE stock > 0
GROUP BY category_id
HAVING AVG(price) > 500
ORDER BY gia_tb DESC;
```

**Kết quả:**

| category_id | so_sp | gia_tb |
|---|---|---|
| 6 | 2 | 7490.0 |
| 8 | 4 | 937.5 |
| 7 | 7 | 711.4 |

Ba danh mục thỏa điều kiện: 6, 8 và 7. Viết `HAVING stock > 0` sẽ báo lỗi, vì `stock` không phải cột nhóm. Còn nếu quên `WHERE stock > 0`, giá trung bình của danh mục 8 sẽ tính cả "Chảo chống dính" đã hết hàng.

### Bài 3. Khách hàng trung thành

Liệt kê những khách có **ít nhất 3 đơn không bị hủy** trong cả hai năm, kèm tổng tiền các đơn đó: `customer_id`, `so_don`, `tong_tien`. Sắp `so_don` giảm dần, rồi `tong_tien` giảm dần.

Gợi ý: loại đơn hủy ở `WHERE`, rồi lọc nhóm bằng `HAVING COUNT(*) >= 3`.

**Lời giải**

```sql
SELECT customer_id, COUNT(*) AS so_don, SUM(total_amount) AS tong_tien
FROM orders
WHERE status <> 'cancelled'
GROUP BY customer_id
HAVING COUNT(*) >= 3
ORDER BY so_don DESC, tong_tien DESC;
```

**Kết quả:**

| customer_id | so_don | tong_tien |
|---|---|---|
| 1 | 5 | 5890 |
| 6 | 4 | 14310 |
| 4 | 4 | 10570 |
| 2 | 4 | 7870 |
| 3 | 4 | 4220 |
| 8 | 3 | 10290 |
| 10 | 3 | 8910 |

Có 7 khách hàng trung thành. Nếu quên loại đơn hủy, kết quả sẽ có 10 khách, thêm các khách 5, 7 và 9: họ đủ 3 đơn chỉ khi tính cả những đơn đã bị hủy.
