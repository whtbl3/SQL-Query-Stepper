---
schema_version: 1
id: sql-basic-bang-khoa-quan-he
title: Bảng, khóa và các mối quan hệ
description: Hiểu cách định danh bản ghi, khóa chính, khóa ngoại, quan hệ một-nhiều và nhiều-nhiều.
order: 2
estimated_minutes: 25
time_breakdown:
  reading: 19
  practice: 0
  quiz: 6
dataset_id: sales_orders_v1
tables_used: [customers, orders, products, order_items]
columns_used:
  customers: [customer_id, name, email]
  orders: [order_id, customer_id]
  products: [product_id, name]
  order_items: [order_id, line_number, product_id, quantity]
replaces_legacy_id: basic-02
supersedes_pilot_ids: []
prerequisites: [sql-basic-database-la-gi]
status: published
---
# Bảng, khóa và các mối quan hệ

Ở bài trước, chúng ta đã tìm hiểu cách cơ sở dữ liệu quan hệ tổ chức thông tin thành các bảng. Mỗi bảng chứa những bản ghi có cùng cấu trúc, và nhiều bảng có thể liên kết với nhau để mô tả một hệ thống hoàn chỉnh.

Tuy nhiên, còn một câu hỏi quan trọng: **Làm thế nào để xác định chính xác một bản ghi, và làm thế nào để biết nó liên quan đến bản ghi nào trong bảng khác?**

Để hiểu điều đó, chúng ta sẽ tiếp tục sử dụng Chalkline Store.

## 1. Một bảng dữ liệu thực sự biểu diễn điều gì?

Hãy xem ba bản ghi trong bảng `customers` của Chalkline Store:

| customer_id | name | email |
| --- | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Mỗi hàng (*row*) là một bản ghi khách hàng; mỗi cột (*column*) chứa một thuộc tính mà chúng ta muốn lưu. Nhưng trong database, bảng không đơn thuần là nơi xếp dữ liệu thành các ô dễ nhìn.

**Một bảng cần mô tả rõ loại thông tin mà nó chịu trách nhiệm lưu trữ.** Bảng `customers` chứa hồ sơ khách hàng; bảng `products` chứa sản phẩm; còn bảng `orders` ghi nhận các đơn hàng. Sự phân chia đó giúp chúng ta biết thông tin nào nên được cập nhật ở đâu và liên hệ các loại dữ liệu bằng cách nào.

Một điểm dễ bỏ qua: thứ tự các hàng **không được đảm bảo** khi truy vấn mà không yêu cầu sắp xếp. Một bản ghi không phải là khách hàng số 1 chỉ vì nó đang xuất hiện ở hàng đầu tiên trên màn hình. Chúng ta cần một cách định danh đáng tin cậy hơn vị trí của hàng.

Đó là lý do các bảng thường có **khóa**.

## 2. Primary Key — Làm thế nào để xác định một bản ghi?

Trong dữ liệu thực hành, hai khách hàng có cùng tên `Alex Rivers`. Nếu nhân viên cần sửa thông tin của một người, chỉ dựa vào tên sẽ không đủ để biết phải sửa bản ghi nào.

Đây là một vấn đề rất đời thường: nhiều người trùng tên, một người có thể đổi tên, và ngay cả thông tin liên hệ cũng có thể thay đổi. Database cần một dấu hiệu định danh ổn định hơn.

**Primary Key (khóa chính)** là một cột, hoặc một tập hợp các cột, được dùng để xác định duy nhất mỗi hàng trong một bảng.

Trong bảng `customers`, cột `customer_id` là khóa chính. Hai bản ghi cùng có `name = 'Alex Rivers'`, nhưng một bản ghi có `customer_id = 1`, bản ghi còn lại có `customer_id = 2`.

Khóa chính phải đáp ứng hai yêu cầu: **không trùng giá trị** giữa các hàng và **không chứa `NULL`**. Nhờ đó, với một mã khách hàng, hệ thống xác định được tối đa một bản ghi trong bảng `customers`.

### Hãy hình dung mã hồ sơ bệnh án

Một bệnh viện có thể tiếp nhận nhiều bệnh nhân trùng họ tên, thậm chí trùng ngày sinh. Mỗi bệnh nhân được gắn với một mã hồ sơ để hệ thống tìm đúng lịch sử khám chữa bệnh.

Khóa chính đóng vai trò tương tự: tên giúp con người nhận biết người đó, còn mã định danh giúp hệ thống phân biệt chính xác từng hồ sơ. Phép so sánh này nói về **định danh bản ghi**, không có nghĩa mã hồ sơ tự nó xác thực được danh tính một người.

### Khóa chính có nhất thiết chỉ gồm một cột?

Không. Một khóa chính có thể gồm **nhiều cột** (*composite primary key*).

Chalkline Store có bảng `order_items`, lưu từng dòng sản phẩm thuộc một đơn hàng. Hai cột `order_id` và `line_number` cùng tạo thành khóa chính:

| order_id | line_number | product_id | quantity |
| --- | --- | --- | --- |
| 1 | 1 | 1 | 2 |
| 1 | 2 | 2 | 1 |
| 21 | 1 | 1 | 1 |
| 21 | 2 | 2 | 1 |

Nhìn vào cột `order_id`, chúng ta thấy đơn hàng 1 có nhiều dòng, nên chỉ `order_id` không đủ định danh mỗi dòng. Nhìn vào `line_number`, nhiều đơn hàng đều có dòng số 1, nên chỉ `line_number` cũng không đủ. Nhưng **cặp `(order_id, line_number)`** xác định một dòng duy nhất.

Trong PostgreSQL, một bảng có tối đa một ràng buộc khóa chính, nhưng ràng buộc đó có thể bao gồm nhiều cột.

## 3. Foreign Key — Làm sao biết một đơn hàng thuộc về ai?

Bây giờ, hãy xét một nhu cầu khác. Cửa hàng đã lưu khách hàng trong `customers` và đơn hàng trong `orders`. Vậy làm sao biết đơn nào thuộc về khách hàng nào?

Đây là ba bản ghi đơn hàng trong Chalkline Store:

| order_id | customer_id |
| --- | --- |
| 8 | 1 |
| 9 | 1 |
| 1 | 2 |

Nhìn vào bảng `customers`, ta biết mã 1 và mã 2 đều mang tên `Alex Rivers` nhưng là hai hồ sơ khác nhau. Đơn hàng 8 và 9 thuộc khách hàng mã 1; đơn hàng 1 thuộc khách hàng mã 2.

Thông tin làm cầu nối ở đây là `customer_id`. Trong bảng `customers`, đó là **khóa chính**. Trong bảng `orders`, cột `customer_id` được khai báo là **Foreign Key (khóa ngoại)** tham chiếu đến `customers.customer_id`.

Khóa ngoại là một cột hoặc tập hợp các cột được khai báo để tham chiếu đến khóa chính hoặc một tập cột có ràng buộc duy nhất phù hợp ở một bảng khác.

### Một cách hình dung: mã khách hàng trên phiếu đơn hàng

Khi lập một phiếu đơn hàng, cửa hàng không cần sao chép toàn bộ hồ sơ khách hàng lên phiếu. Chỉ cần ghi mã khách hàng, rồi dùng mã đó để tra lại hồ sơ khi cần.

Khóa ngoại có vai trò tương tự mã tham chiếu được ghi trên phiếu. Nhờ nó, hai bảng có thể lưu các loại thông tin riêng biệt mà vẫn liên quan đến nhau.

### Nếu mã khách hàng không tồn tại thì sao?

Giả sử có người cố ghi một đơn hàng với `customer_id = 999`, trong khi không có khách hàng mã 999. Khi khóa ngoại được khai báo và kiểm tra, PostgreSQL sẽ từ chối giá trị tham chiếu không tồn tại đó.

Đây là một phần của **Referential Integrity (toàn vẹn tham chiếu)**: bảo đảm các giá trị tham chiếu phù hợp với dữ liệu ở bảng được tham chiếu.

Nhưng một cột có tên `customer_id` **không tự động trở thành khóa ngoại**; hệ quản trị chỉ áp dụng quy tắc này khi có ràng buộc khóa ngoại được khai báo.

Ngoài ra, một khóa ngoại có thể cho phép `NULL` nếu quan hệ là tùy chọn. Ví dụ, trong Chalkline Store, đơn hàng `7` có `customer_id = NULL` vì đó là đơn của khách vãng lai. Điều này không vi phạm ràng buộc khóa ngoại đang được sử dụng. Chúng ta sẽ tìm hiểu `NULL` kỹ hơn ở bài sau.

## 4. One-to-Many — Một khách hàng có thể có nhiều đơn hàng

Quan sát bảng `orders`, bạn đã thấy `customer_id = 1` xuất hiện ở hai đơn hàng khác nhau. Điều này hợp lý: một khách hàng có thể mua sắm nhiều lần.

Đây là **quan hệ một-nhiều (*one-to-many*)**: một bản ghi ở bảng thứ nhất có thể liên quan đến nhiều bản ghi ở bảng thứ hai.

Đọc dữ liệu theo hai hướng sẽ giúp bạn nhận ra cấu trúc này. Nếu bắt đầu từ khách hàng số `1` trong `customers`, ta tìm thấy các đơn hàng `8` và `9` vì cả hai cùng có `customer_id = 1`. Nếu bắt đầu từ đơn hàng `8`, ta đọc `orders.customer_id` rồi tìm hồ sơ tương ứng trong `customers`. Giá trị `customer_id` giúp nối thông tin, còn khóa chính của mỗi bảng bảo đảm chúng ta xác định được bản ghi cần tìm.

| customers.customer_id (PK) | orders.order_id (PK) | orders.customer_id (FK) |
| --- | --- | --- |
| 1 | 8 | 1 |
| 1 | 9 | 1 |
| 2 | 1 | 2 |

*Bảng trên chỉ chọn ba đơn hàng có thật trong dữ liệu thực hành để minh họa liên kết, không phải toàn bộ bảng `orders`.*

Trong trường hợp này, `customers.customer_id` là khóa chính nên không được lặp lại trong bảng `customers`. Nhưng `orders.customer_id` là khóa ngoại **có thể lặp lại**: nhiều đơn hàng cùng tham chiếu một khách hàng.

Ràng buộc khóa ngoại bảo vệ **tính toàn vẹn tham chiếu**: khi `orders.customer_id` có giá trị, giá trị đó phải khớp một `customer_id` tồn tại trong `customers`. Nếu đơn hàng dành cho khách vãng lai, cột này có thể là `NULL`; đó là trường hợp không có khách hàng được tham chiếu, không phải mã của một khách hàng mới. Các quy tắc khi xóa hoặc thay đổi bản ghi được tham chiếu còn phụ thuộc vào cách khai báo ràng buộc.

Trong Chalkline Store, mỗi đơn hàng có tối đa một khách hàng đăng ký được tham chiếu; vì cho phép khách vãng lai, một số đơn có thể không có `customer_id`.

Đây là một khác biệt quan trọng giữa khóa chính và khóa ngoại: **khóa chính định danh duy nhất bản ghi của chính bảng đó; khóa ngoại mô tả sự tham chiếu giữa các bảng và không nhất thiết phải duy nhất**.

| Đặc điểm | Primary Key | Foreign Key |
| --- | --- | --- |
| Vai trò | Phân biệt từng bản ghi trong bảng | Tham chiếu đến bản ghi của bảng được liên kết |
| Giá trị lặp | Không được trùng trong cùng bảng | Có thể lặp, tùy ràng buộc khác trên cột |
| `NULL` | Không được phép | Có thể được phép nếu cột không bị ràng buộc `NOT NULL` |
| Ví dụ | `customers.customer_id` | `orders.customer_id` |

Bảng so sánh chỉ mô tả trường hợp thông thường. Một cột khóa ngoại vẫn có thể được khai báo `UNIQUE` khi nghiệp vụ yêu cầu quan hệ một-một; điều quan trọng là **bản thân ràng buộc khóa ngoại không mặc nhiên yêu cầu tính duy nhất**.

## 5. Many-to-Many — Khi cả hai phía đều có thể có nhiều bản ghi

Mối quan hệ giữa đơn hàng và sản phẩm phức tạp hơn một chút.

Một đơn hàng có thể chứa nhiều sản phẩm. Ngược lại, cùng một sản phẩm có thể xuất hiện trong nhiều đơn hàng khác nhau. Chẳng hạn, một khách mua bàn phím và chuột trong một đơn; người khác cũng có thể mua bàn phím đó vào ngày hôm sau.

Đây là **quan hệ nhiều-nhiều (*many-to-many*)**.

Tại sao không đơn giản ghi `1,2,3` vào một cột `product_ids` trong bảng `orders`? Cách đó có vẻ nhanh, nhưng sẽ làm phát sinh khó khăn ngay khi cần biết một đơn đã mua bao nhiêu chiếc của từng sản phẩm, sản phẩm được bán với giá nào, hoặc những đơn hàng nào chứa một sản phẩm cụ thể. Một chuỗi gồm nhiều mã cũng không tạo được ràng buộc khóa ngoại độc lập cho từng sản phẩm theo cách lưu thông thường của mô hình quan hệ.

Thay vì nhét một danh sách sản phẩm vào một ô, chúng ta lưu **mỗi dòng hàng thành một bản ghi riêng**. Trong Chalkline Store, bảng đảm nhiệm việc này là `order_items`.

Hãy nhìn lại bốn dòng thuộc các đơn hàng 1 và 21:

| order_id | line_number | product_id | quantity |
| --- | --- | --- | --- |
| 1 | 1 | 1 | 2 |
| 1 | 2 | 2 | 1 |
| 21 | 1 | 1 | 1 |
| 21 | 2 | 2 | 1 |

Bảng `products` lưu thông tin sản phẩm `Product 1` (mã 1) và `Product 2` (mã 2). Hai sản phẩm này xuất hiện trong cả hai đơn hàng trên. Mỗi dòng trong `order_items` ghi lại **sản phẩm nào thuộc đơn nào**, số thứ tự dòng và số lượng.

Về mặt quan hệ, `orders` có quan hệ một-nhiều với `order_items`; `products` cũng có quan hệ một-nhiều với `order_items`. Thông qua bảng này, chúng ta biểu diễn được quan hệ nhiều-nhiều giữa đơn hàng và sản phẩm.

Bảng trung gian không nhất thiết chỉ chứa hai mã tham chiếu. Ở Chalkline Store, `order_items` còn có giá bán, số tiền giảm giá và giá trị của từng dòng hàng. Những thông tin này thuộc về **giao dịch cụ thể**, không chỉ thuộc về sản phẩm nói chung.

Đó là lý do `order_items` vừa là cầu nối giữa hai bảng, vừa là nơi ghi nhận dữ liệu nghiệp vụ quan trọng.

## 6. Vì sao không lưu tất cả vào một bảng lớn?

Hãy thử tưởng tượng một bảng duy nhất chứa tên khách hàng, email, mã đơn hàng, tên sản phẩm, số lượng, giá bán và trạng thái thanh toán. Khi một đơn có nhiều sản phẩm, thông tin khách hàng và đơn hàng sẽ bị lặp lại ở nhiều hàng.

Một bảng đã kết hợp như thế có thể rất hữu ích để xuất báo cáo hoặc phân tích. Nhưng nếu dùng nó làm nơi lưu dữ liệu giao dịch chính, việc cập nhật có thể phức tạp.

Giả sử khách hàng `customer_id = 1` đặt 15 đơn hàng. Nếu mỗi dòng đơn hàng đều sao chép email của khách, thì sau khi người đó đổi địa chỉ email, hệ thống phải sửa thông tin ở nhiều nơi. Nếu một vài hàng bị bỏ sót, chúng ta sẽ có hai phiên bản email cho cùng một khách hàng — dù về mặt nghiệp vụ chỉ có một hồ sơ khách hàng hiện hành.

Nếu email được quản lý tập trung tại `customers.email`, chúng ta chỉ cần cập nhật hồ sơ đó. Các đơn hàng vẫn tham chiếu đến `customers.customer_id`. Đây là ví dụ điển hình của việc **tránh bất thường khi cập nhật (*update anomaly*)**. Nó không có nghĩa mọi thông tin đều phải lưu ở đúng một chỗ: giá sản phẩm tại thời điểm mua, chẳng hạn, cần được ghi lại theo đơn hàng để không bị thay đổi khi giá niêm yết của sản phẩm thay đổi sau này.

Khi thông tin khách hàng được quản lý trong `customers`, những đơn hàng chỉ cần tham chiếu mã khách hàng. Cách phân chia và tổ chức bảng nhằm hạn chế trùng lặp không cần thiết và các bất thường khi thêm, sửa, xóa dữ liệu là một phần của quá trình **chuẩn hóa dữ liệu (*normalization*)**.

Chúng ta chưa cần học các dạng chuẩn ngay lúc này. Điều cần nhớ là thiết kế bảng không chỉ để dữ liệu dễ đọc, mà còn quyết định cách dữ liệu được quản lý lâu dài.

Khóa và quan hệ cũng không thể tự giải quyết mọi quy tắc kinh doanh. Một đơn hàng tham chiếu đến sản phẩm có tồn tại **không đồng nghĩa** sản phẩm đó còn đủ hàng trong kho. Đó là một quy tắc khác cần được kiểm tra bằng thiết kế và xử lý phù hợp.

## 7. Khám phá cấu trúc trong Chalkline Store

Bốn bảng bạn vừa học đều nằm trong Chalkline Store. Bảng dưới đây liệt kê từng cột, kiểu dữ liệu và vai trò khóa (PK, FK) của chúng. Hãy đối chiếu với những gì đã học:

- `customers.customer_id` là khóa chính, định danh duy nhất mỗi khách hàng.
- `orders.customer_id` là khóa ngoại, trỏ về `customers.customer_id`.
- `order_items` có khóa chính gồm hai cột, nối `orders` với `products` (quan hệ nhiều-nhiều).

<!-- dc:schema tables="customers,orders,products,order_items" -->

## Kết luận

Bằng cách chia dữ liệu thành những bảng có trách nhiệm rõ ràng, chúng ta có thể quản lý các đối tượng và sự kiện khác nhau trong cùng một hệ thống.

**Primary Key** xác định duy nhất một bản ghi. **Foreign Key** mô tả sự tham chiếu giữa các bảng và, khi được khai báo thành ràng buộc, hỗ trợ bảo vệ tính toàn vẹn tham chiếu.

Thông qua quan hệ một-nhiều và nhiều-nhiều, chúng ta biểu diễn được hoạt động kinh doanh mà không phải gom mọi thông tin vào một bảng duy nhất. Đây là nền tảng cho khả năng quan trọng của SQL: **kết hợp dữ liệu từ nhiều bảng** để trả lời những câu hỏi mà một bảng riêng lẻ không thể cung cấp đầy đủ.

Ở bước **Quiz** cuối bài, bạn sẽ kiểm tra lại các khái niệm vừa học. Đây là phần riêng sau khi đọc xong lý thuyết; bạn không cần viết SQL trong bài này.

### Tài liệu tham khảo

- Alan Beaulieu, *Learning SQL*, 3rd Edition (2020), Chapter 1: *The Relational Model* và *Some Terminology*.
- Allen G. Taylor, *SQL For Dummies*, 9th Edition (2019), Chapter 5: *Building a Multi-table Relational Database*.
- [PostgreSQL 16 — Constraints](https://www.postgresql.org/docs/16/ddl-constraints.html).
