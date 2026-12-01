---
schema_version: 1
id: sql-advanced-recursive-cte
title: 'CTE đệ quy: bước khởi đầu, bước lặp và điểm dừng'
description: Lần theo các vòng tạo dữ liệu của truy vấn đệ quy và bảo đảm điều kiện
  dừng gắn với dữ liệu sinh ra.
order: 3
estimated_minutes: 27
time_breakdown:
  reading: 20
  practice: 5
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-43
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-cte
status: published
---

# CTE đệ quy: bước khởi đầu, bước lặp và điểm dừng

Hãy thử sinh dãy 1, 2, 3 bằng một quy tắc lặp. Viết số đầu tiên, dùng số vừa có để tính số mới, rồi tự xác định tại sao không sinh 4. Khi đọc được ba bước trên một dãy số, ta có thể áp dụng cùng cách đọc cho quan hệ cha và con.

## WITH RECURSIVE

### Dùng số vừa có để tạo số kế

Ta muốn sinh 1, 2 và 3. Chọn 1 làm dòng đầu. Nếu đang có 1, cộng 1 để nhận 2. Nếu đang có 2, lại cộng 1 để nhận 3. Khi đã có 3, dừng trước khi cộng tiếp. Hãy nhìn vào **số hiện tại** khi quyết định có làm lượt cộng nữa hay không.

Trong SQL, `SELECT 1` là *anchor*, tức câu tạo dòng khởi đầu. Phần sau `UNION ALL` là *recursive term*, tức câu được dùng ở các lượt lặp. Nó cần đọc số vừa có và tạo số mới, nên có `FROM numbers`. Từ khóa `RECURSIVE` cho phép tham chiếu tên đang được định nghĩa ở chỗ này.

### Working table — mỗi lượt chỉ dùng những dòng vừa sinh

PostgreSQL giữ một *bảng làm việc* (*working table*) chứa đầu vào của lượt tiếp theo. Nó đồng thời tích lũy một bảng kết quả riêng. Sau khởi đầu, cả hai cùng có 1. Khi lượt lặp tạo 2, PostgreSQL thêm 2 vào kết quả và **thay** bảng làm việc hiện tại bằng tập chỉ có 2.

| Bước | Working table lúc vào | Dòng mới qua điều kiện | Kết quả tích lũy |
| --- | --- | --- | --- |
| Anchor | Chưa có | 1 | 1 |
| Lượt 1 | 1 | 2, vì 1 < 3 | 1, 2 |
| Lượt 2 | 2 | 3, vì 2 < 3 | 1, 2, 3 |
| Lượt 3 | 3 | Rỗng, vì 3 < 3 sai | 1, 2, 3 |

![Mỗi lượt nhận tập vừa sinh của lượt trước: {1} qua n < 3 sinh {2}, {2} sinh {3}, còn {3} không qua điều kiện nên tập kế tiếp rỗng và phép lặp kết thúc.](/images/lessons/sql-advanced-43-recursive-cte.svg)

Theo hình, sau lượt 2 chỉ số 3 quay về làm đầu vào. Nếu lấy cả 1, 2, 3 làm đầu vào một lần nữa, số 1 sẽ lại sinh 2. Tách hai tập trong bảng trên giúp dự đoán đúng kết quả. Ở lượt 3 không sinh được dòng nào, nên bảng làm việc rỗng và phép lặp kết thúc. PostgreSQL trả bảng kết quả đã tích lũy.

```sql
WITH RECURSIVE numbers(n) AS (
    SELECT 1
    UNION ALL
    SELECT n + 1
    FROM numbers
    WHERE n < 3
)
SELECT n FROM numbers ORDER BY n;
```

| n |
| ---: |
| 1 |
| 2 |
| 3 |

Nếu đổi `n < 3` thành `n <= 3`, chính dòng 3 qua điều kiện và sinh 4. Đến lượt có đầu vào 4, điều kiện mới sai. Khi hết lượt, `ORDER BY n` trình bày ba dòng theo thứ tự tăng dần trong ví dụ gốc.

## UNION ALL không tự chống chu trình

Dãy số ở ví dụ trước có điều kiện dừng đơn giản: `n` tăng sau mỗi lượt nên sớm muộn `n < 3` sẽ sai. Với quan hệ quản lý hay đồ thị, bước lặp phải lần theo cạnh và xét thêm khả năng dữ liệu quay lại một mã đã gặp. Trong đồ thị A→B và B→A, từ A tìm được B, từ B lại tìm được A, và bước tìm con có thể lặp mãi.

### UNION bỏ dòng đã có trong kết quả

Nếu nối anchor với recursive term bằng `UNION` thay cho `UNION ALL`, PostgreSQL 16 bỏ mỗi dòng mới trùng với **bất kỳ dòng nào đã có trong kết quả tích lũy**, không chỉ trùng trong cùng một lượt. Dòng bị bỏ cũng không vào working table. Truy vấn sau chỉ giữ tên nút:

```sql
WITH RECURSIVE edges(src, dst) AS (
    VALUES ('A', 'B'), ('B', 'A')
), walk(node) AS (
    SELECT 'A'
    UNION
    SELECT e.dst
    FROM walk AS w
    JOIN edges AS e ON e.src = w.node
)
SELECT node FROM walk ORDER BY node;
```

| node |
| --- |
| A |
| B |

Anchor cho A. Lượt 1 đi từ A và sinh B, một dòng chưa có trong kết quả. Lượt 2 đi từ B và sinh A, nhưng A đã có nên bị bỏ. Working table rỗng và phép lặp dừng.

Giờ thêm cột `depth` để ghi mỗi dòng cách A bao nhiêu bước:

```sql
WITH RECURSIVE edges(src, dst) AS (
    VALUES ('A', 'B'), ('B', 'A')
), walk(node, depth) AS (
    SELECT 'A', 0
    UNION
    SELECT e.dst, w.depth + 1
    FROM walk AS w
    JOIN edges AS e ON e.src = w.node
    WHERE w.depth < 5
)
SELECT node, depth FROM walk ORDER BY depth;
```

| node | depth |
| --- | ---: |
| A | 0 |
| B | 1 |
| A | 2 |
| B | 3 |
| A | 4 |
| B | 5 |

Dòng `(A, 2)` khác `(A, 0)` ở cột `depth`, nên `UNION` không coi là trùng. Lượt nào cũng có một dòng mới, và truy vấn chỉ dừng nhờ `w.depth < 5`. Bỏ điều kiện đó thì phép lặp không kết thúc. `UNION` chỉ chặn được vòng khi dòng quay lại giống hệt ở mọi cột. Khi mỗi lần còn thêm depth hoặc path khác nhau thì các dòng không còn trùng hoàn toàn. Không được dùng UNION như một bảo đảm chống mọi chu trình.

### Chống chu trình bằng path

Ví dụ sau dùng bốn nhân viên tự chứa: Maya quản lý Leo, Leo quản lý Ava, Ava quản lý Kim. Dữ liệu lỗi lại ghi Ava là quản lý của Maya (`manager_id = 3`), tạo vòng Maya → Leo → Ava → Maya. Anchor đặt Maya vào tập đầu. Mỗi vòng tìm nhân viên có manager_id bằng mã ở vòng trước. Mỗi dòng mang theo `path`, mảng các mã đã đi qua trên nhánh. Ba phép trên mảng được dùng:

- `ARRAY[employee_id]` tạo mảng một phần tử. PostgreSQL in mảng trong ngoặc nhọn, ví dụ `{1}`.
- `parent.path || child.employee_id` nối mã con vào cuối mảng: `{1,2}` nối 3 thành `{1,2,3}`.
- `child.employee_id <> ALL(parent.path)` đúng khi mã con khác mọi phần tử của path, tức là nhánh này chưa đi qua nó. Cách viết tương đương là `NOT child.employee_id = ANY(parent.path)`, vì `x = ANY(path)` đúng khi `x` có trong mảng.

```sql
WITH RECURSIVE staff(employee_id, name, manager_id) AS (
    VALUES (1, 'Maya', 3), (2, 'Leo', 1),
           (3, 'Ava', 2), (4, 'Kim', 3)
), tree AS (
    SELECT employee_id, name, 0 AS depth,
           ARRAY[employee_id] AS path
    FROM staff
    WHERE employee_id = 1
    UNION ALL
    SELECT child.employee_id, child.name, parent.depth + 1,
           parent.path || child.employee_id
    FROM tree AS parent
    JOIN staff AS child ON child.manager_id = parent.employee_id
    WHERE child.employee_id <> ALL(parent.path)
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
| 4 | Kim | 3 | {1,2,3,4} |

Khi working table chứa Ava với path `{1,2,3}`, JOIN tìm được hai dòng có `manager_id = 3`: Kim (4) và Maya (1). Kim qua điều kiện và nhận path `{1,2,3,4}`. Maya bị loại vì 1 đã nằm trong path. Ở lượt sau Kim không có cấp dưới, working table rỗng và phép lặp dừng. Kết quả không có dòng nào cho biết dữ liệu có vòng: điều kiện path **bỏ qua** cạnh lỗi một cách im lặng.

![Bắt đầu từ Maya, tìm Leo rồi Ava; path ngăn quay lại một mã đã thăm.](/images/lessons/sql-recursion.svg)

Hình vẽ cùng cơ chế trên nhánh Maya, Leo, Ava. Hình ghi path dạng `[1, 2, 3]` và phép thử `1 ∈ [1, 2, 3]`. Trong SQL, đó là mảng `{1,2,3}` và biểu thức `1 = ANY(path)`, nên dòng quay lại Maya bị loại.

### Báo chu trình bằng CYCLE

PostgreSQL 16 có mệnh đề `CYCLE`, viết ngay sau ngoặc đóng của CTE đệ quy. `CYCLE employee_id SET is_cycle USING visited` yêu cầu PostgreSQL tự giữ danh sách `employee_id` đã thăm trong cột `visited` và thêm cột `is_cycle`. Recursive term không cần tự dựng path hay viết điều kiện `<> ALL`.

```sql
WITH RECURSIVE staff(employee_id, name, manager_id) AS (
    VALUES (1, 'Maya', 3), (2, 'Leo', 1),
           (3, 'Ava', 2), (4, 'Kim', 3)
), tree AS (
    SELECT employee_id, name, 0 AS depth
    FROM staff
    WHERE employee_id = 1
    UNION ALL
    SELECT child.employee_id, child.name, parent.depth + 1
    FROM tree AS parent
    JOIN staff AS child ON child.manager_id = parent.employee_id
) CYCLE employee_id SET is_cycle USING visited
SELECT employee_id, name, depth, is_cycle
FROM tree
ORDER BY depth, employee_id;
```

| employee_id | name | depth | is_cycle |
| ---: | --- | ---: | --- |
| 1 | Maya | 0 | f |
| 2 | Leo | 1 | f |
| 3 | Ava | 2 | f |
| 1 | Maya | 3 | t |
| 4 | Kim | 3 | f |

Khác với cách dùng path ở trên, dòng chạm vòng **vẫn được trả về**: Maya xuất hiện lần thứ hai ở depth 3 với `is_cycle = t`. PostgreSQL không đi tiếp từ dòng đó, nên truy vấn vẫn dừng. Đây là điểm dễ sai: nếu báo cáo chỉ cần cây hợp lệ, phải thêm `WHERE NOT is_cycle` ở `SELECT` cuối để còn bốn dòng như bản path. Nếu mục tiêu là audit, lọc `WHERE is_cycle` để thấy dòng tạo vòng.

### Giới hạn depth và LIMIT

Một giới hạn depth, như `w.depth < 5` ở ví dụ A↔B, cũng bảo vệ phạm vi nhưng cần được giải thích: nó có thể cắt dữ liệu hợp lệ quá sâu, và nó không cho biết dữ liệu có vòng hay không.

`LIMIT` ở `SELECT` ngoài đôi khi cũng làm một truy vấn lặp vô hạn dừng lại. Lý do là PostgreSQL chỉ tính thêm dòng của CTE khi truy vấn cha cần đọc tới. Khi `LIMIT` đã nhận đủ dòng, việc lặp ngừng. Cơ chế này mất tác dụng khi truy vấn ngoài sắp xếp kết quả của CTE hoặc JOIN nó với bảng khác, vì khi đó truy vấn ngoài thường phải đọc hết CTE trước. Đây là giới hạn ngữ nghĩa của truy vấn; đặt LIMIT ngoài không thay thế việc chống chu trình.

## Thứ tự sinh không phải thứ tự hiển thị được cam kết

Nếu cần hiển thị cây theo một thứ tự, hãy tạo khóa thứ tự và ORDER BY ở SELECT cuối. Không dựa vào thứ tự dòng tình cờ nhận được trong một lần chạy.

Giả sử cây sinh được các path {1}, {1,2}, {1,3} rồi {1,2,4}. Muốn in xong nhánh 2 trước nhánh 3, đặt `ORDER BY` path ở `SELECT` cuối. {1,2,4} sẽ lên trước {1,3}. Nếu cần gom theo từng cấp trước, dùng `ORDER BY` depth, `employee_id` để cả 2 và 3 hiện trước 4.

Lý do nằm ở cách PostgreSQL so hai mảng `int[]`: so từng phần tử từ trái sang phải theo giá trị số và quyết định ở phần tử khác nhau đầu tiên. Nếu một mảng là phần đầu của mảng kia, mảng ngắn hơn đứng trước. Vì vậy `{1}` đứng trước `{1,2}`, tức cha luôn trước con, còn `{1,2,4}` đứng trước `{1,3}` vì ở vị trí thứ hai 2 < 3. Đừng ép path sang text để sắp xếp: chuỗi được so từng ký tự, nên mã 10 sẽ đứng trước mã 9.

```sql
SELECT ARRAY[1,2,4] < ARRAY[1,3] AS branch_2_first,
       ARRAY[1] < ARRAY[1,2] AS parent_first,
       ARRAY[1,10] > ARRAY[1,9] AS numeric_compare,
       '{1,10}'::text < '{1,9}'::text AS text_compare;
```

| branch_2_first | parent_first | numeric_compare | text_compare |
| --- | --- | --- | --- |
| t | t | t | t |

`numeric_compare` đúng vì 10 > 9. `text_compare` cũng đúng, nhưng theo chiều ngược lại: trong chuỗi `'{1,10}'`, ký tự sau dấu phẩy là `1`, đứng trước `9`, nên `{1,10}` bị xếp trước `{1,9}`.

## Ghi nhớ

Đệ quy cần một chứng minh tiến triển: mỗi bước làm gì và vì sao cuối cùng hết dòng mới. LIMIT ngoài không nên được dùng thay cho thiết kế dừng đúng, nhất là khi còn sort, JOIN hoặc các thao tác buộc tiêu thụ nhiều dữ liệu.

## Đọc thêm

[PostgreSQL 16: Recursive queries](https://www.postgresql.org/docs/16/queries-with.html#QUERIES-WITH-RECURSIVE) · [CYCLE](https://www.postgresql.org/docs/16/queries-with.html#QUERIES-WITH-CYCLE) · [So sánh mảng](https://www.postgresql.org/docs/16/functions-array.html)

## Tự lần theo một truy vấn đệ quy

Chalkline Store cần lập lịch kiểm kê theo bước cố định. Trước khi chọn điều kiện ở tab Practice, hãy vẽ một bảng có ba cột: phút trong working table, phút sẽ sinh và lý do giữ hoặc bỏ phút mới. Bắt đầu từ dòng được tạo bởi anchor. Khi một lượt sinh không còn dòng nào, ghi lại toàn bộ các phút từng được giữ để kiểm tra điều kiện dừng.

Thử thêm một lần với anchor 1, bước cộng 4 và hạn 13. Dự đoán điểm dừng khi một lần sinh chạm đúng mốc, rồi đối chiếu với kết quả đã chạy trên PostgreSQL 16:

| Điều kiện trong recursive term | Kết quả |
| --- | --- |
| `n < 13` | 1, 5, 9, 13 |
| `n + 4 <= 13` | 1, 5, 9, 13 |
| `n <= 13` | 1, 5, 9, 13, 17 |

Điều kiện `WHERE` xét dòng hiện tại trong working table, không xét dòng sắp sinh. Với `n <= 13`, chính dòng 13 vẫn qua điều kiện nên sinh thêm 17. `n < 13` loại dòng 13 trước khi cộng, còn `n + 4 <= 13` tính trước giá trị sắp sinh là 17 và loại nó. Khi mốc 13 nằm đúng trên dãy, hai cách viết này cho cùng kết quả. Nội dung đệ quy được kiểm tra bằng câu hỏi ở tab Practice. Muốn chạy SQL thật, dùng một phiên PostgreSQL riêng.

Sau khi làm xong, thử [Nguyên liệu cho một lệnh sản xuất](/#/practice/interviews/cl-bom-explosion). Ở bài đó, mỗi dòng lặp còn mang số lượng của đường đi. Giữ một dòng mỗi nhánh trước khi cộng số lượng theo nguyên liệu.

<!-- dc:exercise id="sql-advanced-recursive-cte-ex1" -->
