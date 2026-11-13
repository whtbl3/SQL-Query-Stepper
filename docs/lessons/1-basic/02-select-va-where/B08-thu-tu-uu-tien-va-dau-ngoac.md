# Thứ tự ưu tiên và dấu ngoặc

*3 phút đọc*

"Cho tôi các đơn từ tháng 7/2024 thanh toán bằng thẻ hoặc chuyển khoản." Yêu cầu nghe rất rõ ràng. Bạn viết đúng từng chữ ra SQL, chạy, và nhận về một danh sách trông có vẻ hợp lý. Chỉ có điều, trong đó lẫn cả những đơn chuyển khoản của **nửa đầu năm**. Câu lệnh không báo lỗi, con số sai, và có thể không ai phát hiện ra.

Thủ phạm là **thứ tự ưu tiên** của các toán tử logic. Bài này giúp bạn hiểu nó, và chỉ cho bạn một thói quen đơn giản để không bao giờ mắc lỗi này: dùng dấu ngoặc.

## AND được tính trước OR

Hồi tiểu học, bạn đã biết phép nhân được tính trước phép cộng: `2 + 3 × 4` bằng 14 chứ không phải 20. Các toán tử logic trong SQL cũng có thứ tự riêng:

1. `NOT` được tính trước tiên,
2. rồi đến `AND`,
3. cuối cùng mới đến `OR`.

Vì vậy, `a OR b AND c` được hiểu là `a OR (b AND c)`, chứ không phải `(a OR b) AND c`.

## Khi thiếu ngoặc, kết quả sai

Quay lại yêu cầu ở đầu bài: đơn từ tháng 7/2024, thanh toán bằng thẻ (`card`) **hoặc** chuyển khoản (`bank`). Đây là cách viết thiếu ngoặc:

```sql
SELECT order_id, order_date, payment_method
FROM orders
WHERE order_date >= DATE '2024-07-01' AND payment_method = 'card' OR payment_method = 'bank';
```

**Kết quả:**

| order_id | order_date | payment_method |
|---|---|---|
| 3 | 2024-03-02 | bank |
| 7 | 2024-08-03 | bank |
| 8 | 2024-10-21 | card |
| 9 | 2024-11-28 | card |
| 10 | 2024-12-18 | bank |

Vì `AND` được tính trước, hệ thống hiểu câu lệnh là: `(từ tháng 7 AND thẻ) OR chuyển khoản`. Kết quả là **mọi** đơn chuyển khoản, kể cả đơn đặt trước tháng 7, đều lọt vào danh sách: 5 dòng.

Đặt ngoặc quanh phần "hoặc", câu lệnh mới đúng ý:

```sql
SELECT order_id, order_date, payment_method
FROM orders
WHERE order_date >= DATE '2024-07-01' AND (payment_method = 'card' OR payment_method = 'bank');
```

**Kết quả:**

| order_id | order_date | payment_method |
|---|---|---|
| 7 | 2024-08-03 | bank |
| 8 | 2024-10-21 | card |
| 9 | 2024-11-28 | card |
| 10 | 2024-12-18 | bank |

Kết quả đúng có 4 dòng. Chênh lệch 1 dòng chính là đơn chuyển khoản số 3, đặt hồi tháng 3.

## Câu lệnh được xử lý như thế nào?

Hãy xem một ví dụ nhỏ hơn để thấy rõ sự khác biệt: tìm sản phẩm thuộc danh mục Clothing (1) **hoặc** Tops (4), có giá dưới 40.

```sql
SELECT product_name, category_id, price
FROM products
WHERE (category_id = 1 OR category_id = 4) AND price < 40;
```

**Bước 1 – FROM products.** Hệ thống lấy toàn bộ 8 sản phẩm.

**Bước 2 – WHERE.** Điều kiện được kiểm tra trên từng dòng. Bảng dưới so sánh hai cách viết cho 5 sản phẩm thuộc danh mục 1 và 4 (3 sản phẩm còn lại cho kết quả `false` ở cả hai cách, vì chúng không thuộc hai danh mục này):

- cột `with_parens` là `(category_id = 1 OR category_id = 4) AND price < 40`;
- cột `without_parens` là `category_id = 1 OR category_id = 4 AND price < 40`, tức là `category_id = 1 OR (category_id = 4 AND price < 40)`.

**Kết quả:**

| product_id | product_name | category_id | price | with_parens | without_parens |
|---|---|---|---|---|---|
| 1 | Basic T-Shirt | 4 | 15 | true | true |
| 2 | Linen Shirt | 4 | 32 | true | true |
| 3 | Rain Jacket | 1 | 45 | false | true |
| 4 | Denim Jeans | 1 | 42 | false | true |
| 8 | Wool Sweater | 1 | NULL | NULL | true |

Với cách viết không ngoặc, **mọi** sản phẩm thuộc danh mục 1 đều lọt vào, bất kể giá bao nhiêu, vì vế `category_id = 1` đứng một mình trước `OR`. Riêng "Wool Sweater" có giá `NULL`, nên `price < 40` cho kết quả "không biết"; bài B10 sẽ nói kỹ về trường hợp này.

**Bước 3 – SELECT.** Cách viết có ngoặc giữ lại 2 sản phẩm:

**Kết quả:**

| product_name | category_id | price |
|---|---|---|
| Basic T-Shirt | 4 | 15 |
| Linen Shirt | 4 | 32 |

## Thói quen nên có: luôn dùng ngoặc

Khi một điều kiện có cả `AND` lẫn `OR`, hãy **luôn đặt dấu ngoặc**, kể cả khi bạn chắc chắn mình nhớ thứ tự ưu tiên. Dấu ngoặc thừa không làm hại gì, nhưng giúp người đọc, và cả chính bạn vài tháng sau, hiểu ngay ý định của câu lệnh.

Tương tự, khi dùng `NOT` cho một nhóm điều kiện, hãy đặt nhóm đó trong ngoặc: `NOT (status = 'delivered' OR status = 'cancelled')`. Câu này nghĩa là "không phải đã giao, **và** cũng không phải đã hủy".

> **Bạn có biết?** "Không phải (A hoặc B)" tương đương với "không phải A **và** không phải B". Quy tắc này có tên là luật De Morgan. Vì vậy `NOT (status = 'delivered' OR status = 'cancelled')` cũng có thể viết là `status <> 'delivered' AND status <> 'cancelled'`.

## Hai lỗi hay gặp

**Nghĩ rằng hệ thống đọc từ trái sang phải.** `a AND b OR c` không có nghĩa là "a, rồi b hoặc c". Nó là `(a AND b) OR c`.

**Đặt ngoặc sai chỗ.** Câu `WHERE (order_date >= DATE '2024-07-01' AND payment_method = 'card') OR payment_method = 'bank'` có ngoặc, nhưng vẫn sai ý: ngoặc ở đây chỉ làm rõ đúng cách hiểu sai. Ngoặc phải bao quanh **phần "hoặc"** mà bạn muốn được tính trước.

## Kết luận

Thứ tự ưu tiên là nguồn gốc của nhiều kết quả sai "trông có vẻ đúng". Hãy nhớ:

- `NOT` được tính trước, rồi `AND`, cuối cùng là `OR`;
- `a OR b AND c` được hiểu là `a OR (b AND c)`;
- khi điều kiện có cả `AND` và `OR`, luôn dùng dấu ngoặc quanh phần "hoặc";
- `NOT` đặt trước một nhóm điều kiện thì nhóm đó phải nằm trong ngoặc;
- dấu ngoặc thừa không bao giờ làm hại câu lệnh.

## Quiz

### Câu 1

Điều kiện `a OR b AND c` được hiểu là gì?

- A. `(a OR b) AND c`
- B. `a OR (b AND c)`
- C. `(a AND c) OR (b AND c)`
- D. Báo lỗi vì thiếu ngoặc

**Đáp án: B.** `AND` được tính trước `OR`.

### Câu 2

Điều kiện sau giữ những sản phẩm nào trong bảng dưới đây?

| product_name | category_id | price |
|---|---|---|
| Rain Jacket | 1 | 45 |
| Denim Jeans | 1 | 42 |
| Wool Sweater | 1 | NULL |
| Basic T-Shirt | 4 | 15 |
| Linen Shirt | 4 | 32 |

```sql
WHERE category_id = 1 OR category_id = 4 AND price < 40
```

- A. Basic T-Shirt và Linen Shirt
- B. Cả năm sản phẩm
- C. Rain Jacket, Denim Jeans và Wool Sweater
- D. Không sản phẩm nào

**Đáp án: B.** Điều kiện được hiểu là `category_id = 1 OR (category_id = 4 AND price < 40)`: mọi sản phẩm danh mục 1, bất kể giá, cộng hai sản phẩm danh mục 4 giá dưới 40.

### Câu 3

Vẫn bảng ấy, nhưng điều kiện có thêm dấu ngoặc. Điều kiện sau giữ những sản phẩm nào?

| product_name | category_id | price |
|---|---|---|
| Rain Jacket | 1 | 45 |
| Denim Jeans | 1 | 42 |
| Wool Sweater | 1 | NULL |
| Basic T-Shirt | 4 | 15 |
| Linen Shirt | 4 | 32 |

```sql
WHERE (category_id = 1 OR category_id = 4) AND price < 40
```

- A. Basic T-Shirt và Linen Shirt
- B. Cả năm sản phẩm
- C. Rain Jacket, Denim Jeans và Wool Sweater
- D. Không sản phẩm nào

**Đáp án: A.** Giờ điều kiện giá áp dụng cho cả hai danh mục: chỉ Basic T-Shirt và Linen Shirt vừa thuộc danh mục 1 hoặc 4, vừa có giá dưới 40. Wool Sweater giá `NULL` cũng bị loại.

### Câu 4

Điều kiện nào tương đương với `NOT (status = 'delivered' OR status = 'cancelled')`?

- A. `status <> 'delivered' OR status <> 'cancelled'`
- B. `status <> 'delivered' AND status <> 'cancelled'`
- C. `NOT status = 'delivered' OR status = 'cancelled'`
- D. `status = 'shipping'`

**Đáp án: B.** "Không phải (A hoặc B)" là "không phải A và không phải B". A luôn đúng với mọi đơn; C thiếu ngoặc nên `NOT` chỉ áp dụng cho vế đầu; D bỏ sót trạng thái `pending`.

### Câu 5

Bạn cần nhân viên phòng 2 **hoặc** phòng 4, có lương trên 4000. Cách viết nào đúng?

- A. `WHERE department_id = 2 OR department_id = 4 AND salary > 4000`
- B. `WHERE (department_id = 2 OR department_id = 4) AND salary > 4000`
- C. `WHERE department_id = 2 AND department_id = 4 AND salary > 4000`
- D. `WHERE (department_id = 2 OR department_id = 4 AND salary > 4000)`

**Đáp án: B.** Ngoặc phải bao quanh phần "hoặc". A và D cùng được hiểu là "phòng 2, hoặc (phòng 4 và lương trên 4000)"; C luôn rỗng.

## Thực hành

### Bài 1. Nhân viên lương cao ở hai phòng

Tìm nhân viên thuộc phòng Sales (2) **hoặc** Engineering (3) có lương trên 4000. Hiển thị `full_name`, `department_id`, `salary`.

Gợi ý: điều kiện gồm một phần "hoặc" (phòng ban) và một phần "và" (lương). Phần "hoặc" phải nằm trong ngoặc.

**Lời giải**

```sql
SELECT full_name, department_id, salary
FROM employees
WHERE (department_id = 2 OR department_id = 3) AND salary > 4000;
```

Nếu thiếu ngoặc, bạn sẽ nhận 6 dòng, trong đó có cả hai nhân viên phòng Sales lương 3000, vì điều kiện lương chỉ còn áp dụng cho phòng Engineering.

### Bài 2. Đồ điện tử cao cấp còn hàng

Tìm sản phẩm thuộc danh mục Phones (5) hoặc Electronics (2), còn hàng (`stock > 0`) và có giá từ 500 trở lên. Hiển thị `product_name`, `category_id`, `price`, `stock`.

Gợi ý: có ba ý, nhưng chỉ phần danh mục là "hoặc"; hai ý còn lại ghép bằng `AND`.

**Lời giải**

```sql
SELECT product_name, category_id, price, stock
FROM products
WHERE (category_id = 5 OR category_id = 2) AND stock > 0 AND price >= 500;
```

Một điều thú vị: nếu bỏ ngoặc, kết quả với dữ liệu hiện tại **vẫn đúng**, vì chiếc điện thoại duy nhất giá trên 500 cũng còn hàng. Nhưng câu lệnh thiếu ngoặc sẽ sai ngay khi cửa hàng có thêm một chiếc điện thoại hết hàng. Một câu lệnh đúng phải đúng với dữ liệu của ngày mai, không chỉ với dữ liệu hôm nay.
