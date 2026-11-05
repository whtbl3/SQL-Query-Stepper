# Các bảng dữ liệu trong khóa học

*4 phút đọc*

Ngày đầu tiên đi làm ở một công ty mới, bạn thường được dẫn đi một vòng: đây là phòng kinh doanh, kia là kho hàng, còn đây là nơi lưu hồ sơ khách hàng. Chưa cần biết làm gì ngay, nhưng biết mọi thứ nằm ở đâu thì sau này làm việc nhanh hơn rất nhiều.

Với SQL cũng vậy. Viết câu lệnh giỏi bắt đầu từ việc **hiểu dữ liệu**. Cùng một câu hỏi "doanh thu tháng này là bao nhiêu", nếu không biết đơn bị hủy được ghi ở đâu hay tiền tính bằng đơn vị gì, bạn có thể viết ra một câu lệnh chạy rất trơn tru nhưng cho con số sai. Bài này là chuyến "dạo một vòng" quanh database mà bạn sẽ dùng trong suốt khóa học.

## Cửa hàng của chúng ta

Database của khóa học mô phỏng một cửa hàng bán thời trang, đồ điện tử và đồ gia dụng, vừa bán tại cửa hàng vừa bán online. Cửa hàng có các phòng ban với nhân viên, có nhà cung cấp, sản phẩm, khách hàng, đơn hàng và đánh giá của khách. Toàn bộ dữ liệu được chia vào 10 bảng:

| Bảng | Chứa gì | Một vài cột đáng chú ý |
|---|---|---|
| `departments` | Phòng ban | `department_name`, `location` |
| `employees` | Nhân viên | `department_id`, `salary`, `hire_date`, `manager_id` |
| `categories` | Danh mục sản phẩm | `category_name`, `parent_id` (danh mục cha) |
| `suppliers` | Nhà cung cấp | `supplier_name`, `city` |
| `products` | Sản phẩm | `category_id`, `supplier_id`, `price`, `stock` |
| `customers` | Khách hàng | `full_name`, `email`, `city`, `joined_date` |
| `orders` | Đơn hàng | `customer_id`, `order_date`, `status`, `total_amount` |
| `order_items` | Từng sản phẩm trong một đơn | `order_id`, `product_id`, `quantity`, `unit_price` |
| `reviews` | Đánh giá sản phẩm | `product_id`, `rating`, `comment` |
| `months` | Lịch các tháng từ 01/2024 đến 12/2025 | `month_start`, `year`, `month`, `quarter` |

Bạn không cần nhớ hết ngay. Mỗi khi gặp một bảng mới trong bài học, hãy quay lại đây xem lại.

## Hai quy ước cần nhớ

**Tiền tính bằng nghìn đồng.** Khi thấy `price = 650`, giá thật của sản phẩm là 650.000 đ. Lương `salary = 15000` nghĩa là 15 triệu đồng một tháng. Quy ước này giúp các con số gọn và dễ tính nhẩm hơn.

**Trạng thái được ghi bằng mã.** Cột `status` của đơn hàng chỉ nhận 4 giá trị:

- `delivered`: đã giao,
- `shipping`: đang giao,
- `pending`: chờ xử lý,
- `cancelled`: đã hủy.

Tương tự, cột `payment_method` có 3 giá trị: `cod` (trả tiền khi nhận hàng), `card` (thẻ) và `bank` (chuyển khoản). Các mã viết bằng chữ thường không dấu, nên khi lọc dữ liệu, bạn phải gõ chính xác như vậy.

## Mỗi dòng có một "số căn cước"

Trong mỗi bảng có một cột mà giá trị **không bao giờ trùng nhau**, dùng để chỉ đúng một dòng: `department_id` của phòng ban, `employee_id` của nhân viên, `product_id` của sản phẩm… Cột đó gọi là **khóa chính** (primary key). Giống như số căn cước của mỗi người: hai người có thể trùng tên, nhưng không bao giờ trùng số căn cước.

Riêng bảng `order_items` dùng **hai** cột `order_id` và `product_id` làm khóa chính: trong một đơn hàng, mỗi sản phẩm chỉ xuất hiện một lần.

## Các bảng nối với nhau thế nào?

![Sơ đồ mười bảng của cửa hàng: mỗi bảng ghi số dòng, khóa chính và khóa ngoại; mũi tên đi từ khóa ngoại tới khóa chính nó trỏ tới, employees và categories trỏ tới chính mình, months đứng riêng vì nối theo ngày](images/basic-02/cac-bang-va-khoa.svg)

Hãy xem vài sản phẩm đầu tiên:

```sql
SELECT * FROM products;
```

**Kết quả:**

| product_id | product_name | category_id | supplier_id | price | stock |
|---|---|---|---|---|---|
| 1 | Áo thun nam basic | 4 | 1 | 150 | 120 |
| 2 | Áo sơ mi nữ | 4 | 5 | 320 | 45 |
| 3 | Áo khoác gió | 4 | 1 | 450 | 30 |
| 4 | Quần jean nam | 5 | 1 | 420 | 60 |
| 5 | Quần short thể thao | 5 | 5 | 180 | 0 |
| 6 | Điện thoại Nova 5 | 6 | 2 | 5990 | 25 |

*… và 14 dòng nữa*

Sản phẩm "Áo thun nam basic" có `category_id` bằng 4. Con số này trỏ tới dòng có `category_id = 4` trong bảng `categories`, tức là danh mục "Áo". Cột chứa giá trị trỏ sang khóa chính của một bảng khác gọi là **khóa ngoại** (foreign key).

Nhờ khóa ngoại, thông tin không bị lặp lại: tên danh mục "Áo" chỉ được ghi đúng một lần trong bảng `categories`, còn mỗi sản phẩm chỉ cần ghi con số 4. Nếu một ngày cửa hàng đổi tên danh mục thành "Áo các loại", bạn chỉ cần sửa một chỗ.

Đây là các mối liên kết chính trong database:

- `employees.department_id` trỏ tới `departments`; `employees.manager_id` trỏ tới chính `employees` (người quản lý cũng là một nhân viên).
- `products.category_id` trỏ tới `categories`; `products.supplier_id` trỏ tới `suppliers`.
- `orders.customer_id` trỏ tới `customers`; `orders.employee_id` trỏ tới nhân viên phụ trách đơn.
- `order_items.order_id` trỏ tới `orders`; `order_items.product_id` trỏ tới `products`.
- `reviews.product_id` trỏ tới `products`; `reviews.customer_id` trỏ tới `customers`.

> **Lưu ý.** Ở khóa Basic, bạn sẽ làm việc với **từng bảng một**. Cách ghép nhiều bảng lại với nhau trong một câu lệnh (JOIN) được dạy ở khóa Intermediate. Nhưng hiểu các mối liên kết ngay từ bây giờ sẽ giúp bạn đọc dữ liệu đúng nghĩa.

## Danh mục cha và danh mục con

Bảng `categories` có một điểm thú vị: cột `parent_id` trỏ tới **chính bảng đó**.

```sql
SELECT * FROM categories;
```

**Kết quả:**

| category_id | category_name | parent_id |
|---|---|---|
| 1 | Thời trang | NULL |
| 2 | Điện tử | NULL |
| 3 | Gia dụng | NULL |
| 4 | Áo | 1 |
| 5 | Quần | 1 |
| 6 | Điện thoại | 2 |
| 7 | Phụ kiện điện tử | 2 |
| 8 | Nhà bếp | 3 |
| 9 | Sách | NULL |

"Áo" và "Quần" có `parent_id = 1`, nghĩa là chúng là danh mục con của "Thời trang". Các danh mục gốc như "Thời trang", "Điện tử", "Gia dụng" có `parent_id` là `NULL`, vì chúng không có danh mục cha. Sản phẩm chỉ được gắn vào danh mục con. Riêng danh mục "Sách" hiện chưa có sản phẩm nào.

## Dữ liệu có "khuyết điểm" thật

Dữ liệu ngoài đời không bao giờ hoàn hảo, và dữ liệu của khóa học cũng vậy, một cách có chủ đích:

- Có những ô **không có giá trị**, hiển thị là `NULL`: nhân viên chưa có số điện thoại, sản phẩm chưa có giá, đơn hàng chưa giao nên chưa có ngày giao.
- Có tên khách hàng được nhập **lộn xộn**: chữ thường hết, chữ hoa hết, thừa khoảng trắng.
- Có khách hàng **chưa từng mua** hàng, sản phẩm **chưa bán được** chiếc nào, phòng ban **chưa có nhân viên**.
- Có những **tháng không có đơn hàng** nào.

Những "khuyết điểm" này là nơi các câu lệnh SQL hay bị sai nhất. Bạn sẽ gặp và xử lý từng trường hợp trong các bài học sau.

## Kết luận

Bạn vừa dạo một vòng quanh database cửa hàng. Những điều cần ghi nhớ:

- database có 10 bảng, mỗi bảng chứa một loại đối tượng;
- tiền tính bằng **nghìn đồng**; trạng thái đơn hàng và phương thức thanh toán được ghi bằng **mã chữ thường**;
- **khóa chính** giúp xác định đúng một dòng; **khóa ngoại** trỏ tới khóa chính của bảng khác để các bảng liên kết với nhau;
- `orders` có một dòng cho mỗi đơn, còn `order_items` có một dòng cho mỗi sản phẩm trong đơn;
- dữ liệu có `NULL`, tên nhập lộn xộn và những "khoảng trống" có chủ đích để bạn luyện tập.

## Quiz

### Câu 1

Muốn biết một sản phẩm thuộc danh mục nào, bạn xem cột nào?

- A. `products.product_name`
- B. `products.category_id`
- C. `categories.parent_id`
- D. `order_items.product_id`

**Đáp án: B.** `category_id` trong `products` là khóa ngoại trỏ tới danh mục của sản phẩm. `parent_id` (C) cho biết danh mục cha của một danh mục.

### Câu 2

Một sản phẩm có `price = 650`. Giá thật của sản phẩm là bao nhiêu?

- A. 650 đ
- B. 6.500 đ
- C. 650.000 đ
- D. 6.500.000 đ

**Đáp án: C.** Tiền trong khóa học tính bằng nghìn đồng: 650 × 1.000 = 650.000 đ.

### Câu 3

Một đơn hàng có `employee_id` là `NULL`. Điều đó có nghĩa là gì?

- A. Đơn bị lỗi, cần xóa
- B. Đơn do nhân viên số 0 phụ trách
- C. Đơn không có nhân viên phụ trách, khách tự đặt online
- D. Đơn đã bị hủy

**Đáp án: C.** `NULL` nghĩa là "không có giá trị". Theo quy ước của cửa hàng, đơn không có nhân viên phụ trách là đơn khách tự đặt online. Việc hủy đơn được ghi ở cột `status`.

### Câu 4

Bảng nào lưu **từng sản phẩm** trong một đơn hàng, kèm số lượng và đơn giá?

- A. `orders`
- B. `products`
- C. `order_items`
- D. `reviews`

**Đáp án: C.** `orders` có một dòng cho mỗi đơn; `order_items` có một dòng cho mỗi sản phẩm nằm trong đơn.

### Câu 5

Bảng `months` lưu mỗi tháng từ 01/2024 đến 12/2025 trên một dòng. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT * FROM months;
```

- A. 12
- B. 24
- C. 25
- D. 2

**Đáp án: B.** Hai năm, mỗi năm 12 tháng, mỗi tháng một dòng.

**Kết quả:**

| month_start | year | month | quarter |
|---|---|---|---|
| 2024-01-01 | 2024 | 1 | 1 |
| 2024-02-01 | 2024 | 2 | 1 |
| 2024-03-01 | 2024 | 3 | 1 |
| 2024-04-01 | 2024 | 4 | 2 |

*… và 20 dòng nữa*

## Thực hành

### Bài 1. Làm quen bảng khách hàng

Hiển thị toàn bộ bảng `customers`. Quan sát cột `full_name` và tìm ít nhất hai tên được nhập **không chuẩn** (sai chữ hoa chữ thường hoặc thừa khoảng trắng).

Gợi ý: so sánh cách viết hoa của các tên với nhau, chú ý các khách số 2, 3, 4, 5. Trong kết quả dưới đây, dấu · biểu thị một khoảng trắng.

**Câu hỏi về kết quả**

Tên nào dưới đây được nhập không chuẩn?

- A. Nguyễn Văn An
- B. trần thị bình
- C. Bùi Thị Hạnh
- D. Dương Thị Lan

**Đáp án: B.**

**Lời giải**

```sql
SELECT * FROM customers;
```

**Kết quả:**

| customer_id | full_name | email | phone | city | joined_date |
|---|---|---|---|---|---|
| 1 | 'Nguyễn·Văn·An' | 'an.nguyen@mail.vn' | '0901234567' | 'Hà·Nội' | 2023-01-15 |
| 2 | 'trần·thị·bình' | NULL | '0912345678' | 'TP.·Hồ·Chí·Minh' | 2023-02-20 |
| 3 | '··Lê·Văn·Cường' | 'cuong.le@mail.vn' | NULL | 'Đà·Nẵng' | 2023-03-05 |
| 4 | 'PHẠM·THỊ·DUNG·' | 'Dung.Pham@Mail.vn' | '0987654321' | 'Hà·Nội' | 2023-04-10 |
| 5 | 'Hoàng··Minh·Đức' | 'duc.hoang@mail.vn' | '0978123456' | 'Cần·Thơ' | 2023-05-12 |
| 6 | 'Vũ·Thị·Em' | 'em.vu@mail.vn' | '0965432187' | 'TP.·Hồ·Chí·Minh' | 2023-06-18 |
| 7 | 'Đỗ·Văn·Giang' | NULL | NULL | 'Hải·Phòng' | 2023-07-22 |
| 8 | 'Bùi·Thị·Hạnh' | 'hanh.bui@mail.vn' | '0934567812' | 'Hà·Nội' | 2023-09-01 |
| 9 | 'Ngô·Quốc·Khánh' | 'khanh.ngo@mail.vn' | '0923456781' | 'Đà·Nẵng' | 2024-01-10 |
| 10 | 'Dương·Thị·Lan' | 'lan.duong@mail.vn' | '0945678123' | 'Nha·Trang' | 2024-03-15 |
| 11 | 'Lý·Văn·Minh' | 'minh.ly@mail.vn' | NULL | 'TP.·Hồ·Chí·Minh' | 2024-05-20 |
| 12 | 'Trương·Thị·Ngân' | 'ngan.truong@mail.vn' | '0956781234' | 'Hà·Nội' | 2024-08-08 |
| 13 | 'Hồ·Văn·Phát' | NULL | '0967812345' | 'Cần·Thơ' | 2025-02-14 |
| 14 | 'Kiều·Thị·Quyên' | 'quyen.kieu@mail.vn' | '0978901234' | 'Nha·Trang' | 2025-06-01 |
| 15 | 'Lâm·Văn·Sơn' | 'son.lam@mail.vn' | '0989012345' | 'Hà·Nội' | 2025-09-09 |

*Dấu · biểu thị một khoảng trắng.*

Các tên không chuẩn là: "trần thị bình" (viết thường hết), "  Lê Văn Cường" (thừa khoảng trắng ở đầu), "PHẠM THỊ DUNG " (viết hoa hết và thừa khoảng trắng ở cuối), "Hoàng  Minh Đức" (hai khoảng trắng ở giữa). Khoảng trắng thừa rất khó thấy bằng mắt; ở bài B25 bạn sẽ học hàm `LENGTH` để phát hiện chúng, và chuẩn hóa tên ở bài B30.

### Bài 2. Làm quen bảng đánh giá

Hiển thị toàn bộ bảng `reviews`. Có bao nhiêu đánh giá, và cột nào có giá trị `NULL`?

Gợi ý: đếm số dòng trong kết quả, rồi nhìn từng cột xem cột nào có ô `NULL`.

**Câu hỏi về kết quả**

Có bao nhiêu đánh giá?

**Đáp án:** 20

Cột nào có giá trị `NULL`?

- A. `rating`
- B. `review_date`
- C. `comment`
- D. `customer_id`

**Đáp án: C.**

**Lời giải**

```sql
SELECT * FROM reviews;
```

**Kết quả:**

| review_id | product_id | customer_id | rating | review_date | comment |
|---|---|---|---|---|---|
| 1 | 1 | 1 | 5 | 2024-01-12 | Vải mát, mặc thoải mái |
| 2 | 1 | 2 | 4 | 2024-05-25 | NULL |
| 3 | 6 | 2 | 5 | 2024-01-30 | Máy chạy mượt |
| 4 | 6 | 4 | 4 | 2024-03-15 | Pin tốt |
| 5 | 6 | 6 | 3 | 2024-11-20 | NULL |
| 6 | 8 | 4 | 4 | 2024-03-18 | Âm thanh ổn |
| 7 | 8 | 7 | 2 | 2024-06-10 | Hay mất kết nối |
| 8 | 8 | 8 | 5 | 2024-11-25 | NULL |
| 9 | 12 | 3 | 5 | 2024-02-10 | Chiên giòn, dễ vệ sinh |
| 10 | 12 | 10 | 4 | 2024-10-05 | NULL |
| 11 | 12 | 1 | 5 | 2025-04-25 | Mua lần hai vẫn hài lòng |
| 12 | 4 | 1 | 3 | 2024-02-20 | Form hơi rộng |
| 13 | 4 | 2 | 4 | 2025-01-15 | NULL |
| 14 | 15 | 6 | 4 | 2024-04-15 | NULL |
| 15 | 15 | 5 | 5 | 2024-12-28 | Xay êm |
| 16 | 7 | 8 | 5 | 2024-06-16 | Camera đẹp |
| 17 | 16 | 9 | 2 | 2025-01-30 | Đeo lâu bị đau tai |
| 18 | 2 | 4 | 4 | 2024-10-20 | NULL |
| 19 | 13 | 3 | 5 | 2024-07-12 | Dao sắc |
| 20 | 17 | 4 | 3 | 2024-03-12 | NULL |

Có **20 đánh giá**. Cột `comment` có nhiều ô `NULL`: đó là những khách chỉ chấm sao mà không viết nhận xét.
