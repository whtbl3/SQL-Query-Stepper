# CREATE TABLE và kiểu dữ liệu

*5 phút đọc*

Cửa hàng chuẩn bị chạy các chương trình khuyến mãi: giảm giá dịp năm mới, giảm giá cuối mùa, mỗi chương trình có tên, ngày bắt đầu, ngày kết thúc và mức giảm. Thông tin này chưa có ở bảng nào trong database, nên bạn cần tạo một bảng mới.

Tạo bảng nghe có vẻ chỉ là đặt tên cho vài cột. Nhưng mỗi cột cần một **kiểu dữ liệu**, và lựa chọn kiểu ảnh hưởng đến mọi thứ về sau: dữ liệu sai có bị chặn lại không, phép tính tiền có chính xác không, so sánh ngày có đúng không. Bài này giới thiệu câu lệnh `CREATE TABLE` và cách chọn kiểu cho từng cột.

## Cú pháp CREATE TABLE

```sql
CREATE TABLE tên_bảng (
    tên_cột_1  kiểu_dữ_liệu,
    tên_cột_2  kiểu_dữ_liệu,
    ...
);
```

Đây là bảng khuyến mãi đầu tiên:

```sql
CREATE TABLE khuyen_mai (
    ma_km           INTEGER,
    ten_km          VARCHAR,
    ngay_bat_dau    DATE,
    ngay_ket_thuc   DATE,
    phan_tram_giam  DECIMAL(5, 2),
    dang_ap_dung    BOOLEAN
);
```

✓ Lệnh chạy thành công.

Câu lệnh không trả về dòng nào; nó chỉ tạo ra một bảng mới, còn trống. Bạn có thể xem cấu trúc của bảng bằng `DESCRIBE`, câu lệnh bạn đã gặp ở bài B03:

```sql
DESCRIBE khuyen_mai;
```

**Kết quả:**

| column_name | column_type | null | key | default | extra |
|---|---|---|---|---|---|
| ma_km | INTEGER | YES | NULL | NULL | NULL |
| ten_km | VARCHAR | YES | NULL | NULL | NULL |
| ngay_bat_dau | DATE | YES | NULL | NULL | NULL |
| ngay_ket_thuc | DATE | YES | NULL | NULL | NULL |
| phan_tram_giam | DECIMAL(5,2) | YES | NULL | NULL | NULL |
| dang_ap_dung | BOOLEAN | YES | NULL | NULL | NULL |

Mỗi dòng của kết quả là một cột của bảng, kèm kiểu dữ liệu. Các cột còn lại của kết quả, như `null` hay `key`, nói về những **ràng buộc** của cột; bạn sẽ học về chúng ở bài A03 và A17.

Để có dữ liệu thử, hãy thêm một chương trình khuyến mãi bằng `INSERT`. Bạn sẽ học kỹ câu lệnh này ở bài A07; lúc này, chỉ cần biết rằng các giá trị được liệt kê theo đúng thứ tự các cột:

```sql
INSERT INTO khuyen_mai
VALUES (1, 'Mừng năm mới', DATE '2026-01-01', DATE '2026-01-15', 10, TRUE);
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT * FROM khuyen_mai;
```

**Kết quả:**

| ma_km | ten_km | ngay_bat_dau | ngay_ket_thuc | phan_tram_giam | dang_ap_dung |
|---|---|---|---|---|---|
| 1 | Mừng năm mới | 2026-01-01 | 2026-01-15 | 10.00 | true |

Hãy để ý cột `phan_tram_giam`: bạn nhập `10`, nhưng bảng lưu `10.00`, vì kiểu `DECIMAL(5, 2)` luôn giữ đúng hai chữ số thập phân.

## Chọn kiểu cho từng cột

Ở bài B03, bạn đã làm quen với các kiểu dữ liệu khi **đọc** bảng. Khi **tạo** bảng, đây là những lựa chọn phổ biến nhất:

| Loại thông tin | Kiểu nên dùng | Ví dụ |
|---|---|---|
| Mã, số lượng, số đếm | `INTEGER` (hoặc `BIGINT` nếu có thể vượt khoảng 2 tỷ) | mã khuyến mãi, số lượng tồn |
| Tiền, tỷ lệ cần chính xác | `DECIMAL(p, s)`: p chữ số, trong đó s chữ số sau dấu phẩy | giá, phần trăm giảm |
| Chữ | `VARCHAR`, hoặc `VARCHAR(n)` để giới hạn độ dài | tên chương trình, ghi chú |
| Ngày | `DATE` | ngày bắt đầu, ngày kết thúc |
| Thời điểm (ngày và giờ) | `TIMESTAMP` | thời điểm khách đặt hàng |
| Đúng hoặc sai | `BOOLEAN` | chương trình có đang áp dụng không |

Một nguyên tắc chung: chọn kiểu **hẹp nhất mà vẫn đủ dùng**, và chọn theo **ý nghĩa** của dữ liệu, không theo cách nó trông. Số điện thoại trông giống một con số, nhưng không ai cộng hai số điện thoại với nhau, và số 0 ở đầu sẽ bị mất nếu lưu bằng `INTEGER`; vì vậy số điện thoại nên là `VARCHAR`. Ngày tháng nên là `DATE` chứ không phải chuỗi, để so sánh `<`, `>` và các hàm ngày tháng ở bài B27 hoạt động đúng.

## Kiểu dữ liệu bảo vệ dữ liệu

Kiểu dữ liệu không chỉ mô tả cột; nó còn **chặn** những giá trị không hợp lệ. Thử thêm một chương trình với ngày tháng 13:

```sql
INSERT INTO khuyen_mai
VALUES (2, 'Ngày không tồn tại', DATE '2026-13-01', DATE '2026-13-05', 5, TRUE);
```

**Lỗi**

```text
Conversion Error: date field value out of range: "2026-13-01"
```

Hay một mức giảm quá lớn so với `DECIMAL(5, 2)`, vốn chỉ chứa được tối đa ba chữ số trước dấu phẩy:

```sql
INSERT INTO khuyen_mai
VALUES (2, 'Giảm quá tay', DATE '2026-02-01', DATE '2026-02-05', 1234.5, TRUE);
```

**Lỗi**

```text
Conversion Error: Casting value "1234.5" to type DECIMAL(5,2) failed: value is out of range!
```

Cả hai câu lệnh đều báo lỗi, và không dòng nào được thêm vào. Nếu hai cột ngày được khai báo là `VARCHAR`, chuỗi `'2026-13-01'` sẽ được lưu vào bình thường, và lỗi chỉ lộ ra rất lâu sau, khi một báo cáo nào đó tính toán sai. Chọn đúng kiểu là tuyến phòng thủ đầu tiên cho chất lượng dữ liệu.

## DECIMAL hay DOUBLE cho tiền?

Ngoài `DECIMAL`, còn có các kiểu số thực như `DOUBLE`, lưu số theo cách gần đúng để tính toán nhanh. Với tiền, sự "gần đúng" đó có thể gây rắc rối:

```sql
SELECT CAST(0.1 AS DOUBLE) + CAST(0.2 AS DOUBLE) AS so_thuc,
       CAST(0.1 AS DECIMAL(10, 2)) + CAST(0.2 AS DECIMAL(10, 2)) AS so_thap_phan;
```

**Kết quả:**

| so_thuc | so_thap_phan |
|---|---|
| 0.30000000000000004 | 0.30 |

`0.1 + 0.2` theo kiểu số thực cho ra `0.30000000000000004`. Sai số này rất nhỏ, nhưng cộng dồn qua hàng triệu giao dịch, hay khi so sánh `= 0.3`, nó sẽ gây ra những lỗi rất khó tìm. Quy tắc: **tiền dùng `DECIMAL`**; số thực chỉ dùng cho những đại lượng đo lường vốn đã gần đúng, như nhiệt độ hay tọa độ.

## Câu lệnh được xử lý như thế nào?

Khi bạn chạy một câu `INSERT`, hệ thống kiểm tra từng giá trị theo kiểu của cột tương ứng:

```sql
INSERT INTO khuyen_mai
VALUES (3, 'Xả hàng cuối mùa', DATE '2026-03-01', DATE '2026-03-31', 25.5, FALSE);
```

**Bước 1 – Đối chiếu số giá trị với số cột.** Sáu giá trị cho sáu cột, theo đúng thứ tự.

**Bước 2 – Kiểm tra và chuyển kiểu từng giá trị.** `3` hợp lệ với `INTEGER`; hai ngày hợp lệ với `DATE`; `25.5` được chuyển thành `25.50` cho `DECIMAL(5, 2)`; `FALSE` hợp lệ với `BOOLEAN`. Nếu chỉ một giá trị không hợp lệ, cả câu lệnh bị từ chối.

**Bước 3 – Ghi dòng mới vào bảng.**

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

**Kết quả:**

| ma_km | ten_km | ngay_bat_dau | ngay_ket_thuc | phan_tram_giam | dang_ap_dung |
|---|---|---|---|---|---|
| 1 | Mừng năm mới | 2026-01-01 | 2026-01-15 | 10.00 | true |
| 3 | Xả hàng cuối mùa | 2026-03-01 | 2026-03-31 | 25.50 | false |

> **Trên các hệ khác.** Với `VARCHAR(n)`, PostgreSQL, MySQL (ở chế độ chuẩn) và SQL Server đều từ chối chuỗi dài hơn n ký tự. Môi trường học thì chấp nhận `VARCHAR(n)` nhưng **không** kiểm tra độ dài: một cột `VARCHAR(3)` vẫn lưu được `'ABCDEF'`. Đừng dựa vào giới hạn độ dài trong môi trường học; nếu độ dài quan trọng, bạn sẽ học cách tự kiểm tra bằng `CHECK` ở bài A17. Ngoài ra, tên một số kiểu khác nhau giữa các hệ, chẳng hạn SQL Server dùng `BIT` thay cho `BOOLEAN`, và MySQL dùng `DATETIME` song song với `TIMESTAMP`.

## Tạo bảng từ kết quả truy vấn

Đôi khi bạn muốn lưu lại kết quả của một câu lệnh thành một bảng, chẳng hạn để giữ một bản "chụp" dữ liệu trước khi thay đổi. `CREATE TABLE … AS SELECT …` tạo bảng mới, với cột và kiểu lấy từ kết quả của câu `SELECT`:

```sql
CREATE TABLE khach_ha_noi AS
SELECT customer_id, full_name, phone
FROM customers
WHERE city = 'Hà Nội';
```

**Kết quả:**

| Count |
|---|
| 5 |

```sql
DESCRIBE khach_ha_noi;
```

**Kết quả:**

| column_name | column_type | null | key | default | extra |
|---|---|---|---|---|---|
| customer_id | INTEGER | YES | NULL | NULL | NULL |
| full_name | VARCHAR | YES | NULL | NULL | NULL |
| phone | VARCHAR | YES | NULL | NULL | NULL |

Bảng mới có 5 khách và ba cột với đúng kiểu của bảng gốc. Nhưng hãy so sánh với `DESCRIBE customers`: ở bảng gốc, `customer_id` là khóa chính và không được `NULL`; ở bảng mới, những ràng buộc đó **không** được chép theo. `CREATE TABLE … AS` chỉ chép dữ liệu và kiểu, không chép ràng buộc.

Cuối cùng, nếu tạo một bảng đã tồn tại, câu lệnh sẽ báo lỗi. Viết `CREATE TABLE IF NOT EXISTS …` để chỉ tạo khi bảng chưa có, một cách viết tiện cho những đoạn lệnh có thể chạy lại nhiều lần.

## Kết luận

`CREATE TABLE` tạo ra cấu trúc mà mọi dữ liệu sau này phải tuân theo:

- `CREATE TABLE tên (cột kiểu, …)` tạo một bảng mới, rỗng; xem cấu trúc bằng `DESCRIBE`;
- chọn kiểu theo ý nghĩa của dữ liệu: `INTEGER` cho mã và số đếm, `DECIMAL` cho tiền, `VARCHAR` cho chữ (kể cả số điện thoại), `DATE` và `TIMESTAMP` cho thời gian, `BOOLEAN` cho đúng/sai;
- kiểu dữ liệu chặn các giá trị không hợp lệ, như ngày không tồn tại hay số vượt giới hạn;
- tiền dùng `DECIMAL`, không dùng số thực, để tránh sai số;
- `CREATE TABLE … AS SELECT` tạo bảng từ kết quả truy vấn, nhưng không chép ràng buộc;
- trong môi trường học, `VARCHAR(n)` không kiểm tra độ dài; nhiều hệ khác thì có.

## Quiz

### Câu 1

Nên dùng kiểu nào cho cột số điện thoại?

- A. `INTEGER`
- B. `DECIMAL(10, 0)`
- C. `VARCHAR`
- D. `DATE`

**Đáp án: C.** Số điện thoại không dùng để tính toán, và số 0 ở đầu sẽ bị mất nếu lưu bằng kiểu số.

### Câu 2

Cột `gia` có kiểu `DECIMAL(5, 2)`. Giá trị nào **không** lưu được vào cột này?

- A. `12.5`
- B. `999.99`
- C. `1500`
- D. `0.01`

**Đáp án: C.** `DECIMAL(5, 2)` có 5 chữ số, trong đó 2 chữ số sau dấu phẩy, nên phần nguyên tối đa 3 chữ số: giá trị lớn nhất là 999.99.

### Câu 3

Vì sao nên dùng `DECIMAL` thay cho `DOUBLE` cho số tiền?

- A. Vì `DECIMAL` lưu chính xác, còn `DOUBLE` lưu gần đúng và có thể gây sai số như `0.1 + 0.2 = 0.30000000000000004`
- B. Vì `DOUBLE` không lưu được số thập phân
- C. Vì `DECIMAL` luôn chiếm ít chỗ hơn
- D. Không có khác biệt

**Đáp án: A.** Với tiền, sai số dù rất nhỏ cũng không được chấp nhận.

### Câu 4

Câu lệnh `CREATE TABLE ban_sao AS SELECT * FROM customers;` tạo ra bảng thế nào?

- A. Một bảng rỗng có cùng cấu trúc với `customers`
- B. Một bảng có cùng dữ liệu và kiểu cột, nhưng không có khóa chính và các ràng buộc của bảng gốc
- C. Một bảng giống hệt `customers`, kể cả ràng buộc
- D. Câu lệnh báo lỗi

**Đáp án: B.** `CREATE TABLE … AS` chép dữ liệu và kiểu, không chép ràng buộc.

### Câu 5

Bạn chạy một câu `INSERT` có ba giá trị hợp lệ và một ngày không tồn tại, `DATE '2026-02-30'`. Điều gì xảy ra?

- A. Ba giá trị hợp lệ được lưu, ô ngày là `NULL`
- B. Cả câu lệnh bị từ chối, không có dòng nào được thêm
- C. Ngày được tự sửa thành ngày 28/02/2026
- D. Dòng được thêm, và lỗi chỉ hiện khi đọc dữ liệu

**Đáp án: B.** Chỉ cần một giá trị không hợp lệ là cả dòng bị từ chối.

## Thực hành

### Bài 1. Phiếu nhập kho

Bộ phận kho cần một bảng ghi các lần nhập hàng, tên là `phieu_nhap`, với các cột: số phiếu (`so_phieu`), ngày nhập (`ngay_nhap`), mã sản phẩm (`product_id`), số lượng nhập (`so_luong`), đơn giá nhập (`don_gia_nhap`, tính bằng nghìn đồng, có thể có lẻ đến hai chữ số thập phân, tối đa 99999999.99) và ghi chú (`ghi_chu`). Hãy tạo bảng, thêm hai phiếu, rồi xem lại dữ liệu.

Gợi ý: chọn kiểu theo ý nghĩa của từng cột. Đơn giá có tối đa 8 chữ số trước dấu phẩy và 2 chữ số sau dấu phẩy.

**Lời giải**

```sql
CREATE TABLE phieu_nhap (
    so_phieu      INTEGER,
    ngay_nhap     DATE,
    product_id    INTEGER,
    so_luong      INTEGER,
    don_gia_nhap  DECIMAL(10, 2),
    ghi_chu       VARCHAR
);
```

✓ Lệnh chạy thành công.

```sql
INSERT INTO phieu_nhap VALUES
    (1, DATE '2026-01-05', 6, 10, 4200.5, 'Lô điện thoại đầu năm'),
    (2, DATE '2026-01-06', 1, 100, 85, NULL);
```

✓ Lệnh chạy thành công · 2 dòng bị ảnh hưởng.

```sql
SELECT * FROM phieu_nhap ORDER BY so_phieu;
```

**Kết quả:**

| so_phieu | ngay_nhap | product_id | so_luong | don_gia_nhap | ghi_chu |
|---|---|---|---|---|---|
| 1 | 2026-01-05 | 6 | 10 | 4200.50 | Lô điện thoại đầu năm |
| 2 | 2026-01-06 | 1 | 100 | 85.00 | NULL |

`DECIMAL(10, 2)` có 10 chữ số, trong đó 2 chữ số sau dấu phẩy, nên phần nguyên tối đa 8 chữ số, đúng như yêu cầu. Phiếu thứ hai không có ghi chú, nên ô đó là `NULL`. Một câu `INSERT` có thể thêm nhiều dòng cùng lúc, mỗi dòng một cặp ngoặc, cách nhau bằng dấu phẩy.

### Bài 2. Tìm lỗi trong lệnh thêm dữ liệu

Một đồng nghiệp chạy câu lệnh sau và nhận được lỗi. Hãy chạy thử, đọc thông báo lỗi, và sửa lại.

```sql
INSERT INTO phieu_nhap VALUES (3, '15/01/2026', 8, 20, 400, 'Tai nghe');
```

**Lỗi**

```text
Conversion Error: invalid date field format: "15/01/2026", expected format is (YYYY-MM-DD)
```

Gợi ý: thông báo lỗi cho biết định dạng ngày mà hệ thống mong đợi.

**Lời giải**

```sql
INSERT INTO phieu_nhap VALUES (3, DATE '2026-01-15', 8, 20, 400, 'Tai nghe');
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

Ngày phải được viết theo định dạng chuẩn `YYYY-MM-DD`, tức năm, tháng, ngày, như bạn đã học ở bài B03. Chuỗi `'15/01/2026'` theo kiểu viết thông thường của người Việt không chuyển được sang `DATE`, và nhờ cột có kiểu `DATE`, lỗi được phát hiện ngay lúc nhập, chứ không phải lúc làm báo cáo.

### Bài 3. Lưu một bảng báo cáo

Tạo bảng `dt_thang_2025` chứa doanh thu (đơn không bị hủy) của từng tháng năm 2025, đủ 12 tháng, với hai cột `thang` và `doanh_thu`. Sau đó, dùng bảng vừa tạo để tìm những tháng có doanh thu trên 5000, sắp theo tháng.

Gợi ý: phần `SELECT` chính là câu lệnh doanh thu theo tháng mà bạn đã viết nhiều lần ở khóa Intermediate.

**Lời giải**

```sql
CREATE TABLE dt_thang_2025 AS
SELECT m.month AS thang,
       COALESCE(SUM(o.total_amount), 0) AS doanh_thu
FROM months m
LEFT JOIN orders o
       ON o.order_date >= m.month_start
      AND o.order_date < m.month_start + INTERVAL '1' MONTH
      AND o.status <> 'cancelled'
WHERE m.year = 2025
GROUP BY m.month;
```

**Kết quả:**

| Count |
|---|
| 12 |

```sql
SELECT thang, doanh_thu
FROM dt_thang_2025
WHERE doanh_thu > 5000
ORDER BY thang;
```

**Kết quả:**

| thang | doanh_thu |
|---|---|
| 7 | 5990 |
| 10 | 9110 |
| 11 | 5420 |
| 12 | 7570 |

Bốn tháng có doanh thu trên 5 triệu đồng. Bảng `dt_thang_2025` là một bản chụp tại thời điểm tạo: nếu sau này có thêm đơn hàng của năm 2025, bảng sẽ **không** tự cập nhật. Đó là ưu điểm khi bạn cần lưu lại số liệu đã chốt, và là nhược điểm khi bạn cần số liệu luôn mới; ở khóa này, bạn sẽ học **view** để giải quyết trường hợp thứ hai.
