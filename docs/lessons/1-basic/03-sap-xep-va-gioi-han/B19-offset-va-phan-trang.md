# OFFSET và phân trang ổn định bằng ORDER BY

*4 phút đọc*

Trang danh sách sản phẩm trên website hiện 4 sản phẩm mỗi trang. Khách bấm "Trang 2", rồi "Trang 3"… Mỗi lần bấm, ứng dụng gửi một câu SQL mới tới database để lấy đúng 4 sản phẩm của trang đó. Nghe đơn giản, nhưng nếu câu lệnh không được viết cẩn thận, một sản phẩm có thể xuất hiện ở **cả hai** trang liền nhau, còn một sản phẩm khác thì **không bao giờ** được hiển thị.

Bài này giới thiệu `OFFSET`, mảnh ghép còn thiếu để phân trang, và cách làm cho việc phân trang luôn ổn định.

## OFFSET: bỏ qua một số dòng đầu

`LIMIT n OFFSET m` nghĩa là: bỏ qua `m` dòng đầu của kết quả đã sắp xếp, rồi lấy `n` dòng tiếp theo.

Trang 2 của danh sách sản phẩm sắp theo giá tăng dần, mỗi trang 4 sản phẩm:

```sql
SELECT product_id, product_name, price
FROM products
ORDER BY price NULLS LAST, product_id
LIMIT 4 OFFSET 4;
```

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 5 | Quần short thể thao | 180 |
| 19 | Bình giữ nhiệt 500ml | 220 |
| 10 | Sạc nhanh 20W | 250 |
| 2 | Áo sơ mi nữ | 320 |

## Công thức phân trang

![Mười hai dòng đã sắp xếp chia thành ba trang năm dòng: trang 1 là OFFSET 0 LIMIT 5, trang 2 là OFFSET 5 LIMIT 5, trang 3 là OFFSET 10 LIMIT 5 và chỉ còn 2 dòng; công thức OFFSET (n − 1) × 5](images/basic-19/phan-trang.svg)

Với trang thứ `k` (đánh số từ 1) và mỗi trang có `n` dòng:

```text
LIMIT n OFFSET (k − 1) × n
```

| Trang | Mỗi trang 4 dòng | Dòng được lấy |
|---|---|---|
| 1 | `LIMIT 4 OFFSET 0` | 1–4 |
| 2 | `LIMIT 4 OFFSET 4` | 5–8 |
| 3 | `LIMIT 4 OFFSET 8` | 9–12 |

Lưu ý rằng trang 1 là `OFFSET 0`, không phải `OFFSET 1`. Viết `OFFSET 1` cho trang 1 sẽ bỏ mất dòng đầu tiên.

## Vì sao phân trang cần thứ tự duy nhất?

Hãy để ý rằng ví dụ trên sắp theo `price` **và** `product_id`. Tại sao không chỉ sắp theo giá?

Điểm mấu chốt là: **mỗi trang là một lần chạy câu lệnh riêng biệt**. Nếu nhiều dòng **bằng nhau** ở mọi cột sắp xếp, hệ thống không hứa sẽ xếp chúng theo cùng một thứ tự ở mỗi lần chạy.

Cụ thể với dữ liệu của cửa hàng: "Áo sơ mi nữ" và "Chảo chống dính 26cm" cùng giá 320, và chúng rơi vào vị trí thứ 8 và thứ 9, đúng ranh giới giữa trang 2 và trang 3. Nếu chỉ `ORDER BY price`, lần chạy cho trang 2 có thể đặt "Áo sơ mi nữ" ở vị trí 8, còn lần chạy cho trang 3 lại đặt chính sản phẩm đó ở vị trí 9. Kết quả: "Áo sơ mi nữ" xuất hiện ở cả hai trang, còn "Chảo chống dính" biến mất.

Cách sửa rất đơn giản: thêm một cột **duy nhất**, thường là khóa chính, làm khóa sắp xếp cuối cùng. Với `ORDER BY price NULLS LAST, product_id`, mỗi sản phẩm có một vị trí cố định, nên các trang không bao giờ chồng lên nhau hay bỏ sót.

## Câu lệnh được xử lý như thế nào?

**Bước 1 – FROM products, SELECT.** Hệ thống lấy 20 sản phẩm và giữ ba cột.

**Bước 2 – ORDER BY price NULLS LAST, product_id.** Sản phẩm được sắp theo giá tăng dần; các sản phẩm cùng giá (90, 320, 650) được xếp theo mã. Nhờ vậy, thứ tự là duy nhất:

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 9 | Hộp đựng tai nghe | 90 |
| 11 | Cáp sạc USB-C | 90 |
| 17 | Ốp lưng điện thoại | 120 |
| 1 | Áo thun nam basic | 150 |
| 5 | Quần short thể thao | 180 |
| 19 | Bình giữ nhiệt 500ml | 220 |
| 10 | Sạc nhanh 20W | 250 |
| 2 | Áo sơ mi nữ | 320 |
| 14 | Chảo chống dính 26cm | 320 |
| 4 | Quần jean nam | 420 |
| 3 | Áo khoác gió | 450 |
| 8 | Tai nghe Bluetooth Q2 | 650 |
| 13 | Bộ dao nhà bếp | 650 |
| 15 | Máy xay sinh tố | 990 |
| 16 | Tai nghe chụp tai Studio | 1290 |
| 12 | Nồi chiên không dầu | 1890 |
| 20 | Đồng hồ thông minh Fit | 2490 |
| 6 | Điện thoại Nova 5 | 5990 |
| 7 | Điện thoại Nova 5 Pro | 8990 |
| 18 | Áo len cổ lọ | NULL |

**Bước 3 – OFFSET 4.** Bốn dòng đầu (trang 1) bị bỏ qua, còn 16 dòng. Dưới đây là 6 dòng đầu trong số đó:

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 5 | Quần short thể thao | 180 |
| 19 | Bình giữ nhiệt 500ml | 220 |
| 10 | Sạc nhanh 20W | 250 |
| 2 | Áo sơ mi nữ | 320 |
| 14 | Chảo chống dính 26cm | 320 |
| 4 | Quần jean nam | 420 |

*… và 10 dòng nữa*

**Bước 4 – LIMIT 4.** Lấy 4 dòng tiếp theo. Đó chính là trang 2.

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 5 | Quần short thể thao | 180 |
| 19 | Bình giữ nhiệt 500ml | 220 |
| 10 | Sạc nhanh 20W | 250 |
| 2 | Áo sơ mi nữ | 320 |

## Khi đã hết dữ liệu

Bảng có 20 sản phẩm. Trang 6 với 4 sản phẩm mỗi trang cần `OFFSET 20`, tức là bỏ qua cả 20 dòng, nên không còn gì để lấy:

```sql
SELECT product_id, product_name
FROM products
ORDER BY price NULLS LAST, product_id
LIMIT 4 OFFSET 20;
```

**Kết quả:**

*(Không có dòng nào)*

| product_id | product_name |
|---|---|

Đây không phải lỗi. Ứng dụng có thể dựa vào kết quả rỗng để biết đã hết dữ liệu và ẩn nút "Trang sau".

> **Bạn có biết?** `OFFSET` càng lớn thì truy vấn càng chậm: để lấy trang thứ 1000, hệ thống vẫn phải sắp xếp và đi qua 999 trang trước đó rồi mới bỏ chúng đi. Các website rất lớn dùng một kỹ thuật khác, đại ý là "lấy tiếp những dòng đứng sau dòng cuối cùng của trang trước". Với những danh sách vừa phải như của cửa hàng, `OFFSET` hoàn toàn ổn.

> **Trên các hệ khác.** Cú pháp chuẩn SQL cho phân trang là `OFFSET 4 ROWS FETCH NEXT 4 ROWS ONLY`, được SQL Server (từ bản 2012), Oracle (từ bản 12c), PostgreSQL và môi trường học hỗ trợ. MySQL còn có cách viết `LIMIT 4, 4` (số đầu là offset, số sau là số dòng); cách này dễ nhầm và không chạy trên hệ khác, nên hãy dùng `LIMIT ... OFFSET ...`.

## Kết luận

Phân trang tưởng đơn giản nhưng cần làm cẩn thận. Hãy nhớ:

- `LIMIT n OFFSET m` bỏ qua `m` dòng đầu rồi lấy `n` dòng;
- trang `k` với `n` dòng mỗi trang là `LIMIT n OFFSET (k − 1) × n`; trang 1 là `OFFSET 0`;
- mỗi trang là một lần chạy riêng, nên `ORDER BY` phải cho thứ tự **duy nhất**;
- luôn kết thúc `ORDER BY` bằng một cột duy nhất, thường là khóa chính;
- trang vượt quá dữ liệu trả về kết quả rỗng, không báo lỗi.

## Quiz

### Câu 1

Mỗi trang có 10 dòng. Trang 3 cần `OFFSET` bao nhiêu?

- A. 3
- B. 10
- C. 20
- D. 30

**Đáp án: C.** (3 − 1) × 10 = 20: bỏ qua 20 dòng của trang 1 và trang 2.

### Câu 2

Sắp theo giá tăng dần (khóa phụ `product_id`), 5 sản phẩm đầu tiên có mã là 9, 11, 17, 1, 5. Dòng **đầu tiên** của kết quả là sản phẩm nào?

```sql
SELECT product_id, price
FROM products
ORDER BY price NULLS LAST, product_id
LIMIT 3 OFFSET 2;
```

- A. 9
- B. 11
- C. 17
- D. 1

**Đáp án: C.** Bỏ qua 2 dòng đầu (9 và 11), rồi lấy 3 dòng tiếp theo: 17, 1, 5.

**Kết quả:**

| product_id | price |
|---|---|
| 17 | 120 |
| 1 | 150 |
| 5 | 180 |

### Câu 3

Vì sao nên thêm `product_id` vào cuối `ORDER BY price, product_id` khi phân trang?

- A. Để câu lệnh chạy nhanh hơn
- B. Để mỗi dòng có một vị trí duy nhất, các trang không trùng lặp hay bỏ sót khi có giá bằng nhau
- C. Vì `OFFSET` bắt buộc phải có khóa chính
- D. Để sắp xếp giảm dần

**Đáp án: B.** Khi giá trùng nhau, thứ tự giữa các dòng đó không được đảm bảo giữa các lần chạy; một cột duy nhất phá thế "hòa".

### Câu 4

Bảng `products` có 20 dòng. Câu lệnh sau cho kết quả gì?

```sql
SELECT product_id
FROM products
ORDER BY product_id
LIMIT 5 OFFSET 20;
```

- A. 5 dòng cuối cùng
- B. 0 dòng
- C. Thông báo lỗi vì vượt quá số dòng
- D. 1 dòng

**Đáp án: B.** Bỏ qua 20 dòng thì không còn dòng nào. Đây không phải lỗi.

**Kết quả:**

*(Không có dòng nào)*

| product_id |
|---|

### Câu 5

Câu lệnh nào lấy đúng **trang 1** với 5 dòng mỗi trang?

- A. `LIMIT 5 OFFSET 1`
- B. `LIMIT 5 OFFSET 0`
- C. `LIMIT 1 OFFSET 5`
- D. `LIMIT 5 OFFSET 5`

**Đáp án: B.** Trang 1 không bỏ qua dòng nào. A bỏ mất dòng đầu tiên; D là trang 2.

## Thực hành

### Bài 1. Trang 2 danh sách khách hàng

Danh sách khách hàng được sắp theo ngày tham gia (cũ trước), mỗi trang 5 khách. Hiển thị **trang 2**: `customer_id`, `full_name`, `joined_date`.

Gợi ý: trang 2 với 5 dòng mỗi trang là `OFFSET (2 − 1) × 5`; thêm `customer_id` làm khóa phụ để phân trang ổn định.

**Lời giải**

```sql
SELECT customer_id, full_name, joined_date
FROM customers
ORDER BY joined_date, customer_id
LIMIT 5 OFFSET 5;
```

**Kết quả:**

| customer_id | full_name | joined_date |
|---|---|---|
| 6 | Vũ Thị Em | 2023-06-18 |
| 7 | Đỗ Văn Giang | 2023-07-22 |
| 8 | Bùi Thị Hạnh | 2023-09-01 |
| 9 | Ngô Quốc Khánh | 2024-01-10 |
| 10 | Dương Thị Lan | 2024-03-15 |

Trang 2 gồm khách 6 đến khách 10. Một nhầm lẫn hay gặp là viết `LIMIT 5 OFFSET 2`: `OFFSET` là số **dòng** được bỏ qua, không phải số trang.

### Bài 2. Trang 3 sản phẩm theo giá giảm dần

Danh sách sản phẩm sắp theo giá giảm dần, sản phẩm chưa có giá ở cuối, mỗi trang 6 sản phẩm. Hiển thị **trang 3**: `product_id`, `product_name`, `price`. Việc phân trang phải ổn định.

Gợi ý: `OFFSET (3 − 1) × 6 = 12`; có nhiều sản phẩm cùng giá nên cần khóa phụ duy nhất.

**Lời giải**

```sql
SELECT product_id, product_name, price
FROM products
ORDER BY price DESC NULLS LAST, product_id
LIMIT 6 OFFSET 12;
```

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 10 | Sạc nhanh 20W | 250 |
| 19 | Bình giữ nhiệt 500ml | 220 |
| 5 | Quần short thể thao | 180 |
| 1 | Áo thun nam basic | 150 |
| 17 | Ốp lưng điện thoại | 120 |
| 9 | Hộp đựng tai nghe | 90 |

Trang 3 kết thúc bằng sản phẩm 9 (giá 90), còn sản phẩm 11 cùng giá 90 thuộc trang 4. Thiếu `product_id` trong `ORDER BY`, hai sản phẩm này có thể đổi chỗ cho nhau giữa các lần chạy, và một trong hai sẽ xuất hiện ở cả trang 3 lẫn trang 4.
