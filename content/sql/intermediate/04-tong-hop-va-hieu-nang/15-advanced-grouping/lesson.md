---
schema_version: 1
id: sql-intermediate-advanced-grouping
title: ROLLUP, CUBE và GROUPING SETS
description: 'Bài 15: Tổng phụ, tổng toàn bộ và nhiều chiều nhóm.'
order: 1
estimated_minutes: 45
time_breakdown:
  reading: 30
  practice: 11
  quiz: 4
dataset_id: sales_orders_v1
tables_used:
- orders
columns_used:
  orders:
  - order_id
  - status
replaces_legacy_id: null
supersedes_pilot_ids: []
prerequisites:
- sql-intermediate-distribution-window
status: published
---

# Bài 15. ROLLUP, CUBE và GROUPING SETS

Báo cáo cần thấy số tiền theo từng kênh và trạng thái, cùng những dòng tổng để đối chiếu. Hãy đọc từng dòng dữ liệu mẫu và tự chọn các cấp tổng cần xuất hiện. Từ đó ta sẽ quyết định dùng `ROLLUP` để lấy các tổng theo cấp hay liệt kê trực tiếp các cấp bằng `GROUPING SETS`.

**Lưu ý:** trình soạn SQL của Chalkline chưa chạy `GROUPING SETS`, `ROLLUP`, `CUBE` hay `GROUPING`. Các ví dụ dưới đây dùng để học cách đọc và hiểu câu SQL; phần Luyện tập không yêu cầu chạy những hàm trình soạn chưa hỗ trợ.

## Tập dữ liệu giao dịch minh họa

| channel | status | amount |
|---|---|---:|
| Online | completed | 100 |
| Online | placed | 50 |
| Store | completed | 80 |
| Store | completed | 20 |
| Store | cancelled | 30 |

Tập được mô tả bằng VALUES, không sửa database. Tổng giá trị các dòng là 280. Các trạng thái được dùng để minh họa phân nhóm, không đại diện doanh thu đã ghi nhận chính thức.

## GROUP BY và ROLLUP

Hãy tính thử cho kênh `Store`. Hai giao dịch `completed` có 80 và 20, nên dòng chi tiết của trạng thái ấy là 100. Thêm giao dịch `cancelled` 30 mới có tổng kênh 130. Báo cáo muốn thấy cả hai cấp, vì vậy tạo cả nhóm theo cặp và nhóm theo kênh.

```sql
WITH sales(channel, status, amount) AS (
  VALUES ('Online','completed',100),('Online','placed',50),
         ('Store','completed',80),('Store','completed',20),
         ('Store','cancelled',30)
)
SELECT channel, status, SUM(amount) AS total_amount
FROM sales
GROUP BY ROLLUP(channel, status)
ORDER BY GROUPING(channel), channel, GROUPING(status), status;
```

| channel | status | total_amount |
|---|---|---:|
| Online | completed | 100 |
| Online | placed | 50 |
| Online | NULL | 150 |
| Store | cancelled | 30 |
| Store | completed | 100 |
| Store | NULL | 130 |
| NULL | NULL | 280 |

`ROLLUP(channel, status)` tạo các nhóm `(channel, status)`, rồi `(channel)`, rồi nhóm chung `()`. Vì vậy dòng Store 130 có ô trạng thái `NULL` do ở cấp tổng kênh trạng thái không tham gia gom nhóm. Cộng Store 130 và Online 150 được 280. Nếu cộng cả các dòng chi tiết bên dưới hai tổng kênh, ta sẽ đếm lại giao dịch đã có trong các tổng.

Dòng `ORDER BY` dùng `GROUPING(col)`, hàm được giải thích kỹ ở mục sau. Tạm hiểu: nó bằng 1 ở dòng mà cột ấy đã bị bỏ khỏi nhóm, tức dòng tổng, và bằng 0 ở dòng có cột ấy tham gia nhóm. Phải sắp thứ tự vì PostgreSQL không cam kết vị trí của dòng tổng. Chạy thử câu trên mà bỏ `ORDER BY`, PostgreSQL 16 trả dòng 280 lên đầu và để hai tổng kênh 130, 150 ở cuối. Sắp theo `GROUPING(channel)` đẩy dòng tổng chung xuống cuối bảng. Trong mỗi kênh, sắp theo `GROUPING(status)` đặt dòng tổng kênh dưới các dòng chi tiết của kênh đó.

Ô `NULL` có thể còn mang một nghĩa khác nếu ngay trong dữ liệu nguồn thiếu trạng thái. Để biết đang nhìn tổng hay một nhóm dữ liệu thiếu giá trị, hãy đọc cờ của cột được gom.

## GROUPING()

### Phân biệt nhóm thiếu trạng thái với tổng của cả kênh

Thử bỏ trạng thái của dòng Online giá 50 trong bộ dữ liệu vừa dùng. Giờ kết quả có **hai** dòng Online với `status = NULL`. Một dòng là nhóm của giao dịch giá 50 có trạng thái bị thiếu. Dòng còn lại là tổng 150 của kênh Online, cộng cả giá 100 và 50.

Đưa `GROUPING(status)` vào danh sách `SELECT` để biết cột trạng thái có tham gia gom nhóm ở dòng đó không. Nó cho 0 nếu cột có tham gia, kể cả khi dữ liệu gốc là `NULL`. Nó cho 1 nếu cấp tổng hiện tại đã bỏ cột trạng thái. Câu dưới giữ nguyên `ROLLUP` ở trên, chỉ đổi `'placed'` thành `NULL` và thêm cột cờ `status_flag`.

```sql
WITH sales(channel, status, amount) AS (
  VALUES ('Online','completed',100),('Online',NULL,50),
         ('Store','completed',80),('Store','completed',20),
         ('Store','cancelled',30)
)
SELECT channel, status, SUM(amount) AS total_amount,
       GROUPING(status) AS status_flag
FROM sales
GROUP BY ROLLUP(channel, status)
ORDER BY GROUPING(channel), channel, GROUPING(status), status;
```

| channel | status | total_amount | status_flag |
|---|---|---:|---:|
| Online | completed | 100 | 0 |
| Online | NULL | 50 | 0 |
| Online | NULL | 150 | 1 |
| Store | cancelled | 30 | 0 |
| Store | completed | 100 | 0 |
| Store | NULL | 130 | 1 |
| NULL | NULL | 280 | 1 |

Hai dòng Online có `status` là `NULL` đứng cạnh nhau, nhưng cờ khác nhau. Dòng 50 có cờ 0: trạng thái có tham gia nhóm, chỉ là giá trị trong dữ liệu bị thiếu. Dòng 150 có cờ 1: ở cấp tổng kênh, trạng thái đã bị bỏ khỏi nhóm. Dòng 280 cũng có cờ 1 vì cấp tổng chung bỏ cả hai cột.

Khi truyền nhiều cột, `GROUPING` ghép các cờ thành một số nhị phân. Mỗi cột là một bit, đối số đầu tiên là bit cao nhất, và mã là tổng trọng số của những cột bị bỏ. Với `GROUPING(channel, status)`, bit của `channel` có trọng số 2, bit của `status` có trọng số 1. Bỏ `status` cho mã 1, bỏ `channel` cho mã 2, bỏ cả hai cho 2 + 1 = 3, còn dòng chi tiết giữ cả hai cột nên có mã 0. Với ba cột `GROUPING(a, b, c)`, trọng số lần lượt là 4, 2 và 1; một cấp bỏ `a` và `c` cho 4 + 1 = 5. CUBE bên dưới sẽ tạo được cả bốn trường hợp của hai cột.

## CUBE

### Xem số tiền theo trạng thái trên mọi kênh

Sếp muốn biết còn có bao nhiêu tiền đang ở trạng thái `completed` nếu gộp Online và Store. Trong ví dụ gốc, lấy 100 ở Online và hai dòng 80, 20 ở Store. Kết quả là 200. `ROLLUP(channel, status)` chưa tạo tổng này vì nó lần lượt bỏ cột cuối rồi bỏ cả hai. `CUBE(channel, status)` xét thêm trường hợp bỏ `channel` và giữ `status`.

Trong câu SELECT dưới, mỗi loại dòng có một giá trị `level_code`. Tìm dòng `NULL, completed, 200, 2`. Cột kênh rỗng vì cấp 2 gom theo trạng thái trên mọi kênh. Tổng Online 150 có trạng thái rỗng và mã 1 vì trường hợp ấy gom theo kênh.

```sql
WITH sales(channel, status, amount) AS (
  VALUES ('Online','completed',100),('Online','placed',50),
         ('Store','completed',80),('Store','completed',20),
         ('Store','cancelled',30)
)
SELECT channel, status, SUM(amount) AS total_amount,
       GROUPING(channel, status) AS level_code
FROM sales
GROUP BY CUBE(channel, status)
ORDER BY level_code, channel, status;
```

| channel | status | total_amount | level_code |
| --- | --- | ---: | ---: |
| Online | completed | 100 | 0 |
| Online | placed | 50 | 0 |
| Store | cancelled | 30 | 0 |
| Store | completed | 100 | 0 |
| Online | NULL | 150 | 1 |
| Store | NULL | 130 | 1 |
| NULL | cancelled | 30 | 2 |
| NULL | completed | 200 | 2 |
| NULL | placed | 50 | 2 |
| NULL | NULL | 280 | 3 |

## GROUPING SETS

### Ghi trực tiếp những cấp cần xuất hiện

Nếu báo cáo chỉ cần tổng theo kênh, tổng theo trạng thái và tổng chung, lấy ba cấp ấy từ bảng trên. Viết `GROUPING SETS ((channel), (status), ())`. Cặp ngoặc rỗng `()` quy định gom cả nguồn vào một nhóm tổng chung. Bốn dòng đầu của bảng CUBE có mã 0 sẽ vắng mặt, còn sáu dòng có mã 1, 2 hoặc 3 vẫn xuất hiện với số tiền như cũ. Nếu bỏ luôn `()`, dòng 280 cũng biến mất.

```sql
WITH sales(channel, status, amount) AS (
  VALUES ('Online','completed',100),('Online','placed',50),
         ('Store','completed',80),('Store','completed',20),
         ('Store','cancelled',30)
)
SELECT channel, status, SUM(amount) AS total_amount,
       GROUPING(channel, status) AS level_code
FROM sales
GROUP BY GROUPING SETS ((channel), (status), ())
ORDER BY level_code, channel, status;
```

| channel | status | total_amount | level_code |
| --- | --- | ---: | ---: |
| Online | NULL | 150 | 1 |
| Store | NULL | 130 | 1 |
| NULL | cancelled | 30 | 2 |
| NULL | completed | 200 | 2 |
| NULL | placed | 50 | 2 |
| NULL | NULL | 280 | 3 |

So với bảng CUBE, đây đúng là sáu dòng cuối. Tập `(channel)` cho hai dòng mã 1, tập `(status)` cho ba dòng mã 2 và tập `()` cho dòng mã 3.

Một cách kiểm tra là cộng **chỉ các dòng có mã 1**. 150 + 130 phải khớp với tổng 280. Cộng riêng các dòng mã 2 cũng cho 280. Cộng cả hai cấp với nhau sẽ đếm hai lần cùng số tiền.

## ROLLUP một chiều trên dataset thật

```sql
SELECT CASE WHEN GROUPING(status)=1 THEN 'All statuses'
            ELSE status END AS status_label,
       COUNT(*) AS order_count
FROM orders
GROUP BY ROLLUP(status)
ORDER BY GROUPING(status), status;
```

Kết quả gồm cancelled 26, completed 36, draft 1, placed 30, shipped 27 và dòng tổng tất cả trạng thái = 120.

## Chọn công cụ phù hợp

GROUP BY thường cho một cấp nhóm; ROLLUP cho các cấp phân cấp; CUBE cho mọi tổ hợp; GROUPING SETS cho các cấp chỉ định. Không cần dùng cấu trúc phức tạp nếu báo cáo chỉ cần đếm theo status.

Nếu yêu cầu tổng theo cửa hàng và tổng toàn hệ thống, ROLLUP(`store_id`) cho đúng hai cấp đó. Nếu muốn tổng riêng theo cửa hàng và riêng theo tháng, dùng `GROUPING SETS` ((`store_id`), (month)). Báo cáo thứ hai không cần dòng chi tiết cho từng cửa hàng trong từng tháng. Viết ra từng nhóm mong muốn trước khi chọn cú pháp.

## Thiết kế các cấp báo cáo trước khi chọn ROLLUP hay CUBE

Người quản lý muốn ba cấp: doanh số từng khu vực–kênh, tổng mỗi khu vực và tổng toàn cửa hàng. ROLLUP(region, channel) tạo đúng ba cấp đó: (region, channel), (region), (). Đổi thứ tự thành ROLLUP(channel, region) lại tạo tổng mỗi kênh, một báo cáo khác.

CUBE(region, channel) còn thêm cấp (channel). Nó hữu ích nếu cần nhìn cả hai chiều độc lập, nhưng sẽ tạo những dòng thừa nếu yêu cầu chỉ cần tổng theo khu vực. GROUPING SETS cho phép ghi đúng danh sách cấp cần lấy.

### Một chữ NULL, hai nguồn gốc

Giả sử có giao dịch chưa ghi khu vực, tức region thực sự là NULL. Sau ROLLUP, còn có dòng tổng toàn bộ cũng mang region NULL. Viết `COALESCE(region, 'All regions')` sẽ gắn cùng nhãn cho cả hai loại, khiến báo cáo sai nghĩa.

Hãy kiểm tra `GROUPING(region)`: 1 nghĩa là region không tham gia cấp nhóm hiện tại; 0 nghĩa là cột có tham gia, dù giá trị dữ liệu của nhóm có thể là NULL. Có thể viết nhãn theo thứ tự: nếu GROUPING bằng 1 thì All regions; nếu region IS NULL thì Unknown region; còn lại hiển thị region.

### Không cộng lại tất cả dòng của báo cáo nhiều cấp

Một giao dịch đã đóng góp vào dòng chi tiết, tổng khu vực và tổng toàn bộ. SUM toàn cột kết quả một lần nữa sẽ đếm lặp. Hãy giữ các cờ GROUPING hoặc cột chỉ cấp để công cụ phía sau biết đâu là dữ liệu chi tiết, đâu là subtotal. Dòng tổng được tạo ra để đọc ở cấp của nó, không phải một giao dịch mới.

## Kết luận

ROLLUP, CUBE và GROUPING SETS mở rộng GROUP BY để tạo nhiều cấp tổng hợp. GROUPING() giúp nhận diện những dòng tổng phụ/tổng toàn bộ. Nội dung này là lý thuyết PostgreSQL chuẩn, chờ hỗ trợ runner trước khi trở thành SQL Coding bắt buộc.
