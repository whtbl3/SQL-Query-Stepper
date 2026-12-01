---
schema_version: 1
id: sql-advanced-commit-rollback
title: "Transaction cơ bản với BEGIN, COMMIT và ROLLBACK"
description: Theo dõi vòng đời transaction và phục hồi đúng khi một câu lệnh ghi bị
  lỗi.
order: 2
estimated_minutes: 24
time_breakdown:
  reading: 22
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-23
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-update
status: published
---

# Transaction cơ bản với BEGIN, COMMIT và ROLLBACK

Kho có ba chiếc bút. Ứng dụng thử trừ hai chiếc trong một giao dịch đang mở. Hãy quan sát giá trị trong chính phiên đang ghi rồi hủy giao dịch để xem con số ban đầu trở lại. Từ ví dụ này ta sẽ xét trường hợp một lệnh bị lỗi giữa chừng.

## BEGIN và ROLLBACK

### Đọc tồn kho trước và sau khi hủy thay đổi

Tự ghi hai ô kết quả trước khi chạy. Ô thứ nhất là số lượng mà phiên hiện tại đọc sau `UPDATE`. Ô thứ hai là số lượng sau `ROLLBACK`. Chú ý rằng lệnh tạo số dư 3 chạy trước `BEGIN`.

```sql
CREATE TEMP TABLE demo_stock (
    code text PRIMARY KEY,
    quantity integer NOT NULL CHECK (quantity >= 0)
);
INSERT INTO demo_stock VALUES ('PEN', 3);
```

Chạy phần chuẩn bị trước. Sau đó, trong cùng phiên, mở giao dịch và theo dõi hai lần đọc.

![Dòng đầu là cập nhật hợp lệ rồi hoàn tác. Dòng sau là thử giá trị vi phạm CHECK và phải kết thúc giao dịch lỗi.](/images/lessons/sql-advanced-23-commit-rollback.svg)

```sql
BEGIN;
UPDATE demo_stock SET quantity = quantity - 2 WHERE code = 'PEN';
SELECT quantity FROM demo_stock WHERE code = 'PEN';
ROLLBACK;
SELECT quantity FROM demo_stock WHERE code = 'PEN';
```

Trong giao dịch, số lượng vừa đổi từ 3 xuống 1. Phiên hiện tại đọc được thay đổi của chính nó, nên `SELECT` thứ nhất trả 1. `ROLLBACK` hủy bước trừ, và `SELECT` sau đó trả 3. Bảng thử là bảng tạm của một phiên. Nếu lặp lại phép thử trên một bảng dùng chung, một phiên Read Committed đọc trước lúc giao dịch này kết thúc sẽ thấy số lượng đã xác nhận trước đó là 3.

Hãy thử thay `ROLLBACK` bằng `COMMIT` trên bộ dữ liệu bắt đầu từ 3. Cả hai câu đọc của phiên này sẽ trả 1, nhưng lần đọc thứ hai lúc đó xảy ra sau khi thay đổi đã được xác nhận. Kết quả nhìn thấy tại một thời điểm chưa đủ để biết giao dịch đã kết thúc theo cách nào.

Cùng một câu UPDATE đưa tồn từ 3 xuống 1. Dự đoán lúc kết thúc transaction sẽ thấy số nào ở mỗi nhánh.

![Tồn ban đầu 3, UPDATE thành 1. COMMIT giữ 1, ROLLBACK trả lại 3.](/images/lessons/sql-transaction-outcomes.svg)

Đọc số 1 ở giữa khi transaction còn mở. COMMIT giữ số đã ghi, còn ROLLBACK hủy thay đổi rồi trả tồn về 3. Hai nhánh là hai lần chạy từ cùng số dư ban đầu.

## ACID

### Đọc bốn cam kết qua một lần giữ tồn kho

Nếu bước trừ tồn và bước ghi phiếu giữ hàng cùng nằm trong một transaction, rollback sẽ bỏ cả hai. Đó là tính nguyên tử (atomicity). Quy tắc `CHECK (quantity >= 0)` tiếp tục áp dụng khi trừ tồn, minh họa cách ràng buộc giúp giữ trạng thái hợp lệ (consistency). Một phiên Read Committed khác chưa đọc được số 1 chưa commit, minh họa cô lập (isolation). Khi COMMIT đã được xác nhận với cấu hình độ bền thông thường, thay đổi đã ghi có thể được phục hồi sau khi PostgreSQL khởi động lại (durability).

Hãy theo nhánh còn lại: yêu cầu giữ năm chiếc khi kho chỉ có ba. Số lượng dự kiến sẽ ra sao và transaction sẽ kết thúc ở đâu?

## CHECK trong transaction

### Theo dõi một lần ghi bị từ chối

Trong ví dụ tồn kho, thử trừ 5 thay vì 2. Giá trị dự kiến là −2, nên ràng buộc `CHECK (quantity >= 0)` từ chối câu `UPDATE`. Dự đoán phản hồi của `SELECT` và của `COMMIT` đứng sau nó. Khối dưới đây là bản ghi một phiên psql trên PostgreSQL 16: mỗi câu lệnh có phản hồi của máy chủ ngay bên dưới. Muốn tự thử, chạy lần lượt từng câu trong phiên đang có bảng `demo_stock`.

```text
BEGIN;
BEGIN
UPDATE demo_stock SET quantity = quantity - 5 WHERE code = 'PEN';
ERROR:  new row for relation "demo_stock" violates check constraint "demo_stock_quantity_check"
DETAIL:  Failing row contains (PEN, -2).
SELECT quantity FROM demo_stock WHERE code = 'PEN';
ERROR:  current transaction is aborted, commands ignored until end of transaction block
COMMIT;
ROLLBACK
SELECT quantity FROM demo_stock WHERE code = 'PEN';
 quantity
----------
        3
(1 row)
```

Theo dấu từng câu:

- `UPDATE` tính ra dòng mới `(PEN, -2)`. Dòng này vi phạm `demo_stock_quantity_check`, tên PostgreSQL tự đặt cho ràng buộc CHECK của cột `quantity`, nên câu lệnh bị hủy.
- Từ lúc đó giao dịch ở trạng thái aborted (đã hỏng). PostgreSQL từ chối mọi câu tiếp theo, kể cả một `SELECT` vô hại, với thông báo `current transaction is aborted, commands ignored until end of transaction block`. Thông báo này là hậu quả. Muốn biết chuyện bắt đầu từ đâu, quay lại lỗi đầu tiên ở câu cập nhật, thay vì sửa `SELECT`.
- `COMMIT` gửi vào một giao dịch aborted không xác nhận gì cả. PostgreSQL thực hiện ROLLBACK và trả về tag `ROLLBACK`. Câu `COMMIT` không báo lỗi, nên ứng dụng chỉ kiểm tra "có lỗi hay không" sẽ tưởng đã lưu. Phải xử lý lỗi của câu trước đó hoặc đọc tag trả về.
- Giao dịch đã kết thúc, nên `SELECT` cuối đọc lại giá trị 3 vốn đã được xác nhận.

Cách kết thúc rõ ràng là gửi `ROLLBACK` ngay khi nhận lỗi. Nếu giao dịch có một điểm lưu đặt trước câu lỗi, có thể quay về điểm lưu đó để giữ phần hợp lệ phía trước khi nghiệp vụ cho phép tiếp tục, như trong [bài bổ sung về SAVEPOINT](/#/lesson/advanced-24/learn).

## Kiểm tra số dòng là một phần đường thành công

UPDATE tác động 0 dòng có thể là thất bại nghiệp vụ dù không có exception. Hãy phân biệt “database chấp nhận câu lệnh” với “đủ mọi bước của yêu cầu đã xảy ra”. Khi operation cần đúng một dòng, RETURNING hoặc số dòng tác động phải được kiểm tra trước khi commit.

Ở dòng PEN còn 3, thêm điều kiện `quantity >= 5` cho thao tác giữ 5 món:

```sql
UPDATE demo_stock
SET quantity = quantity - 5
WHERE code = 'PEN' AND quantity >= 5
RETURNING quantity;
```

```text
 quantity
----------
(0 rows)

UPDATE 0
```

Không dòng nào thỏa `WHERE`, nên `RETURNING` rỗng, tag là `UPDATE 0` và không có lỗi. Tồn vẫn là 3 và giao dịch (nếu có) vẫn dùng tiếp được. Trạng thái này khác lần cố ghi số âm bị `CHECK` từ chối. Trong cả hai trường hợp, ứng dụng không được ghi một phiếu giữ 5 món, vì lượt giữ hàng chưa thực sự xảy ra. Khi nhận 0 dòng, ứng dụng phải chủ động `ROLLBACK` thay vì đi tiếp tới `COMMIT`.

## Autocommit và ranh giới BEGIN

### Đặt đường hoàn tác trước thao tác cần bảo vệ

Mặc định của PostgreSQL 16: một câu lệnh gửi ngoài khối `BEGIN` chạy như một transaction ngầm của riêng nó và tự commit khi câu đó thành công. psql cũng mặc định như vậy (biến `AUTOCOMMIT` của psql là `on`). Các khối ở đầu bài dựa vào điều này: `CREATE TEMP TABLE` và `INSERT` chạy trước `BEGIN` nên số dư 3 đã được xác nhận trước khi giao dịch mở.

Một câu lỗi dưới autocommit vẫn bị hủy trọn vẹn: nếu một `UPDATE` sửa nhiều dòng và chỉ một dòng vi phạm `CHECK`, không dòng nào đổi. Không có trạng thái aborted kéo dài, vì transaction ngầm kết thúc cùng câu lỗi:

```text
UPDATE demo_stock SET quantity = quantity - 5 WHERE code = 'PEN';
ERROR:  new row for relation "demo_stock" violates check constraint "demo_stock_quantity_check"
DETAIL:  Failing row contains (PEN, -2).
SELECT quantity FROM demo_stock WHERE code = 'PEN';
 quantity
----------
        3
(1 row)
```

Mặt trái là câu đã autocommit thì không còn gì để hoàn tác. Tồn đang là 3. Khối dưới tạo bảng nhật ký, trừ 2 dưới autocommit, rồi mới `BEGIN` để ghi nhật ký. Giả sử bước ghi nhật ký thất bại ở phía ứng dụng và ứng dụng gửi `ROLLBACK`. Dự đoán tồn và số dòng nhật ký.

```sql
CREATE TEMP TABLE demo_stock_log (
    code text NOT NULL,
    change integer NOT NULL
);
UPDATE demo_stock SET quantity = quantity - 2 WHERE code = 'PEN';
BEGIN;
INSERT INTO demo_stock_log VALUES ('PEN', -2);
ROLLBACK;
SELECT quantity FROM demo_stock WHERE code = 'PEN';
SELECT count(*) AS log_rows FROM demo_stock_log;
```

Viết chuỗi thời điểm và đặt ranh giới sau từng câu. `UPDATE` commit ngay khi xong, tồn đổi từ 3 xuống 1. `BEGIN` mở một transaction chỉ bao quanh `INSERT`. `ROLLBACK` hủy dòng nhật ký nhưng không chạm tới lần trừ đã commit. Hai câu đọc trả `quantity` là 1 và `log_rows` là 0: tồn đã giảm mà không có nhật ký. Nếu gửi thêm một `ROLLBACK` lúc này, PostgreSQL chỉ cảnh báo `WARNING:  there is no transaction in progress` và không đổi gì.

Khi cả hai thao tác cần cùng tồn tại, `BEGIN` phải đứng trước cả hai. Khối dưới đưa tồn về 3 rồi làm lại với ranh giới đúng:

```sql
UPDATE demo_stock SET quantity = 3 WHERE code = 'PEN';
BEGIN;
UPDATE demo_stock SET quantity = quantity - 2 WHERE code = 'PEN';
INSERT INTO demo_stock_log VALUES ('PEN', -2);
ROLLBACK;
SELECT quantity FROM demo_stock WHERE code = 'PEN';
SELECT count(*) AS log_rows FROM demo_stock_log;
```

Lần này `ROLLBACK` hủy cả hai thao tác: `quantity` trở về 3 và `log_rows` vẫn là 0. Driver trong ứng dụng có thể quản lý ranh giới khác psql, chẳng hạn tự gửi `BEGIN` trước câu đầu tiên. Phải biết công cụ hoặc driver đang dùng chế độ nào trước khi dựa vào khả năng rollback.

## Ghi nhớ

- Trong `BEGIN`, phiên đọc được thay đổi của chính nó. `COMMIT` giữ thay đổi, `ROLLBACK` hủy nó, còn phiên khác ở Read Committed chỉ thấy giá trị đã commit.
- Thiếu `BEGIN`, mỗi câu là một transaction riêng. Câu lỗi bị hủy trọn vẹn, câu thành công đã commit và một `ROLLBACK` gửi sau không hoàn tác được nó.
- Sau một lỗi trong giao dịch, mọi câu tiếp theo bị từ chối cho tới khi giao dịch kết thúc. `COMMIT` gửi lúc đó thực chất là `ROLLBACK`.
- `UPDATE 0` không phải lỗi. Kiểm tra số dòng hoặc `RETURNING` trước khi commit.

Vẽ cả đường lỗi và đường thành công. Mỗi đường cần kết thúc transaction rõ ràng, giữ đúng trạng thái cuối và không để caller hiểu một tác vụ dở dang là thành công.

## Đọc thêm

[PostgreSQL 16: Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html) · [COMMIT](https://www.postgresql.org/docs/16/sql-commit.html)
