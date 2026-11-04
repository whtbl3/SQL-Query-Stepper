# Quiz: Views

Chương này giới thiệu view, một câu truy vấn được đặt tên và dùng lại như một bảng. Bạn đã tạo, sửa, xóa view, xây view trên view, thấy cách hệ quản trị thay view bằng định nghĩa của nó khi chạy, và dùng view cho ba việc: gói các phép nối thành một lớp nghiệp vụ, làm giao diện ổn định trước những thay đổi cấu trúc, và che giấu dữ liệu nhạy cảm. Bạn cũng đã biết view không lưu dữ liệu, không ghi được trong môi trường học, và khi nào nên thay nó bằng một bảng tổng hợp. Bài quiz này gom lại câu hỏi của từng bài, rồi kết thúc bằng vài câu hỏi tổng hợp.

## Ôn lại quiz của từng bài

### A32 · CREATE VIEW

#### Câu 1

Một view lưu gì trong database?

- A. Một bản sao kết quả tại thời điểm tạo view
- B. Câu truy vấn định nghĩa nó; kết quả được tính lại mỗi khi view được đọc
- C. Một index trên các bảng mà nó dùng
- D. Không lưu gì cả; view mất đi khi đóng phiên làm việc

**Đáp án: B.** Vì vậy view luôn phản ánh dữ liệu hiện tại.

#### Câu 2

View `v_don_doanh_thu` được tạo khi có 29 đơn đã giao. Sau đó, một đơn khác chuyển sang trạng thái đã giao. `SELECT COUNT(*) FROM v_don_doanh_thu` trả về bao nhiêu?

- A. 29, vì view được tạo khi có 29 đơn
- B. 30
- C. Báo lỗi, vì view cần được tạo lại
- D. 0

**Đáp án: B.** View chạy lại câu truy vấn của nó trên dữ liệu hiện tại. Một bảng tạo bằng `CREATE TABLE … AS SELECT` thì vẫn chỉ có 29 dòng.

#### Câu 3

Bạn muốn **thêm** một cột vào view `v_don_doanh_thu` đã có. Câu lệnh nào phù hợp?

- A. `ALTER TABLE v_don_doanh_thu ADD COLUMN payment_method VARCHAR;`
- B. `CREATE OR REPLACE VIEW v_don_doanh_thu AS SELECT …, payment_method FROM orders WHERE status = 'delivered';`
- C. `INSERT INTO v_don_doanh_thu (payment_method) …`
- D. `UPDATE v_don_doanh_thu SET payment_method = …`

**Đáp án: B.** Các cột của view đến từ câu `SELECT` định nghĩa nó, nên muốn thêm cột thì phải viết lại câu `SELECT` đó.

#### Câu 4

Vì sao dùng view thường **không** làm câu truy vấn chậm hơn so với viết thẳng câu truy vấn gốc?

- A. Vì view được lưu sẵn kết quả
- B. Vì hệ quản trị thay view bằng định nghĩa của nó, rồi tối ưu cả câu truy vấn như bình thường
- C. Vì view luôn có index
- D. Vì view chỉ đọc 10 dòng đầu

**Đáp án: B.** Trong kế hoạch thực thi, view biến mất, chỉ còn các bảng gốc.

#### Câu 5

Lợi ích lớn nhất của việc đặt quy tắc "doanh thu chỉ tính đơn đã giao" vào một view là gì?

- A. Báo cáo chạy nhanh hơn
- B. Quy tắc được viết ở đúng một nơi; khi nó thay đổi, chỉ cần sửa view, và mọi báo cáo dùng view đều thay đổi theo
- C. Dữ liệu được bảo vệ khỏi việc bị xóa
- D. Không cần dùng `WHERE` nữa

**Đáp án: B.** Đây là lý do chính để dùng view: một định nghĩa duy nhất cho mọi người.

### A33 · View để tái sử dụng, phân quyền và cập nhật

#### Câu 1

Vì sao đọc dữ liệu qua view `v_danh_ba_nv` thay vì trực tiếp từ bảng `nhan_vien` giúp ứng dụng ít bị ảnh hưởng khi bảng thay đổi cấu trúc?

- A. Vì view lưu một bản sao dữ liệu
- B. Vì khi bảng thay đổi, chỉ cần sửa view sao cho các cột của nó giữ nguyên tên và ý nghĩa
- C. Vì view tự động cập nhật theo tên cột mới
- D. Vì bảng không thể thay đổi khi có view

**Đáp án: B.** View là hợp đồng giữa người dùng và dữ liệu; người viết view giữ cho hợp đồng đó không đổi.

#### Câu 2

Trong môi trường học, bạn xóa một cột mà một view đang dùng. Chuyện gì xảy ra?

- A. Câu lệnh xóa cột bị chặn
- B. Cột bị xóa; view chỉ báo lỗi khi có người đọc nó
- C. View tự động bỏ cột đó
- D. View bị xóa theo

**Đáp án: B.** PostgreSQL thì chặn câu lệnh xóa cột, trừ khi có `CASCADE`.

#### Câu 3

Làm sao để nhân viên tra được danh bạ đồng nghiệp mà không xem được lương?

- A. Xóa cột lương
- B. Tạo một view không có cột lương, cấp quyền đọc view cho nhân viên, và không cấp quyền đọc bảng gốc
- C. Đặt cột lương thành `NULL`
- D. Tạo một bảng sao chép không có cột lương mỗi ngày

**Đáp án: B.** D cũng che được lương, nhưng bảng sao chép sẽ cũ đi giữa hai lần chép.

#### Câu 4

View nào **không thể** cập nhật được, ở bất kỳ hệ nào?

- A. `SELECT employee_id, full_name, phone FROM nhan_vien`
- B. `SELECT customer_id, COUNT(*) AS so_don FROM orders GROUP BY customer_id`
- C. `SELECT * FROM products WHERE category_id = 7`
- D. `SELECT order_id, status FROM orders`

**Đáp án: B.** Một dòng của view gộp nhóm ứng với nhiều dòng của bảng gốc, nên không có cách hiểu duy nhất cho việc sửa nó.

#### Câu 5

Một báo cáo tổng hợp chạy mất vài phút, được xem hàng trăm lần mỗi ngày, trong khi dữ liệu gốc chỉ thay đổi mỗi đêm. Cách nào hợp lý nhất?

- A. Một view thông thường
- B. Một materialized view, hay một bảng tổng hợp, được làm mới mỗi đêm sau khi dữ liệu thay đổi
- C. Chạy câu truy vấn gốc mỗi lần có người xem
- D. Xóa bớt dữ liệu cũ

**Đáp án: B.** Dữ liệu chỉ đổi mỗi đêm, nên một kết quả được tính sẵn mỗi đêm luôn đúng trong suốt ngày hôm sau, và đọc nhanh hơn rất nhiều.

## Câu hỏi tổng hợp

### Câu 1

Bạn chạy lần lượt các câu lệnh sau:

```sql
CREATE VIEW v_da_giao AS
SELECT order_id, total_amount FROM orders WHERE status = 'delivered';

CREATE VIEW v_tong_da_giao AS
SELECT COUNT(*) AS so_don, SUM(total_amount) AS tong FROM v_da_giao;

CREATE TABLE bc_tong_da_giao AS SELECT * FROM v_tong_da_giao;

UPDATE orders SET status = 'delivered' WHERE order_id = 35;
```

Lúc đầu có 29 đơn đã giao, và đơn 35 có tổng tiền 5990. Sau câu lệnh cuối, `v_tong_da_giao` và `bc_tong_da_giao` cho biết bao nhiêu đơn?

- A. Cả hai cho 29
- B. Cả hai cho 30
- C. `v_tong_da_giao` cho 30; `bc_tong_da_giao` vẫn cho 29
- D. `v_tong_da_giao` cho 29; `bc_tong_da_giao` cho 30

**Đáp án: C.** View, kể cả view xây trên view, luôn tính lại trên dữ liệu hiện tại: 30 đơn, tổng 76410. Bảng tạo bằng `CREATE TABLE … AS` là bức ảnh chụp lúc tạo: vẫn 29 đơn, tổng 70420.

### Câu 2

Tiếp tục Câu 1: trong môi trường học, bạn chạy `DROP VIEW v_da_giao;`. Chuyện gì xảy ra?

- A. Câu lệnh bị chặn, vì `v_tong_da_giao` đang dùng view này
- B. `v_da_giao` bị xóa; `v_tong_da_giao` vẫn còn, nhưng sẽ báo lỗi khi được đọc
- C. Cả hai view bị xóa
- D. Bảng `orders` bị xóa theo

**Đáp án: B.** Môi trường học, giống MySQL, không kiểm tra sự phụ thuộc giữa các view khi xóa. PostgreSQL thì chặn câu lệnh, trừ khi bạn viết `DROP VIEW v_da_giao CASCADE`, và khi đó `v_tong_da_giao` cũng bị xóa theo. Không hệ nào xóa dữ liệu của `orders` khi xóa một view.

### Câu 3

Định nghĩa view nào là cách viết tốt nhất?

- A. `CREATE VIEW v_dong AS SELECT o.order_id, oi.order_id, oi.quantity * oi.unit_price FROM orders o JOIN order_items oi ON oi.order_id = o.order_id;`
- B. `CREATE VIEW v_dong AS SELECT o.order_id, oi.product_id, oi.quantity * oi.unit_price AS thanh_tien FROM orders o JOIN order_items oi ON oi.order_id = o.order_id;`
- C. `CREATE VIEW v_dong AS SELECT * FROM orders o JOIN order_items oi ON oi.order_id = o.order_id ORDER BY o.order_id;`
- D. `CREATE VIEW v_dong AS SELECT oi.quantity * oi.unit_price FROM order_items oi;`

**Đáp án: B.** A có hai cột cùng tên `order_id` và một cột biểu thức không tên. Môi trường học tự đổi tên cột trùng thành `order_id_1` và đặt tên biểu thức theo chính nó, nhưng PostgreSQL báo lỗi với cột trùng tên; dù ở hệ nào, người dùng view cũng không nên phải đoán tên cột. C đưa vào mọi cột của hai bảng, trong đó có hai cột `order_id`, và dựa vào `ORDER BY` trong view. D có một cột không tên và không có gì để biết dòng nào thuộc đơn nào.

### Câu 4

Các báo cáo được xây theo từng tầng: `v_don_doanh_thu` (đơn được tính doanh thu), rồi `v_doanh_thu_thang` và `v_doanh_thu_khach` xây trên nó, rồi một bảng điều khiển đọc hai view sau. Ban giám đốc quyết định không tính doanh thu của những đơn thanh toán khi nhận hàng (`'cod'`) cho tới khi tiền về. Bạn nên sửa ở đâu?

- A. Sửa cả ba view và câu truy vấn của bảng điều khiển
- B. Chỉ sửa `v_don_doanh_thu`
- C. Chỉ sửa câu truy vấn của bảng điều khiển
- D. Xóa các đơn `'cod'` khỏi bảng `orders`

**Đáp án: B.** Quy tắc "đơn nào được tính doanh thu" nằm ở đúng một nơi; mọi tầng phía trên tự động thừa hưởng nó. C làm bảng điều khiển khác với mọi báo cáo khác dùng hai view kia; D làm mất dữ liệu thật.

### Câu 5

Trưởng phòng Kinh doanh cần xem lương của nhân viên trong phòng mình, nhưng không được xem lương của các phòng khác. Trên một hệ có phân quyền, cách nào đúng?

- A. Cấp quyền đọc bảng `employees`, và dặn chỉ xem phòng mình
- B. Tạo view `SELECT … FROM employees WHERE department_id = 2`, cấp quyền đọc view đó, và không cấp quyền đọc bảng `employees`
- C. Tạo một bảng sao chép lương phòng Kinh doanh mỗi tháng
- D. Xóa lương của các phòng khác

**Đáp án: B.** View giới hạn cả cột lẫn dòng; quyền truy cập bảo đảm rằng người dùng không thể đi vòng qua view. C hoạt động nhưng dữ liệu sẽ cũ đi giữa hai lần chép.

### Câu 6

Một đồng nghiệp đề xuất: "Câu truy vấn doanh thu theo nhóm sản phẩm chậm quá, hãy biến nó thành view để chạy nhanh hơn." Nhận xét nào đúng?

- A. Đúng, view luôn nhanh hơn câu truy vấn gốc
- B. Không đúng: view chạy lại câu truy vấn của nó mỗi lần được đọc, với cùng một kế hoạch thực thi; muốn nhanh hơn, cần một materialized view hay một bảng tổng hợp, hoặc tối ưu chính câu truy vấn
- C. Đúng, vì view có index riêng
- D. Không đúng, vì view luôn chậm hơn câu truy vấn gốc

**Đáp án: B.** Như `EXPLAIN` ở bài A32 cho thấy, view biến mất trong kế hoạch thực thi. View giúp viết gọn và nhất quán, không giúp chạy nhanh hơn.
