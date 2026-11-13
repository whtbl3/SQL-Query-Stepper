# Quiz: Thiết kế bảng

Chương đầu tiên của khóa Advanced đưa bạn từ vai trò người **đọc** dữ liệu sang vai trò người **thiết kế** dữ liệu: tách một bảng một tờ thành các thực thể, tạo bảng với kiểu dữ liệu phù hợp, bảo vệ dữ liệu bằng khóa chính và khóa ngoại, rồi sửa cấu trúc bảng một cách an toàn. Bài quiz này gom lại câu hỏi của từng bài, rồi kết thúc bằng vài câu hỏi tổng hợp, mỗi câu là một tình huống thiết kế thật.

## Ôn lại quiz của từng bài

### A01 · Từ yêu cầu đến schema: tách bảng, tránh lặp dữ liệu

#### Câu 1

Trong bảng một tờ, khách hàng đổi số điện thoại nhưng người nhập liệu chỉ sửa ở một trong bốn dòng của khách đó. Đây là vấn đề nào?

- A. Xóa mất thông tin
- B. Sửa sót, khiến dữ liệu tự mâu thuẫn
- C. Không thêm được
- D. Sai kiểu dữ liệu

**Đáp án: B.** Cùng một thông tin được lưu ở nhiều nơi, và các nơi đó không còn khớp nhau.

#### Câu 2

Cửa hàng muốn ghi một sản phẩm mới chưa ai mua vào bảng một tờ, nơi mỗi dòng là một dòng của một đơn hàng. Vấn đề gì xảy ra?

- A. Không có vấn đề gì
- B. Không thêm được sản phẩm nếu không có đơn hàng, trừ khi để trống hoặc bịa ra các cột của đơn
- C. Sản phẩm bị xóa ngay sau khi thêm
- D. Bảng tự tách thành hai bảng

**Đáp án: B.** Khi thông tin của nhiều thực thể bị trộn vào một dòng, bạn không thể ghi thông tin của thực thể này mà không có thực thể kia.

#### Câu 3

Quan hệ giữa đơn hàng và sản phẩm là nhiều–nhiều. Cách thiết kế nào đúng?

- A. Thêm cột `ma_sp` vào bảng đơn hàng
- B. Thêm cột `ma_don` vào bảng sản phẩm
- C. Tạo một bảng ở giữa, mỗi dòng là một cặp (đơn hàng, sản phẩm), kèm số lượng và đơn giá
- D. Gom hai bảng thành một

**Đáp án: C.** A chỉ cho mỗi đơn một sản phẩm; B chỉ cho mỗi sản phẩm một đơn. Bảng ở giữa, như `order_items`, cho phép cả hai phía có nhiều.

#### Câu 4

Vì sao bảng dòng hàng nên lưu `don_gia`, dù bảng sản phẩm đã có giá niêm yết?

- A. Vì đó là dư thừa không cần thiết
- B. Vì giá niêm yết có thể thay đổi, còn đơn giá là giá tại thời điểm bán, cần giữ nguyên để lịch sử doanh thu đúng
- C. Vì bảng sản phẩm không được có cột giá
- D. Vì `JOIN` không lấy được giá từ bảng sản phẩm

**Đáp án: B.** Hai cột mang hai ý nghĩa khác nhau, nên đây là lặp lại có chủ đích.

#### Câu 5

Vì sao tên khách hàng không phải là một khóa tốt?

- A. Vì tên quá dài
- B. Vì hai khách có thể trùng tên, và tên có thể được sửa
- C. Vì tên có dấu
- D. Vì `JOIN` không chạy được với cột chuỗi

**Đáp án: B.** Khóa phải xác định duy nhất một dòng và nên ổn định theo thời gian. Một mã riêng, như `customer_id`, đáp ứng được cả hai điều đó.

### A02 · CREATE TABLE và kiểu dữ liệu

#### Câu 1

Nên dùng kiểu nào cho cột số điện thoại?

- A. `INTEGER`
- B. `DECIMAL(10, 0)`
- C. `VARCHAR`
- D. `DATE`

**Đáp án: C.** Số điện thoại không dùng để tính toán, và số 0 ở đầu sẽ bị mất nếu lưu bằng kiểu số.

#### Câu 2

Cột `gia` có kiểu `DECIMAL(5, 2)`. Giá trị nào **không** lưu được vào cột này?

- A. `12.5`
- B. `999.99`
- C. `1500`
- D. `0.01`

**Đáp án: C.** `DECIMAL(5, 2)` có 5 chữ số, trong đó 2 chữ số sau dấu phẩy, nên phần nguyên tối đa 3 chữ số: giá trị lớn nhất là 999.99.

#### Câu 3

Vì sao nên dùng `DECIMAL` thay cho `DOUBLE` cho số tiền?

- A. Vì `DECIMAL` lưu chính xác, còn `DOUBLE` lưu gần đúng và có thể gây sai số như `0.1 + 0.2 = 0.30000000000000004`
- B. Vì `DOUBLE` không lưu được số thập phân
- C. Vì `DECIMAL` luôn chiếm ít chỗ hơn
- D. Không có khác biệt

**Đáp án: A.** Với tiền, sai số dù rất nhỏ cũng không được chấp nhận.

#### Câu 4

Câu lệnh `CREATE TABLE ban_sao AS SELECT * FROM customers;` tạo ra bảng thế nào?

- A. Một bảng rỗng có cùng cấu trúc với `customers`
- B. Một bảng có cùng dữ liệu và kiểu cột, nhưng không có khóa chính và các ràng buộc của bảng gốc
- C. Một bảng giống hệt `customers`, kể cả ràng buộc
- D. Câu lệnh báo lỗi

**Đáp án: B.** `CREATE TABLE … AS` chép dữ liệu và kiểu, không chép ràng buộc.

#### Câu 5

Bạn chạy một câu `INSERT` có ba giá trị hợp lệ và một ngày không tồn tại, `DATE '2026-02-30'`. Điều gì xảy ra?

- A. Ba giá trị hợp lệ được lưu, ô ngày là `NULL`
- B. Cả câu lệnh bị từ chối, không có dòng nào được thêm
- C. Ngày được tự sửa thành ngày 28/02/2026
- D. Dòng được thêm, và lỗi chỉ hiện khi đọc dữ liệu

**Đáp án: B.** Chỉ cần một giá trị không hợp lệ là cả dòng bị từ chối.

### A03 · PRIMARY KEY, FOREIGN KEY và quan hệ

#### Câu 1

Khai báo `PRIMARY KEY` cho một cột bảo đảm điều gì?

- A. Giá trị của cột luôn tăng dần
- B. Giá trị của cột không trùng nhau và không `NULL`
- C. Cột phải là số nguyên
- D. Cột được tự động điền giá trị

**Đáp án: B.** Khóa chính không quy định kiểu dữ liệu hay cách sinh giá trị; nó chỉ bảo đảm mỗi dòng có một giá trị khóa duy nhất, khác `NULL`.

#### Câu 2

Bảng `khuyen_mai_san_pham` có khóa chính `(ma_km, product_id)` và đang có các dòng (1, 6) và (1, 7). Câu lệnh nào bị từ chối?

- A. `INSERT INTO khuyen_mai_san_pham VALUES (2, 6);`
- B. `INSERT INTO khuyen_mai_san_pham VALUES (1, 6);`
- C. `INSERT INTO khuyen_mai_san_pham VALUES (2, 7);`
- D. Không câu nào bị từ chối

**Đáp án: B.** Cặp (1, 6) đã tồn tại. A và C dùng lại từng giá trị riêng lẻ, nhưng là những cặp mới.

#### Câu 3

Bảng `order_items` có khóa ngoại `product_id` tham chiếu tới `products`. Câu lệnh thêm một dòng hàng với `product_id = 99`, trong khi không có sản phẩm nào mã 99, sẽ thế nào?

- A. Được thêm, với tên sản phẩm là `NULL`
- B. Bị từ chối vì vi phạm khóa ngoại
- C. Được thêm, và sản phẩm 99 được tự động tạo ra
- D. Được thêm, nhưng không hiện khi `JOIN`

**Đáp án: B.** Khóa ngoại yêu cầu giá trị phải tồn tại ở bảng cha.

#### Câu 4

Bạn cần tạo hai bảng: `khach_hang` và `don_hang`, trong đó `don_hang` có khóa ngoại tham chiếu tới `khach_hang`. Thứ tự nào đúng?

- A. Tạo `don_hang` trước, rồi `khach_hang`
- B. Tạo `khach_hang` trước, rồi `don_hang`
- C. Thứ tự nào cũng được
- D. Phải tạo cả hai trong cùng một câu lệnh

**Đáp án: B.** Bảng cha phải tồn tại trước khi bảng con tham chiếu tới nó. Khi xóa thì làm theo thứ tự ngược lại.

#### Câu 5

Vì sao `DROP TABLE khuyen_mai;` bị từ chối trong bài?

- A. Vì bảng còn dữ liệu
- B. Vì bảng `khuyen_mai_san_pham` có khóa ngoại tham chiếu tới nó
- C. Vì không được xóa bảng có khóa chính
- D. Vì thiếu từ khóa `CASCADE`

**Đáp án: B.** Xóa bảng cha sẽ để lại những tham chiếu trỏ vào hư không, nên hệ thống chặn lại.

### A04 · ALTER TABLE, DROP TABLE an toàn

#### Câu 1

Bảng `khuyen_mai` có 2 dòng. Sau câu lệnh `ALTER TABLE khuyen_mai ADD COLUMN ghi_chu VARCHAR;`, cột `ghi_chu` của hai dòng đó có giá trị gì?

- A. Chuỗi rỗng `''`
- B. `NULL`
- C. `'ghi_chu'`
- D. Câu lệnh báo lỗi vì bảng đã có dữ liệu

**Đáp án: B.** Không có `DEFAULT`, những dòng đã có nhận `NULL` cho cột mới.

#### Câu 2

Câu lệnh nào sẽ bị từ chối khi bảng `khuyen_mai` đã có dữ liệu?

- A. `ALTER TABLE khuyen_mai ADD COLUMN kenh VARCHAR DEFAULT 'online';`
- B. `ALTER TABLE khuyen_mai ADD COLUMN ma_nv INTEGER NOT NULL;`
- C. `ALTER TABLE khuyen_mai ADD COLUMN ghi_chu VARCHAR;`
- D. `ALTER TABLE khuyen_mai ADD COLUMN uu_tien INTEGER DEFAULT 0;`

**Đáp án: B.** Những dòng đã có sẽ nhận `NULL` cho cột mới, vi phạm `NOT NULL`.

#### Câu 3

Sau khi chạy `ALTER TABLE products RENAME COLUMN price TO gia;`, điều gì xảy ra với câu lệnh `SELECT price FROM products;` đã được lưu trong một báo cáo?

- A. Vẫn chạy bình thường
- B. Báo lỗi, vì cột `price` không còn tồn tại
- C. Trả về toàn `NULL`
- D. Tự động được sửa thành `SELECT gia FROM products;`

**Đáp án: B.** Đổi tên cột làm hỏng mọi câu lệnh đang dùng tên cũ. Đó là lý do đổi tên cột cần được lên kế hoạch.

#### Câu 4

Trong môi trường học, cách nào để thêm khóa ngoại cho một bảng đã có dữ liệu?

- A. `ALTER TABLE … ADD FOREIGN KEY …`
- B. Đổi tên bảng cũ, tạo bảng mới có khóa ngoại với tên cũ, chép dữ liệu sang bằng `INSERT … SELECT`, rồi xóa bảng cũ
- C. `ALTER TABLE … ADD PRIMARY KEY …`
- D. Không có cách nào

**Đáp án: B.** A chạy được trên PostgreSQL, MySQL hay SQL Server, nhưng chưa được hỗ trợ trong môi trường học.

#### Câu 5

Bảng `orders` được bảng `order_items` tham chiếu bằng khóa ngoại. Thứ tự nào xóa được cả hai bảng?

- A. `DROP TABLE orders;` rồi `DROP TABLE order_items;`
- B. `DROP TABLE order_items;` rồi `DROP TABLE orders;`
- C. Thứ tự nào cũng được
- D. Không xóa được bảng có khóa ngoại

**Đáp án: B.** Bảng con phải bị xóa trước, để không còn tham chiếu nào tới bảng cha.

## Câu hỏi tổng hợp

### Câu 1

Công ty muốn ghi lại kỹ năng của nhân viên: một nhân viên có nhiều kỹ năng (tiếng Anh, Excel, lái xe…), và một kỹ năng có ở nhiều nhân viên. Thiết kế nào đúng?

- A. Thêm vào bảng `employees` các cột `ky_nang_1`, `ky_nang_2`, `ky_nang_3`
- B. Thêm vào bảng `employees` một cột `ky_nang` chứa danh sách kỹ năng cách nhau bằng dấu phẩy
- C. Tạo bảng `ky_nang` (mỗi kỹ năng một dòng) và bảng `nhan_vien_ky_nang (employee_id, ma_kn)` với khóa chính là cặp hai cột, mỗi cột là một khóa ngoại
- D. Tạo bảng `ky_nang` có cột `employee_id`

**Đáp án: C.** Đây là quan hệ nhiều–nhiều, cần một bảng ở giữa. A giới hạn số kỹ năng và gây khó cho truy vấn ("ai biết Excel?" phải kiểm tra ba cột); B không cho kiểm tra hay nối theo từng kỹ năng; D chỉ cho mỗi kỹ năng một nhân viên.

### Câu 2

Chọn kiểu dữ liệu phù hợp nhất cho các cột: số lượng tồn kho, giá bán, ngày sinh, email, còn kinh doanh hay không.

- A. `INTEGER`, `DECIMAL(12, 2)`, `DATE`, `VARCHAR`, `BOOLEAN`
- B. `DECIMAL(12, 2)`, `DOUBLE`, `VARCHAR`, `VARCHAR`, `INTEGER`
- C. `INTEGER`, `INTEGER`, `TIMESTAMP`, `VARCHAR`, `VARCHAR`
- D. `VARCHAR` cho tất cả

**Đáp án: A.** Số lượng là số đếm; giá là tiền nên dùng `DECIMAL`; ngày sinh chỉ cần ngày; email là chữ; trạng thái đúng/sai dùng `BOOLEAN`.

### Câu 3

Bạn chạy lần lượt ba câu lệnh sau trên một database trống. Câu nào báo lỗi?

```sql
CREATE TABLE lop (ma_lop INTEGER PRIMARY KEY, ten_lop VARCHAR);
CREATE TABLE hoc_vien (ma_hv INTEGER PRIMARY KEY, ma_lop INTEGER REFERENCES lop (ma_lop));
INSERT INTO hoc_vien VALUES (1, 10);
```

- A. Câu thứ nhất
- B. Câu thứ hai
- C. Câu thứ ba, vì lớp 10 chưa tồn tại
- D. Không câu nào báo lỗi

**Đáp án: C.** Hai bảng được tạo đúng thứ tự (cha trước, con sau), nhưng học viên được xếp vào một lớp chưa có trong bảng `lop`, nên vi phạm khóa ngoại.

### Câu 4

Bảng `hoc_vien` đã có 200 dòng. Bạn muốn thêm cột `email`, bắt buộc phải có giá trị với mọi học viên mới. Cách làm nào hợp lý nhất?

- A. `ALTER TABLE hoc_vien ADD COLUMN email VARCHAR NOT NULL;`
- B. Thêm cột `email` cho phép `NULL`, điền email cho 200 học viên hiện có, rồi mới đặt ràng buộc `NOT NULL`
- C. Xóa bảng và tạo lại có cột `email NOT NULL`
- D. Không thể thêm cột bắt buộc vào bảng đã có dữ liệu

**Đáp án: B.** A bị từ chối vì 200 dòng hiện có sẽ nhận `NULL`. C làm mất dữ liệu. Cũng có thể dùng một `DEFAULT` tạm thời, nhưng một email mặc định giả thì không có nhiều ý nghĩa.

### Câu 5

Một đồng nghiệp viết đoạn lệnh "sao lưu rồi làm lại" như sau. Điều gì **mất** sau khi chạy xong?

```sql
CREATE TABLE products_sao_luu AS SELECT * FROM products;
```

- A. Dữ liệu của bảng `products`
- B. Không mất gì của bảng `products`; nhưng bản sao lưu không có khóa chính, `NOT NULL` hay khóa ngoại như bảng gốc
- C. Kiểu dữ liệu của các cột
- D. Bảng `products` bị đổi tên

**Đáp án: B.** `CREATE TABLE … AS SELECT` chỉ chép dữ liệu và kiểu. Nếu một ngày phải khôi phục từ bản sao lưu, bạn cần tạo lại các ràng buộc.

### Câu 6

Bạn cần xóa ba bảng: `products`, `order_items` (tham chiếu tới `products` và `orders`) và `orders`. Thứ tự nào chạy được?

- A. `products`, `orders`, `order_items`
- B. `order_items`, rồi `products` và `orders` theo thứ tự bất kỳ
- C. `orders`, `order_items`, `products`
- D. Không thể xóa bảng `products`

**Đáp án: B.** `order_items` là bảng con của cả hai bảng kia, nên phải bị xóa trước. Sau đó, `products` và `orders` không còn bị bảng nào tham chiếu, trừ khi còn bảng con khác như `reviews`.
