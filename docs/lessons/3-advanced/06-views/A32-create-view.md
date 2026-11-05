# CREATE VIEW

*4 phút đọc*

Bộ phận kinh doanh có hơn chục báo cáo: doanh thu theo tháng, theo thành phố, theo nhân viên, theo nhóm sản phẩm… Báo cáo nào cũng bắt đầu bằng cùng một ý: chỉ tính những đơn hàng **đã giao**, vì đơn đang chờ hay đã hủy chưa phải là doanh thu. Điều kiện `status = 'delivered'` vì thế xuất hiện ở hơn chục nơi. Rồi một ngày, ban giám đốc quyết định tính cả đơn đang giao vào doanh thu. Bạn phải sửa hơn chục câu truy vấn, và chỉ cần quên một chỗ là hai báo cáo sẽ cho hai con số khác nhau.

**View** giải quyết đúng vấn đề này. Một view là một câu truy vấn được **đặt tên** và lưu trong database; sau đó, bạn dùng tên đó như dùng một bảng. Quy tắc "thế nào là doanh thu" được viết đúng một lần, ở đúng một nơi.

## Tạo view đầu tiên

View được tạo bằng `CREATE VIEW tên AS`, theo sau là một câu `SELECT`:

```sql
CREATE VIEW v_don_doanh_thu AS
SELECT order_id, customer_id, employee_id, order_date, total_amount
FROM orders
WHERE status = 'delivered';
```

✓ Lệnh chạy thành công.

Từ đây, `v_don_doanh_thu` dùng được ở mọi nơi mà một bảng dùng được trong câu `SELECT`:

```sql
SELECT COUNT(*) AS so_don, SUM(total_amount) AS doanh_thu
FROM v_don_doanh_thu;
```

**Kết quả:**

| so_don | doanh_thu |
|---|---|
| 29 | 70420 |

Kể cả trong một phép nối:

```sql
SELECT c.city, COUNT(*) AS so_don, SUM(v.total_amount) AS doanh_thu
FROM v_don_doanh_thu v
JOIN customers c ON c.customer_id = v.customer_id
GROUP BY c.city
ORDER BY doanh_thu DESC;
```

**Kết quả:**

| city | so_don | doanh_thu |
|---|---|---|
| Hà Nội | 11 | 26090 |
| TP. Hồ Chí Minh | 7 | 21410 |
| Đà Nẵng | 5 | 14200 |
| Nha Trang | 4 | 6990 |
| Cần Thơ | 1 | 990 |
| Hải Phòng | 1 | 740 |

Câu truy vấn ngắn hơn, và quan trọng hơn, nó không cần biết doanh thu được định nghĩa thế nào: điều đó đã nằm trong view. Tiền tố `v_` là một quy ước đặt tên phổ biến, giúp người đọc phân biệt ngay view với bảng.

## View không chứa dữ liệu

![View doanh_thu_thang chỉ lưu câu truy vấn trên orders và order_items, không lưu dòng; mỗi lần đọc view, câu truy vấn chạy lại trên bảng gốc nên kết quả đổi theo dữ liệu](images/advanced-32/view.svg)

Một view **không phải** là một bản sao dữ liệu. Database chỉ lưu câu truy vấn; mỗi khi bạn đọc view, câu truy vấn đó được chạy lại trên dữ liệu hiện tại. Hãy thử chuyển đơn hàng 34, đang giao, sang trạng thái đã giao, trong một transaction để có thể hoàn tác:

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE orders
SET status = 'delivered', delivered_date = DATE '2025-12-02'
WHERE order_id = 34;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT COUNT(*) AS so_don, SUM(total_amount) AS doanh_thu
FROM v_don_doanh_thu;
```

**Kết quả:**

| so_don | doanh_thu |
|---|---|
| 30 | 71020 |

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

Không ai sửa view, nhưng nó đã thấy ngay đơn hàng 34: 30 đơn thay vì 29. Sau `ROLLBACK`, nó lại thấy 29 đơn. Đây là khác biệt cốt lõi giữa một view và một bảng tạo bằng `CREATE TABLE … AS SELECT` ở bài A02: bảng là một **bức ảnh chụp** dữ liệu tại một thời điểm, còn view là một **cửa sổ** luôn nhìn vào dữ liệu hiện tại.

## Câu lệnh được xử lý như thế nào?

Khi bạn đọc một view, hệ quản trị làm gì? Hãy theo dõi câu truy vấn doanh thu theo thành phố ở trên.

**Bước 1 – Thay tên view bằng định nghĩa của nó.** Hệ quản trị viết lại câu truy vấn, đặt định nghĩa của `v_don_doanh_thu` vào đúng chỗ của nó, như một bảng dẫn xuất ở bài I22. Câu truy vấn sau là những gì hệ quản trị thực sự chạy, và nó cho đúng kết quả của câu truy vấn trên view:

**Kết quả:**

| city | so_don | doanh_thu |
|---|---|---|
| Hà Nội | 11 | 26090 |
| TP. Hồ Chí Minh | 7 | 21410 |
| Đà Nẵng | 5 | 14200 |
| Nha Trang | 4 | 6990 |
| Cần Thơ | 1 | 990 |
| Hải Phòng | 1 | 740 |

**Bước 2 – Tối ưu như mọi câu truy vấn khác.** Bộ tối ưu không đối xử đặc biệt với view: nó đẩy điều kiện của view xuống sát chỗ đọc bảng, và chỉ đọc những cột cần dùng. Trong kế hoạch thực thi, view biến mất; chỉ còn bảng `orders` với điều kiện `status = 'delivered'`:

**Kế hoạch thực thi**

```text
╭─ Order By ────────────────────────────╮
│ Order By: doanh_thu DESC              │
│ ~4 rows                               │
╰───────────────────┬───────────────────╯
╭─ Hash Group By ───┴───────────────────╮
│ Groups: #0                            │
│ Aggregates: count_star(), sum(#1)     │
│ ~4 rows                               │
╰───────────────────┬───────────────────╯
╭─ Projection ──────┴───────────────────╮
│ Projections: city, total_amount       │
│ ~10 rows                              │
╰───────────────────┬───────────────────╯
╭─ Hash Join ───────┴───────────────────╮
│ Join Type: INNER                      │
│ Conditions: customer_id = customer_id │
│ ~10 rows                              │
╰───────────────────┬───────────────────╯
                    ├──────────────────────────────────────╮
╭─ Seq Scan ────────┴───────────────────╮  ╭─ Seq Scan ────┴───────────────╮
│ Table: memory.main.customers          │  │ Table: memory.main.orders     │
│ Type: Sequential Scan                 │  │ Type: Sequential Scan         │
│ Projections: customer_id, city        │  │ Projections: customer_id,     │
│ Filters: customer_id <= 14            │  │              total_amount     │
│ ~15 rows                              │  │ Filters: status = 'delivered' │
╰───────────────────────────────────────╯  │ ~10 rows                      │
                                           ╰───────────────────────────────╯
```

Để ý rằng `employee_id` và `order_date` có trong view nhưng không được đọc, vì câu truy vấn không dùng tới chúng. Dùng view vì thế không làm câu truy vấn chậm đi: nó chỉ là một cách viết gọn hơn của cùng một câu truy vấn.

## Đặt tên cột và view dựa trên view

Mỗi cột của view phải có một tên rõ ràng. Với các cột lấy thẳng từ bảng, tên cột của bảng được dùng lại; với các biểu thức như `SUM(total_amount)`, hãy luôn đặt tên bằng `AS`, vì đó sẽ là tên mà mọi người dùng view nhìn thấy. Một view cũng có thể được xây trên một view khác:

```sql
CREATE VIEW v_doanh_thu_khach AS
SELECT customer_id,
       COUNT(*) AS so_don,
       SUM(total_amount) AS doanh_thu
FROM v_don_doanh_thu
GROUP BY customer_id;
```

✓ Lệnh chạy thành công.

```sql
SELECT customer_id, so_don, doanh_thu
FROM v_doanh_thu_khach
ORDER BY doanh_thu DESC
LIMIT 3;
```

**Kết quả:**

| customer_id | so_don | doanh_thu |
|---|---|---|
| 6 | 3 | 13540 |
| 9 | 2 | 10580 |
| 8 | 3 | 10290 |

`v_doanh_thu_khach` dựa trên `v_don_doanh_thu`, nên nó thừa hưởng định nghĩa doanh thu của view kia. Khi định nghĩa đó thay đổi, mọi view xây trên nó tự động thay đổi theo.

> **Lưu ý.** Đừng đặt `ORDER BY` trong định nghĩa view với hy vọng mọi người đọc view sẽ nhận được dữ liệu đã sắp xếp. Hãy coi một view như một bảng: các dòng không có thứ tự nào được bảo đảm, và người dùng view tự sắp xếp khi cần, như ở câu truy vấn trên. SQL Server còn không cho phép `ORDER BY` trong view, trừ vài trường hợp đặc biệt.

## Sửa và xóa view

Để thay đổi định nghĩa của một view, dùng `CREATE OR REPLACE VIEW`. Chẳng hạn, thêm cột phương thức thanh toán vào `v_don_doanh_thu`:

```sql
CREATE OR REPLACE VIEW v_don_doanh_thu AS
SELECT order_id, customer_id, employee_id, order_date, total_amount,
       payment_method
FROM orders
WHERE status = 'delivered';
```

✓ Lệnh chạy thành công.

Một view không còn dùng nữa thì xóa bằng `DROP VIEW`; cũng như với bảng, `DROP VIEW IF EXISTS` không báo lỗi khi view không tồn tại:

```sql
CREATE VIEW v_thu AS SELECT order_id FROM orders;
```

✓ Lệnh chạy thành công.

```sql
DROP VIEW IF EXISTS v_thu;
```

✓ Lệnh chạy thành công.

Xóa một view không bao giờ xóa dữ liệu: view không có dữ liệu nào để xóa.

> **Trên các hệ khác.** `CREATE VIEW` và `DROP VIEW` viết giống nhau ở mọi hệ phổ biến. `CREATE OR REPLACE VIEW` có trên PostgreSQL, MySQL và Oracle; SQL Server dùng `CREATE OR ALTER VIEW`. PostgreSQL chỉ cho `CREATE OR REPLACE` khi các cột cũ giữ nguyên tên và kiểu, và cột mới được thêm vào cuối, như ở ví dụ trên; muốn thay đổi nhiều hơn, bạn phải xóa view rồi tạo lại.

## Kết luận

View cho phép viết một câu truy vấn một lần và dùng lại ở mọi nơi:

- `CREATE VIEW tên AS SELECT …` lưu một câu truy vấn dưới một cái tên; sau đó, view được dùng như một bảng trong `SELECT`;
- view không chứa dữ liệu: mỗi lần đọc, câu truy vấn của nó chạy lại trên dữ liệu hiện tại;
- khi chạy, hệ quản trị thay view bằng định nghĩa của nó rồi tối ưu như mọi câu truy vấn khác, nên dùng view không làm chậm câu truy vấn;
- hãy đặt tên rõ ràng cho mọi cột của view, nhất là các biểu thức; đừng dựa vào `ORDER BY` trong view;
- view có thể xây trên view khác, và thừa hưởng định nghĩa của nó;
- `CREATE OR REPLACE VIEW` thay đổi định nghĩa; `DROP VIEW` xóa view mà không đụng tới dữ liệu.

## Quiz

### Câu 1

Một view lưu gì trong database?

- A. Một bản sao kết quả tại thời điểm tạo view
- B. Câu truy vấn định nghĩa nó; kết quả được tính lại mỗi khi view được đọc
- C. Một index trên các bảng mà nó dùng
- D. Không lưu gì cả; view mất đi khi đóng phiên làm việc

**Đáp án: B.** Vì vậy view luôn phản ánh dữ liệu hiện tại.

### Câu 2

View `v_don_doanh_thu` được tạo khi có 29 đơn đã giao. Sau đó, một đơn khác chuyển sang trạng thái đã giao. `SELECT COUNT(*) FROM v_don_doanh_thu` trả về bao nhiêu?

- A. 29, vì view được tạo khi có 29 đơn
- B. 30
- C. Báo lỗi, vì view cần được tạo lại
- D. 0

**Đáp án: B.** View chạy lại câu truy vấn của nó trên dữ liệu hiện tại. Một bảng tạo bằng `CREATE TABLE … AS SELECT` thì vẫn chỉ có 29 dòng.

### Câu 3

Bạn muốn **thêm** một cột vào view `v_don_doanh_thu` đã có. Câu lệnh nào phù hợp?

- A. `ALTER TABLE v_don_doanh_thu ADD COLUMN payment_method VARCHAR;`
- B. `CREATE OR REPLACE VIEW v_don_doanh_thu AS SELECT …, payment_method FROM orders WHERE status = 'delivered';`
- C. `INSERT INTO v_don_doanh_thu (payment_method) …`
- D. `UPDATE v_don_doanh_thu SET payment_method = …`

**Đáp án: B.** Các cột của view đến từ câu `SELECT` định nghĩa nó, nên muốn thêm cột thì phải viết lại câu `SELECT` đó.

### Câu 4

Vì sao dùng view thường **không** làm câu truy vấn chậm hơn so với viết thẳng câu truy vấn gốc?

- A. Vì view được lưu sẵn kết quả
- B. Vì hệ quản trị thay view bằng định nghĩa của nó, rồi tối ưu cả câu truy vấn như bình thường
- C. Vì view luôn có index
- D. Vì view chỉ đọc 10 dòng đầu

**Đáp án: B.** Trong kế hoạch thực thi, view biến mất, chỉ còn các bảng gốc.

### Câu 5

Lợi ích lớn nhất của việc đặt quy tắc "doanh thu chỉ tính đơn đã giao" vào một view là gì?

- A. Báo cáo chạy nhanh hơn
- B. Quy tắc được viết ở đúng một nơi; khi nó thay đổi, chỉ cần sửa view, và mọi báo cáo dùng view đều thay đổi theo
- C. Dữ liệu được bảo vệ khỏi việc bị xóa
- D. Không cần dùng `WHERE` nữa

**Đáp án: B.** Đây là lý do chính để dùng view: một định nghĩa duy nhất cho mọi người.

## Thực hành

### Bài 1. Danh bạ khách hàng sạch

Dữ liệu khách hàng có tên thừa khoảng trắng và email lúc hoa lúc thường. Thay vì bắt mọi báo cáo tự làm sạch, hãy tạo view `v_danh_ba_khach` gồm: `customer_id`, `ho_ten` (họ tên đã bỏ khoảng trắng ở hai đầu), `email` (đã chuẩn hóa thành chữ thường, không khoảng trắng ở hai đầu), `phone`, `city`. Sau đó, dùng view để liệt kê khách hàng ở Hà Nội.

Gợi ý: các biểu thức trong view cần tên cột rõ ràng bằng `AS`.

**Lời giải**

```sql
CREATE VIEW v_danh_ba_khach AS
SELECT customer_id,
       TRIM(full_name) AS ho_ten,
       LOWER(TRIM(email)) AS email,
       phone,
       city
FROM customers;
```

✓ Lệnh chạy thành công.

```sql
SELECT customer_id, ho_ten, email, phone
FROM v_danh_ba_khach
WHERE city = 'Hà Nội'
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | ho_ten | email | phone |
|---|---|---|---|
| 1 | Nguyễn Văn An | an.nguyen@mail.vn | 0901234567 |
| 4 | PHẠM THỊ DUNG | dung.pham@mail.vn | 0987654321 |
| 8 | Bùi Thị Hạnh | hanh.bui@mail.vn | 0934567812 |
| 12 | Trương Thị Ngân | ngan.truong@mail.vn | 0956781234 |
| 15 | Lâm Văn Sơn | son.lam@mail.vn | 0989012345 |

Email của Phạm Thị Dung, vốn được lưu là `'Dung.Pham@Mail.vn'`, giờ hiện ra ở dạng chữ thường, mà dữ liệu gốc không hề bị sửa. Lưu ý rằng view chỉ làm sạch những gì hàm có thể làm: tên viết hoa toàn bộ như "PHẠM THỊ DUNG" vẫn giữ nguyên. Còn nếu muốn sửa tận gốc, cách đúng vẫn là làm sạch dữ liệu và thêm ràng buộc, như ở chương trước.

### Bài 2. Doanh thu theo tháng

Tạo view `v_doanh_thu_thang` dựa trên `v_don_doanh_thu`, gồm các cột `nam`, `thang`, `so_don`, `doanh_thu`. Dùng nó để xem doanh thu các tháng của năm 2025, sắp theo tháng.

Gợi ý: `EXTRACT(YEAR FROM …)` và `EXTRACT(MONTH FROM …)`; trong `GROUP BY`, viết lại đầy đủ các biểu thức.

**Lời giải**

```sql
CREATE VIEW v_doanh_thu_thang AS
SELECT EXTRACT(YEAR FROM order_date) AS nam,
       EXTRACT(MONTH FROM order_date) AS thang,
       COUNT(*) AS so_don,
       SUM(total_amount) AS doanh_thu
FROM v_don_doanh_thu
GROUP BY EXTRACT(YEAR FROM order_date), EXTRACT(MONTH FROM order_date);
```

✓ Lệnh chạy thành công.

```sql
SELECT nam, thang, so_don, doanh_thu
FROM v_doanh_thu_thang
WHERE nam = 2025
ORDER BY thang;
```

**Kết quả:**

| nam | thang | so_don | doanh_thu |
|---|---|---|---|
| 2025 | 1 | 2 | 2190 |
| 2025 | 2 | 1 | 640 |
| 2025 | 4 | 1 | 1890 |
| 2025 | 5 | 2 | 1580 |
| 2025 | 6 | 1 | 1190 |
| 2025 | 7 | 1 | 5990 |
| 2025 | 8 | 1 | 470 |
| 2025 | 9 | 1 | 590 |
| 2025 | 10 | 1 | 9110 |
| 2025 | 11 | 2 | 4820 |

Năm 2025 có 10 tháng có doanh thu; tháng 3 và tháng 12 không có đơn nào đã giao. Nếu báo cáo cần đủ 12 tháng, bạn có thể nối view với bảng lịch `months` như ở bài I36.

### Bài 3. Quy tắc thay đổi

Ban giám đốc quyết định tính cả những đơn **đang giao** (`'shipping'`) vào doanh thu. Hãy sửa đúng một view để áp dụng quy tắc mới, rồi xem lại doanh thu tháng 11 và tháng 12 năm 2025 qua `v_doanh_thu_thang`, mà không sửa view đó.

Gợi ý: `v_doanh_thu_thang` dựa trên `v_don_doanh_thu`. Giữ nguyên các cột cũ của view khi viết lại.

**Lời giải**

```sql
CREATE OR REPLACE VIEW v_don_doanh_thu AS
SELECT order_id, customer_id, employee_id, order_date, total_amount,
       payment_method
FROM orders
WHERE status IN ('delivered', 'shipping');
```

✓ Lệnh chạy thành công.

```sql
SELECT nam, thang, so_don, doanh_thu
FROM v_doanh_thu_thang
WHERE nam = 2025 AND thang >= 11
ORDER BY thang;
```

**Kết quả:**

| nam | thang | so_don | doanh_thu |
|---|---|---|---|
| 2025 | 11 | 3 | 5420 |
| 2025 | 12 | 1 | 5990 |

Tháng 11 giờ có 3 đơn với doanh thu 5420, thay vì 2 đơn và 4820; tháng 12 lần đầu có doanh thu, 5990, từ đơn hàng 35 đang được giao. Bạn chỉ sửa một view, nhưng `v_doanh_thu_thang`, `v_doanh_thu_khach` và mọi báo cáo khác dựa trên `v_don_doanh_thu` đều đã áp dụng quy tắc mới. Đó chính là lời hứa ở đầu bài: một quy tắc, một nơi.
