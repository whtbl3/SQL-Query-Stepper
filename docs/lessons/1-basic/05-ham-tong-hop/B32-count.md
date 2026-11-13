# COUNT

*2 phút đọc*

"Cửa hàng có bao nhiêu khách hàng?" "Tháng này có bao nhiêu đơn bị hủy?" Ở các chương trước, để trả lời những câu hỏi như vậy, bạn phải chạy câu lệnh rồi tự đếm số dòng trong kết quả. Với 15 khách hàng thì còn đếm được. Với 15 triệu khách hàng thì hoàn toàn không thể.

Đã đến lúc để database làm việc đếm thay bạn. Bài này giới thiệu `COUNT`, hàm đầu tiên trong một nhóm hàm mới và rất quan trọng: **hàm tổng hợp**.

## Hàm tổng hợp khác gì hàm thường?

Các hàm ở chương trước, như `UPPER` hay `ROUND`, tính **trên từng dòng**: 15 dòng đi vào thì 15 dòng đi ra. **Hàm tổng hợp** (aggregate function) thì tính **trên nhiều dòng cùng lúc**: 15 dòng đi vào, nhưng chỉ **một** giá trị đi ra.

Chương này giới thiệu năm hàm tổng hợp phổ biến nhất: `COUNT` (đếm), `SUM` (tổng), `AVG` (trung bình), `MIN` (nhỏ nhất) và `MAX` (lớn nhất).

## COUNT(*): đếm số dòng

`COUNT(*)` đếm số dòng:

```sql
SELECT COUNT(*) AS so_khach
FROM customers;
```

**Kết quả:**

| so_khach |
|---|
| 15 |

Kết hợp với `WHERE`, bạn đếm được những dòng thỏa một điều kiện. `WHERE` lọc trước, rồi `COUNT` mới đếm những gì còn lại:

```sql
SELECT COUNT(*) AS so_khach_ha_noi
FROM customers
WHERE city = 'Hà Nội';
```

**Kết quả:**

| so_khach_ha_noi |
|---|
| 5 |

Nếu không có dòng nào thỏa điều kiện, `COUNT(*)` trả về **0**, chứ không phải `NULL` hay một bảng rỗng.

> **Lưu ý.** Hãy luôn đặt alias cho hàm tổng hợp. Nếu không, hệ thống sẽ tự đặt tên cột, chẳng hạn `count_star()`, vừa khó đọc vừa khác nhau giữa các hệ.

## Nhiều hàm tổng hợp trong một câu lệnh

Bạn có thể đặt nhiều hàm tổng hợp, thậm chí kết hợp chúng với phép tính, trong cùng một `SELECT`:

```sql
SELECT COUNT(*) AS so_don_da_giao, COUNT(*) * 1.0 / 38 AS ti_le
FROM orders
WHERE status = 'delivered';
```

**Kết quả:**

| so_don_da_giao | ti_le |
|---|---|
| 29 | 0.7631578947368421 |

## Không trộn cột thường với hàm tổng hợp

Thử đặt cột `city` cạnh `COUNT(*)`:

```sql
SELECT city, COUNT(*) AS so_khach
FROM customers;
```

**Lỗi**

```text
Binder Error: column "city" must appear in the GROUP BY clause or must be part of an aggregate function.
Either add it to the GROUP BY list, or use ANY_VALUE("city") if the exact value of "city" is not important.
```

Hệ thống báo lỗi, và lý do rất dễ hiểu: kết quả của `COUNT(*)` chỉ có **một dòng**, trong khi cột `city` có 15 giá trị. Hệ thống không biết nên hiển thị thành phố nào cạnh con số 15. Nếu điều bạn thật sự muốn là "đếm số khách **theo từng thành phố**", bạn cần mệnh đề `GROUP BY`, sẽ học ở bài B41.

## Câu lệnh được xử lý như thế nào?

Hãy xem câu lệnh đếm số đơn bị hủy:

```sql
SELECT COUNT(*) AS so_don_huy
FROM orders
WHERE status = 'cancelled';
```

**Bước 1 – FROM orders.** Hệ thống lấy toàn bộ 38 đơn hàng.

**Bước 2 – WHERE status = 'cancelled'.** Còn lại 4 dòng.

**Kết quả:**

| order_id | status |
|---|---|
| 6 | cancelled |
| 12 | cancelled |
| 22 | cancelled |
| 30 | cancelled |

**Bước 3 – Tổng hợp với COUNT(\*).** 4 dòng được gom lại thành **một dòng duy nhất**, chứa con số 4.

**Kết quả:**

| so_don_huy |
|---|
| 4 |

## Đếm trên đúng bảng

Câu hỏi "cửa hàng có bao nhiêu đơn hàng?" phải được đếm trên bảng `orders`, nơi mỗi đơn là một dòng: kết quả là 38. Nếu bạn đếm trên `order_items`, bạn nhận về số **dòng hàng**, vì một đơn có thể gồm nhiều sản phẩm:

```sql
SELECT COUNT(*) AS so_dong_hang
FROM order_items;
```

**Kết quả:**

| so_dong_hang |
|---|
| 65 |

Khi một con số trông "lạ", hãy thay `COUNT(*)` bằng `SELECT *` và chạy lại, để tận mắt xem những dòng nào đang được đếm.

> **Trên các hệ khác.** Trên MySQL với chế độ cũ (khi tắt tùy chọn `ONLY_FULL_GROUP_BY`), câu `SELECT city, COUNT(*) FROM customers` không báo lỗi, mà trả về một thành phố **bất kỳ** cạnh con số 15, rất dễ gây hiểu nhầm. MySQL 8 ở chế độ mặc định, PostgreSQL, SQL Server và môi trường học đều báo lỗi câu này.

## Kết luận

`COUNT` là bước đầu tiên để database "trả lời bằng con số". Hãy nhớ:

- hàm tổng hợp gom nhiều dòng thành một giá trị;
- `COUNT(*)` đếm số dòng; kết hợp `WHERE` để đếm các dòng thỏa điều kiện;
- không có dòng nào để đếm thì `COUNT(*)` trả về 0;
- luôn đặt alias cho hàm tổng hợp;
- không đặt cột thường cạnh hàm tổng hợp khi chưa có `GROUP BY`;
- đếm trên đúng bảng: số đơn ở `orders`, số dòng hàng ở `order_items`.

## Quiz

### Câu 1

Có 2 khách ở Nha Trang. Kết quả của câu lệnh sau có bao nhiêu **dòng**, và giá trị là gì?

```sql
SELECT COUNT(*) AS so_khach
FROM customers
WHERE city = 'Nha Trang';
```

- A. 2 dòng, mỗi dòng một khách
- B. 1 dòng, giá trị 2
- C. 1 dòng, giá trị 15
- D. 2 dòng, mỗi dòng giá trị 1

**Đáp án: B.** Hàm tổng hợp gom các dòng đã lọc thành một dòng duy nhất.

**Kết quả:**

| so_khach |
|---|
| 2 |

### Câu 2

Không có đơn hàng nào có trạng thái `returned`. Câu lệnh sau trả về gì?

```sql
SELECT COUNT(*) AS so_don
FROM orders
WHERE status = 'returned';
```

- A. `NULL`
- B. 0
- C. Không có dòng nào
- D. Báo lỗi

**Đáp án: B.** `COUNT(*)` luôn trả về đúng một dòng; không có gì để đếm thì kết quả là 0.

**Kết quả:**

| so_don |
|---|
| 0 |

### Câu 3

Câu lệnh sau cho kết quả gì?

```sql
SELECT status, COUNT(*) AS so_don
FROM orders;
```

- A. 4 dòng, mỗi trạng thái một dòng
- B. 1 dòng với một trạng thái bất kỳ và số 38
- C. Thông báo lỗi
- D. 38 dòng

**Đáp án: C.** Cột `status` không nằm trong hàm tổng hợp và câu lệnh chưa có `GROUP BY`, nên hệ thống không biết hiển thị trạng thái nào cạnh con số 38.

**Lỗi**

```text
Binder Error: column "status" must appear in the GROUP BY clause or must be part of an aggregate function.
Either add it to the GROUP BY list, or use ANY_VALUE("status") if the exact value of "status" is not important.
```

### Câu 4

Bạn muốn biết cửa hàng có bao nhiêu **đơn hàng**. Câu lệnh nào đúng?

- A. `SELECT COUNT(*) FROM order_items;`
- B. `SELECT COUNT(*) FROM orders;`
- C. `SELECT COUNT(*) FROM customers;`
- D. `SELECT COUNT(order_id) FROM products;`

**Đáp án: B.** Mỗi đơn là một dòng của `orders`. Bảng `order_items` có nhiều dòng cho một đơn, nên A cho 65 thay vì 38.

### Câu 5

Hàm tổng hợp khác hàm thường (như `UPPER`, `ROUND`) ở điểm nào?

- A. Hàm tổng hợp chỉ dùng được với số
- B. Hàm tổng hợp tính trên nhiều dòng và trả về một giá trị, còn hàm thường tính trên từng dòng
- C. Hàm tổng hợp phải đặt trong `WHERE`
- D. Không có khác biệt

**Đáp án: B.** Đó là lý do hàm tổng hợp không đứng chung được với cột thường khi chưa có `GROUP BY`.

## Thực hành

### Bài 1. Số đơn đã giao

Cửa hàng đã giao thành công bao nhiêu đơn hàng? Đặt tên cột kết quả là `so_don_da_giao`.

Gợi ý: đếm trên bảng `orders`, sau khi lọc `status = 'delivered'`.

**Lời giải**

```sql
SELECT COUNT(*) AS so_don_da_giao
FROM orders
WHERE status = 'delivered';
```

**Kết quả:**

| so_don_da_giao |
|---|
| 29 |

Có 29 đơn đã giao. Nếu quên `WHERE`, bạn sẽ nhận con số 38, là tổng số đơn, gồm cả đơn đã hủy và đơn chưa giao.

### Bài 2. Nhân viên kinh doanh lương từ 15 triệu

Phòng Kinh doanh (2) có bao nhiêu nhân viên lương từ 15000 trở lên? Đặt tên cột kết quả là `so_nhan_vien`.

Gợi ý: hai điều kiện ghép bằng `AND`; đếm sau khi lọc.

**Lời giải**

```sql
SELECT COUNT(*) AS so_nhan_vien
FROM employees
WHERE department_id = 2 AND salary >= 15000;
```

**Kết quả:**

| so_nhan_vien |
|---|
| 4 |

Có 4 người. Nếu viết `salary > 15000`, bạn chỉ nhận được 2, vì hai nhân viên lương đúng 15000 bị loại.

### Bài 3. Số dòng hàng của đơn lớn nhất

Đơn hàng số 5 gồm bao nhiêu **dòng hàng**, tức là bao nhiêu sản phẩm khác nhau? Đặt tên cột kết quả là `so_dong_hang`.

Gợi ý: thông tin từng sản phẩm trong đơn nằm ở bảng `order_items`.

**Lời giải**

```sql
SELECT COUNT(*) AS so_dong_hang
FROM order_items
WHERE order_id = 5;
```

**Kết quả:**

| so_dong_hang |
|---|
| 5 |

Đơn 5 có 5 dòng hàng. Đừng nhầm số dòng hàng với **tổng số lượng** sản phẩm: đơn 5 có 5 loại sản phẩm, nhưng tổng cộng 9 chiếc. Tính tổng số lượng cần đến `SUM`, bạn sẽ học ở bài B34.
