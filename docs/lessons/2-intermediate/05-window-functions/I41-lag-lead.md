# LAG, LEAD

*5 phút đọc*

"Doanh thu tháng này tăng hay giảm so với tháng trước, và bao nhiêu?" "Khách này quay lại mua hàng sau bao nhiêu ngày?" Hai câu hỏi rất khác nhau, nhưng có chung một đặc điểm: để trả lời, bạn cần so sánh **một dòng với dòng ngay trước nó**.

Cho đến giờ, mọi phép tính của bạn đều nằm gọn trên một dòng, hoặc gộp nhiều dòng thành một con số. Muốn đặt giá trị của dòng trước lên dòng hiện tại, bạn có thể thử self join với điều kiện "tháng trước", nhưng câu lệnh sẽ dài và dễ sai. Window function có hai hàm được tạo ra đúng cho việc này: `LAG` nhìn về **phía trước** (dòng trước), còn `LEAD` nhìn về **phía sau** (dòng tiếp theo).

## LAG: lấy giá trị của dòng trước

`LAG(cột) OVER (ORDER BY …)` trả về giá trị của `cột` ở dòng **ngay trước** dòng hiện tại, theo thứ tự trong `OVER`. Đây là doanh thu từng tháng năm 2025, đặt cạnh doanh thu tháng trước đó:

```sql
WITH dt_thang AS (
    SELECT m.month_start, m.month,
           COALESCE(SUM(o.total_amount), 0) AS doanh_thu
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    WHERE m.year = 2025
    GROUP BY m.month_start, m.month
)
SELECT month, doanh_thu,
       LAG(doanh_thu) OVER (ORDER BY month_start) AS thang_truoc,
       doanh_thu - LAG(doanh_thu) OVER (ORDER BY month_start) AS chenh_lech
FROM dt_thang
ORDER BY month_start;
```

**Kết quả:**

| month | doanh_thu | thang_truoc | chenh_lech |
|---|---|---|---|
| 1 | 2190 | NULL | NULL |
| 2 | 640 | 2190 | -1550 |
| 3 | 0 | 640 | -640 |
| 4 | 1890 | 0 | 1890 |
| 5 | 1580 | 1890 | -310 |
| 6 | 1190 | 1580 | -390 |
| 7 | 5990 | 1190 | 4800 |
| 8 | 470 | 5990 | -5520 |
| 9 | 590 | 470 | 120 |
| 10 | 9110 | 590 | 8520 |
| 11 | 5420 | 9110 | -3690 |
| 12 | 7570 | 5420 | 2150 |

Mỗi dòng giờ có cả doanh thu của tháng trước, nên phép trừ chỉ còn là một biểu thức bình thường. Tháng 1 không có dòng nào đứng trước nó, nên `thang_truoc` là `NULL`, và `chenh_lech` cũng là `NULL`.

`LAG` khác với các hàm tổng hợp ở chỗ nó không cần frame: nó luôn nhìn vào một dòng cụ thể, tính theo **vị trí**, nên `ORDER BY` trong `OVER` là bắt buộc. Không có thứ tự thì không có khái niệm "dòng trước".

## LEAD: lấy giá trị của dòng tiếp theo

`LEAD` làm điều ngược lại. Với mỗi đơn hàng của khách 1 và khách 6, ngày đặt đơn tiếp theo của cùng khách là ngày nào?

```sql
SELECT customer_id, order_id, order_date,
       LEAD(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS lan_mua_sau
FROM orders
WHERE customer_id IN (1, 6)
ORDER BY customer_id, order_date, order_id;
```

**Kết quả:**

| customer_id | order_id | order_date | lan_mua_sau |
|---|---|---|---|
| 1 | 1 | 2024-01-05 | 2024-02-14 |
| 1 | 4 | 2024-02-14 | 2024-09-06 |
| 1 | 13 | 2024-09-06 | 2025-04-18 |
| 1 | 23 | 2025-04-18 | 2025-11-11 |
| 1 | 32 | 2025-11-11 | NULL |
| 6 | 7 | 2024-04-09 | 2024-11-11 |
| 6 | 16 | 2024-11-11 | 2025-07-07 |
| 6 | 27 | 2025-07-07 | 2025-12-28 |
| 6 | 38 | 2025-12-28 | NULL |

`PARTITION BY customer_id` đảm bảo `LEAD` chỉ nhìn trong các đơn của **cùng khách**: đơn cuối cùng của khách 1 có `lan_mua_sau` là `NULL`, chứ không phải ngày của đơn đầu tiên của khách 6. Hãy nhớ: mọi dòng "trước" và "sau" đều được tính bên trong phân vùng.

## Hai tham số tùy chọn

`LAG` và `LEAD` còn nhận thêm hai tham số:

```sql
LAG(cột, khoảng_cách, giá_trị_mặc_định) OVER (...)
```

- **Khoảng cách** (mặc định là 1): nhìn lùi bao nhiêu dòng. `LAG(doanh_thu, 12)` trên bảng 24 tháng cho ra doanh thu của **cùng tháng năm trước**.
- **Giá trị mặc định** (mặc định là `NULL`): giá trị trả về khi không có dòng nào ở khoảng cách đó, như với tháng đầu tiên.

So sánh từng tháng của năm 2025 với cùng kỳ năm 2024:

```sql
WITH dt_thang AS (
    SELECT m.month_start, m.year, m.month,
           COALESCE(SUM(o.total_amount), 0) AS doanh_thu
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    GROUP BY m.month_start, m.year, m.month
),
so_sanh AS (
    SELECT year, month, doanh_thu,
           LAG(doanh_thu, 12) OVER (ORDER BY month_start) AS cung_ky
    FROM dt_thang
)
SELECT month, doanh_thu, cung_ky, doanh_thu - cung_ky AS chenh_lech
FROM so_sanh
WHERE year = 2025
ORDER BY month;
```

**Kết quả:**

| month | doanh_thu | cung_ky | chenh_lech |
|---|---|---|---|
| 1 | 2190 | 6590 | -4400 |
| 2 | 640 | 2630 | -1990 |
| 3 | 0 | 8050 | -8050 |
| 4 | 1890 | 1310 | 580 |
| 5 | 1580 | 1190 | 390 |
| 6 | 1190 | 8990 | -7800 |
| 7 | 5990 | 1090 | 4900 |
| 8 | 470 | 0 | 470 |
| 9 | 590 | 2950 | -2360 |
| 10 | 9110 | 1090 | 8020 |
| 11 | 5420 | 7070 | -1650 |
| 12 | 7570 | 990 | 6580 |

Đây là bảng mà bài thực hành I36 đã làm bằng pivot. Để ý vì sao điều kiện `year = 2025` phải đặt ở câu lệnh chính, **sau** khi `LAG` đã được tính: nếu lọc năm 2025 ngay trong CTE đầu, cửa sổ sẽ không còn dòng nào của năm 2024 để nhìn lùi tới, và mọi giá trị `cung_ky` sẽ là `NULL`.

## Câu lệnh được xử lý như thế nào?

Hãy xem khoảng cách giữa các lần mua của khách 1 và khách 6:

```sql
SELECT customer_id, order_id, order_date,
       DATE_DIFF('day',
                 LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id),
                 order_date) AS so_ngay
FROM orders
WHERE customer_id IN (1, 6)
ORDER BY customer_id, order_date, order_id;
```

**Bước 1 – FROM, WHERE.** Giữ 9 đơn của hai khách.

**Bước 2 – Chia phân vùng và sắp xếp.** Mỗi khách là một phân vùng; các đơn trong phân vùng được sắp theo ngày đặt.

**Bước 3 – LAG.** Mỗi đơn nhận ngày của đơn đứng ngay trước nó **trong cùng phân vùng**. Đơn đầu tiên của mỗi khách nhận `NULL`.

**Kết quả:**

| customer_id | order_id | order_date | lan_mua_truoc |
|---|---|---|---|
| 1 | 1 | 2024-01-05 | NULL |
| 1 | 4 | 2024-02-14 | 2024-01-05 |
| 1 | 13 | 2024-09-06 | 2024-02-14 |
| 1 | 23 | 2025-04-18 | 2024-09-06 |
| 1 | 32 | 2025-11-11 | 2025-04-18 |
| 6 | 7 | 2024-04-09 | NULL |
| 6 | 16 | 2024-11-11 | 2024-04-09 |
| 6 | 27 | 2025-07-07 | 2024-11-11 |
| 6 | 38 | 2025-12-28 | 2025-07-07 |

**Bước 4 – SELECT.** `DATE_DIFF` tính số ngày giữa hai lần mua.

**Kết quả:**

| customer_id | order_id | order_date | so_ngay |
|---|---|---|---|
| 1 | 1 | 2024-01-05 | NULL |
| 1 | 4 | 2024-02-14 | 40 |
| 1 | 13 | 2024-09-06 | 205 |
| 1 | 23 | 2025-04-18 | 224 |
| 1 | 32 | 2025-11-11 | 207 |
| 6 | 7 | 2024-04-09 | NULL |
| 6 | 16 | 2024-11-11 | 216 |
| 6 | 27 | 2025-07-07 | 238 |
| 6 | 38 | 2025-12-28 | 174 |

Khách 1 quay lại chỉ sau 40 ngày ở lần thứ hai, rồi những lần sau cách nhau khoảng bảy tháng.

## Bẫy: "dòng trước" không phải lúc nào cũng là "tháng trước"

`LAG` lấy dòng **đứng trước** trong thứ tự sắp xếp, chứ không hiểu gì về lịch. Nếu bảng doanh thu theo tháng của bạn thiếu một tháng, `LAG` sẽ âm thầm lấy tháng trước đó nữa. Hãy xem điều gì xảy ra khi bảng doanh thu được nhóm thẳng từ `orders`, như ở bài B50, thay vì đi từ bảng `months`:

```sql
WITH dt AS (
    SELECT EXTRACT(YEAR FROM order_date) AS nam,
           EXTRACT(MONTH FROM order_date) AS thang,
           SUM(total_amount) AS doanh_thu
    FROM orders
    WHERE status <> 'cancelled'
    GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date)
)
SELECT nam, thang, doanh_thu,
       LAG(thang) OVER (ORDER BY nam, thang) AS thang_cua_dong_truoc,
       LAG(doanh_thu) OVER (ORDER BY nam, thang) AS dt_dong_truoc
FROM dt
WHERE nam = 2024
ORDER BY nam, thang;
```

**Kết quả:**

| nam | thang | doanh_thu | thang_cua_dong_truoc | dt_dong_truoc |
|---|---|---|---|---|
| 2024 | 1 | 6590 | NULL | NULL |
| 2024 | 2 | 2630 | 1 | 6590 |
| 2024 | 3 | 8050 | 2 | 2630 |
| 2024 | 4 | 1310 | 3 | 8050 |
| 2024 | 5 | 1190 | 4 | 1310 |
| 2024 | 6 | 8990 | 5 | 1190 |
| 2024 | 7 | 1090 | 6 | 8990 |
| 2024 | 9 | 2950 | 7 | 1090 |
| 2024 | 10 | 1090 | 9 | 2950 |
| 2024 | 11 | 7070 | 10 | 1090 |
| 2024 | 12 | 990 | 11 | 7070 |

Tháng 8/2024 không có đơn nào, nên không có dòng. Kết quả là dòng của tháng 9 nhận doanh thu của **tháng 7** làm "tháng trước", và một báo cáo tăng trưởng sẽ so sánh hai tháng không liền kề mà không hề báo lỗi. Đây là lý do mọi báo cáo theo thời gian nên bắt đầu từ bảng lịch: khi mọi tháng đều có mặt, "dòng trước" mới đúng là "tháng trước". Bạn sẽ gặp lại cái bẫy này ở bài thực hành I44.

> **Trên các hệ khác.** `LAG` và `LEAD` là chuẩn SQL và có trên mọi hệ hỗ trợ window function: PostgreSQL, SQL Server, Oracle, MySQL 8.0 trở lên, SQLite 3.25 trở lên và môi trường học.

## Kết luận

`LAG` và `LEAD` cho phép mỗi dòng "nhìn sang" những dòng lân cận:

- `LAG(cột)` lấy giá trị của dòng trước, `LEAD(cột)` lấy giá trị của dòng sau, theo thứ tự của `ORDER BY` trong `OVER`;
- `ORDER BY` trong `OVER` là bắt buộc; thêm `PARTITION BY` để chỉ nhìn trong cùng một nhóm;
- dòng không có dòng trước (hoặc sau) nhận `NULL`, trừ khi bạn cho một giá trị mặc định ở tham số thứ ba;
- tham số thứ hai là khoảng cách: `LAG(cột, 12)` trên dữ liệu theo tháng cho ra cùng kỳ năm trước;
- lọc dữ liệu sau khi đã tính `LAG`, nếu không cửa sổ sẽ mất những dòng cần nhìn tới;
- `LAG` tính theo vị trí, không theo lịch: hãy bắt đầu từ bảng lịch để không có tháng nào bị thiếu.

## Quiz

### Câu 1

Ba dòng có giá trị 10, 30, 60, sắp theo thứ tự đó. `LAG(x) OVER (ORDER BY x)` cho ra gì?

- A. 10, 30, 60
- B. `NULL`, 10, 30
- C. 30, 60, `NULL`
- D. `NULL`, 20, 30

**Đáp án: B.** Mỗi dòng nhận giá trị của dòng ngay trước nó; dòng đầu tiên không có dòng trước nên nhận `NULL`. C là kết quả của `LEAD`.

### Câu 2

Với cùng dữ liệu, `LAG(x, 1, 0) OVER (ORDER BY x)` cho ra gì ở dòng đầu tiên?

- A. `NULL`
- B. 0
- C. 10
- D. 1

**Đáp án: B.** Tham số thứ ba là giá trị mặc định khi không có dòng ở khoảng cách đó.

### Câu 3

Bạn tính khoảng cách giữa các lần mua của mỗi khách bằng `LAG(order_date) OVER (ORDER BY order_date)`, nhưng quên `PARTITION BY customer_id`. Điều gì xảy ra?

- A. Câu lệnh báo lỗi
- B. Mỗi đơn được so với đơn đặt ngay trước nó **của bất kỳ khách nào**, nên khoảng cách không còn ý nghĩa
- C. Kết quả vẫn đúng
- D. Mọi giá trị đều là `NULL`

**Đáp án: B.** Không có phân vùng, mọi đơn nằm trong cùng một cửa sổ, và "dòng trước" là đơn liền trước trong toàn bộ cửa hàng.

### Câu 4

Bảng doanh thu theo tháng của bạn thiếu tháng 8 vì tháng đó không có đơn. Với dòng tháng 9, `LAG(doanh_thu) OVER (ORDER BY thang)` trả về gì?

- A. 0
- B. `NULL`
- C. Doanh thu của tháng 7
- D. Doanh thu của tháng 10

**Đáp án: C.** `LAG` lấy dòng đứng trước theo thứ tự, và trong bảng này, dòng đứng trước tháng 9 là tháng 7. Bắt đầu từ bảng lịch sẽ tránh được điều này.

### Câu 5

Bảng doanh thu có đủ 24 tháng, từ 01/2024 đến 12/2025, sắp theo thời gian. Bạn muốn so sánh mỗi tháng của năm 2025 với cùng tháng năm 2024. Biểu thức nào đúng?

- A. `LAG(doanh_thu) OVER (ORDER BY month_start)`
- B. `LAG(doanh_thu, 12) OVER (ORDER BY month_start)`
- C. `LEAD(doanh_thu, 12) OVER (ORDER BY month_start)`
- D. `LAG(doanh_thu, 2024) OVER (ORDER BY month_start)`

**Đáp án: B.** Cùng kỳ năm trước nằm lùi 12 dòng. A là tháng liền trước; C nhìn tới 12 tháng sau.

## Thực hành

### Bài 1. Kém người đứng trên bao nhiêu?

Trong bảng xếp hạng lương toàn công ty (cao xuống thấp, đồng lương thì theo `employee_id`), mỗi người kém người đứng ngay trên mình bao nhiêu? Hiển thị `full_name`, `salary`, lương của người đứng trên (`luong_nguoi_tren`) và khoảng cách (`kem`). Sắp theo lương giảm dần, rồi `employee_id`.

Gợi ý: `LAG(salary)` với cùng thứ tự sắp xếp như bảng xếp hạng.

**Lời giải**

```sql
SELECT full_name, salary,
       LAG(salary) OVER (ORDER BY salary DESC, employee_id) AS luong_nguoi_tren,
       LAG(salary) OVER (ORDER BY salary DESC, employee_id) - salary AS kem
FROM employees
ORDER BY salary DESC, employee_id;
```

**Kết quả:**

| full_name | salary | luong_nguoi_tren | kem |
|---|---|---|---|
| Nguyễn Minh Quân | 60000 | NULL | NULL |
| Lê Hoàng Nam | 38000 | 60000 | 22000 |
| Trần Thu Hà | 35000 | 38000 | 3000 |
| Phạm Ngọc Lan | 32000 | 35000 | 3000 |
| Đỗ Quang Huy | 28000 | 32000 | 4000 |
| Lý Thanh Tâm | 28000 | 28000 | 0 |
| Võ Đức Thịnh | 25000 | 28000 | 3000 |
| Hoàng Anh Tuấn | 22000 | 25000 | 3000 |

*… và 9 dòng nữa*

Khoảng cách lớn nhất nằm ngay ở đỉnh: giám đốc cao hơn người thứ hai tới 22000. Những người đồng lương có `kem` bằng 0. Khóa phụ `employee_id` trong `OVER` rất quan trọng ở đây: thiếu nó, với hai người đồng lương, ai đứng trên ai là không xác định.

### Bài 2. Khách quay lại sau bao lâu?

Với mỗi khách có ít nhất hai đơn không bị hủy, tính số khoảng cách giữa các lần mua (`so_khoang`) và khoảng cách trung bình tính bằng ngày (`tb_ngay`, làm tròn đến hàng đơn vị). Hiển thị `customer_id`, `full_name`, `so_khoang`, `tb_ngay`; sắp `tb_ngay` tăng dần, rồi `customer_id`.

Gợi ý: một CTE tính `DATE_DIFF` giữa mỗi đơn và đơn trước đó của cùng khách, bằng `LAG`. Đơn đầu tiên của mỗi khách có khoảng cách là `NULL`; `COUNT` và `AVG` sẽ tự bỏ qua nó.

**Lời giải**

```sql
WITH khoang_cach AS (
    SELECT customer_id,
           DATE_DIFF('day',
                     LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id),
                     order_date) AS so_ngay
    FROM orders
    WHERE status <> 'cancelled'
)
SELECT c.customer_id, c.full_name,
       COUNT(kc.so_ngay) AS so_khoang,
       ROUND(AVG(kc.so_ngay), 0) AS tb_ngay
FROM khoang_cach kc
JOIN customers c ON c.customer_id = kc.customer_id
GROUP BY c.customer_id, c.full_name
HAVING COUNT(kc.so_ngay) > 0
ORDER BY tb_ngay, c.customer_id;
```

**Kết quả:**

| customer_id | full_name | so_khoang | tb_ngay |
|---|---|---|---|
| 14 | Kiều Thị Quyên | 1 | 149.0 |
| 1 | Nguyễn Văn An | 4 | 169.0 |
| 2 | trần thị bình | 3 | 198.0 |
| 6 | Vũ Thị Em | 3 | 209.0 |
| 8 | Bùi Thị Hạnh | 2 | 217.0 |
| 4 | PHẠM THỊ DUNG  | 3 | 218.0 |

*… và 4 dòng nữa*

Có 10 khách. Khách 5 không có mặt, vì chỉ còn một đơn không bị hủy, nên không có khoảng cách nào. Khách 7 có khoảng cách dài nhất, hơn 570 ngày, một dấu hiệu cho thấy khách này gần như đã rời bỏ cửa hàng. Bài này kết hợp hai tầng: window function trong CTE, rồi `GROUP BY` ở câu lệnh chính, vì không thể lồng `LAG` vào trong `AVG`.

### Bài 3. Tháng tăng, tháng giảm

Với mỗi tháng của năm 2025, gắn nhãn `'Tăng'`, `'Giảm'` hoặc `'Đi ngang'` khi so với tháng trước, và `'Chưa có dữ liệu'` cho tháng đầu tiên. Hiển thị `month`, `doanh_thu`, `xu_huong`. Sắp theo tháng.

Gợi ý: tính doanh thu tháng trước bằng `LAG` trong một CTE, rồi dùng `CASE` ở câu lệnh chính. Nhánh nào nên đứng đầu trong `CASE`?

**Lời giải**

```sql
WITH dt_thang AS (
    SELECT m.month_start, m.month,
           COALESCE(SUM(o.total_amount), 0) AS doanh_thu
    FROM months m
    LEFT JOIN orders o
           ON o.order_date >= m.month_start
          AND o.order_date < m.month_start + INTERVAL '1' MONTH
          AND o.status <> 'cancelled'
    WHERE m.year = 2025
    GROUP BY m.month_start, m.month
),
co_thang_truoc AS (
    SELECT month_start, month, doanh_thu,
           LAG(doanh_thu) OVER (ORDER BY month_start) AS thang_truoc
    FROM dt_thang
)
SELECT month, doanh_thu,
       CASE
           WHEN thang_truoc IS NULL THEN 'Chưa có dữ liệu'
           WHEN doanh_thu > thang_truoc THEN 'Tăng'
           WHEN doanh_thu < thang_truoc THEN 'Giảm'
           ELSE 'Đi ngang'
       END AS xu_huong
FROM co_thang_truoc
ORDER BY month_start;
```

**Kết quả:**

| month | doanh_thu | xu_huong |
|---|---|---|
| 1 | 2190 | Chưa có dữ liệu |
| 2 | 640 | Giảm |
| 3 | 0 | Giảm |
| 4 | 1890 | Tăng |
| 5 | 1580 | Giảm |
| 6 | 1190 | Giảm |
| 7 | 5990 | Tăng |
| 8 | 470 | Giảm |
| 9 | 590 | Tăng |
| 10 | 9110 | Tăng |
| 11 | 5420 | Giảm |
| 12 | 7570 | Tăng |

Doanh thu năm 2025 lên xuống liên tục: 5 tháng tăng và 6 tháng giảm. Nhánh `IS NULL` phải đứng đầu: nếu không, tháng 1 sẽ không thỏa `>` cũng không thỏa `<`, và rơi xuống `ELSE` với nhãn "Đi ngang", một nhãn sai.
