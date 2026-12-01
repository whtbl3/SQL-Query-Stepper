---
schema_version: 1
id: sql-advanced-chapter-lab-26
title: "Chuyển tiền nguyên tử"
description: "Kiểm tra hai vế của một lần chuyển tiền trước khi commit."
order: 5
estimated_minutes: 12
time_breakdown:
  reading: 3
  practice: 9
  quiz: 0
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-26
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-chapter-quiz-25
status: published
---

# Chuyển tiền nguyên tử

Mở một phiên PostgreSQL thử nghiệm riêng cho bài này để các bảng tạm được giữ giữa các bước.

Tài khoản A có 100 và B có 20. Chuyển 30 cần trừ A và cộng B. Đặt trước tiêu chí thành công: mỗi câu ghi trả đúng một dòng, và cả hai thay đổi được xác nhận cùng nhau.

## BEGIN, COMMIT và ROLLBACK

### Kiểm tra cả bên trừ và bên cộng

Chạy phần tạo dữ liệu trước, sau đó chạy phần giao dịch trong cùng phiên. Khi thử nhánh lỗi, đặt lại số dư rồi thay mã B bằng 9. Sau khi thấy lệnh cộng trả rỗng, chạy ROLLBACK để bảo toàn A.

```sql
CREATE TEMP TABLE lab_accounts (
    id integer PRIMARY KEY, balance integer NOT NULL CHECK (balance >= 0)
);
INSERT INTO lab_accounts VALUES (1, 100), (2, 20);
```

```sql
BEGIN;
UPDATE lab_accounts SET balance = balance - 30
WHERE id = 1 AND balance >= 30 RETURNING id, balance;
UPDATE lab_accounts SET balance = balance + 30
WHERE id = 2 RETURNING id, balance;
-- Use COMMIT only after checking both results. Use ROLLBACK on failure.
```

Với hai mã hợp lệ, kết quả trong giao dịch là 70 và 50. Khi thiếu B và dùng ROLLBACK, lần đọc sau trả 100 và 20. Trong ứng dụng, nếu câu trừ tác động 0 dòng, dừng trước câu cộng và hủy giao dịch.

![Câu cộng tiền có thể trả rỗng mà không báo lỗi. Kết quả đó chọn nhánh hoàn tác cả hai vế.](/images/lessons/sql-advanced-26-chapter-lab.svg)

**Số dư sau COMMIT khi cả hai vế thành công**

| id | balance |
| --- | --- |
| 1 | 70 |
| 2 | 50 |

## RETURNING và quyết định kết thúc

### Đọc kết quả từng câu ghi để chọn commit hay rollback

Hãy xem `RETURNING` là biên nhận cho từng vế. Nếu lệnh trừ trả (1, 70), ta đã ghi một dòng trong giao dịch đang mở. Lệnh cộng phải trả tiếp (2, 50). Hai biên nhận là tín hiệu để `COMMIT`. Nếu thay mã B bằng 9, biên nhận thứ hai rỗng. Việc không gặp lỗi SQL chỉ có nghĩa câu lệnh đã chạy được, không bảo đảm đã tìm thấy tài khoản. Chạy `ROLLBACK` rồi đọc hai số dư để thấy cả bảng trở về 100 và 20.

Thử dự đoán nhánh A không đủ tiền trước khi thực hiện. `WHERE` balance >= 30 sẽ trả 0 dòng. Lúc đó dừng trước lệnh cộng, vì ghi vế cộng dù trừ thất bại sẽ tạo tiền. Trong ứng dụng, điều kiện kết thúc đọc theo thứ tự kiểm tra vế trừ, kiểm tra vế cộng, rồi xác nhận.
