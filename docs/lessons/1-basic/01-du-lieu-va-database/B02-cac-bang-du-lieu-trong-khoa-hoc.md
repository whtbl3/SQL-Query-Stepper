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
| `months` | Lịch các tháng từ 01/2024 đến 12/2024 | `month_start`, `year`, `month`, `quarter` |

Bạn không cần nhớ hết ngay. Mỗi khi gặp một bảng mới trong bài học, hãy quay lại đây xem lại.

## Hai quy ước cần nhớ

**Tiền tính bằng đô la Mỹ.** Khi thấy `price = 45`, sản phẩm có giá 45 đô la. Lương `salary = 7000` nghĩa là 7.000 đô la một tháng. Các số tiền đều là số nguyên, không có phần cent, nên gọn và dễ tính nhẩm.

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

Hãy xem bảng sản phẩm:

```sql
SELECT * FROM products;
```

**Kết quả:**

| product_id | product_name | category_id | supplier_id | price | stock |
|---|---|---|---|---|---|
| 1 | Basic T-Shirt | 4 | 1 | 15 | 120 |
| 2 | Linen Shirt | 4 | 4 | 32 | 45 |
| 3 | Rain Jacket | 1 | 1 | 45 | 0 |
| 4 | Denim Jeans | 1 | 1 | 42 | 60 |
| 5 | Nova Phone | 5 | 2 | 599 | 25 |
| 6 | Phone Case | 2 | 3 | 12 | 200 |
| 7 | USB-C Cable | 2 | NULL | 9 | 300 |
| 8 | Wool Sweater | 1 | 1 | NULL | 50 |

Sản phẩm "Basic T-Shirt" có `category_id` bằng 4. Con số này trỏ tới dòng có `category_id = 4` trong bảng `categories`, tức là danh mục "Tops". Cột chứa giá trị trỏ sang khóa chính của một bảng khác gọi là **khóa ngoại** (foreign key).

Nhờ khóa ngoại, thông tin không bị lặp lại: tên danh mục "Tops" chỉ được ghi đúng một lần trong bảng `categories`, còn mỗi sản phẩm chỉ cần ghi con số 4. Nếu một ngày cửa hàng đổi tên danh mục thành "Shirts & Tops", bạn chỉ cần sửa một chỗ.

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
| 1 | Clothing | NULL |
| 2 | Electronics | NULL |
| 3 | Home | NULL |
| 4 | Tops | 1 |
| 5 | Phones | 2 |

"Tops" có `parent_id = 1`, nghĩa là nó là danh mục con của "Clothing"; "Phones" là danh mục con của "Electronics". Các danh mục gốc "Clothing", "Electronics", "Home" có `parent_id` là `NULL`, vì chúng không có danh mục cha. Sản phẩm có thể gắn vào danh mục gốc hoặc danh mục con: "Rain Jacket" nằm thẳng trong "Clothing", còn "Basic T-Shirt" nằm trong "Tops".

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
- tiền tính bằng **đô la Mỹ**; trạng thái đơn hàng và phương thức thanh toán được ghi bằng **mã chữ thường**;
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

Một sản phẩm có `price = 45`. Giá thật của sản phẩm là bao nhiêu?

- A. 45 đô la
- B. 45 cent
- C. 4.500 đô la
- D. 45.000 đồng

**Đáp án: A.** Tiền trong khóa học tính bằng đô la Mỹ, ghi bằng số nguyên: `price = 45` là 45 đô la.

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

Bảng `months` lưu mỗi tháng từ 01/2024 đến 12/2024 trên một dòng. Bảng có bao nhiêu dòng?

- A. 12
- B. 24
- C. 25
- D. 2

**Đáp án: A.** Một năm có 12 tháng, mỗi tháng một dòng.

## Thực hành

### Bài 1. Làm quen bảng khách hàng

Hiển thị toàn bộ bảng `customers`.

**Lời giải**

```sql
SELECT * FROM customers;
```

Cột `full_name` có bốn tên được nhập không chuẩn: "bob martin" (viết thường hết), "  Carol White" (thừa khoảng trắng ở đầu), "DANA LEE " (viết hoa hết và thừa khoảng trắng ở cuối), "Evan  Brooks" (hai khoảng trắng ở giữa). Khoảng trắng thừa rất khó thấy bằng mắt; ở bài B25 bạn sẽ học hàm `LENGTH` để phát hiện chúng, và chuẩn hóa tên ở bài B30.

### Bài 2. Làm quen bảng đánh giá

Hiển thị toàn bộ bảng `reviews`.

**Lời giải**

```sql
SELECT * FROM reviews;
```

Có **5 đánh giá**. Cột `comment` có hai ô `NULL`: đó là những khách chỉ chấm sao mà không viết nhận xét.
