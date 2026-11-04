# Đọc EXPLAIN và EXPLAIN ANALYZE

*5 phút đọc*

Khi viết SQL, bạn mô tả **kết quả** mình muốn: những cột nào, của những dòng nào, gộp và sắp xếp ra sao. Bạn không hề nói hệ quản trị phải đọc bảng nào trước, nối hai bảng bằng cách nào, hay có dùng index hay không. Những quyết định đó thuộc về một bộ phận gọi là **bộ tối ưu** (*optimizer*): với mỗi câu truy vấn, nó cân nhắc nhiều cách thực hiện, rồi chọn ra cách mà nó cho là rẻ nhất. Cách được chọn gọi là **kế hoạch thực thi** (*execution plan*).

Khi một câu truy vấn chạy chậm, câu hỏi đầu tiên luôn là: hệ quản trị đang thực hiện nó **như thế nào**? `EXPLAIN` cho bạn xem kế hoạch đó. Bài này dạy cách đọc nó.

## Một kế hoạch đơn giản

Đặt `EXPLAIN` trước một câu truy vấn, và thay vì kết quả, bạn nhận được kế hoạch:

```sql
EXPLAIN
SELECT product_name, price
FROM products
WHERE price > 1000;
```

**Kế hoạch thực thi**

```text
╭─ Projection ────────────────╮
│ Projections: product_name,  │
│              price          │
│ ~4 rows                     │
╰──────────────┬──────────────╯
╭─ Seq Scan ───┴──────────────╮
│ Table: memory.main.products │
│ Type: Sequential Scan       │
│ Projections: price,         │
│              product_name   │
│ Filters: price > 1000       │
│ ~4 rows                     │
╰─────────────────────────────╯
```

Mỗi hộp là một **thao tác** (*operator*). Dữ liệu đi từ dưới lên: thao tác ở dưới tạo ra các dòng, rồi chuyển chúng lên cho thao tác ở trên. Vì vậy, hãy đọc kế hoạch **từ dưới lên**:

- **Seq Scan** đọc bảng `products` (tên đầy đủ `memory.main.products`) theo kiểu *Sequential Scan*, tức là quét toàn bảng như bạn đã biết ở bài A27. `Projections` liệt kê những cột thật sự được đọc: chỉ `price` và `product_name`, không phải cả sáu cột. `Filters` là điều kiện được áp dụng **ngay lúc đọc**: dòng nào không thỏa `price > 1000` bị loại trước khi đi lên trên.
- **Projection** chọn và sắp lại các cột cho kết quả cuối cùng.

Con số `~4 rows` ở mỗi hộp là **ước tính** của bộ tối ưu về số dòng mà thao tác đó sẽ tạo ra. Dấu `~` nhắc rằng đó chỉ là ước tính: `EXPLAIN` không chạy câu truy vấn, nên nó không biết chắc.

## EXPLAIN ANALYZE: chạy thật, đếm thật

`EXPLAIN ANALYZE` **chạy** câu truy vấn, rồi in kế hoạch kèm những gì thực sự đã xảy ra:

```sql
EXPLAIN ANALYZE
SELECT product_name, price
FROM products
WHERE price > 1000;
```

**Kế hoạch thực thi**

```text
╭─ Projection ────────────────╮
│ Projections: product_name,  │
│              price          │
│ 5 rows                      │
╰──────────────┒┎─────────────╯
╭─ Table Scan ─┚┖─────────────╮
│ Table: memory.main.products │
│ Type: Sequential Scan       │
│ Projections: price,         │
│              product_name   │
│ Filters: price > 1000       │
│ Row Groups Scanned: 1 / 1   │
│ 5 rows                      │
╰─────────────────────────────╯
```

Giờ mỗi hộp ghi số dòng **thực tế**, không có dấu `~`: 5 dòng, so với ước tính 4. Hộp đọc bảng có thêm dòng `Row Groups Scanned: 1 / 1`: bảng được chia thành các khối dữ liệu, và ở đây hệ quản trị đã phải đọc 1 trên tổng số 1 khối. Với bảng nhỏ, con số này không có gì thú vị, nhưng bạn sẽ thấy nó rất có ích ở bài A31.

> **Lưu ý.** Khi tự chạy `EXPLAIN ANALYZE`, bạn sẽ thấy thêm **thời gian** của từng thao tác và của cả câu truy vấn. Trong các bài học, thời gian được lược bỏ, vì nó thay đổi sau mỗi lần chạy; số dòng thì không. Tùy phiên bản, kế hoạch bạn thấy cũng có thể có thêm vài thao tác nội bộ, chẳng hạn các bước `Projection` nén và giải nén dữ liệu. Hãy tập trung vào các thao tác chính.

Khi ước tính và thực tế chênh nhau quá xa, chẳng hạn ước tính 10 dòng nhưng thực tế 1 triệu dòng, bộ tối ưu có thể đã chọn một kế hoạch tồi dựa trên một con số sai. Đây là một trong những manh mối đầu tiên cần tìm khi một câu truy vấn chậm bất thường.

## Một kế hoạch nhiều tầng

Câu truy vấn tính doanh thu đã giao theo thành phố của khách hàng có nhiều thao tác hơn:

```sql
EXPLAIN ANALYZE
SELECT c.city, SUM(o.total_amount) AS doanh_thu
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
WHERE o.status = 'delivered'
GROUP BY c.city
ORDER BY doanh_thu DESC;
```

**Kế hoạch thực thi**

```text
╭─ Order By ────────────────────────────╮
│ Order By: doanh_thu DESC              │
│ 6 rows                                │
╰───────────────────┬───────────────────╯
╭─ Hash Group By ───┴───────────────────╮
│ Groups: #0                            │
│ Aggregates: sum(#1)                   │
│ 6 rows                                │
╰───────────────────┒┎──────────────────╯
╭─ Projection ──────┚┖──────────────────╮
│ Projections: city, total_amount       │
│ 29 rows                               │
╰───────────────────┒┎──────────────────╯
╭─ Hash Join ───────┚┖──────────────────╮
│ Join Type: INNER                      │
│ Conditions: customer_id = customer_id │
│ 29 rows                               │
╰───────────────────┬───────────────────╯
                    ┟──────────────────────────────────────┰┒
╭─ Table Scan ──────┸───────────────────╮  ╭─ Table Scan ──┚┖──────────────╮
│ Table: memory.main.customers          │  │ Table: memory.main.orders     │
│ Type: Index Scan                      │  │ Type: Sequential Scan         │
│ Projections: customer_id, city        │  │ Projections: customer_id,     │
│ Filters: customer_id <= 14            │  │              total_amount     │
│ Row Groups Scanned: 0 / 1             │  │ Filters: status = 'delivered' │
│ 14 rows                               │  │ Row Groups Scanned: 1 / 1     │
╰───────────────────────────────────────╯  │ 29 rows                       │
                                           ╰───────────────────────────────╯
```

Kế hoạch giờ là một cái cây có hai nhánh ở dưới cùng, mỗi nhánh đọc một bảng. Phép nối có hai đầu vào, nên hộp **Hash Join** nhận dòng từ cả hai hộp bên dưới nó. Tên của nó cho biết cách nối: hệ quản trị dựng một bảng tra cứu (*hash table*) từ các dòng của một bảng, rồi với mỗi dòng của bảng kia, tra xem có dòng nào khớp không. **Hash Group By** gộp nhóm theo cách tương tự, và **Order By** sắp xếp kết quả cuối cùng.

Bạn có thể nhận ra vài chi tiết mình không hề viết. Hộp đọc `customers` có điều kiện `customer_id <= 14`: bộ tối ưu biết rằng mã khách lớn nhất trong `orders` là 14, nên khách nào có mã lớn hơn chắc chắn không nối được, và loại họ ngay từ đầu. Khi chạy thật, hộp này còn đổi sang *Index Scan*, dùng index của khóa chính. Đó là những tối ưu tự động, và chúng không bao giờ làm thay đổi kết quả.

## Câu lệnh được xử lý như thế nào?

Mỗi thao tác trong kế hoạch tương ứng với một phần của câu truy vấn. Hãy đi lại kế hoạch trên từ dưới lên, và xem các dòng đi qua từng thao tác.

**Bước 1 – Đọc `orders`, lọc ngay lúc đọc.** Chỉ hai cột cần thiết được đọc, và chỉ những đơn đã giao đi tiếp: 29 dòng.

**Kết quả:**

| customer_id | total_amount |
|---|---|
| 1 | 480 |
| 2 | 6110 |
| 3 | 1890 |
| 1 | 740 |
| 4 | 8050 |

*… và 24 dòng nữa*

**Bước 2 – Đọc `customers`.** Hai cột, với điều kiện tự suy ra `customer_id <= 14`: 14 dòng.

**Kết quả:**

| customer_id | city |
|---|---|
| 1 | Hà Nội |
| 2 | TP. Hồ Chí Minh |
| 3 | Đà Nẵng |
| 4 | Hà Nội |
| 5 | Cần Thơ |

*… và 9 dòng nữa*

**Bước 3 – Hash Join.** Mỗi đơn hàng tìm được đúng một khách hàng, nên vẫn là 29 dòng, giờ đã có thành phố. Bước `Projection` ngay sau đó chỉ giữ lại hai cột `city` và `total_amount`.

**Kết quả:**

| city | total_amount |
|---|---|
| Hà Nội | 480 |
| TP. Hồ Chí Minh | 6110 |
| Đà Nẵng | 1890 |
| Hà Nội | 740 |
| Hà Nội | 8050 |

*… và 24 dòng nữa*

**Bước 4 – Hash Group By.** 29 dòng được gộp thành 6 nhóm, mỗi thành phố một dòng.

**Kết quả:**

| city | doanh_thu |
|---|---|
| Cần Thơ | 990 |
| Hà Nội | 26090 |
| Hải Phòng | 740 |
| Nha Trang | 6990 |
| TP. Hồ Chí Minh | 21410 |
| Đà Nẵng | 14200 |

**Bước 5 – Order By.** 6 dòng được sắp theo doanh thu giảm dần.

**Kết quả:**

| city | doanh_thu |
|---|---|
| Hà Nội | 26090 |
| TP. Hồ Chí Minh | 21410 |
| Đà Nẵng | 14200 |
| Nha Trang | 6990 |
| Cần Thơ | 990 |
| Hải Phòng | 740 |

Thứ tự này chính là thứ tự xử lý logic mà bạn đã học từ khóa Basic: `FROM` và `JOIN`, rồi `WHERE`, `GROUP BY`, `SELECT`, `ORDER BY`. Kế hoạch thực thi chỉ cho bạn biết thêm **cách** mỗi bước được làm, và bao nhiêu dòng đi qua nó.

## EXPLAIN ANALYZE chạy thật câu lệnh

Vì `EXPLAIN ANALYZE` chạy thật, đặt nó trước một câu `UPDATE` hay `DELETE` sẽ **thay đổi dữ liệu thật**. Khi cần xem kế hoạch của những câu lệnh như vậy, hãy đặt chúng trong một transaction và `ROLLBACK` sau đó:

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
EXPLAIN ANALYZE
DELETE FROM reviews WHERE rating = 2;
```

**Kế hoạch thực thi**

```text
╭─ Delete Operator ──────────╮
│ 1 row                      │
╰──────────────┒┎────────────╯
╭─ Table Scan ─┚┖────────────╮
│ Table: memory.main.reviews │
│ Type: Sequential Scan      │
│ Filters: rating = 2        │
│ Row Groups Scanned: 1 / 1  │
│ 2 rows                     │
╰────────────────────────────╯
```

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

```sql
SELECT COUNT(*) AS so_danh_gia_2_sao FROM reviews WHERE rating = 2;
```

**Kết quả:**

| so_danh_gia_2_sao |
|---|
| 2 |

Thao tác đọc bảng tìm được 2 đánh giá 2 sao và chuyển chúng lên cho thao tác xóa. Hộp `Delete Operator` ghi `1 row` vì kết quả của nó chỉ là một dòng, chứa số dòng đã bị xóa. Câu lệnh đã xóa thật; nhờ `ROLLBACK`, hai đánh giá đó vẫn còn nguyên. Còn `EXPLAIN` không có `ANALYZE` thì không bao giờ chạy câu lệnh, nên luôn an toàn.

> **Trên các hệ khác.** Hầu hết các hệ đều có `EXPLAIN`, nhưng hình thức kế hoạch khác nhau rất nhiều. PostgreSQL in một cây văn bản với các dòng bắt đầu bằng `->`, kèm chi phí ước tính (`cost=…`), số dòng ước tính (`rows=…`), và với `EXPLAIN ANALYZE`, cả số dòng và thời gian thực tế. MySQL có `EXPLAIN` dạng bảng, `EXPLAIN FORMAT=TREE`, và `EXPLAIN ANALYZE` từ phiên bản 8.0.18. SQL Server hiển thị kế hoạch dưới dạng sơ đồ trong công cụ quản trị. Tên các thao tác cũng khác nhau, nhưng cách đọc thì giống nhau: thao tác nào, trên bảng nào, với điều kiện gì, ước tính bao nhiêu dòng và thực tế bao nhiêu dòng.

## Kết luận

Kế hoạch thực thi cho biết hệ quản trị sẽ làm gì, hoặc đã làm gì, với câu truy vấn của bạn:

- bộ tối ưu chọn kế hoạch; bạn chỉ mô tả kết quả;
- `EXPLAIN` in kế hoạch **dự kiến** mà không chạy câu truy vấn; số dòng có dấu `~` là ước tính;
- `EXPLAIN ANALYZE` **chạy** câu truy vấn và in số dòng thực tế, cùng thời gian chạy;
- đọc kế hoạch từ dưới lên: các thao tác đọc bảng ở dưới cùng, rồi tới nối, gộp nhóm, sắp xếp;
- trong hộp đọc bảng, `Projections` là các cột được đọc, `Filters` là điều kiện áp dụng ngay lúc đọc;
- ước tính chênh xa thực tế là một manh mối khi tìm nguyên nhân truy vấn chậm;
- với `UPDATE`, `DELETE`, hãy đặt `EXPLAIN ANALYZE` trong một transaction rồi `ROLLBACK`.

## Quiz

### Câu 1

Khác biệt chính giữa `EXPLAIN` và `EXPLAIN ANALYZE` là gì?

- A. `EXPLAIN` chỉ dùng được với `SELECT`
- B. `EXPLAIN` chỉ in kế hoạch dự kiến; `EXPLAIN ANALYZE` chạy thật câu lệnh và in thêm số dòng, thời gian thực tế
- C. `EXPLAIN ANALYZE` chạy nhanh hơn
- D. Không có khác biệt

**Đáp án: B.** Vì chạy thật, `EXPLAIN ANALYZE` cho số liệu chính xác, nhưng cũng tốn thời gian như chính câu lệnh, và thay đổi dữ liệu nếu đó là câu `UPDATE`, `DELETE`.

### Câu 2

Trong một kế hoạch thực thi, thao tác nào được thực hiện **đầu tiên**?

- A. Thao tác ở trên cùng
- B. Các thao tác đọc bảng ở dưới cùng
- C. Thao tác sắp xếp
- D. Không xác định được

**Đáp án: B.** Dữ liệu chảy từ dưới lên: các thao tác đọc bảng tạo ra dòng, các thao tác phía trên xử lý tiếp.

### Câu 3

Trong hộp `Seq Scan` của bảng `products`, dòng `Filters: price > 1000` cho biết điều gì?

- A. Kết quả được sắp xếp theo giá
- B. Điều kiện `price > 1000` được áp dụng ngay lúc đọc bảng, nên các dòng không thỏa bị loại sớm
- C. Có một index trên cột `price`
- D. Chỉ 1000 dòng đầu được đọc

**Đáp án: B.** Lọc càng sớm, các thao tác phía trên càng phải xử lý ít dòng.

### Câu 4

Một hộp trong kế hoạch ghi `~12 rows` khi chạy `EXPLAIN`, nhưng `EXPLAIN ANALYZE` cho thấy thao tác đó tạo ra 2 triệu dòng. Điều này gợi ý gì?

- A. Câu truy vấn bị lỗi
- B. Ước tính của bộ tối ưu rất sai, nên kế hoạch được chọn có thể không phù hợp
- C. `EXPLAIN ANALYZE` đếm sai
- D. Không có ý nghĩa gì

**Đáp án: B.** Bộ tối ưu chọn kế hoạch dựa trên ước tính; ước tính sai thường dẫn tới lựa chọn sai, chẳng hạn một cách nối hợp với ít dòng nhưng rất chậm với nhiều dòng.

### Câu 5

Bạn muốn xem kế hoạch thực tế của `DELETE FROM reviews WHERE rating < 3;` mà không mất dữ liệu. Cách nào đúng?

- A. Chạy `EXPLAIN ANALYZE DELETE …` trực tiếp
- B. Chạy `EXPLAIN ANALYZE DELETE …` giữa `BEGIN TRANSACTION` và `ROLLBACK`
- C. Không thể xem kế hoạch của `DELETE`
- D. Chạy `DELETE` trước, rồi `EXPLAIN ANALYZE`

**Đáp án: B.** A xóa dữ liệu thật. Nếu chỉ cần kế hoạch dự kiến, `EXPLAIN DELETE …` không có `ANALYZE` cũng an toàn.

## Thực hành

### Bài 1. Đọc một kế hoạch có hai điều kiện

Xem kế hoạch dự kiến của câu truy vấn tìm các phụ kiện điện tử (nhóm 7) có giá dưới 500. Trong kế hoạch, điều kiện lọc được áp dụng ở thao tác nào, và bộ tối ưu ước tính bao nhiêu dòng? Sau đó, dùng `EXPLAIN ANALYZE` để biết số dòng thực tế.

Gợi ý: tìm dòng `Filters` và con số có dấu `~`.

**Lời giải**

```sql
EXPLAIN
SELECT product_name, price
FROM products
WHERE category_id = 7 AND price < 500;
```

**Kế hoạch thực thi**

```text
╭─ Projection ────────────────╮
│ Projections: product_name,  │
│              price          │
│ ~4 rows                     │
╰──────────────┬──────────────╯
╭─ Seq Scan ───┴──────────────╮
│ Table: memory.main.products │
│ Type: Sequential Scan       │
│ Projections: price,         │
│              product_name   │
│ Filters: category_id = 7,   │
│          price < 500        │
│ ~4 rows                     │
╰─────────────────────────────╯
```

```sql
EXPLAIN ANALYZE
SELECT product_name, price
FROM products
WHERE category_id = 7 AND price < 500;
```

**Kế hoạch thực thi**

```text
╭─ Projection ────────────────╮
│ Projections: product_name,  │
│              price          │
│ 4 rows                      │
╰──────────────┒┎─────────────╯
╭─ Table Scan ─┚┖─────────────╮
│ Table: memory.main.products │
│ Type: Sequential Scan       │
│ Projections: price,         │
│              product_name   │
│ Filters: category_id = 7,   │
│          price < 500        │
│ Row Groups Scanned: 1 / 1   │
│ 4 rows                      │
╰─────────────────────────────╯
```

Cả hai điều kiện đều nằm trong `Filters` của thao tác đọc bảng, nghĩa là cả hai được áp dụng ngay lúc đọc. Bộ tối ưu ước tính khoảng 4 dòng, và lần này ước tính đúng: thực tế cũng là 4 dòng.

### Bài 2. Bao nhiêu dòng đi qua phép nối?

Câu truy vấn sau đếm số đơn của mỗi nhân viên phụ trách. Dùng `EXPLAIN ANALYZE` để trả lời: có bao nhiêu dòng được đọc từ `orders`, bao nhiêu dòng đi ra khỏi phép nối, và vì sao hai con số đó khác nhau?

```sql
SELECT e.full_name, COUNT(*) AS so_don
FROM orders o
JOIN employees e ON e.employee_id = o.employee_id
GROUP BY e.full_name;
```

Gợi ý: nhớ lại rằng đơn đặt qua website không có nhân viên phụ trách.

**Lời giải**

```sql
EXPLAIN ANALYZE
SELECT e.full_name, COUNT(*) AS so_don
FROM orders o
JOIN employees e ON e.employee_id = o.employee_id
GROUP BY e.full_name;
```

**Kế hoạch thực thi**

```text
╭─ Hash Group By ───────────────────────╮
│ Groups: #0                            │
│ Aggregates: count_star()              │
│ 4 rows                                │
╰───────────────────┒┎──────────────────╯
╭─ Projection ──────┚┖──────────────────╮
│ Projections: full_name                │
│ 29 rows                               │
╰───────────────────┒┎──────────────────╯
╭─ Hash Join ───────┚┖──────────────────╮
│ Join Type: INNER                      │
│ Conditions: employee_id = employee_id │
│ 29 rows                               │
╰───────────────────┰┰──────────────────╯
                    ┃┠───────────────────────────────────────────╮
╭─ Table Scan ──────┚┖──────────────────╮  ╭─ Table Scan ────────┴─────────────────────╮
│ Table: memory.main.orders             │  │ Table: memory.main.employees              │
│ Type: Sequential Scan                 │  │ Type: Sequential Scan                     │
│ Projections: employee_id              │  │ Projections: employee_id, full_name       │
│ Row Groups Scanned: 1 / 1             │  │ Filters:                                  │
│ 38 rows                               │  │ (employee_id >= 6) AND (employee_id <= 9) │
╰───────────────────────────────────────╯  │ Row Groups Scanned: 1 / 1                 │
                                           │ 4 rows                                    │
                                           ╰───────────────────────────────────────────╯
```

Cả 38 đơn hàng được đọc, nhưng chỉ 29 dòng đi ra khỏi phép nối: 9 đơn có `employee_id` là `NULL`, và `NULL` không khớp với nhân viên nào trong một phép nối bên trong. Sau đó, 29 dòng được gộp thành 4 nhóm, ứng với 4 nhân viên kinh doanh có đơn. Để ý cả điều kiện mà bộ tối ưu tự thêm vào khi đọc `employees`: chỉ những nhân viên có mã từ 6 đến 9, khoảng mã nhân viên xuất hiện trong `orders`.

### Bài 3. Xem kế hoạch của một câu UPDATE mà không sửa dữ liệu

Bạn định tăng giá 10 cho mọi sản phẩm thuộc nhóm Áo (nhóm 4), nhưng trước tiên muốn biết câu lệnh sẽ sửa bao nhiêu dòng và hệ quản trị đọc bảng ra sao. Hãy xem kế hoạch thực tế của câu `UPDATE`, rồi bảo đảm rằng không giá nào bị thay đổi.

Gợi ý: transaction và `ROLLBACK`; kiểm tra lại giá của một sản phẩm nhóm 4 sau đó.

**Lời giải**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
EXPLAIN ANALYZE
UPDATE products SET price = price + 10 WHERE category_id = 4;
```

**Kế hoạch thực thi**

```text
╭─ Update ────────────────────╮
│ 1 row                       │
╰──────────────┒┎─────────────╯
╭─ Projection ─┚┖─────────────╮
│ Projections: price + 10,    │
│              rowid          │
│ 4 rows                      │
╰──────────────┒┎─────────────╯
╭─ Table Scan ─┚┖─────────────╮
│ Table: memory.main.products │
│ Type: Index Scan            │
│ Projections: price          │
│ Filters: category_id = 4    │
│ Row Groups Scanned: 0 / 1   │
│ 4 rows                      │
╰─────────────────────────────╯
```

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

```sql
SELECT price FROM products WHERE product_id = 1;
```

**Kết quả:**

| price |
|---|
| 150 |

Kế hoạch cho thấy 4 dòng được đọc rồi chuyển lên cho thao tác `Update` (hộp này ghi `1 row`, là dòng chứa số dòng đã sửa), và lần này hệ quản trị đọc bảng bằng *Index Scan*: trong môi trường học, mỗi khóa ngoại đi kèm một index, và `category_id` là một khóa ngoại. Sau `ROLLBACK`, áo thun nam basic vẫn giá 150 như cũ.
