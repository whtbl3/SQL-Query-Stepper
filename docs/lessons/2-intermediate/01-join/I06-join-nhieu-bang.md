# JOIN nhiều bảng

*4 phút đọc*

Giám đốc kinh doanh hỏi: "Năm nay danh mục nào mang lại nhiều tiền nhất?" Câu hỏi chỉ có một dòng, nhưng dữ liệu để trả lời nó lại nằm rải rác ở bốn nơi: số lượng và đơn giá ở `order_items`, trạng thái đơn ở `orders`, danh mục của mỗi sản phẩm ở `products`, còn tên danh mục ở `categories`.

Đây là chuyện rất bình thường. Một database được thiết kế tốt chia dữ liệu thành nhiều bảng nhỏ, mỗi bảng lo một việc, nên những câu hỏi thực tế thường cần ghép ba, bốn bảng, thậm chí nhiều hơn. Tin vui là bạn không cần học thêm cú pháp mới nào: chỉ cần viết nhiều `JOIN` nối tiếp nhau.

## Vẽ đường đi giữa các bảng

Trước khi viết, hãy vẽ đường đi giữa các bảng bạn cần. Mỗi bước trên đường đi là một khóa nối:

```
customers ── orders ── order_items ── products ── categories
       customer_id   order_id     product_id   category_id
```

Mỗi `JOIN` thêm **một** bảng vào bảng ghép đang có, theo đúng một bước trên đường đi đó:

```sql
FROM orders o
JOIN customers c    ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p     ON p.product_id = oi.product_id
```

Hãy đọc đoạn này từ trên xuống: bắt đầu với các đơn hàng, ghép thêm khách của mỗi đơn, rồi các dòng hàng của mỗi đơn, rồi sản phẩm của mỗi dòng hàng. Căn thẳng các từ `ON` như trên giúp bạn nhìn ra ngay mỗi bảng được nối bằng khóa nào.

Đây là chi tiết đơn hàng số 5:

```sql
SELECT o.order_id, c.full_name, p.product_name, oi.quantity, oi.unit_price,
       oi.quantity * oi.unit_price AS thanh_tien
FROM orders o
JOIN customers c    ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p     ON p.product_id = oi.product_id
WHERE o.order_id = 5
ORDER BY thanh_tien DESC;
```

**Kết quả:**

| order_id | full_name | product_name | quantity | unit_price | thanh_tien |
|---|---|---|---|---|---|
| 5 | PHẠM THỊ DUNG  | Điện thoại Nova 5 | 1 | 5990 | 5990 |
| 5 | PHẠM THỊ DUNG  | Tai nghe Bluetooth Q2 | 2 | 650 | 1300 |
| 5 | PHẠM THỊ DUNG  | Cáp sạc USB-C | 3 | 90 | 270 |
| 5 | PHẠM THỊ DUNG  | Sạc nhanh 20W | 1 | 250 | 250 |
| 5 | PHẠM THỊ DUNG  | Ốp lưng điện thoại | 2 | 120 | 240 |

Đơn có 5 dòng hàng, nên kết quả có 5 dòng. Tên khách "PHẠM THỊ DUNG" được lặp lại trên mỗi dòng, vì cả năm dòng hàng đều thuộc về cùng một đơn của cùng một khách.

## Doanh thu theo danh mục

Giờ hãy trả lời câu hỏi của giám đốc kinh doanh. Doanh thu được tính từ **dòng hàng** (số lượng × đơn giá), và chỉ tính các đơn đã giao:

```sql
SELECT cat.category_name,
       SUM(oi.quantity) AS so_luong,
       SUM(oi.quantity * oi.unit_price) AS doanh_thu
FROM order_items oi
JOIN orders o       ON o.order_id = oi.order_id
JOIN products p     ON p.product_id = oi.product_id
JOIN categories cat ON cat.category_id = p.category_id
WHERE o.status = 'delivered'
GROUP BY cat.category_name
ORDER BY doanh_thu DESC;
```

**Kết quả:**

| category_name | so_luong | doanh_thu |
|---|---|---|
| Điện thoại | 6 | 41940 |
| Nhà bếp | 17 | 13990 |
| Phụ kiện điện tử | 26 | 8890 |
| Áo | 14 | 3380 |
| Quần | 7 | 2220 |

Hãy để ý hai điều. Thứ nhất, bảng `orders` được nối vào **chỉ để lọc** trạng thái đơn; không cột nào của nó xuất hiện trong `SELECT`. Đây chính là lời giải cho bài toán "tổng số lượng bán, không tính đơn hủy" mà ở khóa Basic bạn chưa làm được, vì trạng thái và số lượng nằm ở hai bảng khác nhau.

Thứ hai, tổng cột `doanh_thu` là 70420, đúng bằng tổng tiền của các đơn đã giao. Đây là một cách kiểm tra rất đáng làm: khi bạn chia một con số tổng ra theo nhóm, tổng của các nhóm phải khớp với con số ban đầu.

> **Lưu ý.** Mỗi bảng trong câu lệnh cần một alias riêng. Ở đây `categories` dùng alias `cat`, để không trùng với `c` mà ta thường dành cho `customers`. Hãy chọn alias ngắn nhưng gợi nghĩa, và dùng nhất quán trong mọi câu lệnh của bạn.

## Câu lệnh được xử lý như thế nào?

Hãy theo dõi bảng ghép lớn dần qua từng `JOIN`, với hai đơn hàng 1 và 4:

```sql
SELECT o.order_id, c.full_name, oi.product_id, p.product_name, oi.quantity
FROM orders o
JOIN customers c    ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p     ON p.product_id = oi.product_id
WHERE o.order_id IN (1, 4)
ORDER BY o.order_id, oi.product_id;
```

**Bước 1 – FROM orders o JOIN customers c.** Mỗi đơn có đúng một khách, nên số dòng không đổi: mỗi đơn chỉ được thêm cột tên khách. (Bảng dưới chỉ hiện hai đơn 1 và 4.)

**Kết quả:**

| order_id | customer_id | full_name |
|---|---|---|
| 1 | 1 | Nguyễn Văn An |
| 4 | 1 | Nguyễn Văn An |

**Bước 2 – JOIN order_items oi.** Lần này ta nối sang phía "nhiều": mỗi đơn có thể có nhiều dòng hàng. Đơn 1 và đơn 4 mỗi đơn có 2 dòng hàng, nên bảng ghép tăng từ 2 lên 4 dòng, và thông tin khách được lặp lại trên mỗi dòng.

**Kết quả:**

| order_id | full_name | product_id | quantity |
|---|---|---|---|
| 1 | Nguyễn Văn An | 1 | 2 |
| 1 | Nguyễn Văn An | 5 | 1 |
| 4 | Nguyễn Văn An | 2 | 1 |
| 4 | Nguyễn Văn An | 4 | 1 |

**Bước 3 – JOIN products p.** Mỗi dòng hàng có đúng một sản phẩm, nên số dòng lại không đổi: mỗi dòng chỉ được thêm tên sản phẩm.

**Bước 4 – WHERE, SELECT, ORDER BY.** Lọc hai đơn 1 và 4, chọn cột, rồi sắp xếp.

**Kết quả:**

| order_id | full_name | product_id | product_name | quantity |
|---|---|---|---|---|
| 1 | Nguyễn Văn An | 1 | Áo thun nam basic | 2 |
| 1 | Nguyễn Văn An | 5 | Quần short thể thao | 1 |
| 4 | Nguyễn Văn An | 2 | Áo sơ mi nữ | 1 |
| 4 | Nguyễn Văn An | 4 | Quần jean nam | 1 |

Hãy ghi nhớ bước 2: nối từ phía "một" sang phía "nhiều" làm **tăng số dòng** và lặp lại dữ liệu của phía "một". Điều này hoàn toàn bình thường khi bạn xem chi tiết, nhưng có thể gây ra con số sai khi bạn cộng tiền. Bài I09 sẽ cho bạn thấy điều đó.

## Cẩn thận khi trộn LEFT JOIN và JOIN

Giả sử bạn muốn liệt kê **mọi** khách hàng cùng những sản phẩm họ đã mua. Bạn nhớ dùng `LEFT JOIN` cho bước đầu, nhưng các bước sau vẫn là `JOIN`:

```sql
SELECT c.customer_id, p.product_name
FROM customers c
LEFT JOIN orders o  ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p     ON p.product_id = oi.product_id;
```

**Kết quả:**

| customer_id | product_name |
|---|---|
| 1 | Áo thun nam basic |
| 1 | Quần short thể thao |
| 2 | Điện thoại Nova 5 |

*… và 62 dòng nữa*

Kết quả có 65 dòng, đúng bằng số dòng hàng, và bốn khách chưa mua đã biến mất. Lý do: `LEFT JOIN orders` có giữ lại họ, với `o.order_id` là `NULL`. Nhưng ngay sau đó, `JOIN order_items` là nối trong, và một dòng có `o.order_id` là `NULL` không ghép được với dòng hàng nào, nên bị loại.

Quy tắc là: một khi đã `LEFT JOIN` sang một bảng, các bảng nối **tiếp theo từ bảng đó** cũng phải là `LEFT JOIN`.

```sql
SELECT c.customer_id, p.product_name
FROM customers c
LEFT JOIN orders o       ON o.customer_id = c.customer_id
LEFT JOIN order_items oi ON oi.order_id = o.order_id
LEFT JOIN products p     ON p.product_id = oi.product_id;
```

**Kết quả:**

| customer_id | product_name |
|---|---|
| 1 | Áo thun nam basic |
| 1 | Quần short thể thao |
| 2 | Điện thoại Nova 5 |

*… và 66 dòng nữa*

Giờ kết quả có 69 dòng: 65 dòng hàng, cộng 4 dòng cho bốn khách chưa mua, với `product_name` là `NULL`.

> **Lưu ý.** Đừng "đi tắt" khi nối. `orders` và `products` không có cột nào chung, nên viết `orders o JOIN products p ON o.order_id = p.product_id` vẫn chạy được nhưng hoàn toàn vô nghĩa: nó ghép đơn số 5 với sản phẩm số 5. Hai bảng này chỉ liên hệ với nhau **qua** `order_items`, nên bạn phải nối qua bảng đó.

## Kết luận

Nối nhiều bảng chỉ là nối hai bảng, lặp lại nhiều lần:

- vẽ đường đi giữa các bảng cần dùng; mỗi bước là một `JOIN` với một khóa nối;
- mỗi `JOIN` thêm một bảng vào bảng ghép đang có, và điều kiện `ON` chỉ được dùng những bảng đã có mặt trước đó;
- một bảng có thể được nối vào chỉ để lọc, như `orders` khi lọc trạng thái đơn;
- nối sang phía "nhiều" làm tăng số dòng và lặp lại dữ liệu phía "một";
- sau một `LEFT JOIN`, các bảng nối tiếp từ bảng đó cũng phải là `LEFT JOIN`, nếu không dòng không khớp sẽ bị loại;
- khi chia một con số tổng theo nhóm, hãy kiểm tra tổng các nhóm có khớp với con số ban đầu không.

## Quiz

### Câu 1

Để tính doanh thu theo **nhà cung cấp**, chỉ tính các đơn đã giao, bạn cần những bảng nào?

- A. `orders`, `suppliers`
- B. `order_items`, `products`, `suppliers`
- C. `order_items`, `orders`, `products`, `suppliers`
- D. `orders`, `customers`, `suppliers`

**Đáp án: C.** Tiền nằm ở `order_items`, trạng thái ở `orders`, nhà cung cấp của sản phẩm ở `products`, tên nhà cung cấp ở `suppliers`. Phương án B thiếu bảng để lọc trạng thái.

### Câu 2

Đơn 5 có 5 dòng hàng. Câu lệnh sau trả về gì?

```sql
SELECT o.order_id, c.full_name, oi.product_id
FROM orders o
JOIN customers c    ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_id = 5;
```

- A. 1 dòng
- B. 5 dòng, tên khách lặp lại trên mỗi dòng
- C. 5 dòng, tên khách chỉ có ở dòng đầu
- D. 25 dòng

**Đáp án: B.** Nối sang `order_items`, phía "nhiều", tạo một dòng cho mỗi dòng hàng; dữ liệu của phía "một" được lặp lại.

**Kết quả:**

| order_id | full_name | product_id |
|---|---|---|
| 5 | PHẠM THỊ DUNG  | 17 |
| 5 | PHẠM THỊ DUNG  | 11 |
| 5 | PHẠM THỊ DUNG  | 10 |

*… và 2 dòng nữa*

### Câu 3

Trong câu lệnh `customers c LEFT JOIN orders o … JOIN order_items oi ON oi.order_id = o.order_id`, những khách chưa mua có xuất hiện trong kết quả không?

- A. Có, với các cột đơn hàng là `NULL`
- B. Không, vì `JOIN order_items` loại những dòng có `o.order_id` là `NULL`
- C. Có, và được ghép với mọi dòng hàng
- D. Tùy vào thứ tự các cột trong `SELECT`

**Đáp án: B.** `JOIN` cần một dòng khớp, mà `NULL` không khớp với giá trị nào. Muốn giữ những khách này, `order_items` cũng phải được nối bằng `LEFT JOIN`.

### Câu 4

Vì sao doanh thu theo danh mục nên tính bằng `SUM(oi.quantity * oi.unit_price)` thay vì `SUM(o.total_amount)`?

- A. Vì `total_amount` có thể là `NULL`
- B. Vì một đơn có thể có sản phẩm của nhiều danh mục, mà `total_amount` là tiền của **cả đơn**
- C. Vì `SUM` không dùng được với `total_amount`
- D. Hai cách cho cùng kết quả

**Đáp án: B.** Đơn 5 có cả điện thoại, tai nghe lẫn đồ sạc. Nếu cộng `total_amount` của nó vào từng danh mục, mỗi danh mục sẽ nhận trọn 8050, và tổng các danh mục sẽ vượt xa doanh thu thật. Bài I09 sẽ phân tích kỹ hiện tượng này.

### Câu 5

Câu lệnh sau báo lỗi. Vì sao?

```sql
SELECT oi.order_id, p.product_name, cat.category_name
FROM order_items oi
JOIN categories cat ON cat.category_id = p.category_id
JOIN products p     ON p.product_id = oi.product_id;
```

- A. Vì không được nối quá ba bảng
- B. Vì điều kiện `ON` của `categories` dùng bảng `p`, mà lúc đó `p` chưa được nối vào
- C. Vì alias `cat` dài hơn ba ký tự
- D. Vì thiếu `WHERE`

**Đáp án: B.** Các `JOIN` được thêm vào lần lượt, nên điều kiện `ON` chỉ được dùng những bảng đã xuất hiện phía trước. Đổi chỗ hai dòng `JOIN`, đúng theo đường đi `order_items → products → categories`, là câu lệnh chạy được.

**Lỗi**

```text
Binder Error: Referenced table "p" not found!
Candidate tables: "cat"
```

## Thực hành

### Bài 1. Chi tiết một đơn hàng

Hiển thị chi tiết đơn 16: `order_id`, `order_date`, tên khách (`full_name`), `product_name`, `quantity`, `unit_price` và `thanh_tien` (số lượng × đơn giá). Sắp `thanh_tien` giảm dần.

Gợi ý: cần bốn bảng `orders`, `customers`, `order_items`, `products`, tức ba `JOIN`.

**Lời giải**

```sql
SELECT o.order_id, o.order_date, c.full_name, p.product_name,
       oi.quantity, oi.unit_price, oi.quantity * oi.unit_price AS thanh_tien
FROM orders o
JOIN customers c    ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p     ON p.product_id = oi.product_id
WHERE o.order_id = 16
ORDER BY thanh_tien DESC;
```

**Kết quả:**

| order_id | order_date | full_name | product_name | quantity | unit_price | thanh_tien |
|---|---|---|---|---|---|---|
| 16 | 2024-11-11 | Vũ Thị Em | Điện thoại Nova 5 | 1 | 5990 | 5990 |
| 16 | 2024-11-11 | Vũ Thị Em | Sạc nhanh 20W | 1 | 250 | 250 |

Một lỗi hay gặp là nối sản phẩm thẳng với đơn hàng (`ON p.product_id = o.order_id`). Sản phẩm phải được nối với **dòng hàng**, vì chỉ `order_items` mới biết đơn nào chứa sản phẩm nào.

### Bài 2. Doanh thu theo nhà cung cấp

Với các đơn **không bị hủy**, tính tổng số lượng bán (`so_luong`) và doanh thu (`doanh_thu`) theo **nhà cung cấp**: `supplier_name`, `so_luong`, `doanh_thu`. Sắp `doanh_thu` giảm dần.

Gợi ý: đường đi là `order_items → orders` (để lọc trạng thái) và `order_items → products → suppliers`.

**Lời giải**

```sql
SELECT s.supplier_name,
       SUM(oi.quantity) AS so_luong,
       SUM(oi.quantity * oi.unit_price) AS doanh_thu
FROM order_items oi
JOIN orders o    ON o.order_id = oi.order_id
JOIN products p  ON p.product_id = oi.product_id
JOIN suppliers s ON s.supplier_id = p.supplier_id
WHERE o.status <> 'cancelled'
GROUP BY s.supplier_name
ORDER BY doanh_thu DESC;
```

**Kết quả:**

| supplier_name | so_luong | doanh_thu |
|---|---|---|
| Điện máy Sao Mai | 11 | 48930 |
| Gia dụng An Phú | 13 | 13110 |
| Phụ kiện Tân Tiến | 22 | 7890 |
| Công ty May Việt | 17 | 4800 |
| Thời trang Lụa Xanh | 9 | 2320 |

"Điện máy Sao Mai" dẫn đầu nhờ bán điện thoại. Sản phẩm chưa rõ nhà cung cấp ("Bình giữ nhiệt 500ml") bị `JOIN suppliers` loại; nếu muốn thấy cả phần doanh thu đó, hãy dùng `LEFT JOIN suppliers`, và bạn sẽ có thêm một dòng với `supplier_name` là `NULL`.

### Bài 3. Khách hàng của một nhà cung cấp

Những khách hàng nào đã mua (trong đơn không bị hủy) ít nhất một sản phẩm của nhà cung cấp "Điện máy Sao Mai"? Hiển thị `customer_id`, `full_name`, mỗi khách một lần, sắp theo `customer_id`.

Gợi ý: đường đi từ khách hàng tới nhà cung cấp gồm bốn bước nối. Một khách mua nhiều sản phẩm của nhà cung cấp này sẽ xuất hiện nhiều lần, vậy bạn cần gì để mỗi khách chỉ hiện một lần?

**Lời giải**

```sql
SELECT DISTINCT c.customer_id, c.full_name
FROM customers c
JOIN orders o       ON o.customer_id = c.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p     ON p.product_id = oi.product_id
JOIN suppliers s    ON s.supplier_id = p.supplier_id
WHERE s.supplier_name = 'Điện máy Sao Mai'
  AND o.status <> 'cancelled'
ORDER BY c.customer_id;
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 2 | trần thị bình |
| 4 | PHẠM THỊ DUNG  |
| 6 | Vũ Thị Em |
| 8 | Bùi Thị Hạnh |
| 9 | Ngô Quốc Khánh |
| 10 | Dương Thị Lan |

Có 6 khách. Nếu thiếu `DISTINCT`, bạn sẽ nhận 10 dòng, vì mỗi dòng hàng phù hợp là một dòng kết quả và khách 2, 4, 6 bị lặp lại. Nếu quên lọc đơn hủy, kết quả sẽ có thêm khách 7, người có một đơn mua điện thoại đã bị hủy.
