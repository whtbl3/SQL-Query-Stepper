# Thực hành: Gộp danh sách khách hàng và nhà cung cấp

Cuối năm, công ty tổ chức hội nghị đối tác và mời cả khách hàng lẫn nhà cung cấp. Đội sự kiện cần một danh sách khách mời chung, muốn biết nên đặt thêm văn phòng ở đâu, tò mò liệu có ai vừa là khách hàng vừa là người liên hệ của một nhà cung cấp, và cần chuẩn bị hồ sơ hoạt động của một khách hàng thân thiết để trao giải.

Mỗi yêu cầu cần một toán tử tập hợp. Trước khi viết, hãy tự hỏi: mình cần **gộp** hai danh sách, tìm **phần chung**, hay tìm **phần riêng**? Và nếu gộp, có cần loại dòng trùng không?

## Bài 1. Danh sách khách mời

Lập danh sách khách mời gồm khách hàng (tên đã bỏ khoảng trắng thừa ở hai đầu) và nhà cung cấp (tên công ty). Hiển thị `ten`, `city` và `loai` (`'Khách hàng'` hoặc `'Nhà cung cấp'`), sắp theo `loai` rồi `ten`.

Gợi ý: hai vế có cùng ba cột; tên khách hàng cần được làm sạch bằng một hàm chuỗi trước khi xếp chồng.

**Lời giải**

```sql
SELECT TRIM(full_name) AS ten, city, 'Khách hàng' AS loai
FROM customers
UNION ALL
SELECT supplier_name, city, 'Nhà cung cấp'
FROM suppliers
ORDER BY loai, ten;
```

**Kết quả:**

| ten | city | loai |
|---|---|---|
| Bùi Thị Hạnh | Hà Nội | Khách hàng |
| Dương Thị Lan | Nha Trang | Khách hàng |
| Hoàng  Minh Đức | Cần Thơ | Khách hàng |
| Hồ Văn Phát | Cần Thơ | Khách hàng |
| Kiều Thị Quyên | Nha Trang | Khách hàng |
| Lâm Văn Sơn | Hà Nội | Khách hàng |

*… và 15 dòng nữa*

Đủ 21 khách mời. Ở đây `UNION` cũng cho cùng kết quả, vì cột `loai` khiến không dòng nào của hai nhóm trùng nhau. Nhưng chính vì hai nhóm chắc chắn khác nhau, `UNION ALL` thể hiện đúng ý hơn, và chạy nhanh hơn vì không phải tìm dòng trùng.

## Bài 2. Nên mở văn phòng ở đâu?

Các phòng ban của công ty đặt ở một vài thành phố (cột `location` của bảng `departments`). Ban Giám đốc cần hai danh sách thành phố, mỗi danh sách sắp tăng dần:

- (a) những thành phố có khách hàng nhưng công ty **chưa có** văn phòng nào;
- (b) những thành phố có **đủ cả ba**: khách hàng, nhà cung cấp và văn phòng của công ty.

Gợi ý: (a) là phần riêng của một danh sách. (b) là phần chung của ba danh sách; một toán tử tập hợp có thể nối nhiều hơn hai vế, giống như `UNION` ở bài I15.

**Lời giải**

(a)

```sql
SELECT city FROM customers
EXCEPT
SELECT location FROM departments
ORDER BY city;
```

**Kết quả:**

| city |
|---|
| Cần Thơ |
| Hải Phòng |
| Nha Trang |

(b)

```sql
SELECT city FROM customers
INTERSECT
SELECT city FROM suppliers
INTERSECT
SELECT location FROM departments
ORDER BY city;
```

**Kết quả:**

| city |
|---|
| Hà Nội |
| TP. Hồ Chí Minh |
| Đà Nẵng |

Cần Thơ, Hải Phòng và Nha Trang có khách hàng nhưng chưa có văn phòng; còn Hà Nội, TP. Hồ Chí Minh và Đà Nẵng có đủ cả ba. Để ý rằng cột thứ ba tên là `location` chứ không phải `city`, nhưng điều đó không quan trọng: các cột được ghép theo vị trí, và tên cột của kết quả lấy từ vế đầu tiên.

## Bài 3. Người liên hệ cũng là khách hàng?

Có người liên hệ nào của nhà cung cấp (cột `contact_name`) **trùng tên** với một khách hàng không? Hãy so sánh sau khi chuẩn hóa tên: bỏ khoảng trắng ở hai đầu, thay hai khoảng trắng liền nhau bằng một, và viết hoa toàn bộ. Hiển thị cột `ten_chuan`, sắp tăng dần. Sau đó thử so sánh **không** chuẩn hóa, và giải thích sự khác biệt.

Gợi ý: bạn đã chuẩn hóa tên khách hàng ở bài B30 bằng `TRIM`, `REPLACE` và `UPPER`. Hai vế phải được đưa về cùng một dạng.

**Lời giải**

```sql
SELECT UPPER(REPLACE(TRIM(full_name), '  ', ' ')) AS ten_chuan
FROM customers
INTERSECT
SELECT UPPER(REPLACE(TRIM(contact_name), '  ', ' '))
FROM suppliers
ORDER BY ten_chuan;
```

**Kết quả:**

| ten_chuan |
|---|
| LÊ VĂN CƯỜNG |
| PHẠM THỊ DUNG |

So sánh không chuẩn hóa:

```sql
SELECT full_name FROM customers
INTERSECT
SELECT contact_name FROM suppliers;
```

**Kết quả:**

*(Không có dòng nào)*

| full_name |
|---|

Không chuẩn hóa thì không tìm thấy ai: tên khách hàng "Lê Văn Cường" có hai khoảng trắng ở đầu, còn "PHẠM THỊ DUNG" được viết hoa toàn bộ và thừa khoảng trắng ở cuối. Với `INTERSECT`, chỉ cần khác nhau một ký tự là hai giá trị đã khác nhau. Sau khi chuẩn hóa, hai cặp tên này mới khớp. Dù vậy, trùng tên chưa chắc đã là cùng một người; muốn khẳng định, bạn cần đối chiếu thêm số điện thoại hoặc email.

## Bài 4. Dòng thời gian của một khách hàng

Khách hàng số 4 sắp được trao giải "khách hàng gắn bó". Đội sự kiện muốn in ra dòng thời gian hoạt động của khách này: mọi lần đặt đơn và mọi lần viết đánh giá, xếp theo ngày. Hiển thị `ngay`, `hoat_dong` (`'Đặt đơn'` hoặc `'Đánh giá'`), `ma` (mã đơn hoặc mã đánh giá) và `chi_tiet` (trạng thái của đơn, hoặc số sao của đánh giá dạng `'4 sao'`). Sắp theo `ngay`.

Gợi ý: đơn hàng và đánh giá là hai loại sự kiện khác nhau, nằm ở hai bảng khác nhau, nhưng có thể đưa về cùng một "khuôn" bốn cột. Cột `chi_tiet` của hai vế phải cùng kiểu: trạng thái là chuỗi, còn số sao là số nguyên, vậy cần làm gì với số sao?

**Lời giải**

```sql
SELECT order_date AS ngay, 'Đặt đơn' AS hoat_dong,
       order_id AS ma, status AS chi_tiet
FROM orders
WHERE customer_id = 4
UNION ALL
SELECT review_date, 'Đánh giá',
       review_id, CAST(rating AS VARCHAR) || ' sao'
FROM reviews
WHERE customer_id = 4
ORDER BY ngay;
```

**Kết quả:**

| ngay | hoat_dong | ma | chi_tiet |
|---|---|---|---|
| 2024-03-03 | Đặt đơn | 5 | delivered |
| 2024-03-12 | Đánh giá | 20 | 3 sao |
| 2024-03-15 | Đánh giá | 4 | 4 sao |
| 2024-03-18 | Đánh giá | 6 | 4 sao |
| 2024-10-12 | Đặt đơn | 15 | delivered |
| 2024-10-20 | Đánh giá | 18 | 4 sao |
| 2025-05-30 | Đặt đơn | 25 | delivered |
| 2025-12-18 | Đặt đơn | 36 | pending |

Khách 4 có 4 đơn hàng và 4 đánh giá, tổng cộng 8 sự kiện. Trong khoảng hai tuần sau đơn hàng đầu tiên, khách đã viết liền ba đánh giá. Xếp chồng nhiều loại sự kiện thành một dòng thời gian là một ứng dụng rất phổ biến của `UNION ALL`, từ lịch sử tài khoản ngân hàng đến nhật ký hoạt động của một ứng dụng. Phép `CAST(rating AS VARCHAR)` giúp hai vế của cột `chi_tiet` cùng kiểu chuỗi, nên câu lệnh chạy được ở mọi hệ quản trị.

Gộp, giao, trừ: với ba phép toán này cùng `FULL JOIN`, bạn đã có thể kết hợp và đối chiếu dữ liệu từ nhiều nguồn khác nhau. Chương tiếp theo sẽ cho bạn một công cụ mạnh hơn nữa: đặt cả một câu lệnh vào bên trong một câu lệnh khác.
