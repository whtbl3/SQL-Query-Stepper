# Nhóm theo nhiều cột và biểu thức

*3 phút đọc*

"Số đơn hàng theo **trạng thái và phương thức thanh toán**." "Doanh thu theo **năm**." "Số đơn theo **từng tháng**." Ở bài trước, bạn đã nhóm theo một cột có sẵn trong bảng. Nhưng nhiều câu hỏi cần nhóm theo **tổ hợp** của nhiều cột, hoặc theo những giá trị không có sẵn, như năm hay tháng, mà phải tính ra từ một cột ngày.

Bài này mở rộng `GROUP BY` cho cả hai trường hợp đó.

## Nhóm theo nhiều cột

Khi `GROUP BY` có nhiều cột, mỗi **tổ hợp** giá trị khác nhau tạo thành một nhóm:

```sql
SELECT status, payment_method, COUNT(*) AS so_don
FROM orders
GROUP BY status, payment_method
ORDER BY status, payment_method;
```

**Kết quả:**

| status | payment_method | so_don |
|---|---|---|
| cancelled | card | 2 |
| cancelled | cod | 2 |
| delivered | bank | 7 |
| delivered | card | 13 |
| delivered | cod | 9 |
| pending | bank | 1 |
| pending | card | 1 |
| pending | cod | 1 |
| shipping | card | 1 |
| shipping | cod | 1 |

Có 4 trạng thái và 3 phương thức thanh toán, nhưng chỉ 10 tổ hợp thực sự xuất hiện trong dữ liệu. Kết quả trông giống `SELECT DISTINCT status, payment_method` ở bài B20, nhưng có thêm số đếm của từng tổ hợp.

## Nhóm theo biểu thức

Số đơn và tổng tiền theo **năm** đặt hàng:

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       COUNT(*) AS so_don,
       SUM(total_amount) AS tong_tien
FROM orders
GROUP BY EXTRACT(YEAR FROM order_date)
ORDER BY nam;
```

**Kết quả:**

| nam | so_don | tong_tien |
|---|---|---|
| 2024 | 18 | 43690 |
| 2025 | 20 | 46620 |

Biểu thức trong `SELECT` phải **giống hệt** biểu thức trong `GROUP BY`. Muốn nhóm theo **năm và tháng**, hãy nhóm theo cả hai biểu thức:

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       EXTRACT(MONTH FROM order_date) AS thang,
       COUNT(*) AS so_don
FROM orders
GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date)
ORDER BY nam, thang;
```

**Kết quả:**

| nam | thang | so_don |
|---|---|---|
| 2024 | 1 | 2 |
| 2024 | 2 | 2 |
| 2024 | 3 | 2 |
| 2024 | 4 | 1 |
| 2024 | 5 | 2 |
| 2024 | 6 | 1 |

*… và 16 dòng nữa*

Kết quả có 22 dòng cho hai năm, tức 24 tháng: tháng 8/2024 và tháng 3/2025 không có đơn nào nên không tạo nhóm.

## Có nên viết GROUP BY nam?

Một số hệ quản trị cho phép nhóm theo alias, ví dụ `GROUP BY nam`, trong đó có PostgreSQL, MySQL và môi trường học. Nhưng SQL Server và các phiên bản Oracle cũ thì không. Để câu lệnh chạy được ở mọi nơi, hãy **viết lại biểu thức** trong `GROUP BY` như các ví dụ trên. Alias chỉ nên dùng ở `ORDER BY`.

## Câu lệnh được xử lý như thế nào?

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam, status, COUNT(*) AS so_don
FROM orders
GROUP BY EXTRACT(YEAR FROM order_date), status
ORDER BY nam, status;
```

**Bước 1 – FROM orders.** Hệ thống lấy 38 đơn hàng.

**Bước 2 – GROUP BY EXTRACT(YEAR FROM order_date), status.** Với từng dòng, hệ thống tính **khóa nhóm** gồm năm và trạng thái. Những dòng có cùng khóa thuộc về cùng một nhóm. Bảng dưới hiện khóa nhóm của 8 đơn đầu tiên:

**Kết quả:**

| order_id | order_date | khoa_nam | khoa_trang_thai |
|---|---|---|---|
| 1 | 2024-01-05 | 2024 | delivered |
| 2 | 2024-01-18 | 2024 | delivered |
| 3 | 2024-02-02 | 2024 | delivered |
| 4 | 2024-02-14 | 2024 | delivered |
| 5 | 2024-03-03 | 2024 | delivered |
| 6 | 2024-03-21 | 2024 | cancelled |
| 7 | 2024-04-09 | 2024 | delivered |
| 8 | 2024-05-15 | 2024 | delivered |

**Bước 3 – SELECT.** Mỗi tổ hợp (năm, trạng thái) thu về một dòng với số đơn của nó.

**Bước 4 – ORDER BY nam, status.** Kết quả được sắp theo năm, rồi theo trạng thái. Năm 2024 chỉ có đơn đã giao và đã hủy; năm 2025 có đủ 4 trạng thái.

**Kết quả:**

| nam | status | so_don |
|---|---|---|
| 2024 | cancelled | 2 |
| 2024 | delivered | 16 |
| 2025 | cancelled | 2 |
| 2025 | delivered | 13 |
| 2025 | pending | 3 |
| 2025 | shipping | 2 |

## Những lỗi hay gặp

**Nhóm quá chi tiết.** Thêm `order_id` vào `GROUP BY` khiến mỗi nhóm chỉ còn một đơn, `COUNT(*)` luôn bằng 1, và việc tổng hợp mất hết ý nghĩa.

**Nhóm theo ngày thay vì theo tháng.** `GROUP BY order_date` tạo một nhóm cho mỗi **ngày**. Muốn theo tháng, hãy nhóm theo năm và tháng.

**Chỉ nhóm theo tháng mà quên năm.** `GROUP BY EXTRACT(MONTH FROM order_date)` gộp tháng 1/2024 với tháng 1/2025 thành một nhóm.

**Biểu thức trong SELECT khác biểu thức trong GROUP BY.** Câu lệnh dưới đây báo lỗi, vì tháng không phải giá trị chung của một nhóm năm:

```sql
SELECT EXTRACT(MONTH FROM order_date) AS thang, COUNT(*) AS so_don
FROM orders
GROUP BY EXTRACT(YEAR FROM order_date);
```

**Lỗi**

```text
Binder Error: column "order_date" must appear in the GROUP BY clause or must be part of an aggregate function.
Either add it to the GROUP BY list, or use ANY_VALUE("order_date") if the exact value of "order_date" is not important.
```

> **Trên các hệ khác.** Nhóm theo alias (`GROUP BY nam`) chạy được trên MySQL, PostgreSQL và môi trường học, nhưng không chạy trên SQL Server và Oracle cũ. Nhóm theo vị trí cột (`GROUP BY 1, 2`) chạy được trên MySQL, PostgreSQL và môi trường học, nhưng không chạy trên SQL Server, và cũng khó đọc; khóa học không dùng cách này.

## Kết luận

Nhóm theo nhiều cột và theo biểu thức giúp bạn trả lời gần như mọi câu hỏi dạng "theo từng…":

- nhiều cột trong `GROUP BY` tạo một nhóm cho mỗi tổ hợp giá trị có trong dữ liệu;
- có thể nhóm theo biểu thức, như năm, tháng tính từ một cột ngày;
- biểu thức trong `SELECT` phải giống hệt biểu thức trong `GROUP BY`;
- để chạy được ở mọi nơi, viết lại biểu thức trong `GROUP BY` thay vì dùng alias;
- nhóm theo tháng thì phải nhóm cả theo năm.

## Quiz

### Câu 1

Đơn hàng trải trên hai năm 2024 và 2025. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam, COUNT(*) AS so_don
FROM orders
GROUP BY EXTRACT(YEAR FROM order_date);
```

- A. 1
- B. 2
- C. 24
- D. 38

**Đáp án: B.** Mỗi năm là một nhóm.

**Kết quả:**

| nam | so_don |
|---|---|
| 2024 | 18 |
| 2025 | 20 |

### Câu 2

Đơn hàng có mặt ở 22 trong 24 tháng của hai năm. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT EXTRACT(MONTH FROM order_date) AS thang, COUNT(*) AS so_don
FROM orders
GROUP BY EXTRACT(MONTH FROM order_date);
```

- A. 12
- B. 22
- C. 24
- D. 38

**Đáp án: A.** Câu lệnh chỉ nhóm theo tháng (1 đến 12), nên tháng 1/2024 và tháng 1/2025 bị gộp chung. Muốn có 22 nhóm theo từng tháng thực tế, phải nhóm theo cả năm và tháng.

**Kết quả:**

| thang | so_don |
|---|---|
| 1 | 4 |
| 2 | 3 |
| 3 | 2 |
| 4 | 3 |
| 5 | 4 |
| 6 | 2 |
| 7 | 3 |
| 8 | 1 |
| 9 | 4 |
| 10 | 2 |
| 11 | 5 |
| 12 | 5 |

### Câu 3

Cách viết nào chạy được **trên mọi hệ** phổ biến?

- A. `SELECT EXTRACT(YEAR FROM order_date) AS nam, COUNT(*) FROM orders GROUP BY nam;`
- B. `SELECT EXTRACT(YEAR FROM order_date) AS nam, COUNT(*) FROM orders GROUP BY 1;`
- C. `SELECT EXTRACT(YEAR FROM order_date) AS nam, COUNT(*) FROM orders GROUP BY EXTRACT(YEAR FROM order_date);`
- D. `SELECT EXTRACT(YEAR FROM order_date) AS nam, COUNT(*) FROM orders GROUP BY ALL;`

**Đáp án: C.** Viết lại biểu thức là cách chuẩn. A và B không chạy trên SQL Server; D là cú pháp riêng của môi trường học.

### Câu 4

Có 10 tổ hợp (trạng thái, phương thức thanh toán) khác nhau trong dữ liệu. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT status, payment_method, COUNT(*) AS so_don
FROM orders
GROUP BY status, payment_method;
```

- A. 3
- B. 4
- C. 10
- D. 12

**Đáp án: C.** Mỗi tổ hợp có mặt trong dữ liệu là một nhóm. Hai tổ hợp không xuất hiện thì không tạo dòng nào.

**Kết quả:**

| status | payment_method | so_don |
|---|---|---|
| delivered | cod | 9 |
| delivered | card | 13 |
| delivered | bank | 7 |
| cancelled | cod | 2 |
| cancelled | card | 2 |
| shipping | cod | 1 |
| shipping | card | 1 |
| pending | bank | 1 |
| pending | cod | 1 |
| pending | card | 1 |

### Câu 5

Vì sao `GROUP BY order_date` không cho ra báo cáo "theo tháng"?

- A. Vì `order_date` có kiểu ngày
- B. Vì nó tạo một nhóm cho mỗi **ngày** khác nhau
- C. Vì `GROUP BY` không dùng được với ngày
- D. Vì cần thêm `ORDER BY`

**Đáp án: B.** Muốn theo tháng, phải nhóm theo năm và tháng tính từ `order_date`.

## Thực hành

### Bài 1. Nhân viên theo phòng ban và chức danh

Đếm số nhân viên (`so_nv`) theo từng cặp phòng ban và chức danh. Hiển thị `department_id`, `job_title`, `so_nv`, sắp theo phòng ban (người chưa có phòng ban ở cuối), rồi theo chức danh.

Gợi ý: nhóm theo hai cột, và cả hai cột đều phải có trong `SELECT`.

**Lời giải**

```sql
SELECT department_id, job_title, COUNT(*) AS so_nv
FROM employees
GROUP BY department_id, job_title
ORDER BY department_id NULLS LAST, job_title;
```

**Kết quả:**

| department_id | job_title | so_nv |
|---|---|---|
| 1 | Giám đốc điều hành | 1 |
| 2 | Nhân viên kinh doanh | 3 |
| 2 | Trưởng nhóm kinh doanh | 1 |
| 2 | Trưởng phòng Kinh doanh | 1 |
| 3 | Kỹ sư kiểm thử | 1 |
| 3 | Kỹ sư phần mềm | 2 |
| 3 | Trưởng phòng Kỹ thuật | 1 |
| 4 | Chuyên viên marketing | 2 |
| 4 | Trưởng phòng Marketing | 1 |
| 5 | Nhân viên kho | 2 |
| 5 | Trưởng kho | 1 |
| NULL | Thực tập sinh | 1 |

Có 12 cặp (phòng ban, chức danh). Nếu chỉ `GROUP BY department_id` trong khi `SELECT` vẫn có `job_title`, câu lệnh sẽ báo lỗi: một phòng có nhiều chức danh, nên chức danh cũng phải là cột nhóm.

### Bài 2. Doanh thu theo năm

Với các đơn **không bị hủy**, hiển thị theo từng năm: `nam`, số đơn (`so_don`), doanh thu (`doanh_thu`), sắp theo năm.

Gợi ý: loại đơn hủy ở `WHERE`, trước khi nhóm; nhóm theo `EXTRACT(YEAR FROM order_date)`.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       COUNT(*) AS so_don,
       SUM(total_amount) AS doanh_thu
FROM orders
WHERE status <> 'cancelled'
GROUP BY EXTRACT(YEAR FROM order_date)
ORDER BY nam;
```

**Kết quả:**

| nam | so_don | doanh_thu |
|---|---|---|
| 2024 | 16 | 41950 |
| 2025 | 18 | 36640 |

Viết `GROUP BY nam` cũng chạy được trong môi trường học, nhưng không chạy được trên SQL Server. Nếu quên loại đơn hủy, doanh thu sẽ bao gồm cả 4 đơn đã bị hủy.

### Bài 3. Khách hàng mới theo năm

Mỗi năm có bao nhiêu khách hàng mới tham gia? Hiển thị `nam_tham_gia` và `so_khach_moi`, sắp theo năm.

Gợi ý: năm tham gia lấy từ `joined_date`; nhóm theo biểu thức năm.

**Lời giải**

```sql
SELECT EXTRACT(YEAR FROM joined_date) AS nam_tham_gia, COUNT(*) AS so_khach_moi
FROM customers
GROUP BY EXTRACT(YEAR FROM joined_date)
ORDER BY nam_tham_gia;
```

**Kết quả:**

| nam_tham_gia | so_khach_moi |
|---|---|
| 2023 | 8 |
| 2024 | 4 |
| 2025 | 3 |

Cửa hàng có 8 khách mới năm 2023, 4 khách năm 2024 và 3 khách năm 2025. Nếu bạn nhóm theo `joined_date`, bạn sẽ nhận 15 nhóm, vì mỗi ngày tham gia là một nhóm riêng.
