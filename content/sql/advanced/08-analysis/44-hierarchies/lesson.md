---
schema_version: 1
id: sql-advanced-hierarchies
title: Duyệt cây phân cấp và phát hiện chu trình
description: Chọn hướng duyệt, giữ depth/path và phân biệt cây hợp lệ với một quan
  hệ tham chiếu có chu trình.
order: 4
estimated_minutes: 32
time_breakdown:
  reading: 25
  practice: 5
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-44
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-recursive-cte
status: published
---

# Duyệt cây phân cấp và phát hiện chu trình

Maya quản lý Leo, và Leo quản lý Ava. Báo cáo cần tìm tất cả những người dưới Maya dù sau này có thêm cấp. Ta sẽ dùng mã của Maya làm điểm bắt đầu, rồi dùng đúng một quy tắc để tìm cấp kế. Hãy theo từng mã qua `depth` và `path` để biết từ đâu mỗi người xuất hiện.

## WITH RECURSIVE và JOIN

### Đi từ người quản lý xuống từng cấp dưới

Mỗi dòng trong `tree` cần giữ hai thông tin bên cạnh tên. `depth` cho biết có bao nhiêu cạnh từ điểm bắt đầu, và `path` ghi các mã trên tuyến đó. Hãy dự đoán giá trị kế tiếp của cả hai trường khi đi từ Leo tới Ava.

`path` dùng ba phép trên mảng đã gặp ở bài CTE đệ quy. `ARRAY[employee_id]` tạo mảng một phần tử, PostgreSQL in là `{1}`. `parent.path || child.employee_id` nối mã con vào cuối mảng của dòng cha. `x = ANY(arr)` đúng khi `x` có trong mảng, nên `NOT child.employee_id = ANY(parent.path)` chỉ giữ mã con chưa có trên đường đi. Cách viết này tương đương `child.employee_id <> ALL(parent.path)`.

```sql
WITH RECURSIVE staff(employee_id, name, manager_id) AS (
    VALUES (1, 'Maya', NULL::integer),
           (2, 'Leo', 1), (3, 'Ava', 2)
), tree AS (
    SELECT employee_id, name, manager_id, 0 AS depth,
           ARRAY[employee_id] AS path
    FROM staff
    WHERE employee_id = 1
    UNION ALL
    SELECT child.employee_id, child.name, child.manager_id,
           parent.depth + 1, parent.path || child.employee_id
    FROM tree AS parent
    JOIN staff AS child ON child.manager_id = parent.employee_id
    WHERE NOT child.employee_id = ANY(parent.path)
)
SELECT employee_id, name, depth, path
FROM tree
ORDER BY path;
```

| employee_id | name | depth | path |
| ---: | --- | ---: | --- |
| 1 | Maya | 0 | {1} |
| 2 | Leo | 1 | {1,2} |
| 3 | Ava | 2 | {1,2,3} |

Dòng Maya được tạo với `depth = 0` và `path = {1}`. Lượt sau tìm `manager_id = 1`, nhận Leo, cộng độ sâu thành 1 và nối 2 vào mảng. Với Leo là dòng cha, lượt kế tiếp tìm `manager_id = 2` và nhận Ava ở độ sâu 2 với đường đi `{1,2,3}`. Ava không có cấp dưới trong dữ liệu này nên lượt sau dừng.

![Từ Maya, phép JOIN tìm Leo trong lượt đầu rồi tìm Ava từ Leo ở lượt kế.](/images/lessons/sql-advanced-44-hierarchies.svg)

Trên mỗi lượt ghép, hãy thử điều kiện chặn chu trình trước khi cộng thêm mã. Nếu một hàng đề xuất quay lại Maya, mã 1 đã nằm trong đường đi hiện tại nên nhánh đó bị bỏ. Đổi điểm bắt đầu sẽ thay cả tập người được xét lẫn mốc để tính `depth`.

## Đổi anchor là đổi phạm vi báo cáo

Bắt đầu ở employee_id 2 cho cây con Leo–Ava, không gồm Maya. Bắt đầu ở manager_id IS NULL lấy mọi gốc có khai báo như vậy, nhưng không phát hiện các thành phần không nối tới gốc, chẳng hạn một chu trình tách rời.

Ví dụ tự chứa sau có Maya là gốc, Leo báo cáo cho Maya, còn Nora và Omar ghi người kia là quản lý của mình. Hai người này tạo một vòng không nối tới gốc nào. Thay vì chỉ in `tree`, truy vấn nối mọi nhân viên với `tree` bằng `LEFT JOIN` để thấy ai không được chạm tới:

```sql
WITH RECURSIVE staff(employee_id, name, manager_id) AS (
    VALUES (1, 'Maya', NULL::integer), (2, 'Leo', 1),
           (5, 'Nora', 6), (6, 'Omar', 5)
), tree AS (
    SELECT employee_id, 0 AS depth, ARRAY[employee_id] AS path
    FROM staff
    WHERE manager_id IS NULL
    UNION ALL
    SELECT child.employee_id, parent.depth + 1,
           parent.path || child.employee_id
    FROM tree AS parent
    JOIN staff AS child ON child.manager_id = parent.employee_id
    WHERE child.employee_id <> ALL(parent.path)
)
SELECT s.employee_id, s.name, s.manager_id, t.depth, t.path
FROM staff AS s
LEFT JOIN tree AS t ON t.employee_id = s.employee_id
ORDER BY s.employee_id;
```

| employee_id | name | manager_id | depth | path |
| ---: | --- | ---: | ---: | --- |
| 1 | Maya | NULL | 0 | {1} |
| 2 | Leo | 1 | 1 | {1,2} |
| 5 | Nora | 6 | NULL | NULL |
| 6 | Omar | 5 | NULL | NULL |

Anchor chỉ lấy Maya vì chỉ Maya có `manager_id IS NULL`. Từ Maya tới được Leo, rồi phép lặp dừng. Nora và Omar không bao giờ vào working table, nên điều kiện path không có dịp chặn hay báo vòng của họ. Dòng có `depth` là NULL chính là danh sách cần audit: những mã không có trong `tree`. Trong bảng `employees` của Chalkline Store, khóa ngoại `fk_employees_manager_id` chỉ bảo đảm `manager_id` trỏ tới một nhân viên có thật, còn `ck_employees_manager_self` (`manager_id <> employee_id`) chỉ chặn một người tự quản lý chính mình. Không ràng buộc nào chặn vòng từ hai người trở lên như Nora và Omar.

Đối chiếu từng hàng của CTE với một nút trong hình để kiểm tra depth và path, thay vì chỉ nhìn danh sách tên cuối cùng.

Nếu anchor là Leo, cây kết quả bắt đầu ở Leo và không tự đi ngược lên Maya. Mũi tên trong hình là hướng tìm cấp dưới. Muốn đi lên chuỗi quản lý phải đổi điều kiện JOIN; đổi ORDER BY không làm thay đổi hướng duyệt.

## Path vừa hỗ trợ thứ tự vừa bảo vệ lặp

Kiểm tra mã chưa nằm trong path ngăn nhánh quay vào người đã đi qua. Nó làm truy vấn kết thúc trong trường hợp chu trình trên nhánh, nhưng không tự thông báo dữ liệu sai cho người quản trị. Nếu mục tiêu là audit, cần giữ hoặc báo các cạnh tạo chu trình thay vì chỉ im lặng bỏ qua. Có hai cách tối thiểu: liệt kê các mã không có trong `tree` như ví dụ Nora và Omar ở trên, hoặc thay điều kiện path bằng `CYCLE employee_id SET is_cycle USING visited` như ở bài CTE đệ quy, rồi lọc `WHERE is_cycle` để giữ dòng tạo vòng.

Khi đang xét Ava với path {1,2,3}, dữ liệu lỗi có thể chỉ Maya là con của Ava. Mã Maya là 1 đã nằm trong path, nên điều kiện kiểm tra loại dòng mới trước khi nối. Với một người con mới mã 4 chưa có trong mảng, đường dẫn được nối thành {1,2,3,4}. Dùng path ở `SELECT` cuối để in người đó ngay trong nhánh của Ava.

## JOIN đệ quy

### Đổi hướng đi bằng cách đọc cạnh quản lý

Dòng Ava mang manager_id 2. Nếu đang ở Leo và muốn đi xuống, chọn các dòng nguồn có manager_id bằng employee_id của Leo. Mỗi lượt có thể tìm được nhiều người. Nếu muốn đi lên từ Ava, cần nối manager_id của dòng đang đi với employee_id của dòng quản lý. Hãy viết lại cặp cột trước khi chạy. Đảo hai phía ở ví dụ đi xuống sẽ tìm cấp trên hoặc không tìm được dòng mới tại gốc.

Truy vấn đi lên bắt đầu ở Ava và đặt `steps_up` là số bước tính từ Ava. Cặp cột trong JOIN là `m.employee_id = up.manager_id`: dòng quản lý `m` là dòng có mã bằng `manager_id` của dòng đang đi.

```sql
WITH RECURSIVE staff(employee_id, name, manager_id) AS (
    VALUES (1, 'Maya', NULL::integer),
           (2, 'Leo', 1), (3, 'Ava', 2)
), up AS (
    SELECT employee_id, name, manager_id, 0 AS steps_up
    FROM staff
    WHERE employee_id = 3
    UNION ALL
    SELECT m.employee_id, m.name, m.manager_id, up.steps_up + 1
    FROM up
    JOIN staff AS m ON m.employee_id = up.manager_id
)
SELECT employee_id, name, manager_id, steps_up
FROM up
ORDER BY steps_up;
```

| employee_id | name | manager_id | steps_up |
| ---: | --- | ---: | ---: |
| 3 | Ava | 2 | 0 |
| 2 | Leo | 1 | 1 |
| 1 | Maya | NULL | 2 |

Ava có `manager_id = 2`, nên lượt 1 tìm được Leo. Leo có `manager_id = 1`, nên lượt 2 tìm được Maya. Tại Maya, `manager_id` là NULL. Phép so `NULL = m.employee_id` không đúng với dòng nào, nên JOIN không trả dòng, working table rỗng và phép lặp dừng ở gốc. Mỗi người chỉ có một quản lý nên mỗi lượt đi lên tìm được tối đa một dòng.

Đổi gốc thành Leo. Leo có depth 0 và path {2}. Ava vẫn được tìm thấy nhưng depth trở thành 1 và path {2,3}. Maya vắng mặt vì nằm phía trên. Nếu chỉ cần cấp dưới, bỏ gốc ở `SELECT` cuối bằng depth > 0. Lọc gốc khỏi anchor làm mất điểm bắt đầu và toàn bộ nhánh.

## Ghi nhớ

Khóa ngoại chỉ bảo đảm manager tồn tại, không bảo đảm quan hệ tạo thành cây. Một truy vấn phân cấp đúng phải quyết định cả hướng, điểm bắt đầu, thứ tự và chính sách với chu trình hay thành phần mồ côi.

## Đọc thêm

[PostgreSQL 16: WITH RECURSIVE](https://www.postgresql.org/docs/16/queries-with.html#QUERIES-WITH-RECURSIVE) · [CYCLE](https://www.postgresql.org/docs/16/queries-with.html#QUERIES-WITH-CYCLE) · [ANY/ALL với mảng](https://www.postgresql.org/docs/16/functions-comparisons.html)

## Tự dựng báo cáo danh mục con

Tab Practice cho một danh mục có tham chiếu vòng. Ghi riêng bảng nguồn với một dòng mỗi danh mục và bảng làm việc với một dòng mỗi đường đi. Tìm các dòng có mã cha bằng mã hiện tại, rồi ghi từng con với độ sâu và đường dẫn riêng. Kiểm tra đường dẫn trước khi thêm mỗi mã mới.

Mỗi dòng của bảng làm việc là một đường đi từ gốc, không phải một nút. Khi mỗi nút chỉ có một cột cha như `manager_id` hay `parent_id`, mỗi nút có tối đa một cha. Từ một gốc, chỉ có một đường đi tới mỗi nút, nên mỗi nút xuất hiện tối đa một lần và đếm dòng cũng là đếm nút. Khi quan hệ là nhiều-nhiều, như danh sách nguyên liệu (BOM) trong đó một linh kiện nằm trong nhiều cụm, cùng một nút có thể có nhiều dòng, mỗi dòng ứng với một đường đi riêng. Khi trình bày kết quả, lọc gốc ra sau cùng nếu báo cáo chỉ hỏi hậu duệ.

Thử lại bằng cách đổi gốc và kiểm tra đường đi có còn chạm vòng hay không. Practice chấm bước suy luận, còn ví dụ đệ quy chạy trong PostgreSQL riêng. Sau đó làm [Báo cáo trực tiếp và gián tiếp](/#/practice/interviews/cl-org-closure). Bài này cần báo cáo từ mọi người quản lý và giữ mã gốc trong mỗi lượt để biết khoảng cách thuộc cặp nào.

<!-- dc:exercise id="sql-advanced-hierarchies-ex1" -->
