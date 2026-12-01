---
schema_version: 1
id: sql-advanced-constraints
title: NOT NULL, UNIQUE, DEFAULT và CHECK
description: Ghép các ràng buộc để bảo vệ một invariant và kiểm tra rõ hành vi với
  NULL.
order: 1
estimated_minutes: 22
time_breakdown:
  reading: 20
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-17
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-data-errors
status: published
---

# NOT NULL, UNIQUE, DEFAULT và CHECK

Ứng dụng gửi một dòng tồn kho nhưng có thể bỏ qua số lượng hoặc gửi một giá trị âm. Hãy dự đoán hai trường hợp ấy đi qua định nghĩa bảng ra sao. Bài này bắt đầu từ một bảng nhỏ để thấy phép gán mặc định và phép kiểm tra dữ liệu được áp dụng ở những lúc khác nhau.

## CHECK, NOT NULL và DEFAULT

### Kiểm tra số lượng có sẵn và số lượng đã giữ

Bảng kho cần kiểm tra cả số lượng có trong kho lẫn số lượng đã giữ cho đơn. Hãy dự đoán điều gì xảy ra nếu số lượng có trong kho giảm từ 10 xuống 2 nhưng số đã giữ vẫn là 3.

```sql
CREATE TEMP TABLE demo_stock (
    product_code text PRIMARY KEY,
    quantity integer NOT NULL DEFAULT 0,
    reserved integer NOT NULL DEFAULT 0,
    CONSTRAINT valid_stock CHECK (
        quantity >= 0 AND reserved >= 0 AND reserved <= quantity
    )
);
INSERT INTO demo_stock (product_code, quantity, reserved)
VALUES ('PEN', 10, 3);
```

Với dòng `PEN` ban đầu, 10 và 3 đều không âm, đồng thời 3 không vượt 10. Sửa số lượng xuống 2 vẫn thỏa điều kiện không âm ở từng cột, nhưng biểu thức cuối `reserved <= quantity` trở thành sai. PostgreSQL từ chối vì bảng yêu cầu ba điều kiện cùng đúng. Đây là một quy tắc về quan hệ giữa hai giá trị trên **cùng một dòng**.

![Khi quantity giảm xuống 2, từng số đều không âm nhưng tổng lượng giữ đã vượt lượng có sẵn.](/images/lessons/sql-advanced-17-constraints.svg)

Nếu chỉ truyền một mã sản phẩm mới, các cột số lượng bị bỏ qua lấy 0 từ `DEFAULT`. Nếu truyền `NULL` tường minh, `NOT NULL` sẽ kiểm tra nó. Ta cần quy tắc này vì `CHECK` chỉ từ chối giá trị cho kết quả `FALSE`. Khi phép so sánh cho kết quả chưa xác định vì thiếu dữ liệu, điều đó chưa đủ để `CHECK` từ chối.

## CHECK không thay NOT NULL

CHECK được đáp ứng khi biểu thức cho TRUE hoặc UNKNOWN; nó từ chối khi FALSE. Vì vậy, `CHECK(quantity >= 0)` riêng lẻ vẫn có thể cho quantity NULL. NOT NULL cần được khai báo nếu thiếu quantity là không hợp lệ.

DEFAULT chỉ được dùng khi cột được bỏ qua hoặc được yêu cầu dùng DEFAULT. Nó không tự thay NULL tường minh và không sửa các bản ghi NULL đã có từ trước.

Đặt hai cập nhật dự kiến cho PEN cạnh nhau. reserved = 12 với quantity = 10 cho 12 <= 10 bằng false, bị `CHECK` chặn. reserved = `NULL` cho kết quả chưa xác định. Nếu bỏ `NOT NULL`, riêng `CHECK` này có thể cho dòng thứ hai đi qua. Dùng cả hai ràng buộc để chặn hai tình huống: đã biết là giữ quá số tồn và chưa biết đang giữ bao nhiêu.

## UNIQUE và dữ liệu thiếu

Trong PostgreSQL thông thường, UNIQUE có thể cho nhiều NULL vì NULL được xem là phân biệt trong ngữ cảnh này. Nếu muốn NULL cũng xung đột theo một chính sách cụ thể, PostgreSQL 16 có lựa chọn NULLS NOT DISTINCT. Đừng giả định hành vi duy nhất với NULL giống nhau ở mọi hệ quản trị hoặc mọi cấu hình.

Khách 1 và 2 đều chưa cung cấp email. Khai báo `UNIQUE`(email) mặc định vẫn cho phép cả hai email `NULL`. Sau khi khách 1 ghi a@example.test, lần khách 2 ghi cùng địa chỉ đó mới bị từ chối. Nếu cột phải có email ở mọi hồ sơ, thêm `NOT NULL` là một quyết định riêng.

## Ràng buộc chỉ nên nói đúng phạm vi nó bảo vệ

CHECK phù hợp với quy tắc trên value của một dòng, không phải cơ chế tùy ý để kiểm tra mọi tổng liên bảng trong một hệ đồng thời. Với quy tắc nhiều dòng, cần thiết kế phù hợp bằng khóa, transaction, unique/exclusion constraints hoặc cơ chế khác tùy trường hợp.

Một cửa hàng có hai dòng phân công quản lý, mỗi dòng active = true. Từng dòng nhìn riêng đều có trạng thái hợp lệ. Quy tắc “chỉ một quản lý đang hoạt động mỗi cửa hàng” phải so hai dòng cùng `store_id`. Trong PostgreSQL, một unique index trên `store_id` chỉ áp dụng `WHERE` active có thể chặn dòng active thứ hai và vẫn cho giữ các dòng active = false để lưu lịch sử.

## CHECK và NOT NULL

### Dùng một dòng để phân biệt điều kiện giữa cột và giá trị thiếu

Ở dòng PEN, hai cột mô tả hai trạng thái của cùng một sản phẩm. Nếu chỉ kiểm tra quantity >= 0 và reserved >= 0, dòng (2, 3) đều vượt qua từng kiểm tra. Thêm reserved <= quantity vì nghiệp vụ yêu cầu so hai cột. Hãy đánh dấu từng biểu thức đúng hay sai cho (10, 3) và (2, 3), sau đó giải thích vì sao chỉ một dòng lưu được.

Nếu reserved là `NULL`, biểu thức reserved <= quantity ra unknown. `CHECK` được thiết kế để bác bỏ false và có thể chấp nhận unknown. `NOT NULL` bảo vệ yêu cầu có giá trị. Với quy tắc trên nhiều dòng, chẳng hạn chỉ một người quản lý đang hiệu lực trong một cửa hàng, cần xác định khóa hoặc cách thực thi phù hợp cho tập dòng. Một phép kiểm tra hai cột cùng dòng không thể đếm các dòng khác.

## Ghi nhớ

Liệt kê từng invariant rồi chọn cơ chế thực thi. Một bảng có nhiều ràng buộc chưa chắc đúng; một bảng bảo vệ đúng những quy tắc cần thiết mới đáng tin.

## Đọc thêm

[PostgreSQL 16: Constraints](https://www.postgresql.org/docs/16/ddl-constraints.html)
