---
schema_version: 1
id: sql-advanced-chapter-lab-21
title: "Bảo vệ và làm sạch dữ liệu khách hàng"
description: "Xem trước bản ghi trùng và xóa theo khóa chính."
order: 5
estimated_minutes: 12
time_breakdown:
  reading: 3
  practice: 9
  quiz: 0
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-21
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-chapter-quiz-20
status: published
---

# Bảo vệ và làm sạch dữ liệu khách hàng

Mở một phiên PostgreSQL thử nghiệm riêng cho bài này để các bảng tạm được giữ giữa các bước.

Hai hồ sơ dùng cùng email nhưng có ngày cập nhật khác nhau. Giữ dòng mới nhất. Nếu bằng ngày, ưu tiên mã lớn hơn. Xem tập ứng viên trước khi xóa bất kỳ dòng nào.

## ROW_NUMBER và DELETE

### Tìm đúng dòng thừa trước khi xóa

Tính số thứ tự trong từng email. Chỉ dòng có rn lớn hơn 1 mới thuộc tập cần xóa.

```sql
CREATE TEMP TABLE lab_contacts (
    contact_id integer PRIMARY KEY, email text NOT NULL, updated_at date NOT NULL
);
INSERT INTO lab_contacts VALUES
    (1, 'alex@example.test', DATE '2026-01-01'),
    (2, 'alex@example.test', DATE '2026-01-03'),
    (3, 'maya@example.test', DATE '2026-01-02');
CREATE TEMP VIEW lab_ranked_contacts AS
SELECT contact_id, ROW_NUMBER() OVER (
    PARTITION BY email ORDER BY updated_at DESC, contact_id DESC
) AS rn FROM lab_contacts;
SELECT contact_id FROM lab_ranked_contacts WHERE rn > 1;
DELETE FROM lab_contacts
WHERE contact_id IN (SELECT contact_id FROM lab_ranked_contacts WHERE rn > 1)
RETURNING contact_id;
```

Cả câu đọc và câu xóa xác nhận mã 1. Mã 2 và 3 còn lại. Trước khi thêm UNIQUE cho email, xác nhận quy tắc nghiệp vụ thật sự chỉ cho phép một hồ sơ trên mỗi email và đã quyết định xử lý hoa thường.

![Tập xóa có mã 1. Mã 2 cùng email nhưng rn 1 nên được giữ.](/images/lessons/sql-advanced-21-chapter-lab.svg)

**Các dòng còn lại sau DELETE**

| contact_id | email |
| --- | --- |
| 2 | alex@example.test |
| 3 | maya@example.test |

## DELETE ... RETURNING

### Dùng cùng danh sách mã cho xem trước và xóa

Tạm dừng sau `SELECT` và viết tập mã dự kiến là {1}. Dòng có mã 1 cũ hơn dòng 2. Dòng 3 là email khác. Nếu câu xóa dùng `WHERE` email = 'alex@example.test', nó có thể chọn cả hai dòng Alex. Điều ta đã tính là mã bản ghi thừa, nên giữ mã đó đến câu ghi. `RETURNING` sau khi xóa cần khớp kết quả xem trước. `SELECT` cuối kiểm tra các mã 2 và 3 còn lại.

Trong dữ liệu thật, nếu đơn đang trỏ đến hồ sơ 1, cần quyết định có ghép đơn sang hồ sơ 2 trước không. Việc chọn bản giữ lại và việc di chuyển tham chiếu là hai phần của cùng đợt dọn. Hãy kiểm tra cả số hồ sơ lẫn số đơn trước và sau. Số hồ sơ giảm một, số đơn chỉ đổi nếu nghiệp vụ yêu cầu.
