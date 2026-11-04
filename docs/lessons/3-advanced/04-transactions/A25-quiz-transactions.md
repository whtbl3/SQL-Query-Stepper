# Quiz: Transactions

Chương này trả lời một câu hỏi quan trọng của mọi ứng dụng: làm sao để một **việc** gồm nhiều câu lệnh không bao giờ bị dừng ở nửa chừng. Bạn đã gặp transaction với `BEGIN TRANSACTION`, `COMMIT` và `ROLLBACK`, bốn tính chất ACID, hành vi của một transaction khi có câu lệnh lỗi, `SAVEPOINT`, khóa, cập nhật có điều kiện, và những vấn đề khi nhiều phiên làm việc cùng lúc. Bài quiz này gom lại câu hỏi của từng bài, rồi kết thúc bằng vài câu hỏi tổng hợp.

## Ôn lại quiz của từng bài

### A22 · Transaction và ACID

#### Câu 1

Không dùng transaction, bạn chạy `UPDATE` trừ hàng ở kho Hà Nội thành công, rồi ứng dụng bị treo trước khi gửi câu `UPDATE` cộng hàng cho kho Đà Nẵng. Chuyện gì xảy ra với câu lệnh đầu tiên?

- A. Bị hủy tự động, vì việc chuyển hàng chưa xong
- B. Vẫn được lưu, vì ở chế độ autocommit, mỗi câu lệnh được lưu ngay khi chạy xong
- C. Được lưu tạm và tự hủy sau vài phút
- D. Database báo lỗi và chờ câu lệnh thứ hai

**Đáp án: B.** Database không biết hai câu lệnh thuộc về cùng một việc; chỉ transaction mới cho nó biết điều đó.

#### Câu 2

Bạn chạy `BEGIN TRANSACTION`, rồi một câu `INSERT` và một câu `UPDATE`, cả hai đều thành công, rồi `ROLLBACK`. Kết quả là gì?

- A. Câu `INSERT` được giữ, câu `UPDATE` bị hủy
- B. Cả hai thay đổi đều bị hủy
- C. Cả hai thay đổi đều được giữ, vì không có lỗi
- D. Chỉ câu lệnh cuối cùng bị hủy

**Đáp án: B.** `ROLLBACK` hủy mọi thay đổi kể từ `BEGIN TRANSACTION`, bất kể các câu lệnh có thành công hay không.

#### Câu 3

Máy chủ mất điện một giây sau khi `COMMIT` báo thành công. Khi khởi động lại, thay đổi vẫn còn. Đây là tính chất nào?

- A. Atomicity
- B. Consistency
- C. Isolation
- D. Durability

**Đáp án: D.** Tính bền vững: đã xác nhận thì không mất.

#### Câu 4

Trong lúc một transaction đang chuyển hàng giữa hai kho, một báo cáo tồn kho chạy cùng lúc không bao giờ thấy số liệu "đã trừ ở kho này nhưng chưa cộng ở kho kia". Đây là tính chất nào?

- A. Atomicity
- B. Consistency
- C. Isolation
- D. Durability

**Đáp án: C.** Tính cô lập: transaction khác không thấy trạng thái nửa chừng.

#### Câu 5

Quy tắc "chuyển kho thì tổng số lượng không đổi" được bảo đảm bằng cách nào?

- A. Bằng một ràng buộc `CHECK` trên cột `so_luong`
- B. Bằng khóa chính `(kho, product_id)`
- C. Bằng cách đặt câu trừ và câu cộng vào cùng một transaction
- D. Database tự bảo đảm, không cần làm gì

**Đáp án: C.** `CHECK` chỉ kiểm tra từng dòng, nên không biết gì về tổng của nhiều dòng. Quy tắc này là phần nhất quán thuộc về người viết transaction.

### A23 · BEGIN, COMMIT, ROLLBACK và lỗi giữa chừng

#### Câu 1

Bạn chạy `BEGIN TRANSACTION;` rồi lại chạy `BEGIN TRANSACTION;` lần nữa. Chuyện gì xảy ra?

- A. Một transaction con được mở bên trong transaction đầu
- B. Câu lệnh thứ hai báo lỗi, vì đã có một transaction đang mở
- C. Transaction đầu được `COMMIT`, rồi một transaction mới được mở
- D. Không có gì xảy ra

**Đáp án: B.** Transaction không lồng nhau được; cần kết thúc transaction đang mở trước.

#### Câu 2

Trong một transaction, câu `INSERT` thứ hai vi phạm khóa chính. Ngay sau đó, bạn chạy một câu `SELECT`. Trong môi trường học, kết quả là gì?

- A. `SELECT` chạy bình thường
- B. `SELECT` bị từ chối, vì transaction đã hỏng
- C. `SELECT` chỉ thấy dữ liệu trước transaction
- D. Transaction tự động được `COMMIT`

**Đáp án: B.** Sau một lỗi, transaction chỉ còn một lối ra là `ROLLBACK`.

#### Câu 3

Một transaction gồm: `INSERT` đơn hàng (thành công), `INSERT` dòng hàng (lỗi khóa ngoại), `COMMIT`. Trong môi trường học hay PostgreSQL, điều gì được lưu?

- A. Đơn hàng, không có dòng hàng
- B. Không có gì cả
- C. Đơn hàng và các dòng hàng hợp lệ
- D. `COMMIT` báo lỗi và chờ bạn sửa

**Đáp án: B.** Transaction hỏng không thể được xác nhận; `COMMIT` khi đó hủy mọi thay đổi, mà không báo lỗi.

#### Câu 4

Cùng transaction như Câu 3, nhưng chạy trên MySQL (InnoDB). Điều gì được lưu?

- A. Không có gì cả
- B. Đơn hàng, vì MySQL chỉ hủy câu lệnh bị lỗi
- C. Đơn hàng và dòng hàng lỗi
- D. MySQL không cho chạy `COMMIT` sau lỗi

**Đáp án: B.** Đây là lý do phải tự `ROLLBACK` khi có lỗi, thay vì trông chờ vào hành vi của hệ quản trị.

#### Câu 5

Cách nào là thói quen tốt nhất khi viết một transaction?

- A. Luôn `COMMIT` ở cuối, dù có lỗi hay không
- B. Sau mỗi câu lệnh, kiểm tra lỗi; có lỗi thì `ROLLBACK`; trước khi `COMMIT`, kiểm tra lại kết quả
- C. Gộp mọi câu lệnh trong ngày vào một transaction lớn
- D. Không dùng transaction, mà sửa tay khi có lỗi

**Đáp án: B.** C giữ transaction mở quá lâu và làm mất toàn bộ công việc trong ngày nếu có một lỗi; bài A24 sẽ cho thấy thêm một lý do để giữ transaction thật ngắn.

### A24 · SAVEPOINT, khóa và giao dịch đồng thời

#### Câu 1

Trên PostgreSQL, sau `ROLLBACK TO SAVEPOINT sp1`, điều gì xảy ra?

- A. Toàn bộ transaction bị hủy
- B. Những thay đổi sau `sp1` bị hủy, những thay đổi trước `sp1` được giữ, và transaction tiếp tục
- C. Transaction được `COMMIT` đến điểm `sp1`
- D. Điểm lưu `sp1` bị xóa, còn dữ liệu không đổi

**Đáp án: B.** Không có gì được lưu vĩnh viễn cho tới khi transaction được `COMMIT`.

#### Câu 2

Hai phiên cùng đọc `stock = 5`, cùng tính `5 - 1 = 4`, rồi cùng chạy `UPDATE products SET stock = 4 WHERE product_id = 2;`. Tồn kho cuối cùng là bao nhiêu, và đúng ra phải là bao nhiêu?

- A. 4; đúng ra là 4
- B. 3; đúng ra là 3
- C. 4; đúng ra là 3
- D. 5; đúng ra là 3

**Đáp án: C.** Đây là hiện tượng mất cập nhật: lần ghi thứ hai đè lên lần ghi thứ nhất. `SET stock = stock - 1` sẽ cho đúng 3.

#### Câu 3

Tồn kho của sản phẩm 16 là 2. Câu lệnh `UPDATE products SET stock = stock - 3 WHERE product_id = 16 AND stock >= 3;` cho kết quả gì?

- A. Tồn kho thành -1
- B. Câu lệnh báo lỗi
- C. 0 dòng bị ảnh hưởng, tồn kho vẫn là 2
- D. Tồn kho thành 0

**Đáp án: C.** Điều kiện sai nên không dòng nào bị sửa. Không có lỗi nào cả: ứng dụng phải tự đọc số dòng bị ảnh hưởng để biết lần mua thất bại.

#### Câu 4

Transaction A sửa tài khoản 1 rồi tài khoản 2; transaction B, chạy cùng lúc, sửa tài khoản 2 rồi tài khoản 1. Nguy cơ là gì, và cách tránh?

- A. Mất dữ liệu; dùng `SAVEPOINT`
- B. Khóa chết; cho mọi transaction sửa các tài khoản theo cùng một thứ tự, chẳng hạn mã tăng dần
- C. Đọc bản nháp; dùng `READ UNCOMMITTED`
- D. Không có nguy cơ gì

**Đáp án: B.** Mỗi transaction giữ khóa trên dòng mà transaction kia cần.

#### Câu 5

Vì sao không nên mở transaction rồi chờ người dùng xác nhận trên màn hình trước khi `COMMIT`?

- A. Vì transaction sẽ tự động `ROLLBACK` sau một phút
- B. Vì các khóa được giữ suốt thời gian đó, khiến những phiên khác muốn sửa cùng dữ liệu phải chờ
- C. Vì người dùng không được phép thấy dữ liệu chưa xác nhận
- D. Không có lý do gì

**Đáp án: B.** Người dùng có thể mất vài phút, hoặc bỏ đi luôn; trong suốt thời gian đó, mọi phiên khác cần những dòng bị khóa đều phải đứng chờ.

## Câu hỏi tổng hợp

Các câu 1, 2 và 3 dùng chung bảng ví điện tử sau:

```sql
CREATE TABLE vi (
    ma_vi   INTEGER PRIMARY KEY,
    chu_vi  VARCHAR NOT NULL,
    so_du   INTEGER NOT NULL CHECK (so_du >= 0)
);

INSERT INTO vi VALUES (1, 'Nguyễn Văn An', 100), (2, 'Trần Thị Bình', 500);
```

### Câu 1

Không mở transaction nào, bạn chạy `UPDATE vi SET so_du = so_du - 150;`. Kết quả là gì?

- A. Ví 2 còn 350; ví 1 bị `CHECK` chặn nên giữ nguyên 100
- B. Cả câu lệnh bị từ chối, không ví nào thay đổi
- C. Ví 1 thành -50, ví 2 còn 350
- D. Ví 1 thành 0, ví 2 còn 350

**Đáp án: B.** Ở chế độ autocommit, mỗi câu lệnh là một transaction riêng, và nó nguyên tử với **mọi dòng** mà nó sửa: một dòng vi phạm `CHECK` là cả câu lệnh bị hủy. Đây cũng là lý do một câu `INSERT` nhiều dòng bị từ chối toàn bộ khi chỉ một dòng sai, như bạn đã thấy ở bài A07.

### Câu 2

Bạn muốn chuyển 300 từ ví 1 sang ví 2, và viết hai câu lệnh theo thứ tự: cộng 300 vào ví 2, rồi trừ 300 khỏi ví 1. Câu thứ hai vi phạm `CHECK`, vì ví 1 chỉ có 100. Tổng số dư của hai ví sau đó là bao nhiêu, nếu bạn **không** dùng transaction, và nếu bạn dùng transaction rồi `ROLLBACK`?

- A. 600 trong cả hai trường hợp
- B. 900 nếu không dùng transaction; 600 nếu dùng transaction
- C. 300 nếu không dùng transaction; 600 nếu dùng transaction
- D. 900 trong cả hai trường hợp

**Đáp án: B.** Không có transaction, câu cộng tiền đã được lưu ngay, nên 300 xuất hiện từ hư không. Với transaction, `ROLLBACK` hủy cả câu cộng tiền. Thứ tự "cộng trước, trừ sau" không phải là lỗi khi đã có transaction, nhưng trừ trước thường dễ đọc hơn: bước có thể thất bại nằm ở đầu.

### Câu 3

Trong một transaction, bạn trừ 50 khỏi ví 1, rồi cộng 50 vào ví số 9, một ví **không tồn tại**. Không câu lệnh nào báo lỗi, và bạn `COMMIT`. Chuyện gì đã xảy ra?

- A. Transaction tự hủy vì ví 9 không tồn tại
- B. 50 biến mất: ví 1 bị trừ, còn câu cộng tiền chạy thành công nhưng ảnh hưởng 0 dòng
- C. Ví 9 được tạo tự động với số dư 50
- D. `COMMIT` báo lỗi

**Đáp án: B.** Một câu `UPDATE` không tìm thấy dòng nào không phải là lỗi. Transaction chỉ hủy những gì bạn bảo nó hủy, hoặc những gì bị lỗi; nó không biết rằng "0 dòng bị ảnh hưởng" là bất thường. Vì vậy, trước khi `COMMIT`, hãy kiểm tra số dòng bị ảnh hưởng của từng câu lệnh, như bài A24 đã làm.

### Câu 4

Phiên A chạy `BEGIN TRANSACTION;`, thêm một ví mới vào bảng có 2 ví, rồi đếm số ví. Cùng lúc đó, trước khi A `COMMIT`, phiên B cũng đếm số ví. Mỗi phiên thấy bao nhiêu?

- A. A thấy 3, B thấy 3
- B. A thấy 3, B thấy 2
- C. A thấy 2, B thấy 2
- D. A thấy 2, B thấy 3

**Đáp án: B.** Bên trong transaction, A thấy mọi thay đổi của chính mình. Nhờ tính cô lập, B không thấy thay đổi chưa được xác nhận của A.

### Câu 5

Bạn chạy `BEGIN TRANSACTION;`, rồi `CREATE TABLE nhat_ky (ghi_chu VARCHAR);`, rồi `ROLLBACK;`. Bảng `nhat_ky` còn tồn tại không?

- A. Còn, vì `CREATE TABLE` không bao giờ bị hủy
- B. Không còn trong môi trường học và PostgreSQL; nhưng trên MySQL thì còn, vì `CREATE TABLE` tự động `COMMIT` transaction
- C. Không còn trên mọi hệ quản trị
- D. Câu `CREATE TABLE` báo lỗi vì đang trong transaction

**Đáp án: B.** Đây là một khác biệt cần nhớ khi chuyển sang MySQL hay Oracle: đừng trông chờ `ROLLBACK` hủy được những thay đổi về cấu trúc bảng.

### Câu 6

Ghép mỗi yêu cầu với công cụ phù hợp nhất:

1. Đơn hàng và các dòng hàng của nó phải cùng được lưu, hoặc cùng không.
2. Một chương trình khuyến mãi chỉ có 100 suất, và hàng nghìn khách cùng đăng ký.
3. Trên PostgreSQL, khi nhập một lô 10000 dòng, một dòng lỗi không được làm hỏng 9999 dòng còn lại.
4. Một báo cáo chạy trong lúc kho đang chuyển hàng không được thấy số liệu "đã trừ ở kho này, chưa cộng ở kho kia".

- A. 1: transaction; 2: cập nhật có điều kiện; 3: `SAVEPOINT`; 4: tính cô lập
- B. 1: `SAVEPOINT`; 2: transaction; 3: tính cô lập; 4: cập nhật có điều kiện
- C. 1: cập nhật có điều kiện; 2: tính cô lập; 3: transaction; 4: `SAVEPOINT`
- D. 1: transaction; 2: tính cô lập; 3: cập nhật có điều kiện; 4: `SAVEPOINT`

**Đáp án: A.** Yêu cầu 2 chính là bài toán chiếc điện thoại cuối cùng của bài A24: `UPDATE … SET con_lai = con_lai - 1 WHERE … AND con_lai >= 1`. Yêu cầu 4 không cần bạn viết gì thêm: tính cô lập là thứ database bảo đảm cho mọi transaction.
