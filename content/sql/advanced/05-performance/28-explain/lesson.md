---
schema_version: 1
id: sql-advanced-explain
title: 'EXPLAIN: từ kế hoạch đến bằng chứng'
description: Đọc nguồn dữ liệu, số dòng, loops và chi phí thực tế mà không cộng lặp
  thời gian giữa các nút.
order: 2
estimated_minutes: 22
time_breakdown:
  reading: 20
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-28
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-indexes
status: published
---

# EXPLAIN: từ kế hoạch đến bằng chứng

Một câu đếm theo trạng thái có thể đọc nhiều dòng hơn số dòng nó trả về. Dùng một tập ba dòng để tự dự đoán số nhóm, sau đó đọc cây `EXPLAIN` từ nguồn lên phép tổng hợp. Khi chạy `ANALYZE`, hãy tìm số dòng thực tế để đối chiếu dự đoán.

## EXPLAIN ANALYZE

### Đọc kế hoạch của phép đếm trên ba dòng

Đếm tay ba đầu vào trước. Hai dòng là `placed`, một dòng là `paid`, nên kết quả nghiệp vụ có hai nhóm. `EXPLAIN (ANALYZE, BUFFERS)` sẽ chạy phép tính để đo quá trình chuyển từ ba đầu vào sang hai đầu ra.

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT status, COUNT(*)
FROM (VALUES ('placed'), ('placed'), ('paid')) AS events(status)
GROUP BY status;
```

Trong một lần chạy PostgreSQL 16, phần cây đọc từ dưới lên có dạng sau. Các dòng chi phí, thời gian và buffer đã được lược khi trích để nhìn rõ số dòng.

```text
HashAggregate (actual rows=2 loops=1)
  Group Key: "*VALUES*".column1
  -> Values Scan on "*VALUES*" (actual rows=3 loops=1)
```

| status | count |
| --- | ---: |
| paid | 1 |
| placed | 2 |

Kế hoạch giải thích **vì sao có hai hàng**, còn câu SELECT cho biết **hai hàng là gì**. Nếu một bản sửa vẫn trả hai hàng nhưng số đếm đổi, cây có thể trông giống nhau. Hãy xác nhận cả nội dung trước khi đo thời gian.

Tìm nút đọc tập `VALUES` ở dưới. Nút đó thường cho thấy ba dòng thực tế. Nút tổng hợp ở trên nhận những dòng ấy, gom hai dòng `placed` thành một nhóm, rồi đưa hai nhóm lên đầu ra. Nếu muốn kiểm tra chính nội dung `placed = 2` và `paid = 1`, chạy câu `SELECT` bên trong riêng. `EXPLAIN` trình bày cây thực thi và số đo của cây.

![Ba dòng rời nút nguồn. Phép gom tạo hai nhóm theo trạng thái.](/images/lessons/sql-advanced-28-explain.svg)

Tên nút tổng hợp cụ thể có thể đổi tùy kế hoạch. Khi gặp một kế hoạch khác, bắt đầu bằng số dòng ở nút nguồn và hỏi thao tác tiếp theo làm tăng, giảm hay giữ nguyên số dòng. Cách đọc đó vẫn dùng được khi tập thử được thay bằng bảng thật và nhiều cấp xử lý hơn.

## Đọc cây từ nguồn lên trên

Nút dưới tạo dòng, nút cha nhận dòng để lọc, JOIN, sort hoặc aggregate. Nếu JOIN tạo quá nhiều dòng, tổng ở trên có thể vừa chậm vừa sai grain. Kiểm tra tính đúng trước khi tối ưu một phép nhân dòng không cần thiết.

Cost là đơn vị tương đối để planner so phương án, không phải mili giây. Estimated rows là dự đoán. Actual rows cùng loops cho biết công việc đã quan sát; với nút lặp, số dòng thường được báo trung bình mỗi lần, nên phải xét cả loops.

## Thời gian không phải các khoản cộng độc lập

Thời gian nút cha có thể bao gồm công việc con. Cộng mọi actual time trong cây sẽ đếm lặp. Hãy tìm nhánh tốn công, số vòng lặp lớn hoặc sort/hash phải dùng đĩa, rồi xem buffers và ngữ cảnh thay vì chỉ khoanh con số lớn nhất.

Trong một kế hoạch giả định, nút đọc nguồn kết thúc ở khoảng 4 ms và nút tổng hợp phía trên kết thúc ở 6 ms, cả hai chỉ chạy một vòng. Nếu cộng thành 10 ms thì đã tính lại thời gian đọc mà nút tổng hợp phải chờ. Đọc cây để tìm nhánh làm nhiều việc, rồi dùng số dòng, loops và buffers để kiểm tra nguyên nhân.

## ANALYZE có tác động thật

Với UPDATE hoặc DELETE, EXPLAIN ANALYZE sẽ thực thi thay đổi. Trong bài này chỉ dùng truy vấn đọc tự đủ dữ liệu. Khi phân tích câu lệnh ghi trong môi trường riêng, phải quản lý transaction và side effect phù hợp; không giả định đây là chế độ mô phỏng.

Trong bảng tạm có đơn 101 ở trạng thái draft. `EXPLAIN` `UPDATE` ... SET status = 'paid' `WHERE` `order_id` = 101 chỉ lập kế hoạch, nên câu đọc kế tiếp vẫn thấy draft. Thêm `ANALYZE` trong phiên thử khiến lệnh ghi chạy thật. Câu đọc trong giao dịch thấy paid. Nếu đặt phép thử giữa `BEGIN` và `ROLLBACK`, đọc lại sau đó sẽ thấy draft.

## Actual Rows và Loops

### Tách kích thước kết quả với lượng việc lặp lại

Trong câu đếm mẫu, trước hết đọc nút nguồn. Actual rows 3 nghĩa là ba dòng đã được đưa vào bước tiếp theo mỗi vòng của nút nguồn, và ví dụ chỉ có một vòng. Nút cha cho Actual rows 2 vì trả một dòng mỗi status. Khi gặp truy vấn lớn, hãy dùng mạch câu hỏi tương tự. Nút này nhận dòng từ đâu? Nó lọc, ghép hay gộp? Số dòng đột nhiên tăng hoặc giảm ở đâu?

Giả sử đổi sang một nested loop. Một nút bên trong báo `actual rows=2 loops=100`. Trong bản in kế hoạch, con số rows trên nút lặp là trung bình mỗi vòng, nên nó đã tạo xấp xỉ 200 dòng qua tất cả lần chạy. Người chỉ đọc rows=2 có thể bỏ qua nguyên nhân chậm. Viết hai con số cạnh nhau và đọc ước lượng theo cùng phạm vi trước khi so sánh. Không cộng thời gian nút cha với thời gian nút con vì số đo cha có thể bao gồm công việc con.

## Ghi nhớ

Đề xuất phải gắn với một dấu hiệu đo được: giảm dòng trung gian, giảm số vòng lặp, cải thiện ước lượng hoặc giảm trang đọc. Đo lại trong điều kiện có thể so sánh và giữ kết quả đúng làm yêu cầu đầu tiên.

## Đọc thêm

[PostgreSQL 16: Using EXPLAIN](https://www.postgresql.org/docs/16/using-explain.html)
