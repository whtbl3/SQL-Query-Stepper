# Quiz: Metadata và SQL an toàn

Chương này cho bạn hai năng lực mới. Thứ nhất, hỏi chính database về cấu trúc của nó qua `information_schema`: có những bảng và view nào, mỗi bảng có những cột nào, khóa chính gồm những cột nào, khóa ngoại trỏ tới đâu. Thứ hai, viết câu lệnh sao cho dữ liệu của người dùng không bao giờ trở thành mã lệnh, bằng truy vấn tham số hóa. Bài quiz này gom lại câu hỏi của từng bài, rồi kết thúc bằng vài câu hỏi tổng hợp.

## Ôn lại quiz của từng bài

### A36 · information_schema: database tự mô tả chính nó

#### Câu 1

Metadata là gì?

- A. Dữ liệu đã bị xóa nhưng còn lưu lại
- B. Dữ liệu mô tả cấu trúc của database: bảng, cột, kiểu, ràng buộc
- C. Bản sao lưu của database
- D. Dữ liệu được nén

**Đáp án: B.** Metadata trả lời câu hỏi "database này được tổ chức thế nào", chứ không phải "database này chứa gì".

#### Câu 2

Vì sao nên thêm `WHERE table_schema = 'main'` (hay `'public'` trên PostgreSQL) khi đọc `information_schema.tables`?

- A. Vì không có điều kiện đó, câu truy vấn báo lỗi
- B. Vì trên nhiều hệ, view này còn liệt kê các bảng hệ thống thuộc những schema khác
- C. Vì `information_schema` chỉ có một schema
- D. Vì điều kiện đó làm câu truy vấn chạy nhanh hơn

**Đáp án: B.** Lọc theo schema giữ lại đúng những bảng của ứng dụng.

#### Câu 3

Câu truy vấn nào liệt kê các cột **được phép** `NULL` của bảng `customers`?

- A. `SELECT column_name FROM information_schema.columns WHERE table_name = 'customers' AND is_nullable = 'YES';`
- B. `SELECT column_name FROM customers WHERE column_name IS NULL;`
- C. `SELECT * FROM information_schema.tables WHERE table_name = 'customers';`
- D. `DESCRIBE information_schema.columns;`

**Đáp án: A.** B đọc dữ liệu của bảng `customers` và báo lỗi, vì bảng không có cột nào tên `column_name`; C chỉ có một dòng cho cả bảng.

#### Câu 4

Trong môi trường học, bảng `orders` có 5 cột `NOT NULL`, một khóa chính và hai khóa ngoại. `information_schema.table_constraints` có bao nhiêu dòng loại `CHECK` cho bảng này?

- A. 0
- B. 2
- C. 5
- D. 8

**Đáp án: C.** Mỗi `NOT NULL` hiện ra như một ràng buộc `CHECK`. Trên PostgreSQL, câu trả lời sẽ là 0.

#### Câu 5

Ưu điểm chính của `information_schema` so với lệnh `DESCRIBE` là gì?

- A. Nó chạy nhanh hơn
- B. Nó có trên hầu hết các hệ, và là các view có thể lọc, nối, gộp nhóm bằng SQL thông thường
- C. Nó cho phép sửa cấu trúc bảng
- D. Nó hiển thị cả dữ liệu của bảng

**Đáp án: B.** `information_schema` chỉ để đọc; muốn sửa cấu trúc, bạn vẫn dùng `ALTER TABLE`.

### A37 · Truy vấn cấu trúc: khóa và quan hệ

#### Câu 1

Vì sao cần `key_column_usage`, khi `table_constraints` đã cho biết bảng nào có khóa chính?

- A. Vì `table_constraints` không có tên bảng
- B. Vì `table_constraints` không cho biết ràng buộc gồm những cột nào
- C. Vì `key_column_usage` chạy nhanh hơn
- D. Không cần; hai view chứa cùng thông tin

**Đáp án: B.** Một ràng buộc có thể gồm nhiều cột, nên các cột được ghi ở một view riêng, mỗi cột một dòng.

#### Câu 2

Khóa chính của `order_items` xuất hiện trong `key_column_usage` thế nào?

- A. Một dòng, với cột `order_id`
- B. Hai dòng: `order_id` ở vị trí 1 và `product_id` ở vị trí 2
- C. Hai dòng, cùng vị trí 1
- D. Không xuất hiện, vì khóa ghép không được ghi lại

**Đáp án: B.** Mỗi cột của khóa ghép là một dòng, và `ordinal_position` giữ thứ tự của chúng.

#### Câu 3

Trong `referential_constraints`, cột `unique_constraint_name` chứa gì?

- A. Tên bảng cha
- B. Tên cột khóa ngoại
- C. Tên khóa chính, hay khóa duy nhất, mà khóa ngoại trỏ tới
- D. Tên của chính khóa ngoại

**Đáp án: C.** Muốn biết bảng và cột cha, bạn tra tiếp tên khóa đó trong `key_column_usage`.

#### Câu 4

Cột `delete_rule` của một khóa ngoại ghi `NO ACTION`. Điều này nghĩa là gì?

- A. Xóa dòng cha sẽ xóa theo các dòng con
- B. Xóa dòng cha đang được tham chiếu sẽ bị chặn
- C. Khóa ngoại không được kiểm tra
- D. Các dòng con được đặt thành `NULL`

**Đáp án: B.** Đây là hành vi mặc định mà bạn đã gặp ở bài A18; `CASCADE` và `SET NULL` sẽ hiện ra với chính tên của chúng.

#### Câu 5

Cột `manager_id` của `employees` trỏ tới một nhân viên khác, nhưng không xuất hiện trong bản đồ quan hệ. Vì sao?

- A. Vì một bảng không thể trỏ tới chính nó
- B. Vì không có khóa ngoại nào được khai báo cho cột này
- C. Vì cột này có giá trị `NULL`
- D. Vì `information_schema` bỏ qua các cột tên `manager_id`

**Đáp án: B.** Một bảng hoàn toàn có thể có khóa ngoại trỏ tới chính nó; nhưng metadata chỉ ghi lại những gì được khai báo.

### A38 · Truy vấn tham số hóa và SQL injection

#### Câu 1

Nguyên nhân gốc rễ của SQL injection là gì?

- A. Database có lỗi bảo mật
- B. Dữ liệu người dùng được ghép vào văn bản câu lệnh SQL, nên có thể thay đổi cấu trúc câu lệnh
- C. Người dùng gõ email sai định dạng
- D. Câu lệnh SQL quá dài

**Đáp án: B.** Database chạy đúng những gì nó nhận được; vấn đề là thứ nó nhận được đã bị người dùng viết lại.

#### Câu 2

Ứng dụng ghép `'SELECT * FROM orders WHERE order_id = ' + ma_don`. Người dùng gửi `ma_don` là `5 OR 1=1`. Câu lệnh tạo ra trả về gì?

- A. Đơn hàng 5
- B. Mọi đơn hàng
- C. Không có đơn nào
- D. Báo lỗi, vì không có dấu nháy

**Đáp án: B.** Không cần dấu nháy: với giá trị số, chỉ cần nối thêm một điều kiện luôn đúng. Đây là lý do không được ghép chuỗi kể cả với những giá trị "là số".

#### Câu 3

Với `PREPARE tim_khach AS SELECT … FROM customers WHERE email = $1;`, câu lệnh `EXECUTE tim_khach('x'' OR ''1''=''1');` trả về gì?

- A. Mọi khách hàng
- B. Không có khách nào, vì cả chuỗi được so sánh như một email
- C. Báo lỗi cú pháp
- D. Khách hàng đầu tiên

**Đáp án: B.** Giá trị của tham số không bao giờ được phân tích như mã lệnh.

#### Câu 4

Câu lệnh nào **không** chuẩn bị được?

- A. `PREPARE p AS SELECT * FROM products WHERE price > $1;`
- B. `PREPARE p AS SELECT * FROM $1;`
- C. `PREPARE p AS SELECT * FROM orders WHERE customer_id = $1 AND status = $2;`
- D. `PREPARE p AS UPDATE products SET stock = stock - $1 WHERE product_id = $2;`

**Đáp án: B.** Tham số chỉ thay được giá trị; tên bảng là một phần của cấu trúc câu lệnh, phải được biết từ lúc chuẩn bị.

#### Câu 5

Ngoài tham số hóa, biện pháp nào giúp **giảm thiệt hại** khi một lỗ hổng SQL injection bị khai thác?

- A. Cho tài khoản database của website mọi quyền, để không bao giờ bị lỗi
- B. Chỉ cấp cho tài khoản database của website những quyền nó thật sự cần
- C. Hiện đầy đủ thông báo lỗi của database cho người dùng
- D. Đổi tên các bảng thường xuyên

**Đáp án: B.** Với quyền tối thiểu, kẻ tấn công chỉ làm được những gì website vốn được phép làm. C còn giúp kẻ tấn công hiểu cấu trúc database.

## Câu hỏi tổng hợp

### Câu 1

Trước khi xóa bảng `suppliers`, bạn cần biết những bảng nào đang trỏ tới nó. Cách nào **đáng tin cậy** nhất?

- A. Tìm trong `information_schema.columns` những cột tên `supplier_id`
- B. Ghép `referential_constraints` với `key_column_usage` thành bản đồ quan hệ, rồi lọc những dòng có bảng cha là `suppliers`
- C. Chạy `DESCRIBE suppliers`
- D. Thử xóa bảng, và đọc thông báo lỗi

**Đáp án: B.** A tình cờ cho đúng kết quả ở đây, `products.supplier_id`, nhưng chỉ dựa vào cách đặt tên: một khóa ngoại có thể mang tên khác, như `ma_ncc`, và một cột tên `supplier_id` có thể không hề có khóa ngoại. C chỉ mô tả chính bảng `suppliers`. D có thể thành công trên một hệ không kiểm tra, hoặc xóa luôn các bảng con trên một hệ dùng `CASCADE`.

### Câu 2

Một công cụ quản trị cho phép nhân viên gõ tên một bảng để xem 10 dòng đầu của nó. Tên bảng không thể là một tham số. Cách làm nào an toàn?

- A. Ghép thẳng tên bảng người dùng gõ vào câu `SELECT * FROM … LIMIT 10`
- B. Xóa mọi dấu nháy và dấu chấm phẩy trong tên bảng, rồi ghép vào câu lệnh
- C. Kiểm tra tên đó có khớp **chính xác** với một dòng trong `information_schema.tables` thuộc schema được phép hay không, và chỉ khi khớp mới dùng nó để dựng câu lệnh
- D. Dùng `PREPARE xem AS SELECT * FROM $1 LIMIT 10`

**Đáp án: C.** Metadata cho bạn một danh sách cho phép luôn đúng với database hiện tại: chỉ những tên bảng có thật mới đi vào câu lệnh. B dễ bị vượt qua bằng những ký tự bạn không nghĩ tới; D không chuẩn bị được, như bạn đã thấy ở bài A38.

### Câu 3

Ô tìm kiếm sản phẩm dùng câu lệnh đã tham số hóa sau:

```sql
PREPARE tim_sp AS
SELECT product_name FROM products
WHERE LOWER(product_name) LIKE '%' || LOWER($1) || '%';
```

Một người dùng gõ đúng một ký tự `%`. Chuyện gì xảy ra?

- A. Lỗi cú pháp
- B. Không có sản phẩm nào
- C. Mọi sản phẩm, vì `%` trong mẫu `LIKE` khớp với mọi chuỗi
- D. Một vụ SQL injection, cho phép đọc bảng khác

**Đáp án: C.** Đây không phải SQL injection: giá trị vẫn chỉ là dữ liệu, và không thể đọc bảng khác hay sửa câu lệnh. Nhưng với `LIKE`, `%` và `_` có ý nghĩa đặc biệt, nên người dùng vẫn có thể làm câu tìm kiếm trả về nhiều hơn dự kiến. Trên một bảng lớn, ứng dụng nên giới hạn số dòng trả về, và xử lý riêng các ký tự đại diện nếu cần.

### Câu 4

Bạn tạo `kh_sao_luu` bằng `CREATE TABLE kh_sao_luu AS SELECT * FROM customers;`. Trong `information_schema.columns`, cột `customer_id` của `kh_sao_luu` có `is_nullable` là gì, và vì sao?

- A. `'NO'`, giống bảng gốc
- B. `'YES'`, vì `CREATE TABLE … AS` không chép ràng buộc `NOT NULL` hay khóa chính
- C. `NULL`, vì bảng sao lưu không có metadata
- D. Cột này không xuất hiện trong `information_schema.columns`

**Đáp án: B.** Metadata ghi lại đúng những gì bảng thật sự có. So sánh `is_nullable` và `table_constraints` của bảng gốc với bảng sao lưu là cách nhanh để thấy những ràng buộc đã bị mất.

### Câu 5

Để chống SQL injection, một lập trình viên viết hàm xóa mọi dấu nháy đơn khỏi dữ liệu người dùng trước khi ghép vào câu lệnh. Trang "Chi tiết đơn hàng" dùng câu `'SELECT * FROM orders WHERE order_id = ' + ma_don`. Cách phòng thủ này có hiệu quả không?

- A. Có, vì không có dấu nháy thì không thể tấn công
- B. Không: `ma_don` là `5 OR 1=1` không chứa dấu nháy nào, nhưng vẫn làm câu lệnh trả về mọi đơn hàng
- C. Có, vì `order_id` là số
- D. Không, vì xóa dấu nháy làm hỏng câu lệnh

**Đáp án: B.** Ở vị trí của một giá trị số, kẻ tấn công không cần dấu nháy. Những cách "làm sạch" thủ công luôn có kẽ hở; tham số hóa thì không, vì dữ liệu không bao giờ đi qua bộ phân tích cú pháp. Với một tham số kiểu số, chuỗi `5 OR 1=1` chỉ nhận về một lỗi chuyển kiểu.
