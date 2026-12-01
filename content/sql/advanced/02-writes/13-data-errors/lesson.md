---
schema_version: 1
id: sql-advanced-data-errors
title: Đọc lỗi dữ liệu để sửa đúng nguyên nhân
description: Phân biệt sai định dạng, vi phạm ràng buộc và lỗi trạng thái transaction;
  không sửa bằng cách bỏ bảo vệ dữ liệu.
order: 7
estimated_minutes: 17
time_breakdown:
  reading: 15
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-13
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-upsert
status: published
---

# Đọc lỗi dữ liệu để sửa đúng nguyên nhân

Khi ghi sản phẩm, một mã đã tồn tại và một số lượng âm sẽ bị từ chối vì hai lý do khác nhau. Hãy đối chiếu lỗi với cột và ràng buộc trong bảng thử. Ta cần nhận ra điều gì phải sửa trên dữ liệu trước khi chạy lại lệnh ghi.

## PRIMARY KEY, UNIQUE, NOT NULL và CHECK

### Phân biệt lỗi bằng cách đổi một giá trị mỗi lần

Trước tiên, lưu một dòng hợp lệ. Khi thử các giá trị bên dưới, bắt đầu từ dòng này và chỉ đổi một điều kiện mỗi lần. Như vậy ta có thể đối chiếu lỗi với quy tắc cụ thể.

```sql
CREATE TEMP TABLE demo_products (
    product_id integer PRIMARY KEY,
    code text NOT NULL UNIQUE,
    quantity integer CONSTRAINT quantity_nonnegative CHECK (quantity >= 0)
);
INSERT INTO demo_products VALUES (1, 'PEN', 2);
```

Dòng có mã 1, code `PEN` và số lượng 2 thỏa cả ba loại kiểm tra. Giữ nguyên mã 1 nhưng đổi code thành `BOOK` sẽ chạm khóa chính. Giữ code `PEN` nhưng dùng mã 2 sẽ chạm `UNIQUE`. Dùng một mã mới và code `NULL` sẽ chạm `NOT NULL`. Sau cùng, dùng mã và code đều hợp lệ với số lượng âm sẽ chạm `quantity_nonnegative`.

![Sau khi dòng (1, PEN, 2) đã tồn tại, mã sản phẩm và mã kho có thể cùng báo lỗi duy nhất. Tên ràng buộc chỉ ra giá trị cần truy ngược.](/images/lessons/sql-advanced-13-data-errors.svg)

Khi đọc một lỗi thật, tìm tên ràng buộc và đối chiếu với dữ liệu gửi đi. Nếu tên là `quantity_nonnegative`, ta kiểm tra đầu vào số lượng trước. Tên có nghĩa của ràng buộc rút ngắn việc tìm nguyên nhân, nhất là khi một bảng có nhiều quy tắc cùng loại.

## Tên ràng buộc làm lỗi dễ diễn giải

Tên quantity_nonnegative nói rõ quy tắc bị vi phạm. Trong hệ thật, đặt tên ràng buộc có ý nghĩa giúp ứng dụng ánh xạ lỗi thành thông báo đúng cho người dùng. Không nên phân tích mỗi chuỗi tiếng Anh của error như một API ổn định; khi lập trình, SQLSTATE và metadata lỗi do driver cung cấp phù hợp hơn.

Dòng đã lưu là (1, 'PEN', 2). Hai lần ghi (1, 'BOOK', 2) và (2, 'PEN', 2) đều có SQLSTATE 23505. Ở dòng đầu, constraint của khóa chính dẫn tới `product_id` 1. Ở dòng sau, constraint duy nhất của mã kho dẫn tới PEN. Nếu nghiệp vụ cho phép sinh mã nội bộ mới, việc đó có thể xử lý trường hợp thứ nhất. Với trường hợp thứ hai, mã kho PEN vẫn trùng dù ID có đổi.

## Sửa theo nguyên nhân, không theo biểu hiện

Tệp gửi lại `(1, 'PEN', 2)`, đúng bằng dòng đã lưu. Nếu đây là bản sao của cùng một yêu cầu, ứng dụng có thể nhận diện nó qua mã yêu cầu. Với `(2, 'PEN', 2)`, cùng mã kho lại thuộc hai mã sản phẩm. Cần tra lại sản phẩm nguồn trước khi quyết định sửa mã nào.

Dòng `(2, 'BOOK', -1)` cần xử lý khác. Dữ liệu là phiếu điều chỉnh giảm một món, nhưng cột `quantity` của bảng này lưu số tồn cuối. Nếu tồn cũ là 3, sau điều chỉnh số tồn phải là 2. Ghi đúng đại lượng vào cột sẽ xử lý được lỗi mà vẫn giữ quy tắc số tồn không âm.

## Lỗi tiếp theo có thể chỉ là hậu quả transaction

Trong một transaction tường minh của PostgreSQL, một lệnh lỗi có thể để transaction ở trạng thái aborted. Những lệnh sau bị từ chối cho tới khi ROLLBACK hoặc phục hồi về savepoint phù hợp. Khi đó cần tìm lỗi đầu tiên, không chỉ sửa thông báo cuối cùng trong log.

Trong một giao dịch, `INSERT` (2, 'BOOK', -1) bị `CHECK` số lượng từ chối. Thử `SELECT` ngay trong giao dịch đó sẽ gặp thông báo giao dịch đã hỏng. Câu `SELECT` vẫn hợp lệ về cú pháp. Sau `ROLLBACK`, chạy lại chính câu `SELECT` sẽ đọc được dòng PEN ban đầu. Khi xem log, bắt đầu từ lỗi ở lần ghi BOOK.

## SQLSTATE và tên ràng buộc

### Chọn đúng cách xử lý cho mỗi dòng bị từ chối

Ở đợt nhập giả định, giữ bản (1, PEN, 2) đã lưu rồi thử từng dòng mới riêng. Dòng (2, PEN, 2) có mã nội bộ mới nhưng mã kho đã dùng. Dòng (2, BOOK, -1) vượt qua kiểm tra duy nhất nhưng vi phạm điều kiện số lượng không âm. Hai khai báo có thể cùng trả nhóm mã 23505 cho giá trị trùng, nên dùng tên ràng buộc để biết trùng cột nào. Sau đó đối chiếu hai dòng trong file với bản đã lưu. Chỉ chọn quy tắc bỏ qua trùng nếu chúng thật sự mang cùng một giao dịch hoặc sản phẩm theo thiết kế.

Nếu một lần ghi lỗi ở giữa transaction, câu lệnh kế tiếp có thể báo giao dịch đang ở trạng thái lỗi. Quay lại tìm câu đầu tiên báo 23505, 23514 hoặc 23502 trước khi sửa dữ liệu. Khi cần thử tiếp trong cùng giao dịch, đặt `SAVEPOINT` trước bước có khả năng lỗi và quay về mốc đó. Thử lại toàn bộ giao dịch khi nghiệp vụ yêu cầu cả đợt cùng thành công.

## Ghi nhớ

Một báo cáo lỗi tốt gồm operation, mã đối tượng và quy tắc liên quan, đồng thời giữ nguyên lỗi kỹ thuật để debug. Dữ liệu bị từ chối đúng còn tốt hơn dữ liệu sai được lưu thành công rồi trở thành một con số báo cáo đáng tin nhầm.

## Đọc thêm

[PostgreSQL 16: Data definition](https://www.postgresql.org/docs/16/ddl.html)
