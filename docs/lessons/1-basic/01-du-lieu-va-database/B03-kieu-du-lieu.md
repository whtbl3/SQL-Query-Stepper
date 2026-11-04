# Kiểu dữ liệu: chuỗi, số, ngày giờ

*3 phút đọc*

Trên màn hình, số `10` và chuỗi `'10'` trông giống hệt nhau. Nhưng nếu hỏi máy tính "10 có lớn hơn 9 không?", câu trả lời lại phụ thuộc vào việc đó là số hay chuỗi. Với số, câu trả lời là có. Với chuỗi, câu trả lời là… không. Nghe lạ, nhưng đó là chuyện xảy ra hằng ngày với những ai không để ý đến **kiểu dữ liệu**.

Trong bài này, bạn sẽ làm quen với các kiểu dữ liệu chính trong SQL, cách viết giá trị của từng kiểu, và lý do vì sao chọn đúng kiểu lại quan trọng đến vậy.

## Mỗi cột có một kiểu dữ liệu

Khi một bảng được tạo ra, mỗi cột được khai báo một **kiểu dữ liệu**, và mọi giá trị trong cột đó đều phải đúng kiểu. Bạn có thể xem kiểu của từng cột trong bảng `orders` bằng lệnh `DESCRIBE`:

```sql
DESCRIBE orders;
```

**Kết quả:**

| column_name | column_type | null | key | default | extra |
|---|---|---|---|---|---|
| order_id | INTEGER | NO | PRI | NULL | NULL |
| customer_id | INTEGER | NO | NULL | NULL | NULL |
| employee_id | INTEGER | YES | NULL | NULL | NULL |
| order_date | DATE | NO | NULL | NULL | NULL |
| delivered_date | DATE | YES | NULL | NULL | NULL |
| status | VARCHAR | NO | NULL | NULL | NULL |
| payment_method | VARCHAR | NO | NULL | NULL | NULL |
| total_amount | INTEGER | YES | NULL | NULL | NULL |

Cột `column_type` cho biết kiểu của từng cột: `order_id` là số nguyên (`INTEGER`), `order_date` là ngày (`DATE`), `status` là chuỗi (`VARCHAR`)… Cột `null` cho biết cột đó có được phép để trống (`NULL`) hay không.

## Các kiểu dữ liệu thường gặp

| Nhóm | Kiểu | Ví dụ giá trị | Thường dùng cho |
|---|---|---|---|
| Chuỗi | `VARCHAR` | `'Hà Nội'`, `'delivered'` | tên, địa chỉ, mã trạng thái |
| Số nguyên | `INTEGER` | `150`, `-3` | số lượng, mã định danh, tiền không có phần lẻ |
| Số thập phân | `DECIMAL`, `DOUBLE` | `9.5`, `0.25` | tỉ lệ, đơn giá có phần lẻ |
| Ngày | `DATE` | `DATE '2024-01-05'` | ngày đặt hàng, ngày vào làm |
| Ngày giờ | `TIMESTAMP` | `TIMESTAMP '2024-01-05 08:30:00'` | thời điểm chính xác tới giây |
| Đúng/sai | `BOOLEAN` | `TRUE`, `FALSE` | các cờ đánh dấu |

Có hai kiểu số thập phân với mục đích khác nhau. `DECIMAL` lưu số **chính xác**, rất hợp với tiền bạc. `DOUBLE` lưu số **gần đúng**: tính toán nhanh, nhưng đôi khi sai lệch rất nhỏ ở những chữ số cuối cùng.

## Viết giá trị cho đúng kiểu

Mỗi kiểu dữ liệu có cách viết riêng:

- **Chuỗi** đặt trong **nháy đơn**: `'Hà Nội'`.
- **Số** viết trực tiếp, phần thập phân dùng **dấu chấm**: `9.5` chứ không phải `9,5`.
- **Ngày** viết theo thứ tự năm-tháng-ngày, có từ khóa `DATE` phía trước: `DATE '2024-01-05'`.

Bạn có thể dùng `SELECT` để hiển thị các giá trị như vậy mà không cần bảng nào. Từ khóa `AS` đặt tên cho cột kết quả; bạn sẽ học kỹ về nó ở bài B05.

```sql
SELECT 'Hà Nội' AS chuoi, 150 AS so_nguyen, 9.5 AS so_thap_phan, DATE '2024-01-05' AS ngay, TRUE AS dung_sai;
```

**Kết quả:**

| chuoi | so_nguyen | so_thap_phan | ngay | dung_sai |
|---|---|---|---|---|
| Hà Nội | 150 | 9.5 | 2024-01-05 | true |

> **Lưu ý.** Trong SQL, nháy đơn và nháy kép có ý nghĩa khác nhau. Nháy **đơn** dành cho chuỗi; nháy **kép** dành cho **tên** (tên cột, tên bảng). Nếu bạn viết `"Hà Nội"`, hệ thống sẽ đi tìm một cột tên là "Hà Nội" và báo lỗi vì không thấy.

```sql
SELECT "Hà Nội" AS thanh_pho;
```

**Lỗi**

```text
Binder Error: Referenced column "Hà Nội" was not found because the FROM clause is missing
```

## Kiểu dữ liệu quyết định cách so sánh

Quay lại câu đố ở đầu bài. Hãy so sánh số với số, và chuỗi với chuỗi:

```sql
SELECT 10 < 9 AS so_sanh_so, '10' < '9' AS so_sanh_chuoi;
```

**Kết quả:**

| so_sanh_so | so_sanh_chuoi |
|---|---|
| false | true |

Với số, hệ thống so sánh **giá trị**: 10 lớn hơn 9, nên `10 < 9` là sai (`false`). Với chuỗi, hệ thống so sánh **từng ký tự từ trái sang phải**, giống như xếp từ trong từ điển: ký tự đầu tiên `'1'` đứng trước `'9'`, nên `'10'` được coi là "nhỏ hơn" `'9'`.

Chính vì vậy, giá tiền, số lượng và mọi thứ cần so sánh lớn nhỏ hay cộng trừ phải được lưu bằng kiểu số. Nếu lưu bằng chuỗi, danh sách sản phẩm sắp xếp theo giá sẽ đặt sản phẩm giá 1000 đứng trước sản phẩm giá 200.

## Kiểu dữ liệu giúp chặn dữ liệu sai

Một giá trị kiểu `DATE` phải là một ngày có thật. Ngày 30 tháng 2 không tồn tại, nên hệ thống báo lỗi ngay khi bạn viết nó:

```sql
SELECT DATE '2024-02-30' AS ngay;
```

**Lỗi**

```text
Conversion Error: date field value out of range: "2024-02-30"
```

Nếu ngày được lưu bằng chuỗi, `'2024-02-30'` sẽ được chấp nhận một cách vui vẻ, và lỗi chỉ lộ ra vào lúc tệ nhất: khi ai đó cần tính "đơn hàng này đã giao được bao nhiêu ngày". Chọn đúng kiểu dữ liệu là cách đơn giản nhất để database bảo vệ dữ liệu cho bạn.

> **Trên các hệ khác.** MySQL ở chế độ mặc định chấp nhận nháy kép cho chuỗi, nhưng PostgreSQL, SQL Server và môi trường học thì không; hãy luôn dùng nháy đơn. Lệnh `DESCRIBE` có trên MySQL và môi trường học; PostgreSQL dùng cách khác để xem cấu trúc bảng (bạn sẽ học ở khóa Advanced). Tên kiểu cũng có khác biệt nhỏ, ví dụ MySQL thường yêu cầu ghi độ dài cho `VARCHAR(n)`.

## Kết luận

Kiểu dữ liệu cho hệ thống biết một giá trị **là gì** và **được đối xử thế nào**. Hãy nhớ:

- mỗi cột có một kiểu dữ liệu, và mọi giá trị trong cột phải đúng kiểu;
- các kiểu chính: chuỗi `VARCHAR`, số nguyên `INTEGER`, số thập phân `DECIMAL`/`DOUBLE`, ngày `DATE`, ngày giờ `TIMESTAMP`, đúng/sai `BOOLEAN`;
- chuỗi dùng nháy đơn, số thập phân dùng dấu chấm, ngày viết `DATE 'năm-tháng-ngày'`;
- số và chuỗi được so sánh theo cách khác nhau, nên dữ liệu dùng để tính toán phải lưu bằng kiểu số;
- kiểu dữ liệu đúng giúp chặn những giá trị vô lý, như ngày 30 tháng 2.

## Quiz

### Câu 1

Cột `order_date` (ngày đặt hàng) nên dùng kiểu dữ liệu nào?

- A. `VARCHAR`
- B. `INTEGER`
- C. `DATE`
- D. `BOOLEAN`

**Đáp án: C.** `DATE` chỉ nhận ngày có thật và cho phép so sánh, tính toán theo thời gian. Lưu bằng chuỗi (A) sẽ chấp nhận cả những ngày không tồn tại.

### Câu 2

Câu lệnh sau trả về gì?

```sql
SELECT '10' < '9' AS kq;
```

- A. `true`
- B. `false`
- C. `NULL`
- D. Báo lỗi

**Đáp án: A.** Đây là so sánh chuỗi: ký tự đầu `'1'` đứng trước `'9'`, nên `'10'` "nhỏ hơn" `'9'`.

**Kết quả:**

| kq |
|---|
| true |

### Câu 3

Cách viết nào là một **chuỗi** hợp lệ trong SQL chuẩn?

- A. `"Hà Nội"`
- B. `'Hà Nội'`
- C. `Hà Nội`
- D. `DATE 'Hà Nội'`

**Đáp án: B.** Chuỗi đặt trong nháy đơn. Nháy kép (A) dùng cho tên cột, tên bảng; không có nháy (C) thì hệ thống hiểu là tên; D là cú pháp của giá trị ngày nhưng nội dung không phải ngày.

### Câu 4

Câu lệnh sau cho kết quả gì?

```sql
SELECT DATE '2024-02-30' AS ngay;
```

- A. `2024-03-01`
- B. `2024-02-29`
- C. `NULL`
- D. Báo lỗi

**Đáp án: D.** Tháng 2 không có ngày 30. Kiểu `DATE` chỉ chấp nhận ngày có thật, và hệ thống không tự "làm tròn" sang ngày gần nhất.

**Lỗi**

```text
Conversion Error: date field value out of range: "2024-02-30"
```

### Câu 5

Bạn viết `SELECT 9,5 AS diem;` với ý định hiển thị điểm 9,5. Chuyện gì xảy ra?

- A. Hiển thị đúng 9,5
- B. Hệ thống hiểu `9` và `5` là hai giá trị riêng, tạo thành hai cột
- C. Báo lỗi vì không có dấu phẩy trong SQL
- D. Hiển thị 95

**Đáp án: B.** Dấu phẩy trong `SELECT` dùng để ngăn cách các cột. Số thập phân phải viết bằng dấu chấm: `9.5`.

## Thực hành

### Bài 1. Kiểu dữ liệu của bảng sản phẩm

Xem kiểu dữ liệu các cột của bảng `products`. Cột nào là chuỗi, cột nào là số?

Gợi ý: dùng lệnh xem cấu trúc bảng đã giới thiệu trong bài, rồi đọc cột `column_type`.

**Lời giải**

```sql
DESCRIBE products;
```

**Kết quả:**

| column_name | column_type | null | key | default | extra |
|---|---|---|---|---|---|
| product_id | INTEGER | NO | PRI | NULL | NULL |
| product_name | VARCHAR | NO | NULL | NULL | NULL |
| category_id | INTEGER | YES | NULL | NULL | NULL |
| supplier_id | INTEGER | YES | NULL | NULL | NULL |
| price | INTEGER | YES | NULL | NULL | NULL |
| stock | INTEGER | NO | NULL | NULL | NULL |

`product_name` là chuỗi (`VARCHAR`); năm cột còn lại (`product_id`, `category_id`, `supplier_id`, `price`, `stock`) đều là số nguyên (`INTEGER`). Cột `price` được phép `NULL` vì có sản phẩm chưa được định giá.

### Bài 2. Viết giá trị đúng kiểu

Viết một câu `SELECT` (không dùng bảng nào) trả về một dòng gồm 4 cột: chuỗi `SQL` đặt tên `mon_hoc`, số nguyên `2024` đặt tên `nam`, số thập phân `9.5` đặt tên `diem`, và ngày 31/12/2024 đặt tên `ngay_thi`.

Gợi ý: các giá trị cách nhau bởi dấu phẩy, đặt tên bằng `AS`; chuỗi dùng nháy đơn, ngày dùng dạng `DATE 'năm-tháng-ngày'`.

**Lời giải**

```sql
SELECT 'SQL' AS mon_hoc, 2024 AS nam, 9.5 AS diem, DATE '2024-12-31' AS ngay_thi;
```

**Kết quả:**

| mon_hoc | nam | diem | ngay_thi |
|---|---|---|---|
| SQL | 2024 | 9.5 | 2024-12-31 |

Nếu bạn viết `'2024-12-31'` mà thiếu từ khóa `DATE`, kết quả trông giống hệt nhưng cột `ngay_thi` lại là chuỗi, không phải ngày. Còn nếu viết `9,5`, kết quả sẽ thừa một cột.
