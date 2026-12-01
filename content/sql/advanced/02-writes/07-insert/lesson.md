---
schema_version: 1
id: sql-advanced-insert
title: INSERT và nguồn dữ liệu được thêm
description: Thêm dữ liệu với danh sách cột rõ ràng và phân biệt default, NULL, kết
  quả RETURNING và ghi từ SELECT.
order: 1
estimated_minutes: 17
time_breakdown:
  reading: 15
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-07
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-alter-drop
status: published
---

# INSERT và nguồn dữ liệu được thêm

Bạn thêm một đơn mới và có mã đơn, nhưng chưa có ghi chú. Hãy đọc danh sách cột trong `INSERT` và dự đoán giá trị của cả những cột được truyền lẫn những cột bị bỏ qua. Sau khi kiểm tra một dòng, ta sẽ xem chuyện gì xảy ra khi cùng câu lệnh thêm nhiều dòng.

## INSERT

### Xem cột được gán gì khi bị bỏ qua

Hãy đọc hai danh sách ở câu ghi. Danh sách sau tên bảng cho biết cột đích, còn mỗi cặp trong `VALUES` cung cấp giá trị theo thứ tự cột ấy. Dự đoán riêng giá trị `status` và `note` của đơn 102.

```sql
CREATE TEMP TABLE demo_orders (
    order_id integer PRIMARY KEY,
    status text NOT NULL DEFAULT 'placed',
    note text
);
INSERT INTO demo_orders (order_id, note)
VALUES (101, 'Gift'), (102, NULL)
RETURNING order_id, status, note;
```

`(102, NULL)` điền 102 vào `order_id` và `NULL` vào `note`. Cả hai đơn đều nhận trạng thái `placed` vì câu lệnh bỏ qua cột `status`, nên bảng dùng `DEFAULT`. Nếu chuyển thứ tự cột thành `(note, order_id)`, các giá trị cũng phải đảo theo. Tên và thứ tự cột trong định nghĩa bảng không quyết định việc ghép này khi câu `INSERT` đã ghi danh sách rõ ràng.

![Hai đơn có ghi chú khác nhau, nhưng cùng bỏ cột trạng thái nên đều nhận mặc định.](/images/lessons/sql-advanced-07-insert.svg)

| `order_id` | `status` | `note` |
| ---: | --- | --- |
| 101 | `placed` | `Gift` |
| 102 | `placed` | `NULL` |

`RETURNING` cho ta đọc hai dòng vừa ghi, kể cả trạng thái do bảng thêm vào. Thử hình dung thêm một dòng thứ ba trong chính câu lệnh, với mã 101 đã có trong danh sách. Câu lệnh còn thành công cho hai dòng ban đầu hay không? Câu hỏi đó đưa ta đến phạm vi của lỗi khi ghi nhiều dòng.

## INSERT nhiều dòng

### Đọc kết quả của cả một lần nhập

Giả sử bảng đã có đơn 101. Một lần nhập gửi hai đơn mới theo thứ tự 103 rồi 101. Nếu chúng nằm trong cùng câu `INSERT`, 103 có mã hợp lệ nhưng câu lệnh vẫn thất bại vì 101 lặp. Sau lỗi, `SELECT` tìm mã 103 trả rỗng. Nếu ứng dụng gửi hai câu riêng trong chế độ autocommit, lần ghi 103 đã xác nhận trước khi câu ghi 101 thất bại.

| Lần nhập 103 rồi 101 | Đơn 103 sau lỗi |
| --- | --- |
| Một INSERT chứa cả hai dòng | Chưa có |
| Hai INSERT độc lập dưới autocommit | Đã có |

## INSERT ... SELECT

### Lấy hai cột từ tệp nhập

Tệp đến có mã đơn và lời nhắn. Hãy đọc riêng `SELECT` bên dưới, dùng hai mã mới 104 và 105 để không trùng dữ liệu mẫu trước đó. Kết quả `SELECT` có hai cột theo thứ tự `order_id`, note. Ghép theo vị trí với hai cột được liệt kê trong `INSERT`.

```sql
INSERT INTO demo_orders (order_id, note)
SELECT incoming.order_id, incoming.note
FROM (VALUES (104, 'Pickup'), (105, NULL)) AS incoming(order_id, note)
RETURNING order_id, status, note;
```

Cả 104 và 105 trả status = 'placed' vì dữ liệu nhập bỏ cột đó. Riêng note của 105 vẫn là `NULL` vì tệp đã cấp `NULL` ở đúng vị trí. Nếu một nguồn có hai cột cùng kiểu số, việc đảo vị trí vẫn có thể chạy mà ghi sai nghĩa. Đối chiếu từng cột đích với kết quả `SELECT` trước khi nhập.

## Khi chạy lại một lần nhập

Nếu script nhập chạy hai lần, PRIMARY KEY có thể chặn mã trùng, nhưng một bảng dùng khóa tự sinh vẫn có thể lưu hai sự kiện giống nhau. Muốn chống ghi lặp, phải xác định khóa nghiệp vụ hoặc mã yêu cầu duy nhất. Nếu cùng một yêu cầu có thể gửi lại, hãy dùng khóa đó để nhận ra lần ghi trước và giữ kết quả nhất quán.

Lần nhập thứ hai lại nhận mã 104 và lời nhắn Pickup. Nếu `order_id` đến từ hệ thống nguồn và được giữ nguyên, lần nhập lại chạm đúng khóa 104. Nếu mỗi lần nạp tự sinh mã đích mới mà bỏ mã nguồn, cùng tệp có thể tạo 104 ở lần đầu và 106 ở lần sau. Một mã nguồn ổn định giúp hai lần nhập chỉ ra cùng một đơn.

## Ghi nhớ

Nêu rõ cột đích, kiểm tra nguồn và dùng RETURNING khi cần nhận dữ liệu đã ghi. Phân biệt lệnh thêm mới với chính sách nhập lại; bài UPSERT sẽ xử lý một số dạng xung đột có chủ ý.

## Đọc thêm

[PostgreSQL 16: Data manipulation](https://www.postgresql.org/docs/16/dml.html)
