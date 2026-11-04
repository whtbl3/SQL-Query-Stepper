# Thứ tự ưu tiên và dấu ngoặc

*3 phút đọc*

"Cho tôi các đơn năm 2025 thanh toán bằng thẻ hoặc chuyển khoản." Yêu cầu nghe rất rõ ràng. Bạn viết đúng từng chữ ra SQL, chạy, và nhận về một danh sách trông có vẻ hợp lý. Chỉ có điều, trong đó lẫn cả những đơn chuyển khoản của **năm 2024**. Câu lệnh không báo lỗi, con số sai, và có thể không ai phát hiện ra.

Thủ phạm là **thứ tự ưu tiên** của các toán tử logic. Bài này giúp bạn hiểu nó, và chỉ cho bạn một thói quen đơn giản để không bao giờ mắc lỗi này: dùng dấu ngoặc.

## AND được tính trước OR

Hồi tiểu học, bạn đã biết phép nhân được tính trước phép cộng: `2 + 3 × 4` bằng 14 chứ không phải 20. Các toán tử logic trong SQL cũng có thứ tự riêng:

1. `NOT` được tính trước tiên,
2. rồi đến `AND`,
3. cuối cùng mới đến `OR`.

Vì vậy, `a OR b AND c` được hiểu là `a OR (b AND c)`, chứ không phải `(a OR b) AND c`.

## Khi thiếu ngoặc, kết quả sai

Quay lại yêu cầu ở đầu bài: đơn năm 2025, thanh toán bằng thẻ (`card`) **hoặc** chuyển khoản (`bank`). Đây là cách viết thiếu ngoặc:

```sql
SELECT order_id, order_date, payment_method
FROM orders
WHERE order_date >= DATE '2025-01-01' AND payment_method = 'card' OR payment_method = 'bank';
```

**Kết quả:**

| order_id | order_date | payment_method |
|---|---|---|
| 3 | 2024-02-02 | bank |
| 8 | 2024-05-15 | bank |
| 13 | 2024-09-06 | bank |
| 18 | 2024-12-20 | bank |
| 19 | 2025-01-08 | card |

*… và 13 dòng nữa*

Vì `AND` được tính trước, hệ thống hiểu câu lệnh là: `(năm 2025 AND thẻ) OR chuyển khoản`. Kết quả là **mọi** đơn chuyển khoản, kể cả của năm 2024, đều lọt vào danh sách: 18 dòng.

Đặt ngoặc quanh phần "hoặc", câu lệnh mới đúng ý:

```sql
SELECT order_id, order_date, payment_method
FROM orders
WHERE order_date >= DATE '2025-01-01' AND (payment_method = 'card' OR payment_method = 'bank');
```

**Kết quả:**

| order_id | order_date | payment_method |
|---|---|---|
| 19 | 2025-01-08 | card |
| 21 | 2025-02-10 | card |
| 23 | 2025-04-18 | card |
| 24 | 2025-05-06 | bank |
| 25 | 2025-05-30 | card |

*… và 9 dòng nữa*

Kết quả đúng có 14 dòng. Chênh lệch 4 dòng chính là 4 đơn chuyển khoản của năm 2024.

## Câu lệnh được xử lý như thế nào?

Hãy xem một ví dụ nhỏ hơn để thấy rõ sự khác biệt: tìm sản phẩm thuộc danh mục Áo (4) **hoặc** Quần (5), có giá dưới 300.

```sql
SELECT product_name, category_id, price
FROM products
WHERE (category_id = 4 OR category_id = 5) AND price < 300;
```

**Bước 1 – FROM products.** Hệ thống lấy toàn bộ 20 sản phẩm.

**Bước 2 – WHERE.** Điều kiện được kiểm tra trên từng dòng. Bảng dưới so sánh hai cách viết cho 6 sản phẩm thuộc danh mục 4 và 5 (14 sản phẩm còn lại cho kết quả `false` ở cả hai cách, vì chúng không thuộc hai danh mục này):

- cột `co_ngoac` là `(category_id = 4 OR category_id = 5) AND price < 300`;
- cột `khong_ngoac` là `category_id = 4 OR category_id = 5 AND price < 300`, tức là `category_id = 4 OR (category_id = 5 AND price < 300)`.

**Kết quả:**

| product_id | product_name | category_id | price | co_ngoac | khong_ngoac |
|---|---|---|---|---|---|
| 1 | Áo thun nam basic | 4 | 150 | true | true |
| 2 | Áo sơ mi nữ | 4 | 320 | false | true |
| 3 | Áo khoác gió | 4 | 450 | false | true |
| 4 | Quần jean nam | 5 | 420 | false | false |
| 5 | Quần short thể thao | 5 | 180 | true | true |
| 18 | Áo len cổ lọ | 4 | NULL | NULL | true |

Với cách viết không ngoặc, **mọi** sản phẩm thuộc danh mục 4 đều lọt vào, bất kể giá bao nhiêu, vì vế `category_id = 4` đứng một mình trước `OR`. Riêng "Áo len cổ lọ" có giá `NULL`, nên `price < 300` cho kết quả "không biết"; bài B10 sẽ nói kỹ về trường hợp này.

**Bước 3 – SELECT.** Cách viết có ngoặc giữ lại 2 sản phẩm:

**Kết quả:**

| product_name | category_id | price |
|---|---|---|
| Áo thun nam basic | 4 | 150 |
| Quần short thể thao | 5 | 180 |

## Thói quen nên có: luôn dùng ngoặc

Khi một điều kiện có cả `AND` lẫn `OR`, hãy **luôn đặt dấu ngoặc**, kể cả khi bạn chắc chắn mình nhớ thứ tự ưu tiên. Dấu ngoặc thừa không làm hại gì, nhưng giúp người đọc, và cả chính bạn vài tháng sau, hiểu ngay ý định của câu lệnh.

Tương tự, khi dùng `NOT` cho một nhóm điều kiện, hãy đặt nhóm đó trong ngoặc: `NOT (status = 'delivered' OR status = 'cancelled')`. Câu này nghĩa là "không phải đã giao, **và** cũng không phải đã hủy".

> **Bạn có biết?** "Không phải (A hoặc B)" tương đương với "không phải A **và** không phải B". Quy tắc này có tên là luật De Morgan. Vì vậy `NOT (status = 'delivered' OR status = 'cancelled')` cũng có thể viết là `status <> 'delivered' AND status <> 'cancelled'`.

## Hai lỗi hay gặp

**Nghĩ rằng hệ thống đọc từ trái sang phải.** `a AND b OR c` không có nghĩa là "a, rồi b hoặc c". Nó là `(a AND b) OR c`.

**Đặt ngoặc sai chỗ.** Câu `WHERE (order_date >= DATE '2025-01-01' AND payment_method = 'card') OR payment_method = 'bank'` có ngoặc, nhưng vẫn sai ý: ngoặc ở đây chỉ làm rõ đúng cách hiểu sai. Ngoặc phải bao quanh **phần "hoặc"** mà bạn muốn được tính trước.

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

Danh mục 4 có 4 sản phẩm (giá 150, 320, 450 và `NULL`); danh mục 5 có 2 sản phẩm (giá 420 và 180). Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT product_name
FROM products
WHERE category_id = 4 OR category_id = 5 AND price < 300;
```

- A. 2
- B. 3
- C. 5
- D. 6

**Đáp án: C.** Câu lệnh được hiểu là `category_id = 4 OR (category_id = 5 AND price < 300)`: cả 4 sản phẩm danh mục 4, cộng 1 sản phẩm danh mục 5 có giá 180.

**Kết quả:**

| product_name |
|---|
| Áo thun nam basic |
| Áo sơ mi nữ |
| Áo khoác gió |
| Quần short thể thao |
| Áo len cổ lọ |

### Câu 3

Vẫn dữ liệu như Câu 2, nhưng có thêm dấu ngoặc. Câu lệnh trả về bao nhiêu dòng?

```sql
SELECT product_name
FROM products
WHERE (category_id = 4 OR category_id = 5) AND price < 300;
```

- A. 2
- B. 3
- C. 5
- D. 6

**Đáp án: A.** Chỉ hai sản phẩm giá 150 và 180 vừa thuộc danh mục 4 hoặc 5, vừa có giá dưới 300.

**Kết quả:**

| product_name |
|---|
| Áo thun nam basic |
| Quần short thể thao |

### Câu 4

Điều kiện nào tương đương với `NOT (status = 'delivered' OR status = 'cancelled')`?

- A. `status <> 'delivered' OR status <> 'cancelled'`
- B. `status <> 'delivered' AND status <> 'cancelled'`
- C. `NOT status = 'delivered' OR status = 'cancelled'`
- D. `status = 'shipping'`

**Đáp án: B.** "Không phải (A hoặc B)" là "không phải A và không phải B". A luôn đúng với mọi đơn; C thiếu ngoặc nên `NOT` chỉ áp dụng cho vế đầu; D bỏ sót trạng thái `pending`.

### Câu 5

Bạn cần nhân viên phòng 2 **hoặc** phòng 4, có lương trên 16000. Cách viết nào đúng?

- A. `WHERE department_id = 2 OR department_id = 4 AND salary > 16000`
- B. `WHERE (department_id = 2 OR department_id = 4) AND salary > 16000`
- C. `WHERE department_id = 2 AND department_id = 4 AND salary > 16000`
- D. `WHERE (department_id = 2 OR department_id = 4 AND salary > 16000)`

**Đáp án: B.** Ngoặc phải bao quanh phần "hoặc". A và D cùng được hiểu là "phòng 2, hoặc (phòng 4 và lương trên 16000)"; C luôn rỗng.

## Thực hành

### Bài 1. Nhân viên lương cao ở hai phòng

Tìm nhân viên thuộc phòng Kinh doanh (2) **hoặc** Marketing (4) có lương trên 16000. Hiển thị `full_name`, `department_id`, `salary`.

Gợi ý: điều kiện gồm một phần "hoặc" (phòng ban) và một phần "và" (lương). Phần "hoặc" phải nằm trong ngoặc.

**Lời giải**

```sql
SELECT full_name, department_id, salary
FROM employees
WHERE (department_id = 2 OR department_id = 4) AND salary > 16000;
```

**Kết quả:**

| full_name | department_id | salary |
|---|---|---|
| Trần Thu Hà | 2 | 35000 |
| Phạm Ngọc Lan | 4 | 32000 |
| Hoàng Anh Tuấn | 2 | 22000 |
| Phan Gia Bảo | 4 | 18000 |
| Mai Thùy Linh | 4 | 17000 |

Nếu thiếu ngoặc, bạn sẽ nhận 8 dòng, trong đó có cả những nhân viên phòng Kinh doanh lương 13000 và 15000, vì điều kiện lương chỉ còn áp dụng cho phòng Marketing.

### Bài 2. Điện thoại và phụ kiện cao cấp còn hàng

Tìm sản phẩm thuộc danh mục Điện thoại (6) hoặc Phụ kiện điện tử (7), còn hàng (`stock > 0`) và có giá từ 500 trở lên. Hiển thị `product_name`, `category_id`, `price`, `stock`.

Gợi ý: có ba ý, nhưng chỉ phần danh mục là "hoặc"; hai ý còn lại ghép bằng `AND`.

**Lời giải**

```sql
SELECT product_name, category_id, price, stock
FROM products
WHERE (category_id = 6 OR category_id = 7) AND stock > 0 AND price >= 500;
```

**Kết quả:**

| product_name | category_id | price | stock |
|---|---|---|---|
| Điện thoại Nova 5 | 6 | 5990 | 25 |
| Điện thoại Nova 5 Pro | 6 | 8990 | 10 |
| Tai nghe Bluetooth Q2 | 7 | 650 | 80 |
| Tai nghe chụp tai Studio | 7 | 1290 | 12 |
| Đồng hồ thông minh Fit | 7 | 2490 | 18 |

Một điều thú vị: nếu bỏ ngoặc, kết quả với dữ liệu hiện tại **vẫn đúng**, vì cả hai điện thoại đều còn hàng và giá trên 500. Nhưng câu lệnh thiếu ngoặc sẽ sai ngay khi cửa hàng có một chiếc điện thoại hết hàng. Một câu lệnh đúng phải đúng với dữ liệu của ngày mai, không chỉ với dữ liệu hôm nay.
