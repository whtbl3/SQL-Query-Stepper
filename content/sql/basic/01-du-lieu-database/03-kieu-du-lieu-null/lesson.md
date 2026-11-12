---
schema_version: 1
id: sql-basic-kieu-du-lieu-null
title: Kiểu dữ liệu và NULL
description: 'Bài 03: Kiểu dữ liệu và NULL; ví dụ trên Chalkline Store, PostgreSQL 16.'
order: 3
estimated_minutes: 25
time_breakdown:
  reading: 20
  practice: 0
  quiz: 5
dataset_id: sales_orders_v1
tables_used:
- customers
- products
- orders
columns_used:
  customers:
  - customer_id
  - name
  - email
  - joined_on
  products:
  - product_id
  - unit_price
  orders:
  - order_id
  - customer_id
  - ordered_at
replaces_legacy_id: basic-03
supersedes_pilot_ids: []
prerequisites: []
status: published
---

# Kiểu dữ liệu và NULL

Trong một cửa hàng, tên khách hàng, giá sản phẩm và ngày đặt hàng đều là thông tin quan trọng. Nhưng chúng không giống nhau: tên là văn bản, giá là số, còn ngày đặt hàng là thông tin thời gian. Database cần phân biệt những loại thông tin này để lưu trữ và xử lý chính xác.

Hãy nhìn vào bảng `customers` của Chalkline Store:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Ở đây, `customer_id` là mã khách hàng, `name` là tên và `email` là địa chỉ email. Tuy cùng nằm trong một bảng, mỗi cột có cách sử dụng khác nhau. Đây chính là lý do chúng ta cần **kiểu dữ liệu (data type)**.

## 1. Kiểu dữ liệu cho PostgreSQL biết phải xử lý giá trị như thế nào

Khi tạo một cột, người thiết kế database phải chọn kiểu dữ liệu phù hợp. PostgreSQL sẽ dựa vào kiểu đó để biết cột có thể chứa giá trị gì và có thể thực hiện những thao tác nào.

Ví dụ, hai số `10` và `20` có thể cộng thành `30`. Nhưng với hai chuỗi văn bản `'10'` và `'20'`, thao tác nối chuỗi sẽ tạo ra `'1020'`. Hình thức trông tương tự, nhưng cách xử lý khác nhau hoàn toàn.

Một điểm cần nhớ: mã khách hàng có thể được lưu bằng số nguyên, nhưng nó không phải một con số để cộng trừ. Mã `1` và mã `2` chỉ dùng để phân biệt hai khách hàng. **Kiểu dữ liệu cho biết cách lưu giá trị; ý nghĩa của giá trị phụ thuộc vào cột đó dùng để làm gì.**

## 2. Số nguyên và số thập phân

**Số nguyên** là các số không có phần thập phân. Trong PostgreSQL, `SMALLINT`, `INTEGER` và `BIGINT` đều lưu số nguyên, nhưng có phạm vi giá trị khác nhau. Chúng phù hợp với số lượng sản phẩm, một số loại mã định danh và các thông tin dạng số đếm.

**Số thập phân** cần thiết khi giá trị có phần lẻ. Trong Chalkline Store, giá niêm yết của sản phẩm nằm ở cột `products.unit_price`:

| product_id | unit_price |
| ---: | ---: |
| 1 | 75.00 |
| 2 | 30.00 |
| 3 | 40.00 |
| 4 | 50.00 |
| 5 | 10.00 |

Cột `unit_price` sử dụng kiểu `NUMERIC(12,2)`. Số `12` là tổng số chữ số tối đa, còn `2` là số chữ số được phép ở phần thập phân. Đây là kiểu phù hợp với giá tiền vì PostgreSQL có thể tính toán thập phân chính xác.

PostgreSQL còn có `REAL` và `DOUBLE PRECISION` cho số dấu phẩy động. Các kiểu này lưu giá trị xấp xỉ nên không nên mặc định dùng thay `NUMERIC` trong những phép tính tiền cần độ chính xác cao.

## 3. Văn bản: TEXT và VARCHAR

Tên người, email hoặc tên sản phẩm là dữ liệu văn bản. PostgreSQL thường sử dụng `TEXT` và `VARCHAR(n)` để lưu chúng.

`TEXT` cho phép chuỗi có độ dài thay đổi. `VARCHAR(n)` cũng lưu chuỗi nhưng giới hạn tối đa `n` ký tự. Việc chọn kiểu nào phụ thuộc vào quy tắc của cột, chứ không phải cứ có giới hạn độ dài là tốt hơn.

Ví dụ, `customer4@example.test` chứa cả chữ và số nhưng vẫn là văn bản: chúng ta không thực hiện phép cộng số học với một địa chỉ email.

## 4. Ngày, giờ và giá trị đúng/sai

Chalkline Store cần lưu ngày khách hàng tham gia và thời điểm một đơn hàng được đặt. Hai thông tin này khác nhau về mức độ chi tiết.

| Kiểu | Ví dụ | Dùng khi nào? |
| --- | --- | --- |
| `DATE` | `2026-11-11` | Chỉ cần ngày, không cần giờ |
| `TIMESTAMP` | `2026-11-11 09:30:00` | Cần ngày và giờ, không xét múi giờ |
| `TIMESTAMPTZ` | `2026-11-11 09:30:00+07` | Cần ghi nhận một thời điểm có xét múi giờ |
| `BOOLEAN` | `TRUE` | Thông tin có ý nghĩa đúng hoặc sai |

Trong database của chúng ta, `customers.joined_on` là `DATE`, còn `orders.ordered_at` là `TIMESTAMPTZ`. Nhờ vậy, ngày tham gia và thời điểm đặt hàng được lưu theo đúng mục đích.

`BOOLEAN` thường dùng cho những trạng thái chỉ có hai khả năng như đang hoạt động hoặc không hoạt động. Nếu một đơn hàng có nhiều trạng thái như đang xử lý, đã giao và đã hủy, một giá trị đúng/sai duy nhất sẽ không đủ để mô tả.

## 5. NULL là gì?

Quay lại bảng khách hàng:

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | **NULL** |
| 2 | Alex Rivers | **NULL** |
| 4 | Customer 4 | customer4@example.test |

Hai khách hàng đầu tiên chưa có email được ghi nhận ở cột `email`. PostgreSQL dùng **NULL** để biểu diễn trường hợp không có một giá trị xác định tại vị trí đó.

NULL dễ bị nhầm với những giá trị khác:

| Giá trị | Ý nghĩa |
| --- | --- |
| `0` | Có một giá trị số và số đó bằng không |
| `''` | Có chuỗi văn bản, nhưng chuỗi rỗng |
| `FALSE` | Giá trị logic sai |
| `NULL` | Không có giá trị xác định |

Ví dụ, một sản phẩm có giá `0` có thể là sản phẩm miễn phí. Nếu giá là NULL, chúng ta chưa có một giá trị giá để sử dụng. Hai trường hợp không giống nhau.

Không phải cột nào cũng cho phép NULL. Ràng buộc `NOT NULL` yêu cầu cột phải có giá trị. Khóa chính cũng không thể NULL vì mỗi bản ghi cần có mã để được nhận diện. Trong Chalkline Store, `orders.customer_id` có thể là NULL khi đơn hàng không gắn với tài khoản khách hàng đăng ký.

## 6. Tại sao NULL không được so sánh bằng dấu bằng?

Hãy tưởng tượng bạn chưa biết email của hai khách hàng. Bạn có thể kết luận họ có cùng email không? Không, vì bạn chưa có dữ liệu để so sánh.

SQL cũng xử lý như vậy. Phép so sánh `NULL = NULL` không trả về `TRUE` mà cho kết quả **không xác định (UNKNOWN)**. Do đó, khi cần kiểm tra một cột có NULL, chúng ta sử dụng `IS NULL`. Muốn kiểm tra cột có giá trị, dùng `IS NOT NULL`.

Bạn chưa cần viết câu lệnh dùng hai biểu thức này ngay bây giờ. Chúng ta sẽ thực hành khi học `WHERE` ở Bài 05.

## 7. Kiểu dữ liệu và quy tắc hợp lệ là hai chuyện khác nhau

Kiểu `NUMERIC` giúp lưu giá dưới dạng số, nhưng không tự cấm số âm. Nếu cửa hàng không cho phép giá âm, database cần thêm một ràng buộc như `CHECK`. Chalkline Store có quy tắc không cho phép `products.unit_price` âm.

Tương tự, một cột văn bản có thể chứa chuỗi không phải email hợp lệ nếu thiếu quy tắc kiểm tra phù hợp. Khi đọc cấu trúc bảng, hãy phân biệt **kiểu dữ liệu**, **có được phép thiếu giá trị không** và **giá trị phải tuân theo quy tắc nào**.

## Kết luận

Các cột trong database có kiểu dữ liệu vì mỗi loại thông tin cần cách xử lý riêng. Số nguyên, số thập phân, văn bản, ngày giờ và giá trị đúng/sai phục vụ những mục đích khác nhau. NULL giúp biểu diễn thông tin chưa có giá trị xác định và không được xem là số không hoặc chuỗi rỗng.

Bài tiếp theo sẽ đưa chúng ta từ việc đọc cấu trúc bảng sang **tự truy xuất dữ liệu bằng SELECT và FROM**.

## Nguồn tham khảo
- Alan Beaulieu, *Learning SQL*, 3rd ed., O’Reilly, 2020, Chương 2 (*Creating and Populating a Database*) — kiểu dữ liệu và cấu trúc bảng.
- Allen G. Taylor, *SQL For Dummies*, 9th ed., Wiley, 2019, các phần về data types và NULL.
- [PostgreSQL 16 — Numeric Types](https://www.postgresql.org/docs/16/datatype-numeric.html).
- [PostgreSQL 16 — Date/Time Types](https://www.postgresql.org/docs/16/datatype-datetime.html) và [Comparison Functions and Operators](https://www.postgresql.org/docs/16/functions-comparison.html).
