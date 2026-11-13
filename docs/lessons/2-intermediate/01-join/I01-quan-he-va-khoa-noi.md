# Quan hệ một–nhiều, nhiều–nhiều; khóa nối

*3 phút đọc*

Ở khóa Basic, nếu ai đó hỏi "đơn hàng số 5 là của khách nào, khách đó tên gì?", bạn phải chạy hai câu lệnh: một câu tìm `customer_id` trong bảng `orders`, rồi một câu nữa tìm tên trong bảng `customers`. Với một đơn hàng thì còn được. Nhưng hầu hết câu hỏi thực tế, như "doanh thu theo **danh mục sản phẩm**" hay "đơn hàng của các khách ở **Hà Nội**", đều cần thông tin từ nhiều bảng cùng lúc.

Khóa Intermediate mở đầu bằng việc giải quyết chính vấn đề đó: kết hợp nhiều bảng trong một câu lệnh. Nhưng trước khi học cách nối bảng, bạn cần hiểu các bảng **liên quan** với nhau như thế nào.

## Vì sao dữ liệu được tách thành nhiều bảng?

Hãy thử tưởng tượng mỗi dòng đơn hàng ghi luôn cả tên, email và thành phố của khách. Khách số 1 có 5 đơn, nên tên và email của họ bị lặp lại 5 lần. Một ngày, khách đổi email: bạn phải sửa đúng 5 chỗ. Sót một chỗ thôi là dữ liệu tự mâu thuẫn, và không ai biết email nào mới là email đúng.

Tách thông tin khách hàng ra bảng `customers`, còn mỗi đơn hàng chỉ lưu `customer_id`, giúp mỗi sự thật được lưu **đúng một lần**. Đổi email chỉ cần sửa một chỗ. Đó là lý do database được thiết kế thành nhiều bảng nhỏ liên kết với nhau, chứ không phải một bảng khổng lồ chứa tất cả.

## Quan hệ một–nhiều

Đây là kiểu quan hệ phổ biến nhất: một dòng ở bảng A ứng với **nhiều** dòng ở bảng B, nhưng mỗi dòng ở B chỉ ứng với **một** dòng ở A. Một khách có nhiều đơn hàng, nhưng mỗi đơn chỉ thuộc về một khách.

| Phía "một" | Phía "nhiều" | Khóa nối |
|---|---|---|
| `customers` | `orders` | `orders.customer_id = customers.customer_id` |
| `departments` | `employees` | `employees.department_id = departments.department_id` |
| `categories` | `products` | `products.category_id = categories.category_id` |
| `suppliers` | `products` | `products.supplier_id = suppliers.supplier_id` |

> **Lưu ý.** Khóa ngoại luôn nằm ở **phía "nhiều"**. Mỗi đơn hàng ghi mình thuộc về khách nào; khách hàng thì không ghi danh sách đơn hàng của mình.

Bạn có thể thấy rõ phía "nhiều" của quan hệ khách hàng – đơn hàng: có những khách đặt tới 4, 5 đơn.

```sql
SELECT customer_id, COUNT(*) AS so_don
FROM orders
GROUP BY customer_id
ORDER BY so_don DESC, customer_id
LIMIT 5;
```

**Kết quả:**

| customer_id | so_don |
|---|---|
| 1 | 5 |
| 2 | 4 |
| 3 | 4 |
| 4 | 4 |
| 6 | 4 |

## Quan hệ nhiều–nhiều

![Bên trái: một khách hàng nối với ba đơn hàng. Bên phải: đơn 5 và đơn 26 nối với các sản phẩm 8, 13, 14 qua bảng order_items, mỗi dòng order_items là một đường nối](images/intermediate-01/mot-nhieu-nhieu-nhieu.svg)

Một đơn hàng có **nhiều** sản phẩm, và một sản phẩm lại nằm trong **nhiều** đơn hàng. Quan hệ này không thể lưu bằng một khóa ngoại đơn lẻ: nếu bảng `orders` có cột `product_id`, mỗi đơn chỉ chứa được một sản phẩm.

Cách giải quyết là một **bảng trung gian**, ở đây là `order_items`. Mỗi dòng của `order_items` nối một đơn hàng với một sản phẩm, và có hai khóa ngoại: `order_id` và `product_id`. Ví dụ, sản phẩm 8 nằm trong những đơn sau:

```sql
SELECT order_id, product_id, quantity
FROM order_items
WHERE product_id = 8
ORDER BY order_id;
```

**Kết quả:**

| order_id | product_id | quantity |
|---|---|---|
| 5 | 8 | 2 |
| 9 | 8 | 1 |
| 17 | 8 | 1 |
| 25 | 8 | 1 |
| 32 | 8 | 1 |

## Quan hệ với chính nó

Có những bảng liên kết với **chính nó**. `employees.manager_id` trỏ tới `employees.employee_id`, vì người quản lý cũng là một nhân viên. Tương tự, `categories.parent_id` trỏ tới danh mục cha nằm trong chính bảng `categories`. Bạn sẽ học cách nối một bảng với chính nó ở bài I07.

## Khóa nối

Khi nối hai bảng, bạn phải chỉ ra **cặp cột có cùng ý nghĩa**, thường là khóa ngoại ở bảng này và khóa chính ở bảng kia. Cặp cột đó gọi là **khóa nối**.

Tên cột giống nhau, như `customer_id` ở cả hai bảng, là một gợi ý tốt. Nhưng điều quyết định là **ý nghĩa**, không phải tên: `employees.manager_id` nối với `employees.employee_id` dù hai cột mang hai tên khác nhau. Ngược lại, nối `orders.order_id` với `customers.customer_id` chỉ vì cả hai đều là "id" là hoàn toàn vô nghĩa, dù hệ thống vẫn chạy và trả về kết quả.

## Câu lệnh được xử lý như thế nào?

Hãy xem phía "nhiều" của quan hệ đơn hàng – sản phẩm qua hai đơn hàng cụ thể:

```sql
SELECT order_id, COUNT(*) AS so_san_pham, SUM(quantity) AS so_chiec
FROM order_items
WHERE order_id IN (1, 5)
GROUP BY order_id
ORDER BY order_id;
```

**Bước 1 – FROM order_items, WHERE order_id IN (1, 5).** Đơn 1 có 2 dòng hàng, đơn 5 có 5 dòng hàng: một đơn, nhiều sản phẩm.

**Kết quả:**

| order_id | product_id | quantity |
|---|---|---|
| 1 | 1 | 2 |
| 1 | 5 | 1 |
| 5 | 6 | 1 |
| 5 | 8 | 2 |
| 5 | 10 | 1 |
| 5 | 11 | 3 |
| 5 | 17 | 2 |

**Bước 2 – GROUP BY order_id, rồi SELECT.** Mỗi đơn là một nhóm, cho ra số loại sản phẩm và tổng số chiếc:

**Kết quả:**

| order_id | so_san_pham | so_chiec |
|---|---|---|
| 1 | 2 | 3 |
| 5 | 5 | 9 |

Để biết **tên** của các sản phẩm này, bạn cần ghép `order_items` với `products` qua khóa nối `order_items.product_id = products.product_id`. Đó chính là việc của bài tiếp theo.

## Kết luận

Hiểu quan hệ giữa các bảng là nền tảng của mọi phép nối:

- dữ liệu được tách thành nhiều bảng để mỗi sự thật chỉ được lưu một lần;
- quan hệ một–nhiều là phổ biến nhất, và khóa ngoại luôn nằm ở phía "nhiều";
- quan hệ nhiều–nhiều được lưu qua một bảng trung gian, như `order_items`;
- một bảng có thể liên kết với chính nó, như `employees.manager_id`;
- khóa nối là cặp cột có cùng ý nghĩa, không chỉ là cùng tên.

## Quiz

### Câu 1

Quan hệ giữa `customers` và `orders` là gì?

- A. Một–một
- B. Một–nhiều: một khách có nhiều đơn hàng
- C. Nhiều–nhiều
- D. Không có quan hệ

**Đáp án: B.** Mỗi đơn thuộc về đúng một khách, qua cột `orders.customer_id`; một khách có thể có nhiều đơn.

### Câu 2

Khóa ngoại của quan hệ "phòng ban – nhân viên" nằm ở bảng nào?

- A. `departments`
- B. `employees`
- C. Cả hai bảng
- D. Một bảng trung gian

**Đáp án: B.** Khóa ngoại nằm ở phía "nhiều": mỗi nhân viên ghi `department_id` của phòng mình.

### Câu 3

Quan hệ nhiều–nhiều giữa `orders` và `products` được lưu như thế nào?

- A. Bằng cột `product_id` trong bảng `orders`
- B. Bằng cột `order_id` trong bảng `products`
- C. Bằng bảng trung gian `order_items`, có cả `order_id` và `product_id`
- D. Không lưu được trong database

**Đáp án: C.** Cách A chỉ lưu được một sản phẩm cho mỗi đơn; cách B chỉ lưu được một đơn cho mỗi sản phẩm. Bảng trung gian lưu được mọi cặp.

### Câu 4

Sản phẩm 8 xuất hiện trong 5 dòng hàng, mỗi dòng thuộc một đơn khác nhau. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(DISTINCT order_id) AS so_don
FROM order_items
WHERE product_id = 8;
```

- A. 1
- B. 5
- C. 6
- D. 38

**Đáp án: B.** Có 5 đơn khác nhau chứa sản phẩm 8. Số 6 là tổng số chiếc bán ra, vì có một đơn mua 2 chiếc.

**Kết quả:**

| so_don |
|---|
| 5 |

### Câu 5

Vì sao không nên lưu tên và email của khách hàng trực tiếp trong mỗi dòng của bảng `orders`?

- A. Vì bảng `orders` không có chỗ cho cột chuỗi
- B. Vì thông tin sẽ bị lặp lại ở nhiều đơn, và khi cần sửa, rất dễ sửa sót gây mâu thuẫn
- C. Vì làm vậy thì không đếm được số đơn
- D. Vì SQL không cho phép

**Đáp án: B.** Tách thông tin khách hàng ra bảng riêng giúp mỗi sự thật chỉ được lưu một lần.

## Thực hành

### Bài 1. Đơn hàng của một khách

Liệt kê các đơn hàng của khách số 1: `order_id`, `order_date`, `status`, `total_amount`, sắp theo ngày đặt.

Gợi ý: đơn hàng là phía "nhiều" của quan hệ khách – đơn; lọc bảng `orders` theo khóa ngoại `customer_id`.

**Lời giải**

```sql
SELECT order_id, order_date, status, total_amount
FROM orders
WHERE customer_id = 1
ORDER BY order_date;
```

**Kết quả:**

| order_id | order_date | status | total_amount |
|---|---|---|---|
| 1 | 2024-01-05 | delivered | 480 |
| 4 | 2024-02-14 | delivered | 740 |
| 13 | 2024-09-06 | delivered | 840 |
| 23 | 2025-04-18 | delivered | 1890 |
| 32 | 2025-11-11 | delivered | 1940 |

Khách số 1 có 5 đơn hàng. Cẩn thận đừng nhầm với `order_id = 1`: đó là **đơn** số 1, không phải các đơn của **khách** số 1.

### Bài 2. Đơn hàng nhiều sản phẩm nhất

Tìm 3 đơn có nhiều **loại sản phẩm** nhất: `order_id`, `so_san_pham`, `so_chiec`. Sắp `so_san_pham` giảm dần; bằng nhau thì theo `order_id`.

Gợi ý: mỗi dòng của `order_items` là một loại sản phẩm trong đơn; nhóm theo `order_id`, dùng `COUNT(*)` cho số loại và `SUM(quantity)` cho số chiếc.

**Lời giải**

```sql
SELECT order_id, COUNT(*) AS so_san_pham, SUM(quantity) AS so_chiec
FROM order_items
GROUP BY order_id
ORDER BY so_san_pham DESC, order_id
LIMIT 3;
```

**Kết quả:**

| order_id | so_san_pham | so_chiec |
|---|---|---|
| 5 | 5 | 9 |
| 26 | 3 | 3 |
| 1 | 2 | 3 |

Đơn 5 dẫn đầu với 5 loại sản phẩm. Bảng `orders` không trả lời được câu hỏi này, vì nó chỉ có một dòng cho mỗi đơn.

### Bài 3. Sản phẩm xuất hiện trong những đơn nào

Sản phẩm 12 (Nồi chiên không dầu) nằm trong những đơn nào, và mỗi đơn mua bao nhiêu chiếc? Hiển thị `order_id`, `quantity`, `unit_price`, sắp theo `order_id`.

Gợi ý: bảng trung gian `order_items` lưu các cặp (đơn, sản phẩm); lọc theo `product_id`.

**Lời giải**

```sql
SELECT order_id, quantity, unit_price
FROM order_items
WHERE product_id = 12
ORDER BY order_id;
```

**Kết quả:**

| order_id | quantity | unit_price |
|---|---|---|
| 3 | 1 | 1890 |
| 14 | 1 | 1890 |
| 23 | 1 | 1890 |
| 33 | 1 | 1890 |

Nồi chiên không dầu nằm trong 4 đơn hàng. Bảng `products` chỉ mô tả sản phẩm; thông tin "sản phẩm nằm trong đơn nào" luôn nằm ở bảng trung gian.
