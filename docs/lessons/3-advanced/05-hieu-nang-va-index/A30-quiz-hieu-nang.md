# Quiz: Hiệu năng

Chương này nhìn vào một câu hỏi mới: không chỉ câu truy vấn trả về **cái gì**, mà hệ quản trị phải làm **bao nhiêu việc** để trả về nó. Bạn đã gặp index và cái giá của nó, sự khác nhau giữa hệ cho ứng dụng và hệ cho phân tích, cách đọc kế hoạch thực thi với `EXPLAIN` và `EXPLAIN ANALYZE`, cùng bốn thói quen viết truy vấn hiệu quả. Bài quiz này gom lại câu hỏi của từng bài, rồi kết thúc bằng vài câu hỏi tổng hợp.

## Ôn lại quiz của từng bài

### A27 · Index: tra cứu nhanh và cái giá của nó

#### Câu 1

Không có index, vì sao `SELECT … FROM customers WHERE phone = '0967812345'` phải đọc tới dòng cuối cùng, kể cả khi đã tìm thấy một khách khớp?

- A. Vì hệ quản trị luôn đọc bảng hai lần
- B. Vì không có gì bảo đảm rằng không còn khách nào khác có cùng số điện thoại
- C. Vì `WHERE` chỉ được kiểm tra sau khi đọc hết bảng
- D. Vì cột `phone` có thể là `NULL`

**Đáp án: B.** Cột `phone` không có ràng buộc `UNIQUE`, nên có thể có nhiều dòng khớp.

#### Câu 2

Index trên cột `phone` chứa gì?

- A. Một bản sao toàn bộ bảng `customers`, sắp xếp theo `phone`
- B. Các giá trị của cột `phone` đã sắp xếp, mỗi giá trị kèm vị trí của dòng tương ứng
- C. Chỉ những số điện thoại bị trùng
- D. Kết quả của những câu truy vấn đã chạy

**Đáp án: B.** Index chỉ chứa (các) cột được đánh index và vị trí dòng; phần còn lại của dòng được đọc từ bảng.

#### Câu 3

Bảng `don_hang` có 50 triệu dòng. Index nào **ít** có ích nhất?

- A. Index trên `ma_don`
- B. Index trên `ma_khach`, cột thường dùng để nối với bảng khách hàng
- C. Index trên `trang_thai`, cột chỉ có 4 giá trị khác nhau
- D. Index trên `ngay_dat`, cột thường dùng để lọc theo khoảng ngày

**Đáp án: C.** Mỗi trạng thái khớp với hàng triệu dòng, nên index gần như không giúp thu hẹp phạm vi tìm kiếm.

#### Câu 4

Một bảng nhật ký nhận hàng nghìn dòng mới mỗi giây, và hiếm khi được đọc. Thêm năm index cho bảng này sẽ gây ra điều gì?

- A. Ghi nhanh hơn
- B. Ghi chậm hơn, vì mỗi dòng mới phải được thêm vào cả năm index
- C. Không ảnh hưởng gì
- D. Bảng không nhận thêm dòng mới được nữa

**Đáp án: B.** Với bảng chủ yếu để ghi, mỗi index là một chi phí mà hầu như không bao giờ được đền bù.

#### Câu 5

Index trên `(customer_id, order_date)` giúp được câu truy vấn nào nhiều nhất?

- A. `WHERE order_date = DATE '2025-12-05'`
- B. `WHERE customer_id = 4 AND order_date >= DATE '2025-12-01'`
- C. `WHERE status = 'pending'`
- D. `WHERE total_amount > 5000`

**Đáp án: B.** Index sắp xếp theo `customer_id` trước, nên điều kiện trên `customer_id` phải có mặt thì index mới thu hẹp được phạm vi; A chỉ có cột thứ hai.

### A28 · Đọc EXPLAIN và EXPLAIN ANALYZE

#### Câu 1

Khác biệt chính giữa `EXPLAIN` và `EXPLAIN ANALYZE` là gì?

- A. `EXPLAIN` chỉ dùng được với `SELECT`
- B. `EXPLAIN` chỉ in kế hoạch dự kiến; `EXPLAIN ANALYZE` chạy thật câu lệnh và in thêm số dòng, thời gian thực tế
- C. `EXPLAIN ANALYZE` chạy nhanh hơn
- D. Không có khác biệt

**Đáp án: B.** Vì chạy thật, `EXPLAIN ANALYZE` cho số liệu chính xác, nhưng cũng tốn thời gian như chính câu lệnh, và thay đổi dữ liệu nếu đó là câu `UPDATE`, `DELETE`.

#### Câu 2

Trong một kế hoạch thực thi, thao tác nào được thực hiện **đầu tiên**?

- A. Thao tác ở trên cùng
- B. Các thao tác đọc bảng ở dưới cùng
- C. Thao tác sắp xếp
- D. Không xác định được

**Đáp án: B.** Dữ liệu chảy từ dưới lên: các thao tác đọc bảng tạo ra dòng, các thao tác phía trên xử lý tiếp.

#### Câu 3

Trong hộp `Seq Scan` của bảng `products`, dòng `Filters: price > 1000` cho biết điều gì?

- A. Kết quả được sắp xếp theo giá
- B. Điều kiện `price > 1000` được áp dụng ngay lúc đọc bảng, nên các dòng không thỏa bị loại sớm
- C. Có một index trên cột `price`
- D. Chỉ 1000 dòng đầu được đọc

**Đáp án: B.** Lọc càng sớm, các thao tác phía trên càng phải xử lý ít dòng.

#### Câu 4

Một hộp trong kế hoạch ghi `~12 rows` khi chạy `EXPLAIN`, nhưng `EXPLAIN ANALYZE` cho thấy thao tác đó tạo ra 2 triệu dòng. Điều này gợi ý gì?

- A. Câu truy vấn bị lỗi
- B. Ước tính của bộ tối ưu rất sai, nên kế hoạch được chọn có thể không phù hợp
- C. `EXPLAIN ANALYZE` đếm sai
- D. Không có ý nghĩa gì

**Đáp án: B.** Bộ tối ưu chọn kế hoạch dựa trên ước tính; ước tính sai thường dẫn tới lựa chọn sai, chẳng hạn một cách nối hợp với ít dòng nhưng rất chậm với nhiều dòng.

#### Câu 5

Bạn muốn xem kế hoạch thực tế của `DELETE FROM reviews WHERE rating < 3;` mà không mất dữ liệu. Cách nào đúng?

- A. Chạy `EXPLAIN ANALYZE DELETE …` trực tiếp
- B. Chạy `EXPLAIN ANALYZE DELETE …` giữa `BEGIN TRANSACTION` và `ROLLBACK`
- C. Không thể xem kế hoạch của `DELETE`
- D. Chạy `DELETE` trước, rồi `EXPLAIN ANALYZE`

**Đáp án: B.** A xóa dữ liệu thật. Nếu chỉ cần kế hoạch dự kiến, `EXPLAIN DELETE …` không có `ANALYZE` cũng an toàn.

### A29 · Viết truy vấn hiệu quả

#### Câu 1

Trên một hệ lưu theo cột, vì sao `SELECT order_id, total_amount FROM orders` thường nhanh hơn `SELECT * FROM orders`?

- A. Vì nó trả về ít dòng hơn
- B. Vì hệ chỉ phải đọc hai cột thay vì mọi cột
- C. Vì `SELECT *` luôn bỏ qua index
- D. Vì `*` phải được dịch ra tên cột

**Đáp án: B.** Số dòng như nhau; khác biệt nằm ở lượng dữ liệu phải đọc.

#### Câu 2

Câu truy vấn nào đặt điều kiện ở đúng chỗ?

- A. `SELECT status, COUNT(*) FROM orders GROUP BY status HAVING status <> 'cancelled';`
- B. `SELECT status, COUNT(*) FROM orders WHERE status <> 'cancelled' GROUP BY status;`
- C. `SELECT status, COUNT(*) FROM orders WHERE COUNT(*) > 5 GROUP BY status;`
- D. `SELECT status, COUNT(*) FROM orders GROUP BY status WHERE status <> 'cancelled';`

**Đáp án: B.** `status <> 'cancelled'` là điều kiện trên từng dòng, nên thuộc về `WHERE`. A cho cùng kết quả nhưng lọc sau khi gộp; C và D báo lỗi.

#### Câu 3

Một khách có 4 đơn hàng và 5 đánh giá. Nối `customers` với cả `orders` lẫn `reviews` theo `customer_id`, khách này tạo ra bao nhiêu dòng trung gian?

- A. 4
- B. 5
- C. 9
- D. 20

**Đáp án: D.** Mỗi đơn hàng được ghép với mỗi đánh giá: 4 × 5. `COUNT(o.order_id)` khi đó sẽ ra 20 thay vì 4.

#### Câu 4

Cách viết nào giúp một index trên `order_date` được sử dụng?

- A. `WHERE EXTRACT(MONTH FROM order_date) = 12 AND EXTRACT(YEAR FROM order_date) = 2025`
- B. `WHERE CAST(order_date AS VARCHAR) LIKE '2025-12-%'`
- C. `WHERE order_date >= DATE '2025-12-01' AND order_date < DATE '2026-01-01'`
- D. Cả ba như nhau

**Đáp án: C.** Chỉ C để cột `order_date` đứng một mình, nên index sắp xếp theo ngày dùng được ngay.

#### Câu 5

Cách viết lại nào **sai** về kết quả?

- A. `price * 1000 > 5000000` thành `price > 5000`
- B. `total_amount + 100 >= 600` thành `total_amount >= 500`
- C. `EXTRACT(YEAR FROM hire_date) < 2020` thành `hire_date < DATE '2020-01-01'`
- D. `EXTRACT(YEAR FROM hire_date) = 2020` thành `hire_date = DATE '2020-01-01'`

**Đáp án: D.** Năm 2020 là cả một khoảng ngày, nên phải viết `hire_date >= DATE '2020-01-01' AND hire_date < DATE '2021-01-01'`. Viết lại điều kiện phải giữ nguyên kết quả.

## Câu hỏi tổng hợp

### Câu 1

Bảng `luot_xem` có 100 000 dòng. Câu truy vấn tính tổng thời gian xem của mỗi sản phẩm cho kế hoạch sau:

```sql
EXPLAIN ANALYZE
SELECT p.product_name, SUM(l.so_giay) AS tong_giay
FROM luot_xem l
JOIN products p ON p.product_id = l.product_id
GROUP BY p.product_name;
```

**Kế hoạch thực thi**

```text
╭─ Hash Group By ─────────────────────╮
│ Groups: #0                          │
│ Aggregates: sum(#1)                 │
│ 20 rows                             │
╰──────────────────┒┎─────────────────╯
╭─ Projection ─────┚┖─────────────────╮
│ Projections: product_name, so_giay  │
│ 100,000 rows                        │
╰──────────────────┒┎─────────────────╯
╭─ Hash Join ──────┚┖─────────────────╮
│ Join Type: INNER                    │
│ Conditions: product_id = product_id │
│ 100,000 rows                        │
╰──────────────────┰┰─────────────────╯
                   ┃┠───────────────────────────────────╮
╭─ Table Scan ─────┚┖─────────────────╮  ╭─ Table Scan ─┴──────────────╮
│ Table: memory.main.luot_xem         │  │ Table: memory.main.products │
│ Type: Sequential Scan               │  │ Type: Sequential Scan       │
│ Projections: product_id, so_giay    │  │ Projections: product_id,    │
│ Row Groups Scanned: 1 / 1           │  │              product_name   │
│ 100,000 rows                        │  │ Row Groups Scanned: 1 / 1   │
╰─────────────────────────────────────╯  │ 20 rows                     │
                                         ╰─────────────────────────────╯
```

Cách viết lại nào làm giảm nhiều nhất số dòng mà phép nối phải xử lý?

- A. Thêm một index trên `products (product_id)`
- B. Gộp `luot_xem` theo `product_id` trong một truy vấn con, rồi mới nối với `products`
- C. Đổi `SUM(l.so_giay)` thành `SUM(so_giay)`
- D. Thêm `ORDER BY tong_giay DESC`

**Đáp án: B.** Kế hoạch cho thấy cả 100 000 dòng đi qua `Hash Join`, chỉ để rồi bị gộp thành 20 dòng. Gộp trước, mỗi sản phẩm chỉ còn một dòng, và phép nối chỉ còn xử lý 20 dòng. A không giúp gì: bảng `products` chỉ có 20 dòng, và đã có khóa chính.

### Câu 2

Trên một hệ cho ứng dụng, bảng `don_hang` có 50 triệu dòng, và câu truy vấn sau của trang "Lịch sử mua hàng" chạy rất chậm:

```sql
SELECT *
FROM don_hang
WHERE ma_khach = 123
  AND EXTRACT(YEAR FROM ngay_dat) = 2025;
```

Tổ hợp thay đổi nào hợp lý nhất?

- A. Thêm index trên `trang_thai`
- B. Tạo index trên `(ma_khach, ngay_dat)`, viết lại điều kiện năm thành một khoảng ngày trên `ngay_dat`, và chỉ chọn những cột mà trang web hiển thị
- C. Xóa khóa chính của `don_hang` để ghi nhanh hơn
- D. Chuyển điều kiện sang `HAVING`

**Đáp án: B.** Index cho phép đi thẳng tới đơn của khách 123 và trong đúng khoảng ngày, nhưng chỉ khi `ngay_dat` đứng một mình trong điều kiện. Bớt cột giảm lượng dữ liệu gửi về ứng dụng. A vô ích vì câu truy vấn không lọc theo trạng thái; C và D không liên quan, và C còn làm mất một ràng buộc quan trọng.

### Câu 3

Cần viết lại `WHERE EXTRACT(YEAR FROM ngay) = 2024 AND EXTRACT(MONTH FROM ngay) = 2` sao cho cột `ngay` đứng một mình. Cách nào đúng?

- A. `WHERE ngay >= DATE '2024-02-01' AND ngay <= DATE '2024-02-28'`
- B. `WHERE ngay >= DATE '2024-02-01' AND ngay < DATE '2024-03-01'`
- C. `WHERE ngay BETWEEN DATE '2024-02-01' AND DATE '2024-03-01'`
- D. `WHERE ngay > DATE '2024-02-01' AND ngay < DATE '2024-03-01'`

**Đáp án: B.** Năm 2024 là năm nhuận, nên A bỏ sót ngày 29/02; C lấy thừa ngày 01/03; D bỏ sót ngày 01/02. Viết "từ ngày đầu tháng, tới **trước** ngày đầu tháng sau" thì không cần biết tháng có bao nhiêu ngày.

### Câu 4

Hai bảng trong cùng một hệ thống: `cam_bien` nhận 5000 dòng mới mỗi giây từ các thiết bị và gần như chỉ được đọc trong báo cáo cuối tháng; `san_pham` có 2000 dòng, hiếm khi thay đổi, nhưng được tra theo mã và theo tên hàng nghìn lần mỗi phút. Chiến lược index nào hợp lý?

- A. Thật nhiều index cho cả hai bảng
- B. Rất ít index cho `cam_bien`, vì mỗi index làm chậm việc ghi; còn `san_pham` thì có index cho những cột hay được tra cứu
- C. Không index nào cho cả hai bảng
- D. Index cho mọi cột của `cam_bien`, không index nào cho `san_pham`

**Đáp án: B.** Index đánh đổi tốc độ ghi lấy tốc độ đọc. Với bảng ghi nhiều đọc ít, cái giá lớn hơn lợi ích; với bảng đọc nhiều ghi ít, điều ngược lại.

### Câu 5

Bạn nghi một câu `UPDATE` chậm vì bộ tối ưu ước tính sai số dòng. Cách kiểm tra nào vừa cho câu trả lời, vừa an toàn với dữ liệu?

- A. Chạy `EXPLAIN UPDATE …` và so số dòng ước tính với số dòng thực tế trong kế hoạch
- B. Chạy `EXPLAIN ANALYZE UPDATE …` giữa `BEGIN TRANSACTION` và `ROLLBACK`, rồi so số dòng ước tính của `EXPLAIN` với số dòng thực tế của `EXPLAIN ANALYZE`
- C. Chạy `EXPLAIN ANALYZE UPDATE …` trực tiếp
- D. Chạy câu `UPDATE` hai lần và so thời gian

**Đáp án: B.** `EXPLAIN` chỉ có ước tính, nên A không có gì để so. C đúng về số liệu nhưng sửa dữ liệu thật. D vừa sửa dữ liệu hai lần, vừa dựa vào thời gian, một thước đo dao động.

### Câu 6

Ghép mỗi công việc với loại hệ quản trị phù hợp hơn:

1. Ứng dụng bán hàng: mỗi giây hàng trăm lần thêm đơn, sửa tồn kho, tra một khách theo số điện thoại.
2. Bảng điều khiển phân tích: doanh thu theo tháng, theo vùng, theo nhóm sản phẩm, trên toàn bộ dữ liệu ba năm.

- A. 1: hệ lưu theo cột; 2: hệ lưu theo dòng
- B. 1: hệ lưu theo dòng, dựa nhiều vào index; 2: hệ lưu theo cột, dựa vào việc quét nhanh từng cột
- C. Cả hai: hệ lưu theo cột
- D. Cả hai: không cần database

**Đáp án: B.** Công việc 1 đọc và ghi trọn vẹn từng dòng nhỏ, theo khóa; công việc 2 đọc vài cột của hàng triệu dòng. Trong thực tế, nhiều công ty dùng cả hai: hệ cho ứng dụng ghi nhận giao dịch, rồi dữ liệu được chép định kỳ sang hệ cho phân tích để làm báo cáo.
