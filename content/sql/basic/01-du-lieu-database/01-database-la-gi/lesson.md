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

Hãy nghĩ đến một cuốn danh bạ điện thoại. Trong đó, mỗi người được ghi lại với những thông tin như họ tên, địa chỉ và số điện thoại. Các thông tin này không nằm rời rạc mà được tập hợp, sắp xếp để người đọc có thể tìm thấy số điện thoại của một người khi biết tên họ.

Theo nghĩa rộng, cuốn danh bạ ấy đã là một dạng **cơ sở dữ liệu (database)**: một tập hợp những thông tin có liên quan, được tổ chức để phục vụ một mục đích cụ thể.

Tuy nhiên, cách tổ chức thông tin cũng quyết định chúng ta có thể khai thác nó dễ dàng đến đâu.

Một cuốn danh bạ được sắp xếp theo tên sẽ khá thuận tiện khi bạn muốn tìm số điện thoại của một người. Nhưng nếu muốn tìm tất cả những người sống trên cùng một con đường thì sao? Bạn có thể phải xem qua rất nhiều trang. Nếu một người đổi số điện thoại, thông tin đã in cũng không thể tự cập nhật.

Vấn đề không nằm ở chỗ cuốn danh bạ thiếu dữ liệu, mà ở **cách dữ liệu được lưu trữ, tổ chức, tìm kiếm và cập nhật**.

Đó cũng là những vấn đề mà các hệ thống cơ sở dữ liệu trên máy tính được phát triển để giải quyết.

## 1. Từ dữ liệu đến cơ sở dữ liệu trên máy tính

Khi dữ liệu được lưu trên máy tính, chúng ta có nhiều cách để tổ chức và sử dụng nó hơn so với các tài liệu giấy.

Một danh sách khách hàng có thể được lưu trong file CSV, bảng tính Excel hoặc Google Sheets. Những công cụ này hoàn toàn có thể đáp ứng tốt nhu cầu ghi chép, tìm kiếm, tính toán và chia sẻ dữ liệu.

Nhưng khi xây dựng một ứng dụng, yêu cầu thường không dừng lại ở việc lưu một danh sách.

Hãy xét một hệ thống bán hàng. Hệ thống cần quản lý thông tin khách hàng, sản phẩm, đơn hàng, thanh toán và nhân viên. Những dữ liệu này liên quan đến nhau: một khách hàng có thể đặt nhiều đơn hàng, mỗi đơn hàng có thể chứa nhiều sản phẩm và một đơn hàng có thể phát sinh nhiều giao dịch thanh toán.

Ứng dụng không chỉ cần lưu những thông tin đó. Nó còn phải trả lời được các câu hỏi như: một khách hàng đã đặt những đơn hàng nào; một sản phẩm đã xuất hiện trong bao nhiêu đơn hàng; đơn hàng nào đã thanh toán; và tổng doanh thu của từng tháng là bao nhiêu.

Để xử lý những yêu cầu như vậy, hệ thống cần biết dữ liệu nào đang được lưu, ý nghĩa của chúng và cách các phần dữ liệu liên quan đến nhau.

**Một database trên máy tính cung cấp một cách tổ chức dữ liệu có hệ thống để các ứng dụng có thể lưu trữ, truy cập và khai thác thông tin.**

Điều đó không có nghĩa mọi hệ thống đều cần một database phức tạp. Với một danh sách nhỏ hoặc một công việc phân tích đơn lẻ, file thông thường có thể đã đủ. Database phát huy giá trị đặc biệt khi nhiều loại dữ liệu cần được quản lý cùng nhau, có quan hệ rõ ràng và phải đáp ứng các yêu cầu truy cập, cập nhật nhất quán.

## 2. Dữ liệu trong database được tổ chức như thế nào?

Không phải tất cả database đều tổ chức dữ liệu theo cùng một cách.

Trong lịch sử, đã có những hệ thống sử dụng mô hình phân cấp (*hierarchical model*) hoặc mô hình mạng (*network model*). Ngày nay, chúng ta còn có các hệ thống lưu trữ dữ liệu dưới dạng tài liệu JSON, đồ thị và nhiều mô hình khác.

Tuy nhiên, một trong những mô hình quan trọng và được sử dụng rộng rãi nhất là **mô hình dữ liệu quan hệ (relational model)**, được Edgar F. Codd đề xuất vào năm 1970.

Ý tưởng cốt lõi của mô hình này là biểu diễn dữ liệu dưới dạng các quan hệ (*relations*), thường được thể hiện bằng những bảng (*tables*).

### Dữ liệu dưới dạng bảng

Quay lại hệ thống bán hàng. Trong Chalkline Store, bảng `customers` lưu thông tin về khách hàng. Đây là một vài bản ghi trong bộ dữ liệu thực hành:

| customer_id | name | email |
| --- | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Mỗi hàng (*row*) biểu diễn một bản ghi khách hàng, còn mỗi cột (*column*) biểu diễn một thuộc tính, chẳng hạn tên hoặc email. Giá trị `NULL` ở đây cho biết email chưa có dữ liệu; chúng ta sẽ học kỹ về `NULL` ở bài sau.

Điểm quan trọng là tất cả bản ghi trong bảng tuân theo cùng một cấu trúc cột. Nhờ vậy, hệ thống có thể hiểu rằng giá trị ở cột `email` là thông tin liên hệ, còn giá trị ở cột `customer_id` dùng để định danh khách hàng.

Bảng trong database quan hệ có hình thức khá giống bảng tính. Nhưng khác với việc chỉ trình bày dữ liệu thành hàng và cột, cấu trúc bảng còn được định nghĩa bằng kiểu dữ liệu và có thể đi kèm các ràng buộc.

Ví dụ, cột `customer_id` được khai báo là khóa chính: không thể có hai bản ghi cùng mã khách hàng. Hai người có thể trùng tên `Alex Rivers` nhưng vẫn được phân biệt bằng mã `1` và `2`.

### Mối quan hệ giữa các bảng

Một cửa hàng còn có bảng `orders` ghi nhận đơn hàng. Trong dữ liệu thực hành, các đơn hàng `8`, `9` đều liên quan đến khách hàng `1`, còn đơn hàng `1` liên quan đến khách hàng `2`:

| order_id | customer_id |
| --- | --- |
| 8 | 1 |
| 9 | 1 |
| 1 | 2 |

Các bảng có thể liên quan với nhau nhờ những giá trị định danh chung. Chẳng hạn, `orders.customer_id` tham chiếu khách hàng tương ứng trong `customers`.

Đây chính là điểm đặc trưng của cơ sở dữ liệu quan hệ: **dữ liệu được tổ chức thành những bảng có thể liên kết với nhau**, thay vì phải lưu mọi thông tin vào một bảng duy nhất.

Nếu khách hàng thay đổi địa chỉ email, hệ thống có thể cập nhật hồ sơ khách hàng mà không cần sao chép sửa đổi đó đến mọi bản ghi đơn hàng. Tuy nhiên, một số dữ liệu như giá bán tại thời điểm đặt hàng vẫn nên lưu theo giao dịch để giữ lịch sử chính xác. Không phải mọi thông tin lặp lại đều sai.

Trong bài tiếp theo, chúng ta sẽ tìm hiểu cách các khóa và mối quan hệ hoạt động.

## 3. Ai quản lý cơ sở dữ liệu?

Đến đây, chúng ta đã biết database chứa dữ liệu và mô tả cấu trúc của chúng. Nhưng bản thân việc có các bảng dữ liệu chưa đủ để một ứng dụng có thể vận hành.

Khi một khách hàng đặt hàng, ứng dụng cần ghi nhận thông tin mới. Khi nhân viên tìm kiếm sản phẩm, ứng dụng cần lấy dữ liệu phù hợp. Khi hai người cùng cập nhật thông tin, hệ thống cần có cơ chế kiểm soát những thay đổi có thể xung đột.

Đó là vai trò của **hệ quản trị cơ sở dữ liệu (Database Management System — DBMS)**.

DBMS là phần mềm dùng để tạo, quản lý và cung cấp khả năng truy cập database.

Hãy hình dung một thư viện. Sách được phân loại và sắp xếp theo một hệ thống nhất định, nhưng để thư viện hoạt động, còn cần danh mục tra cứu, ghi nhận mượn trả và quy định ai được thực hiện thao tác nào. Trong phép so sánh này, tập hợp thông tin được tổ chức giống như database, còn hệ thống quản lý thư viện giúp hình dung phần nào vai trò của DBMS.

Một DBMS có thể kiểm tra những ràng buộc đã khai báo, quản lý quyền truy cập và hỗ trợ giao dịch để những thay đổi có liên quan được xử lý nhất quán. Nó cũng cung cấp cơ chế hỗ trợ sao lưu và khôi phục.

Điều đó không có nghĩa DBMS tự biết mọi dữ liệu đúng hay sai về mặt nghiệp vụ. Nó chỉ có thể thực thi những quy tắc đã được xác định và các cơ chế mà hệ quản trị hỗ trợ.

### Database và DBMS khác nhau thế nào?

**Database** là tập hợp dữ liệu được tổ chức và lưu trữ.

**DBMS** là phần mềm dùng để tạo, quản lý và truy cập tập hợp dữ liệu đó.

Ví dụ, PostgreSQL là một DBMS. Còn cơ sở dữ liệu bán hàng dùng trong Chalkline Store là dữ liệu do PostgreSQL quản lý. Một PostgreSQL server có thể quản lý nhiều database khác nhau.

## 4. Làm thế nào để làm việc với database?

Bây giờ, hãy quay lại câu hỏi ban đầu: làm cách nào để tìm những thông tin mà chúng ta muốn từ database?

Một ứng dụng không nhất thiết phải biết các bản ghi đang nằm ở đâu trên ổ đĩa hay phải đọc những file dữ liệu nội bộ của DBMS theo cách nào. Thay vào đó, ứng dụng có thể gửi yêu cầu đến hệ quản trị.

Đối với các hệ cơ sở dữ liệu quan hệ, ngôn ngữ phổ biến được sử dụng để biểu diễn những yêu cầu đó là **SQL (Structured Query Language)**.

SQL cho phép định nghĩa cấu trúc dữ liệu, truy vấn thông tin và thực hiện những thao tác thêm, sửa hoặc xóa dữ liệu.

Điểm quan trọng là khi viết một truy vấn SQL, chúng ta chủ yếu mô tả **muốn lấy dữ liệu gì**, chứ không phải lập trình chi tiết từng bước đọc và tìm kiếm bản ghi.

Chẳng hạn, nếu muốn xem tên và email của khách hàng, một truy vấn có thể trông như sau:

```sql
SELECT name, email
FROM customers;
```

Câu lệnh này yêu cầu lấy hai cột `name` và `email` từ bảng `customers`. PostgreSQL tiếp nhận yêu cầu, lựa chọn cách thực thi và trả về kết quả có dạng hàng và cột.

Bạn chưa cần ghi nhớ cú pháp ngay ở bài này. Phần SELECT & WHERE sẽ hướng dẫn cách viết và chạy những câu truy vấn đầu tiên.

## 5. Những gì bạn sẽ học trong Chalkline

Trong khóa học này, chúng ta sử dụng **Chalkline Store**, một cơ sở dữ liệu mô phỏng hoạt động kinh doanh của cửa hàng. Nó có các bảng lưu thông tin khách hàng, sản phẩm, đơn hàng, nhân viên và thanh toán.

Bạn sẽ bắt đầu bằng những truy vấn đơn giản trên một bảng. Khi kiến thức nâng cao hơn, bạn sẽ học cách kết hợp nhiều bảng, tính toán doanh thu và giải quyết những bài toán phân tích dữ liệu.

Tất cả bài thực hành đều sử dụng cùng một cơ sở dữ liệu. Bạn không cần ghi nhớ toàn bộ cấu trúc ngay từ đầu; chúng ta sẽ làm quen từng phần khi cần.

## Kết luận

Database không đơn thuần là nơi chứa thật nhiều dữ liệu. Giá trị quan trọng của nó nằm ở việc dữ liệu được tổ chức để có thể quản lý, liên kết, truy cập và khai thác có hệ thống.

Trong cơ sở dữ liệu quan hệ, thông tin được biểu diễn bằng các bảng có thể liên kết với nhau. DBMS cung cấp những chức năng cần thiết để quản lý các bảng và dữ liệu bên trong. SQL là ngôn ngữ giúp chúng ta đưa ra yêu cầu làm việc với dữ liệu thông qua hệ quản trị.

---

### Tài liệu tham khảo

- Alan Beaulieu, *Learning SQL*, 3rd Edition (2020), Chapter 1: *A Little Background*.
- Allen G. Taylor, *SQL For Dummies*, 9th Edition (2019), Chapter 1: *Relational Database Fundamentals*.
- [PostgreSQL 16 — SQL Language](https://www.postgresql.org/docs/16/sql.html).

## Kiểm tra kiến thức

<!-- dc:quiz id="sql-basic-db-quiz-dbms" -->

<!-- dc:quiz id="sql-basic-db-quiz-sql" -->
