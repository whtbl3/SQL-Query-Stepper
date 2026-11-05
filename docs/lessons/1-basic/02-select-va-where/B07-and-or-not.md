# AND, OR, NOT

*3 phút đọc*

Câu hỏi ngoài đời hiếm khi chỉ có một điều kiện. "Cho tôi danh sách nhân viên phòng Sales **và** có lương từ 3000 đô la." "Liệt kê khách ở New York **hoặc** Chicago." "Những đơn hàng **không** phải đã giao." Để diễn đạt những câu như vậy, SQL có ba toán tử logic: `AND`, `OR` và `NOT`.

Nghe đơn giản, nhưng ghép điều kiện sai là một trong những lỗi phổ biến nhất của người mới học SQL. Lý do rất đáng sợ: câu lệnh vẫn chạy bình thường, chỉ có kết quả là sai.

## AND: cả hai điều kiện đều đúng

`điều_kiện_1 AND điều_kiện_2` chỉ đúng khi **cả hai** điều kiện cùng đúng. Nhân viên phòng Sales (`department_id = 2`) **và** có lương từ 3000 trở lên:

```sql
SELECT full_name, department_id, salary
FROM employees
WHERE department_id = 2 AND salary >= 3000;
```

**Kết quả:**

| full_name | department_id | salary |
|---|---|---|
| Henry Ford | 2 | 7000 |
| Lucy Grant | 2 | 3000 |
| Ben Ortiz | 2 | 3000 |
| Tom Baker | 2 | 4400 |

Phòng Sales có 5 người, nhưng một người lương 2600 nên bị loại.

## OR: ít nhất một điều kiện đúng

`điều_kiện_1 OR điều_kiện_2` đúng khi **ít nhất một** trong hai điều kiện đúng. Khách hàng ở New York **hoặc** Chicago:

```sql
SELECT full_name, city
FROM customers
WHERE city = 'New York' OR city = 'Chicago';
```

**Kết quả:**

| full_name | city |
|---|---|
| Alice Carter | New York |
| bob martin | Chicago |
| 'DANA·LEE·' | New York |
| Fiona Hall | Chicago |
| Hannah Scott | New York |

> **Lưu ý.** Trong lời nói hằng ngày, ta hay nói "danh sách khách ở New York **và** Chicago". Nhưng trong SQL, đó là `OR`, vì không một khách nào ở cả hai thành phố cùng lúc.

## NOT: đảo ngược điều kiện

`NOT điều_kiện` đúng khi điều kiện **sai**, và ngược lại. Các đơn hàng **không** ở trạng thái đã giao:

```sql
SELECT order_id, status
FROM orders
WHERE NOT status = 'delivered';
```

**Kết quả:**

| order_id | status |
|---|---|
| 6 | cancelled |
| 12 | cancelled |
| 15 | shipping |
| 16 | pending |

`NOT status = 'delivered'` tương đương với `status <> 'delivered'`. Bạn có thể chọn cách viết nào mình thấy dễ đọc hơn.

## Bảng chân trị

Cách `AND`, `OR`, `NOT` kết hợp các giá trị đúng/sai được tóm tắt trong bảng sau:

| A | B | A AND B | A OR B | NOT A |
|---|---|---|---|---|
| TRUE | TRUE | TRUE | TRUE | FALSE |
| TRUE | FALSE | FALSE | TRUE | FALSE |
| FALSE | TRUE | FALSE | TRUE | TRUE |
| FALSE | FALSE | FALSE | FALSE | TRUE |

Khi dữ liệu có `NULL`, có thêm một giá trị thứ ba là "không biết". Bài B10 sẽ bổ sung bảng này cho trường hợp đó.

## Câu lệnh được xử lý như thế nào?

Hãy xem lại câu lệnh tìm nhân viên phòng Sales có lương từ 3000.

**Bước 1 – FROM employees.** Hệ thống lấy toàn bộ 12 nhân viên.

**Bước 2 – WHERE department_id = 2 AND salary >= 3000.** Với từng dòng, hệ thống tính **từng vế** của điều kiện, rồi ghép chúng bằng `AND`. Chỉ những dòng có cột `ca_hai` là `true` mới được giữ.

**Kết quả:**

| employee_id | full_name | department_id | salary | phong_2 | luong_tu_3000 | ca_hai |
|---|---|---|---|---|---|---|
| 1 | Grace Hopper | 1 | 12000 | false | true | false |
| 2 | Henry Ford | 2 | 7000 | true | true | true |
| 3 | Ada Lovelace | 3 | 7600 | false | true | false |
| 4 | Mia Wong | 4 | 6400 | false | true | false |
| 5 | Omar Haddad | 5 | 5000 | false | true | false |
| 6 | Lucy Grant | 2 | 3000 | true | true | true |
| 7 | Ben Ortiz | 2 | 3000 | true | true | true |
| 8 | Tom Baker | 2 | 4400 | true | true | true |
| 9 | Ivy Chen | 2 | 2600 | true | false | false |
| 10 | Sam Patel | 3 | 5600 | false | true | false |
| 11 | Nora Kim | 3 | 4000 | false | true | false |
| 12 | Leo Russo | NULL | 1200 | NULL | false | false |

Hãy để ý nhân viên "Leo Russo": nhân viên này chưa được phân phòng ban (`department_id` là `NULL`), nên vế `phong_2` không phải `true` cũng không phải `false`, mà là `NULL`, nghĩa là "không biết". Dòng này không được giữ. Bài B10 sẽ giải thích quy tắc này.

**Bước 3 – SELECT full_name, department_id, salary.** Còn lại 4 nhân viên với 3 cột cần hiển thị.

## Hai lỗi hay gặp

**Viết tắt điều kiện OR như văn nói.** "Thành phố là New York hoặc Chicago" nghe rất tự nhiên, nên nhiều người viết:

```sql
SELECT full_name, city
FROM customers
WHERE city = 'New York' OR 'Chicago';
```

**Lỗi**

```text
Conversion Error: Could not convert string 'Chicago' to BOOL
```

Hệ thống cố hiểu `'Chicago'` như một giá trị đúng/sai, và báo lỗi vì không thể. Trong SQL, **mỗi vế phải là một điều kiện đầy đủ**: `city = 'New York' OR city = 'Chicago'`. (Ở bài B09, bạn sẽ có một cách viết gọn hơn với `IN`.)

**Dùng AND khi ý là OR.** Câu lệnh dưới đây chạy được, nhưng luôn trả về 0 dòng, vì một khách không thể ở hai thành phố cùng lúc:

```sql
SELECT full_name, city
FROM customers
WHERE city = 'New York' AND city = 'Chicago';
```

**Kết quả:**

| full_name | city |
|---|---|
*(Không có dòng nào)*

| full_name | city |
|---|---|

## Kết luận

Ba toán tử logic giúp bạn diễn đạt những điều kiện phức tạp hơn. Hãy nhớ:

- `AND` đúng khi cả hai vế đều đúng;
- `OR` đúng khi ít nhất một vế đúng; một dòng thỏa cả hai vế vẫn chỉ xuất hiện một lần;
- `NOT` đảo ngược kết quả của điều kiện;
- mỗi vế của `AND`, `OR` phải là một điều kiện đầy đủ;
- "khách ở New York và Chicago" trong lời nói thường là `OR` trong SQL.

## Quiz

### Câu 1

Điều kiện `WHERE department_id = 3 AND salary > 5000` giữ những nhân viên nào trong bảng dưới đây?

| full_name | department_id | salary |
|---|---|---|
| Henry Ford | 2 | 7000 |
| Ada Lovelace | 3 | 7600 |
| Sam Patel | 3 | 5600 |
| Nora Kim | 3 | 4000 |

- A. Chỉ Ada Lovelace
- B. Ada Lovelace và Sam Patel
- C. Ada Lovelace, Sam Patel và Nora Kim
- D. Henry Ford, Ada Lovelace và Sam Patel

**Đáp án: B.** `AND` cần cả hai vế đúng: phòng 3 **và** lương trên 5000. Nora Kim trượt vế sau; Henry Ford lương cao nhưng ở phòng 2 nên trượt vế đầu.

### Câu 2

Điều kiện `WHERE price < 50 OR stock > 70` giữ những sản phẩm nào trong bảng dưới đây?

| product_name | price | stock |
|---|---|---|
| USB-C Cable | 9 | 300 |
| Linen Shirt | 32 | 45 |
| Nova Phone | 599 | 25 |
| Wireless Earbuds | 65 | 80 |

- A. USB-C Cable và Linen Shirt
- B. USB-C Cable, Linen Shirt và Wireless Earbuds
- C. Chỉ USB-C Cable
- D. USB-C Cable, Linen Shirt, Wireless Earbuds, và USB-C Cable thêm một lần nữa vì nó thỏa cả hai vế

**Đáp án: B.** USB-C Cable và Linen Shirt có giá dưới 50, Wireless Earbuds có tồn kho trên 70. USB-C Cable thỏa **cả hai** vế nhưng vẫn chỉ là **một** dòng: `OR` không nhân đôi dòng.

### Câu 3

Điều kiện nào tương đương với `NOT payment_method = 'cod'`?

- A. `payment_method = NOT 'cod'`
- B. `payment_method <> 'cod'`
- C. `payment_method = 'card'`
- D. `NOT payment_method`

**Đáp án: B.** `NOT` đảo kết quả của phép so sánh. C chỉ đúng nếu cửa hàng có hai phương thức thanh toán, nhưng thực tế có ba: `cod`, `card`, `bank`.

### Câu 4

Câu lệnh sau cho kết quả gì?

```sql
SELECT full_name
FROM customers
WHERE city = 'New York' OR 'Chicago';
```

- A. Các khách ở New York và Chicago
- B. Chỉ các khách ở New York
- C. 0 dòng
- D. Thông báo lỗi

**Đáp án: D.** Vế sau của `OR` phải là một điều kiện. `'Chicago'` chỉ là một chuỗi, không thể chuyển thành đúng/sai.

### Câu 5

Yêu cầu "liệt kê đơn hàng thanh toán bằng thẻ hoặc chuyển khoản" nên viết thế nào?

- A. `WHERE payment_method = 'card' AND payment_method = 'bank'`
- B. `WHERE payment_method = 'card' OR payment_method = 'bank'`
- C. `WHERE payment_method = 'card' OR 'bank'`
- D. `WHERE NOT payment_method = 'card'`

**Đáp án: B.** Một đơn chỉ có một phương thức thanh toán, nên A luôn rỗng; C báo lỗi; D lấy cả đơn chuyển khoản lẫn đơn trả khi nhận hàng.

## Thực hành

### Bài 1. Kỹ sư vào làm gần đây

Tìm nhân viên phòng Engineering (`department_id = 3`) vào làm từ ngày 01/01/2019 trở đi. Hiển thị `full_name`, `job_title`, `hire_date`.

Gợi ý: có hai điều kiện và cả hai đều phải đúng; điều kiện ngày viết dạng `hire_date >= DATE '2019-01-01'`.

**Lời giải**

```sql
SELECT full_name, job_title, hire_date
FROM employees
WHERE department_id = 3 AND hire_date >= DATE '2019-01-01';
```

Nếu dùng `OR`, bạn sẽ nhận về 7 dòng, gồm cả nhân viên phòng khác vào làm từ năm 2019 và kỹ sư vào làm trước năm 2019.

### Bài 2. Đơn hàng chưa giao xong

Liệt kê các đơn hàng đang giao (`shipping`) hoặc chờ xử lý (`pending`): `order_id`, `customer_id`, `order_date`, `status`.

Gợi ý: một đơn chỉ có một trạng thái, nên cần "hoặc"; mỗi vế là một điều kiện đầy đủ trên cột `status`.

**Lời giải**

```sql
SELECT order_id, customer_id, order_date, status
FROM orders
WHERE status = 'shipping' OR status = 'pending';
```

Có 2 đơn. Viết `NOT (status = 'delivered' OR status = 'cancelled')` cũng cho cùng kết quả; dấu ngoặc trong cách viết đó quan trọng thế nào, bạn sẽ thấy ở bài tiếp theo.
