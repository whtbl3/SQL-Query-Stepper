---
schema_version: 1
id: sql-advanced-savepoints-locking
title: SAVEPOINT, khóa dòng và giao dịch đồng thời
description: Phục hồi một phần transaction và đặt điều kiện cập nhật tại nơi database
  có thể phối hợp các phiên cạnh tranh.
order: 3
estimated_minutes: 27
time_breakdown:
  reading: 25
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-24
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-commit-rollback
status: published
---

# SAVEPOINT, khóa dòng và giao dịch đồng thời

Kho còn một món và hai người đặt cùng lúc. Thay vì đọc số tồn rồi tự tính ở ứng dụng, ta sẽ đặt điều kiện “còn hàng” ngay trong lệnh trừ tồn. Bắt đầu bằng một câu lệnh có thể trả về đúng dòng đã sửa, rồi xét chỗ cần quay lại khi giao dịch có nhiều bước hơn.

![Trong hai nhánh thay thế, B chờ cùng một khóa. Khi A kết thúc, B kiểm tra điều kiện trên phiên bản có thể ghi.](/images/lessons/sql-advanced-24-savepoints-locking.svg)

## UPDATE có điều kiện

### Giữ món hàng cuối cùng bằng một lần ghi

Đọc `WHERE` như hai tiền đề trước khi trừ tồn. Dòng phải là mã `PEN` và số lượng hiện có phải ít nhất 1. Ứng dụng sẽ dùng `RETURNING` để biết có thật sự giữ được món cuối hay không.

```sql
CREATE TEMP TABLE demo_stock (
    code text PRIMARY KEY,
    quantity integer NOT NULL CHECK (quantity >= 0)
);
INSERT INTO demo_stock VALUES ('PEN', 1);
UPDATE demo_stock
SET quantity = quantity - 1
WHERE code = 'PEN' AND quantity >= 1
RETURNING code, quantity;
```

Ở lần chạy đầu, số lượng 1 đáp ứng điều kiện. `SET` giảm xuống 0 và `RETURNING` trả một dòng. Chạy lại trên cùng trạng thái đã ghi sẽ trả rỗng, vì 0 không còn thỏa điều kiện. Đây là cách phân biệt thành công của câu SQL với thành công của việc mua hàng.

Nếu hai giao dịch cùng muốn sửa dòng này ở Read Committed, một giao dịch phải đợi giao dịch đang giữ dòng. Khi giao dịch trước xác nhận số lượng 0, PostgreSQL kiểm tra lại điều kiện trên phiên bản mới của dòng cho giao dịch đang đợi. Điều kiện thất bại nên lượt sau không trừ thêm. Nếu giao dịch trước hủy thay đổi, lượt sau có thể tiếp tục với số lượng 1. Bài toán tiếp theo là khi một lần mua gồm nhiều câu lệnh và ta chỉ muốn thử lại một phần.

Bảng TEMP chỉ minh họa một phiên. Muốn quan sát hai phiên cạnh tranh, cần một bảng thử dùng chung và hai kết nối độc lập. Không dùng hai bảng TEMP riêng rồi suy ra đã kiểm tra lock giữa hai người dùng.

## SAVEPOINT và ROLLBACK TO SAVEPOINT

### Quay lại một mốc trong giao dịch đang mở

Ta có thể dùng `SAVEPOINT` để thử thêm một món tùy chọn sau khi đã giữ được món chính. Giả sử đã giữ bút, sau đó khách đổi ý về sách. Cần hoàn tác phần giữ sách và xác nhận phần giữ bút.

```sql
CREATE TEMP TABLE demo_cart_stock (
    code text PRIMARY KEY,
    quantity integer NOT NULL CHECK (quantity >= 0)
);
INSERT INTO demo_cart_stock VALUES ('PEN', 1), ('BOOK', 1);
BEGIN;
UPDATE demo_cart_stock SET quantity = quantity - 1 WHERE code = 'PEN';
SAVEPOINT before_optional_item;
UPDATE demo_cart_stock SET quantity = quantity - 1 WHERE code = 'BOOK';
ROLLBACK TO SAVEPOINT before_optional_item;
COMMIT;
SELECT code, quantity FROM demo_cart_stock ORDER BY code;
```

Khi đặt điểm lưu, bút đã giảm xuống 0 và sách còn 1. `ROLLBACK TO SAVEPOINT` quay về đúng trạng thái đó nhưng giao dịch vẫn đang mở. Sau `COMMIT`, kết quả có `BOOK = 1` và `PEN = 0`. Nếu dùng `ROLLBACK` cho cả giao dịch, cả hai lại là 1. Chọn vị trí điểm lưu bằng cách chỉ ra chính xác bước nào cần giữ khi phần thử thất bại.

## SELECT FOR UPDATE

### Một khách giữ món cuối, người còn lại phải chờ

Ở ví dụ đầu bài, ta thấy câu `UPDATE` giảm tồn kho từ 1 xuống 0. Để hiểu chuyện gì xảy ra khi cả hai khách cùng đặt, cần quan sát **hai kết nối độc lập trên cùng một dòng**. Mở phiên A và phiên B trong cùng một cơ sở dữ liệu PostgreSQL thử nghiệm riêng, rồi chạy phần chuẩn bị ở A. Nếu công cụ dùng chế độ xác nhận thủ công, chạy `COMMIT` sau phần chuẩn bị. Bảng ở đây phải nhìn thấy được từ cả hai phiên, nên dùng một bảng thường trong schema của bài thử.

```sql
CREATE SCHEMA chalkline_lock_lab;
CREATE TABLE chalkline_lock_lab.stock (
    code text PRIMARY KEY,
    quantity integer NOT NULL CHECK (quantity >= 0)
);
INSERT INTO chalkline_lock_lab.stock VALUES ('PEN', 1), ('BOOK', 1);
```

**1. Phiên A giữ khóa.** Chạy đoạn sau, nhưng để giao dịch mở. Câu đọc trả 1 và giữ khóa trên dòng `PEN`. Câu cập nhật của A giảm tồn xuống 0 trong giao dịch đó.

```sql
BEGIN ISOLATION LEVEL READ COMMITTED;
SELECT quantity FROM chalkline_lock_lab.stock WHERE code = 'PEN' FOR UPDATE;
UPDATE chalkline_lock_lab.stock SET quantity = quantity - 1 WHERE code = 'PEN';
```

**2. Phiên B đọc rồi thử đặt.** Câu `SELECT` thường trả 1, là giá trị đã được xác nhận gần nhất. Nó chưa thấy số 0 mà A đang giữ trong giao dịch. Khi B chạy đến `UPDATE`, chính câu ghi này phải chờ A nhả khóa.

```sql
BEGIN ISOLATION LEVEL READ COMMITTED;
SELECT quantity FROM chalkline_lock_lab.stock WHERE code = 'PEN';
UPDATE chalkline_lock_lab.stock SET quantity = quantity - 1
WHERE code = 'PEN' AND quantity >= 1
RETURNING quantity;
```

**3. Trở lại A và chạy `COMMIT`.** B tiếp tục rồi kiểm tra lại `quantity >= 1` trên dòng mới. Lúc này tồn kho là 0, nên B cập nhật 0 dòng và `RETURNING` trả rỗng. Kết thúc giao dịch của B bằng `COMMIT`. Nếu lặp lại từ tồn kho 1 và cho A chạy `ROLLBACK` ở bước 3, B sẽ thấy dòng vẫn đủ hàng và cập nhật được. Hãy dự đoán số dòng `RETURNING` trước khi kết thúc A trong mỗi lần thử.

## Deadlock

### Khi mỗi phiên đang chờ một dòng do phiên kia giữ

Vừa rồi chỉ B phải chờ A. Giờ xét hai dòng. A giữ khóa `PEN`, B giữ khóa `BOOK`. Nếu A tiếp tục yêu cầu `BOOK`, A phải chờ B. Nếu B kế tiếp yêu cầu `PEN`, B cũng phải chờ A. Vòng chờ này là **deadlock**. PostgreSQL phát hiện vòng chờ và hủy một trong hai giao dịch.

Một cách giảm khả năng gặp tình huống đó là để mọi nơi cần khóa cả hai dòng đều lấy khóa theo cùng thứ tự, chẳng hạn `BOOK` trước rồi mới `PEN`. Nếu giao dịch bị hủy vì deadlock, thao tác cần được thử lại từ đầu sau khi xử lý giao dịch cũ.

| Lượt | Phiên A | Phiên B |
| --- | --- | --- |
| 1 | Giữ PEN | Giữ BOOK |
| 2 | Muốn BOOK, chờ B | Vẫn giữ BOOK |
| 3 | Vẫn chờ BOOK | Muốn PEN, chờ A |

Ở lượt 2, B vẫn có thể kết thúc để A chạy tiếp. Vòng chờ chỉ hình thành ở lượt 3. Nếu cả hai phiên lấy BOOK trước, phiên đến sau phải chờ ngay từ lần lấy đầu tiên, trước khi có cơ hội giữ PEN và chặn ngược phiên kia.

## READ COMMITTED và REPEATABLE READ

### Vì sao hai lần đọc có thể thấy hai giá trị khác nhau?

Đưa tồn kho `PEN` về 1 sau khi cả hai phiên đã kết thúc giao dịch. Lần này cho A mở giao dịch và chạy `SELECT` thường trước. A đọc được 1. Sau đó để B cập nhật tồn kho thành 0 và xác nhận giao dịch. A vẫn đang mở giao dịch. Hãy đoán số A đọc được lần thứ hai.

| Chế độ của A | Lần đọc đầu | B xác nhận giá trị 0 | Lần đọc tiếp theo trong A |
| --- | ---: | --- | ---: |
| `READ COMMITTED` | 1 | B xác nhận giữa hai câu đọc | 0 |
| `REPEATABLE READ` | 1 | B xác nhận giữa hai câu đọc | 1 |

Ở Read Committed, mỗi câu đọc dùng một ảnh chụp dữ liệu mới tại thời điểm câu lệnh bắt đầu. Ở Repeatable Read, lần đọc thứ hai vẫn dùng ảnh chụp của giao dịch được lấy từ câu đọc đầu tiên trong bài thử. Muốn tự đối chiếu, chạy lại cùng thứ tự với `BEGIN ISOLATION LEVEL REPEATABLE READ` ở A. Trước mỗi lần thử, kết thúc các giao dịch cũ và đặt lại tồn kho về 1.

`SERIALIZABLE` bảo vệ thêm một yêu cầu. Kết quả của các giao dịch thành công phải tương đương với một thứ tự chạy lần lượt nào đó. Khi PostgreSQL không thể giữ yêu cầu này, nó có thể báo lỗi tuần tự hóa. Khi đó ứng dụng cần thử lại **toàn bộ giao dịch** với dữ liệu đang có, vì các quyết định ở bước đầu có thể thay đổi.

Khi kết thúc phần thử, đóng hoặc kết thúc giao dịch ở cả hai phiên rồi xóa đối tượng thử nghiệm.

```sql
DROP TABLE chalkline_lock_lab.stock;
DROP SCHEMA chalkline_lock_lab;
```

## SELECT FOR UPDATE và quy tắc nhìn thấy dữ liệu

### Theo dõi câu đọc và câu ghi của B riêng biệt

Đặt mình vào phiên B sau khi A đã trừ tồn nhưng chưa xác nhận. `SELECT` thường ở B trả 1 từ bản đã xác nhận. Đó là câu trả lời cho yêu cầu đọc tại thời điểm ấy. Nó chưa dành hàng cho B. Khi B tới `UPDATE`, câu ghi cần làm việc với dòng đang bị A giữ, nên B chờ. Trước khi tiếp tục, hãy dự đoán kết quả của `RETURNING` dựa trên hai cách kết thúc A trong hình.

Nếu A commit, PostgreSQL xét lại điều kiện với tồn 0 và không cập nhật ở B. Nếu A rollback, tồn trở về 1, B có thể cập nhật và nhận 0. Cách đọc sai thường gặp là lấy kết quả `SELECT 1` làm bảo đảm cho `UPDATE` sau đó. Viết điều kiện giữ hàng trong chính `UPDATE` và kiểm tra số dòng thực sự được cập nhật. Với công việc cần quyết định qua nhiều bước đọc rồi ghi, bài thử `SELECT` FOR `UPDATE` cho thấy chỗ nào lấy khóa trước khi quyết định.

## Ghi nhớ

Khi giao dịch gặp trục trặc, hãy chỉ ra vấn đề đang xét. Điểm lưu cho phép quay lại một bước. Khóa quyết định thao tác nào cần đợi. Chế độ cách ly quyết định câu đọc thấy phiên bản dữ liệu nào.

## Đọc thêm

[PostgreSQL 16: Khóa tường minh](https://www.postgresql.org/docs/16/explicit-locking.html)

[PostgreSQL 16: Cách ly giao dịch](https://www.postgresql.org/docs/16/transaction-iso.html)
