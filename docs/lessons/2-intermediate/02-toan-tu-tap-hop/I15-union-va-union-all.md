# UNION và UNION ALL

*4 phút đọc*

Sắp đến Tết, đội marketing muốn gửi thiệp chúc mừng tới mọi đối tác của cửa hàng: cả khách hàng lẫn nhà cung cấp. Họ cần **một** danh sách duy nhất, gồm tên và thành phố của từng người nhận.

Vấn đề là hai nhóm này nằm ở hai bảng khác nhau, và không có khóa nào để `JOIN`: một khách hàng không "thuộc về" nhà cung cấp nào cả. Nhưng nghĩ kỹ thì bạn cũng không cần ghép cột theo chiều ngang như `JOIN`. Thứ bạn cần là **xếp chồng** các dòng theo chiều dọc: danh sách nhà cung cấp nối tiếp ngay bên dưới danh sách khách hàng. Đó là việc của các toán tử tập hợp, bắt đầu với `UNION`.

## JOIN ghép ngang, UNION xếp dọc

![JOIN đặt các cột của bảng B cạnh các cột của bảng A; UNION chồng các dòng của B dưới các dòng của A, hai bên cùng số cột và cột tương ứng cùng kiểu](images/intermediate-15/join-va-union.svg)

Hãy hình dung hai bảng kết quả như hai tờ giấy.

- `JOIN` đặt hai tờ **cạnh nhau**: mỗi dòng của kết quả có cột của cả hai bảng, và bạn cần một điều kiện để biết dòng nào ghép với dòng nào.
- `UNION` đặt hai tờ **chồng lên nhau**: kết quả có các dòng của cả hai, nhưng số cột thì không đổi. Không cần điều kiện ghép nào, chỉ cần hai tờ có cùng "khuôn" cột.

## Cú pháp và quy tắc

```sql
SELECT cột_1, cột_2 FROM bảng_A
UNION [ALL]
SELECT cột_1, cột_2 FROM bảng_B
ORDER BY ...;
```

Mỗi vế là một câu `SELECT` hoàn chỉnh, có thể có `WHERE` riêng. Để xếp chồng được, chúng phải tuân theo vài quy tắc:

- Hai câu `SELECT` phải có **cùng số cột**, và các cột tương ứng phải có kiểu dữ liệu **tương thích**.
- Các cột được ghép **theo vị trí**, không theo tên: cột thứ nhất với cột thứ nhất, cột thứ hai với cột thứ hai.
- Tên cột của kết quả lấy từ câu `SELECT` **đầu tiên**.
- `ORDER BY`, nếu có, chỉ đặt **một lần ở cuối**, và áp dụng cho toàn bộ kết quả.

## UNION ALL: giữ mọi dòng

Đây là danh sách gửi thiệp:

```sql
SELECT full_name AS ten, city, 'Khách hàng' AS loai FROM customers
UNION ALL
SELECT supplier_name, city, 'Nhà cung cấp' FROM suppliers
ORDER BY loai, ten;
```

**Kết quả:**

| ten | city | loai |
|---|---|---|
|   Lê Văn Cường | Đà Nẵng | Khách hàng |
| Bùi Thị Hạnh | Hà Nội | Khách hàng |
| Dương Thị Lan | Nha Trang | Khách hàng |
| Hoàng  Minh Đức | Cần Thơ | Khách hàng |
| Hồ Văn Phát | Cần Thơ | Khách hàng |
| Kiều Thị Quyên | Nha Trang | Khách hàng |

*… và 15 dòng nữa*

15 khách hàng cộng 6 nhà cung cấp, đúng 21 dòng. Để ý cột thứ ba: mỗi vế gắn một **giá trị hằng** (`'Khách hàng'` hoặc `'Nhà cung cấp'`) để bạn biết mỗi dòng đến từ đâu. Đây là một mẹo rất hay dùng khi xếp chồng dữ liệu từ nhiều nguồn. Cũng để ý rằng vế thứ hai không cần alias: tên cột `ten`, `city`, `loai` đã được quyết định ở vế đầu.

## UNION: loại dòng trùng

Giờ đội marketing muốn biết cửa hàng có đối tác ở **những thành phố nào**:

```sql
SELECT city FROM customers
UNION
SELECT city FROM suppliers
ORDER BY city;
```

**Kết quả:**

| city |
|---|
| Cần Thơ |
| Huế |
| Hà Nội |
| Hải Phòng |
| Nha Trang |
| TP. Hồ Chí Minh |
| Đà Nẵng |

Không có `ALL`, `UNION` sẽ **loại các dòng trùng** trên toàn bộ kết quả, giống như `DISTINCT`. 21 dòng thành phố được thu gọn còn 7: khách hàng ở 6 thành phố, nhà cung cấp ở 6 thành phố, trong đó có 5 thành phố chung.

> **Lưu ý.** "Trùng" ở đây nghĩa là trùng **cả dòng**, tức là giống nhau ở mọi cột. Trong danh sách gửi thiệp, cột `loai` khác nhau giữa khách hàng và nhà cung cấp, nên dù dùng `UNION`, một khách hàng và một nhà cung cấp cùng tên, cùng thành phố vẫn là hai dòng khác nhau.

## Câu lệnh được xử lý như thế nào?

Hãy xem lại câu lệnh tìm thành phố:

```sql
SELECT city FROM customers
UNION
SELECT city FROM suppliers
ORDER BY city;
```

**Bước 1 – Vế thứ nhất: SELECT city FROM customers.** 15 dòng, có nhiều thành phố lặp lại.

**Kết quả:**

| city |
|---|
| Hà Nội |
| TP. Hồ Chí Minh |
| Đà Nẵng |
| Hà Nội |
| Cần Thơ |
| TP. Hồ Chí Minh |

*… và 9 dòng nữa*

**Bước 2 – Vế thứ hai: SELECT city FROM suppliers.** 6 dòng.

**Kết quả:**

| city |
|---|
| Hà Nội |
| TP. Hồ Chí Minh |
| Đà Nẵng |
| Cần Thơ |
| Huế |
| Hải Phòng |

**Bước 3 – UNION.** Hai kết quả được xếp chồng thành 21 dòng, rồi các dòng giống nhau được gộp làm một. Còn lại 7 thành phố.

**Bước 4 – ORDER BY city.** Sắp xếp được áp dụng cho kết quả cuối cùng, sau khi đã xếp chồng.

**Kết quả:**

| city |
|---|
| Cần Thơ |
| Huế |
| Hà Nội |
| Hải Phòng |
| Nha Trang |
| TP. Hồ Chí Minh |
| Đà Nẵng |

## Chọn UNION hay UNION ALL?

Nguyên tắc rất đơn giản:

- Cần một danh sách **không trùng lặp**: dùng `UNION`.
- Các vế chắc chắn không trùng nhau, hoặc bạn **cần** giữ mọi dòng để đếm hay cộng: dùng `UNION ALL`. Nó cũng nhanh hơn, vì hệ thống không phải tìm và loại dòng trùng.

Trường hợp thứ hai quan trọng hơn bạn tưởng. Giả sử bạn xếp chồng tổng tiền các đơn năm 2024 với tổng tiền các đơn năm 2025, rồi định cộng chúng lại:

```sql
SELECT total_amount FROM orders WHERE order_date < DATE '2025-01-01'
UNION
SELECT total_amount FROM orders WHERE order_date >= DATE '2025-01-01'
ORDER BY total_amount;
```

**Kết quả:**

| total_amount |
|---|
| 150 |
| 450 |
| 470 |

*… và 27 dòng nữa*

Có 38 đơn, nhưng kết quả chỉ có 30 dòng. Nhiều đơn khác nhau có **cùng** số tiền, chẳng hạn đơn 4 và đơn 9 đều là 740, và `UNION` coi chúng là trùng, nên chỉ giữ một. Nếu cộng danh sách này, bạn sẽ được 69400, trong khi tổng thật là 90310. Khi số liệu sẽ được đếm hoặc cộng, hãy luôn dùng `UNION ALL`.

## Những lỗi hay gặp

**Khác số cột.** Hai vế phải có cùng số cột, nếu không câu lệnh báo lỗi:

```sql
SELECT city, full_name FROM customers
UNION
SELECT city FROM suppliers;
```

**Lỗi**

```text
Binder Error: Set operations can only apply to expressions with the same number of result columns
```

**Đảo thứ tự cột.** Lỗi này nguy hiểm hơn, vì nó **không** báo lỗi. Các cột được ghép theo vị trí, nên nếu vế thứ hai viết thành phố trước tên, thì cột `ten` của kết quả sẽ chứa tên thành phố:

```sql
SELECT full_name AS ten, city FROM customers WHERE city = 'Đà Nẵng'
UNION ALL
SELECT city, supplier_name FROM suppliers WHERE city = 'Đà Nẵng'
ORDER BY ten;
```

**Kết quả:**

| ten | city |
|---|---|
|   Lê Văn Cường | Đà Nẵng |
| Ngô Quốc Khánh | Đà Nẵng |
| Đà Nẵng | Gia dụng An Phú |

Dòng cuối có `ten` là "Đà Nẵng" và `city` là "Gia dụng An Phú". Hệ thống không thể biết bạn viết nhầm, vì cả hai cột đều là chuỗi.

**Đặt ORDER BY ở vế đầu.** `ORDER BY` chỉ được đặt một lần, ở cuối toàn bộ câu lệnh. Đặt nó trước `UNION` sẽ gây lỗi cú pháp:

```sql
SELECT city FROM customers ORDER BY city
UNION
SELECT city FROM suppliers;
```

**Lỗi**

```text
Parser Error: syntax error at or near "UNION"
```

> **Trên các hệ khác.** Khi hai cột tương ứng khác kiểu, chẳng hạn một vế là số và vế kia là chuỗi, môi trường học tự chuyển cả hai sang chuỗi, còn PostgreSQL báo lỗi vì không ghép được hai kiểu. Hãy giữ các cột tương ứng cùng kiểu, hoặc dùng `CAST` tường minh như bạn đã học ở bài B28.

## Kết luận

`UNION` và `UNION ALL` giúp bạn gom dữ liệu từ nhiều nguồn vào một danh sách:

- `JOIN` ghép cột theo chiều ngang; `UNION` xếp chồng dòng theo chiều dọc;
- hai vế phải có cùng số cột, kiểu tương thích; cột được ghép theo vị trí, tên cột lấy từ vế đầu;
- `ORDER BY` chỉ đặt một lần ở cuối, áp dụng cho toàn bộ kết quả;
- `UNION` loại các dòng trùng nhau ở mọi cột; `UNION ALL` giữ nguyên mọi dòng và chạy nhanh hơn;
- khi cần đếm hoặc cộng, hãy dùng `UNION ALL` để không mất những dòng có giá trị giống nhau;
- thêm một cột hằng vào mỗi vế để biết mỗi dòng đến từ đâu.

## Quiz

### Câu 1

Có 15 khách hàng và 6 nhà cung cấp. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT city FROM customers
UNION ALL
SELECT city FROM suppliers;
```

- A. 6
- B. 7
- C. 15
- D. 21

**Đáp án: D.** `UNION ALL` giữ mọi dòng: 15 + 6 = 21.

**Kết quả:**

| city |
|---|
| Hà Nội |
| TP. Hồ Chí Minh |
| Đà Nẵng |

*… và 18 dòng nữa*

### Câu 2

Khách hàng ở 6 thành phố, nhà cung cấp ở 6 thành phố, trong đó có 5 thành phố chung. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT city FROM customers
UNION
SELECT city FROM suppliers;
```

- A. 5
- B. 7
- C. 12
- D. 21

**Đáp án: B.** `UNION` loại trùng, nên mỗi thành phố chỉ xuất hiện một lần: 6 + 6 − 5 = 7.

**Kết quả:**

| city |
|---|
| Hà Nội |
| TP. Hồ Chí Minh |
| Đà Nẵng |
| Cần Thơ |
| Hải Phòng |
| Nha Trang |
| Huế |

### Câu 3

Trong kết quả của câu lệnh sau, cột duy nhất có tên là gì?

```sql
SELECT full_name AS ten FROM customers
UNION ALL
SELECT supplier_name AS nha_cung_cap FROM suppliers;
```

- A. `ten`
- B. `nha_cung_cap`
- C. `full_name`
- D. Câu lệnh báo lỗi vì hai alias khác nhau

**Đáp án: A.** Tên cột của kết quả lấy từ câu `SELECT` đầu tiên; alias ở vế sau bị bỏ qua.

### Câu 4

Bạn muốn **cộng** tổng tiền các đơn năm 2024 và năm 2025 bằng cách xếp chồng hai danh sách `total_amount`. Nên dùng toán tử nào?

- A. `UNION`, vì nó loại được dữ liệu trùng
- B. `UNION ALL`, vì hai đơn khác nhau có thể có cùng số tiền
- C. `JOIN`
- D. Dùng toán tử nào cũng cho cùng tổng

**Đáp án: B.** `UNION` coi hai đơn cùng 740 là "trùng" và chỉ giữ một, làm tổng bị hụt.

### Câu 5

Câu lệnh nào viết đúng?

- A. `SELECT city FROM customers ORDER BY city UNION SELECT city FROM suppliers;`
- B. `SELECT city FROM customers UNION SELECT city FROM suppliers ORDER BY city;`
- C. `SELECT city FROM customers UNION ORDER BY city SELECT city FROM suppliers;`
- D. `ORDER BY city SELECT city FROM customers UNION SELECT city FROM suppliers;`

**Đáp án: B.** `ORDER BY` đặt một lần ở cuối, sau vế cuối cùng, và sắp xếp toàn bộ kết quả.

## Thực hành

### Bài 1. Thành phố có đối tác

Liệt kê các thành phố có khách hàng **hoặc** nhà cung cấp, mỗi thành phố một lần, sắp tăng dần.

Gợi ý: hai câu `SELECT city`, và kết quả cần loại trùng.

**Lời giải**

```sql
SELECT city FROM customers
UNION
SELECT city FROM suppliers
ORDER BY city;
```

**Kết quả:**

| city |
|---|
| Cần Thơ |
| Huế |
| Hà Nội |
| Hải Phòng |
| Nha Trang |
| TP. Hồ Chí Minh |
| Đà Nẵng |

Có 7 thành phố. Nếu dùng `UNION ALL`, bạn sẽ nhận được 21 dòng với nhiều thành phố lặp lại.

### Bài 2. Danh bạ điện thoại chung

Lập một danh bạ gồm khách hàng, nhà cung cấp và nhân viên **có số điện thoại**: `ten`, `phone`, `loai` (`'Khách hàng'`, `'Nhà cung cấp'` hoặc `'Nhân viên'`). Sắp theo `loai`, rồi theo `ten`.

Gợi ý: ba câu `SELECT`, mỗi câu có `WHERE` riêng. Ba nhóm khác nhau thì có cần loại trùng không?

**Lời giải**

```sql
SELECT full_name AS ten, phone, 'Khách hàng' AS loai
FROM customers
WHERE phone IS NOT NULL
UNION ALL
SELECT supplier_name, phone, 'Nhà cung cấp'
FROM suppliers
WHERE phone IS NOT NULL
UNION ALL
SELECT full_name, phone, 'Nhân viên'
FROM employees
WHERE phone IS NOT NULL
ORDER BY loai, ten;
```

**Kết quả:**

| ten | phone | loai |
|---|---|---|
| Bùi Thị Hạnh | 0934567812 | Khách hàng |
| Dương Thị Lan | 0945678123 | Khách hàng |
| Hoàng  Minh Đức | 0978123456 | Khách hàng |
| Hồ Văn Phát | 0967812345 | Khách hàng |
| Kiều Thị Quyên | 0978901234 | Khách hàng |
| Lâm Văn Sơn | 0989012345 | Khách hàng |
| Nguyễn Văn An | 0901234567 | Khách hàng |
| Ngô Quốc Khánh | 0923456781 | Khách hàng |

*… và 22 dòng nữa*

Danh bạ có 30 dòng: 12 khách hàng, 5 nhà cung cấp và 13 nhân viên. `UNION` có thể nối nhiều hơn hai vế; mỗi vế lọc riêng những người có số điện thoại, còn `ORDER BY` vẫn chỉ đặt một lần ở cuối.

### Bài 3. Đơn hàng cần chú ý

Bộ phận chăm sóc khách hàng cần danh sách những đơn cần chú ý, gồm hai loại: đơn **đã hủy** (lý do `'đã hủy'`), và đơn **chưa giao** (`pending` hoặc `shipping`) đặt **trước ngày 21/12/2025** (lý do `'chờ lâu'`). Hiển thị `order_id`, `order_date`, `ly_do`, sắp theo `order_id`.

Gợi ý: mỗi loại là một câu `SELECT` với một cột hằng cho lý do.

**Lời giải**

```sql
SELECT order_id, order_date, 'đã hủy' AS ly_do
FROM orders
WHERE status = 'cancelled'
UNION ALL
SELECT order_id, order_date, 'chờ lâu'
FROM orders
WHERE status IN ('pending', 'shipping')
  AND order_date < DATE '2025-12-21'
ORDER BY order_id;
```

**Kết quả:**

| order_id | order_date | ly_do |
|---|---|---|
| 6 | 2024-03-21 | đã hủy |
| 12 | 2024-07-19 | đã hủy |
| 22 | 2025-04-04 | đã hủy |
| 30 | 2025-09-27 | đã hủy |
| 34 | 2025-11-28 | chờ lâu |
| 35 | 2025-12-05 | chờ lâu |
| 36 | 2025-12-18 | chờ lâu |

Có 7 đơn: 4 đơn đã hủy và 3 đơn chờ lâu. Bạn cũng có thể lọc đúng 7 đơn này bằng một câu lệnh với `OR`, nhưng khi đó kết quả không cho biết **vì sao** mỗi đơn được chọn. Cột hằng trong `UNION ALL` giải quyết điều đó; ở bài I31, bạn sẽ học thêm `CASE`, một cách khác để gắn nhãn cho từng dòng.
