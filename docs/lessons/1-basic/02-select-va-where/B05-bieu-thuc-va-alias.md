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
| Áo thun nam basic | 150 | 120 | 18000 |
| Áo sơ mi nữ | 320 | 45 | 14400 |
| Áo khoác gió | 450 | 30 | 13500 |
| Quần jean nam | 420 | 60 | 25200 |
| Quần short thể thao | 180 | 0 | 0 |

*… và 15 dòng nữa*

Cột thứ tư là giá trị tồn kho của từng sản phẩm. Phép chia `/` có vài điểm cần lưu ý riêng, bạn sẽ gặp ở bài B26.

Nhưng hãy nhìn tên cột thứ tư: hệ thống tự đặt tên theo chính biểu thức, trông rất khó đọc. Đó là lúc cần đến alias.

## Alias: đặt tên cho cột kết quả

**Alias** là tên mới bạn đặt cho một cột trong kết quả, bằng từ khóa `AS`:

```sql
SELECT product_name, price, stock, price * stock AS gia_tri_ton
FROM products;
```

**Kết quả:**

| product_name | price | stock | gia_tri_ton |
|---|---|---|---|
| Áo thun nam basic | 150 | 120 | 18000 |
| Áo sơ mi nữ | 320 | 45 | 14400 |
| Áo khoác gió | 450 | 30 | 13500 |
| Quần jean nam | 420 | 60 | 25200 |
| Quần short thể thao | 180 | 0 | 0 |

*… và 15 dòng nữa*

Bây giờ cột thứ tư mang tên `gia_tri_ton`. Lưu ý rằng alias chỉ đổi tên **trong kết quả**; cột trong bảng không bị đổi tên. Bạn cũng có thể đặt alias cho một cột bình thường, ví dụ `full_name AS ho_ten`.

## Đặt alias thế nào cho đúng?

**Cách an toàn nhất** là dùng chữ thường không dấu, nối các từ bằng dấu gạch dưới: `gia_tri_ton`, `luong_nam`. Cách này chạy được trên mọi hệ quản trị.

**Nếu cần dấu tiếng Việt hoặc khoảng trắng**, đặt alias trong **nháy kép**: `AS "Giá trị tồn"`. Nhớ lại bài trước: nháy kép dành cho tên, nháy đơn dành cho chuỗi.

**Từ khóa AS có thể bỏ**, nhưng đừng bỏ. `price * stock gia_tri_ton` vẫn chạy được, và chính vì `AS` có thể bỏ nên ở bài trước, quên dấu phẩy giữa hai cột lại không báo lỗi. Viết `AS` giúp người đọc thấy ngay đâu là alias.

Đây là điều sẽ xảy ra nếu alias có khoảng trắng mà không có nháy kép: hệ thống không biết alias kết thúc ở đâu, và báo lỗi cú pháp.

```sql
SELECT price * stock AS Giá trị tồn
FROM products;
```

**Lỗi**

```text
Parser Error: syntax error at or near "trị"
```

## Câu lệnh được xử lý như thế nào?

**Bước 1 – FROM products.** Hệ thống lấy bảng `products` với 20 dòng. Dưới đây là các cột liên quan của 5 dòng đầu:

**Kết quả:**

| product_name | price | stock |
|---|---|---|
| Áo thun nam basic | 150 | 120 |
| Áo sơ mi nữ | 320 | 45 |
| Áo khoác gió | 450 | 30 |
| Quần jean nam | 420 | 60 |
| Quần short thể thao | 180 | 0 |

*… và 15 dòng nữa*

**Bước 2 – SELECT … price * stock AS gia_tri_ton.** Với **từng dòng**, hệ thống nhân `price` với `stock` và đặt tên kết quả là `gia_tri_ton`. Hãy để ý dòng "Áo len cổ lọ": sản phẩm này chưa có giá (`NULL`), nên giá trị tồn của nó cũng là `NULL`.

**Kết quả:**

| product_name | price | stock | gia_tri_ton |
|---|---|---|---|
| Áo thun nam basic | 150 | 120 | 18000 |
| Áo sơ mi nữ | 320 | 45 | 14400 |
| Áo khoác gió | 450 | 30 | 13500 |
| Quần jean nam | 420 | 60 | 25200 |
| Quần short thể thao | 180 | 0 | 0 |
| Điện thoại Nova 5 | 5990 | 25 | 149750 |
| Điện thoại Nova 5 Pro | 8990 | 10 | 89900 |
| Tai nghe Bluetooth Q2 | 650 | 80 | 52000 |
| Hộp đựng tai nghe | 90 | 200 | 18000 |
| Sạc nhanh 20W | 250 | 150 | 37500 |
| Cáp sạc USB-C | 90 | 300 | 27000 |
| Nồi chiên không dầu | 1890 | 15 | 28350 |
| Bộ dao nhà bếp | 650 | 40 | 26000 |
| Chảo chống dính 26cm | 320 | 0 | 0 |
| Máy xay sinh tố | 990 | 22 | 21780 |
| Tai nghe chụp tai Studio | 1290 | 12 | 15480 |
| Ốp lưng điện thoại | 120 | 500 | 60000 |
| Áo len cổ lọ | NULL | 50 | NULL |
| Bình giữ nhiệt 500ml | 220 | 75 | 16500 |
| Đồng hồ thông minh Fit | 2490 | 18 | 44820 |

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
SELECT product_name, price * 2 AS gia_gap_doi
FROM products;
```

- A. `price`
- B. `price * 2`
- C. `gia_gap_doi`
- D. `product_name`

**Đáp án: C.** Alias `gia_gap_doi` thay thế cho tên tự động của biểu thức.

**Kết quả:**

| product_name | gia_gap_doi |
|---|---|
| Áo thun nam basic | 300 |
| Áo sơ mi nữ | 640 |
| Áo khoác gió | 900 |

*… và 17 dòng nữa*

### Câu 2

Sản phẩm "Áo len cổ lọ" có `price` là `NULL` và `stock` là 50. Câu lệnh sau trả về gì?

```sql
SELECT NULL * 50 AS gia_tri_ton;
```

- A. `0`
- B. `50`
- C. `NULL`
- D. Báo lỗi

**Đáp án: C.** Phép tính có một vế là `NULL` thì kết quả là `NULL`. Hệ thống không tự thay `NULL` bằng 0.

**Kết quả:**

| gia_tri_ton |
|---|
| NULL |

### Câu 3

Alias nào hợp lệ theo chuẩn SQL?

- A. `AS gia tri`
- B. `AS "Giá trị"`
- C. `AS gia_tri`
- D. Cả B và C

**Đáp án: D.** Tên không dấu nối bằng gạch dưới và tên đặt trong nháy kép đều hợp lệ. A báo lỗi vì có khoảng trắng mà không có nháy kép.

### Câu 4

Giám đốc có lương tháng 60000 (nghìn đồng). Trong kết quả dưới đây, `luong_nam` của giám đốc bằng bao nhiêu?

```sql
SELECT full_name, salary * 12 AS luong_nam
FROM employees;
```

- A. 60000
- B. 72000
- C. 720000
- D. 5000

**Đáp án: C.** 60000 × 12 = 720000 nghìn đồng, tức 720 triệu đồng một năm.

**Kết quả:**

| full_name | luong_nam |
|---|---|
| Nguyễn Minh Quân | 720000 |
| Trần Thu Hà | 420000 |
| Lê Hoàng Nam | 456000 |

*… và 14 dòng nữa*

### Câu 5

Vì sao alias dùng được trong `ORDER BY` nhưng không nên dùng trong `WHERE`?

- A. Vì `WHERE` không chấp nhận chữ thường
- B. Vì theo thứ tự xử lý, `WHERE` diễn ra trước `SELECT`, còn `ORDER BY` diễn ra sau
- C. Vì `ORDER BY` không phân biệt hoa thường
- D. Vì alias chỉ dùng được với số

**Đáp án: B.** Alias được tạo ở bước `SELECT`; lúc `WHERE` chạy, alias chưa tồn tại.

## Thực hành

### Bài 1. Lương năm của nhân viên

Hiển thị họ tên, lương tháng và lương năm (lương tháng × 12) của mọi nhân viên. Đặt tên các cột lần lượt là `ho_ten`, `luong_thang`, `luong_nam`.

Gợi ý: cả ba cột đều cần `AS`; cột thứ ba là biểu thức `salary * 12`.

**Lời giải**

```sql
SELECT full_name AS ho_ten,
       salary AS luong_thang,
       salary * 12 AS luong_nam
FROM employees;
```

**Kết quả:**

| ho_ten | luong_thang | luong_nam |
|---|---|---|
| Nguyễn Minh Quân | 60000 | 720000 |
| Trần Thu Hà | 35000 | 420000 |
| Lê Hoàng Nam | 38000 | 456000 |
| Phạm Ngọc Lan | 32000 | 384000 |
| Võ Đức Thịnh | 25000 | 300000 |

*… và 12 dòng nữa*

Nếu bạn quên alias ở cột thứ ba, dữ liệu vẫn đúng nhưng tên cột sẽ là biểu thức `(salary * 12)` thay vì `luong_nam`.

### Bài 2. Giá sau thuế

Hiển thị tên sản phẩm, giá, và giá sau thuế VAT 10% (giá × 1.1). Đặt tên cột thứ ba là `gia_sau_thue`.

Gợi ý: số thập phân trong SQL viết bằng dấu chấm, và SQL không có ký hiệu `%`: 10% được viết là `0.1`.

**Lời giải**

```sql
SELECT product_name, price, price * 1.1 AS gia_sau_thue
FROM products;
```

**Kết quả:**

| product_name | price | gia_sau_thue |
|---|---|---|
| Áo thun nam basic | 150 | 165.0 |
| Áo sơ mi nữ | 320 | 352.0 |
| Áo khoác gió | 450 | 495.0 |
| Quần jean nam | 420 | 462.0 |
| Quần short thể thao | 180 | 198.0 |
| Điện thoại Nova 5 | 5990 | 6589.0 |

*… và 14 dòng nữa*

Viết `price + price * 0.1` cũng cho kết quả giống hệt. Sản phẩm chưa có giá thì giá sau thuế cũng là `NULL`.
