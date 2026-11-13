# View để tái sử dụng, phân quyền và cập nhật

*5 phút đọc*

Bài A32 dùng view để viết một quy tắc đúng một lần. Trong các hệ thống thật, view còn được giao thêm ba việc quan trọng: che đi sự phức tạp của các phép nối, làm một "giao diện" ổn định giữa ứng dụng và các bảng, và che đi những dữ liệu mà không phải ai cũng được xem. Bài này đi qua từng việc đó, rồi trả lời một câu hỏi tự nhiên: có ghi được dữ liệu **qua** view không? Một phần của bài là khái niệm, vì môi trường học chỉ có một người dùng và không cho ghi qua view.

## Một lớp nghiệp vụ trên các bảng

Để biết một sản phẩm thuộc nhóm nào và đã bán được bao nhiêu tiền, bạn phải nối bốn bảng: `order_items`, `orders`, `products`, `categories`. Với người làm báo cáo, đó là kiến thức kỹ thuật không cần thiết. Một view có thể gói các phép nối đó lại, và đặt tên cho các khái niệm nghiệp vụ như "thành tiền":

```sql
CREATE VIEW v_dong_hang_chi_tiet AS
SELECT oi.order_id,
       o.order_date,
       o.status,
       o.customer_id,
       p.product_id,
       p.product_name,
       cat.category_name,
       oi.quantity,
       oi.unit_price,
       oi.quantity * oi.unit_price AS thanh_tien
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id
JOIN products p ON p.product_id = oi.product_id
JOIN categories cat ON cat.category_id = p.category_id;
```

✓ Lệnh chạy thành công.

Giờ câu hỏi "doanh thu đã giao của từng nhóm sản phẩm" chỉ cần một bảng, và đọc gần như một câu tiếng Việt:

```sql
SELECT category_name, SUM(thanh_tien) AS doanh_thu
FROM v_dong_hang_chi_tiet
WHERE status = 'delivered'
GROUP BY category_name
ORDER BY doanh_thu DESC;
```

**Kết quả:**

| category_name | doanh_thu |
|---|---|
| Điện thoại | 41940 |
| Nhà bếp | 13990 |
| Phụ kiện điện tử | 8890 |
| Áo | 3380 |
| Quần | 2220 |

Tổng của năm nhóm là 70420, đúng bằng tổng tiền của 29 đơn đã giao. Người viết view chịu trách nhiệm về tính đúng đắn của các phép nối, một lần; người dùng view chỉ cần biết các cột của nó.

## View như một giao diện ổn định

Khi ứng dụng và các báo cáo đọc dữ liệu qua view thay vì trực tiếp từ bảng, view trở thành một **hợp đồng**: miễn là view giữ nguyên tên và ý nghĩa các cột, cấu trúc bên dưới có thể thay đổi mà không ai bị ảnh hưởng. Hãy xem điều đó trên một bản sao của bảng nhân viên, với một danh bạ nội bộ:

```sql
CREATE TABLE nhan_vien AS
SELECT employee_id, full_name, email, phone, department_id, job_title, salary
FROM employees;
```

**Kết quả:**

| Count |
|---|
| 17 |

```sql
CREATE VIEW v_danh_ba_nv AS
SELECT employee_id, full_name, email, phone, job_title
FROM nhan_vien;
```

✓ Lệnh chạy thành công.

## Câu lệnh được xử lý như thế nào?

Đội phát triển quyết định đổi tên cột `full_name` của bảng `nhan_vien` thành `ho_ten`. Hãy xem chuyện gì xảy ra với view.

**Bước 1 – View hoạt động bình thường.**

**Kết quả:**

| employee_id | full_name | job_title |
|---|---|---|
| 1 | Nguyễn Minh Quân | Giám đốc điều hành |
| 2 | Trần Thu Hà | Trưởng phòng Kinh doanh |
| 3 | Lê Hoàng Nam | Trưởng phòng Kỹ thuật |

**Bước 2 – Đổi tên cột trong bảng.** Câu lệnh chạy thành công: môi trường học không kiểm tra xem có view nào đang dùng cột này.

```sql
ALTER TABLE nhan_vien RENAME COLUMN full_name TO ho_ten;
```

✓ Lệnh chạy thành công.

**Bước 3 – View bị hỏng.** View chỉ lưu câu truy vấn của nó; mỗi lần được đọc, câu truy vấn đó được kiểm tra lại với cấu trúc **hiện tại** của bảng, và cột `full_name` không còn nữa:

```sql
SELECT employee_id, full_name, job_title FROM v_danh_ba_nv;
```

**Lỗi**

```text
Binder Error: Referenced column "full_name" not found in FROM clause!
Candidate bindings: "ho_ten", "salary"
```

**Bước 4 – Sửa view, giữ nguyên hợp đồng.** Viết lại view sao cho cột mới vẫn được đưa ra dưới tên cũ:

```sql
CREATE OR REPLACE VIEW v_danh_ba_nv AS
SELECT employee_id, ho_ten AS full_name, email, phone, job_title
FROM nhan_vien;
```

✓ Lệnh chạy thành công.

```sql
SELECT employee_id, full_name, job_title
FROM v_danh_ba_nv
WHERE employee_id <= 3
ORDER BY employee_id;
```

**Kết quả:**

| employee_id | full_name | job_title |
|---|---|---|
| 1 | Nguyễn Minh Quân | Giám đốc điều hành |
| 2 | Trần Thu Hà | Trưởng phòng Kinh doanh |
| 3 | Lê Hoàng Nam | Trưởng phòng Kỹ thuật |

Câu truy vấn của người dùng không thay đổi một chữ nào, và chạy lại được. Chỉ một nơi cần sửa: view. Nếu mười báo cáo đọc thẳng từ bảng, bạn đã phải sửa cả mười.

> **Trên các hệ khác.** Các hệ xử lý sự phụ thuộc giữa view và bảng rất khác nhau. PostgreSQL ghi nhớ view dùng những cột nào: đổi tên cột thì view vẫn chạy, còn xóa một cột hay một bảng mà view đang dùng thì bị chặn, trừ khi bạn thêm `CASCADE`, và khi đó view cũng bị xóa theo. MySQL hành xử giống môi trường học: thay đổi được chấp nhận, và view chỉ báo lỗi khi được đọc. SQL Server có tùy chọn `WITH SCHEMABINDING` để chặn mọi thay đổi làm hỏng view. Ở bất kỳ hệ nào, trước khi sửa cấu trúc một bảng, hãy tìm xem những view nào đang dùng nó; bài A36 sẽ chỉ cách tìm.

## View để phân quyền

Bảng `employees` có cột `salary`. Mọi nhân viên cần tra danh bạ đồng nghiệp, nhưng chỉ phòng nhân sự được xem lương. Một view có thể đưa ra đúng những cột được phép xem:

```sql
CREATE VIEW v_nhan_vien_cong_khai AS
SELECT e.employee_id, e.full_name, e.job_title, d.department_name
FROM employees e
LEFT JOIN departments d ON d.department_id = e.department_id;
```

✓ Lệnh chạy thành công.

Trong một database có nhiều người dùng, phần còn lại là **cấp quyền**. Quản trị viên tạo các vai trò, rồi cho mỗi vai trò quyền đọc những gì nó cần, chẳng hạn trên PostgreSQL:

```sql
CREATE ROLE nhom_nhan_vien;
GRANT SELECT ON v_nhan_vien_cong_khai TO nhom_nhan_vien;
GRANT SELECT ON employees TO nhom_nhan_su;
```

Người thuộc `nhom_nhan_vien` đọc được view, nhưng không đọc được bảng `employees`, và vì vậy không bao giờ thấy được cột lương. View cũng có thể giới hạn **dòng**: một view chỉ chứa nhân viên phòng Kinh doanh, cấp cho trưởng phòng Kinh doanh, sẽ cho người này xem lương của phòng mình mà không thấy lương của các phòng khác. Môi trường học chỉ có một người dùng, nên không có các lệnh tạo vai trò hay cấp quyền:

```sql
GRANT SELECT ON v_nhan_vien_cong_khai TO nhom_nhan_vien;
```

**Lỗi**

```text
Parser Error: syntax error at or near "GRANT"
```

## Ghi dữ liệu qua view

Một view lấy dữ liệu từ đúng **một** bảng, không gộp nhóm, không `DISTINCT`, mỗi cột là một cột của bảng: trên nhiều hệ, một view đơn giản như vậy là **view cập nhật được** (*updatable view*). `INSERT`, `UPDATE`, `DELETE` trên view được chuyển thẳng xuống bảng gốc. Chẳng hạn, trên PostgreSQL, câu lệnh sau sẽ sửa số điện thoại trong bảng `nhan_vien`:

```sql
UPDATE v_danh_ba_nv SET phone = '0903000099' WHERE employee_id = 3;
```

Những view có gộp nhóm, như `v_doanh_thu_khach` ở bài A32, thì không bao giờ cập nhật được: không có cách nào biết "sửa tổng doanh thu của khách 4 thành 10000" nghĩa là sửa những đơn hàng nào. Môi trường học không cho ghi qua bất kỳ view nào:

```sql
UPDATE v_danh_ba_nv SET phone = '0903000099' WHERE employee_id = 3;
```

**Lỗi**

```text
Binder Error: Can only update base table
```

Lời khuyên chung, ở mọi hệ: dùng view để **đọc**, và ghi vào bảng gốc. Ghi qua view có ích trong vài tình huống phân quyền, nhưng dễ gây bất ngờ. Chẳng hạn, với một view chỉ chứa khách ở Hà Nội, một câu `UPDATE` qua view đổi thành phố của một khách sang Đà Nẵng sẽ làm khách đó **biến mất** khỏi chính view vừa sửa nó; PostgreSQL có tùy chọn `WITH CHECK OPTION` để chặn những thay đổi như vậy.

## Khi view chạy quá chậm: bảng tổng hợp

Mỗi lần được đọc, view chạy lại câu truy vấn của nó. Với một báo cáo nặng trên dữ liệu ít thay đổi, chạy lại mỗi lần là lãng phí. Một số hệ có **materialized view**, view lưu sẵn kết quả, và được làm mới khi cần bằng một lệnh như `REFRESH MATERIALIZED VIEW` của PostgreSQL. Môi trường học không có loại view này, nhưng bạn có thể tự làm điều tương tự với một bảng tổng hợp:

```sql
CREATE TABLE bc_doanh_thu_nhom AS
SELECT category_name, SUM(thanh_tien) AS doanh_thu
FROM v_dong_hang_chi_tiet
WHERE status = 'delivered'
GROUP BY category_name;
```

**Kết quả:**

| Count |
|---|
| 5 |

Bảng này đọc rất nhanh, nhưng nó là một bức ảnh chụp: nó sẽ cũ đi khi có đơn hàng mới được giao. Làm mới nó nghĩa là xóa nội dung cũ và tính lại, trong một transaction, để không ai đọc phải một bảng trống giữa chừng:

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
DELETE FROM bc_doanh_thu_nhom;
```

✓ Lệnh chạy thành công · 5 dòng bị ảnh hưởng.

```sql
INSERT INTO bc_doanh_thu_nhom
SELECT category_name, SUM(thanh_tien)
FROM v_dong_hang_chi_tiet
WHERE status = 'delivered'
GROUP BY category_name;
```

✓ Lệnh chạy thành công · 5 dòng bị ảnh hưởng.

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

Chọn giữa view và bảng tổng hợp là chọn giữa **luôn đúng** và **luôn nhanh**. View luôn phản ánh dữ liệu hiện tại; bảng tổng hợp nhanh hơn nhưng chỉ đúng tới lần làm mới gần nhất.

## Kết luận

View là một công cụ thiết kế, không chỉ là một cách viết tắt:

- view gói các phép nối và các khái niệm nghiệp vụ, như "thành tiền", thành một bảng dễ dùng;
- view là một giao diện: giữ nguyên các cột của view, và cấu trúc bên dưới có thể thay đổi mà người dùng không bị ảnh hưởng;
- trong môi trường học và MySQL, thay đổi bảng có thể làm hỏng view mà không báo trước; PostgreSQL chặn những thay đổi như vậy;
- view kết hợp với `GRANT` cho phép người dùng xem một phần cột hay một phần dòng của bảng; môi trường học không có phân quyền;
- trên nhiều hệ, view đơn giản trên một bảng cập nhật được; view có gộp nhóm thì không; môi trường học không cho ghi qua view; hãy ghi vào bảng gốc;
- materialized view, hay một bảng tổng hợp được làm mới trong transaction, đánh đổi sự cập nhật tức thì lấy tốc độ đọc.

## Quiz

### Câu 1

Vì sao đọc dữ liệu qua view `v_danh_ba_nv` thay vì trực tiếp từ bảng `nhan_vien` giúp ứng dụng ít bị ảnh hưởng khi bảng thay đổi cấu trúc?

- A. Vì view lưu một bản sao dữ liệu
- B. Vì khi bảng thay đổi, chỉ cần sửa view sao cho các cột của nó giữ nguyên tên và ý nghĩa
- C. Vì view tự động cập nhật theo tên cột mới
- D. Vì bảng không thể thay đổi khi có view

**Đáp án: B.** View là hợp đồng giữa người dùng và dữ liệu; người viết view giữ cho hợp đồng đó không đổi.

### Câu 2

Trong môi trường học, bạn xóa một cột mà một view đang dùng. Chuyện gì xảy ra?

- A. Câu lệnh xóa cột bị chặn
- B. Cột bị xóa; view chỉ báo lỗi khi có người đọc nó
- C. View tự động bỏ cột đó
- D. View bị xóa theo

**Đáp án: B.** PostgreSQL thì chặn câu lệnh xóa cột, trừ khi có `CASCADE`.

### Câu 3

Làm sao để nhân viên tra được danh bạ đồng nghiệp mà không xem được lương?

- A. Xóa cột lương
- B. Tạo một view không có cột lương, cấp quyền đọc view cho nhân viên, và không cấp quyền đọc bảng gốc
- C. Đặt cột lương thành `NULL`
- D. Tạo một bảng sao chép không có cột lương mỗi ngày

**Đáp án: B.** D cũng che được lương, nhưng bảng sao chép sẽ cũ đi giữa hai lần chép.

### Câu 4

View nào **không thể** cập nhật được, ở bất kỳ hệ nào?

- A. `SELECT employee_id, full_name, phone FROM nhan_vien`
- B. `SELECT customer_id, COUNT(*) AS so_don FROM orders GROUP BY customer_id`
- C. `SELECT * FROM products WHERE category_id = 7`
- D. `SELECT order_id, status FROM orders`

**Đáp án: B.** Một dòng của view gộp nhóm ứng với nhiều dòng của bảng gốc, nên không có cách hiểu duy nhất cho việc sửa nó.

### Câu 5

Một báo cáo tổng hợp chạy mất vài phút, được xem hàng trăm lần mỗi ngày, trong khi dữ liệu gốc chỉ thay đổi mỗi đêm. Cách nào hợp lý nhất?

- A. Một view thông thường
- B. Một materialized view, hay một bảng tổng hợp, được làm mới mỗi đêm sau khi dữ liệu thay đổi
- C. Chạy câu truy vấn gốc mỗi lần có người xem
- D. Xóa bớt dữ liệu cũ

**Đáp án: B.** Dữ liệu chỉ đổi mỗi đêm, nên một kết quả được tính sẵn mỗi đêm luôn đúng trong suốt ngày hôm sau, và đọc nhanh hơn rất nhiều.

## Thực hành

### Bài 1. Danh bạ công khai

Dùng view `v_nhan_vien_cong_khai` để liệt kê nhân viên phòng Kinh doanh, rồi trả lời: thực tập sinh, người chưa được phân phòng ban, có xuất hiện trong view không? Vì sao?

Gợi ý: view dùng `LEFT JOIN` với `departments`.

**Lời giải**

```sql
SELECT employee_id, full_name, job_title
FROM v_nhan_vien_cong_khai
WHERE department_name = 'Kinh doanh'
ORDER BY employee_id;
```

**Kết quả:**

| employee_id | full_name | job_title |
|---|---|---|
| 2 | Trần Thu Hà | Trưởng phòng Kinh doanh |
| 6 | Đặng Thị Mai | Nhân viên kinh doanh |
| 7 | Bùi Văn Long | Nhân viên kinh doanh |
| 8 | Hoàng Anh Tuấn | Trưởng nhóm kinh doanh |
| 9 | Ngô Thị Hương | Nhân viên kinh doanh |

```sql
SELECT employee_id, full_name, job_title, department_name
FROM v_nhan_vien_cong_khai
WHERE department_name IS NULL;
```

**Kết quả:**

| employee_id | full_name | job_title | department_name |
|---|---|---|---|
| 17 | Tạ Minh Khoa | Thực tập sinh | NULL |

Thực tập sinh Tạ Minh Khoa có trong view, với tên phòng ban là `NULL`, nhờ `LEFT JOIN`. Nếu view dùng `JOIN`, người này sẽ biến mất khỏi danh bạ, một lỗi rất khó nhận ra vì không có thông báo nào. Khi viết view, hãy tự hỏi: những dòng nào **không** khớp, và chúng có nên xuất hiện không?

### Bài 2. Làm mới bảng tổng hợp

Đơn hàng 34 vừa được giao ngày 02/12/2025. Hãy cập nhật đơn hàng, rồi so sánh doanh thu nhóm Quần trong view `v_dong_hang_chi_tiet` và trong bảng tổng hợp `bc_doanh_thu_nhom`. Sau đó, làm mới bảng tổng hợp và so sánh lại.

Gợi ý: bảng tổng hợp chỉ thay đổi khi bạn làm mới nó.

**Lời giải**

```sql
UPDATE orders
SET status = 'delivered', delivered_date = DATE '2025-12-02'
WHERE order_id = 34;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT SUM(thanh_tien) AS doanh_thu_view
FROM v_dong_hang_chi_tiet
WHERE status = 'delivered' AND category_name = 'Quần';
```

**Kết quả:**

| doanh_thu_view |
|---|
| 2820 |

```sql
SELECT doanh_thu AS doanh_thu_bang
FROM bc_doanh_thu_nhom
WHERE category_name = 'Quần';
```

**Kết quả:**

| doanh_thu_bang |
|---|
| 2220 |

Đơn hàng 34 gồm một quần jean nam và một quần short thể thao, nên view thấy ngay doanh thu nhóm Quần tăng từ 2220 lên 2820. Bảng tổng hợp vẫn ghi 2220, con số của lúc nó được tính. Làm mới nó:

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
DELETE FROM bc_doanh_thu_nhom;
```

✓ Lệnh chạy thành công · 5 dòng bị ảnh hưởng.

```sql
INSERT INTO bc_doanh_thu_nhom
SELECT category_name, SUM(thanh_tien)
FROM v_dong_hang_chi_tiet
WHERE status = 'delivered'
GROUP BY category_name;
```

✓ Lệnh chạy thành công · 5 dòng bị ảnh hưởng.

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

```sql
SELECT doanh_thu AS doanh_thu_bang
FROM bc_doanh_thu_nhom
WHERE category_name = 'Quần';
```

**Kết quả:**

| doanh_thu_bang |
|---|
| 2820 |

Sau khi làm mới, hai nguồn khớp nhau. Ở một hệ thống thật, câu lệnh làm mới thường được hẹn giờ chạy tự động, chẳng hạn mỗi đêm, và báo cáo luôn ghi rõ "số liệu tính đến" thời điểm làm mới gần nhất.

### Bài 3. Giữ nguyên báo cáo khi bảng đổi cấu trúc

Bộ phận bán hàng có một báo cáo cố định: `SELECT product_name, price FROM v_bang_gia WHERE price > 1000 ORDER BY price DESC;`. Hãy tạo bảng `san_pham` là bản sao của `products`, tạo view `v_bang_gia (product_id, product_name, price)` trên bảng đó, rồi đổi tên cột `price` của `san_pham` thành `gia_ban`. Sửa view sao cho báo cáo trên chạy lại được mà không phải sửa một chữ nào.

Gợi ý: đặt bí danh cho cột mới bằng tên cũ.

**Lời giải**

```sql
CREATE TABLE san_pham AS SELECT * FROM products;
```

**Kết quả:**

| Count |
|---|
| 20 |

```sql
CREATE VIEW v_bang_gia AS
SELECT product_id, product_name, price
FROM san_pham;
```

✓ Lệnh chạy thành công.

```sql
ALTER TABLE san_pham RENAME COLUMN price TO gia_ban;
```

✓ Lệnh chạy thành công.

```sql
CREATE OR REPLACE VIEW v_bang_gia AS
SELECT product_id, product_name, gia_ban AS price
FROM san_pham;
```

✓ Lệnh chạy thành công.

```sql
SELECT product_name, price
FROM v_bang_gia
WHERE price > 1000
ORDER BY price DESC;
```

**Kết quả:**

| product_name | price |
|---|---|
| Điện thoại Nova 5 Pro | 8990 |
| Điện thoại Nova 5 | 5990 |
| Đồng hồ thông minh Fit | 2490 |
| Nồi chiên không dầu | 1890 |
| Tai nghe chụp tai Studio | 1290 |

Báo cáo chạy lại nguyên vẹn, với năm sản phẩm trên 1000. Nếu bạn thử chạy báo cáo ngay sau câu `ALTER TABLE`, trước khi sửa view, bạn sẽ thấy lỗi "không tìm thấy cột `price`", đúng như ở phần "Câu lệnh được xử lý như thế nào?". Thứ tự an toàn khi sửa cấu trúc một bảng là: tìm các view phụ thuộc, sửa bảng, sửa view, rồi kiểm tra lại các báo cáo, lý tưởng là trong cùng một transaction.
