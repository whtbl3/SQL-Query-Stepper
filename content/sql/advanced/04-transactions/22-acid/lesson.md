---
schema_version: 1
id: sql-advanced-acid
title: Transaction và tính nguyên tử
description: Nhóm các thay đổi thuộc cùng một quyết định nghiệp vụ và phân biệt nguyên
  tử với tính đúng của logic.
order: 1
estimated_minutes: 22
time_breakdown:
  reading: 20
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-22
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-deduplication
status: published
---

# Transaction và tính nguyên tử

Tài khoản A có 100, tài khoản B có 20. Chuyển 30 cần ghi cả phép trừ và phép cộng. Hãy theo dõi hai số dư khi đã chạy cả hai lệnh, rồi xem số dư nào còn lại khi xác nhận hoặc hủy giao dịch.

## BEGIN và COMMIT

### Theo dõi hai số dư và thử hủy thay đổi

Câu lệnh tạo bảng và ghi hai số dư đầu chạy trước `BEGIN`. Sau `BEGIN`, theo dõi hai thay đổi như một nhóm. Hãy tính tổng sau từng lệnh để thấy trạng thái nào có thể tồn tại trong lúc xử lý và trạng thái nào cần xuất hiện ở kết quả cuối.

```sql
CREATE TEMP TABLE demo_accounts (
    account_id integer PRIMARY KEY,
    balance numeric(10, 2) NOT NULL CHECK (balance >= 0)
);
INSERT INTO demo_accounts VALUES (1, 100), (2, 20);
BEGIN;
UPDATE demo_accounts SET balance = balance - 30 WHERE account_id = 1;
UPDATE demo_accounts SET balance = balance + 30 WHERE account_id = 2;
COMMIT;
SELECT * FROM demo_accounts ORDER BY account_id;
```

Sau khi trừ A, phiên đang chạy thấy A = 70 và B = 20. Sau khi cộng B, phiên đó thấy A = 70 và B = 50. Tổng trở lại 120. `COMMIT` hoàn tất cả hai thay đổi, nên lần đọc sau đó nhận 70 và 50. Nếu thay `COMMIT` bằng `ROLLBACK`, cùng lần đọc sẽ thấy 100 và 20.

![Tổng tiền vẫn 120, còn mỗi tài khoản thay đổi theo đúng hướng.](/images/lessons/sql-advanced-22-acid.svg)

Đặt câu lệnh thứ hai trong cùng giao dịch cho phép ta hủy cả bước trừ nếu bước cộng thất bại. Tuy vậy, ứng dụng vẫn phải biết bước cộng đã thực sự cập nhật đúng tài khoản. Chẳng hạn, mã tài khoản B sai có thể cho số dòng cập nhật bằng 0. Ta sẽ quay lại điều kiện thành công này sau khi hiểu các thuộc tính của giao dịch.

## ACID

### Đọc bốn thuộc tính qua cùng một lần chuyển tiền

**Atomicity** trả lời điều gì xảy ra nếu phải hủy sau khi đã trừ A. PostgreSQL hủy cả nhóm thay đổi kể từ `BEGIN`, nên A trở về 100. **Consistency** hỏi trạng thái được lưu phải thỏa quy tắc nào. Bảng thử cấm số dư âm bằng `CHECK`. Quy tắc tổng tiền luôn bằng 120 cần được bảo vệ bằng thiết kế của thao tác chuyển tiền, vì ràng buộc trên từng dòng chỉ kiểm tra số dư của dòng đó.

**Isolation** liên quan đến những phiên chạy đồng thời. Nếu dùng bảng chung, một phiên khác ở Read Committed đọc trước `COMMIT` sẽ thấy hai số dư đã được xác nhận trước đó. **Durability** liên quan đến giai đoạn sau khi giao dịch được xác nhận. Trên bảng lưu bền và với cấu hình ghi bền thông thường, cơ sở dữ liệu có thể khôi phục các thay đổi đã xác nhận sau sự cố. Bảng tạm trong ví dụ phục vụ việc quan sát trong một phiên.

Theo cùng một thao tác chuyển 30 qua cả đường thành công lẫn đường hủy. Tổng tiền là điều bạn có thể kiểm tra ở mỗi trạng thái kết thúc.

| Điều cần kiểm tra | Cùng lần chuyển 30 từ A sang B |
| --- | --- |
| Atomicity | Nếu cộng B lỗi, hoàn tác lần trừ A. Số dư về 100 và 20. |
| Consistency | Trừ 130 từ A có 100 cho ra -30, vi phạm điều kiện không âm. |
| Isolation | Phiên đọc ở Read Committed thấy 100 và 20 khi lần chuyển chưa xác nhận. |
| Durability | Sau COMMIT thành công, đọc lại qua một kết nối mới thấy 70 và 50. |

## Nguyên tử chưa đủ chứng minh chuyển tiền thành công

Nếu tài khoản B không tồn tại, `UPDATE` thứ hai có thể báo 0 dòng mà không phát sinh lỗi SQL. Lúc đó A đã bị trừ 30 và phía B chưa nhận tiền. Ứng dụng cần kiểm tra mỗi bước đã sửa đúng một tài khoản. Nếu bước cộng trả 0 dòng, ứng dụng chọn `ROLLBACK` để khôi phục A.

Ví dụ trên giả định mã 1 và 2 có sẵn, số tiền dương và chưa có cạnh tranh đồng thời. Các bài tiếp theo sẽ thêm cách kiểm tra và khóa. Với hệ thanh toán thật, còn cần mã yêu cầu để chống xử lý trùng và cách phối hợp với các hệ thống bên ngoài.

Nếu vế cộng dùng mã 9 không tồn tại, `UPDATE` có thể trả `UPDATE 0` dù câu lệnh hợp lệ. Nếu vẫn `COMMIT`, A còn 70 trong khi B vẫn 20. Đọc kết quả `RETURNING` sau từng vế. Khi một vế không trả dòng nào, hủy giao dịch trước khi chuyển sang bước xác nhận.

## ACID và tiêu chí đúng của giao dịch

### Kiểm tra từng số dư trước khi đọc tổng

Đặt ba cột kiểm tra sau lần chuyển. A phải giảm từ 100 còn 70, B phải tăng từ 20 lên 50, tổng phải là 120. Nếu lệnh trừ và lệnh cộng đều tác động 0 dòng, tổng vẫn là 120 nhưng chưa chuyển tiền. Tính nguyên tử cho phép cả hai câu cùng tồn tại hoặc cùng bị hủy. Nó không tự biết nghiệp vụ mong mỗi câu tác động một dòng. Số dòng trả về và các giá trị mới là hai phép kiểm tra bổ sung.

Điều gì xảy ra ở thời điểm giữa hai lần ghi? Trong phiên chạy giao dịch, A đã thấy 70 còn B chưa tăng. Phiên khác ở Read Committed vẫn chỉ đọc dữ liệu đã xác nhận. Sau khi `COMMIT`, một câu đọc mới bên ngoài thấy cặp 70 và 50. Nếu hủy cả giao dịch, câu đọc mới thấy 100 và 20. Thử giải thích từng kết quả bằng cách chỉ ra người đọc, thời điểm đọc và việc giao dịch đã xác nhận hay chưa.

## Ghi nhớ

Transaction bảo vệ việc công bố nhóm thay đổi. Logic nghiệp vụ và ràng buộc xác định nhóm ấy có đúng hay không. Cần cả hai để một thao tác đáng tin.

## Đọc thêm

[PostgreSQL 16: Transactions](https://www.postgresql.org/docs/16/tutorial-transactions.html)
