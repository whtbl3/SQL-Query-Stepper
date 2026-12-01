---
schema_version: 1
id: sql-basic-database-la-gi
title: Database là gì?
description: Từ dữ liệu có liên quan đến database, mô hình quan hệ, DBMS và vai trò của SQL.
order: 1
estimated_minutes: 20
time_breakdown:
  reading: 12
  practice: 5
  quiz: 3
dataset_id: sales_orders_v1
tables_used: [customers, orders]
columns_used:
  customers: [customer_id, name, email, city]
  orders: [order_id, customer_id]
replaces_legacy_id: basic-01
supersedes_pilot_ids: []
prerequisites: []
status: published
---

# Database là gì?

Ca sáng ở Chalkline Store nhận một yêu cầu về đơn 8. Nhân viên cần biết đơn được đặt dưới hồ sơ nào và hồ sơ ấy có email để liên hệ không. Trang đặt hàng hôm qua đã báo lưu thành công. Hãy theo đơn 8 từ lúc cửa hàng ghi nhận giao dịch đến lúc nhân viên tìm lại thông tin. Qua hai lần đó, bạn sẽ thấy một bảng thông tin, phần mềm quản lý bảng và câu lệnh yêu cầu đọc bảng đóng ba vai trò khác nhau.

## Tại sao cửa hàng cần một database?

Nếu ca sáng chỉ cần một danh sách khách cần gọi, bảng tính có thể làm tốt việc sắp xếp theo tên, đánh dấu đã gọi và cộng số cuộc gọi. CSV cũng là cách tiện để xuất một danh sách từ hệ thống rồi gửi sang một công cụ khác. Một file mà mỗi dòng chứa một mục trong danh sách thường dễ đọc và dễ chia sẻ.

Việc lưu đơn 8 đặt ra câu hỏi khác. Cửa hàng cần lưu ai đặt, đặt món gì, số lượng, giá tại lúc mua và đã thanh toán thế nào. Một khách có thể đặt nhiều đơn. Một đơn có thể có nhiều món và nhiều lần thử thanh toán. Nếu ghi tất cả vào cùng một hàng, ta phải quyết định dành bao nhiêu ô cho món hàng và lần thanh toán. Nếu kéo dài thành nhiều hàng, tên và email có thể lặp trên các dòng món hàng. Khi một khách đổi email, người cập nhật phải tìm tất cả các bản sao. Bài sau sẽ cho bạn thấy việc sửa sót một bản sao làm thay đổi kết quả tra đơn 8 và 9 thế nào.

Cửa hàng còn có nhiều người và chương trình dùng dữ liệu cùng lúc. Trang đặt hàng đang ghi đơn mới trong khi bộ phận hỗ trợ tra đơn cũ và nhóm vận hành nhập lại dữ liệu thanh toán. File hoặc bảng tính có thể là đầu vào và đầu ra hữu ích. Thiết kế hệ thống còn cần xác định nơi giữ bản ghi chính, ai được xem hoặc sửa, và những quy tắc nào được kiểm tra mỗi lần ghi. Chẳng hạn, một đơn ghi mã khách 1 cần tiếp tục dẫn tới hồ sơ 1 ngay cả khi người đó đổi tên.

**Database** là tập hợp dữ liệu được tổ chức để có thể lưu, tìm và cập nhật theo cấu trúc. Trong Chalkline Store, bảng đơn giữ các sự kiện đặt hàng, còn bảng khách giữ hồ sơ. Hai phần có thể nối lại bằng mã khách khi cần trả lời một câu hỏi. Cũng có database dùng tài liệu, đồ thị hoặc các mô hình phân cấp, mạng. Chalkline Store dùng **mô hình quan hệ** (*relational model*) do Edgar F. Codd đề xuất năm 1970. Trong chương này, bạn sẽ làm việc với cách biểu diễn quen thuộc của mô hình đó là các bảng.

## Một hàng của bảng đại diện cho điều gì?

Xem phần trích của bảng `orders`. Mỗi **hàng** (*row*) là một đơn. Mỗi **cột** (*column*) ghi một thuộc tính của đơn ấy. `order_id` nhận diện đơn, còn `customer_id` giữ mã hồ sơ khách đăng ký nếu có.

| order_id | customer_id |
| ---: | ---: |
| 1 | 2 |
| 7 | NULL |
| 8 | 1 |
| 9 | 1 |

Tìm 8 trong cột mã đơn, rồi đọc ngang sang ô mã khách. Giá trị 1 ở đó đưa ta sang bảng `customers`. Ở bảng mới, mỗi hàng là một **hồ sơ khách**, nên cũng giá trị 1 ấy được dùng để tìm hàng chứa tên và email. Phần trích dưới đây đủ để so ba hồ sơ có thể gặp khi làm việc với mẫu.

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Theo mã 1, ta tìm được đúng hồ sơ của đơn 8. Cột email hiện `NULL` vì chưa có địa chỉ ghi nhận. Nếu lấy tên Alex Rivers rồi tìm ngược trong bảng, ta sẽ gặp hai hồ sơ. Hãy nhìn lại đơn 1 ở bảng đầu và đoán hồ sơ nào được mở. Cùng một tên xuất hiện trên màn hình nên điều cần đối chiếu là mã 2 mà đơn 1 ghi. Với đơn 7, hàng đơn vẫn tồn tại nhưng ô mã khách đăng ký là `NULL`. Ta sẽ dùng sự khác biệt giữa thiếu một ô và thiếu cả một hàng ở bài kiểu dữ liệu.

Cấu trúc của bảng khai báo tên cột, kiểu dữ liệu và các quy tắc gọi là **ràng buộc**. Tên và email dùng cùng kiểu văn bản `TEXT`. Thời điểm đặt đơn dùng `TIMESTAMPTZ` để lưu thời điểm sự kiện xảy ra. Một ràng buộc của `customers` yêu cầu mỗi mã hồ sơ chỉ xuất hiện một lần. Khi sửa một hàng hoặc tra qua hai bảng, phần mềm nào kiểm tra và thực hiện công việc ấy?

## Ai quản lý các bảng và dữ liệu?

**PostgreSQL** là một **hệ quản trị cơ sở dữ liệu** (*database management system*, DBMS). PostgreSQL tạo và quản lý cấu trúc, kiểm tra thao tác ghi và trả dữ liệu cho chương trình yêu cầu. Một PostgreSQL server có thể quản lý nhiều database. Bên trong một database, PostgreSQL dùng **schema** có tên để nhóm các bảng. `sales_orders_v1` là schema chứa các bảng của bộ dữ liệu thực hành **Chalkline Store**, gồm `orders` và `customers` mà ta vừa đọc.

Quay lại lúc đơn 8 được lưu. Website gửi mã khách 1 trong yêu cầu ghi đơn. `orders.customer_id` có khai báo **khóa ngoại** (*foreign key*), một ràng buộc yêu cầu mã được cung cấp phải có hồ sơ tương ứng trong `customers`. Tên `customer_id` giúp người đọc nhận ra mối liên hệ. Chính khai báo khóa ngoại khiến PostgreSQL kiểm tra mối liên hệ ấy mỗi lần ghi. Giả sử website đặt hàng và công cụ nhập đơn đều thử gửi hai mã sau. Hãy dự đoán kết quả kiểm tra tham chiếu ở từng nguồn.

| Mã khách gửi đi | Hồ sơ tương ứng | Website đặt hàng | Công cụ nhập đơn |
| ---: | --- | --- | --- |
| 1 | Tìm thấy hồ sơ 1 | Qua kiểm tra tham chiếu | Qua kiểm tra tham chiếu |
| 999 | Không có hồ sơ 999 | PostgreSQL từ chối | PostgreSQL từ chối |

Để biết email của một hồ sơ có nhận được thư, ứng dụng cần bước xác minh riêng.

Các chương trình ghi cùng một hồ sơ cũng cần phối hợp. Nếu hai nhân viên cùng mở hồ sơ 1, một người sửa email và người kia sửa số điện thoại, việc gửi lại toàn bộ hồ sơ ở lần ghi sau có thể ghi đè email mới. PostgreSQL có cơ chế điều phối các thao tác đồng thời. Ứng dụng cần gửi đúng phần dữ liệu cần sửa.

Giả sử ta diễn lại lần lưu đơn 8 từ lúc đơn chưa tồn tại. Website lần lượt tạo hàng đơn, lưu dòng hàng thứ nhất rồi lưu dòng hàng thứ hai. Hai câu đầu xử lý thành công, nhưng dòng hàng thứ hai có số lượng 0 nên bị từ chối. Một **giao dịch** (*transaction*) gom các câu lệnh thành một đơn vị để cùng xác nhận lưu (*commit*) hoặc cùng hủy. Trước khi đọc bảng, hãy đoán lần tra lại sẽ thấy gì khi website gom cả ba câu vào một giao dịch và khi từng câu được xác nhận riêng.

| Cách ghi trong tình huống giả định | Khi dòng hàng thứ hai lỗi | Lần tra sau thấy gì? |
| --- | --- | --- |
| Cả ba câu cùng một giao dịch | Website hủy giao dịch, gồm cả hai thay đổi đầu | Không thấy đơn 8 hay dòng hàng nào của đơn |
| Từng câu có giao dịch riêng | Hai câu đầu đã được xác nhận. Chỉ câu ghi dòng hàng thứ hai thất bại | Thấy đơn 8 và dòng hàng thứ nhất |

Khi website gửi từng câu riêng và không mở giao dịch chung, PostgreSQL mặc định xử lý mỗi câu trong giao dịch riêng. Website cần mở một giao dịch chung nếu muốn đơn và các dòng hàng cùng được lưu hoặc cùng bị hủy.

Nhân viên hỗ trợ có thể cần đọc đơn 8 nhưng không được cấp quyền xóa nó. Quyền chỉ đọc giúp chặn thao tác đó ngay tại database. Nếu ổ đĩa gặp sự cố, cửa hàng còn cần một bản sao lưu có thể khôi phục. Chẳng hạn, khi bản sao đêm qua có đơn 8, cửa hàng có thể dùng nó để lấy lại đơn đó. Các đơn phát sinh sau thời điểm sao lưu cần được tính đến khi thiết lập phương án khôi phục.

## SQL đưa yêu cầu từ ứng dụng đến PostgreSQL như thế nào?

Khi nhân viên mở lịch sử đơn 8, ứng dụng cần yêu cầu PostgreSQL đọc dữ liệu. Với một database quan hệ, ngôn ngữ phổ biến để diễn đạt yêu cầu ấy là **SQL** (*Structured Query Language*). Ta sẽ làm hành trình đọc bằng hai yêu cầu ngắn. Yêu cầu đầu đọc đơn để lấy mã khách. Yêu cầu sau dùng mã đó để lấy tên và email. Các câu mẫu giúp bạn theo dấu đầu vào và đầu ra. Bài SELECT và FROM sẽ dạy cách tự viết chúng.

Hãy bắt đầu ở ô trên cùng, tức ứng dụng đặt hàng. Lần theo mũi tên yêu cầu SQL xuống PostgreSQL, rồi nhìn mũi tên chỉ kết quả để biết thành phần nào trả dữ liệu về website. Sau đó, nhìn tầng dưới cùng để xác định các bảng nằm ở đâu.

![Website gửi yêu cầu SQL tới PostgreSQL và nhận kết quả từ PostgreSQL. PostgreSQL đọc và ghi các bảng của Chalkline Store như customers, orders và products.](/images/lessons/sql-basic-database-request-flow.svg)

PostgreSQL đứng giữa website và dữ liệu. Cặp mũi tên ngắn bên dưới PostgreSQL biểu thị việc đọc và ghi các bảng. Tầng cơ sở dữ liệu minh họa vị trí của dữ liệu Chalkline Store. Trong database thực hành, các bảng minh họa ở đây thuộc schema `sales_orders_v1`. Bốn ô bên trong PostgreSQL cho thấy phần mềm đảm nhiệm những việc gì. Khi website tra đơn, PostgreSQL kiểm tra quyền đọc, xử lý truy vấn và trả các hàng tìm được. Khi website ghi đơn, PostgreSQL kiểm tra mã khách và xử lý giao dịch như trong hai ví dụ trên.

Với đơn 8, lượt đọc đầu lấy mã khách từ bảng `orders`. PostgreSQL trả mã đó cho ứng dụng. Ứng dụng dùng mã vừa nhận để gửi yêu cầu thứ hai, lần này đọc bảng `customers` để lấy tên và email.

Để tự kiểm tra lượt đầu, dự đoán một hàng có cặp `(8, 1)`. `FROM` chỉ bảng cần đọc. `WHERE` giữ hàng có mã đơn 8. `SELECT` nêu những cột cần trả.

```sql runnable
SELECT order_id, customer_id
FROM orders
WHERE order_id = 8;
```

| order_id | customer_id |
| ---: | ---: |
| 8 | 1 |

Lượt sau đọc bảng `customers` và trả mã hồ sơ cùng tên, email. Giá trị 1 lấy từ bảng ngay trên được dùng trong điều kiện `WHERE customer_id = 1`. Trước khi chạy, hãy dự đoán số hàng khi tìm thấy hồ sơ nhưng ô email chưa có giá trị.

```sql runnable
SELECT customer_id, name, email
FROM customers
WHERE customer_id = 1;
```

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |

Câu SQL mô tả dữ liệu cần lấy, gồm các hàng thỏa điều kiện và các cột được nêu sau `SELECT`. PostgreSQL chọn cách tìm và trả dữ liệu. Với kết quả nhiều hàng, nếu bỏ `ORDER BY` thì thứ tự trả về không được bảo đảm. Nếu cần xem các đơn theo mã, có thể yêu cầu `ORDER BY order_id`. SQL cũng dùng để khai báo cấu trúc và thêm, sửa, xóa các bản ghi.

Giờ thay đơn 8 bằng đơn 1 ở lượt đầu rồi dự đoán mã cần dùng ở lượt hai. Với đơn 7, hãy quyết định xem ứng dụng có đủ thông tin để gửi lượt hai không. Đối chiếu đường đi của ba đơn dưới đây.

| Đơn cần tra | Hàng trả về từ `orders` | Lượt tra `customers` |
| ---: | --- | --- |
| 8 | `(8, 1)` | Tra mã 1, nhận `(1, Alex Rivers, NULL)` |
| 1 | `(1, 2)` | Tra mã 2, nhận `(2, Alex Rivers, NULL)` |
| 7 | `(7, NULL)` | Dừng trước lượt hai vì ô mã khách còn thiếu |

Đơn 8 và đơn 1 cho cùng tên và cùng trạng thái thiếu email. Cột `customer_id` trong kết quả cho biết đó là hai hồ sơ khác nhau. Bài kế tiếp dùng các trường hợp này để giải thích quy tắc giúp một mã chọn đúng một hồ sơ và cách một đơn tham chiếu tới hồ sơ ấy.

## Kiểm tra kiến thức

<!-- dc:quiz id="sql-basic-db-quiz-dbms" -->

<!-- dc:quiz id="sql-basic-db-quiz-sql" -->
