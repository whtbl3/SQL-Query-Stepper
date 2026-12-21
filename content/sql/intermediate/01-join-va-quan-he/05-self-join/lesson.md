---
schema_version: 1
id: sql-intermediate-self-join
title: SELF JOIN — Quan hệ trong cùng một bảng
description: 'Bài 05: Nhân viên–quản lý và danh mục cha–con.'
order: 5
estimated_minutes: 35
time_breakdown:
  reading: 20
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- employees
- categories
columns_used:
  employees:
  - employee_id
  - manager_id
  - name
  categories:
  - category_id
  - parent_category_id
  - name
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-right-full-join
status: published
---

# Bài 05. SELF JOIN — Kết hợp một bảng với chính nó

Bạn có mã của một nhân viên và cần tìm tên quản lý trực tiếp. Cả hai tên nằm trong `employees`, nhưng một dòng đóng vai nhân viên còn dòng kia đóng vai quản lý. Ta sẽ đặt tên cho hai vai trò rồi lần theo `manager_id`. Trường hợp người đứng đầu sẽ cho thấy khi nào cần giữ dòng dù thiếu người quản lý.

## Nhân viên và người quản lý

Bảng `employees` có `employee_id` là khóa chính và `manager_id` tham chiếu đến `employee_id` của một nhân viên khác. Một số dòng:

| employee_id | name | manager_id |
|---:|---|---:|
| 1 | Employee 1 | NULL |
| 2 | Employee 2 | NULL |
| 3 | Employee 3 | 2 |
| 4 | Employee 4 | 3 |
| 5 | Employee 5 | 1 |

Trước khi chạy SQL, đặt hai bản nhìn của `employees` cạnh nhau. Bên `e` trả lời “đang xét ai?”. Bên `m` trả lời “mã quản lý thuộc về ai?”. Chỉ có một bảng nguồn.

![Cùng bảng employees mang hai vai trò. Bên e, hàng 3 trỏ tới m.2, hàng 4 trỏ tới m.3 và hàng 5 trỏ tới m.1.](/images/lessons/sql-self-join-roles.svg)

Theo đường của nhân viên 4. Số 3 xuất phát từ cột `e.manager_id` nhưng phải chạm cột `m.employee_id`. Khi đọc đoạn SQL tiếp theo, giữ đúng hai vai trò này. Dòng 1 và 2 của bên `e` có khóa quản lý `NULL`. INNER bỏ chúng khi không tìm được cặp. LEFT có thể giữ chúng và điền `NULL` vào tên quản lý.

## INNER JOIN cùng một bảng

Tìm quản lý của nhân viên 4 bằng tay. Trong dòng mang bí danh `e`, đọc `manager_id`. Sang bản sao mang bí danh `m`, tìm dòng có `employee_id` bằng số vừa đọc. Hai bí danh là hai vai trò trong cùng một câu truy vấn. PostgreSQL đọc `JOIN` là `INNER JOIN` khi không ghi kiểu nối. Có thể bỏ `AS` trước mỗi bí danh bảng.

```sql runnable
SELECT e.employee_id, e.name AS employee_name,
       m.name AS manager_name
FROM employees AS e
JOIN employees AS m ON e.manager_id = m.employee_id
WHERE e.employee_id BETWEEN 1 AND 5
ORDER BY e.employee_id;
```

| employee_id | employee_name | manager_name |
|---:|---|---|
| 3 | Employee 3 | Employee 2 |
| 4 | Employee 4 | Employee 3 |
| 5 | Employee 5 | Employee 1 |

Nhân viên 4 có `manager_id = 3`, nên phía `m` cho tên Employee 3. Khi đến nhân viên 3, số cần tra là 2 và phía `m` trả Employee 2. Viết `m.employee_id = e.manager_id` vẫn cho cùng các cặp vì hai cột được so sánh giữ nguyên. Đổi thành `e.employee_id = m.manager_id` thì câu hỏi thành “ai ghi người ở `e` làm quản lý?”. Chẳng hạn, nhân viên 3 ở `e` lúc này khớp nhân viên 4 ở `m`.

Bộ lọc xét đủ nhân viên 1–5. Chỉ có ba dòng 3, 4 và 5 vì đó là những người tìm được quản lý.

## Dùng LEFT JOIN để giữ người đứng đầu

Giữ nguyên phạm vi 1–5 và đổi kiểu nối. Hãy dự đoán tên quản lý của hai nhân viên 1 và 2.

```sql runnable
SELECT e.employee_id, e.name AS employee_name,
       m.name AS manager_name
FROM employees AS e
LEFT JOIN employees AS m ON e.manager_id = m.employee_id
WHERE e.employee_id BETWEEN 1 AND 5
ORDER BY e.employee_id;
```

| employee_id | employee_name | manager_name |
|---:|---|---|
| 1 | Employee 1 | NULL |
| 2 | Employee 2 | NULL |
| 3 | Employee 3 | Employee 2 |
| 4 | Employee 4 | Employee 3 |
| 5 | Employee 5 | Employee 1 |

Nhân viên 1 và 2 có `manager_id = NULL`. LEFT JOIN giữ mỗi dòng nhân viên và điền `NULL` vào các cột quản lý bị thiếu. Báo cáo có đủ năm dòng.

## Hai cấp quản lý

```sql runnable
SELECT e.employee_id, e.name AS employee_name,
       m.name AS manager_name,
       gm.name AS managers_manager
FROM employees AS e
LEFT JOIN employees AS m ON m.employee_id = e.manager_id
LEFT JOIN employees AS gm ON gm.employee_id = m.manager_id
WHERE e.employee_id IN (4, 5)
ORDER BY e.employee_id;
```

| employee_id | employee_name | manager_name | managers_manager |
|---:|---|---|---|
| 4 | Employee 4 | Employee 3 | Employee 2 |
| 5 | Employee 5 | Employee 1 | NULL |

Bí danh `gm` tra mã quản lý từ dòng đã ghép ở `m`. Nhân viên 4 dẫn đến quản lý 3, rồi mã quản lý trên dòng 3 dẫn đến nhân viên 2. Nhân viên 5 dẫn đến quản lý 1, có mã quản lý là `NULL`. LEFT JOIN lần hai giữ nhân viên 5 và để tên cuối là `NULL`. Mỗi lần nối thêm chỉ đi qua một cấp đã viết rõ. Bài CTE đệ quy ở Advanced xử lý cây có độ sâu thay đổi.

## Danh mục cha–con

```sql runnable
SELECT c.category_id, c.name AS category_name,
       p.name AS parent_name
FROM categories AS c
LEFT JOIN categories AS p ON c.parent_category_id = p.category_id
WHERE c.category_id BETWEEN 1 AND 5
ORDER BY c.category_id;
```

| category_id | category_name | parent_name |
|---:|---|---|
| 1 | Retail | NULL |
| 2 | Home | Retail |
| 3 | Kitchen | Home |
| 4 | Outdoor | NULL |
| 5 | Sports | Outdoor |

Đây là một **self-referencing foreign key**, cùng bản chất với quan hệ nhân viên–quản lý.

## Một dòng có thể ghép với chính nó không?

Thử một mẫu tự chứa bằng `VALUES` với ba nhân viên. Maya không có quản lý, Leo do Maya quản lý và Ava do Leo quản lý.

```sql
WITH staff(employee_id, name, manager_id) AS (
    VALUES (1, 'Maya', NULL::integer),
           (2, 'Leo', 1), (3, 'Ava', 2)
)
SELECT e.name AS employee_name, m.name AS manager_name
FROM staff AS e
LEFT JOIN staff AS m ON m.employee_id = e.manager_id
ORDER BY e.employee_id;
```

Kết quả là Maya–NULL, Leo–Maya, Ava–Leo. Gán mã quản lý của Ava bằng 3 trong mẫu này thì phép nối trả Ava–Ava. Khóa ngoại tự tham chiếu chỉ kiểm tra mã được tham chiếu có tồn tại. Chalkline Store có thêm ràng buộc `CHECK (manager_id <> employee_id)` để cấm một nhân viên tự quản lý trực tiếp.

## Kết luận

SELF JOIN là một cách dùng JOIN, không phải từ khóa riêng. Hãy chọn bí danh theo hai vai trò và chọn LEFT JOIN khi muốn giữ các dòng không có cha/người quản lý.
