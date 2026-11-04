# Viết truy vấn hiệu quả

*6 phút đọc*

Một câu truy vấn chậm hiếm khi chậm vì hệ quản trị yếu. Thường thì nó chậm vì nó **đòi làm nhiều việc hơn cần thiết**: đọc những cột không dùng tới, mang theo những dòng sẽ bị bỏ đi, hay tạo ra hàng nghìn dòng trung gian chỉ để gộp lại thành vài dòng. Bộ tối ưu sửa được một phần những thói quen xấu đó, nhưng không phải tất cả, và không phải hệ nào cũng sửa giỏi như nhau.

Bài này giới thiệu bốn thói quen giúp câu truy vấn nhẹ hơn trên mọi hệ quản trị: chỉ lấy những cột cần, lọc càng sớm càng tốt, tránh nhân dòng, và viết điều kiện trên cột gốc. Mỗi thói quen được kiểm chứng bằng kế hoạch thực thi hoặc bằng số dòng thật.

## Chỉ lấy những cột cần

Trang "Lịch sử mua hàng" chỉ hiển thị mã đơn và tổng tiền, nhưng câu truy vấn lại được viết với `SELECT *`:

```sql
EXPLAIN
SELECT *
FROM orders
WHERE customer_id = 4;
```

**Kế hoạch thực thi**

```text
╭─ Projection ─────────────────╮
│ Projections: order_id,       │
│              customer_id,    │
│              employee_id,    │
│              order_date,     │
│              delivered_date, │
│              status,         │
│              payment_method, │
│              total_amount    │
│ ~4 rows                      │
╰───────────────┬──────────────╯
╭─ Seq Scan ────┴──────────────╮
│ Table: memory.main.orders    │
│ Type: Sequential Scan        │
│ Projections: customer_id,    │
│              order_id,       │
│              employee_id,    │
│              order_date,     │
│              delivered_date, │
│              status,         │
│              payment_method, │
│              total_amount    │
│ Filters: customer_id = 4     │
│ ~4 rows                      │
╰──────────────────────────────╯
```

Hộp đọc bảng phải lấy cả tám cột. So sánh với câu truy vấn chỉ chọn đúng hai cột cần dùng:

```sql
EXPLAIN
SELECT order_id, total_amount
FROM orders
WHERE customer_id = 4;
```

**Kế hoạch thực thi**

```text
╭─ Seq Scan ─────────────────╮
│ Table: memory.main.orders  │
│ Type: Sequential Scan      │
│ Projections: order_id,     │
│              total_amount  │
│ Filters: customer_id = 4   │
│ ~4 rows                    │
╰────────────────────────────╯
```

Giờ `Projections` chỉ còn hai cột. Với một hệ lưu theo cột như môi trường học, điều này nghĩa là sáu cột còn lại **không hề được đọc**. Với một hệ lưu theo dòng, dữ liệu vẫn được đọc theo từng dòng, nhưng ít cột hơn vẫn nghĩa là ít dữ liệu phải giữ trong bộ nhớ và gửi qua mạng tới ứng dụng; và nếu mọi cột cần dùng đều nằm sẵn trong một index, hệ quản trị có thể trả lời chỉ bằng index, không cần chạm vào bảng. Ngoài ra, như bạn đã thấy với `INSERT` ở bài A07, liệt kê cột còn giúp câu lệnh không bị ảnh hưởng khi bảng có thêm cột.

`SELECT *` vẫn rất tiện khi bạn **khám phá** một bảng lạ. Nhưng trong một báo cáo hay trong mã nguồn ứng dụng, hãy liệt kê đúng những cột bạn dùng.

## Lọc càng sớm càng tốt

Mỗi dòng bị loại sớm là một dòng mà các thao tác phía sau, như nối, gộp nhóm, sắp xếp, không phải xử lý. Quy tắc đơn giản nhất: điều kiện trên **từng dòng** đặt trong `WHERE`, chỉ điều kiện trên **kết quả gộp** mới đặt trong `HAVING`. Hãy xem câu truy vấn đếm khách hàng ở Hà Nội, viết theo hai cách:

```sql
EXPLAIN
SELECT city, COUNT(*) AS so_khach
FROM customers
GROUP BY city
HAVING city = 'Hà Nội';
```

**Kế hoạch thực thi**

```text
╭─ Hash Group By ──────────────╮
│ Groups: #0                   │
│ Aggregates: count_star()     │
│ ~2 rows                      │
╰───────────────┬──────────────╯
╭─ Projection ──┴──────────────╮
│ Projections: city            │
│ ~3 rows                      │
╰───────────────┬──────────────╯
╭─ Seq Scan ────┴──────────────╮
│ Table: memory.main.customers │
│ Type: Sequential Scan        │
│ Projections: city            │
│ Filters: city = 'Hà Nội'     │
│ ~3 rows                      │
╰──────────────────────────────╯
```

```sql
EXPLAIN
SELECT city, COUNT(*) AS so_khach
FROM customers
WHERE city = 'Hà Nội'
GROUP BY city;
```

**Kế hoạch thực thi**

```text
╭─ Hash Group By ──────────────╮
│ Groups: #0                   │
│ Aggregates: count_star()     │
│ ~2 rows                      │
╰───────────────┬──────────────╯
╭─ Projection ──┴──────────────╮
│ Projections: city            │
│ ~3 rows                      │
╰───────────────┬──────────────╯
╭─ Seq Scan ────┴──────────────╮
│ Table: memory.main.customers │
│ Type: Sequential Scan        │
│ Projections: city            │
│ Filters: city = 'Hà Nội'     │
│ ~3 rows                      │
╰──────────────────────────────╯
```

Hai kế hoạch giống hệt nhau: trong cả hai, điều kiện `city = 'Hà Nội'` được áp dụng ngay lúc đọc bảng. Bộ tối ưu của môi trường học đã tự nhận ra rằng điều kiện trong `HAVING` thực ra chỉ là một điều kiện trên từng dòng, và đẩy nó xuống. Các bộ tối ưu hiện đại làm được nhiều việc như vậy, nhưng không phải với mọi câu truy vấn, và không phải hệ nào cũng giỏi như nhau. Viết điều kiện ở đúng chỗ ngay từ đầu vừa rõ nghĩa hơn, vừa không phải trông chờ vào sự thông minh của bộ tối ưu.

## Tránh nhân dòng

Ở bài I09, bạn đã gặp cái bẫy nhân dòng: nối một bảng với **hai** bảng con cùng lúc làm các dòng con nhân chéo với nhau. Cái bẫy này vừa cho kết quả sai, vừa làm câu truy vấn nặng hơn rất nhiều. Câu truy vấn sau muốn tính số lượng đã bán và số đánh giá của mỗi sản phẩm:

```sql
SELECT p.product_name,
       SUM(oi.quantity) AS da_ban,
       COUNT(r.review_id) AS so_danh_gia
FROM products p
JOIN order_items oi ON oi.product_id = p.product_id
JOIN reviews r ON r.product_id = p.product_id
GROUP BY p.product_id, p.product_name
ORDER BY p.product_id;
```

**Kết quả:**

| product_name | da_ban | so_danh_gia |
|---|---|---|
| Áo thun nam basic | 18 | 10 |
| Áo sơ mi nữ | 5 | 4 |
| Quần jean nam | 10 | 8 |
| Điện thoại Nova 5 | 15 | 15 |
| Điện thoại Nova 5 Pro | 3 | 3 |
| Tai nghe Bluetooth Q2 | 18 | 15 |
| Nồi chiên không dầu | 12 | 12 |
| Bộ dao nhà bếp | 2 | 2 |
| Máy xay sinh tố | 8 | 8 |
| Tai nghe chụp tai Studio | 3 | 3 |
| Ốp lưng điện thoại | 5 | 4 |

Các con số trông hợp lý, nhưng đều sai. Hãy xem chuyện gì xảy ra với một sản phẩm.

## Câu lệnh được xử lý như thế nào?

**Bước 1 – Các dòng hàng của tai nghe Bluetooth Q2.** Sản phẩm 8 có mặt trong 5 dòng hàng, tổng cộng 6 chiếc.

**Kết quả:**

| order_id | quantity |
|---|---|
| 5 | 2 |
| 9 | 1 |
| 17 | 1 |
| 25 | 1 |
| 32 | 1 |

**Bước 2 – Các đánh giá của nó.** Sản phẩm này có 3 đánh giá.

**Kết quả:**

| review_id | rating |
|---|---|
| 6 | 4 |
| 7 | 2 |
| 8 | 5 |

**Bước 3 – Nối cả ba bảng.** Mỗi dòng hàng được ghép với **mỗi** đánh giá, vì cả hai chỉ cùng khớp với sản phẩm 8, chứ không khớp với nhau: 5 × 3 = 15 dòng.

**Kết quả:**

| order_id | quantity | review_id | rating |
|---|---|---|---|
| 5 | 2 | 6 | 4 |
| 5 | 2 | 7 | 2 |
| 5 | 2 | 8 | 5 |
| 9 | 1 | 6 | 4 |
| 9 | 1 | 7 | 2 |
| 9 | 1 | 8 | 5 |

*… và 9 dòng nữa*

**Bước 4 – Gộp nhóm.** Trên 15 dòng đó, `SUM(oi.quantity)` cộng mỗi dòng hàng ba lần, ra 18 thay vì 6, và `COUNT(r.review_id)` đếm mỗi đánh giá năm lần, ra 15 thay vì 3.

**Kết quả:**

| da_ban | so_danh_gia |
|---|---|
| 18 | 15 |

Với cả bảng, phép nối tạo ra 84 dòng trung gian, chỉ để gộp lại thành 11 dòng kết quả. Trên dữ liệu thật, khi mỗi sản phẩm có hàng nghìn dòng hàng và hàng trăm đánh giá, số dòng trung gian là hàng triệu.

Cách sửa là **gộp trước, nối sau**: tính riêng số lượng đã bán và số đánh giá của từng sản phẩm, mỗi thứ một dòng một sản phẩm, rồi mới nối:

```sql
WITH ban AS (
    SELECT product_id, SUM(quantity) AS da_ban
    FROM order_items
    GROUP BY product_id
),
danh_gia AS (
    SELECT product_id, COUNT(*) AS so_danh_gia
    FROM reviews
    GROUP BY product_id
)
SELECT p.product_name, b.da_ban, d.so_danh_gia
FROM products p
JOIN ban b ON b.product_id = p.product_id
JOIN danh_gia d ON d.product_id = p.product_id
ORDER BY p.product_id;
```

**Kết quả:**

| product_name | da_ban | so_danh_gia |
|---|---|---|
| Áo thun nam basic | 9 | 2 |
| Áo sơ mi nữ | 5 | 1 |
| Quần jean nam | 5 | 2 |
| Điện thoại Nova 5 | 5 | 3 |
| Điện thoại Nova 5 Pro | 3 | 1 |
| Tai nghe Bluetooth Q2 | 6 | 3 |
| Nồi chiên không dầu | 4 | 3 |
| Bộ dao nhà bếp | 2 | 1 |
| Máy xay sinh tố | 4 | 2 |
| Tai nghe chụp tai Studio | 3 | 1 |
| Ốp lưng điện thoại | 5 | 1 |

Tai nghe Bluetooth Q2 giờ có đúng 6 chiếc đã bán và 3 đánh giá. Mỗi phép nối chỉ còn ghép những bảng nhỏ, mỗi bảng tối đa một dòng cho một sản phẩm, nên không còn dòng nào bị nhân lên. Câu truy vấn vừa đúng hơn, vừa nhẹ hơn.

## Viết điều kiện trên cột gốc

Một index trên `order_date` sắp xếp các đơn theo ngày đặt. Nó trả lời rất nhanh câu hỏi "những đơn nào có ngày đặt từ 01/12/2025 đến trước 01/01/2026", vì các ngày đó nằm liền nhau trong index. Nhưng với điều kiện `EXTRACT(MONTH FROM order_date) = 12`, hệ quản trị phải tính tháng của **từng** dòng rồi mới so sánh, vì index không lưu sẵn tháng; trên hầu hết các hệ cho ứng dụng, index trên `order_date` trở nên vô dụng, và câu truy vấn quay về quét toàn bảng. Quy tắc chung: khi có thể, **để cột đứng một mình** ở một vế của phép so sánh, và đưa mọi phép tính sang vế còn lại.

| Bọc cột trong biểu thức | Viết lại trên cột gốc |
|---|---|
| `EXTRACT(YEAR FROM order_date) = 2025` | `order_date >= DATE '2025-01-01' AND order_date < DATE '2026-01-01'` |
| `price * 1000 > 5000000` | `price > 5000` |
| `CAST(order_date AS VARCHAR) LIKE '2025-12-%'` | `order_date >= DATE '2025-12-01' AND order_date < DATE '2026-01-01'` |
| `LOWER(email) = 'an.nguyen@mail.vn'` | lưu email đã chuẩn hóa, như ở bài A21, rồi so sánh trực tiếp |

Hai cách viết luôn cho cùng kết quả; chỉ có công sức của hệ quản trị là khác:

```sql
SELECT COUNT(*) AS don_2025
FROM orders
WHERE order_date >= DATE '2025-01-01' AND order_date < DATE '2026-01-01';
```

**Kết quả:**

| don_2025 |
|---|
| 20 |

Có những điều kiện không có cách viết lại đơn giản. `product_name LIKE 'Tai nghe%'`, với mẫu bắt đầu bằng chữ cố định, vẫn dùng được index trên `product_name` ở nhiều hệ, vì các tên bắt đầu bằng "Tai nghe" nằm liền nhau trong index; còn `LIKE '%tai nghe%'` thì không, vì phần đầu của tên có thể là bất cứ gì. Tìm kiếm kiểu đó trên bảng lớn cần đến những công cụ tìm kiếm toàn văn (*full-text search*), nằm ngoài phạm vi khóa học.

Môi trường học không dựa nhiều vào index, và đủ thông minh để xử lý tốt nhiều hàm ngày tháng. Nhưng không phải mọi biểu thức: bài A31 sẽ cho thấy một cách viết buộc cả môi trường học phải đọc toàn bộ dữ liệu, trong khi cách viết trên cột gốc chỉ cần đọc một phần.

> **Trên các hệ khác.** PostgreSQL cho phép tạo index trên một **biểu thức**, chẳng hạn `CREATE INDEX idx_email_thuong ON customers (LOWER(email));`, để điều kiện `LOWER(email) = …` dùng được index. MySQL 8 có *functional index* với ý tưởng tương tự, còn SQL Server dùng cột tính toán (*computed column*) có index. Đây là lối thoát khi bạn không thể thay đổi cách viết điều kiện, nhưng mỗi index như vậy vẫn có cái giá của nó.

## Kết luận

Câu truy vấn nhanh nhất là câu truy vấn không làm việc thừa:

- chỉ chọn những cột cần dùng: hệ lưu theo cột đọc ít dữ liệu hơn, hệ lưu theo dòng gửi ít dữ liệu hơn; dành `SELECT *` cho lúc khám phá;
- lọc càng sớm càng tốt: điều kiện trên từng dòng đặt trong `WHERE`, chỉ điều kiện trên kết quả gộp mới đặt trong `HAVING`;
- tránh nhân dòng: khi cần tổng hợp từ nhiều bảng con, hãy **gộp trước, nối sau**, vừa đúng vừa nhẹ;
- để cột đứng một mình trong điều kiện, đưa phép tính sang vế bên kia, để index và các cơ chế bỏ qua dữ liệu dùng được;
- bộ tối ưu sửa được một số thói quen xấu, nhưng đừng trông chờ vào nó; hãy kiểm tra bằng `EXPLAIN`.

## Quiz

### Câu 1

Trên một hệ lưu theo cột, vì sao `SELECT order_id, total_amount FROM orders` thường nhanh hơn `SELECT * FROM orders`?

- A. Vì nó trả về ít dòng hơn
- B. Vì hệ chỉ phải đọc hai cột thay vì mọi cột
- C. Vì `SELECT *` luôn bỏ qua index
- D. Vì `*` phải được dịch ra tên cột

**Đáp án: B.** Số dòng như nhau; khác biệt nằm ở lượng dữ liệu phải đọc.

### Câu 2

Câu truy vấn nào đặt điều kiện ở đúng chỗ?

- A. `SELECT status, COUNT(*) FROM orders GROUP BY status HAVING status <> 'cancelled';`
- B. `SELECT status, COUNT(*) FROM orders WHERE status <> 'cancelled' GROUP BY status;`
- C. `SELECT status, COUNT(*) FROM orders WHERE COUNT(*) > 5 GROUP BY status;`
- D. `SELECT status, COUNT(*) FROM orders GROUP BY status WHERE status <> 'cancelled';`

**Đáp án: B.** `status <> 'cancelled'` là điều kiện trên từng dòng, nên thuộc về `WHERE`. A cho cùng kết quả nhưng lọc sau khi gộp; C và D báo lỗi.

### Câu 3

Một khách có 4 đơn hàng và 5 đánh giá. Nối `customers` với cả `orders` lẫn `reviews` theo `customer_id`, khách này tạo ra bao nhiêu dòng trung gian?

- A. 4
- B. 5
- C. 9
- D. 20

**Đáp án: D.** Mỗi đơn hàng được ghép với mỗi đánh giá: 4 × 5. `COUNT(o.order_id)` khi đó sẽ ra 20 thay vì 4.

### Câu 4

Cách viết nào giúp một index trên `order_date` được sử dụng?

- A. `WHERE EXTRACT(MONTH FROM order_date) = 12 AND EXTRACT(YEAR FROM order_date) = 2025`
- B. `WHERE CAST(order_date AS VARCHAR) LIKE '2025-12-%'`
- C. `WHERE order_date >= DATE '2025-12-01' AND order_date < DATE '2026-01-01'`
- D. Cả ba như nhau

**Đáp án: C.** Chỉ C để cột `order_date` đứng một mình, nên index sắp xếp theo ngày dùng được ngay.

### Câu 5

Cách viết lại nào **sai** về kết quả?

- A. `price * 1000 > 5000000` thành `price > 5000`
- B. `total_amount + 100 >= 600` thành `total_amount >= 500`
- C. `EXTRACT(YEAR FROM hire_date) < 2020` thành `hire_date < DATE '2020-01-01'`
- D. `EXTRACT(YEAR FROM hire_date) = 2020` thành `hire_date = DATE '2020-01-01'`

**Đáp án: D.** Năm 2020 là cả một khoảng ngày, nên phải viết `hire_date >= DATE '2020-01-01' AND hire_date < DATE '2021-01-01'`. Viết lại điều kiện phải giữ nguyên kết quả.

## Thực hành

### Bài 1. Bớt cột cho một màn hình theo dõi

Màn hình theo dõi vận chuyển chỉ hiển thị mã đơn, mã khách và ngày đặt của các đơn đang giao, nhưng câu truy vấn hiện tại là `SELECT * FROM orders WHERE status = 'shipping';`. Hãy viết lại câu truy vấn, và dùng `EXPLAIN` để xác nhận rằng hệ quản trị chỉ còn đọc những cột cần thiết.

Gợi ý: cột dùng trong `WHERE` vẫn phải được đọc, dù không được hiển thị; trong kế hoạch, hãy nhìn cả `Projections` lẫn `Filters`.

**Lời giải**

```sql
SELECT order_id, customer_id, order_date
FROM orders
WHERE status = 'shipping'
ORDER BY order_id;
```

**Kết quả:**

| order_id | customer_id | order_date |
|---|---|---|
| 34 | 3 | 2025-11-28 |
| 35 | 10 | 2025-12-05 |

```sql
EXPLAIN
SELECT order_id, customer_id, order_date
FROM orders
WHERE status = 'shipping'
ORDER BY order_id;
```

**Kế hoạch thực thi**

```text
╭─ Order By ───────────────────╮
│ Order By: order_id ASC       │
│ ~10 rows                     │
╰───────────────┬──────────────╯
╭─ Seq Scan ────┴──────────────╮
│ Table: memory.main.orders    │
│ Type: Sequential Scan        │
│ Projections: order_id,       │
│              customer_id,    │
│              order_date      │
│ Filters: status = 'shipping' │
│ ~10 rows                     │
╰──────────────────────────────╯
```

`Projections` chỉ còn ba cột được hiển thị, còn cột `status` xuất hiện trong `Filters`: nó vẫn được đọc, nhưng chỉ để lọc. Bốn cột còn lại không bị chạm tới. Với hai đơn đang giao, khác biệt này không đáng kể, nhưng thói quen thì đáng giá: trên một bảng có vài chục cột, trong đó có những cột văn bản dài như ghi chú hay địa chỉ, nó có thể giảm lượng dữ liệu phải đọc đi nhiều lần.

### Bài 2. Viết lại điều kiện ngày tháng

Câu truy vấn sau đếm các đơn hàng của tháng 12 năm 2025:

```sql
SELECT COUNT(*) AS don_thang_12
FROM orders
WHERE EXTRACT(YEAR FROM order_date) = 2025
  AND EXTRACT(MONTH FROM order_date) = 12;
```

Hãy viết lại điều kiện để cột `order_date` đứng một mình, rồi chạy cả hai cách để chắc chắn rằng kết quả không đổi.

Gợi ý: "tháng 12/2025" là mọi ngày từ 01/12/2025, cho tới **trước** 01/01/2026.

**Lời giải**

```sql
SELECT COUNT(*) AS don_thang_12
FROM orders
WHERE order_date >= DATE '2025-12-01'
  AND order_date < DATE '2026-01-01';
```

**Kết quả:**

| don_thang_12 |
|---|
| 4 |

```sql
SELECT COUNT(*) AS don_thang_12
FROM orders
WHERE EXTRACT(YEAR FROM order_date) = 2025
  AND EXTRACT(MONTH FROM order_date) = 12;
```

**Kết quả:**

| don_thang_12 |
|---|
| 4 |

Cả hai cách đều đếm được 4 đơn. Dùng `<` với ngày đầu tháng sau, thay vì `<= DATE '2025-12-31'`, là một thói quen an toàn: nếu một ngày cột này đổi sang kiểu có cả giờ phút, như `TIMESTAMP`, cách viết `<=` sẽ bỏ sót mọi đơn được đặt sau 0 giờ ngày 31/12.

### Bài 3. Sửa một báo cáo bị nhân dòng

Báo cáo sau muốn cho biết số đơn hàng và số đánh giá của mỗi khách:

```sql
SELECT c.customer_id, c.full_name,
       COUNT(o.order_id) AS so_don,
       COUNT(r.review_id) AS so_danh_gia
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN reviews r ON r.customer_id = c.customer_id
GROUP BY c.customer_id, c.full_name
ORDER BY c.customer_id;
```

Hãy giải thích vì sao Nguyễn Văn An được ghi 15 đơn và 15 đánh giá, rồi viết lại báo cáo theo cách gộp trước, nối sau. Báo cáo mới cần có cả những khách đã đặt hàng nhưng chưa đánh giá, với số đánh giá là 0.

Gợi ý: hai CTE, mỗi CTE một dòng cho một khách; `LEFT JOIN` và `COALESCE` cho những khách chưa có đánh giá.

**Lời giải**

Nguyễn Văn An có 5 đơn và 3 đánh giá. Phép nối ghép mỗi đơn với mỗi đánh giá, tạo ra 5 × 3 = 15 dòng, nên cả hai phép đếm đều ra 15. Ngoài ra, vì dùng `JOIN` với `reviews`, những khách chưa đánh giá bị loại hẳn khỏi báo cáo.

```sql
WITH don AS (
    SELECT customer_id, COUNT(*) AS so_don
    FROM orders
    GROUP BY customer_id
),
danh_gia AS (
    SELECT customer_id, COUNT(*) AS so_danh_gia
    FROM reviews
    GROUP BY customer_id
)
SELECT c.customer_id, c.full_name, d.so_don,
       COALESCE(g.so_danh_gia, 0) AS so_danh_gia
FROM customers c
JOIN don d ON d.customer_id = c.customer_id
LEFT JOIN danh_gia g ON g.customer_id = c.customer_id
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name | so_don | so_danh_gia |
|---|---|---|---|
| 1 | Nguyễn Văn An | 5 | 3 |
| 2 | trần thị bình | 4 | 3 |
| 3 |   Lê Văn Cường | 4 | 2 |
| 4 | PHẠM THỊ DUNG  | 4 | 4 |
| 5 | Hoàng  Minh Đức | 3 | 1 |
| 6 | Vũ Thị Em | 4 | 2 |
| 7 | Đỗ Văn Giang | 3 | 1 |
| 8 | Bùi Thị Hạnh | 3 | 2 |
| 9 | Ngô Quốc Khánh | 3 | 1 |
| 10 | Dương Thị Lan | 3 | 1 |
| 14 | Kiều Thị Quyên | 2 | 0 |

Báo cáo mới có 11 khách: Nguyễn Văn An với đúng 5 đơn và 3 đánh giá, và Kiều Thị Quyên, người có 2 đơn nhưng chưa đánh giá lần nào, xuất hiện với số đánh giá là 0. Phép nối giờ chỉ ghép những bảng có tối đa một dòng cho mỗi khách, nên số dòng trung gian không bao giờ vượt quá số khách.
