# Quiz: SELECT & WHERE

Bạn vừa đi qua bảy bài học đầu tiên về `SELECT` và `WHERE`: chọn cột, tính toán và đặt tên cột, lọc dòng bằng các phép so sánh, ghép điều kiện bằng `AND`, `OR`, `NOT`, dùng dấu ngoặc, các toán tử `IN`, `BETWEEN`, `LIKE`, và cuối cùng là `NULL`. Bài quiz này gom lại toàn bộ câu hỏi của chương để bạn ôn tập, rồi kết thúc bằng vài câu hỏi tổng hợp, mỗi câu cần đến kiến thức của nhiều bài cùng lúc.

## Ôn lại quiz của từng bài

### B04 · SELECT: lấy cột và dòng

#### Câu 1

Câu lệnh sau lấy ra những gì?

```sql
SELECT product_name, price
FROM products;
```

- A. Cột `product_name` và `price` của mọi sản phẩm
- B. Cột `product_name` và `price` của sản phẩm đầu tiên
- C. Mọi cột, nhưng chỉ những sản phẩm đã có giá
- D. Báo lỗi vì thiếu `WHERE`

**Đáp án: A.** `SELECT` chọn cột; không có `WHERE` nên mọi dòng của bảng đều được giữ lại.

#### Câu 2

Câu lệnh sau trả về gì?

```sql
SELECT full_name job_title
FROM employees;
```

- A. Hai cột `full_name` và `job_title`
- B. Một cột tên `job_title`, chứa họ tên nhân viên
- C. Báo lỗi cú pháp
- D. Một cột tên `full_name`, chứa chức danh

**Đáp án: B.** Thiếu dấu phẩy nên `job_title` trở thành tên mới của cột `full_name`.

#### Câu 3

Vì sao trong truy vấn dùng lâu dài nên liệt kê cột cụ thể thay vì dùng `SELECT *`?

- A. Vì `SELECT *` đôi khi trả về thiếu dòng
- B. Vì liệt kê cột giúp câu lệnh rõ ràng, chỉ lấy dữ liệu cần thiết và không bị ảnh hưởng khi bảng thêm cột
- C. Vì `SELECT *` chỉ dùng được với bảng nhỏ
- D. Vì `SELECT *` không chạy trên một số hệ quản trị

**Đáp án: B.** `SELECT *` vẫn đúng và chạy ở mọi nơi, nhưng kém rõ ràng và dễ lấy thừa dữ liệu.

#### Câu 4

Hệ thống xử lý câu lệnh `SELECT full_name FROM employees;` theo thứ tự logic nào?

- A. `SELECT` trước, `FROM` sau
- B. `FROM` trước, `SELECT` sau
- C. Hai phần được xử lý cùng lúc
- D. Tùy độ dài câu lệnh

**Đáp án: B.** Hệ thống cần biết nguồn dữ liệu (`FROM`) trước, rồi mới chọn cột (`SELECT`).

#### Câu 5

Bảng `employees` có cột `full_name`. Câu lệnh `SELECT fullname FROM employees;` cho kết quả gì?

- A. Cột họ tên của nhân viên
- B. Một bảng rỗng
- C. Thông báo lỗi vì không có cột `fullname`
- D. Tất cả các cột

**Đáp án: C.** Hệ thống không tự đoán tên cột: nó báo lỗi và gợi ý tên gần đúng là `full_name`.

### B05 · Biểu thức và alias trong SELECT

#### Câu 1

Cột thứ hai trong kết quả của câu lệnh sau có tên là gì?

```sql
SELECT product_name, price * 2 AS double_price
FROM products;
```

- A. `price`
- B. `price * 2`
- C. `double_price`
- D. `product_name`

**Đáp án: C.** Alias `double_price` thay thế cho tên tự động của biểu thức.

#### Câu 2

Sản phẩm "Wool Sweater" có `price` là `NULL` và `stock` là 50. Với sản phẩm này, `price * stock` cho ra gì?

- A. `0`
- B. `50`
- C. `NULL`
- D. Báo lỗi

**Đáp án: C.** Phép tính có một vế là `NULL` thì kết quả là `NULL`. Hệ thống không tự thay `NULL` bằng 0.

#### Câu 3

Alias nào hợp lệ theo chuẩn SQL?

- A. `AS stock value`
- B. `AS "Stock value"`
- C. `AS stock_value`
- D. Cả B và C

**Đáp án: D.** Tên không dấu nối bằng gạch dưới và tên đặt trong nháy kép đều hợp lệ. A báo lỗi vì có khoảng trắng mà không có nháy kép.

#### Câu 4

Giám đốc có lương tháng 12000 đô la. Với câu lệnh sau, `annual_salary` của giám đốc bằng bao nhiêu?

```sql
SELECT full_name, salary * 12 AS annual_salary
FROM employees;
```

- A. 12000
- B. 14400
- C. 144000
- D. 1000

**Đáp án: C.** Biểu thức được tính cho từng dòng: 12000 × 12 = 144000 đô la một năm.

#### Câu 5

Vì sao alias dùng được trong `ORDER BY` nhưng không nên dùng trong `WHERE`?

- A. Vì `WHERE` không chấp nhận chữ thường
- B. Vì theo thứ tự xử lý, `WHERE` diễn ra trước `SELECT`, còn `ORDER BY` diễn ra sau
- C. Vì `ORDER BY` không phân biệt hoa thường
- D. Vì alias chỉ dùng được với số

**Đáp án: B.** Alias được tạo ở bước `SELECT`; lúc `WHERE` chạy, alias chưa tồn tại.

### B06 · WHERE: lọc dữ liệu

#### Câu 1

Điều kiện `WHERE salary > 5000` giữ những nhân viên nào trong bảng dưới đây?

| full_name | salary |
|---|---|
| Henry Ford | 7000 |
| Nora Kim | 5000 |
| Lucy Grant | 3000 |
| Sam Patel | 5600 |

- A. Chỉ Henry Ford
- B. Henry Ford và Sam Patel
- C. Henry Ford, Nora Kim và Sam Patel
- D. Cả bốn người

**Đáp án: B.** Chỉ 7000 và 5600 lớn hơn 5000. Nora Kim lương đúng 5000 nên không thỏa `> 5000`; muốn giữ cả người này thì dùng `>=`.

#### Câu 2

Cột `city` của bảng `customers` ghi `'New York'`. Câu lệnh sau trả về gì?

```sql
SELECT full_name
FROM customers
WHERE city = 'new york';
```

- A. Các khách hàng ở New York
- B. 0 dòng
- C. Thông báo lỗi
- D. Tất cả khách hàng

**Đáp án: B.** So sánh chuỗi phân biệt hoa thường: `'new york'` không khớp `'New York'`. Đây không phải lỗi cú pháp nên hệ thống không báo lỗi, chỉ trả về kết quả rỗng.

#### Câu 3

Vì sao có thể viết `WHERE salary > 5000` trong khi `SELECT` không có cột `salary`?

- A. Vì hệ thống tự thêm `salary` vào kết quả
- B. Vì `WHERE` được xử lý trước `SELECT`, trên bảng có đầy đủ các cột
- C. Vì `salary` là khóa chính
- D. Không thể; câu lệnh sẽ báo lỗi

**Đáp án: B.** `WHERE` chạy trên dữ liệu lấy từ `FROM`, nơi có mọi cột. Sau đó `SELECT` mới chọn cột để hiển thị.

#### Câu 4

Theo chuẩn SQL, toán tử nào mang nghĩa "khác"?

- A. `<>`
- B. `=!`
- C. `><`
- D. `NOT=`

**Đáp án: A.** `<>` là toán tử chuẩn; `!=` cũng được hầu hết các hệ hỗ trợ.

#### Câu 5

Bạn muốn lấy các đơn đặt **từ ngày 01/11/2024 trở đi**. Điều kiện nào đúng?

- A. `order_date > DATE '2024-11-01'`
- B. `order_date >= DATE '2024-11-01'`
- C. `order_date >= 2024-11-01`
- D. `order_date = '2024-11'`

**Đáp án: B.** "Từ ngày … trở đi" bao gồm cả ngày đó, nên dùng `>=`. C thiếu nháy nên `2024-11-01` bị hiểu là phép trừ số; D so sánh với một chuỗi không phải ngày.

### B07 · AND, OR, NOT

#### Câu 1

Điều kiện `WHERE department_id = 3 AND salary > 5000` giữ những nhân viên nào trong bảng dưới đây?

| full_name | department_id | salary |
|---|---|---|
| Henry Ford | 2 | 7000 |
| Ada Lovelace | 3 | 7600 |
| Sam Patel | 3 | 5600 |
| Nora Kim | 3 | 5000 |

- A. Chỉ Ada Lovelace
- B. Ada Lovelace và Sam Patel
- C. Ada Lovelace, Sam Patel và Nora Kim
- D. Henry Ford, Ada Lovelace và Sam Patel

**Đáp án: B.** `AND` cần cả hai vế đúng: phòng 3 **và** lương trên 5000. Nora Kim trượt vế sau; Henry Ford lương cao nhưng ở phòng 2 nên trượt vế đầu.

#### Câu 2

Điều kiện `WHERE price < 40 OR stock > 50` giữ những sản phẩm nào trong bảng dưới đây?

| product_name | price | stock |
|---|---|---|
| USB-C Cable | 9 | 300 |
| Linen Shirt | 32 | 45 |
| Nova Phone | 599 | 25 |
| Denim Jeans | 42 | 60 |

- A. USB-C Cable và Linen Shirt
- B. USB-C Cable, Linen Shirt và Denim Jeans
- C. Chỉ USB-C Cable
- D. USB-C Cable, Linen Shirt, Denim Jeans, và USB-C Cable thêm một lần nữa vì nó thỏa cả hai vế

**Đáp án: B.** USB-C Cable và Linen Shirt có giá dưới 40, Denim Jeans có tồn kho trên 50. USB-C Cable thỏa **cả hai** vế nhưng vẫn chỉ là **một** dòng: `OR` không nhân đôi dòng.

#### Câu 3

Điều kiện nào tương đương với `NOT payment_method = 'cod'`?

- A. `payment_method = NOT 'cod'`
- B. `payment_method <> 'cod'`
- C. `payment_method = 'card'`
- D. `NOT payment_method`

**Đáp án: B.** `NOT` đảo kết quả của phép so sánh. C chỉ đúng nếu cửa hàng có hai phương thức thanh toán, nhưng thực tế có ba: `cod`, `card`, `bank`.

#### Câu 4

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

#### Câu 5

Yêu cầu "liệt kê đơn hàng thanh toán bằng thẻ hoặc chuyển khoản" nên viết thế nào?

- A. `WHERE payment_method = 'card' AND payment_method = 'bank'`
- B. `WHERE payment_method = 'card' OR payment_method = 'bank'`
- C. `WHERE payment_method = 'card' OR 'bank'`
- D. `WHERE NOT payment_method = 'card'`

**Đáp án: B.** Một đơn chỉ có một phương thức thanh toán, nên A luôn rỗng; C báo lỗi; D lấy cả đơn chuyển khoản lẫn đơn trả khi nhận hàng.

### B08 · Thứ tự ưu tiên và dấu ngoặc

#### Câu 1

Điều kiện `a OR b AND c` được hiểu là gì?

- A. `(a OR b) AND c`
- B. `a OR (b AND c)`
- C. `(a AND c) OR (b AND c)`
- D. Báo lỗi vì thiếu ngoặc

**Đáp án: B.** `AND` được tính trước `OR`.

#### Câu 2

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

#### Câu 3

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

#### Câu 4

Điều kiện nào tương đương với `NOT (status = 'delivered' OR status = 'cancelled')`?

- A. `status <> 'delivered' OR status <> 'cancelled'`
- B. `status <> 'delivered' AND status <> 'cancelled'`
- C. `NOT status = 'delivered' OR status = 'cancelled'`
- D. `status = 'shipping'`

**Đáp án: B.** "Không phải (A hoặc B)" là "không phải A và không phải B". A luôn đúng với mọi đơn; C thiếu ngoặc nên `NOT` chỉ áp dụng cho vế đầu; D bỏ sót trạng thái `pending`.

#### Câu 5

Bạn cần nhân viên phòng 2 **hoặc** phòng 4, có lương trên 4000. Cách viết nào đúng?

- A. `WHERE department_id = 2 OR department_id = 4 AND salary > 4000`
- B. `WHERE (department_id = 2 OR department_id = 4) AND salary > 4000`
- C. `WHERE department_id = 2 AND department_id = 4 AND salary > 4000`
- D. `WHERE (department_id = 2 OR department_id = 4 AND salary > 4000)`

**Đáp án: B.** Ngoặc phải bao quanh phần "hoặc". A và D cùng được hiểu là "phòng 2, hoặc (phòng 4 và lương trên 4000)"; C luôn rỗng.

### B09 · IN, BETWEEN, LIKE, IS NULL

#### Câu 1

Điều kiện `WHERE price BETWEEN 32 AND 45` giữ những sản phẩm nào trong bảng dưới đây?

| product_name | price |
|---|---|
| Basic T-Shirt | 15 |
| Linen Shirt | 32 |
| Denim Jeans | 42 |
| Rain Jacket | 45 |

- A. Chỉ Denim Jeans
- B. Denim Jeans và Rain Jacket
- C. Linen Shirt, Denim Jeans và Rain Jacket
- D. Cả bốn sản phẩm

**Đáp án: C.** `BETWEEN` tính cả hai đầu mút: 32 và 45 đều được giữ, chỉ 15 nằm ngoài khoảng.

#### Câu 2

Điều kiện `WHERE product_name LIKE 'Phone%'` giữ sản phẩm nào trong bảng dưới đây?

| product_name |
|---|
| Nova Phone |
| Phone Case |
| USB-C Cable |

- A. Cả ba
- B. Chỉ "Phone Case"
- C. "Nova Phone" và "Phone Case"
- D. Không sản phẩm nào

**Đáp án: B.** Mẫu `'Phone%'` yêu cầu tên **bắt đầu** bằng "Phone". Tên "Nova Phone" có "Phone" ở cuối, còn "USB-C Cable" không có; muốn tìm ở bất kỳ vị trí nào thì dùng `'%Phone%'`.

#### Câu 3

Mẫu `LIKE` nào tìm tên khách hàng có chữ "Lee" ở **bất kỳ vị trí nào**?

- A. `'Lee'`
- B. `'Lee%'`
- C. `'%Lee%'`
- D. `'_Lee_'`

**Đáp án: C.** `%` ở hai bên cho phép "Lee" đứng ở đầu, giữa hay cuối. B chỉ khớp tên bắt đầu bằng "Lee"; D yêu cầu đúng một ký tự trước và sau.

#### Câu 4

Khách hàng sống ở New York, Chicago, Boston và Austin; ai cũng có thành phố. Điều kiện `WHERE city NOT IN ('New York', 'Chicago')` giữ khách ở đâu?

- A. New York và Chicago
- B. Boston và Austin
- C. Chỉ Boston
- D. Không ai cả

**Đáp án: B.** `NOT IN` lấy những dòng **không** thuộc danh sách: mọi thành phố trừ New York và Chicago.

#### Câu 5

Bạn muốn tìm sản phẩm có chữ "case" trong tên, không phân biệt hoa thường. Điều kiện nào chạy đúng trên mọi hệ?

- A. `product_name LIKE '%case%'`
- B. `LOWER(product_name) LIKE '%case%'`
- C. `LOWER(product_name) LIKE '%Case%'`
- D. `product_name ILIKE '%case%'`

**Đáp án: B.** A bỏ sót tên viết hoa như "Phone Case"; C đã đưa tên về chữ thường nhưng mẫu lại có chữ hoa nên không khớp; D không chạy trên MySQL, SQL Server.

### B10 · NULL và logic ba giá trị: vì sao `= NULL` không đúng

#### Câu 1

`SELECT NULL = NULL AS result;` trả về gì?

- A. `true`
- B. `false`
- C. `NULL`
- D. Báo lỗi

**Đáp án: C.** Hai giá trị không biết có bằng nhau không? Không biết. So sánh với `NULL` luôn cho `NULL`.

#### Câu 2

Bảng `employees` có vài nhân viên chưa có số điện thoại. Điều kiện `WHERE phone = NULL` giữ những dòng nào?

- A. Không dòng nào
- B. Những nhân viên chưa có số điện thoại
- C. Những nhân viên đã có số điện thoại
- D. Báo lỗi

**Đáp án: A.** `phone = NULL` cho kết quả `NULL` với mọi dòng, và `WHERE` chỉ giữ dòng `TRUE`. Muốn tìm những nhân viên chưa có số, phải viết `phone IS NULL`.

#### Câu 3

Điều kiện `WHERE price <> 15` giữ những sản phẩm nào trong bảng dưới đây?

| product_name | price |
|---|---|
| Basic T-Shirt | 15 |
| Linen Shirt | 32 |
| Wool Sweater | NULL |

- A. Chỉ Linen Shirt
- B. Linen Shirt và Wool Sweater
- C. Cả ba sản phẩm
- D. Không sản phẩm nào

**Đáp án: A.** Basic T-Shirt bị loại vì điều kiện sai; Wool Sweater chưa có giá nên bị loại vì `NULL <> 15` là "không biết". Muốn giữ nó, thêm `OR price IS NULL`.

#### Câu 4

Biểu thức nào cho kết quả `TRUE`?

- A. `NULL = NULL`
- B. `TRUE AND NULL`
- C. `TRUE OR NULL`
- D. `NOT NULL`

**Đáp án: C.** Một vế của `OR` đã đúng thì cả biểu thức chắc chắn đúng, bất kể vế kia. Ba biểu thức còn lại đều cho `NULL`.

#### Câu 5

Phát biểu nào đúng về `NULL`?

- A. `NULL` bằng số 0
- B. `NULL` bằng chuỗi rỗng `''`
- C. `NULL` nghĩa là không có giá trị, khác với cả 0 và chuỗi rỗng
- D. `NULL` chỉ xuất hiện ở cột kiểu chuỗi

**Đáp án: C.** `NULL` có thể xuất hiện ở cột thuộc mọi kiểu dữ liệu, và luôn mang nghĩa "không biết".

## Câu hỏi tổng hợp

### Câu 1

Bạn cần nhân viên phòng 3 hoặc phòng 4 có lương năm (lương tháng × 12) từ 60000 trở lên. Điều kiện nào đúng theo chuẩn SQL?

- A. `WHERE department_id IN (3, 4) AND annual_salary >= 60000`, với `salary * 12 AS annual_salary` trong `SELECT`
- B. `WHERE department_id IN (3, 4) AND salary * 12 >= 60000`
- C. `WHERE department_id = 3 OR 4 AND salary * 12 >= 60000`
- D. `WHERE department_id IN (3, 4) OR salary * 12 >= 60000`

**Đáp án: B.** Alias `annual_salary` chưa tồn tại ở bước `WHERE` nên phải viết lại biểu thức (A sai theo chuẩn); C báo lỗi vì vế `4` không phải điều kiện; D dùng `OR` nên lấy cả người phòng khác.

### Câu 2

Bạn muốn tìm các **đồ điện tử** (`category_id = 2`) đang **hết hàng hoặc có giá trên 50**. Điều kiện nào đúng ý?

- A. `WHERE category_id = 2 AND stock = 0 OR price > 50`
- B. `WHERE category_id = 2 AND (stock = 0 OR price > 50)`
- C. `WHERE (category_id = 2 AND stock = 0) OR price > 50`
- D. `WHERE category_id = 2 OR stock = 0 AND price > 50`

**Đáp án: B.** Phần "hết hàng hoặc giá trên 50" phải được tính trước rồi mới ghép với điều kiện danh mục. A và C thực chất giống nhau (`AND` được tính trước `OR`) nên lấy cả sản phẩm danh mục khác có giá trên 50; D lấy mọi đồ điện tử.

### Câu 3

Bốn nhân viên có số điện thoại `'555-0101'`, `'555-0102'`, `NULL` và `NULL`. Điều kiện `WHERE phone LIKE '555%'` giữ ai?

- A. Hai người có số điện thoại
- B. Cả bốn người
- C. Hai người chưa có số
- D. Không ai cả

**Đáp án: A.** Với ô `NULL`, `LIKE` cho kết quả "không biết", nên hai người chưa có số bị loại cùng với mọi dòng không khớp mẫu.

### Câu 4

Điều kiện `WHERE salary NOT BETWEEN 3000 AND 7000` giữ những nhân viên nào trong bảng dưới đây?

| full_name | salary |
|---|---|
| Grace Hopper | 12000 |
| Henry Ford | 7000 |
| Nora Kim | 5000 |
| Lucy Grant | 3000 |
| Leo Russo | 1200 |

- A. Grace Hopper và Leo Russo
- B. Grace Hopper, Henry Ford, Lucy Grant và Leo Russo
- C. Chỉ Nora Kim
- D. Chỉ Grace Hopper

**Đáp án: A.** `BETWEEN` tính cả hai đầu, nên 7000 và 3000 nằm **trong** khoảng và bị `NOT` loại; chỉ Grace Hopper và Leo Russo nằm ngoài.

### Câu 5

Phát biểu nào **đúng** về thứ tự xử lý `FROM` → `WHERE` → `SELECT`?

- A. `WHERE` chỉ lọc được theo các cột có trong `SELECT`
- B. Theo chuẩn SQL, alias đặt trong `SELECT` dùng được ngay trong `WHERE`
- C. `WHERE` lọc dòng trên dữ liệu từ `FROM`, sau đó `SELECT` mới chọn cột và tính biểu thức
- D. `SELECT` chạy đầu tiên để biết cần lấy cột nào

**Đáp án: C.** Vì `WHERE` chạy trước, nó thấy được mọi cột của bảng (A sai) nhưng chưa thấy alias của `SELECT` (B sai).
