# Thực hành: Chuẩn hóa tên khách hàng

Trước khi in thiệp tri ân cuối năm, bộ phận chăm sóc khách hàng phát hiện danh sách tên trông rất lộn xộn: có tên viết thường hết, có tên viết hoa hết, có tên thừa khoảng trắng. Ở bài B16, bạn cũng đã thấy những tên này làm thứ tự sắp xếp trở nên kỳ lạ. Nhiệm vụ của bạn là tìm ra chúng và chuẩn hóa lại.

Trong các bảng kết quả dưới đây, dấu · biểu thị một khoảng trắng để bạn dễ nhìn.

## Bài 1. Tìm tên có khoảng trắng thừa

Tìm khách hàng có tên thừa khoảng trắng ở **đầu hoặc cuối**, hoặc có **hai khoảng trắng liền nhau** ở giữa. Hiển thị `customer_id`, `full_name` và `do_dai` (độ dài tên), sắp theo `customer_id`.

Gợi ý: một tên thừa khoảng trắng ở đầu hoặc cuối thì sẽ khác chính nó sau khi `TRIM`; còn hai khoảng trắng liền nhau tìm được bằng mẫu `LIKE '%  %'`, với hai dấu cách.

**Lời giải**

```sql
SELECT customer_id, full_name, LENGTH(full_name) AS do_dai
FROM customers
WHERE full_name <> TRIM(full_name) OR full_name LIKE '%  %'
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | full_name | do_dai |
|---|---|---|
| 3 | '··Lê·Văn·Cường' | 14 |
| 4 | 'PHẠM·THỊ·DUNG·' | 14 |
| 5 | 'Hoàng··Minh·Đức' | 15 |

*Dấu · biểu thị một khoảng trắng.*

Có 3 khách. Nếu chỉ dùng điều kiện với `TRIM`, bạn sẽ bỏ sót khách số 5, người có khoảng trắng thừa ở giữa tên. Còn nếu dùng mẫu `LIKE '% %'` với chỉ một dấu cách, gần như mọi tên đều khớp, vì họ và tên nào cũng có khoảng trắng.

## Bài 2. Tìm tên sai chữ hoa chữ thường

Tìm khách hàng có tên viết **toàn chữ thường** hoặc **toàn chữ hoa**. Hiển thị `customer_id`, `full_name`, sắp theo `customer_id`.

Gợi ý: một chuỗi viết thường hết thì không thay đổi khi đưa qua `LOWER`; tương tự với `UPPER`.

**Lời giải**

```sql
SELECT customer_id, full_name
FROM customers
WHERE full_name = LOWER(full_name) OR full_name = UPPER(full_name)
ORDER BY customer_id;
```

**Kết quả:**

| customer_id | full_name |
|---|---|
| 2 | 'trần·thị·bình' |
| 4 | 'PHẠM·THỊ·DUNG·' |

*Dấu · biểu thị một khoảng trắng.*

Đó là khách số 2 ("trần thị bình") và khách số 4 ("PHẠM THỊ DUNG "). Nếu bạn dùng `AND` thay vì `OR`, kết quả sẽ rỗng, vì một cái tên có chữ cái không thể vừa toàn chữ thường vừa toàn chữ hoa.

## Bài 3. Tạo tên chuẩn

Tạo cột `ten_chuan` cho mọi khách: bỏ khoảng trắng ở hai đầu, thay hai khoảng trắng liền nhau bằng một, rồi viết hoa toàn bộ. Hiển thị `customer_id`, `full_name`, `ten_chuan`, sắp theo `ten_chuan`.

Gợi ý: ba bước `TRIM`, `REPLACE`, `UPPER` lồng vào nhau, tính từ trong ra ngoài. Có thể sắp xếp theo alias `ten_chuan`.

**Lời giải**

```sql
SELECT customer_id,
       full_name,
       UPPER(REPLACE(TRIM(full_name), '  ', ' ')) AS ten_chuan
FROM customers
ORDER BY ten_chuan;
```

**Kết quả:**

| customer_id | full_name | ten_chuan |
|---|---|---|
| 8 | 'Bùi·Thị·Hạnh' | 'BÙI·THỊ·HẠNH' |
| 10 | 'Dương·Thị·Lan' | 'DƯƠNG·THỊ·LAN' |
| 5 | 'Hoàng··Minh·Đức' | 'HOÀNG·MINH·ĐỨC' |
| 13 | 'Hồ·Văn·Phát' | 'HỒ·VĂN·PHÁT' |
| 14 | 'Kiều·Thị·Quyên' | 'KIỀU·THỊ·QUYÊN' |
| 15 | 'Lâm·Văn·Sơn' | 'LÂM·VĂN·SƠN' |
| 3 | '··Lê·Văn·Cường' | 'LÊ·VĂN·CƯỜNG' |
| 11 | 'Lý·Văn·Minh' | 'LÝ·VĂN·MINH' |
| 1 | 'Nguyễn·Văn·An' | 'NGUYỄN·VĂN·AN' |
| 9 | 'Ngô·Quốc·Khánh' | 'NGÔ·QUỐC·KHÁNH' |
| 4 | 'PHẠM·THỊ·DUNG·' | 'PHẠM·THỊ·DUNG' |
| 12 | 'Trương·Thị·Ngân' | 'TRƯƠNG·THỊ·NGÂN' |
| 2 | 'trần·thị·bình' | 'TRẦN·THỊ·BÌNH' |
| 6 | 'Vũ·Thị·Em' | 'VŨ·THỊ·EM' |
| 7 | 'Đỗ·Văn·Giang' | 'ĐỖ·VĂN·GIANG' |

*Dấu · biểu thị một khoảng trắng.*

Sau khi chuẩn hóa, thứ tự sắp xếp hợp lý hơn hẳn: "LÊ VĂN CƯỜNG" không còn nhảy lên đầu, "TRẦN THỊ BÌNH" về đúng vị trí. "ĐỖ VĂN GIANG" vẫn ở cuối, vì môi trường học sắp xếp theo mã ký tự. Cẩn thận với cách viết `REPLACE(full_name, ' ', '')`: nó xóa **mọi** khoảng trắng, biến "Nguyễn Văn An" thành "NguyễnVănAn".

## Bài 4. Kiểm tra lại sau chuẩn hóa

`REPLACE(s, '  ', ' ')` chỉ thay **một lượt** cho mỗi cặp hai khoảng trắng. Hãy kiểm tra: (a) sau khi chuẩn hóa, còn tên nào chứa hai khoảng trắng liền nhau không; (b) điều gì xảy ra với một chuỗi có **ba** khoảng trắng liền nhau như `'Hoàng   Minh'`.

Gợi ý: với (a), áp dụng mẫu `LIKE '%  %'` lên biểu thức đã chuẩn hóa; với (b), chạy `REPLACE` trên một chuỗi hằng và quan sát kết quả.

**Câu hỏi về kết quả**

Với chuỗi `'Hoàng   Minh'` (ba khoảng trắng liền nhau), một lượt `REPLACE(s, '  ', ' ')` cho ra gì?

- A. `'Hoàng Minh'`, chỉ còn một khoảng trắng
- B. `'Hoàng  Minh'`, vẫn còn hai khoảng trắng
- C. `'HoàngMinh'`, không còn khoảng trắng nào

**Đáp án: B.**

**Lời giải**

(a) Không còn tên nào:

```sql
SELECT customer_id, full_name
FROM customers
WHERE REPLACE(TRIM(full_name), '  ', ' ') LIKE '%  %';
```

**Kết quả:**

*(Không có dòng nào)*

| customer_id | full_name |
|---|---|

(b) Với ba khoảng trắng, một lượt `REPLACE` chỉ đưa về hai khoảng trắng, nên chuỗi vẫn chưa sạch:

```sql
SELECT REPLACE('Hoàng   Minh', '  ', ' ') AS mot_lan,
       REPLACE(REPLACE('Hoàng   Minh', '  ', ' '), '  ', ' ') AS hai_lan;
```

**Kết quả:**

| mot_lan | hai_lan |
|---|---|
| 'Hoàng··Minh' | 'Hoàng·Minh' |

*Dấu · biểu thị một khoảng trắng.*

Với dữ liệu hiện tại của cửa hàng, một lượt `REPLACE` là đủ. Nhưng với dữ liệu thật, bạn có thể phải lồng nhiều lượt, hoặc dùng các hàm biểu thức chính quy mà cú pháp mỗi hệ một khác. Bài học rút ra: sau mỗi lần làm sạch dữ liệu, hãy **kiểm tra lại** kết quả, đừng mặc định là mọi thứ đã sạch.
