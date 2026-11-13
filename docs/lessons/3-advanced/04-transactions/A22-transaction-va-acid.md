# Transaction và ACID

*5 phút đọc*

Cửa hàng có hai kho, ở Hà Nội và Đà Nẵng. Kho Đà Nẵng sắp hết tai nghe Bluetooth Q2, nên quản lý kho quyết định chuyển 30 chiếc từ Hà Nội vào. Trong database, việc này gồm hai câu lệnh: trừ 30 ở kho Hà Nội, rồi cộng 30 ở kho Đà Nẵng. Hai câu lệnh, nhưng chỉ là **một việc**: hoặc cả hai cùng xảy ra, hoặc không câu nào xảy ra. Nếu chỉ câu thứ nhất chạy, rồi ứng dụng bị treo hay mất kết nối, 30 chiếc tai nghe sẽ biến mất khỏi sổ sách mà không ai hay biết.

Bài này giới thiệu **transaction**, cách database gộp nhiều câu lệnh thành một đơn vị công việc không thể chia cắt, cùng bốn tính chất mà mọi transaction đều được bảo đảm, gọi tắt là **ACID**.

## Chuẩn bị dữ liệu

Bảng `ton_kho` ghi số lượng tồn của từng sản phẩm ở từng kho. Ràng buộc `CHECK` bảo đảm không kho nào có số lượng âm.

```sql
CREATE TABLE ton_kho (
    kho         VARCHAR,
    product_id  INTEGER REFERENCES products (product_id),
    so_luong    INTEGER NOT NULL CHECK (so_luong >= 0),
    PRIMARY KEY (kho, product_id)
);

INSERT INTO ton_kho VALUES
    ('Hà Nội', 8, 50), ('Đà Nẵng', 8, 5),
    ('Hà Nội', 4, 20), ('Đà Nẵng', 4, 12);
```

Sản phẩm 8 là tai nghe Bluetooth Q2, sản phẩm 4 là quần jean nam. Tổng số tai nghe ở hai kho là 55, và một lần chuyển kho đúng nghĩa không bao giờ được làm thay đổi con số đó.

## Khi một việc bị cắt làm đôi

Hãy chạy câu lệnh thứ nhất của lần chuyển hàng:

```sql
UPDATE ton_kho SET so_luong = so_luong - 30
WHERE kho = 'Hà Nội' AND product_id = 8;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

Giả sử ngay lúc này, ứng dụng quản lý kho bị treo, và câu lệnh thứ hai không bao giờ được gửi đi. Đây là những gì database đang ghi nhận:

```sql
SELECT kho, so_luong
FROM ton_kho
WHERE product_id = 8
ORDER BY so_luong DESC;
```

**Kết quả:**

| kho | so_luong |
|---|---|
| Hà Nội | 20 |
| Đà Nẵng | 5 |

Tổng chỉ còn 25 chiếc: 30 chiếc tai nghe đã "biến mất". Câu lệnh thứ nhất không hề lỗi, và database cũng không có lý do gì để nghi ngờ nó. Vấn đề nằm ở chỗ khác: theo mặc định, **mỗi câu lệnh được lưu vĩnh viễn ngay khi chạy xong**, độc lập với những câu lệnh khác. Chế độ này gọi là **autocommit**. Nó rất tiện cho từng câu lệnh riêng lẻ, nhưng không biết rằng hai câu lệnh của bạn thuộc về cùng một việc.

Để sổ sách đúng trở lại, người quản lý phải tự phát hiện sự cố và chạy nốt câu lệnh còn lại:

```sql
UPDATE ton_kho SET so_luong = so_luong + 30
WHERE kho = 'Đà Nẵng' AND product_id = 8;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

Lần này may mắn: sự cố được phát hiện. Trong một hệ thống có hàng nghìn lần chuyển hàng mỗi ngày, những lỗ hổng như vậy thường chỉ lộ ra khi kiểm kê cuối năm.

## Transaction: tất cả hoặc không gì cả

![Một transaction gồm BEGIN, INSERT đơn hàng, INSERT dòng hàng, UPDATE tồn kho. Nếu mọi lệnh thành công thì COMMIT lưu cả ba; nếu UPDATE lỗi vì hết hàng thì ROLLBACK hủy cả hai INSERT, dữ liệu về như trước BEGIN](images/advanced-22/tat-ca-hoac-khong.svg)

Một **transaction** là một nhóm câu lệnh được database xử lý như **một đơn vị**: hoặc mọi thay đổi trong nhóm cùng được lưu, hoặc không thay đổi nào được lưu. Bạn mở một transaction bằng `BEGIN TRANSACTION`, và kết thúc nó bằng một trong hai lệnh:

- `COMMIT` để **xác nhận**: mọi thay đổi trong transaction trở thành chính thức;
- `ROLLBACK` để **hủy bỏ**: mọi thay đổi kể từ `BEGIN TRANSACTION` bị xóa sạch, như chưa từng xảy ra.

Hãy chuyển 8 chiếc quần jean từ Đà Nẵng ra Hà Nội, lần này trong một transaction:

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE ton_kho SET so_luong = so_luong - 8
WHERE kho = 'Đà Nẵng' AND product_id = 4;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE ton_kho SET so_luong = so_luong + 8
WHERE kho = 'Hà Nội' AND product_id = 4;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

```sql
SELECT kho, so_luong
FROM ton_kho
WHERE product_id = 4
ORDER BY so_luong DESC;
```

**Kết quả:**

| kho | so_luong |
|---|---|
| Hà Nội | 28 |
| Đà Nẵng | 4 |

Kết quả giống hệt như khi không dùng transaction. Khác biệt chỉ lộ ra khi có sự cố: nếu ứng dụng bị treo ở giữa hai câu `UPDATE`, transaction không bao giờ được `COMMIT`, và database sẽ tự hủy nó, kể cả khi chính máy chủ database bị sập rồi khởi động lại. Không còn trạng thái "nửa chừng" nào có thể được lưu lại.

> **Lưu ý.** Giữa `BEGIN TRANSACTION` và `COMMIT`, các thay đổi chỉ là **bản nháp**: bạn nhìn thấy chúng trong phiên làm việc của mình, nhưng chúng chưa phải là chính thức. Đừng quên kết thúc mọi transaction bạn đã mở. Bài A23 sẽ cho thấy chuyện gì xảy ra khi một câu lệnh bị lỗi giữa chừng.

## Câu lệnh được xử lý như thế nào?

Quản lý kho định chuyển 15 tai nghe từ Hà Nội vào Đà Nẵng, nhưng sau câu lệnh đầu tiên thì nhận được tin: kho Đà Nẵng vừa nhập đủ hàng từ nhà cung cấp, không cần chuyển nữa. Hãy theo dõi bảng `ton_kho` qua từng bước của transaction này.

**Bước 1 – Mở transaction.** `BEGIN TRANSACTION` đánh dấu điểm bắt đầu. Từ đây, mọi thay đổi đều có thể được hủy.

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

**Bước 2 – Trừ hàng ở kho Hà Nội.** Câu `UPDATE` chạy bình thường, và trong phiên của bạn, kho Hà Nội đã giảm 15.

```sql
UPDATE ton_kho SET so_luong = so_luong - 15
WHERE kho = 'Hà Nội' AND product_id = 8;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

**Kết quả:**

| kho | so_luong |
|---|---|
| Đà Nẵng | 35 |
| Hà Nội | 5 |

**Bước 3 – Hủy bỏ.** `ROLLBACK` xóa mọi thay đổi kể từ bước 1:

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

**Bước 4 – Kiểm tra.** Bảng trở về đúng như trước khi transaction bắt đầu:

**Kết quả:**

| kho | so_luong |
|---|---|
| Đà Nẵng | 35 |
| Hà Nội | 20 |

Không cần viết câu `UPDATE` ngược lại để "trả" 15 chiếc về kho Hà Nội: database đã ghi nhớ trạng thái trước transaction, và `ROLLBACK` khôi phục đúng trạng thái đó.

## ACID: bốn lời hứa của một transaction

Các hệ quản trị database cam kết bốn tính chất cho mọi transaction. Tên tiếng Anh của chúng ghép thành chữ **ACID**.

**Atomicity – tính nguyên tử.** Một transaction không thể bị chia nhỏ: hoặc mọi thay đổi được lưu, hoặc không thay đổi nào được lưu. Đây là tính chất bạn vừa thấy với `COMMIT` và `ROLLBACK`.

**Consistency – tính nhất quán.** Một transaction chỉ được đưa database từ một trạng thái hợp lệ sang một trạng thái hợp lệ khác. Một phần việc này do database đảm nhận: khóa chính, khóa ngoại, `CHECK` luôn được kiểm tra. Chẳng hạn, chuyển 60 tai nghe từ một kho chỉ có 20 chiếc sẽ bị `CHECK` chặn lại:

```sql
UPDATE ton_kho SET so_luong = so_luong - 60
WHERE kho = 'Hà Nội' AND product_id = 8;
```

**Lỗi**

```text
Constraint Error: CHECK constraint failed on table "ton_kho" with expression CHECK((so_luong >= 0))
```

Phần còn lại thuộc về người viết transaction. Không có ràng buộc nào diễn tả được quy tắc "chuyển kho thì tổng số lượng không đổi"; quy tắc đó chỉ được giữ khi bạn gộp đúng các câu lệnh vào cùng một transaction.

**Isolation – tính cô lập.** Nhiều transaction có thể chạy cùng lúc, nhưng mỗi transaction không nhìn thấy trạng thái nửa chừng của các transaction khác. Hãy hình dung hai phiên làm việc cùng lúc:

| Thời điểm | Phiên A: chuyển 30 tai nghe | Phiên B: báo cáo tồn kho |
|---|---|---|
| 1 | `BEGIN TRANSACTION;` | |
| 2 | Trừ 30 ở kho Hà Nội | |
| 3 | | Tính tổng số tai nghe ở hai kho |
| 4 | Cộng 30 ở kho Đà Nẵng | |
| 5 | `COMMIT;` | |
| 6 | | Tính lại tổng số tai nghe |

Ở thời điểm 3, nếu phiên B đọc được thay đổi chưa xác nhận của phiên A, báo cáo sẽ thiếu 30 chiếc. Tính cô lập bảo đảm điều đó không xảy ra: tùy hệ, phiên B hoặc thấy trạng thái **trước khi** A bắt đầu, hoặc phải **chờ** A kết thúc. Dù cách nào, B cũng không bao giờ thấy trạng thái nửa chừng. Bài A24 sẽ bàn kỹ hơn về các phiên làm việc đồng thời.

**Durability – tính bền vững.** Khi `COMMIT` báo thành công, thay đổi không thể bị mất nữa, kể cả khi máy chủ mất điện ngay sau đó. Để làm được điều này, trước khi xác nhận, database ghi thay đổi vào một tệp **nhật ký** trên đĩa; nếu có sự cố, nó dùng nhật ký để khôi phục mọi transaction đã được xác nhận.

> **Bạn có biết?** Nhật ký này thường được gọi là *write-ahead log* (WAL), vì nó được ghi **trước** khi dữ liệu thật được cập nhật. Cũng chính nhật ký này cho phép database hủy những transaction chưa kịp `COMMIT` khi khởi động lại sau sự cố.

> **Trên các hệ khác.** Câu lệnh mở transaction có vài cách viết. `BEGIN TRANSACTION` chạy được trên PostgreSQL, SQL Server, SQLite và môi trường học. MySQL dùng `START TRANSACTION` hoặc `BEGIN`; `START TRANSACTION` cũng là cách viết của chuẩn SQL, và PostgreSQL chấp nhận cả nó. `COMMIT` và `ROLLBACK` thì giống nhau ở mọi nơi.

## Kết luận

Transaction biến nhiều câu lệnh thành một việc không thể chia cắt:

- theo mặc định (autocommit), mỗi câu lệnh được lưu ngay khi chạy xong, độc lập với các câu khác;
- `BEGIN TRANSACTION` mở một transaction; `COMMIT` xác nhận mọi thay đổi, `ROLLBACK` hủy mọi thay đổi kể từ lúc mở;
- **A**tomicity: tất cả hoặc không gì cả;
- **C**onsistency: từ trạng thái hợp lệ sang trạng thái hợp lệ; ràng buộc do database kiểm tra, quy tắc nghiệp vụ do người viết transaction giữ;
- **I**solation: các transaction chạy cùng lúc không thấy trạng thái nửa chừng của nhau;
- **D**urability: đã `COMMIT` thì không mất, kể cả khi có sự cố.

## Quiz

### Câu 1

Không dùng transaction, bạn chạy `UPDATE` trừ hàng ở kho Hà Nội thành công, rồi ứng dụng bị treo trước khi gửi câu `UPDATE` cộng hàng cho kho Đà Nẵng. Chuyện gì xảy ra với câu lệnh đầu tiên?

- A. Bị hủy tự động, vì việc chuyển hàng chưa xong
- B. Vẫn được lưu, vì ở chế độ autocommit, mỗi câu lệnh được lưu ngay khi chạy xong
- C. Được lưu tạm và tự hủy sau vài phút
- D. Database báo lỗi và chờ câu lệnh thứ hai

**Đáp án: B.** Database không biết hai câu lệnh thuộc về cùng một việc; chỉ transaction mới cho nó biết điều đó.

### Câu 2

Bạn chạy `BEGIN TRANSACTION`, rồi một câu `INSERT` và một câu `UPDATE`, cả hai đều thành công, rồi `ROLLBACK`. Kết quả là gì?

- A. Câu `INSERT` được giữ, câu `UPDATE` bị hủy
- B. Cả hai thay đổi đều bị hủy
- C. Cả hai thay đổi đều được giữ, vì không có lỗi
- D. Chỉ câu lệnh cuối cùng bị hủy

**Đáp án: B.** `ROLLBACK` hủy mọi thay đổi kể từ `BEGIN TRANSACTION`, bất kể các câu lệnh có thành công hay không.

### Câu 3

Máy chủ mất điện một giây sau khi `COMMIT` báo thành công. Khi khởi động lại, thay đổi vẫn còn. Đây là tính chất nào?

- A. Atomicity
- B. Consistency
- C. Isolation
- D. Durability

**Đáp án: D.** Tính bền vững: đã xác nhận thì không mất.

### Câu 4

Trong lúc một transaction đang chuyển hàng giữa hai kho, một báo cáo tồn kho chạy cùng lúc không bao giờ thấy số liệu "đã trừ ở kho này nhưng chưa cộng ở kho kia". Đây là tính chất nào?

- A. Atomicity
- B. Consistency
- C. Isolation
- D. Durability

**Đáp án: C.** Tính cô lập: transaction khác không thấy trạng thái nửa chừng.

### Câu 5

Quy tắc "chuyển kho thì tổng số lượng không đổi" được bảo đảm bằng cách nào?

- A. Bằng một ràng buộc `CHECK` trên cột `so_luong`
- B. Bằng khóa chính `(kho, product_id)`
- C. Bằng cách đặt câu trừ và câu cộng vào cùng một transaction
- D. Database tự bảo đảm, không cần làm gì

**Đáp án: C.** `CHECK` chỉ kiểm tra từng dòng, nên không biết gì về tổng của nhiều dòng. Quy tắc này là phần nhất quán thuộc về người viết transaction.

## Thực hành

### Bài 1. Chuyển hàng bằng transaction

Chuyển 10 chiếc tai nghe (sản phẩm 8) từ kho Đà Nẵng ra kho Hà Nội trong một transaction. Trước khi mở transaction và sau khi `COMMIT`, hãy tính tổng số tai nghe ở hai kho để chắc chắn rằng nó không đổi.

Gợi ý: bốn câu lệnh, `BEGIN TRANSACTION`, hai câu `UPDATE`, `COMMIT`; và một câu `SELECT SUM(so_luong)` để kiểm tra, chạy trước và sau.

**Lời giải**

```sql
SELECT SUM(so_luong) AS tong_tai_nghe
FROM ton_kho
WHERE product_id = 8;
```

**Kết quả:**

| tong_tai_nghe |
|---|
| 55 |

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE ton_kho SET so_luong = so_luong - 10
WHERE kho = 'Đà Nẵng' AND product_id = 8;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE ton_kho SET so_luong = so_luong + 10
WHERE kho = 'Hà Nội' AND product_id = 8;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

```sql
SELECT SUM(so_luong) AS tong_tai_nghe
FROM ton_kho
WHERE product_id = 8;
```

**Kết quả:**

| tong_tai_nghe |
|---|
| 55 |

Tổng vẫn là 55, giờ phân bố thành 30 chiếc ở Hà Nội và 25 chiếc ở Đà Nẵng. Câu `SELECT` kiểm tra tổng là một thói quen tốt: nó biến quy tắc nghiệp vụ thành một con số có thể so sánh.

### Bài 2. Phiếu chuyển kho

Một lần chuyển hàng cần được ghi lại trên một **phiếu chuyển kho**. Tạo bảng `phieu_chuyen (ma_phieu INTEGER PRIMARY KEY, product_id INTEGER, tu_kho VARCHAR, den_kho VARCHAR, so_luong INTEGER, ngay DATE)`. Sau đó, trong **một** transaction, ghi phiếu số 1 cho việc chuyển 5 chiếc quần jean (sản phẩm 4) từ Hà Nội vào Đà Nẵng ngày 10/01/2026, và cập nhật tồn kho của cả hai kho. Kiểm tra kết quả.

Gợi ý: một transaction có thể thay đổi nhiều bảng; tính nguyên tử áp dụng cho tất cả. Tạo bảng trước khi mở transaction.

**Lời giải**

```sql
CREATE TABLE phieu_chuyen (
    ma_phieu    INTEGER PRIMARY KEY,
    product_id  INTEGER,
    tu_kho      VARCHAR,
    den_kho     VARCHAR,
    so_luong    INTEGER,
    ngay        DATE
);
```

✓ Lệnh chạy thành công.

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO phieu_chuyen VALUES (1, 4, 'Hà Nội', 'Đà Nẵng', 5, DATE '2026-01-10');
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE ton_kho SET so_luong = so_luong - 5
WHERE kho = 'Hà Nội' AND product_id = 4;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE ton_kho SET so_luong = so_luong + 5
WHERE kho = 'Đà Nẵng' AND product_id = 4;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

```sql
SELECT kho, so_luong
FROM ton_kho
WHERE product_id = 4
ORDER BY so_luong DESC;
```

**Kết quả:**

| kho | so_luong |
|---|---|
| Hà Nội | 23 |
| Đà Nẵng | 9 |

Kho Hà Nội còn 23 chiếc, kho Đà Nẵng có 9 chiếc, tổng vẫn là 32; và bảng `phieu_chuyen` có đúng một phiếu ghi lại việc đó. Nhờ transaction, không thể có phiếu mà không có hàng được chuyển, hay hàng được chuyển mà không có phiếu.

### Bài 3. Hủy một phiếu đang làm dở

Nhân viên kho bắt đầu ghi phiếu số 2: chuyển 20 chiếc tai nghe từ Hà Nội vào Đà Nẵng ngày 12/01/2026. Sau khi đã ghi phiếu và trừ hàng ở kho Hà Nội, nhân viên này phát hiện mình nhập nhầm số lượng. Hãy viết các câu lệnh tới thời điểm phát hiện ra lỗi, rồi hủy toàn bộ, và chứng minh rằng cả bảng `phieu_chuyen` lẫn bảng `ton_kho` đều không thay đổi.

Gợi ý: `ROLLBACK` hủy cả câu `INSERT` lẫn câu `UPDATE`. Sau đó, đếm số phiếu và xem tồn kho tai nghe.

**Lời giải**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO phieu_chuyen VALUES (2, 8, 'Hà Nội', 'Đà Nẵng', 20, DATE '2026-01-12');
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE ton_kho SET so_luong = so_luong - 20
WHERE kho = 'Hà Nội' AND product_id = 8;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

```sql
SELECT COUNT(*) AS so_phieu FROM phieu_chuyen;
```

**Kết quả:**

| so_phieu |
|---|
| 1 |

```sql
SELECT kho, so_luong
FROM ton_kho
WHERE product_id = 8
ORDER BY so_luong DESC;
```

**Kết quả:**

| kho | so_luong |
|---|---|
| Hà Nội | 30 |
| Đà Nẵng | 25 |

Vẫn chỉ có phiếu số 1, và kho Hà Nội vẫn còn 30 chiếc tai nghe như sau Bài 1. Nhân viên kho giờ có thể làm lại từ đầu với số lượng đúng, mà không phải dọn dẹp gì.
