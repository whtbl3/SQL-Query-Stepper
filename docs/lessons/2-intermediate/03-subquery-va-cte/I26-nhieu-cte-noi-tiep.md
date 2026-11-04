# Nhiều CTE nối tiếp

*4 phút đọc*

Giám đốc kinh doanh muốn một báo cáo chi tiết hơn: "Trong mỗi nhóm hàng, từng danh mục con đóng góp bao nhiêu phần trăm doanh thu?" Chẳng hạn, trong nhóm Điện tử, điện thoại chiếm bao nhiêu, phụ kiện chiếm bao nhiêu?

Để trả lời, bạn cần đi qua ba bước. Bước một: tính doanh thu của từng danh mục con. Bước hai: cộng doanh thu của các danh mục con lại theo nhóm cha. Bước ba: đặt hai con số cạnh nhau và chia. Mỗi bước dựa trên kết quả của bước trước. Với bảng dẫn xuất, bạn sẽ phải lồng ba tầng ngoặc vào nhau. Với CTE, bạn chỉ cần viết ba bước **nối tiếp** nhau, đúng như cách bạn vừa nghĩ.

## Nhiều CTE trong một WITH

Một câu lệnh có thể định nghĩa nhiều CTE. Chỉ cần **một** từ `WITH` ở đầu, các CTE cách nhau bằng dấu phẩy, và CTE viết sau có thể dùng những CTE viết trước nó:

```sql
WITH buoc_1 AS (
    SELECT ... FROM bảng_thật ...
),
buoc_2 AS (
    SELECT ... FROM buoc_1 ...
)
SELECT ...
FROM buoc_1
JOIN buoc_2 ON ...;
```

Đây là báo cáo của giám đốc kinh doanh, chỉ tính đơn đã giao:

```sql
WITH dt_danh_muc AS (
    SELECT p.category_id, SUM(oi.quantity * oi.unit_price) AS doanh_thu
    FROM order_items oi
    JOIN orders o   ON o.order_id = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.status = 'delivered'
    GROUP BY p.category_id
),
dt_nhom AS (
    SELECT cat.parent_id, SUM(d.doanh_thu) AS doanh_thu_nhom
    FROM dt_danh_muc d
    JOIN categories cat ON cat.category_id = d.category_id
    GROUP BY cat.parent_id
)
SELECT cha.category_name AS nhom,
       con.category_name AS danh_muc,
       d.doanh_thu,
       ROUND(100.0 * d.doanh_thu / n.doanh_thu_nhom, 1) AS ty_trong
FROM dt_danh_muc d
JOIN categories con ON con.category_id = d.category_id
JOIN dt_nhom n      ON n.parent_id = con.parent_id
JOIN categories cha ON cha.category_id = con.parent_id
ORDER BY nhom, ty_trong DESC;
```

**Kết quả:**

| nhom | danh_muc | doanh_thu | ty_trong |
|---|---|---|---|
| Gia dụng | Nhà bếp | 13990 | 100.0 |
| Thời trang | Áo | 3380 | 60.4 |
| Thời trang | Quần | 2220 | 39.6 |
| Điện tử | Điện thoại | 41940 | 82.5 |
| Điện tử | Phụ kiện điện tử | 8890 | 17.5 |

Điện thoại chiếm hơn 82% doanh thu của nhóm Điện tử, còn nhóm Gia dụng chỉ có một danh mục con đã bán được hàng, nên Nhà bếp chiếm trọn 100%. Hãy đọc câu lệnh từ trên xuống: `dt_danh_muc` là bước một, `dt_nhom` là bước hai và được tính **từ** `dt_danh_muc`, còn câu lệnh chính là bước ba, nối hai CTE với bảng `categories` để lấy tên.

> **Lưu ý.** Chỉ viết `WITH` **một lần**, ở đầu câu lệnh. Viết `WITH` trước mỗi CTE, như `WITH a AS (…), WITH b AS (…)`, sẽ gây lỗi cú pháp. Ngoài ra, mỗi CTE chỉ được dùng những CTE đứng **trước** nó: nếu `dt_danh_muc` dùng `dt_nhom`, hệ thống sẽ báo lỗi không tìm thấy bảng `dt_nhom`.

## Câu lệnh được xử lý như thế nào?

Các CTE được xử lý theo thứ tự chúng được viết, mỗi CTE dựa trên kết quả của những CTE trước.

**Bước 1 – dt_danh_muc.** Doanh thu của từng danh mục con, từ các dòng hàng của đơn đã giao. Có 5 danh mục con đã bán được hàng.

**Kết quả:**

| category_id | doanh_thu |
|---|---|
| 4 | 3380 |
| 5 | 2220 |
| 6 | 41940 |
| 7 | 8890 |
| 8 | 13990 |

**Bước 2 – dt_nhom.** Nối `dt_danh_muc` với `categories` để biết danh mục cha của mỗi danh mục con, rồi cộng theo cha. Còn lại 3 nhóm: Thời trang (mã 1), Điện tử (mã 2) và Gia dụng (mã 3).

**Kết quả:**

| parent_id | doanh_thu_nhom |
|---|---|
| 1 | 5600 |
| 2 | 50830 |
| 3 | 13990 |

**Bước 3 – Câu lệnh chính.** Mỗi dòng của `dt_danh_muc` được ghép với tên của chính nó (`con`), với doanh thu của nhóm cha (`dt_nhom`) và với tên của nhóm cha (`cha`). Lúc này, tử số và mẫu số nằm cạnh nhau trên cùng một dòng, nên phép chia chỉ còn là một biểu thức bình thường.

**Bước 4 – ORDER BY.** Sắp theo nhóm, rồi theo tỷ trọng giảm dần.

**Kết quả:**

| nhom | danh_muc | doanh_thu | ty_trong |
|---|---|---|---|
| Gia dụng | Nhà bếp | 13990 | 100.0 |
| Thời trang | Áo | 3380 | 60.4 |
| Thời trang | Quần | 2220 | 39.6 |
| Điện tử | Điện thoại | 41940 | 82.5 |
| Điện tử | Phụ kiện điện tử | 8890 | 17.5 |

## CTE một dòng và CROSS JOIN

Một tình huống rất hay gặp: một CTE chỉ có **một dòng**, như một con số trung bình, và bạn muốn đưa con số đó lên mọi dòng của một CTE khác để so sánh. Bạn có thể dùng truy vấn con như ở bài I25, hoặc nối hai CTE bằng `CROSS JOIN`, phép nối bạn đã học ở bài I08. Ghép mọi dòng với một dòng duy nhất thì số dòng không đổi, mỗi dòng chỉ có thêm cột mới.

Những nhân viên kinh doanh nào có doanh số (đơn không bị hủy) cao hơn mức trung bình của các nhân viên kinh doanh?

```sql
WITH doanh_so AS (
    SELECT employee_id, COUNT(*) AS so_don, SUM(total_amount) AS doanh_so
    FROM orders
    WHERE status <> 'cancelled'
      AND employee_id IS NOT NULL
    GROUP BY employee_id
),
trung_binh AS (
    SELECT AVG(doanh_so) AS ds_tb
    FROM doanh_so
)
SELECT e.full_name, ds.so_don, ds.doanh_so, ROUND(tb.ds_tb, 0) AS ds_tb
FROM doanh_so ds
JOIN employees e ON e.employee_id = ds.employee_id
CROSS JOIN trung_binh tb
WHERE ds.doanh_so > tb.ds_tb
ORDER BY ds.doanh_so DESC;
```

**Kết quả:**

| full_name | so_don | doanh_so | ds_tb |
|---|---|---|---|
| Hoàng Anh Tuấn | 7 | 30560 | 16393.0 |
| Bùi Văn Long | 7 | 16640 | 16393.0 |

Hai trong bốn nhân viên kinh doanh vượt mức trung bình. Cách viết này có một lợi thế so với truy vấn con: mức trung bình `ds_tb` trở thành một cột, nên bạn có thể **hiển thị** nó trong kết quả, ngay cạnh doanh số của từng người. Để ý thêm điều kiện `employee_id IS NOT NULL`: các đơn online không có nhân viên phụ trách, và nếu không loại chúng, nhóm `NULL` sẽ bị tính như một "nhân viên" và làm sai mức trung bình.

## Kiểm tra từng bước

Câu lệnh nhiều bước có một rủi ro: khi kết quả cuối cùng sai, rất khó biết bước nào gây ra lỗi. Tin vui là CTE giúp việc kiểm tra trở nên rất dễ. Hãy **giữ nguyên** phần `WITH`, và tạm thay câu lệnh chính bằng `SELECT * FROM tên_cte` để xem kết quả trung gian:

```sql
WITH dt_danh_muc AS (
    SELECT p.category_id, SUM(oi.quantity * oi.unit_price) AS doanh_thu
    FROM order_items oi
    JOIN orders o   ON o.order_id = oi.order_id
    JOIN products p ON p.product_id = oi.product_id
    WHERE o.status = 'delivered'
    GROUP BY p.category_id
),
dt_nhom AS (
    SELECT cat.parent_id, SUM(d.doanh_thu) AS doanh_thu_nhom
    FROM dt_danh_muc d
    JOIN categories cat ON cat.category_id = d.category_id
    GROUP BY cat.parent_id
)
SELECT * FROM dt_nhom ORDER BY parent_id;
```

**Kết quả:**

| parent_id | doanh_thu_nhom |
|---|---|
| 1 | 5600 |
| 2 | 50830 |
| 3 | 13990 |

Ba nhóm, và tổng ba con số là 70420, khớp với tổng tiền của các đơn đã giao. Bước hai đã đúng; nếu báo cáo cuối có vấn đề, lỗi nằm ở bước ba. Kiểm tra lần lượt từng CTE như vậy là thói quen của những người viết SQL giỏi.

> **Bạn có biết?** Người ta thường ví một chuỗi CTE như một dây chuyền sản xuất: mỗi CTE nhận "bán thành phẩm" từ công đoạn trước, làm thêm một việc, rồi chuyển tiếp. Đặt cho mỗi CTE một cái tên nói rõ nó **chứa gì**, như `dt_danh_muc` hay `doanh_so`, thì câu lệnh gần như tự giải thích được chính nó.

## Kết luận

Nhiều CTE nối tiếp giúp bạn viết những báo cáo nhiều bước một cách mạch lạc:

- một câu lệnh có một từ `WITH`, các CTE cách nhau bằng dấu phẩy;
- CTE viết sau có thể dùng các CTE viết trước, nhưng không thể dùng CTE viết sau nó;
- câu lệnh chính có thể nối các CTE với nhau và với bảng thật;
- một CTE một dòng có thể được `CROSS JOIN` vào mọi dòng của CTE khác, để so sánh và hiển thị;
- khi kết quả sai, hãy kiểm tra từng CTE bằng cách tạm thay câu lệnh chính bằng `SELECT * FROM tên_cte`.

## Quiz

### Câu 1

Câu lệnh nào viết đúng cú pháp với hai CTE?

- A. `WITH a AS (SELECT 1 AS x) WITH b AS (SELECT 2 AS y) SELECT * FROM a, b;`
- B. `WITH a AS (SELECT 1 AS x), b AS (SELECT 2 AS y) SELECT * FROM a, b;`
- C. `WITH a AS (SELECT 1 AS x); b AS (SELECT 2 AS y); SELECT * FROM a, b;`
- D. `WITH a, b AS (SELECT 1 AS x, 2 AS y) SELECT * FROM a, b;`

**Đáp án: B.** Một từ `WITH`, các CTE cách nhau bằng dấu phẩy, rồi đến câu lệnh chính.

### Câu 2

Trong một câu lệnh có ba CTE theo thứ tự `a`, `b`, `c`, CTE `b` được dùng những CTE nào?

- A. Chỉ `a`
- B. `a` và `c`
- C. Chỉ `c`
- D. Không được dùng CTE nào

**Đáp án: A.** Một CTE chỉ được dùng những CTE đứng trước nó. `c` có thể dùng cả `a` và `b`.

### Câu 3

CTE `trung_binh` có đúng một dòng. Câu lệnh `SELECT … FROM doanh_so CROSS JOIN trung_binh` có bao nhiêu dòng, nếu `doanh_so` có 4 dòng?

- A. 1
- B. 4
- C. 5
- D. 16

**Đáp án: B.** Tích chéo cho 4 × 1 = 4 dòng. Mỗi dòng của `doanh_so` có thêm cột của `trung_binh`.

### Câu 4

Báo cáo nhiều CTE của bạn cho kết quả sai. Cách nào giúp tìm ra bước gây lỗi nhanh nhất?

- A. Viết lại toàn bộ câu lệnh bằng bảng dẫn xuất
- B. Giữ phần `WITH`, tạm thay câu lệnh chính bằng `SELECT * FROM` từng CTE để xem kết quả trung gian
- C. Thêm `DISTINCT` vào mọi CTE
- D. Đổi thứ tự các CTE

**Đáp án: B.** Kiểm tra từng bước giúp khoanh vùng lỗi. A làm câu lệnh khó đọc hơn; C có thể che giấu lỗi; D có thể làm câu lệnh báo lỗi.

### Câu 5

Vì sao CTE `doanh_so` trong bài cần điều kiện `employee_id IS NOT NULL`?

- A. Vì `SUM` không cộng được khi có `NULL`
- B. Vì các đơn online không có nhân viên sẽ tạo thành một nhóm `NULL`, và nhóm đó sẽ bị tính vào mức trung bình như một nhân viên
- C. Vì `GROUP BY` không nhóm được cột có `NULL`
- D. Không cần điều kiện đó; kết quả vẫn như nhau

**Đáp án: B.** `GROUP BY` coi mọi `NULL` là một nhóm, như bạn đã thấy ở bài B43. Nhóm này không phải một nhân viên, nên không thuộc về mức trung bình của các nhân viên kinh doanh.

## Thực hành

### Bài 1. Tỷ trọng doanh thu theo quý trong năm

Với mỗi quý, tính doanh thu (đơn không bị hủy) và tỷ trọng của nó trong doanh thu **cả năm** đó: `nam`, `quy`, `doanh_thu`, `ty_trong` (phần trăm, một chữ số thập phân). Sắp theo năm, rồi theo quý.

Gợi ý: CTE thứ nhất tính doanh thu theo năm và quý, bằng `EXTRACT(QUARTER FROM order_date)`; CTE thứ hai cộng CTE thứ nhất theo năm; câu lệnh chính nối hai CTE theo năm.

**Lời giải**

```sql
WITH dt_quy AS (
    SELECT EXTRACT(YEAR FROM order_date) AS nam,
           EXTRACT(QUARTER FROM order_date) AS quy,
           SUM(total_amount) AS doanh_thu
    FROM orders
    WHERE status <> 'cancelled'
    GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(QUARTER FROM order_date)
),
dt_nam AS (
    SELECT nam, SUM(doanh_thu) AS doanh_thu_nam
    FROM dt_quy
    GROUP BY nam
)
SELECT q.nam, q.quy, q.doanh_thu,
       ROUND(100.0 * q.doanh_thu / n.doanh_thu_nam, 1) AS ty_trong
FROM dt_quy q
JOIN dt_nam n ON n.nam = q.nam
ORDER BY q.nam, q.quy;
```

**Kết quả:**

| nam | quy | doanh_thu | ty_trong |
|---|---|---|---|
| 2024 | 1 | 17270 | 41.2 |
| 2024 | 2 | 11490 | 27.4 |
| 2024 | 3 | 4040 | 9.6 |
| 2024 | 4 | 9150 | 21.8 |
| 2025 | 1 | 2830 | 7.7 |
| 2025 | 2 | 4660 | 12.7 |
| 2025 | 3 | 7050 | 19.2 |
| 2025 | 4 | 22100 | 60.3 |

Hai năm có hình dạng rất khác nhau: năm 2024 mạnh nhất ở quý 1 (41,2%), còn năm 2025 dồn gần như toàn bộ sức bán vào quý 4 (60,3%). Đây là kiểu thông tin mà một con số tổng cả năm không bao giờ cho bạn thấy. Ở CTE thứ hai, `GROUP BY nam` dùng được tên cột `nam`, vì đó là một cột thật của `dt_quy`, chứ không phải một alias trong cùng câu `SELECT`.

### Bài 2. Khách VIP

Khách VIP là khách có tổng tiền các đơn đã giao **từ 1,5 lần mức trung bình trở lên**. Liệt kê các khách VIP: `customer_id`, `full_name`, `tong_tien` và `nguong_vip` (1,5 lần mức trung bình, làm tròn đến hàng đơn vị). Sắp `tong_tien` giảm dần.

Gợi ý: một CTE tính tổng tiền theo khách, một CTE một dòng tính ngưỡng VIP từ CTE đầu, rồi `CROSS JOIN` hai CTE và nối với `customers`.

**Lời giải**

```sql
WITH chi_tieu AS (
    SELECT customer_id, SUM(total_amount) AS tong_tien
    FROM orders
    WHERE status = 'delivered'
    GROUP BY customer_id
),
nguong AS (
    SELECT 1.5 * AVG(tong_tien) AS nguong_vip
    FROM chi_tieu
)
SELECT c.customer_id, c.full_name, ct.tong_tien, ROUND(ng.nguong_vip, 0) AS nguong_vip
FROM chi_tieu ct
JOIN customers c ON c.customer_id = ct.customer_id
CROSS JOIN nguong ng
WHERE ct.tong_tien >= ng.nguong_vip
ORDER BY ct.tong_tien DESC;
```

**Kết quả:**

| customer_id | full_name | tong_tien | nguong_vip |
|---|---|---|---|
| 6 | Vũ Thị Em | 13540 | 9603.0 |
| 9 | Ngô Quốc Khánh | 10580 | 9603.0 |
| 8 | Bùi Thị Hạnh | 10290 | 9603.0 |
| 4 | PHẠM THỊ DUNG  | 9910 | 9603.0 |

Ngưỡng VIP là khoảng 9603, và có 4 khách vượt ngưỡng. Nhờ cột `nguong_vip` hiển thị ngay trong kết quả, người đọc báo cáo biết được vì sao những khách này được chọn, và vì sao khách 2, với 7870, thì chưa.
