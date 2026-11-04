# CAST và lỗi chuyển kiểu

*3 phút đọc*

Dữ liệu từ file Excel hay từ form trên website thường về tay bạn dưới dạng chuỗi: `'150'`, `'2024-03-01'`. Trông như số, như ngày, nhưng với database, chúng vẫn chỉ là chuỗi ký tự. Muốn cộng trừ, so sánh hay sắp xếp đúng, bạn phải chuyển chúng sang đúng kiểu dữ liệu. Và khi một giá trị không thể chuyển được, câu lệnh sẽ dừng lại với một thông báo lỗi.

Bài này giới thiệu cách chuyển kiểu bằng `CAST`, cách đọc lỗi chuyển kiểu, và một loại dữ liệu "trông như số nhưng không nên là số".

## Cú pháp của CAST

```sql
CAST(giá_trị AS kiểu_mới)
```

Một vài ví dụ thường gặp:

```sql
SELECT CAST('150' AS INTEGER) + 1 AS chuoi_sang_so,
       CAST(1290 AS VARCHAR) || ' nghìn đồng' AS so_sang_chuoi,
       CAST('2024-03-01' AS DATE) AS chuoi_sang_ngay,
       CAST(2.7 AS INTEGER) AS thap_phan_sang_nguyen;
```

**Kết quả:**

| chuoi_sang_so | so_sang_chuoi | chuoi_sang_ngay | thap_phan_sang_nguyen |
|---|---|---|---|
| 151 | 1290 nghìn đồng | 2024-03-01 | 3 |

Hãy để ý cột cuối: chuyển số thập phân sang số nguyên trong môi trường học sẽ **làm tròn** (2.7 thành 3), chứ không cắt bỏ phần lẻ.

## Không có chuyển kiểu "ngầm" giữa chuỗi và số

Một số hệ quản trị tự đoán ý bạn khi bạn cộng một chuỗi với một số. Môi trường học thì không, và báo lỗi:

```sql
SELECT '10' + 5 AS ket_qua;
```

**Lỗi**

```text
Binder Error: Could not choose a best candidate function for the function call "+(STRING_LITERAL, INTEGER_LITERAL)". In order to select one, please add explicit type casts.
	Candidate functions:
	"+"("left" DATE, "right" INTEGER, /) -> DATE
	"+"("left" INTEGER, "right" INTEGER, /) -> INTEGER
```

Cách sửa là chuyển kiểu một cách tường minh: `CAST('10' AS INTEGER) + 5`. Viết rõ `CAST` có hai cái lợi: người đọc biết bạn **chủ ý** chuyển kiểu, và câu lệnh chạy giống nhau trên mọi hệ.

## Khi CAST thất bại

Nếu một giá trị không thể chuyển sang kiểu đích, hệ thống báo **lỗi chuyển kiểu** và **dừng toàn bộ câu lệnh**:

```sql
SELECT CAST('abc' AS INTEGER) AS ket_qua;
```

**Lỗi**

```text
Conversion Error: Could not convert string 'abc' to INT32
```

```sql
SELECT CAST('2024-13-01' AS DATE) AS ket_qua;
```

**Lỗi**

```text
Conversion Error: date field value out of range: "2024-13-01"
```

Hãy tập đọc thông báo lỗi: tên lỗi (`Conversion Error`), giá trị gây lỗi, và kiểu đích. Khi gặp lỗi này trên dữ liệu thật, bạn cần tìm ra dòng có giá trị bất thường trước khi chuyển kiểu cả cột.

> **Lưu ý.** Chỉ cần **một** dòng có giá trị không hợp lệ là bạn không nhận được kết quả nào, dù hàng nghìn dòng còn lại đều đúng.

`CAST` với `NULL` thì không có gì bất ngờ: `CAST(NULL AS INTEGER)` vẫn là `NULL`. Một giá trị chưa biết thì ở kiểu nào cũng vẫn là chưa biết.

## Câu lệnh được xử lý như thế nào?

Lấy ví dụ tạo cột mô tả cho ba đơn hàng đầu tiên:

```sql
SELECT order_id,
       'Đơn #' || CAST(order_id AS VARCHAR) || ': ' || CAST(total_amount AS VARCHAR) || ' nghìn đồng' AS mo_ta
FROM orders
WHERE order_id <= 3
ORDER BY order_id;
```

**Bước 1 – FROM orders, WHERE order_id <= 3.** Hệ thống lấy 3 đơn hàng.

**Bước 2 – SELECT.** Với từng dòng, `order_id` và `total_amount` được chuyển sang chuỗi, rồi ghép với các phần chữ.

**Bước 3 – ORDER BY order_id.**

**Kết quả:**

| order_id | mo_ta |
|---|---|
| 1 | Đơn #1: 480 nghìn đồng |
| 2 | Đơn #2: 6110 nghìn đồng |
| 3 | Đơn #3: 1890 nghìn đồng |

## Số điện thoại không phải là số

Số điện thoại, mã bưu chính hay số tài khoản ngân hàng trông giống số, nhưng chúng **không dùng để tính toán**, và số 0 ở đầu có ý nghĩa quan trọng. Chuyển chúng sang kiểu số sẽ làm mất số 0 đó:

```sql
SELECT CAST('0901234567' AS BIGINT) AS so_dien_thoai;
```

**Kết quả:**

| so_dien_thoai |
|---|
| 901234567 |

Quy tắc đơn giản: chỉ lưu bằng kiểu số những giá trị mà bạn sẽ cộng, trừ, hoặc so sánh lớn nhỏ.

Ngược lại, nếu một cột số lỡ bị lưu dạng chuỗi, việc sắp xếp sẽ sai, vì như bạn đã thấy ở bài B03, `'10' < '9'`. Khi đó, `ORDER BY CAST(cột AS INTEGER)` mới cho thứ tự đúng.

> **Trên các hệ khác.** Khi chuyển số thập phân sang số nguyên, môi trường học, PostgreSQL và MySQL **làm tròn** (2.7 thành 3), còn SQL Server **cắt** phần lẻ (2.7 thành 2); nếu muốn chắc chắn, hãy `ROUND` hoặc `FLOOR` trước khi `CAST`. MySQL và PostgreSQL tự chuyển `'10' + 5` thành 15, môi trường học thì không. PostgreSQL và môi trường học có cách viết tắt `'150'::INTEGER`, và môi trường học cùng SQL Server có hàm `TRY_CAST` (trả `NULL` thay vì báo lỗi), nhưng các cách viết này không chạy trên mọi hệ. Riêng MySQL dùng tên kiểu khác trong `CAST`, ví dụ `CAST(x AS SIGNED)`.

## Kết luận

Chuyển kiểu đúng cách giúp dữ liệu được xử lý đúng nghĩa:

- `CAST(giá_trị AS kiểu)` chuyển giá trị sang kiểu khác;
- môi trường học không tự chuyển kiểu giữa chuỗi và số; hãy luôn viết `CAST` tường minh;
- giá trị không hợp lệ gây lỗi chuyển kiểu và dừng cả câu lệnh;
- `CAST` một giá trị `NULL` vẫn cho `NULL`;
- những giá trị như số điện thoại nên lưu dạng chuỗi, vì chuyển sang số sẽ làm mất số 0 ở đầu.

## Quiz

### Câu 1

Câu lệnh sau cho kết quả gì?

```sql
SELECT CAST('2024-02-30' AS DATE) AS ket_qua;
```

- A. 2024-03-01
- B. 2024-02-29
- C. `NULL`
- D. Lỗi chuyển kiểu

**Đáp án: D.** Ngày 30/02 không tồn tại nên không chuyển được sang `DATE`; `CAST` báo lỗi chứ không trả về `NULL`.

**Lỗi**

```text
Conversion Error: date field value out of range: "2024-02-30"
```

### Câu 2

Câu lệnh sau trả về gì?

```sql
SELECT CAST(2.7 AS INTEGER) AS ket_qua;
```

- A. 2
- B. 3
- C. 2.7
- D. Báo lỗi

**Đáp án: B.** Môi trường học làm tròn khi chuyển sang số nguyên. Trên SQL Server, kết quả lại là 2.

**Kết quả:**

| ket_qua |
|---|
| 3 |

### Câu 3

Câu lệnh sau trả về gì?

```sql
SELECT CAST('0901234567' AS BIGINT) AS ket_qua;
```

- A. `0901234567`
- B. `901234567`
- C. Báo lỗi vì có số 0 ở đầu
- D. `NULL`

**Đáp án: B.** Với kiểu số, số 0 ở đầu không mang ý nghĩa nên bị bỏ đi. Đó là lý do số điện thoại nên được lưu dạng chuỗi.

**Kết quả:**

| ket_qua |
|---|
| 901234567 |

### Câu 4

Câu lệnh `SELECT '10' + 5;` báo lỗi trong môi trường học. Cách sửa nào đúng và chạy được ở mọi hệ?

- A. `SELECT "10" + 5;`
- B. `SELECT CAST('10' AS INTEGER) + 5;`
- C. `SELECT '10' || 5;`
- D. `SELECT '10' + '5';`

**Đáp án: B.** `CAST` chuyển chuỗi sang số trước khi cộng. A dùng nháy kép nên bị hiểu là tên cột; C ghép chuỗi thành `'105'` chứ không cộng; D vẫn là chuỗi.

### Câu 5

Một cột có 1000 dòng, trong đó 999 dòng là chuỗi số hợp lệ và một dòng là `'N/A'`. Chạy `SELECT CAST(cot AS INTEGER) FROM bang;` sẽ thế nào?

- A. Trả về 999 dòng, bỏ qua dòng lỗi
- B. Trả về 1000 dòng, dòng lỗi là `NULL`
- C. Báo lỗi và không trả về kết quả nào
- D. Trả về 1000 dòng, dòng lỗi là 0

**Đáp án: C.** Một giá trị không chuyển được là đủ làm cả câu lệnh dừng lại.

## Thực hành

### Bài 1. Mô tả đơn hàng bị hủy

Tạo cột `mo_ta` cho các đơn đã hủy theo dạng `Đơn #6 - ngày 2024-03-21 - 450 nghìn đồng`. Hiển thị `order_id`, `mo_ta`, sắp theo `order_id`.

Gợi ý: chuyển `order_id`, `order_date`, `total_amount` sang `VARCHAR`, rồi ghép bằng `||` với các phần chữ.

**Lời giải**

```sql
SELECT order_id,
       'Đơn #' || CAST(order_id AS VARCHAR)
           || ' - ngày ' || CAST(order_date AS VARCHAR)
           || ' - ' || CAST(total_amount AS VARCHAR) || ' nghìn đồng' AS mo_ta
FROM orders
WHERE status = 'cancelled'
ORDER BY order_id;
```

**Kết quả:**

| order_id | mo_ta |
|---|---|
| 6 | Đơn #6 - ngày 2024-03-21 - 450 nghìn đồng |
| 12 | Đơn #12 - ngày 2024-07-19 - 1290 nghìn đồng |
| 22 | Đơn #22 - ngày 2025-04-04 - 8990 nghìn đồng |
| 30 | Đơn #30 - ngày 2025-09-27 - 990 nghìn đồng |

Hãy so sánh từng ký tự với mẫu trong đề, kể cả khoảng trắng hai bên dấu gạch. Và nhớ rằng `+` là phép cộng số; ghép chuỗi phải dùng `||` hoặc `CONCAT`.

### Bài 2. Lọc theo ngày nhận từ form

Một form báo cáo gửi lên ngày dưới dạng chuỗi `'2024-03-01'`. Viết câu lệnh lấy các đơn đặt **trước** ngày này, chuyển chuỗi sang ngày một cách tường minh. Hiển thị `order_id`, `order_date`, sắp theo `order_date`.

Gợi ý: chuyển chuỗi bằng `CAST('2024-03-01' AS DATE)`; "trước" là `<`.

**Lời giải**

```sql
SELECT order_id, order_date
FROM orders
WHERE order_date < CAST('2024-03-01' AS DATE)
ORDER BY order_date;
```

**Kết quả:**

| order_id | order_date |
|---|---|
| 1 | 2024-01-05 |
| 2 | 2024-01-18 |
| 3 | 2024-02-02 |
| 4 | 2024-02-14 |

Có 4 đơn. Hãy chuyển **chuỗi về ngày**, đừng chuyển ngày về chuỗi để so sánh. Và lưu ý định dạng: `CAST('01/03/2024' AS DATE)` sẽ báo lỗi, vì dạng chuẩn để chuyển sang ngày là năm-tháng-ngày.
