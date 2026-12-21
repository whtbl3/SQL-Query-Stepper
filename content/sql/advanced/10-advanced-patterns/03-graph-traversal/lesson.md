---
schema_version: 1
id: sql-advanced-graph-traversal
title: "Duyệt đồ thị và tìm số bước ít nhất"
description: "Hệ thống tuyến xe biết từng cạnh có hướng giữa các điểm dừng"
order: 3
estimated_minutes: 29
time_breakdown:
  reading: 22
  practice: 5
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-hierarchies
status: published
---

# Duyệt đồ thị và tìm số bước ít nhất

## Một điểm đến có thể xuất hiện theo nhiều đường

Hệ thống tuyến xe biết từng cạnh có hướng giữa các điểm dừng. A nối B và D. B nối C. D cũng nối C. C quay về A. Từ A, đội vận hành cần một dòng mỗi điểm đi được, với số cạnh ít nhất. B và D cách một cạnh, C cách hai cạnh dù xuất hiện qua hai đường.

![Hai đường A–B–C và A–D–C đều tạo C. Cạnh ngược C–A bị chặn trên cả hai đường vì A đã có trong path.](/images/lessons/sql-advanced-graph-traversal.svg)

## WITH RECURSIVE và MIN

### Duyệt theo đường, tổng hợp theo điểm đến

Bắt đầu từ hàng (A, 0, [A]). Với từng đường, lấy đỉnh cuối làm đầu cạnh tiếp theo. Nếu C quay về A, xét path của đường đang đi trước khi thêm dòng. Thử `SELECT` toàn bộ paths trước khi lấy `MIN`. C phải xuất hiện hai lần. Đầu ra cần theo đỉnh, vậy `MIN`(hops) nằm ở query cuối.

```sql
WITH RECURSIVE edges(src, dst) AS (
  VALUES ('A', 'B'), ('A', 'D'), ('B', 'C'), ('D', 'C'), ('C', 'A')
), paths(last_stop, hops, visited) AS (
  SELECT 'A'::text, 0, ARRAY['A']::text[]
  UNION ALL
  SELECT e.dst, p.hops + 1, p.visited || e.dst
  FROM paths p JOIN edges e ON e.src = p.last_stop
  WHERE NOT (e.dst = ANY(p.visited))
)
SELECT last_stop, MIN(hops) AS distance
FROM paths GROUP BY last_stop ORDER BY last_stop;
```

Thay `UNION ALL` bằng UNION vẫn không bảo đảm dừng nếu bỏ phần kiểm tra path. Số bước và mảng đường đi đổi sau mỗi vòng, nên toàn bộ dòng vẫn khác. Đây là cách liệt kê đường đơn để học, số đường có thể tăng rất nhanh. Với đồ thị lớn, một thuật toán đường đi ngắn chuyên dụng tránh liệt kê mọi đường. Với quan hệ không hướng phải đưa cạnh vào cả hai chiều. Với bill of materials, hai đường tới cùng linh kiện có thể là hai nhu cầu thật, nên nhân số lượng dọc đường và cộng theo linh kiện thay vì lấy `MIN`.

## WITH RECURSIVE trên nhiều đỉnh gốc

### Gom thành phần liên thông hoặc xét độ sâu điều kiện học

Nếu A nối B, B nối C và D đứng riêng, cần hai thành phần {A,B,C} và {D}. Lấy toàn bộ tài khoản làm gốc, kể cả tài khoản không có cạnh. Đi cả hai chiều của liên kết. Sau khi có cặp (root, node) cho mọi đường đi, với mỗi node lấy MIN(root) làm nhãn. A, B và C cùng nhìn thấy ba gốc nên cùng nhãn A. D chỉ nhìn thấy D. Nếu khởi đầu từ danh sách cạnh, D mất khỏi kết quả.

Với điều kiện tiên quyết của khóa học, hướng cạnh đi từ môn tiền đề đến môn phụ thuộc. A không có tiền đề. B cần A. C cần cả A lẫn B. Nếu hỏi mức học sớm nhất để xếp lịch, C phải ở level 3 theo đường A→B→C, dù đường A→C chỉ dài một cạnh. Dùng MAX của độ sâu từ mọi môn gốc cộng một. Kiểm tra riêng vòng lặp hoặc khóa học không được gán mức. Một vòng có thể làm cả nhánh không lập được thứ tự và không nên mất im lặng khỏi báo cáo.

Giữ cặp (root, node) làm toàn bộ trạng thái trong bài thành phần liên thông. Lúc này UNION loại đúng các cặp đã xuất hiện, vì SELECT đệ quy không mang depth hay path làm cặp bị phân biệt. Hãy thử đọc reachable với root B trước khi gom. B sẽ thấy A, B và C, nhưng không thấy D.

```sql
WITH RECURSIVE nodes(node) AS (VALUES ('A'), ('B'), ('C'), ('D')),
raw(src, dst) AS (VALUES ('A', 'B'), ('B', 'C')),
edges AS (
  SELECT src, dst FROM raw
  UNION
  SELECT dst, src FROM raw
), reachable(root, node) AS (
  SELECT node, node FROM nodes
  UNION
  SELECT r.root, e.dst FROM reachable r JOIN edges e ON e.src = r.node
)
SELECT node, MIN(root) AS component
FROM reachable GROUP BY node ORDER BY node;
```

Với lịch điều kiện tiên quyết, có thể kiểm tra chu trình trước bằng cách tìm đường quay lại chính gốc từ mọi môn. Khi dữ liệu qua bước đó, truy vấn dưới tạo ba cấp từ các gốc không có cạnh đi vào. Hãy đọc schedule trước SELECT cuối để thấy C có hai độ sâu. Khi thêm C→A vào dữ liệu thử, không còn gốc nào trong ví dụ. Kiểm tra cả số môn được gán mức để tránh coi đầu ra rỗng là lịch hợp lệ.

```sql
WITH RECURSIVE courses(id) AS (VALUES ('A'), ('B'), ('C')),
prereqs(required, dependent) AS (VALUES ('A', 'B'), ('A', 'C'), ('B', 'C')),
schedule(id, level_no, path) AS (
  SELECT c.id, 1, ARRAY[c.id] FROM courses c
  WHERE NOT EXISTS (SELECT 1 FROM prereqs p WHERE p.dependent = c.id)
  UNION ALL
  SELECT p.dependent, s.level_no + 1, s.path || p.dependent
  FROM schedule s JOIN prereqs p ON p.required = s.id
  WHERE NOT (p.dependent = ANY(s.path))
)
SELECT id, MAX(level_no) AS level_no FROM schedule GROUP BY id ORDER BY id;
```

Để kiểm tra đồ thị trước, tạo các cặp có thể đi từ src tới dst như ở phần liên thông, nhưng chỉ dùng chiều từ môn tiền đề tới môn phụ thuộc. Khi cặp reachable có src = dst sau ít nhất một cạnh, khóa học đó nằm trên chu trình. Không lấy cặp tự thân ở bước khởi đầu cho lần kiểm tra này.

## Tự lần các tuyến đi từ một kho

Trong Practice, viết các cạnh theo chiều đi, sau đó dựng một bảng có điểm cuối, độ dài và đường đã qua. Mỗi dòng là một đường đang mở. Giữ cả hai dòng khi có hai cách đến cùng điểm, nhưng chặn một lần sinh nếu nó đi vào điểm đã xuất hiện trên đường đó. Cuối cùng đổi cấp dữ liệu: gom theo điểm đến, lấy số bước ít nhất.

Để kiểm tra độc lập, thêm điểm X cùng cạnh C→X vào sơ đồ đã học và đổi gốc sang X. Dự đoán số dòng khi X chỉ có đường đi vào. Tiếp theo, thử [Thư mục nằm trong vòng cha–con](/#/practice/interviews/cl-folder-cycles). Câu hỏi ở đó là điểm nào **nằm trên** vòng, đòi hỏi đường đi quay về chính điểm xuất phát. Practice trong lesson dùng truy vết vì Sandbox của course giới hạn truy vấn đệ quy.

<!-- dc:exercise id="sql-advanced-graph-traversal-ex1" -->
