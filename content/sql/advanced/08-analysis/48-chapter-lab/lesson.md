---
schema_version: 1
id: sql-advanced-chapter-lab-48
title: "Duyệt cây nhân sự"
description: "Đi từ một nhân viên đến các cấp dưới và tránh lặp trên đường đi."
order: 8
estimated_minutes: 10
time_breakdown:
  reading: 3
  practice: 7
  quiz: 0
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-48
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-chapter-quiz-47
status: published
---

# Duyệt cây nhân sự

Ta có một danh sách nhân viên, mỗi dòng chỉ biết người quản lý trực tiếp. Muốn in cả nhánh của nhân viên 1, ta phải lần lượt đi qua từng cấp. Mỗi dòng kết quả sẽ cho thấy nhân viên đang ở độ sâu nào và đã đi qua các mã nào để tới đó.

## WITH RECURSIVE

### Đi từ người quản lý xuống từng cấp

Nhân viên 1 quản lý 2 và 3. Nhân viên 2 quản lý 4. Trước khi chạy, thử viết đường đi của 4 và dự đoán độ sâu nếu tính người xuất phát là cấp 0.

```sql
WITH RECURSIVE staff(id, manager_id) AS (
  VALUES (1, NULL::int), (2, 1), (3, 1), (4, 2)
),
tree(id, depth, path) AS (
  SELECT id, 0, ARRAY[id]
  FROM staff
  WHERE id = 1
  UNION ALL
  SELECT s.id, t.depth + 1, t.path || s.id
  FROM tree AS t
  JOIN staff AS s ON s.manager_id = t.id
  WHERE NOT s.id = ANY(t.path)
)
SELECT id, depth, path
FROM tree
ORDER BY depth, id;
```

Kết quả của 4 là độ sâu 2 và đường đi `{1,2,4}`. Phần đầu cho ta dòng 1. Phần đệ quy đi thêm một cạnh mỗi lượt và kiểm tra mảng đường đi trước khi thêm mã. Điều kiện ấy chặn lượt ghé lại một người đã xuất hiện trên chính nhánh đó nếu dữ liệu có vòng.

![Từ 1, lượt đầu sinh 2 và 3. Lượt tiếp theo chỉ nhánh qua 2 còn có con 4.](/images/lessons/sql-advanced-48-chapter-lab.svg)

Đổi điều kiện bắt đầu thành `WHERE id = 2`. Lần này kết quả chỉ có 2 và 4. Hãy kiểm tra xem độ sâu của 4 thay đổi ra sao. Nó giảm xuống 1 vì độ sâu được tính từ điểm bắt đầu của truy vấn.

**Kết quả trước khi đổi điều kiện**

| id | depth | path |
| --- | --- | --- |
| 1 | 0 | {1} |
| 2 | 1 | {1,2} |
| 3 | 1 | {1,3} |
| 4 | 2 | {1,2,4} |

## WITH RECURSIVE và kiểm tra từng lượt

### Quan sát nhánh nào còn sinh dòng

Trước khi chạy, viết tập dòng mới sau mỗi vòng. Anchor có 1. Lượt kế tìm 2 và 3. Sau đó 2 sinh 4 còn 3 không sinh gì. Lượt từ 4 rỗng và truy vấn kết thúc. Đọc luôn path bên cạnh depth để biết một mã được tìm từ đâu. Nếu chỉ in depth, hai người ở cấp 1 chưa cho biết họ đi qua ai khi gốc có nhiều nhánh.

Sau khi đổi điểm bắt đầu thành 2, đừng chỉ so số dòng. So cả path của 4, từ {1,2,4} thành {2,4}. Nếu cần giữ đường dẫn toàn tổ chức khi lọc bộ phận, dựng cây từ gốc 1 trước rồi lọc kết quả, vì đặt điều kiện ngay tại anchor định nghĩa lại gốc.
