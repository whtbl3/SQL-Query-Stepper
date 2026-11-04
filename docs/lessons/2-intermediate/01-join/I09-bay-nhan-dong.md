# Bẫy nhân dòng khi JOIN rồi SUM

*4 phút đọc*

Bạn nối `orders` với `order_items` để biết mỗi khách đã mua bao nhiêu chiếc hàng, và tiện thể cộng luôn `total_amount` để có tổng tiền. Báo cáo cho thấy khách số 4 đã chi hơn **44 triệu đồng**. Bạn gửi báo cáo đi, đội marketing lập tức lên kế hoạch tặng quà cho "khách VIP".

Thực tế, khách số 4 chỉ chi khoảng **10,6 triệu**. Câu lệnh không báo lỗi gì, con số trông vẫn hợp lý, nhưng nó lớn gấp hơn bốn lần sự thật. Hiện tượng này gọi là **nhân dòng**, và nó là một trong những lỗi tốn kém nhất khi làm báo cáo bằng SQL, chính vì nó rất khó nhận ra.

## Nối sang phía "nhiều" lặp lại dữ liệu phía "một"

Nhớ lại bài I06: khi nối `orders` với `order_items`, mỗi đơn xuất hiện **một lần cho mỗi dòng hàng** của nó. Đơn 5 có 5 dòng hàng, nên `total_amount` của nó xuất hiện 5 lần:

```sql
SELECT o.order_id, o.total_amount, oi.product_id, oi.quantity
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_id = 5
ORDER BY oi.product_id;
```

**Kết quả:**

| order_id | total_amount | product_id | quantity |
|---|---|---|---|
| 5 | 8050 | 6 | 1 |
| 5 | 8050 | 8 | 2 |
| 5 | 8050 | 10 | 1 |
| 5 | 8050 | 11 | 3 |
| 5 | 8050 | 17 | 2 |

Khi chỉ xem chi tiết, điều này hoàn toàn bình thường. Con số 8050 lặp lại trên mỗi dòng nhưng vẫn đúng: đó là tổng tiền của **đơn** mà dòng hàng này thuộc về. Vấn đề chỉ bắt đầu khi bạn **cộng** nó lại.

## Cộng tiền sau khi nối: con số bị thổi phồng

![Đơn 26 có total_amount 1190 và ba dòng trong order_items; sau khi nối có ba dòng, mỗi dòng đều mang 1190, nên SUM(total_amount) ra 3570, gấp ba tiền thật của đơn](images/intermediate-09/nhan-dong.svg)

Đây là câu lệnh đã tạo ra con số 44 triệu:

```sql
SELECT o.customer_id,
       SUM(o.total_amount) AS tong_tien_sai,
       COUNT(*) AS so_dong
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.customer_id = 4
GROUP BY o.customer_id;
```

**Kết quả:**

| customer_id | tong_tien_sai | so_dong |
|---|---|---|
| 4 | 44630 | 10 |

Còn đây là câu lệnh đúng. Tổng tiền là thông tin của đơn hàng, nên chỉ cần bảng `orders`:

```sql
SELECT customer_id, SUM(total_amount) AS tong_tien, COUNT(*) AS so_don
FROM orders
WHERE customer_id = 4
GROUP BY customer_id;
```

**Kết quả:**

| customer_id | tong_tien | so_don |
|---|---|---|
| 4 | 10570 | 4 |

44630 so với 10570. Cột `so_dong` của câu lệnh sai đã gợi ý nguyên nhân: khách 4 chỉ có 4 đơn, nhưng bảng ghép có tới 10 dòng.

## Câu lệnh được xử lý như thế nào?

Hãy theo dõi câu lệnh sai từng bước:

```sql
SELECT o.customer_id, SUM(o.total_amount) AS tong_tien_sai
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.customer_id = 4
GROUP BY o.customer_id;
```

**Bước 1 – Trước khi nối.** Khách 4 có 4 đơn, tổng cộng 10570. Đây là con số đúng.

**Kết quả:**

| order_id | customer_id | total_amount |
|---|---|---|
| 5 | 4 | 8050 |
| 15 | 4 | 1090 |
| 25 | 4 | 770 |
| 36 | 4 | 660 |

**Bước 2 – JOIN order_items oi.** Mỗi đơn được nhân lên theo số dòng hàng của nó: 5 + 2 + 2 + 1 = 10 dòng. Cột `total_amount` lặp lại trên mỗi dòng.

**Kết quả:**

| order_id | total_amount | product_id |
|---|---|---|
| 5 | 8050 | 6 |
| 5 | 8050 | 8 |
| 5 | 8050 | 10 |
| 5 | 8050 | 11 |
| 5 | 8050 | 17 |
| 15 | 1090 | 2 |
| 15 | 1090 | 3 |
| 25 | 770 | 8 |
| 25 | 770 | 17 |
| 36 | 660 | 19 |

**Bước 3 – GROUP BY, SUM(o.total_amount).** `SUM` cộng cả 10 dòng: 8050 × 5 + 1090 × 2 + 770 × 2 + 660 = 44630. Đơn 5 bị cộng 5 lần, đơn 15 và 25 mỗi đơn 2 lần; chỉ đơn 36, với một dòng hàng duy nhất, được cộng đúng một lần.

**Kết quả:**

| customer_id | tong_tien_sai |
|---|---|
| 4 | 44630 |

`SUM` không làm gì sai cả: nó cộng đúng những gì nó nhận được. Lỗi nằm ở chỗ bảng ghép không còn mỗi đơn một dòng nữa.

## Cách phát hiện

Vì nhân dòng không gây ra lỗi nào, bạn phải tự kiểm tra. Ba câu hỏi sau giúp bạn phát hiện nó:

1. **Mỗi dòng của bảng ghép là gì?** Sau khi nối `orders` với `order_items`, mỗi dòng là một **dòng hàng**, không phải một đơn. Mọi cột thuộc về đơn, như `total_amount`, đều bị lặp lại.
2. **Số dòng có tăng lên không?** Đếm số dòng trước và sau khi nối. Nếu bảng ghép có nhiều dòng hơn số "thứ" bạn đang tính (số đơn, số khách…), dữ liệu đã bị nhân lên.
3. **Tổng có khớp không?** Kiểm tra chéo một con số bằng cách tính riêng trên bảng gốc. Chẳng hạn, tổng `total_amount` của mọi đơn là 90310, nhưng sau khi nối với `order_items` thì thành:

```sql
SELECT COUNT(*) AS so_dong, SUM(o.total_amount) AS tong_sau_khi_noi
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id;
```

**Kết quả:**

| so_dong | tong_sau_khi_noi |
|---|---|
| 65 | 165760 |

38 đơn đã trở thành 65 dòng, và tổng tiền gần như gấp đôi. Chỉ cần một phép kiểm tra như vậy là đủ để bạn không gửi đi một báo cáo sai.

## Cách tránh trong những trường hợp đơn giản

Trong nhiều trường hợp, bạn có thể tránh nhân dòng bằng những thói quen đơn giản:

- **Đừng nối bảng không cần thiết.** Muốn tổng tiền đơn hàng thì không cần `order_items`, như câu lệnh đúng ở trên.
- **Tính tiền ở đúng cấp.** Nếu đã nối tới `order_items`, hãy tính tiền từ dòng hàng: `SUM(oi.quantity * oi.unit_price)`, chứ không cộng `o.total_amount`.
- **Đếm bằng `COUNT(DISTINCT …)`.** Sau khi nối, số đơn là `COUNT(DISTINCT o.order_id)`, không phải `COUNT(*)`.

Áp dụng cả ba, bạn có được hồ sơ mua hàng đúng của khách 4 trong một câu lệnh:

```sql
SELECT o.customer_id,
       COUNT(DISTINCT o.order_id) AS so_don,
       SUM(oi.quantity) AS so_chiec,
       SUM(oi.quantity * oi.unit_price) AS tong_tien
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.customer_id = 4
GROUP BY o.customer_id;
```

**Kết quả:**

| customer_id | so_don | so_chiec | tong_tien |
|---|---|---|---|
| 4 | 4 | 17 | 10570 |

`tong_tien` là 10570, khớp với con số tính trên bảng `orders`.

> **Lưu ý.** Đừng "chữa cháy" bằng `SUM(DISTINCT o.total_amount)`. Cách này chỉ cộng các **giá trị khác nhau**, nên sẽ sai ngay khi hai đơn khác nhau có cùng tổng tiền: đơn 4 và đơn 9 đều có tổng tiền 740, và chỉ được cộng một lần. Trên toàn bộ bảng `orders`, `SUM(DISTINCT total_amount)` cho ra 69400 thay vì 90310, và không có cảnh báo nào cả.

## Hai phía "nhiều" cùng lúc

Trường hợp nguy hiểm nhất là khi bạn nối một bảng với **hai** bảng "nhiều" độc lập với nhau. Một sản phẩm có nhiều đánh giá, và cũng nằm trong nhiều dòng hàng. Nối `products` với cả `reviews` lẫn `order_items` sẽ tạo ra **mọi cặp** (đánh giá, dòng hàng):

```sql
SELECT COUNT(*) AS so_dong,
       COUNT(r.review_id) AS so_danh_gia,
       SUM(oi.quantity) AS so_chiec
FROM products p
JOIN reviews r      ON r.product_id = p.product_id
JOIN order_items oi ON oi.product_id = p.product_id
WHERE p.product_id = 8;
```

**Kết quả:**

| so_dong | so_danh_gia | so_chiec |
|---|---|---|
| 15 | 15 | 18 |

Sản phẩm 8 thực tế có 3 đánh giá và bán được 6 chiếc trong 5 dòng hàng. Nhưng 3 đánh giá × 5 dòng hàng = 15 dòng ghép, nên kết quả ghi 15 đánh giá và 18 chiếc: mỗi đánh giá bị đếm 5 lần, mỗi dòng hàng bị cộng 3 lần.

`COUNT(DISTINCT r.review_id)` sửa được số đánh giá, nhưng không có cách "distinct" nào sửa được tổng số chiếc. Cách sửa đúng là **tổng hợp riêng từng phía trước, rồi mới nối**. Bạn sẽ học cách làm điều đó ở bài I30, sau khi đã biết subquery và CTE.

## Kết luận

Nhân dòng không gây lỗi, nên bạn phải chủ động phòng tránh nó:

- nối sang phía "nhiều" lặp lại dữ liệu của phía "một" trên mỗi dòng;
- cộng một cột của phía "một" sau khi nối, như `SUM(o.total_amount)`, sẽ cho con số bị thổi phồng;
- hãy luôn tự hỏi mỗi dòng của bảng ghép là gì, đếm số dòng trước và sau khi nối, và kiểm tra chéo các con số tổng;
- tính tiền ở đúng cấp, đếm bằng `COUNT(DISTINCT …)`, và đừng nối những bảng không cần thiết;
- `SUM(DISTINCT …)` không phải là cách sửa, vì nó bỏ mất những giá trị trùng nhau;
- nối với hai bảng "nhiều" độc lập sẽ nhân chéo; cách sửa đúng là tổng hợp trước rồi mới nối (bài I30).

## Quiz

### Câu 1

Vì sao `SUM(o.total_amount)` sau khi nối `orders` với `order_items` lại cho kết quả sai?

- A. Vì `total_amount` có giá trị `NULL`
- B. Vì mỗi đơn xuất hiện một lần cho mỗi dòng hàng, nên `total_amount` bị cộng lặp
- C. Vì `JOIN` làm mất một số đơn
- D. Vì `SUM` không dùng được sau `JOIN`

**Đáp án: B.** Nối sang phía "nhiều" lặp lại dữ liệu của phía "một", và `SUM` cộng tất cả các bản lặp đó.

### Câu 2

Đơn 5 có `total_amount` là 8050 và có 5 dòng hàng. Câu lệnh sau trả về gì?

```sql
SELECT SUM(o.total_amount) AS ket_qua
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_id = 5;
```

- A. 8050
- B. 40250
- C. 1610
- D. 5

**Đáp án: B.** 8050 bị cộng 5 lần, mỗi lần cho một dòng hàng.

**Kết quả:**

| ket_qua |
|---|
| 40250 |

### Câu 3

Sau khi nối `orders` với `order_items`, biểu thức nào đếm đúng **số đơn**?

- A. `COUNT(*)`
- B. `COUNT(oi.product_id)`
- C. `COUNT(DISTINCT o.order_id)`
- D. `SUM(1)`

**Đáp án: C.** Mỗi dòng sau khi nối là một dòng hàng, nên A, B và D đều đếm số dòng hàng.

### Câu 4

Sản phẩm 12 có 3 đánh giá và nằm trong 4 dòng hàng. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(*) AS so_dong
FROM products p
JOIN reviews r      ON r.product_id = p.product_id
JOIN order_items oi ON oi.product_id = p.product_id
WHERE p.product_id = 12;
```

- A. 3
- B. 4
- C. 7
- D. 12

**Đáp án: D.** Hai phía "nhiều" độc lập nhân chéo với nhau: 3 × 4 = 12 dòng.

**Kết quả:**

| so_dong |
|---|
| 12 |

### Câu 5

Một đồng nghiệp sửa báo cáo tổng tiền theo khách bằng cách thay `SUM(o.total_amount)` thành `SUM(DISTINCT o.total_amount)`. Nhận xét nào đúng?

- A. Cách sửa đúng trong mọi trường hợp
- B. Cách sửa sai khi một khách có hai đơn trùng tổng tiền, vì chúng chỉ được cộng một lần
- C. Câu lệnh sẽ báo lỗi
- D. Kết quả không thay đổi

**Đáp án: B.** `DISTINCT` bỏ các giá trị trùng nhau, dù chúng thuộc về những đơn khác nhau. Cách đúng là không nối `order_items` khi không cần, hoặc tính tiền từ dòng hàng.

## Thực hành

### Bài 1. Hồ sơ mua hàng của khách 1

Với khách 1, viết **một** câu lệnh có nối `orders` và `order_items` để tính: số đơn (`so_don`), tổng số chiếc đã mua (`so_chiec`) và tổng tiền (`tong_tien`). Sau đó viết một câu lệnh kiểm tra `tong_tien`, chỉ dùng bảng `orders`.

Gợi ý: đếm đơn bằng `COUNT(DISTINCT …)`; tính tiền từ dòng hàng.

**Lời giải**

```sql
SELECT COUNT(DISTINCT o.order_id) AS so_don,
       SUM(oi.quantity) AS so_chiec,
       SUM(oi.quantity * oi.unit_price) AS tong_tien
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.customer_id = 1;
```

**Kết quả:**

| so_don | so_chiec | tong_tien |
|---|---|---|
| 5 | 10 | 5890 |

Câu lệnh kiểm tra:

```sql
SELECT SUM(total_amount) AS tong_tien_kiem_tra
FROM orders
WHERE customer_id = 1;
```

**Kết quả:**

| tong_tien_kiem_tra |
|---|
| 5890 |

Hai con số khớp nhau: 5890. Nếu dùng `COUNT(*)` cho số đơn, bạn sẽ nhận được 8, chính là số dòng hàng; còn nếu dùng `SUM(o.total_amount)`, bạn sẽ nhận được 9050, vì các đơn có hai dòng hàng bị cộng hai lần.

### Bài 2. Phát hiện nhân dòng

Một đồng nghiệp viết báo cáo "số đánh giá và số chiếc đã bán của mỗi sản phẩm" như dưới đây:

```sql
SELECT p.product_id,
       COUNT(r.review_id) AS so_danh_gia,
       SUM(oi.quantity) AS so_chiec
FROM products p
JOIN reviews r      ON r.product_id = p.product_id
JOIN order_items oi ON oi.product_id = p.product_id
GROUP BY p.product_id
ORDER BY p.product_id;
```

Theo báo cáo, sản phẩm 8 có 15 đánh giá và bán được 18 chiếc. Hãy viết hai câu lệnh kiểm tra: số đánh giá thật của sản phẩm 8 (chỉ dùng `reviews`) và số chiếc đã bán thật (chỉ dùng `order_items`). Vì sao báo cáo sai?

Gợi ý: đếm riêng từng phía, rồi so với báo cáo.

**Lời giải**

```sql
SELECT COUNT(*) AS so_danh_gia
FROM reviews
WHERE product_id = 8;
```

**Kết quả:**

| so_danh_gia |
|---|
| 3 |

```sql
SELECT SUM(quantity) AS so_chiec
FROM order_items
WHERE product_id = 8;
```

**Kết quả:**

| so_chiec |
|---|
| 6 |

Sản phẩm 8 thật ra có 3 đánh giá và bán được 6 chiếc. Báo cáo nối sản phẩm với hai bảng "nhiều" cùng lúc, nên tạo ra 3 × 5 = 15 dòng ghép: mỗi đánh giá bị đếm 5 lần, mỗi dòng hàng bị cộng 3 lần. Thêm `DISTINCT` cũng không cứu được: `COUNT(DISTINCT r.review_id)` cho đúng 3, nhưng `SUM(DISTINCT oi.quantity)` chỉ cộng các giá trị số lượng khác nhau (1 và 2) thành 3, chứ không phải 6. Bạn sẽ sửa báo cáo này một cách triệt để ở bài I30.
