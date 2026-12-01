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

Ở bài trước, ta lấy mã khách 1 từ đơn 8 rồi tìm đúng hồ sơ Alex Rivers. Nếu bảng `customers` chứa hai hàng có mã 1, ứng dụng sẽ tìm thấy hai kết quả. Nếu nó không chứa hàng nào có mã 1, nhân viên lại dừng giữa đường. Để tránh hai tình huống đó, cần đặt quy tắc ở hai nơi. Bảng khách phải cho phép dùng một mã để xác định đúng một hàng. Bảng đơn phải kiểm tra mã mà nó tham chiếu.

## Làm thế nào để xác định đúng một khách hàng?

Một hàng trong `customers` là một hồ sơ. Ta muốn tìm hồ sơ cần sửa email khi mở đơn 8. Đọc phần trích dưới đây và thử trả lời: nếu màn hình chỉ báo tên Alex Rivers, bạn có đủ thông tin để chọn hàng cần sửa không?

| customer_id | name | email |
| ---: | --- | --- |
| 1 | Alex Rivers | NULL |
| 2 | Alex Rivers | NULL |
| 4 | Customer 4 | customer4@example.test |

Cả hai hồ sơ đầu đều có cùng tên. Một người còn có thể đổi tên mà vẫn dùng cùng hồ sơ. Dùng vị trí của hàng cũng không giải quyết được chuyện này. Nếu danh sách sắp xếp theo tên hoặc chỉ hiển thị kết quả đã lọc, vị trí trên màn hình có thể đổi. Truy vấn không yêu cầu sắp xếp thì thứ tự trả về cũng không được đảm bảo. Khi đơn 8 ghi mã 1, ứng dụng cần một giá trị có ý nghĩa ổn định qua các lần đọc bảng.

**Khóa chính** (*primary key*, PK) là ràng buộc dùng một cột hoặc một tổ hợp cột để định danh mỗi hàng. Giá trị phải **duy nhất** vì hai hàng dùng cùng mã sẽ khiến ứng dụng có hai địa chỉ cho cùng một lần tra cứu. Nó cũng phải **có mặt**. Nếu chấp nhận `NULL` trong khóa chính, hàng đó sẽ thiếu chính giá trị mà ứng dụng cần để gọi tên nó. PostgreSQL kiểm tra cả hai điều khi ghi. Hãy dự đoán kết quả của ba trường hợp giả định sau trước khi đọc cột cuối. Bảng chỉ xét quy tắc khóa chính, chưa xét các cột hay ràng buộc khác.

| customer_id đưa vào | name | Kết quả của kiểm tra PK |
| ---: | --- | --- |
| 31 | Alex Rivers | Qua kiểm tra vì mã 31 chưa dùng |
| 1 | Jordan Lee | Bị từ chối vì mã 1 đã có, dù tên khác |
| NULL | Jordan Lee | Bị từ chối vì bản ghi thiếu giá trị định danh |

Chalkline Store dùng mã số cho khách, còn việc cấp mã số mới là một quyết định thiết kế riêng. Một cột văn bản cũng có thể làm khóa chính nếu giá trị của nó được cấp, luôn có mặt và phân biệt được các hàng. Khai báo PK đặt quy tắc lên giá trị. Bản thân khai báo đó không cấp số tự tăng.

## Tại sao đơn hàng cần tham chiếu tới bảng khách?

Quay lại đơn 8. Ta đã biết vì sao một mã trong bảng khách dẫn tới đúng một hàng. Vậy tại sao `orders.customer_id` cũng có tên là `customer_id`? Mỗi hàng `orders` đã có `order_id` để định danh đơn. Cột mã khách có nhiệm vụ khác. Nó lưu giá trị cần mang sang bảng khách khi muốn mở hồ sơ. Bảng dưới giữ bốn đơn đã gặp. Cột cuối là kết quả tra tay, không nằm trong bảng `orders`.

| order_id | customer_id | Hồ sơ tìm được |
| ---: | ---: | --- |
| 1 | 2 | Alex Rivers · mã 2 |
| 7 | NULL | Đơn vãng lai, chưa có mã hồ sơ |
| 8 | 1 | Alex Rivers · mã 1 |
| 9 | 1 | Alex Rivers · mã 1 |

**Khóa ngoại** (*foreign key*, FK) là ràng buộc yêu cầu giá trị tham chiếu có một đích hợp lệ. Với Chalkline Store, khi `orders.customer_id` có giá trị, PostgreSQL phải tìm thấy mã ấy ở `customers.customer_id`. Hai cột trùng tên giúp ta nhận ra ý định của thiết kế. Nếu hai cột chỉ tình cờ có cùng tên và chưa khai báo FK, PostgreSQL không có quy tắc để kiểm tra liên hệ đó. Đích tham chiếu thường là PK hoặc một cột hay nhóm cột có ràng buộc duy nhất phù hợp. Một thiết kế khác cũng có thể dùng FK tham chiếu về chính bảng đó.

Nếu một công cụ nhập đơn gửi mã 999, câu hỏi kiểm tra là “hồ sơ 999 có thật trong bảng khách không?”. Nếu nó gửi `NULL`, trước hết phải kiểm tra cột có được phép thiếu không. Trong thiết kế hiện tại, một đơn vãng lai là bản ghi hợp lệ, nên cột cho phép `NULL`. Việc duy trì các tham chiếu hợp lệ gọi là **toàn vẹn tham chiếu** (*referential integrity*).

| customer_id gửi lên | PostgreSQL kiểm tra trong Chalkline Store |
| ---: | --- |
| 1 | Có hồ sơ 1, nên tham chiếu hợp lệ |
| 999 | Thiếu hồ sơ đích, nên FK từ chối |
| NULL | Với `MATCH SIMPLE` mặc định, khóa ngoại một cột bỏ qua lượt tìm hồ sơ. Cột cho phép `NULL`, như ở đơn 7 |

Chính thiết kế cột quyết định có chấp nhận `NULL` hay không. Nếu mọi đơn đều phải có khách đăng ký, cần thêm `NOT NULL` vào cột này. Nếu mỗi mã chỉ được dùng một lần ở phía đơn hàng, cần thêm ràng buộc duy nhất ở đó. Khóa ngoại tự nó chỉ kiểm tra tham chiếu.

Khi xóa hàng đích hoặc sửa khóa của hàng đó, PostgreSQL làm theo hành động trên khóa ngoại. Nếu bỏ tùy chọn, PostgreSQL 16 dùng `NO ACTION` cho cả `ON DELETE` và `ON UPDATE`. Hành động này báo lỗi nếu tham chiếu còn vi phạm khi ràng buộc được kiểm tra.

Đây là đoạn khai báo khóa ngoại của bảng `orders` trong mẫu. Tìm hành động được chọn cho xóa và hành động được chọn cho cập nhật.

```sql
CONSTRAINT fk_orders_customer_id
  FOREIGN KEY (customer_id) REFERENCES sales_orders_v1.customers (customer_id)
  ON DELETE RESTRICT ON UPDATE NO ACTION NOT DEFERRABLE
```

`ON DELETE RESTRICT` chặn xóa hồ sơ đang được tham chiếu. Nếu thử xóa khách 1 khi đơn 8 và 9 vẫn giữ mã 1, PostgreSQL từ chối thao tác xóa. Khi sửa mã của một hồ sơ, mẫu dùng `ON UPDATE NO ACTION`.

| Câu hỏi | Primary Key | Foreign Key |
| --- | --- | --- |
| Cột dùng để làm gì? | Định danh hàng trong bảng của nó | Tìm hàng được tham chiếu |
| Cùng giá trị được lặp ở nhiều hàng không? | Không | Có thể, như mã 1 trên đơn 8 và 9 |
| Giá trị có thể là NULL không? | Không | Có thể, như đơn 7 nếu cột cho phép thiếu |
| Ví dụ trong bài | `customers.customer_id` hoặc `orders.order_id` | `orders.customer_id` |

## Vì sao một khách có nhiều đơn nhưng một đơn có nhiều dòng hàng?

Từ một đơn, mã khách có thể dẫn đến 0 hoặc 1 hồ sơ. Ô mã khách có thể thiếu, như ở đơn 7. Khi có mã khách, khóa ngoại yêu cầu có đích và mã ở bảng khách là duy nhất. Đi ngược lại, hãy bắt đầu từ hồ sơ 1 rồi đọc các dòng đơn có `customer_id = 1`. Phần trích có hai kết quả là 8 và 9. **Quan hệ một-nhiều** (*one-to-many*) mô tả khả năng của thiết kế. Một hồ sơ mới có thể có 0 đơn, còn hồ sơ 1 có thể có thêm đơn vào ngày mai.

Muốn mở đơn 8 và xem nó có những món nào, ta phải đọc bảng chi tiết. Trước khi nhìn hình, hãy xác định **grain**, tức *một hàng đại diện cho điều gì*. Trong `orders`, mỗi hàng là một đơn. Trong `order_items`, mỗi hàng là một dòng hàng thuộc đơn. Hãy theo mã 1 đi tới đơn 8 và 9, rồi đọc hai giá trị trong mỗi ô ở cột cuối.

![Hai đơn 8 và 9 cùng có customer_id bằng 1. Mỗi đơn dẫn tới hai cặp mã đơn và số thứ tự dòng trong order_items.](/images/lessons/sql-basic-customer-order-lines.svg)

Hai ô ở giữa hình hiển thị mã đơn. Đọc thêm cột mã khách của hai hàng đó để thấy vì sao mũi tên đầu đi từ hồ sơ 1 đến cả hai đơn. Giá trị khớp ở bước này là mã khách. Sang bước sau mới dùng mã đơn để tìm các dòng hàng.

| customers.customer_id | orders.customer_id | orders.order_id | Cặp khóa trong `order_items` |
| ---: | ---: | ---: | --- |
| 1 | 1 | 8 | `(8, 1)`, `(8, 2)` |
| 1 | 1 | 9 | `(9, 1)`, `(9, 2)` |

Hai ô `(8, 1)` và `(8, 2)` đều thuộc đơn 8. Chúng là hai dòng hàng vì khác số thứ tự dòng. Số thứ tự 1 cũng xuất hiện trong đơn 9. Để chỉ một hàng duy nhất, cần ghép mã đơn với số thứ tự dòng. PostgreSQL cho mỗi bảng có tối đa một ràng buộc khóa chính, có thể gồm nhiều cột. Bảng `order_items` khai báo **khóa chính ghép** (*composite primary key*) bằng `PRIMARY KEY (order_id, line_number)`. Cả cặp phải duy nhất và PostgreSQL áp dụng `NOT NULL` cho từng cột dù khai báo khóa không viết riêng điều đó.

Giả sử bốn cặp trên hình đã lưu trong bảng. Hãy kiểm tra riêng ràng buộc PK đối với từng dòng chuẩn bị ghi.

| order_id | line_number | Kết quả của kiểm tra PK |
| ---: | ---: | --- |
| 8 | 3 | Qua kiểm tra vì cặp (8, 3) chưa tồn tại |
| 9 | 3 | Qua kiểm tra vì cặp (9, 3) chưa tồn tại. Hai đơn có thể cùng dùng số dòng 3 |
| 8 | 1 | Bị từ chối vì cặp (8, 1) đã tồn tại |
| 9 | NULL | Bị từ chối vì cột `line_number` trong khóa phải có giá trị |

Từ đây có thể đặt câu hỏi theo sản phẩm. Một đơn mua nhiều sản phẩm và cùng một sản phẩm có thể bán ở nhiều đơn. Hai đơn 1 và 21 trong dữ liệu thực hành có cùng sản phẩm 1 và 2, nên chúng cho thấy cả hai chiều. Truy vấn đọc bốn hàng, một hàng trên mỗi dòng hàng của hai đơn. `OR` chấp nhận một trong hai mã đơn. `ORDER BY` đặt các dòng cạnh nhau theo mã đơn rồi số thứ tự trong đơn để dễ đọc.

```sql runnable
SELECT order_id, line_number, product_id, quantity
FROM order_items
WHERE order_id = 1 OR order_id = 21
ORDER BY order_id, line_number;
```

| order_id | line_number | product_id | quantity |
| ---: | ---: | ---: | ---: |
| 1 | 1 | 1 | 2 |
| 1 | 2 | 2 | 1 |
| 21 | 1 | 1 | 1 |
| 21 | 2 | 2 | 1 |

Đọc ngang dòng đầu. Mã sản phẩm 1 đưa bạn từ dòng hàng `(1, 1)` sang đúng một dòng trong bảng `products`. `quantity = 2` nói rằng đơn 1 mua hai chiếc, dù chỉ có một dòng hàng cho lần mua đó. Đọc dọc cột `product_id` sẽ thấy sản phẩm 1 cũng có mặt trong đơn 21. Hai phía đều có thể nối tới nhiều hàng của phía kia. Đây là **quan hệ nhiều-nhiều** (*many-to-many*) giữa đơn và sản phẩm. Mỗi dòng hàng nối về một đơn qua khóa ngoại `order_items.order_id → orders.order_id` và về một sản phẩm qua khóa ngoại `order_items.product_id → products.product_id`. Nhìn từ hai bảng đích, một đơn có thể có nhiều dòng hàng và một sản phẩm có thể xuất hiện trên nhiều dòng hàng.

Nếu mỗi đơn chỉ ghi chuỗi `'1,2'`, ta vẫn nhìn thấy hai mã nhưng thiếu chỗ rõ ràng để ghi số lượng và giá theo từng mã. PostgreSQL cũng không thể dùng một khóa ngoại thông thường để kiểm từng phần tử trong chuỗi. Tách thành dòng hàng cho phép lưu số lượng, giá bán và giảm giá ở đúng grain giao dịch. Việc một sản phẩm tồn tại và việc còn đủ hàng để bán là hai câu hỏi khác nhau. Khóa ngoại kiểm câu thứ nhất. Câu thứ hai cần quy tắc nghiệp vụ riêng.

## Vì sao email và giá lúc mua nên được lưu ở hai nơi khác nhau?

Bảng kết hợp rất tiện để **đọc** báo cáo. Vấn đề xuất hiện nếu ta dùng nó làm nơi **ghi** dữ liệu chính. Hãy giả sử khách 1 đã có email cũ và cửa hàng chép lại email ấy vào từng hàng đơn. Hai địa chỉ dưới đây chỉ dùng cho tình huống giả định. Trong dữ liệu thực hành, email của khách 1 vẫn là `NULL`.

| order_id | customer_id | email được chép vào bảng đơn giả định |
| ---: | ---: | --- |
| 8 | 1 | alex.old@example.test |
| 9 | 1 | alex.old@example.test |

Khách 1 báo đổi địa chỉ sang `alex.new@example.test`. Nhân viên đang mở đơn 8 nên chỉ sửa trên hàng ấy. Dự đoán màn hình sẽ hiện gì nếu một nhân viên khác mở đơn 9. Ta có thể mô phỏng trạng thái sau khi sửa sót như sau.

| order_id | customer_id | email đọc được sau lần sửa |
| ---: | ---: | --- |
| 8 | 1 | alex.new@example.test |
| 9 | 1 | alex.old@example.test |

Dù cửa hàng chỉ có một hồ sơ 1, báo cáo đang cho hai câu trả lời về địa chỉ liên hệ hiện tại. Đó là **bất thường khi cập nhật** (*update anomaly*). Lần sửa địa chỉ trở thành nhiều thao tác, mỗi thao tác có thể bị bỏ sót. Để sửa thiết kế, lưu địa chỉ hiện tại một lần trong `customers` và để `orders` giữ mã `customer_id` trỏ tới nó.

| customers.customer_id | customers.email sau khi cập nhật |
| ---: | --- |
| 1 | alex.new@example.test |

| orders.order_id | orders.customer_id |
| ---: | ---: |
| 8 | 1 |
| 9 | 1 |

Giờ mở đơn 8 hay đơn 9 đều dẫn về hồ sơ 1 và lấy cùng địa chỉ mới. Tổ chức bảng để giảm lưu lặp không cần thiết và tránh lỗi khi thêm, sửa, xóa là một phần của **chuẩn hóa** (*normalization*). Người thiết kế quyết định giá trị thuộc bảng nào, rồi PostgreSQL thực thi các ràng buộc đã khai báo trên các bảng đó.

Dòng `(1, 1)` của đơn 1 ghi đơn giá 60.00. Sản phẩm 1 có giá niêm yết 75.00 trong bộ dữ liệu. Nếu muốn biết đơn giá được ghi lúc mua, trước khi trừ chiết khấu, bạn sẽ lấy giá ở đâu? `products` giữ giá niêm yết, còn `order_items` giữ đơn giá tại thời điểm mua. Báo cáo về giao dịch dùng 60.00 từ dòng hàng đó.

Đọc schema bên dưới theo các bước vừa làm. Tìm PK ở `customers`, FK ở `orders`, rồi chỉ ra hai phần của PK ở `order_items`. Nếu mã 1 xuất hiện ở hai đơn, bạn sẽ kiểm tra cột nào trước khi kết luận có trùng bản ghi? Sau đó nhìn lại đơn 7. Muốn hiểu cột số nguyên có thể thiếu giá trị khi nào, bài kế tiếp sẽ tách ba câu hỏi về kiểu cột, việc cho phép `NULL` và các quy tắc nghiệp vụ.

<!-- dc:schema tables="customers,orders,products,order_items" -->
