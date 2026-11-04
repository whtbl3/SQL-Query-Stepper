# Hàm chuỗi: CONCAT, ||, UPPER, LOWER, SUBSTRING, TRIM, REPLACE

*3 phút đọc*

Dữ liệu ngoài đời hiếm khi gọn gàng. Tên khách hàng lúc thì viết hoa hết, lúc thì viết thường hết, có tên còn thừa vài khoảng trắng ở đầu. Bộ phận chăm sóc khách hàng lại cần in thư mời "Kính gửi quý khách Nguyễn Văn An (Hà Nội)", còn đội kỹ thuật muốn tách ba chữ số đầu của số điện thoại để biết khách dùng nhà mạng nào.

Tất cả những việc đó đều làm được ngay trong câu `SELECT`, nhờ các **hàm chuỗi**. Bài này giới thiệu những hàm bạn sẽ dùng nhiều nhất.

## Hàm là gì?

Một **hàm** nhận một hoặc nhiều giá trị đầu vào (đặt trong ngoặc), và trả về một giá trị mới. Các hàm trong bài này được tính **riêng cho từng dòng**: 15 dòng đi vào thì 15 dòng đi ra. Dữ liệu gốc trong bảng hoàn toàn không bị thay đổi.

## Ghép chuỗi: CONCAT và ||

Có hai cách ghép nhiều chuỗi thành một:

```sql
SELECT CONCAT(full_name, ' (', city, ')') AS nhan,
       full_name || ' - ' || city AS nhan_2
FROM customers
WHERE customer_id IN (1, 8, 9);
```

**Kết quả:**

| nhan | nhan_2 |
|---|---|
| Nguyễn Văn An (Hà Nội) | Nguyễn Văn An - Hà Nội |
| Bùi Thị Hạnh (Hà Nội) | Bùi Thị Hạnh - Hà Nội |
| Ngô Quốc Khánh (Đà Nẵng) | Ngô Quốc Khánh - Đà Nẵng |

Hai cách cho kết quả như nhau, **trừ khi có `NULL`**:

- với `||` (cách viết chuẩn SQL), chỉ cần một phần là `NULL` thì cả kết quả là `NULL`;
- `CONCAT` trong môi trường học bỏ qua phần `NULL`.

Khách số 2 chưa có email, và đây là sự khác biệt:

```sql
SELECT CONCAT('Email: ', email) AS dung_concat,
       'Email: ' || email AS dung_ghep
FROM customers
WHERE customer_id = 2;
```

**Kết quả:**

| dung_concat | dung_ghep |
|---|---|
| Email:  | NULL |

> **Lưu ý.** Hãy hình dung bạn ghép thư mời `'Kính gửi ' || full_name || ', email: ' || email` cho mọi khách hàng. Với những khách chưa có email, cả thư mời sẽ là `NULL`, tức là một lá thư trống trơn. Khi ghép chuỗi, luôn tự hỏi: "có phần nào có thể là `NULL` không?". Bài I33 sẽ dạy cách thay `NULL` bằng một giá trị mặc định.

## Chữ hoa và chữ thường: UPPER, LOWER

`UPPER` chuyển chuỗi thành chữ hoa, `LOWER` chuyển thành chữ thường. Cả hai xử lý đúng chữ có dấu tiếng Việt:

```sql
SELECT UPPER('đỗ văn giang') AS chu_hoa, LOWER('PHẠM THỊ DUNG') AS chu_thuong;
```

**Kết quả:**

| chu_hoa | chu_thuong |
|---|---|
| ĐỖ VĂN GIANG | phạm thị dung |

Bạn đã gặp `LOWER` ở bài B09, khi dùng nó để tìm kiếm không phân biệt hoa thường.

## Độ dài và chuỗi con: LENGTH, SUBSTRING

- `LENGTH(s)` trả về số ký tự của chuỗi. Khoảng trắng cũng là một ký tự, và một chữ có dấu như "ế" vẫn chỉ tính là một ký tự.
- `SUBSTRING(s, bắt_đầu, số_ký_tự)` cắt ra một phần của chuỗi, bắt đầu từ vị trí `bắt_đầu`. Trong SQL, ký tự đầu tiên ở **vị trí 1**, không phải vị trí 0.

```sql
SELECT phone, LENGTH(phone) AS so_ky_tu, SUBSTRING(phone, 1, 3) AS dau_so
FROM customers
WHERE customer_id IN (1, 2, 4);
```

**Kết quả:**

| phone | so_ky_tu | dau_so |
|---|---|---|
| 0901234567 | 10 | 090 |
| 0912345678 | 10 | 091 |
| 0987654321 | 10 | 098 |

## Bỏ khoảng trắng và thay thế: TRIM, REPLACE

- `TRIM(s)` bỏ khoảng trắng ở **đầu và cuối** chuỗi. Nếu chỉ muốn bỏ ở đầu, dùng `LTRIM`; chỉ ở cuối, dùng `RTRIM`.
- `REPLACE(s, cũ, mới)` thay **mọi** chỗ xuất hiện của chuỗi `cũ` bằng chuỗi `mới`.

Trong kết quả dưới đây, dấu · biểu thị một khoảng trắng:

```sql
SELECT full_name,
       TRIM(full_name) AS bo_dau_cuoi,
       REPLACE(full_name, '  ', ' ') AS bo_hai_khoang
FROM customers
WHERE customer_id IN (3, 4, 5);
```

**Kết quả:**

| full_name | bo_dau_cuoi | bo_hai_khoang |
|---|---|---|
| '··Lê·Văn·Cường' | 'Lê·Văn·Cường' | '·Lê·Văn·Cường' |
| 'PHẠM·THỊ·DUNG·' | 'PHẠM·THỊ·DUNG' | 'PHẠM·THỊ·DUNG·' |
| 'Hoàng··Minh·Đức' | 'Hoàng··Minh·Đức' | 'Hoàng·Minh·Đức' |

*Dấu · biểu thị một khoảng trắng.*

Hãy để ý rằng `TRIM` **không** đụng tới khoảng trắng thừa ở giữa ("Hoàng··Minh·Đức"). Muốn xử lý chỗ đó, bạn cần `REPLACE`.

## Lồng các hàm vào nhau

Kết quả của hàm này có thể làm đầu vào cho hàm khác. Các hàm được tính **từ trong ra ngoài**: với `UPPER(TRIM(full_name))`, khoảng trắng được bỏ trước, rồi chuỗi mới được viết hoa.

## Câu lệnh được xử lý như thế nào?

```sql
SELECT full_name,
       LENGTH(full_name) AS do_dai_goc,
       TRIM(full_name) AS ten_gon,
       LENGTH(TRIM(full_name)) AS do_dai_moi
FROM customers
WHERE customer_id <= 5;
```

**Bước 1 – FROM customers, WHERE customer_id <= 5.** Hệ thống lấy 5 khách hàng đầu tiên.

**Bước 2 – SELECT.** Với **từng dòng**, hệ thống tính `LENGTH`, `TRIM`, rồi `LENGTH(TRIM(...))`:

**Kết quả:**

| full_name | do_dai_goc | ten_gon | do_dai_moi |
|---|---|---|---|
| 'Nguyễn·Văn·An' | 13 | 'Nguyễn·Văn·An' | 13 |
| 'trần·thị·bình' | 13 | 'trần·thị·bình' | 13 |
| '··Lê·Văn·Cường' | 14 | 'Lê·Văn·Cường' | 12 |
| 'PHẠM·THỊ·DUNG·' | 14 | 'PHẠM·THỊ·DUNG' | 13 |
| 'Hoàng··Minh·Đức' | 15 | 'Hoàng··Minh·Đức' | 15 |

*Dấu · biểu thị một khoảng trắng.*

So sánh hai cột độ dài, bạn phát hiện ngay khách số 3 và số 4 có khoảng trắng thừa ở đầu hoặc cuối, dù bằng mắt rất khó thấy. Khách số 5 không thay đổi độ dài, vì khoảng trắng thừa của khách này nằm ở giữa. Đây là một mẹo rất hữu ích khi kiểm tra chất lượng dữ liệu.

> **Trên các hệ khác.** `CONCAT` trên **MySQL** trả về `NULL` nếu bất kỳ phần nào là `NULL`, giống như `||`; PostgreSQL và môi trường học thì bỏ qua `NULL`. Bản thân `||` là phép ghép chuẩn, chạy trên PostgreSQL, Oracle, SQLite và môi trường học, nhưng trên MySQL mặc định nó lại là phép **OR**, còn SQL Server dùng `+` để ghép chuỗi. Ngoài ra, Oracle dùng `SUBSTR` thay cho `SUBSTRING`, và SQL Server dùng `LEN` thay cho `LENGTH`.

## Kết luận

Các hàm chuỗi biến `SELECT` thành một công cụ xử lý văn bản mạnh mẽ:

- `CONCAT` và `||` ghép chuỗi; với `||`, một phần `NULL` làm cả kết quả thành `NULL`;
- `UPPER`, `LOWER` đổi chữ hoa, chữ thường, xử lý đúng tiếng Việt;
- `LENGTH` đếm số ký tự, `SUBSTRING(s, bắt_đầu, số_ký_tự)` cắt chuỗi con, với vị trí đầu tiên là 1;
- `TRIM` bỏ khoảng trắng hai đầu, `REPLACE` thay thế mọi chỗ xuất hiện;
- các hàm có thể lồng vào nhau và được tính từ trong ra ngoài;
- so sánh `LENGTH` trước và sau `TRIM` là cách nhanh để phát hiện khoảng trắng thừa.

## Quiz

### Câu 1

Khách số 2 có `email` là `NULL`. Cột `ket_qua` có giá trị gì?

```sql
SELECT 'Email: ' || email AS ket_qua
FROM customers
WHERE customer_id = 2;
```

- A. `Email: `
- B. `Email: NULL`
- C. `NULL`
- D. Báo lỗi

**Đáp án: C.** Với `||`, chỉ cần một phần là `NULL` thì cả kết quả là `NULL`.

**Kết quả:**

| ket_qua |
|---|
| NULL |

### Câu 2

Câu lệnh sau trả về gì?

```sql
SELECT LENGTH('  Lê') AS do_dai;
```

- A. 2
- B. 3
- C. 4
- D. 5

**Đáp án: C.** Hai khoảng trắng cộng hai chữ "L" và "ê": 4 ký tự. Chữ có dấu vẫn chỉ tính là một ký tự.

**Kết quả:**

| do_dai |
|---|
| 4 |

### Câu 3

Câu lệnh sau trả về gì?

```sql
SELECT SUBSTRING('0901234567', 1, 4) AS ket_qua;
```

- A. `0901`
- B. `9012`
- C. `090`
- D. `4567`

**Đáp án: A.** Bắt đầu từ vị trí 1, lấy 4 ký tự.

**Kết quả:**

| ket_qua |
|---|
| 0901 |

### Câu 4

Câu lệnh sau trả về gì?

```sql
SELECT TRIM('  Hoàng  Minh  ') AS ket_qua;
```

- A. `Hoàng Minh`
- B. `Hoàng  Minh`, vẫn còn hai khoảng trắng ở giữa
- C. `HoàngMinh`
- D. `  Hoàng  Minh`

**Đáp án: B.** `TRIM` chỉ bỏ khoảng trắng ở đầu và cuối; khoảng trắng ở giữa giữ nguyên.

**Kết quả:**

| ket_qua |
|---|
| 'Hoàng··Minh' |

*Dấu · biểu thị một khoảng trắng.*

### Câu 5

Với `UPPER(TRIM(full_name))`, hàm nào được tính trước?

- A. `UPPER`
- B. `TRIM`
- C. Hai hàm được tính cùng lúc
- D. Tùy hệ quản trị

**Đáp án: B.** Các hàm lồng nhau được tính từ trong ra ngoài: `TRIM` trước, rồi `UPPER` trên kết quả của `TRIM`.

## Thực hành

### Bài 1. Nhãn khách hàng

Tạo nhãn cho mỗi khách theo dạng `Tên (Thành phố)`, ví dụ `Nguyễn Văn An (Hà Nội)`. Hiển thị `customer_id` và `nhan`, sắp theo `customer_id`.

Gợi ý: ghép bốn phần gồm tên, chuỗi `' ('`, thành phố và chuỗi `')'`. Mọi khách đều có tên và thành phố nên không lo `NULL`.

**Lời giải**

```sql
SELECT customer_id, CONCAT(full_name, ' (', city, ')') AS nhan
FROM customers
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | nhan |
|---|---|
| 1 | Nguyễn Văn An (Hà Nội) |
| 2 | trần thị bình (TP. Hồ Chí Minh) |
| 3 |   Lê Văn Cường (Đà Nẵng) |
| 4 | PHẠM THỊ DUNG  (Hà Nội) |
| 5 | Hoàng  Minh Đức (Cần Thơ) |

*… và 10 dòng nữa*

Viết `full_name || ' (' || city || ')'` cũng cho cùng kết quả. Phép ghép không tự thêm khoảng trắng, nên nếu bạn ghép với `'('` thay vì `' ('`, nhãn sẽ thành `Nguyễn Văn An(Hà Nội)`.

### Bài 2. Đầu số điện thoại

Nhà mạng được nhận biết qua 3 chữ số đầu của số điện thoại. Với các khách **có số điện thoại**, hiển thị `full_name`, `phone` và `dau_so` (3 ký tự đầu), sắp theo `dau_so` rồi theo `phone`.

Gợi ý: lọc khách có số điện thoại, rồi dùng `SUBSTRING(phone, 1, 3)`.

**Lời giải**

```sql
SELECT full_name, phone, SUBSTRING(phone, 1, 3) AS dau_so
FROM customers
WHERE phone IS NOT NULL
ORDER BY dau_so, phone;
```

**Kết quả:**

| full_name | phone | dau_so |
|---|---|---|
| Nguyễn Văn An | 0901234567 | 090 |
| trần thị bình | 0912345678 | 091 |
| Ngô Quốc Khánh | 0923456781 | 092 |
| Bùi Thị Hạnh | 0934567812 | 093 |
| Dương Thị Lan | 0945678123 | 094 |
| Trương Thị Ngân | 0956781234 | 095 |

*… và 6 dòng nữa*

Một lỗi hay gặp là viết `SUBSTRING(phone, 0, 3)` vì quen đánh số từ 0 như trong nhiều ngôn ngữ lập trình. Trong môi trường học, cách viết đó chỉ trả về 2 ký tự.

### Bài 3. Danh sách email viết thường

Hệ thống gửi thư cần email ở dạng chữ thường. Với các khách có email, hiển thị `customer_id`, `email` gốc và `email_chuan` (email viết thường, bỏ khoảng trắng ở hai đầu), sắp theo `customer_id`.

Gợi ý: lồng hai hàm `LOWER` và `TRIM`.

**Lời giải**

```sql
SELECT customer_id, email, LOWER(TRIM(email)) AS email_chuan
FROM customers
WHERE email IS NOT NULL
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | email | email_chuan |
|---|---|---|
| 1 | an.nguyen@mail.vn | an.nguyen@mail.vn |
| 3 | cuong.le@mail.vn | cuong.le@mail.vn |
| 4 | Dung.Pham@Mail.vn | dung.pham@mail.vn |
| 5 | duc.hoang@mail.vn | duc.hoang@mail.vn |
| 6 | em.vu@mail.vn | em.vu@mail.vn |

*… và 7 dòng nữa*

Khách số 4 có email gốc `Dung.Pham@Mail.vn`, sau chuẩn hóa thành `dung.pham@mail.vn`. Với dữ liệu hiện tại, bỏ `TRIM` vẫn cho cùng kết quả, nhưng email nhập tay rất hay bị thừa khoảng trắng, nên hãy giữ nó.
