# Biểu thức và alias trong SELECT

*4 phút đọc*

Kế toán hỏi: "Hàng tồn trong kho của mình đáng giá bao nhiêu tiền?" Bảng `products` có giá và số lượng tồn của từng sản phẩm, nhưng không có cột nào tên là "giá trị tồn kho". Bạn có cần thêm một cột mới vào bảng không? Không cần. SQL có thể **tính toán ngay trong câu lệnh**, cho từng dòng, và trả kết quả về như một cột bình thường.

Bài này giới thiệu hai thứ đi cùng nhau: **biểu thức** để tính toán, và **alias** để đặt tên dễ hiểu cho kết quả.

## Tính toán ngay trong SELECT

Sau `SELECT`, bạn không chỉ viết được tên cột mà còn viết được **biểu thức**: phép tính giữa các cột và các con số, dùng các phép `+`, `-`, `*`. Biểu thức được tính **riêng cho từng dòng**.

```sql
SELECT product_name, price, stock, price * stock
FROM products;
```

**Kết quả:**

| product_name | price | stock | (price * stock) |
|---|---|---|---|
| Basic T-Shirt | 15 | 120 | 1800 |
| Linen Shirt | 32 | 45 | 1440 |
| Rain Jacket | 45 | 0 | 0 |
| Denim Jeans | 42 | 60 | 2520 |
| Nova Phone | 599 | 25 | 14975 |
| Phone Case | 12 | 200 | 2400 |
| USB-C Cable | 9 | 300 | 2700 |
| Wool Sweater | NULL | 50 | NULL |

Cột thứ tư là giá trị tồn kho của từng sản phẩm. Phép chia `/` có vài điểm cần lưu ý riêng, bạn sẽ gặp ở bài B26.

Nhưng hãy nhìn tên cột thứ tư: hệ thống tự đặt tên theo chính biểu thức, trông rất khó đọc. Đó là lúc cần đến alias.

## Alias: đặt tên cho cột kết quả

**Alias** là tên mới bạn đặt cho một cột trong kết quả, bằng từ khóa `AS`:

```sql
SELECT product_name, price, stock, price * stock AS stock_value
FROM products;
```

**Kết quả:**

| product_name | price | stock | stock_value |
|---|---|---|---|
| Basic T-Shirt | 15 | 120 | 1800 |
| Linen Shirt | 32 | 45 | 1440 |
| Rain Jacket | 45 | 0 | 0 |
| Denim Jeans | 42 | 60 | 2520 |
| Nova Phone | 599 | 25 | 14975 |
| Phone Case | 12 | 200 | 2400 |
| USB-C Cable | 9 | 300 | 2700 |
| Wool Sweater | NULL | 50 | NULL |

Bây giờ cột thứ tư mang tên `stock_value`. Lưu ý rằng alias chỉ đổi tên **trong kết quả**; cột trong bảng không bị đổi tên. Bạn cũng có thể đặt alias cho một cột bình thường, ví dụ `full_name AS employee_name`.

## Đặt alias thế nào cho đúng?

**Cách an toàn nhất** là dùng chữ thường không dấu, nối các từ bằng dấu gạch dưới: `stock_value`, `annual_salary`. Cách này chạy được trên mọi hệ quản trị.

**Nếu cần dấu tiếng Việt hoặc khoảng trắng**, đặt alias trong **nháy kép**: `AS "Stock value"`. Nhớ lại bài trước: nháy kép dành cho tên, nháy đơn dành cho chuỗi.

**Từ khóa AS có thể bỏ**, nhưng đừng bỏ. `price * stock stock_value` vẫn chạy được, và chính vì `AS` có thể bỏ nên ở bài trước, quên dấu phẩy giữa hai cột lại không báo lỗi. Viết `AS` giúp người đọc thấy ngay đâu là alias.

Đây là điều sẽ xảy ra nếu alias có khoảng trắng mà không có nháy kép: hệ thống không biết alias kết thúc ở đâu, và báo lỗi cú pháp.

```sql
SELECT price * stock AS Stock value
FROM products;
```

**Lỗi**

```text
Parser Error: syntax error at or near "trị"
```

## Câu lệnh được xử lý như thế nào?

**Bước 1 – FROM products.** Hệ thống lấy bảng `products` với 8 dòng. Dưới đây là các cột liên quan:

**Kết quả:**

| product_name | price | stock |
|---|---|---|
| Basic T-Shirt | 15 | 120 |
| Linen Shirt | 32 | 45 |
| Rain Jacket | 45 | 0 |
| Denim Jeans | 42 | 60 |
| Nova Phone | 599 | 25 |
| Phone Case | 12 | 200 |
| USB-C Cable | 9 | 300 |
| Wool Sweater | NULL | 50 |

**Bước 2 – SELECT … price * stock AS stock_value.** Với **từng dòng**, hệ thống nhân `price` với `stock` và đặt tên kết quả là `stock_value`. Hãy để ý dòng "Wool Sweater": sản phẩm này chưa có giá (`NULL`), nên giá trị tồn của nó cũng là `NULL`.

**Kết quả:**

| product_name | price | stock | stock_value |
|---|---|---|---|
| Basic T-Shirt | 15 | 120 | 1800 |
| Linen Shirt | 32 | 45 | 1440 |
| Rain Jacket | 45 | 0 | 0 |
| Denim Jeans | 42 | 60 | 2520 |
| Nova Phone | 599 | 25 | 14975 |
| Phone Case | 12 | 200 | 2400 |
| USB-C Cable | 9 | 300 | 2700 |
| Wool Sweater | NULL | 50 | NULL |

Vì sao lại là `NULL` mà không phải 0? Vì không biết giá thì cũng không thể biết giá trị tồn. Mọi phép tính có một vế là `NULL` đều cho ra `NULL`; bạn sẽ hiểu kỹ quy tắc này ở bài B10.

## Alias dùng được ở đâu?

Alias được tạo ra ở bước `SELECT`. Bạn sẽ dùng được alias trong `ORDER BY` (bài B16), vì việc sắp xếp diễn ra **sau** `SELECT`. Nhưng phần lọc dòng `WHERE` (bài B06) lại diễn ra **trước** `SELECT`, nên theo chuẩn SQL, alias chưa tồn tại ở đó.

> **Quy tắc an toàn.** Ngoài `ORDER BY`, đừng dùng alias ở những chỗ khác trong câu lệnh; hãy viết lại biểu thức gốc.

> **Trên các hệ khác.** MySQL và môi trường học chấp nhận alias đặt trong nháy đơn (`AS 'Giá trị'`), nhưng PostgreSQL và chuẩn SQL thì không. Dùng nháy kép hoặc tên không dấu để câu lệnh chạy được ở mọi nơi.

## Kết luận

Với biểu thức và alias, câu lệnh `SELECT` không chỉ lấy dữ liệu mà còn biến đổi nó. Hãy nhớ:

- biểu thức trong `SELECT` được tính riêng cho từng dòng, dùng được `+`, `-`, `*` giữa các cột và con số;
- `AS tên_mới` đặt alias cho cột kết quả; alias không đổi tên cột trong bảng;
- alias nên viết chữ thường không dấu nối bằng gạch dưới, hoặc đặt trong nháy kép nếu có dấu, khoảng trắng;
- luôn viết `AS` cho rõ ràng;
- phép tính có `NULL` cho ra `NULL`;
- alias dùng được trong `ORDER BY`, không nên dùng ở `WHERE`.

## Quiz

### Câu 1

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

### Câu 2

Sản phẩm "Wool Sweater" có `price` là `NULL` và `stock` là 50. Với sản phẩm này, `price * stock` cho ra gì?

- A. `0`
- B. `50`
- C. `NULL`
- D. Báo lỗi

**Đáp án: C.** Phép tính có một vế là `NULL` thì kết quả là `NULL`. Hệ thống không tự thay `NULL` bằng 0.

### Câu 3

Alias nào hợp lệ theo chuẩn SQL?

- A. `AS stock value`
- B. `AS "Stock value"`
- C. `AS stock_value`
- D. Cả B và C

**Đáp án: D.** Tên không dấu nối bằng gạch dưới và tên đặt trong nháy kép đều hợp lệ. A báo lỗi vì có khoảng trắng mà không có nháy kép.

### Câu 4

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

### Câu 5

Vì sao alias dùng được trong `ORDER BY` nhưng không nên dùng trong `WHERE`?

- A. Vì `WHERE` không chấp nhận chữ thường
- B. Vì theo thứ tự xử lý, `WHERE` diễn ra trước `SELECT`, còn `ORDER BY` diễn ra sau
- C. Vì `ORDER BY` không phân biệt hoa thường
- D. Vì alias chỉ dùng được với số

**Đáp án: B.** Alias được tạo ở bước `SELECT`; lúc `WHERE` chạy, alias chưa tồn tại.

## Thực hành

### Bài 1. Lương năm của nhân viên

Hiển thị họ tên, lương tháng và lương năm (lương tháng × 12) của mọi nhân viên. Đặt tên các cột lần lượt là `employee_name`, `monthly_salary`, `annual_salary`.

Gợi ý: cả ba cột đều cần `AS`; cột thứ ba là biểu thức `salary * 12`.

**Lời giải**

```sql
SELECT full_name AS employee_name,
       salary AS monthly_salary,
       salary * 12 AS annual_salary
FROM employees;
```

Nếu bạn quên alias ở cột thứ ba, dữ liệu vẫn đúng nhưng tên cột sẽ là biểu thức `(salary * 12)` thay vì `annual_salary`.

### Bài 2. Giá sau thuế

Hiển thị tên sản phẩm, giá, và giá sau thuế VAT 10% (giá × 1.1). Đặt tên cột thứ ba là `price_with_tax`.

Gợi ý: số thập phân trong SQL viết bằng dấu chấm, và SQL không có ký hiệu `%`: 10% được viết là `0.1`.

**Lời giải**

```sql
SELECT product_name, price, price * 1.1 AS price_with_tax
FROM products;
```

Viết `price + price * 0.1` cũng cho kết quả giống hệt. Sản phẩm chưa có giá thì giá sau thuế cũng là `NULL`.
