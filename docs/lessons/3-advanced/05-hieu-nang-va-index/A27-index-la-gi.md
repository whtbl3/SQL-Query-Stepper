# Index: tra cứu nhanh và cái giá của nó

*6 phút đọc*

Tổng đài chăm sóc khách hàng của cửa hàng nhận một cuộc gọi. Việc đầu tiên nhân viên làm là tra xem số điện thoại gọi đến thuộc về khách nào:

```sql
SELECT customer_id, full_name, city
FROM customers
WHERE phone = '0967812345';
```

**Kết quả:**

| customer_id | full_name | city |
|---|---|---|
| 13 | Hồ Văn Phát | Cần Thơ |

Với 15 khách hàng, kết quả hiện ra tức thì. Nhưng hãy hình dung cửa hàng có 10 triệu khách, và tổng đài nhận hàng nghìn cuộc gọi mỗi giờ. Để trả lời câu hỏi trên, hệ quản trị sẽ phải làm gì? Bài này giới thiệu **index** (chỉ mục), công cụ quan trọng nhất để tra cứu nhanh trong một bảng lớn, cùng cái giá mà bạn phải trả cho nó. Đây là bài khái niệm: các câu lệnh đều chạy được, nhưng bạn sẽ không đo được tốc độ trên những bảng nhỏ của cửa hàng.

## Quét toàn bảng

Không có sự trợ giúp nào, cách duy nhất để tìm những khách có số điện thoại `'0967812345'` là đọc **từng dòng** của bảng `customers` và so sánh. Kể cả khi đã tìm thấy một khách khớp, hệ quản trị vẫn phải đọc tiếp tới dòng cuối, vì không có gì bảo đảm rằng không còn khách nào khác dùng cùng số đó. Cách làm này gọi là **quét toàn bảng** (*full table scan*).

Quét toàn bảng không có gì sai: nó đơn giản, và với bảng nhỏ thì rất nhanh. Vấn đề chỉ xuất hiện khi bảng lớn: thời gian quét tăng theo số dòng. Bảng lớn gấp 1000 lần, thời gian quét cũng gấp khoảng 1000 lần, dù kết quả vẫn chỉ là một dòng.

## Index: một bản sao đã sắp xếp

![Không có index, WHERE price = 650 phải kiểm tra cả 20 dòng; có index trên price, các giá đã sắp xếp nên tìm thẳng tới 650 rồi tới dòng đó; cái giá là mỗi lần ghi phải sửa cả index](images/advanced-27/index.svg)

Hãy nghĩ tới phần **chỉ mục** ở cuối một cuốn sách dày: các từ khóa được xếp theo thứ tự chữ cái, mỗi từ khóa kèm số trang nơi nó xuất hiện. Muốn tìm "transaction", bạn không đọc lại cả cuốn sách; bạn lật tới vần T trong chỉ mục, rồi tới đúng trang được ghi.

Index trong database hoạt động y hệt. Một index trên cột `phone` là một cấu trúc riêng, nằm ngoài bảng, chứa mọi giá trị của cột `phone` **đã được sắp xếp**, mỗi giá trị kèm vị trí của dòng tương ứng trong bảng. Các giá trị này được chia thành từng trang, và các trang được tổ chức thành một cái **cây**: tầng trên cùng cho biết nên đi xuống trang nào, tầng dưới cùng chứa các giá trị và vị trí dòng. Cấu trúc phổ biến nhất có tên là **B-tree**.

## Câu lệnh được xử lý như thế nào?

Hãy mô phỏng một index trên cột `phone`, với mỗi trang chứa 4 giá trị, và xem cách nó giúp tìm số `'0967812345'`. Ở đây, mã khách đóng vai trò "vị trí dòng".

**Bước 1 – Tầng dưới cùng.** Index chứa mọi số điện thoại đã sắp xếp, chia thành ba trang:

**Kết quả:**

| trang | phone | vi_tri_dong |
|---|---|---|
| 1 | 0901234567 | 1 |
| 1 | 0912345678 | 2 |
| 1 | 0923456781 | 9 |
| 1 | 0934567812 | 8 |
| 2 | 0945678123 | 10 |
| 2 | 0956781234 | 12 |
| 2 | 0965432187 | 6 |
| 2 | 0967812345 | 13 |
| 3 | 0978123456 | 5 |
| 3 | 0978901234 | 14 |
| 3 | 0987654321 | 4 |
| 3 | 0989012345 | 15 |

**Bước 2 – Tầng trên cùng.** Tầng này chỉ lưu giá trị đầu tiên của mỗi trang:

**Kết quả:**

| trang | so_dau_trang |
|---|---|
| 1 | 0901234567 |
| 2 | 0945678123 |
| 3 | 0978123456 |

Số cần tìm, `'0967812345'`, lớn hơn số đầu trang 2 nhưng nhỏ hơn số đầu trang 3, nên nếu có, nó chỉ có thể nằm ở trang 2. Hai trang còn lại bị bỏ qua mà không cần đọc.

**Bước 3 – Đọc một trang, rồi đọc một dòng.** Trong trang 2, số `'0967812345'` có vị trí dòng là 13. Hệ quản trị đọc đúng dòng đó trong bảng:

**Kết quả:**

| customer_id | full_name | city |
|---|---|---|
| 13 | Hồ Văn Phát | Cần Thơ |

Với 12 số điện thoại, cái lợi chưa đáng kể. Nhưng sức mạnh của cây nằm ở chỗ mỗi tầng chia nhỏ phạm vi tìm kiếm rất nhanh. Trong thực tế, một trang index chứa được hàng trăm giá trị, nên với 10 triệu khách, cây chỉ cần ba hoặc bốn tầng: tra một số điện thoại chỉ cần đọc vài trang, thay vì đọc hết cả bảng.

## Tạo và xóa index

Index được tạo bằng `CREATE INDEX`, với một cái tên, tên bảng, và (các) cột:

```sql
CREATE INDEX idx_customers_phone ON customers (phone);
```

✓ Lệnh chạy thành công.

Từ đây, bạn không cần viết gì khác trong câu truy vấn: hệ quản trị tự quyết định có dùng index hay không, mỗi khi bạn chạy một câu lệnh. Một quy ước đặt tên phổ biến là `idx_tênbảng_têncột`.

Bạn đã dùng index từ lâu mà không biết. Để kiểm tra một giá trị có bị trùng hay không mỗi khi thêm dữ liệu, hệ quản trị cần tìm nhanh trong các giá trị đã có; vì vậy, khóa chính và ràng buộc `UNIQUE` luôn đi kèm một index. Bạn cũng có thể tạo trực tiếp một index **duy nhất**, có tác dụng như một ràng buộc `UNIQUE`:

```sql
CREATE UNIQUE INDEX ux_categories_name ON categories (category_name);
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO categories (category_id, category_name, parent_id)
VALUES (10, 'Thời trang', NULL);
```

**Lỗi**

```text
Constraint Error: Duplicate key "category_name: Thời trang" violates unique constraint.
```

Một index có thể gồm **nhiều cột**. Index trên `(customer_id, order_date)` sắp xếp theo mã khách trước, rồi trong từng khách, theo ngày đặt. Nó giúp tra "các đơn của khách 4" hay "các đơn của khách 4 trong tháng 12", nhưng không giúp tra "các đơn trong tháng 12" của mọi khách, giống như một danh bạ xếp theo họ rồi đến tên giúp bạn tìm mọi người họ Trần, nhưng không giúp tìm mọi người tên Bình. Thứ tự các cột trong index là quan trọng.

Index không còn cần thì xóa bằng `DROP INDEX`:

```sql
DROP INDEX idx_customers_phone;
```

✓ Lệnh chạy thành công.

> **Trên các hệ khác.** `CREATE INDEX` và `CREATE UNIQUE INDEX` viết giống nhau ở hầu hết các hệ. `DROP INDEX tên` chạy được trên PostgreSQL, SQLite và môi trường học; MySQL và SQL Server cần thêm tên bảng: `DROP INDEX tên ON bảng`. Một khác biệt đáng nhớ: MySQL (InnoDB) tự tạo index cho mọi cột khóa ngoại, còn PostgreSQL thì không, nên trên PostgreSQL, bạn thường phải tự tạo index cho các cột như `orders.customer_id`.

## Cái giá của index

Nếu index tốt như vậy, sao không tạo index cho mọi cột? Vì index không miễn phí.

- **Tốn chỗ.** Mỗi index là một bản sao đã sắp xếp của (các) cột, kèm vị trí dòng. Một bảng có năm index có thể chiếm nhiều chỗ hơn chính dữ liệu của nó.
- **Làm chậm việc ghi.** Mỗi lần `INSERT`, `UPDATE` hay `DELETE`, hệ quản trị phải sửa **mọi** index liên quan, giữ cho chúng luôn được sắp xếp. Một bảng có nhiều index đọc nhanh hơn nhưng ghi chậm hơn.
- **Không phải lúc nào cũng có ích.** Với bảng nhỏ, quét toàn bảng đã đủ nhanh. Với cột chỉ có vài giá trị khác nhau, như `status` của bảng `orders`, mỗi giá trị khớp với một phần lớn của bảng, và đọc qua index rồi nhảy tới từng dòng còn chậm hơn đọc thẳng cả bảng.

Vì vậy, index thường được dành cho những cột hay xuất hiện trong `WHERE`, `JOIN` hay `ORDER BY` của những bảng lớn, và có nhiều giá trị khác nhau: mã, email, số điện thoại, cột khóa ngoại, ngày tháng.

## Hệ cho ứng dụng và hệ cho phân tích

Index quan trọng đến đâu còn tùy vào loại hệ quản trị. Có hai nhóm lớn, được thiết kế cho hai kiểu công việc khác nhau:

| | Hệ cho ứng dụng | Hệ cho phân tích |
|---|---|---|
| Công việc điển hình | rất nhiều thao tác nhỏ: thêm một đơn hàng, tra một khách | ít truy vấn nhưng lớn: tổng doanh thu theo tháng của cả năm |
| Cách lưu dữ liệu | theo **dòng**: các cột của một dòng nằm cạnh nhau | theo **cột**: các giá trị của một cột nằm cạnh nhau |
| Vai trò của index | rất lớn: hầu hết thao tác tìm theo một khóa | nhỏ hơn: phần lớn truy vấn đọc nhiều dòng của vài cột |
| Ví dụ | PostgreSQL, MySQL, SQL Server, Oracle | ClickHouse, BigQuery, Snowflake |

Lưu theo dòng hợp với việc đọc và ghi trọn vẹn một đơn hàng. Lưu theo cột hợp với việc tính tổng một cột trên hàng triệu dòng: hệ chỉ đọc đúng cột cần, và các giá trị cùng kiểu nằm cạnh nhau nén được rất tốt. Môi trường học thuộc nhóm thứ hai. Nó vẫn dùng index cho khóa chính, `UNIQUE` và khóa ngoại, và đôi khi để tra cứu, nhưng phần lớn thời gian, nó quét dữ liệu theo cột rất nhanh mà không cần index.

> **Bạn có biết?** Các hệ lưu theo cột thường chia mỗi bảng thành những khối lớn, và ghi sẵn giá trị nhỏ nhất, lớn nhất của từng cột trong mỗi khối. Khi bạn lọc `order_date >= DATE '2025-12-01'`, những khối có ngày lớn nhất trước tháng 12 bị bỏ qua mà không cần đọc. Đây là một kiểu "index" gần như miễn phí, và bạn sẽ thấy nó hoạt động ở bài A31.

## Kết luận

Index đánh đổi chỗ lưu và tốc độ ghi để có tốc độ đọc:

- không có index, tìm theo một giá trị đòi hỏi **quét toàn bảng**, và thời gian tăng theo số dòng;
- index là một bản sao đã sắp xếp của (các) cột, kèm vị trí dòng, tổ chức thành cây (B-tree), nên tra cứu chỉ cần đọc vài trang;
- `CREATE INDEX tên ON bảng (cột, …)` tạo index; `CREATE UNIQUE INDEX` còn cấm giá trị trùng; `DROP INDEX` xóa index; hệ quản trị tự quyết định khi nào dùng nó;
- khóa chính và `UNIQUE` luôn đi kèm index; với index nhiều cột, thứ tự cột quan trọng;
- index tốn chỗ và làm chậm `INSERT`, `UPDATE`, `DELETE`; nó có ích nhất với bảng lớn và cột có nhiều giá trị khác nhau;
- hệ cho ứng dụng lưu theo dòng và dựa nhiều vào index; hệ cho phân tích, như môi trường học, lưu theo cột và dựa vào việc quét nhanh.

## Quiz

### Câu 1

Không có index, vì sao `SELECT … FROM customers WHERE phone = '0967812345'` phải đọc tới dòng cuối cùng, kể cả khi đã tìm thấy một khách khớp?

- A. Vì hệ quản trị luôn đọc bảng hai lần
- B. Vì không có gì bảo đảm rằng không còn khách nào khác có cùng số điện thoại
- C. Vì `WHERE` chỉ được kiểm tra sau khi đọc hết bảng
- D. Vì cột `phone` có thể là `NULL`

**Đáp án: B.** Cột `phone` không có ràng buộc `UNIQUE`, nên có thể có nhiều dòng khớp.

### Câu 2

Index trên cột `phone` chứa gì?

- A. Một bản sao toàn bộ bảng `customers`, sắp xếp theo `phone`
- B. Các giá trị của cột `phone` đã sắp xếp, mỗi giá trị kèm vị trí của dòng tương ứng
- C. Chỉ những số điện thoại bị trùng
- D. Kết quả của những câu truy vấn đã chạy

**Đáp án: B.** Index chỉ chứa (các) cột được đánh index và vị trí dòng; phần còn lại của dòng được đọc từ bảng.

### Câu 3

Bảng `don_hang` có 50 triệu dòng. Index nào **ít** có ích nhất?

- A. Index trên `ma_don`
- B. Index trên `ma_khach`, cột thường dùng để nối với bảng khách hàng
- C. Index trên `trang_thai`, cột chỉ có 4 giá trị khác nhau
- D. Index trên `ngay_dat`, cột thường dùng để lọc theo khoảng ngày

**Đáp án: C.** Mỗi trạng thái khớp với hàng triệu dòng, nên index gần như không giúp thu hẹp phạm vi tìm kiếm.

### Câu 4

Một bảng nhật ký nhận hàng nghìn dòng mới mỗi giây, và hiếm khi được đọc. Thêm năm index cho bảng này sẽ gây ra điều gì?

- A. Ghi nhanh hơn
- B. Ghi chậm hơn, vì mỗi dòng mới phải được thêm vào cả năm index
- C. Không ảnh hưởng gì
- D. Bảng không nhận thêm dòng mới được nữa

**Đáp án: B.** Với bảng chủ yếu để ghi, mỗi index là một chi phí mà hầu như không bao giờ được đền bù.

### Câu 5

Index trên `(customer_id, order_date)` giúp được câu truy vấn nào nhiều nhất?

- A. `WHERE order_date = DATE '2025-12-05'`
- B. `WHERE customer_id = 4 AND order_date >= DATE '2025-12-01'`
- C. `WHERE status = 'pending'`
- D. `WHERE total_amount > 5000`

**Đáp án: B.** Index sắp xếp theo `customer_id` trước, nên điều kiện trên `customer_id` phải có mặt thì index mới thu hẹp được phạm vi; A chỉ có cột thứ hai.

## Thực hành

### Bài 1. Cột nào đáng được đánh index?

Một cột càng có nhiều giá trị khác nhau, index trên nó càng thu hẹp được phạm vi tìm kiếm. Viết một câu truy vấn trên bảng `orders` trả về một dòng gồm: tổng số đơn, và số giá trị khác nhau của các cột `status`, `payment_method`, `customer_id`, `order_date`. Dựa vào kết quả, nếu bảng này có hàng triệu đơn với tỷ lệ tương tự, cột nào đáng được đánh index nhất?

Gợi ý: `COUNT(DISTINCT cột)`.

**Lời giải**

```sql
SELECT COUNT(*) AS so_don,
       COUNT(DISTINCT status) AS so_trang_thai,
       COUNT(DISTINCT payment_method) AS so_cach_thanh_toan,
       COUNT(DISTINCT customer_id) AS so_khach,
       COUNT(DISTINCT order_date) AS so_ngay
FROM orders;
```

**Kết quả:**

| so_don | so_trang_thai | so_cach_thanh_toan | so_khach | so_ngay |
|---|---|---|---|---|
| 38 | 4 | 3 | 11 | 36 |

`order_date` có 36 giá trị khác nhau trên 38 đơn, và `customer_id` có 11; trong khi `status` chỉ có 4 và `payment_method` chỉ có 3. Index trên `order_date` hay `customer_id` thu hẹp phạm vi tìm kiếm tốt; index trên `status` hay `payment_method` thì gần như vô ích. Trong thực tế, cột được đánh index còn phải là cột **hay được dùng** để lọc hay nối: số giá trị khác nhau chỉ là một nửa câu trả lời.

### Bài 2. Index cho một màn hình hay dùng

Trang "Lịch sử mua hàng" của website chạy hàng nghìn lần mỗi ngày câu truy vấn sau, với những mã khách khác nhau:

```sql
SELECT order_id, order_date, status, total_amount
FROM orders
WHERE customer_id = 4
ORDER BY order_date DESC;
```

Tạo một index phù hợp nhất cho câu truy vấn này, rồi chạy câu truy vấn để chắc rằng kết quả không đổi.

Gợi ý: câu truy vấn lọc theo một cột và sắp xếp theo một cột khác.

**Lời giải**

```sql
CREATE INDEX idx_orders_customer_date ON orders (customer_id, order_date);
```

✓ Lệnh chạy thành công.

```sql
SELECT order_id, order_date, status, total_amount
FROM orders
WHERE customer_id = 4
ORDER BY order_date DESC;
```

**Kết quả:**

| order_id | order_date | status | total_amount |
|---|---|---|---|
| 36 | 2025-12-18 | pending | 660 |
| 25 | 2025-05-30 | delivered | 770 |
| 15 | 2024-10-12 | delivered | 1090 |
| 5 | 2024-03-03 | delivered | 8050 |

Index đặt `customer_id` trước để thu hẹp phạm vi về đúng một khách; trong phạm vi đó, các đơn đã được sắp sẵn theo `order_date`, nên hệ quản trị dùng được thứ tự này cho `ORDER BY`, thay vì phải sắp xếp lại. Một index chỉ trên `customer_id` cũng có ích, nhưng không giúp gì cho việc sắp xếp. Kết quả của câu truy vấn thì không đổi: index chỉ thay đổi **cách** tìm, không bao giờ thay đổi **kết quả**.

### Bài 3. Index duy nhất làm luật

Mỗi nhà cung cấp phải có một số điện thoại riêng, nhưng bảng `suppliers` không có ràng buộc nào cho cột `phone`. Hãy thêm quy tắc này bằng một index duy nhất, rồi thử thêm một nhà cung cấp mới (mã 7, tên `'Công ty Bao bì Minh Long'`) dùng trùng số `'0241000001'` của nhà cung cấp 1.

Gợi ý: `CREATE UNIQUE INDEX` chỉ tạo được khi dữ liệu hiện có không bị trùng; nhà cung cấp 4 chưa có số điện thoại, nhưng `NULL` không bị coi là trùng.

**Lời giải**

```sql
CREATE UNIQUE INDEX ux_suppliers_phone ON suppliers (phone);
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO suppliers (supplier_id, supplier_name, phone)
VALUES (7, 'Công ty Bao bì Minh Long', '0241000001');
```

**Lỗi**

```text
Constraint Error: Duplicate key "phone: 0241000001" violates unique constraint.
```

Index được tạo thành công, vì sáu nhà cung cấp hiện có không trùng số nào, và câu `INSERT` bị từ chối với cùng loại lỗi như một ràng buộc `UNIQUE`. Ràng buộc `UNIQUE` và index duy nhất cho cùng kết quả; khác biệt nằm ở ý định: ràng buộc là một phần của **thiết kế** bảng, còn index thường được nghĩ tới như một công cụ **hiệu năng**. Khi mục đích là một quy tắc nghiệp vụ, như ở đây, khai báo `UNIQUE` trong định nghĩa bảng thường là cách rõ ràng hơn.
