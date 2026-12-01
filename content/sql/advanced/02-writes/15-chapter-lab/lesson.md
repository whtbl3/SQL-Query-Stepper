---
schema_version: 1
id: sql-advanced-chapter-lab-15
title: "Nhập đơn hàng"
description: "Nhập nhiều dòng cùng lúc và kiểm tra giá trị mặc định."
order: 9
estimated_minutes: 8
time_breakdown:
  reading: 3
  practice: 5
  quiz: 0
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-15
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-chapter-quiz-14
status: published
---

# Nhập đơn hàng

Mở một phiên PostgreSQL thử nghiệm riêng cho bài này để các bảng tạm được giữ giữa các bước.

Bạn có một đợt nhập gồm hai đơn và muốn nhận lại mã cùng trạng thái sau khi ghi. Một dòng có trạng thái truyền từ nguồn. Dòng kia cần trạng thái mặc định.

## INSERT và RETURNING

### Ghi hai đơn và đọc lại trạng thái

Ta nhập hai dòng trong một câu, dùng DEFAULT đúng ở vị trí tương ứng với cột status. Dự đoán trạng thái của đơn 102 trước khi chạy.

```sql
CREATE TEMP TABLE lab_orders (
    order_id integer PRIMARY KEY,
    customer_id integer NOT NULL,
    status text NOT NULL DEFAULT 'placed'
);
INSERT INTO lab_orders (order_id, customer_id, status)
VALUES (101, 1, 'paid'), (102, 2, DEFAULT)
RETURNING order_id, status;
```

Đơn 101 trả paid, đơn 102 trả placed. Nếu đổi mã 102 thành 101 trên một bảng trống, cả câu lệnh bị từ chối vì hai dòng trùng khóa. Khi nhập từ SELECT, kiểm tra số cột và thứ tự giá trị trước khi chuyển phép đọc thành phép ghi.

![Hai mã cùng đi qua một câu INSERT. Dòng 102 lấy trạng thái mặc định.](/images/lessons/sql-advanced-15-chapter-lab.svg)

**Kết quả cần đọc lại**

| order_id | status |
| --- | --- |
| 101 | paid |
| 102 | placed |

## RETURNING và kiểm tra lần nhập

### Phân biệt bản ghi mới với toàn bộ bảng

Trước khi ghi, viết hai dòng sẽ gửi ra giấy. Nếu tệp đã có trạng thái paid cho 101, giữ nó. Với 102, mặc định chỉ xuất hiện vì ta chủ động đặt `DEFAULT` ở đúng vị trí. Hãy thử thay `DEFAULT` bằng `NULL` trên một bảng mới trong phiên thử. Khi đó `NOT NULL` sẽ từ chối cả câu, kể cả dòng 101 có trạng thái hợp lệ. Một câu `SELECT` sau lỗi trên bảng vừa tạo sẽ trả rỗng khi chạy ở chế độ autocommit.

Khi chuyển thành nhập tệp, dùng `RETURNING` để ghi nhận đúng những mã của lần nhập này. Một `SELECT` không điều kiện có thể chứa cả các đơn từ hôm qua. Hãy so các mã trả về với hai mã nguồn, rồi thử lại lỗi trùng trên bảng rỗng để phân biệt lỗi khóa và lỗi dữ liệu đầu vào.
