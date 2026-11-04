# Quiz: Toán tử tập hợp

Chương này giới thiệu những cách kết hợp kết quả của nhiều câu lệnh: `UNION` và `UNION ALL` để xếp chồng hai danh sách, `INTERSECT` và `EXCEPT` để tìm phần chung và phần riêng, và `FULL OUTER JOIN` để đối soát hai bảng ở cả hai phía. Bài quiz này gom lại câu hỏi của từng bài, rồi kết thúc bằng vài câu hỏi tổng hợp, nơi bạn phải chọn đúng công cụ cho từng tình huống.

## Ôn lại quiz của từng bài

### I15 · UNION và UNION ALL

#### Câu 1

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

#### Câu 2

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

#### Câu 3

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

#### Câu 4

Bạn muốn **cộng** tổng tiền các đơn năm 2024 và năm 2025 bằng cách xếp chồng hai danh sách `total_amount`. Nên dùng toán tử nào?

- A. `UNION`, vì nó loại được dữ liệu trùng
- B. `UNION ALL`, vì hai đơn khác nhau có thể có cùng số tiền
- C. `JOIN`
- D. Dùng toán tử nào cũng cho cùng tổng

**Đáp án: B.** `UNION` coi hai đơn cùng 740 là "trùng" và chỉ giữ một, làm tổng bị hụt.

#### Câu 5

Câu lệnh nào viết đúng?

- A. `SELECT city FROM customers ORDER BY city UNION SELECT city FROM suppliers;`
- B. `SELECT city FROM customers UNION SELECT city FROM suppliers ORDER BY city;`
- C. `SELECT city FROM customers UNION ORDER BY city SELECT city FROM suppliers;`
- D. `ORDER BY city SELECT city FROM customers UNION SELECT city FROM suppliers;`

**Đáp án: B.** `ORDER BY` đặt một lần ở cuối, sau vế cuối cùng, và sắp xếp toàn bộ kết quả.

### I16 · INTERSECT và EXCEPT

#### Câu 1

Khách hàng ở Cần Thơ, Hà Nội, Hải Phòng, Nha Trang, TP. Hồ Chí Minh, Đà Nẵng. Nhà cung cấp ở Hà Nội, TP. Hồ Chí Minh, Đà Nẵng, Cần Thơ, Huế, Hải Phòng. Câu lệnh sau trả về gì?

```sql
SELECT city FROM suppliers
EXCEPT
SELECT city FROM customers;
```

- A. Nha Trang
- B. Huế
- C. Nha Trang và Huế
- D. 5 thành phố chung

**Đáp án: B.** Đây là thành phố có nhà cung cấp mà không có khách hàng. A là kết quả khi đảo hai vế.

**Kết quả:**

| city |
|---|
| Huế |

#### Câu 2

Câu hỏi "khách nào mua năm 2024 nhưng **không** mua năm 2025?" (khách rời bỏ) được viết thế nào?

- A. `khách_2024 INTERSECT khách_2025`
- B. `khách_2024 EXCEPT khách_2025`
- C. `khách_2025 EXCEPT khách_2024`
- D. `khách_2024 UNION khách_2025`

**Đáp án: B.** Lấy tập khách năm 2024, trừ đi những ai có trong tập năm 2025. C là khách mới năm 2025.

#### Câu 3

Câu lệnh sau trả về gì?

```sql
SELECT NULL AS x
INTERSECT
SELECT NULL;
```

- A. 0 dòng, vì `NULL = NULL` không đúng
- B. 1 dòng `NULL`
- C. Báo lỗi
- D. 2 dòng `NULL`

**Đáp án: B.** Các toán tử tập hợp coi hai `NULL` là giống nhau, giống như `DISTINCT`, khác với phép so sánh `=`.

**Kết quả:**

| x |
|---|
| NULL |

#### Câu 4

Với `INTERSECT`, khi nào hai dòng được coi là giống nhau?

- A. Khi cột đầu tiên giống nhau
- B. Khi mọi cột trong `SELECT` đều giống nhau
- C. Khi khóa chính của bảng giống nhau
- D. Khi có ít nhất một cột giống nhau

**Đáp án: B.** Đơn vị so sánh là cả dòng. Vì vậy, thêm một cột không cần thiết vào `SELECT` có thể làm kết quả rỗng.

#### Câu 5

Một khách có 3 đơn không hủy trong năm 2024 và 2 đơn không hủy trong năm 2025. Trong kết quả của câu lệnh tìm khách quay lại bằng `INTERSECT`, mã của khách này xuất hiện mấy lần?

- A. 1
- B. 2
- C. 3
- D. 5

**Đáp án: A.** `INTERSECT` tự loại các dòng trùng, nên mỗi khách chỉ xuất hiện một lần.

### I17 · FULL OUTER JOIN

#### Câu 1

Có 19 sản phẩm khớp với nhà cung cấp, 1 sản phẩm chưa rõ nhà cung cấp, và 1 nhà cung cấp chưa có sản phẩm nào. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT p.product_name, s.supplier_name
FROM products p
FULL JOIN suppliers s ON p.supplier_id = s.supplier_id;
```

- A. 19
- B. 20
- C. 21
- D. 26

**Đáp án: C.** 19 dòng khớp, cộng 1 sản phẩm không khớp và 1 nhà cung cấp không khớp.

**Kết quả:**

| product_name | supplier_name |
|---|---|
| Áo thun nam basic | Công ty May Việt |
| Áo sơ mi nữ | Thời trang Lụa Xanh |
| Áo khoác gió | Công ty May Việt |

*… và 18 dòng nữa*

#### Câu 2

Khác biệt chính giữa `FULL JOIN` và `UNION` là gì?

- A. `FULL JOIN` loại trùng, còn `UNION` thì không
- B. `FULL JOIN` ghép cột theo khóa (chiều ngang); `UNION` xếp chồng dòng (chiều dọc)
- C. `UNION` cần điều kiện `ON`
- D. Không có khác biệt

**Đáp án: B.** Kết quả `FULL JOIN` có cột của cả hai bảng; kết quả `UNION` có cùng số cột với mỗi vế.

#### Câu 3

Trong kết quả `employees e FULL JOIN departments d`, điều kiện nào chọn ra đúng những **phòng ban chưa có nhân viên**?

- A. `e.department_id IS NULL`
- B. `e.employee_id IS NULL`
- C. `d.department_id IS NULL`
- D. `d.department_name IS NULL`

**Đáp án: B.** Ở dòng của một phòng không có nhân viên, mọi cột nhân viên đều là `NULL`, kể cả khóa chính. A còn chọn cả thực tập sinh, người có `department_id` là `NULL`; C chọn nhân viên chưa có phòng.

#### Câu 4

Bảng A và bảng B có 10 cặp dòng khớp nhau (mỗi dòng khớp đúng một dòng), 3 dòng của A và 2 dòng của B không khớp. `A FULL JOIN B` có bao nhiêu dòng?

- A. 10
- B. 13
- C. 15
- D. 50

**Đáp án: C.** 10 dòng khớp, cộng 3 dòng riêng của A, cộng 2 dòng riêng của B.

#### Câu 5

Trên MySQL, hệ không có `FULL OUTER JOIN`, bạn có thể thay nó bằng gì?

- A. `INNER JOIN`
- B. `CROSS JOIN`
- C. Kết quả `LEFT JOIN`, xếp chồng thêm những dòng riêng của bảng phải bằng `UNION ALL`
- D. Hai câu `LEFT JOIN` nối với nhau bằng `INTERSECT`

**Đáp án: C.** `LEFT JOIN` cho dòng khớp và dòng riêng của bảng trái; phần còn thiếu là những dòng riêng của bảng phải, lấy bằng một anti-join.

## Câu hỏi tổng hợp

### Câu 1

Ghép mỗi yêu cầu với công cụ phù hợp nhất:

1. "Gộp email của khách hàng và nhân viên thành một danh sách, không trùng lặp."
2. "Những thành phố có cả khách hàng lẫn nhà cung cấp."
3. "Đối chiếu nhân viên với phòng ban, thấy được dòng không khớp ở cả hai phía."

- A. 1 → `UNION ALL`; 2 → `EXCEPT`; 3 → `LEFT JOIN`
- B. 1 → `UNION`; 2 → `INTERSECT`; 3 → `FULL JOIN`
- C. 1 → `JOIN`; 2 → `UNION`; 3 → `INTERSECT`
- D. 1 → `UNION`; 2 → `FULL JOIN`; 3 → `EXCEPT`

**Đáp án: B.** Danh sách không trùng là `UNION`; phần chung là `INTERSECT`; đối chiếu hai bảng theo khóa ở cả hai phía là `FULL JOIN`.

### Câu 2

Có 12 khách hàng và 16 nhân viên có email, và không email nào trùng nhau sau khi đưa về chữ thường. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT LOWER(email) FROM customers WHERE email IS NOT NULL
UNION
SELECT LOWER(email) FROM employees WHERE email IS NOT NULL;
```

- A. 12
- B. 16
- C. 28
- D. 33

**Đáp án: C.** Không có giá trị nào trùng, nên `UNION` giữ đủ 12 + 16 = 28 dòng. `UNION` chỉ loại dòng trùng; khi không có dòng trùng, nó cho cùng kết quả với `UNION ALL`.

**Kết quả:**

| lower(email) |
|---|
| an.nguyen@mail.vn |
| cuong.le@mail.vn |
| dung.pham@mail.vn |

*… và 25 dòng nữa*

### Câu 3

Các đơn bị hủy thuộc về khách 5, 5, 7 và 9; các đơn `pending` thuộc về khách 4, 6 và 7. Câu lệnh sau trả về gì?

```sql
SELECT customer_id FROM orders WHERE status = 'cancelled'
INTERSECT
SELECT customer_id FROM orders WHERE status = 'pending';
```

- A. 0 dòng
- B. 1 dòng: khách 7
- C. 2 dòng: khách 5 và 7
- D. 7 dòng

**Đáp án: B.** Chỉ khách 7 có mặt ở cả hai danh sách. Khách 5 có hai đơn hủy nhưng không có đơn `pending` nào.

**Kết quả:**

| customer_id |
|---|
| 7 |

### Câu 4

Vì sao không nên dùng `UNION` khi xếp chồng hai danh sách số tiền để cộng lại?

- A. Vì `UNION` không chạy được với số
- B. Vì `UNION` loại các dòng có cùng giá trị, làm mất những khoản tiền bằng nhau
- C. Vì `UNION` đảo thứ tự các dòng
- D. Vì `UNION` chậm hơn `UNION ALL`

**Đáp án: B.** D cũng đúng, nhưng không phải lý do chính: vấn đề là kết quả bị **sai**, chứ không chỉ chậm.

### Câu 5

Câu lệnh nào liệt kê đúng những khách hàng **chưa từng** đặt đơn nào?

- A. `SELECT customer_id FROM customers EXCEPT SELECT customer_id FROM orders`
- B. `SELECT customer_id FROM orders EXCEPT SELECT customer_id FROM customers`
- C. `SELECT customer_id FROM customers INTERSECT SELECT customer_id FROM orders`
- D. `SELECT customer_id FROM customers UNION SELECT customer_id FROM orders`

**Đáp án: A.** Lấy mọi khách hàng, trừ đi những khách có trong bảng đơn hàng. B trả về 0 dòng, vì đơn nào cũng thuộc về một khách có thật; C cho những khách **đã** mua; D cho mọi khách hàng.

```sql
SELECT customer_id FROM customers
EXCEPT
SELECT customer_id FROM orders
ORDER BY customer_id;
```

**Kết quả:**

| customer_id |
|---|
| 11 |
| 12 |
| 13 |
| 15 |
