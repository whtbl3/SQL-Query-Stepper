# Truy vấn tham số hóa và SQL injection

*5 phút đọc*

Trang "Tra cứu tài khoản" của website có một ô nhập email. Lập trình viên viết mã theo cách tự nhiên nhất: lấy chuỗi khách vừa gõ, **ghép** nó vào giữa một câu SQL, rồi gửi câu đó tới database. Gần như mọi khách đều gõ một email bình thường. Rồi một ngày, có người gõ vào ô đó chuỗi `x' OR '1'='1`, và trang web hiện ra danh sách **toàn bộ** khách hàng của cửa hàng.

Kiểu tấn công này có tên là **SQL injection**: kẻ tấn công không phá cửa, mà khiến chính ứng dụng chạy giúp mình một câu lệnh SQL khác. Suốt hơn hai mươi năm, nó luôn nằm trong danh sách những lỗ hổng bảo mật phổ biến và nguy hiểm nhất của các ứng dụng web. Nguyên nhân chỉ có một: dữ liệu của người dùng bị trộn lẫn vào mã lệnh. Cách chữa cũng chỉ có một: **truy vấn tham số hóa**. Bài này cho bạn thấy cả hai.

## Ghép chuỗi: dữ liệu biến thành mã

![Người dùng nhập x' OR '1'='1 vào ô email. Ghép chuỗi: dấu nháy đóng chuỗi sớm và OR '1'='1' thành điều kiện đúng với mọi dòng. Dùng tham số: cả chuỗi chỉ là một giá trị để so sánh, ra 0 dòng](images/advanced-38/sql-injection.svg)

Ứng dụng dựng câu lệnh bằng cách ghép ba mảnh: phần đầu cố định, chuỗi người dùng gõ, và dấu nháy đóng. Hãy làm đúng điều đó bằng phép nối chuỗi `||`, để xem câu lệnh được tạo ra. Với một email bình thường:

```sql
SELECT 'SELECT customer_id, full_name FROM customers WHERE email = '''
       || 'an.nguyen@mail.vn'
       || '''' AS cau_lenh;
```

**Kết quả:**

| cau_lenh |
|---|
| SELECT customer_id, full_name FROM customers WHERE email = 'an.nguyen@mail.vn' |

Câu lệnh tạo ra đúng như mong đợi. Giờ hãy thay email bằng chuỗi mà kẻ tấn công gõ vào, `x' OR '1'='1`. Trong đoạn mã minh họa dưới đây, mỗi dấu nháy đơn **bên trong** chuỗi được viết thành hai dấu nháy, theo quy tắc của SQL; thứ người dùng thật sự gõ vào ô nhập chỉ là `x' OR '1'='1`.

```sql
SELECT 'SELECT customer_id, full_name FROM customers WHERE email = '''
       || 'x'' OR ''1''=''1'
       || '''' AS cau_lenh;
```

**Kết quả:**

| cau_lenh |
|---|
| SELECT customer_id, full_name FROM customers WHERE email = 'x' OR '1'='1' |

Dấu nháy trong chuỗi của kẻ tấn công đã **đóng sớm** chuỗi email, và phần còn lại, `OR '1'='1'`, trở thành một phần của câu lệnh. Điều kiện `'1'='1'` luôn đúng, nên `WHERE` giờ đúng với mọi dòng.

## Chạy câu lệnh đã ghép

Môi trường học có hàm `query`, chạy một chuỗi như một câu lệnh SQL, đúng như những gì ứng dụng làm với chuỗi nó vừa ghép. Đây là một hàm riêng của môi trường học, chỉ dùng để mô phỏng trong bài này:

```sql
SELECT *
FROM query('SELECT customer_id, full_name FROM customers WHERE email = '''
           || 'x'' OR ''1''=''1'
           || '''')
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 1 | Nguyễn Văn An |
| 2 | trần thị bình |
| 3 |   Lê Văn Cường |
| 4 | PHẠM THỊ DUNG  |
| 5 | Hoàng  Minh Đức |

*… và 10 dòng nữa*

Cả 15 khách hàng hiện ra. Và đó mới là phần nhẹ nhàng. Một kẻ tấn công hiểu SQL có thể dùng `UNION` của bài I15 để đọc bảng khác, và `--` để biến dấu nháy đóng của ứng dụng thành chú thích:

```sql
SELECT *
FROM query('SELECT customer_id, full_name FROM customers WHERE email = '''
           || 'x'' UNION SELECT employee_id, full_name || '': '' || CAST(salary AS VARCHAR) FROM employees --'
           || '''')
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 1 | Nguyễn Minh Quân: 60000 |
| 2 | Trần Thu Hà: 35000 |
| 3 | Lê Hoàng Nam: 38000 |
| 4 | Phạm Ngọc Lan: 32000 |
| 5 | Võ Đức Thịnh: 25000 |

*… và 12 dòng nữa*

Một ô tra cứu email vừa làm lộ lương của cả 17 nhân viên. Trên những hệ cho phép một chuỗi chứa nhiều câu lệnh, kẻ tấn công còn có thể nối thêm `; DELETE FROM orders` hay `; DROP TABLE customers`.

## Tham số: dữ liệu luôn là dữ liệu

Truy vấn tham số hóa tách hẳn **mã lệnh** khỏi **dữ liệu**. Câu lệnh được viết một lần, với một chỗ trống đánh dấu bằng `$1` ở vị trí của giá trị, và được chuẩn bị bằng `PREPARE`:

```sql
PREPARE tim_khach AS
SELECT customer_id, full_name
FROM customers
WHERE email = $1;
```

✓ Lệnh chạy thành công.

Sau đó, mỗi lần cần tra cứu, ứng dụng gọi `EXECUTE` với giá trị cụ thể cho chỗ trống:

```sql
EXECUTE tim_khach('an.nguyen@mail.vn');
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 1 | Nguyễn Văn An |

Với chuỗi của kẻ tấn công:

```sql
EXECUTE tim_khach('x'' OR ''1''=''1');
```

**Kết quả:**

*(Không có dòng nào)*

| customer_id | full_name |
|---|---|

Không có dòng nào: không có khách nào có email đúng bằng chuỗi kỳ quặc `x' OR '1'='1`. Chuỗi `UNION` cũng chịu chung số phận:

```sql
EXECUTE tim_khach('x'' UNION SELECT employee_id, full_name || '': '' || CAST(salary AS VARCHAR) FROM employees --');
```

**Kết quả:**

*(Không có dòng nào)*

| customer_id | full_name |
|---|---|

## Câu lệnh được xử lý như thế nào?

Vì sao cùng một chuỗi lại vô hại với tham số, nhưng chết người khi ghép? Câu trả lời nằm ở **thứ tự** mà database xử lý câu lệnh, như bạn đã thấy ở bài A13: phân tích cú pháp trước, rồi mới tới dữ liệu.

**Bước 1 – Với ghép chuỗi, dữ liệu đi vào trước khi phân tích.** Chuỗi của người dùng trở thành một phần của văn bản câu lệnh. Bộ phân tích cú pháp không có cách nào biết đoạn nào do lập trình viên viết, đoạn nào do người dùng gõ; nó thấy một câu `SELECT` với điều kiện `email = 'x' OR '1'='1'`:

**Kết quả:**

| cau_lenh |
|---|
| SELECT customer_id, full_name FROM customers WHERE email = 'x' OR '1'='1' |

**Bước 2 – Với tham số, câu lệnh được phân tích khi chưa có dữ liệu.** Lúc `PREPARE`, cấu trúc của câu lệnh được chốt lại: đọc bảng `customers`, với đúng một điều kiện, "email bằng **một giá trị**". `$1` là chỗ dành cho một giá trị, và không bao giờ có thể là một đoạn mã.

**Bước 3 – Giá trị được gắn vào sau.** Lúc `EXECUTE`, cả chuỗi người dùng gõ được đặt vào chỗ trống như **một giá trị kiểu chuỗi**, dù nó có chứa dấu nháy, `OR`, `UNION` hay `--`. Database so sánh email của từng khách với đúng chuỗi đó:

**Kết quả:**

| so_khach_khop |
|---|
| 0 |

Không có khách nào khớp. Đây là toàn bộ bí mật của truy vấn tham số hóa: dữ liệu không bao giờ đi qua bộ phân tích cú pháp, nên không bao giờ trở thành mã.

## Trong mã nguồn ứng dụng

`PREPARE` và `EXECUTE` cho bạn thấy cơ chế ngay trong SQL. Trong thực tế, ứng dụng hiếm khi gõ hai lệnh này; thay vào đó, thư viện kết nối database của mọi ngôn ngữ lập trình đều có cách truyền tham số. Chẳng hạn, trong Python:

```python
# SAI: ghép dữ liệu người dùng vào câu lệnh
cur.execute("SELECT customer_id, full_name FROM customers "
            "WHERE email = '" + email + "'")

# ĐÚNG: để thư viện truyền email như một tham số
cur.execute("SELECT customer_id, full_name FROM customers "
            "WHERE email = %s", (email,))
```

Ký hiệu chỗ trống tùy thư viện: `$1` với PostgreSQL, `?` với MySQL, SQLite hay Java, `%s` với một số thư viện Python, `:email` với một số thư viện khác. Ý tưởng thì luôn như nhau. Đừng tự "làm sạch" chuỗi bằng cách thay dấu nháy, và đừng ghép chuỗi kể cả với những giá trị "chắc chắn" là số: kẻ tấn công luôn tìm được một cách mà bạn không nghĩ tới.

## Những gì tham số không làm được

Tham số chỉ thay được **giá trị**, không thay được tên bảng, tên cột hay từ khóa:

```sql
PREPARE theo_bang AS SELECT * FROM $1;
```

**Lỗi**

```text
Parser Error: syntax error at or near "$"
```

Khi người dùng được chọn, chẳng hạn, cột để sắp xếp, đừng ghép tên cột họ gửi lên vào câu lệnh. Hãy để ứng dụng chọn trong một danh sách cho phép, hoặc viết sẵn mọi lựa chọn hợp lệ trong câu lệnh, như bạn sẽ làm ở Bài 3.

Tham số cũng có **kiểu**. Một chỗ trống dùng để so sánh với một cột số sẽ từ chối mọi thứ không phải là số:

```sql
PREPARE don_cua_khach AS
SELECT order_id, order_date, total_amount
FROM orders
WHERE customer_id = $1 AND status = $2
ORDER BY order_id;
```

✓ Lệnh chạy thành công.

```sql
EXECUTE don_cua_khach('1 OR 1=1', 'delivered');
```

**Lỗi**

```text
Conversion Error: Could not convert string '1 OR 1=1' to INT32
```

> **Trên các hệ khác.** PostgreSQL dùng `PREPARE tên AS …` với `$1`, `$2`, rồi `EXECUTE tên(…)` và `DEALLOCATE tên`, giống môi trường học. MySQL viết câu lệnh trong một chuỗi với `?`: `PREPARE stmt FROM 'SELECT … WHERE email = ?';`, rồi `SET @e = '…'; EXECUTE stmt USING @e;`. SQL Server dùng thủ tục `sp_executesql` với các tham số đặt tên như `@email`. Cũng cần cảnh giác với mọi cách dựng SQL động **bên trong** database, như hàm `query` của môi trường học, lệnh `EXECUTE` một chuỗi trong các thủ tục của PostgreSQL, hay `EXEC(@sql)` của SQL Server: chúng có đúng rủi ro của việc ghép chuỗi.

## Các lớp bảo vệ khác

Tham số hóa là biện pháp chính, nhưng không phải là duy nhất:

- **Quyền tối thiểu.** Tài khoản database mà website dùng chỉ nên có những quyền nó thật sự cần, như bạn đã thấy với `GRANT` ở bài A33. Nếu tài khoản đó không đọc được bảng `employees`, câu tấn công `UNION` ở trên cũng chỉ nhận về một lỗi.
- **Kiểm tra dữ liệu đầu vào.** Một email phải có dạng của email; một mã đơn hàng phải là số. Kiểm tra sớm giúp phát hiện lỗi và hành vi bất thường, nhưng không thay được tham số hóa.
- **Đừng đưa thông báo lỗi của database cho người dùng.** Những thông báo bạn đã học cách đọc ở bài A13 tiết lộ tên bảng, tên cột, ràng buộc: thông tin quý giá cho kẻ tấn công.

## Kết luận

Không bao giờ để dữ liệu của người dùng trở thành mã lệnh:

- ghép chuỗi người dùng gõ vào câu SQL cho phép họ thay đổi chính câu lệnh: đó là SQL injection;
- hậu quả có thể là đọc trộm mọi dòng, đọc bảng khác qua `UNION`, hay sửa và xóa dữ liệu;
- truy vấn tham số hóa phân tích câu lệnh khi chưa có dữ liệu, rồi mới gắn giá trị vào các chỗ trống như `$1`;
- `PREPARE tên AS …` chuẩn bị câu lệnh; `EXECUTE tên(giá trị, …)` chạy nó với các giá trị cụ thể; trong ứng dụng, hãy dùng cơ chế tham số của thư viện kết nối;
- tham số chỉ thay được giá trị, không thay được tên bảng, tên cột; với những lựa chọn như vậy, hãy dùng danh sách cho phép;
- kết hợp thêm quyền tối thiểu, kiểm tra đầu vào, và không lộ thông báo lỗi của database.

## Quiz

### Câu 1

Nguyên nhân gốc rễ của SQL injection là gì?

- A. Database có lỗi bảo mật
- B. Dữ liệu người dùng được ghép vào văn bản câu lệnh SQL, nên có thể thay đổi cấu trúc câu lệnh
- C. Người dùng gõ email sai định dạng
- D. Câu lệnh SQL quá dài

**Đáp án: B.** Database chạy đúng những gì nó nhận được; vấn đề là thứ nó nhận được đã bị người dùng viết lại.

### Câu 2

Ứng dụng ghép `'SELECT * FROM orders WHERE order_id = ' + ma_don`. Người dùng gửi `ma_don` là `5 OR 1=1`. Câu lệnh tạo ra trả về gì?

- A. Đơn hàng 5
- B. Mọi đơn hàng
- C. Không có đơn nào
- D. Báo lỗi, vì không có dấu nháy

**Đáp án: B.** Không cần dấu nháy: với giá trị số, chỉ cần nối thêm một điều kiện luôn đúng. Đây là lý do không được ghép chuỗi kể cả với những giá trị "là số".

### Câu 3

Với `PREPARE tim_khach AS SELECT … FROM customers WHERE email = $1;`, câu lệnh `EXECUTE tim_khach('x'' OR ''1''=''1');` trả về gì?

- A. Mọi khách hàng
- B. Không có khách nào, vì cả chuỗi được so sánh như một email
- C. Báo lỗi cú pháp
- D. Khách hàng đầu tiên

**Đáp án: B.** Giá trị của tham số không bao giờ được phân tích như mã lệnh.

### Câu 4

Câu lệnh nào **không** chuẩn bị được?

- A. `PREPARE p AS SELECT * FROM products WHERE price > $1;`
- B. `PREPARE p AS SELECT * FROM $1;`
- C. `PREPARE p AS SELECT * FROM orders WHERE customer_id = $1 AND status = $2;`
- D. `PREPARE p AS UPDATE products SET stock = stock - $1 WHERE product_id = $2;`

**Đáp án: B.** Tham số chỉ thay được giá trị; tên bảng là một phần của cấu trúc câu lệnh, phải được biết từ lúc chuẩn bị.

### Câu 5

Ngoài tham số hóa, biện pháp nào giúp **giảm thiệt hại** khi một lỗ hổng SQL injection bị khai thác?

- A. Cho tài khoản database của website mọi quyền, để không bao giờ bị lỗi
- B. Chỉ cấp cho tài khoản database của website những quyền nó thật sự cần
- C. Hiện đầy đủ thông báo lỗi của database cho người dùng
- D. Đổi tên các bảng thường xuyên

**Đáp án: B.** Với quyền tối thiểu, kẻ tấn công chỉ làm được những gì website vốn được phép làm. C còn giúp kẻ tấn công hiểu cấu trúc database.

## Thực hành

### Bài 1. Tra cứu đơn hàng an toàn

Câu lệnh `don_cua_khach` đã được chuẩn bị ở trên, với hai tham số: mã khách và trạng thái. Hãy dùng nó để xem các đơn đã giao của khách 1, và các đơn đang chờ của khách 6.

Gợi ý: `EXECUTE tên(giá_trị_1, giá_trị_2)`, theo đúng thứ tự `$1`, `$2`.

**Lời giải**

```sql
EXECUTE don_cua_khach(1, 'delivered');
```

**Kết quả:**

| order_id | order_date | total_amount |
|---|---|---|
| 1 | 2024-01-05 | 480 |
| 4 | 2024-02-14 | 740 |
| 13 | 2024-09-06 | 840 |
| 23 | 2025-04-18 | 1890 |
| 32 | 2025-11-11 | 1940 |

```sql
EXECUTE don_cua_khach(6, 'pending');
```

**Kết quả:**

| order_id | order_date | total_amount |
|---|---|---|
| 38 | 2025-12-28 | 770 |

Khách 1 có 5 đơn đã giao; khách 6 có một đơn đang chờ, đơn 38. Câu lệnh được phân tích và lên kế hoạch một lần, rồi chạy lại với những giá trị khác nhau: ngoài việc an toàn, nhiều hệ còn dùng lại kế hoạch đã chuẩn bị, tiết kiệm công sức cho những câu lệnh chạy hàng nghìn lần mỗi phút.

### Bài 2. Thử tấn công một câu lệnh đã tham số hóa

Hãy thử ba chuỗi tấn công vào câu lệnh `tim_khach`: `' OR ''='`, `an.nguyen@mail.vn' --`, và `x' OR '1'='1`. Với mỗi chuỗi, dự đoán xem nếu bị **ghép** vào câu lệnh, chuỗi đó sẽ gây ra điều gì, rồi kiểm tra rằng với tham số, cả ba đều không trả về dòng nào.

Gợi ý: trong SQL, viết mỗi dấu nháy đơn bên trong chuỗi thành hai dấu nháy.

**Lời giải**

```sql
EXECUTE tim_khach(''' OR ''''=''');
```

**Kết quả:**

*(Không có dòng nào)*

| customer_id | full_name |
|---|---|

```sql
EXECUTE tim_khach('an.nguyen@mail.vn'' --');
```

**Kết quả:**

*(Không có dòng nào)*

| customer_id | full_name |
|---|---|

```sql
EXECUTE tim_khach('x'' OR ''1''=''1');
```

**Kết quả:**

*(Không có dòng nào)*

| customer_id | full_name |
|---|---|

Nếu bị ghép, chuỗi thứ nhất tạo ra điều kiện `email = '' OR ''=''`, luôn đúng, nên lộ mọi khách. Chuỗi thứ hai tạo ra `email = 'an.nguyen@mail.vn' --'`: dấu `--` biến dấu nháy đóng của ứng dụng thành chú thích, và câu lệnh vẫn hợp lệ; ở đây nó chỉ trả về đúng một khách, nhưng cùng mẹo đó cho phép cắt bỏ mọi điều kiện đứng sau, chẳng hạn điều kiện kiểm tra mật khẩu trong một câu lệnh đăng nhập. Chuỗi thứ ba là ví dụ của bài. Với tham số, cả ba chỉ là những chuỗi kỳ lạ không trùng với email nào.

### Bài 3. Sắp xếp theo lựa chọn của người dùng

Trang danh mục cho khách chọn sắp xếp sản phẩm theo giá (`'gia'`) hoặc theo số lượng tồn kho (`'ton_kho'`). Không thể dùng tham số cho tên cột, nhưng bạn có thể viết sẵn cả hai lựa chọn trong câu lệnh. Hãy chuẩn bị câu lệnh `sap_xep` nhận hai tham số: mã nhóm sản phẩm và lựa chọn sắp xếp, rồi chạy nó cho nhóm Phụ kiện điện tử (nhóm 7) với lựa chọn `'ton_kho'`, và với một lựa chọn lạ do kẻ tấn công gửi lên.

Gợi ý: mỗi lựa chọn là một biểu thức `CASE WHEN $2 = '…' THEN cột END` trong `ORDER BY`; thêm `product_id` ở cuối để thứ tự luôn xác định, kể cả khi lựa chọn không hợp lệ.

**Lời giải**

```sql
PREPARE sap_xep AS
SELECT product_name, price, stock
FROM products
WHERE category_id = $1
ORDER BY CASE WHEN $2 = 'gia' THEN price END,
         CASE WHEN $2 = 'ton_kho' THEN stock END,
         product_id;
```

✓ Lệnh chạy thành công.

```sql
EXECUTE sap_xep(7, 'ton_kho');
```

**Kết quả:**

| product_name | price | stock |
|---|---|---|
| Tai nghe chụp tai Studio | 1290 | 12 |
| Đồng hồ thông minh Fit | 2490 | 18 |
| Tai nghe Bluetooth Q2 | 650 | 80 |
| Sạc nhanh 20W | 250 | 150 |
| Hộp đựng tai nghe | 90 | 200 |
| Cáp sạc USB-C | 90 | 300 |
| Ốp lưng điện thoại | 120 | 500 |

```sql
EXECUTE sap_xep(7, 'price; DROP TABLE products');
```

**Kết quả:**

| product_name | price | stock |
|---|---|---|
| Tai nghe Bluetooth Q2 | 650 | 80 |
| Hộp đựng tai nghe | 90 | 200 |
| Sạc nhanh 20W | 250 | 150 |
| Cáp sạc USB-C | 90 | 300 |
| Tai nghe chụp tai Studio | 1290 | 12 |
| Ốp lưng điện thoại | 120 | 500 |
| Đồng hồ thông minh Fit | 2490 | 18 |

Với `'ton_kho'`, sản phẩm tồn ít nhất đứng đầu. Với chuỗi tấn công, không biểu thức `CASE` nào khớp, cả hai trả về `NULL` cho mọi dòng, và kết quả chỉ được sắp theo `product_id`: không có lỗi, không có bảng nào bị xóa. Chỉ những lựa chọn được viết sẵn mới có tác dụng; đây chính là một **danh sách cho phép**, nằm ngay trong câu lệnh.
