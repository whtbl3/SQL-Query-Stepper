---
schema_version: 1
id: sql-advanced-indexes
title: Index theo workload và chi phí duy trì
description: Thiết kế index từ truy vấn cần phục vụ và cân nhắc cả đọc, ghi, bộ nhớ
  và dung lượng.
order: 1
estimated_minutes: 22
time_breakdown:
  reading: 20
  practice: 0
  quiz: 2
dataset_id: sales_orders_v1
tables_used: []
replaces_legacy_id: advanced-27
supersedes_pilot_ids: []
prerequisites:
- sql-advanced-savepoints-locking
status: published
---

# Index theo workload và chi phí duy trì

Trang lịch sử của một khách thường tra theo mã khách và một khoảng thời gian. Hãy đặt mình trước dãy khóa đã sắp và chỉ ra nơi bắt đầu, nơi dừng. Từ phạm vi tìm đó, ta sẽ xem thứ tự hai cột trong chỉ mục có tác dụng gì và khi nào chi phí duy trì đáng bỏ ra.

## CREATE INDEX

### Tìm một khoảng ngày trong dữ liệu của một khách

Chỉ mục dưới đây xếp khóa theo cặp `(customer_id, occurred_at)`. Hãy xếp ba bản ghi theo thứ tự đó trên giấy. Hai bản ghi của khách 10 đứng cùng nhau, rồi mới đến khách 20, dù ngày của khách 20 nằm giữa hai ngày của khách 10.

```sql
CREATE TEMP TABLE demo_events (
    event_id integer PRIMARY KEY,
    customer_id integer NOT NULL,
    occurred_at timestamp NOT NULL
);
INSERT INTO demo_events VALUES
    (1, 10, TIMESTAMP '2026-01-01'),
    (2, 10, TIMESTAMP '2026-02-01'),
    (3, 20, TIMESTAMP '2026-01-02');
CREATE INDEX demo_events_customer_time
ON demo_events (customer_id, occurred_at);
EXPLAIN SELECT event_id
FROM demo_events
WHERE customer_id = 10
  AND occurred_at >= TIMESTAMP '2026-01-01'
  AND occurred_at < TIMESTAMP '2026-02-01';
```

Điều kiện `customer_id = 10` chọn đoạn khóa của một khách. Trong đoạn đó, ngày 1 tháng 1 được đưa vào và ngày 1 tháng 2 nằm ở cận trên nên bị bỏ. Giá trị ngày 2 tháng 1 của khách 20 cũng bị bỏ vì ngay từ cột đầu nó đã ở đoạn khóa khác. Nếu bỏ điều kiện mã khách, các ngày tháng 1 có thể nằm ở nhiều đoạn theo mã khách trên chỉ mục này.

![Chỉ mục ghép xếp theo khách trước rồi theo thời điểm trong mỗi vùng khách. Chặn trên loại đúng ngày đầu tháng 2.](/images/lessons/sql-advanced-27-indexes.svg)

Dự đoán kết quả dữ liệu trước. Truy vấn chỉ lấy sự kiện 1. Sau đó mới đọc kết quả `EXPLAIN`, vốn mô tả cách PostgreSQL định tìm dòng đó. Với bảng thử ba dòng, quét cả bảng có thể rẻ hơn đi qua cây chỉ mục. Kết quả `Seq Scan` trong ví dụ nhỏ vẫn phù hợp với việc cặp khóa biểu diễn được khoảng cần tìm.

## Đầu khóa và phạm vi cần tìm

Một index nhiều cột không nên được hiểu như nhiều index đơn ghép tùy ý. Điều kiện trên cột đầu và khoảng ở các cột tiếp theo ảnh hưởng vùng index cần quét. Khi chỉ lọc occurred_at trên mọi khách, lợi thế khác với truy vấn đã xác định một customer_id. Hãy đọc kế hoạch trên dữ liệu đại diện thay vì áp dụng quy tắc tuyệt đối.

Hình dưới thêm một sự kiện ngày 20 tháng 1 của khách 10. Khi có hai sự kiện trong tháng 1, cả hai khóa vẫn nằm liên tiếp trong đoạn của khách đó.

Màu xanh chỉ vùng đáp ứng cả khách và ngày. Một index theo cùng các cột nhưng thứ tự khác phục vụ các vùng tìm kiếm khác. Không suy từ hình rằng planner chắc chắn chọn index: chi phí đọc bảng, lượng dữ liệu cần trả và thống kê vẫn quyết định phương án thực thi.

## Index cũng được ghi

INSERT và DELETE cần cập nhật cấu trúc liên quan; UPDATE có thể làm tăng công việc duy trì tùy cột thay đổi và cơ chế PostgreSQL. Index còn chiếm dung lượng, cache và có chi phí bảo trì. Tạo một index cho mỗi cột “để phòng” có thể làm hệ ghi chậm mà ít giúp truy vấn thật.

Một sự kiện mới (`event_id` 4, `customer_id` 10, ngày 2026-01-15) nằm giữa hai khóa (10, 01-01) và (10, 02-01) khi đọc theo thứ tự index. PostgreSQL phải ghi cả dòng sự kiện và mục khóa trỏ tới dòng đó. Nếu đổi ngày của dòng 4, vị trí logic trong index cũng đổi. Đó là công việc phát sinh ở đường ghi khi ta thêm index phục vụ tra cứu.

## Đánh giá index theo các câu đọc cùng dùng bảng

Lấy tình huống trong bài Index Intermediate. Màn hình hỗ trợ cần 28 đơn của khách 27 trong tháng 2. Đội tài chính cần 5.600 đơn tháng 2 của tất cả 200 khách. Index (`customer_id`, `ordered_at`) dành một vùng cho từng khách. Index (`ordered_at`, `customer_id`) dành một vùng cho toàn tháng. Quyết định thêm cái thứ hai phụ thuộc mức độ dùng báo cáo tháng, khối lượng dữ liệu cần truy xuất và số lần ghi mỗi ngày.

Để thử sự khác biệt, sau khi tạo bảng tạm `index_orders` trong [bài Index Intermediate](/#/lesson/sql-intermediate-index-sargable/learn), tạo thêm một index trên `ordered_at` rồi đọc kế hoạch của câu lọc chỉ theo tháng. Hãy tìm dù output vẫn 5.600, PostgreSQL đọc bao nhiêu trang và có dùng mốc ngày trong `Index Cond` không. Một bảng đã có thứ tự vật lý gần ngày đơn có thể cho kết quả đo khác bảng nhập lộn xộn, nên ghi lại cả điều kiện thử thay vì chỉ so thời gian.

```sql
CREATE INDEX idx_test_month ON index_orders (ordered_at);

EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT COUNT(*)
FROM index_orders
WHERE ordered_at >= TIMESTAMPTZ '2026-02-01 00:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-03-01 00:00:00+00';
```

Nút Aggregate trả **một dòng** tổng. Ở nút con, đếm 5.600 dòng đi vào phép đếm. Chỉ nhìn actual rows = 1 ở đầu cây sẽ đánh giá sai khối lượng phía dưới. Nếu index chỉ trùng cột với một báo cáo nhưng kế hoạch trước/sau đọc số trang tương tự, chưa có bằng chứng rằng chi phí duy trì thêm có lợi cho workload đó.

## Hệ ứng dụng và hệ phân tích

Tra cứu ít dòng với độ trễ thấp thường hưởng lợi từ index thích hợp. Báo cáo quét nhiều dữ liệu có thể hợp lý khi dùng quét tuần tự hoặc kiến trúc phân tích khác. Không đánh giá hệ thống chỉ bằng việc kế hoạch có chữ Index Scan hay không.

Tra một khách có mã 10 trong luồng xử lý đơn có thể chỉ cần vài dòng. Ngược lại, báo cáo đếm mọi sự kiện theo tháng cần đọc dữ liệu của tất cả khách. Index bắt đầu bằng `customer_id` giúp thu hẹp trường hợp đầu. Ở trường hợp sau, không có một vùng khách nhỏ để bỏ qua phần còn lại, nên PostgreSQL có thể chọn quét bảng.

## B-tree và vùng khóa ghép

### Dùng hai điều kiện để thu hẹp vùng đọc

Sắp ba khóa theo (`customer_id`, occurred_at) trên giấy. Hai dòng khách 10 nằm liền nhau, đi theo thứ tự ngày 01-01 rồi 02-01. Lệnh tìm tháng 1 cho khách 10 đặt điểm bắt đầu tại (10, đầu tháng 1) và dừng trước (10, đầu tháng 2). Khách 20 còn ở vùng khác. Nếu bỏ điều kiện `customer_id`, các ngày tháng 1 nằm rải theo nhiều vùng khách. Việc cơ sở dữ liệu có thể chọn cách quét khác không đổi nghĩa câu truy vấn.

Với ba dòng, planner có thể quét cả bảng vì đọc vài mục rất rẻ. Đừng kết luận index vô dụng chỉ từ Seq Scan trong ví dụ nhỏ. Trước khi đo trên bảng lớn, so số bản ghi và đọc Index Cond so với Filter. Index Cond mô tả vùng có thể tìm bằng khóa. Filter kiểm tra thêm từng dòng đã lấy ra. Nếu dùng hàm trên cột thời gian, có thể cần đổi thành điều kiện cận ngày hoặc cân nhắc chỉ mục trên biểu thức phù hợp.

## Đọc cột đã có trong index hay quay lại bảng?

Đội hỗ trợ chỉ đưa thời điểm và trạng thái lên thẻ lịch sử. Hai cột khóa đã xác định đoạn 28 đơn. Nếu đặt thêm trạng thái trong `INCLUDE`, index có đủ cột của câu đọc này. `status` là dữ liệu đi kèm và không trở thành cột dùng để thu hẹp đoạn B-tree. Thử trên bộ 20.000 dòng của Intermediate, trong cùng phiên PostgreSQL tách riêng. Chạy `VACUUM` ngoài transaction chủ động để có mốc so sánh sau khi nạp xong.

```sql
CREATE INDEX idx_customer_date_cover
    ON index_orders (customer_id, ordered_at) INCLUDE (status);

VACUUM (ANALYZE) index_orders;

EXPLAIN (ANALYZE, BUFFERS, TIMING OFF)
SELECT ordered_at, status
FROM index_orders
WHERE customer_id = 27
  AND ordered_at >= TIMESTAMPTZ '2026-02-01 00:00:00+00'
  AND ordered_at < TIMESTAMPTZ '2026-03-01 00:00:00+00';
```

| Cột trả về | Cách quét đo trên mẫu PostgreSQL 16 | Số dòng |
| --- | --- | ---: |
| ordered_at, status | Index Only Scan, Heap Fetches: 0 | 28 |
| order_id, ordered_at, status | Bitmap Heap Scan, Heap Blocks: exact=28 | 28 |

Lặp lại EXPLAIN sau khi thêm `order_id` vào SELECT. Trong lần đo trên, PostgreSQL phải về heap vì index này không chứa mã đơn. Số 28 không đổi vì điều kiện lọc không đổi. Khi một trang chưa được đánh dấu có mọi dòng nhìn thấy được, PostgreSQL vẫn có thể tra heap dù kế hoạch mang tên Index Only Scan. Hãy đọc `Heap Fetches`, so tải thật trước khi thêm cột, và cân chi phí index rộng hơn ở đường ghi.

## Ghi nhớ

Ghi lại workload, mức chọn lọc và bằng chứng trước/sau. Giữ index phục vụ những truy vấn có ích đủ lớn để bù chi phí duy trì của nó.

## Đọc thêm

[PostgreSQL 16: Indexes](https://www.postgresql.org/docs/16/indexes.html)
