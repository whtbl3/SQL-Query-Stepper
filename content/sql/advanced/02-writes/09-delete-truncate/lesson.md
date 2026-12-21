---
schema_version: 1
id: sql-advanced-delete-truncate
title: DELETE, TRUNCATE và ý nghĩa của việc xóa
description: Chọn xóa từng bản ghi hay làm trống bảng và xét các dữ liệu phụ thuộc
  cùng yêu cầu giữ lịch sử.
order: 3
estimated_minutes: 17
time_breakdown:
  reading: 15
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-09
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-update
status: published
---

# DELETE, TRUNCATE và ý nghĩa của việc xóa

Trong bảng thử có một đơn nháp và một đơn đã thanh toán. Yêu cầu đầu tiên là bỏ đúng đơn nháp và xem nội dung dòng vừa xóa. Sau đó hãy thử đổi yêu cầu thành làm trống bảng nạp tạm để thấy vì sao phạm vi dữ liệu quyết định câu lệnh cần dùng.

## DELETE và RETURNING

### Xóa đúng một đơn nháp và đọc dòng vừa xóa

Ở câu xóa bên dưới, hãy thử từng điều kiện lên đơn 101 và đơn 102. Mã đơn giúp chọn đúng bản ghi. Trạng thái giúp đảm bảo bản ghi ấy vẫn là đơn nháp lúc câu lệnh thực sự xóa.

```sql
CREATE TEMP TABLE demo_orders (
    order_id integer PRIMARY KEY,
    status text NOT NULL
);
INSERT INTO demo_orders VALUES (101, 'draft'), (102, 'paid');
DELETE FROM demo_orders
WHERE order_id = 101 AND status = 'draft'
RETURNING order_id, status;
```

Đơn 101 có đúng mã và đang ở `draft`, nên bị xóa và xuất hiện trong `RETURNING`. Đơn 102 vẫn nằm trong bảng. Nếu đơn 101 chuyển sang `paid` trước khi lệnh xử lý, mã đơn vẫn khớp nhưng trạng thái không khớp. Khi đó, `RETURNING` không có dòng và ứng dụng có thể đọc lại trạng thái để giải thích vì sao lệnh không xóa.

![Đơn nháp 101 đi qua điều kiện và xuất hiện trong kết quả DELETE. Đơn 102 vẫn nằm trong bảng.](/images/lessons/sql-advanced-09-delete-truncate.svg)

Bây giờ đổi yêu cầu từ “bỏ một đơn nháp” thành “chuẩn bị bảng nạp tạm cho lượt nhập mới”. Lúc này ta muốn bỏ mọi dòng và giữ bảng để nạp lại. Sự thay đổi về phạm vi là lý do phải cân nhắc câu lệnh khác.

## DELETE và TRUNCATE khác mục tiêu

DELETE chọn từng dòng theo WHERE. TRUNCATE làm trống cả bảng theo cơ chế riêng, không có WHERE, dùng loại khóa mạnh và có quy tắc riêng khi có khóa ngoại. Nó phù hợp với một số tác vụ làm trống staging, không phải cách viết ngắn cho việc xóa vài đơn.

Trong PostgreSQL, TRUNCATE có thể được rollback trong transaction; không nên học một khẩu quyết lấy từ hệ quản trị khác rằng nó luôn không thể hoàn tác. Dù vậy, khả năng rollback không thay thế việc chọn đúng phạm vi và quản lý dependency.

Thử công việc làm trống trên một bảng nạp tạm riêng. Ghi trước số dòng ở hai thời điểm. Ngay sau `TRUNCATE`, bảng còn bao nhiêu dòng? Sau khi hủy giao dịch, số đó là bao nhiêu?

```sql
CREATE TEMP TABLE demo_import_queue (order_id integer PRIMARY KEY);
INSERT INTO demo_import_queue VALUES (101), (102);
```

Sau khi chạy xong phần tạo bảng và thêm dữ liệu, chạy khối tiếp theo trong **cùng phiên PostgreSQL**. Giao dịch này bắt đầu khi bảng đã có hai dòng.

```sql
BEGIN;
TRUNCATE TABLE demo_import_queue;
SELECT COUNT(*) AS during_transaction FROM demo_import_queue;
ROLLBACK;
SELECT COUNT(*) AS after_rollback FROM demo_import_queue;
```

Lần đếm đầu trả 0. Lần đếm sau trả 2 vì PostgreSQL hủy thay đổi của `TRUNCATE` khi quay lại giao dịch. Ví dụ cho thấy hai quyết định riêng. Câu lệnh chọn phạm vi là cả bảng. Ranh giới giao dịch quyết định phạm vi thay đổi nào được xác nhận.

## Hủy đơn có thể là cập nhật trạng thái

Nếu cần giữ lịch sử mua, kiểm toán hoặc đối soát thanh toán, xóa vật lý đơn có thể làm mất bằng chứng cần thiết. Có thể dùng status cancelled hoặc một dấu hiệu xóa mềm, nhưng khi ấy mọi truy vấn và ràng buộc liên quan phải hiểu chính sách đó. Xóa mềm không tự làm dữ liệu vô hình ở mọi nơi.

Đơn 101 đang ở trạng thái draft. Nếu bộ phận hỗ trợ cần tra lại lý do hủy, `UPDATE` có thể đổi dòng thành (101, 'cancelled') và lưu thời điểm hủy. `DELETE` lấy hẳn dòng 101 khỏi kết quả đọc. Khi có thanh toán P7 tham chiếu đơn 101, một khóa ngoại dùng `NO ACTION` còn có thể chặn `DELETE`. Quyết định nghiệp vụ phải tính cả dòng đơn và dữ liệu đang dựa vào nó.

## Thử câu hỏi về dữ liệu phụ thuộc

Nếu đơn còn dòng hàng, database chặn, xóa theo hay cắt liên kết? Câu trả lời đến từ khóa ngoại và chính sách ON DELETE sẽ học ở chương sau. Trước khi xóa, phải biết quan hệ nào đang được bảo vệ thay vì coi lỗi khóa ngoại là trở ngại cần bỏ qua.

Nếu payment P7 trỏ vào đơn 101, thử đọc ba kết quả dự kiến. Với `NO ACTION`, đơn và thanh toán vẫn còn vì lệnh xóa bị chặn. Với `CASCADE` trên chính khóa ngoại đó, xóa 101 cũng xóa P7. Nếu chỉ đổi trạng thái 101 sang cancelled, cả hai mã vẫn tồn tại. Cần chọn hành vi theo quy định lưu chứng từ.

## DELETE và TRUNCATE

### Phân biệt dòng vừa xóa với bảng còn lại

Sau `DELETE`, có hai tập kết quả cần đọc. `RETURNING` cho biết dòng nào vừa rời khỏi bảng. Một câu `SELECT` kế tiếp cho biết những gì còn lại. Trong ví dụ, `RETURNING` hiện mã 101 và trạng thái draft. `SELECT` chỉ còn mã 102, vì điều kiện chưa từng chọn đơn đã thanh toán. Nếu người kiểm tra thấy mã 101 trong kết quả xóa rồi tưởng nó vẫn tồn tại, hãy đọc nhãn của từng câu lệnh trước khi kết luận.

Tiếp theo xét hàng đợi nhập lại được từ tệp. Nếu cần xóa hết các bản ghi đợt thử, `TRUNCATE` diễn đạt phạm vi là toàn bảng. Hãy đổi yêu cầu thành “chỉ bỏ dữ liệu nhập lỗi và giữ phần còn lại”. Lúc này trước tiên phải tìm điều kiện định nghĩa bản ghi lỗi, kiểm tra số dòng rồi dùng `DELETE` với điều kiện đó. Hai thao tác chỉ có thể cho cùng kết quả ở trường hợp người dùng thực sự chọn toàn bảng.

Nếu vẫn cần theo dõi ai hủy một đơn, hãy thử hỏi báo cáo tuần sau phải phân biệt gì. Đơn đã bị xóa không còn cho báo cáo một dòng để nhận diện. Đơn chuyển trạng thái sang canceled vẫn có mã và có thể mang thời điểm hủy. Chọn giữa xóa và đổi trạng thái dựa trên thông tin mà hệ thống còn cần sau hành động.

## Ghi nhớ

Xóa là một thay đổi domain và lịch sử, không chỉ giải phóng dòng. Chọn DELETE, TRUNCATE hay đổi trạng thái theo chính xác thông tin cần biến mất và thông tin cần tiếp tục tồn tại.

## Đọc thêm

[PostgreSQL 16: Data manipulation](https://www.postgresql.org/docs/16/dml.html)
