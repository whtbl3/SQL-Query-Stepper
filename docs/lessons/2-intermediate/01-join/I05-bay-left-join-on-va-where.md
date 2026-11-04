# Bẫy LEFT JOIN: ON hay WHERE?

*6 phút đọc*

Một yêu cầu tưởng như rất đơn giản: "Cho chị danh sách **mọi** khách hàng, kèm số đơn **đã giao** trong năm 2025. Khách nào không có đơn như vậy thì ghi 0." Bạn vừa học `LEFT JOIN`, nên viết ngay một câu lệnh, thêm hai điều kiện "đã giao" và "năm 2025" vào `WHERE`, rồi bấm chạy.

Câu lệnh chạy trơn tru, không báo lỗi gì. Nhưng kết quả chỉ có 9 khách chứ không phải 15. Sáu người đã biến mất khỏi báo cáo, và không có thông báo nào cho bạn biết điều đó.

Đây có lẽ là lỗi `JOIN` phổ biến nhất trong công việc thực tế. Nó nguy hiểm chính vì nó im lặng: kết quả trông vẫn hợp lý, chỉ là thiếu. Bài này giải thích vì sao nó xảy ra và cách tránh nó.

## Hai câu lệnh, hai kết quả

Đây là câu lệnh đầu tiên, với điều kiện trên `orders` đặt ở `WHERE`:

```sql
SELECT c.customer_id, c.full_name, COUNT(o.order_id) AS so_don_giao_2025
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.status = 'delivered' AND o.order_date >= DATE '2025-01-01'
GROUP BY c.customer_id, c.full_name
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name | so_don_giao_2025 |
|---|---|---|
| 1 | Nguyễn Văn An | 2 |
| 2 | trần thị bình | 2 |
| 3 |   Lê Văn Cường | 1 |
| 4 | PHẠM THỊ DUNG  | 1 |
| 6 | Vũ Thị Em | 1 |
| 8 | Bùi Thị Hạnh | 1 |
| 9 | Ngô Quốc Khánh | 2 |
| 10 | Dương Thị Lan | 1 |
| 14 | Kiều Thị Quyên | 2 |

Chỉ có 9 khách. Không ai trong kết quả có số đơn bằng 0, dù yêu cầu nói rõ "khách nào không có thì ghi 0".

Giờ chỉ thay đổi **một chỗ**: chuyển hai điều kiện đó lên `ON`, nối với điều kiện khóa bằng `AND`.

```sql
SELECT c.customer_id, c.full_name, COUNT(o.order_id) AS so_don_giao_2025
FROM customers c
LEFT JOIN orders o
       ON o.customer_id = c.customer_id
      AND o.status = 'delivered'
      AND o.order_date >= DATE '2025-01-01'
GROUP BY c.customer_id, c.full_name
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name | so_don_giao_2025 |
|---|---|---|
| 1 | Nguyễn Văn An | 2 |
| 2 | trần thị bình | 2 |
| 3 |   Lê Văn Cường | 1 |
| 4 | PHẠM THỊ DUNG  | 1 |
| 5 | Hoàng  Minh Đức | 0 |
| 6 | Vũ Thị Em | 1 |
| 7 | Đỗ Văn Giang | 0 |
| 8 | Bùi Thị Hạnh | 1 |
| 9 | Ngô Quốc Khánh | 2 |
| 10 | Dương Thị Lan | 1 |
| 11 | Lý Văn Minh | 0 |
| 12 | Trương Thị Ngân | 0 |
| 13 | Hồ Văn Phát | 0 |
| 14 | Kiều Thị Quyên | 2 |
| 15 | Lâm Văn Sơn | 0 |

Đủ 15 khách. Sáu khách có số đơn bằng 0: bốn người chưa từng mua (11, 12, 13, 15), và hai người có mua nhưng không có đơn nào đã giao trong năm 2025 (5 và 7).

## Vì sao lại khác nhau?

Câu trả lời nằm ở thứ tự xử lý mà bạn đã biết: `FROM`, cùng với các `JOIN` và điều kiện `ON` của chúng, chạy **trước**; `WHERE` chạy **sau**.

- Điều kiện ở **`ON`** quyết định dòng nào của bảng phải được **ghép** vào. Một khách không ghép được với đơn nào vẫn được giữ lại, với các cột đơn hàng là `NULL`. Đó chính là lời hứa của `LEFT JOIN`.
- Điều kiện ở **`WHERE`** lọc **bảng đã ghép xong**. Với dòng của khách chưa mua, `o.status` là `NULL`, nên `o.status = 'delivered'` là "không biết". Như bạn đã học ở bài B10, `WHERE` chỉ giữ những dòng mà điều kiện **đúng**, nên dòng đó bị loại.

Nói cách khác, `LEFT JOIN` đã giữ lời hứa, nhưng `WHERE` lại xóa đi đúng những dòng mà nó cố công giữ lại. Kết quả cuối cùng y hệt như khi bạn dùng `INNER JOIN`.

> **Lưu ý.** Bẫy này không chỉ làm mất những khách chưa mua. Khách 5 và 7 có đơn hàng, nên được ghép với các đơn của mình; nhưng không đơn nào thỏa `WHERE`, nên mọi dòng của họ đều bị loại. Bất kỳ dòng nào của bảng trái mà **không còn dòng ghép nào thỏa điều kiện** đều sẽ biến mất.

## Câu lệnh được xử lý như thế nào?

Để dễ theo dõi, ta chỉ xem ba khách đại diện cho ba trường hợp: khách 5 (có đơn nhưng không có đơn đã giao năm 2025), khách 9 (có hai đơn như vậy) và khách 11 (chưa từng mua).

```sql
SELECT c.customer_id, c.full_name, COUNT(o.order_id) AS so_don_giao_2025
FROM customers c
LEFT JOIN orders o
       ON o.customer_id = c.customer_id
      AND o.status = 'delivered'
      AND o.order_date >= DATE '2025-01-01'
WHERE c.customer_id IN (5, 9, 11)
GROUP BY c.customer_id, c.full_name
ORDER BY c.customer_id;
```

**Bước 1 – FROM customers c LEFT JOIN orders o ON ….** Mỗi khách được ghép với những đơn thỏa **cả ba** điều kiện của `ON`: đúng khách, đã giao, từ năm 2025. Khách không có đơn nào như vậy vẫn được giữ lại với một dòng `NULL`. Bảng ghép có 19 dòng: 13 dòng cho 13 đơn đã giao năm 2025, và 6 dòng `NULL` cho 6 khách còn lại.

**Bước 2 – WHERE c.customer_id IN (5, 9, 11).** Điều kiện này nằm trên bảng **trái**, và ta thực sự muốn bỏ bớt khách, nên nó đặt ở `WHERE`. Còn lại 4 dòng: khách 5 và 11 mỗi người một dòng `NULL`, khách 9 hai dòng.

**Kết quả:**

| customer_id | full_name | order_id | status | order_date |
|---|---|---|---|---|
| 5 | Hoàng  Minh Đức | NULL | NULL | NULL |
| 9 | Ngô Quốc Khánh | 20 | delivered | 2025-01-22 |
| 9 | Ngô Quốc Khánh | 31 | delivered | 2025-10-10 |
| 11 | Lý Văn Minh | NULL | NULL | NULL |

**Bước 3 – GROUP BY, SELECT COUNT(o.order_id), ORDER BY.** `COUNT(o.order_id)` bỏ qua `NULL`, nên khách 5 và 11 có 0 đơn, khách 9 có 2 đơn.

**Kết quả:**

| customer_id | full_name | so_don_giao_2025 |
|---|---|---|
| 5 | Hoàng  Minh Đức | 0 |
| 9 | Ngô Quốc Khánh | 2 |
| 11 | Lý Văn Minh | 0 |

**So sánh – nếu hai điều kiện trên orders nằm ở WHERE.** Lúc này `ON` chỉ còn điều kiện khóa, nên mỗi khách được ghép với **mọi** đơn của mình. Cột `dieu_kien` dưới đây cho biết `WHERE` đánh giá từng dòng ra sao:

**Kết quả:**

| customer_id | order_id | status | order_date | dieu_kien |
|---|---|---|---|---|
| 5 | 6 | cancelled | 2024-03-21 | false |
| 5 | 18 | delivered | 2024-12-20 | false |
| 5 | 30 | cancelled | 2025-09-27 | false |
| 9 | 12 | cancelled | 2024-07-19 | false |
| 9 | 20 | delivered | 2025-01-22 | true |
| 9 | 31 | delivered | 2025-10-10 | true |
| 11 | NULL | NULL | NULL | NULL |

Ba dòng của khách 5 đều sai; dòng của khách 11 là `NULL`, tức "không biết". `WHERE` loại tất cả, chỉ giữ lại hai dòng của khách 9. Báo cáo cuối cùng chỉ còn một khách.

## Quy tắc đặt điều kiện

Với `LEFT JOIN`, hãy tự hỏi: điều kiện này nằm trên bảng nào?

| Điều kiện trên… | Đặt ở | Vì sao |
|---|---|---|
| bảng **phải** (bảng có thể không khớp) | `ON` | chỉ chọn dòng nào được ghép, không làm mất dòng của bảng trái |
| bảng **trái** (bảng được giữ đủ) | `WHERE` | thực sự bỏ bớt những dòng được giữ |

Cái bẫy cũng có chiều ngược lại. Giả sử bạn chỉ muốn xem khách ở **Hà Nội** cùng số đơn của họ, và đặt `c.city = 'Hà Nội'` vào `ON`:

```sql
SELECT c.customer_id, c.city, COUNT(o.order_id) AS so_don
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id AND c.city = 'Hà Nội'
GROUP BY c.customer_id, c.city
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | city | so_don |
|---|---|---|
| 1 | Hà Nội | 5 |
| 2 | TP. Hồ Chí Minh | 0 |
| 3 | Đà Nẵng | 0 |
| 4 | Hà Nội | 4 |
| 5 | Cần Thơ | 0 |
| 6 | TP. Hồ Chí Minh | 0 |

*… và 9 dòng nữa*

Vẫn đủ 15 khách! Điều kiện ở `ON` không bao giờ làm mất dòng của bảng trái; nó chỉ khiến khách ngoài Hà Nội không được ghép với đơn nào, nên số đơn của họ thành 0, một con số sai. Muốn chỉ lấy khách Hà Nội, điều kiện đó phải ở `WHERE`:

```sql
SELECT c.customer_id, c.city, COUNT(o.order_id) AS so_don
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE c.city = 'Hà Nội'
GROUP BY c.customer_id, c.city
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | city | so_don |
|---|---|---|
| 1 | Hà Nội | 5 |
| 4 | Hà Nội | 4 |
| 8 | Hà Nội | 3 |
| 12 | Hà Nội | 0 |
| 15 | Hà Nội | 0 |

> **Bạn có biết?** Với `INNER JOIN`, đặt điều kiện ở `ON` hay `WHERE` cho **cùng một kết quả**, vì dòng không ghép được đằng nào cũng bị bỏ. Chỉ với các kiểu nối giữ dòng không khớp (`LEFT`, `RIGHT`, và `FULL JOIN` mà bạn sẽ học ở bài I17), vị trí của điều kiện mới làm thay đổi kết quả. Dù vậy, nhiều người vẫn giữ thói quen: điều kiện nối ở `ON`, điều kiện lọc ở `WHERE`, để câu lệnh dễ đọc.

## Khi WHERE trên bảng phải lại là điều bạn muốn

Có một trường hợp đặt điều kiện trên bảng phải ở `WHERE` là hoàn toàn đúng: khi bạn **muốn tìm** những dòng không khớp. Dòng không khớp có các cột của bảng phải là `NULL`, nên chỉ cần giữ lại đúng những dòng đó:

```sql
SELECT c.customer_id, c.full_name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 11 | Lý Văn Minh |
| 12 | Trương Thị Ngân |
| 13 | Hồ Văn Phát |
| 15 | Lâm Văn Sơn |

Đây là bốn khách chưa từng đặt hàng. Ở đây `NULL` không phải là thứ cần bảo vệ, mà chính là thứ bạn đang tìm. Hãy kiểm tra `IS NULL` trên một cột **không bao giờ** `NULL` khi có dòng khớp, thường là khóa chính của bảng phải, như `o.order_id` ở trên. Bạn sẽ luyện kỹ mẫu câu lệnh này ở bài thực hành I13.

> **Lưu ý.** Một cách kiểm tra nhanh sau khi viết `LEFT JOIN`: so số dòng của bảng trái trong kết quả với số dòng ban đầu của nó. Nếu bạn cần "mọi khách hàng" mà kết quả có ít hơn 15 khách, nhiều khả năng bạn vừa rơi vào bẫy của bài này.

## Kết luận

Với `LEFT JOIN`, vị trí của một điều kiện có thể quyết định ai còn trong báo cáo:

- `ON` chạy trước `WHERE`: `ON` chọn dòng nào được ghép, còn `WHERE` lọc bảng đã ghép xong;
- điều kiện trên bảng phải đặt ở `WHERE` sẽ loại các dòng `NULL`, khiến `LEFT JOIN` hoạt động như `INNER JOIN`;
- điều kiện trên bảng **phải** đặt ở `ON`; điều kiện trên bảng **trái** đặt ở `WHERE`;
- điều kiện trên bảng trái đặt ở `ON` không lọc được dòng nào, chỉ làm sai các con số;
- với `INNER JOIN`, đặt ở `ON` hay `WHERE` cho cùng kết quả;
- `WHERE cột_khóa_bảng_phải IS NULL` là cách tìm những dòng không có dòng khớp.

## Quiz

### Câu 1

Vì sao câu lệnh `customers c LEFT JOIN orders o ON … WHERE o.status = 'delivered'` làm mất những khách chưa mua?

- A. Vì `LEFT JOIN` không giữ được những khách chưa mua
- B. Vì với những khách đó, `o.status` là `NULL`, điều kiện `WHERE` không đúng nên dòng bị loại
- C. Vì `WHERE` chạy trước `JOIN`
- D. Vì phải dùng `HAVING` thay cho `WHERE`

**Đáp án: B.** `JOIN` chạy trước và có giữ những khách chưa mua, với các cột đơn hàng là `NULL`; sau đó `WHERE` loại họ. C sai vì `WHERE` chạy **sau** `JOIN`.

### Câu 2

Có 20 sản phẩm; 7 sản phẩm có ít nhất một đánh giá 5 sao. Câu lệnh sau trả về bao nhiêu dòng?

```sql
SELECT p.product_id, COUNT(r.review_id) AS so_5_sao
FROM products p
LEFT JOIN reviews r ON r.product_id = p.product_id
WHERE r.rating = 5
GROUP BY p.product_id;
```

- A. 20
- B. 7
- C. 13
- D. 0

**Đáp án: B.** `WHERE r.rating = 5` loại mọi sản phẩm không có đánh giá 5 sao, kể cả những sản phẩm chưa có đánh giá nào. `LEFT JOIN` lúc này hoạt động như `INNER JOIN`.

**Kết quả:**

| product_id | so_5_sao |
|---|---|
| 1 | 1 |
| 6 | 1 |
| 7 | 1 |

*… và 4 dòng nữa*

### Câu 3

Vẫn dữ liệu như Câu 2, nhưng điều kiện chuyển lên `ON`. Kết quả là gì?

```sql
SELECT p.product_id, COUNT(r.review_id) AS so_5_sao
FROM products p
LEFT JOIN reviews r ON r.product_id = p.product_id AND r.rating = 5
GROUP BY p.product_id;
```

- A. 20 dòng, trong đó 13 sản phẩm có `so_5_sao` bằng 0
- B. 7 dòng
- C. 20 dòng, mọi sản phẩm có `so_5_sao` ít nhất là 1
- D. 27 dòng

**Đáp án: A.** Mọi sản phẩm được giữ, nhưng chỉ đánh giá 5 sao mới được ghép. 13 sản phẩm không có đánh giá 5 sao nào có số đếm bằng 0.

**Kết quả:**

| product_id | so_5_sao |
|---|---|
| 1 | 1 |
| 2 | 0 |
| 3 | 0 |

*… và 17 dòng nữa*

### Câu 4

Bạn chỉ muốn lấy những khách ở **Hà Nội** cùng số đơn của họ, kể cả khách có 0 đơn. Điều kiện `c.city = 'Hà Nội'` nên đặt ở đâu?

- A. Trong `ON`
- B. Trong `WHERE`
- C. Đặt ở `ON` hay `WHERE` đều cho cùng kết quả
- D. Không cần điều kiện, vì `LEFT JOIN` tự lọc

**Đáp án: B.** Đây là điều kiện trên bảng **trái**. Đặt ở `ON` thì mọi khách vẫn xuất hiện, và khách ngoài Hà Nội bị tính sai thành 0 đơn.

### Câu 5

Với `INNER JOIN`, chuyển một điều kiện trên bảng phải từ `WHERE` lên `ON` thì sao?

- A. Kết quả không đổi
- B. Kết quả có thêm các dòng `NULL`
- C. Kết quả ít dòng hơn
- D. Câu lệnh báo lỗi

**Đáp án: A.** `INNER JOIN` bỏ mọi dòng không ghép được, nên điều kiện ở `ON` hay ở `WHERE` đều loại cùng những dòng ấy.

### Câu 6

Câu lệnh nào liệt kê đúng những sản phẩm **chưa có đánh giá nào**?

- A. `FROM products p JOIN reviews r ON r.product_id = p.product_id WHERE r.review_id IS NULL`
- B. `FROM products p LEFT JOIN reviews r ON r.product_id = p.product_id WHERE r.review_id IS NULL`
- C. `FROM products p LEFT JOIN reviews r ON r.product_id = p.product_id AND r.review_id IS NULL`
- D. `FROM products p LEFT JOIN reviews r ON r.product_id = p.product_id WHERE r.review_id = NULL`

**Đáp án: B.** Ta muốn giữ đúng những dòng không khớp, nên `IS NULL` đặt ở `WHERE`. A trả về 0 dòng vì `INNER JOIN` không có dòng `NULL`; C giữ mọi sản phẩm; D so sánh với `NULL` bằng `=`, luôn là "không biết".

## Thực hành

### Bài 1. Đơn đã giao năm 2025 của mọi khách

Hiển thị **mọi** khách hàng với số đơn **đã giao** trong năm 2025 (`so_don`) và tổng tiền các đơn đó (`tong_tien`): `customer_id`, `full_name`, `so_don`, `tong_tien`. Sắp `so_don` giảm dần, rồi theo `customer_id`.

Gợi ý: điều kiện trạng thái và điều kiện năm đều nằm trên `orders`, tức bảng phải.

**Lời giải**

```sql
SELECT c.customer_id, c.full_name,
       COUNT(o.order_id) AS so_don,
       SUM(o.total_amount) AS tong_tien
FROM customers c
LEFT JOIN orders o
       ON o.customer_id = c.customer_id
      AND o.status = 'delivered'
      AND o.order_date BETWEEN DATE '2025-01-01' AND DATE '2025-12-31'
GROUP BY c.customer_id, c.full_name
ORDER BY so_don DESC, c.customer_id;
```

**Kết quả:**

| customer_id | full_name | so_don | tong_tien |
|---|---|---|---|
| 1 | Nguyễn Văn An | 2 | 3830 |
| 2 | trần thị bình | 2 | 1310 |
| 9 | Ngô Quốc Khánh | 2 | 10580 |
| 14 | Kiều Thị Quyên | 2 | 4070 |
| 3 |   Lê Văn Cường | 1 | 640 |
| 4 | PHẠM THỊ DUNG  | 1 | 770 |

*… và 9 dòng nữa*

Đủ 15 khách; sáu khách có `so_don` bằng 0 và `tong_tien` là `NULL`. Nếu hai điều kiện nằm ở `WHERE`, bạn sẽ chỉ nhận được 9 dòng.

### Bài 2. Số đánh giá 5 sao của mọi sản phẩm

Hiển thị **mọi** sản phẩm với số đánh giá 5 sao (`so_5_sao`): `product_id`, `product_name`, `so_5_sao`. Sắp `so_5_sao` giảm dần, rồi theo `product_id`.

Gợi ý: `r.rating = 5` là điều kiện trên bảng phải; và đừng quên nên đếm cột nào sau `LEFT JOIN`.

**Lời giải**

```sql
SELECT p.product_id, p.product_name, COUNT(r.review_id) AS so_5_sao
FROM products p
LEFT JOIN reviews r ON r.product_id = p.product_id AND r.rating = 5
GROUP BY p.product_id, p.product_name
ORDER BY so_5_sao DESC, p.product_id;
```

**Kết quả:**

| product_id | product_name | so_5_sao |
|---|---|---|
| 12 | Nồi chiên không dầu | 2 |
| 1 | Áo thun nam basic | 1 |
| 6 | Điện thoại Nova 5 | 1 |
| 7 | Điện thoại Nova 5 Pro | 1 |
| 8 | Tai nghe Bluetooth Q2 | 1 |
| 13 | Bộ dao nhà bếp | 1 |

*… và 14 dòng nữa*

"Nồi chiên không dầu" dẫn đầu với 2 đánh giá 5 sao. Nếu dùng `COUNT(*)`, những sản phẩm không có đánh giá 5 sao nào sẽ bị tính sai thành 1.

### Bài 3. Tìm lỗi trong báo cáo

Báo cáo dưới đây cần liệt kê **mọi phòng ban** cùng số nhân viên có lương từ 30000 trở lên, nhưng nó chỉ ra 4 dòng:

```sql
SELECT d.department_name, COUNT(e.employee_id) AS so_nv_luong_cao
FROM departments d
LEFT JOIN employees e ON e.department_id = d.department_id
WHERE e.salary >= 30000
GROUP BY d.department_name
ORDER BY d.department_name;
```

Phòng nào bị thiếu, vì sao? Hãy sửa câu lệnh.

Gợi ý: `e.salary` thuộc bảng trái hay bảng phải?

**Lời giải**

```sql
SELECT d.department_name, COUNT(e.employee_id) AS so_nv_luong_cao
FROM departments d
LEFT JOIN employees e
       ON e.department_id = d.department_id
      AND e.salary >= 30000
GROUP BY d.department_name
ORDER BY d.department_name;
```

**Kết quả:**

| department_name | so_nv_luong_cao |
|---|---|
| Ban Giám đốc | 1 |
| Kho vận | 0 |
| Kinh doanh | 1 |
| Kỹ thuật | 1 |
| Marketing | 1 |
| Pháp chế | 0 |

Hai phòng bị thiếu vì hai lý do khác nhau. Phòng Pháp chế không có nhân viên nào, nên dòng duy nhất của nó có `e.salary` là `NULL`. Phòng Kho vận có ba nhân viên, nhưng không ai lương từ 30000, nên cả ba dòng đều không thỏa `WHERE`. Có người sửa bằng cách thêm `OR e.salary IS NULL` vào `WHERE`; cách đó cứu được Pháp chế nhưng Kho vận vẫn mất, và kết quả chỉ có 5 dòng. Chỉ khi chuyển điều kiện lên `ON` mới đúng trong mọi trường hợp.
