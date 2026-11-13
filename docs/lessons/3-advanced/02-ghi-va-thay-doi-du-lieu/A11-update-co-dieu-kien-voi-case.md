# UPDATE có điều kiện với CASE

*4 phút đọc*

Phòng kinh doanh quyết định điều chỉnh giá theo bậc: sản phẩm dưới 300 nghìn tăng 20%, sản phẩm từ 300 nghìn đến 1 triệu tăng 5%, còn sản phẩm trên 1 triệu giữ nguyên giá. Ba mức điều chỉnh, ba nhóm sản phẩm. Cách đầu tiên bạn nghĩ tới có lẽ là viết ba câu `UPDATE`, mỗi câu cho một nhóm.

Cách đó trông hợp lý, nhưng ẩn chứa một cái bẫy: sau câu thứ nhất, một số sản phẩm đã đổi giá, và có thể "nhảy" sang nhóm của câu thứ hai, rồi bị tăng giá **thêm một lần nữa**. Bài này cho bạn thấy cái bẫy đó, và cách tránh nó bằng một công cụ bạn đã biết từ bài I31: biểu thức `CASE`, giờ được đặt trong `SET`.

## Bẫy của nhiều câu UPDATE nối tiếp

Hãy thử cách viết ba câu trên một bản sao (câu thứ ba là "giữ nguyên", nên thực ra chỉ cần hai câu). Bảng `products_goc` là một bản sao khác, giữ lại giá gốc để so sánh trong suốt bài:

```sql
CREATE TABLE products_goc AS SELECT * FROM products;
CREATE TABLE products_hai_lenh AS SELECT * FROM products;

UPDATE products_hai_lenh
SET price = ROUND(price * 1.2)
WHERE price < 300;

UPDATE products_hai_lenh
SET price = ROUND(price * 1.05)
WHERE price BETWEEN 300 AND 1000;
```

✓ Lệnh chạy thành công · 8 dòng bị ảnh hưởng.

Câu thứ nhất sửa 7 sản phẩm, câu thứ hai sửa 8 sản phẩm. Nhưng chỉ có 7 sản phẩm thực sự có giá từ 300 đến 1000 **trước khi** điều chỉnh. Sản phẩm thừa ra là ai?

```sql
SELECT p.product_id, p.product_name, p.price AS gia_cu, h.price AS gia_sau_hai_lenh
FROM products_goc p
JOIN products_hai_lenh h ON h.product_id = p.product_id
WHERE p.price < 300 AND h.price >= 300;
```

**Kết quả:**

| product_id | product_name | gia_cu | gia_sau_hai_lenh |
|---|---|---|---|
| 10 | Sạc nhanh 20W | 250 | 315 |

"Sạc nhanh 20W" có giá 250, thuộc nhóm tăng 20%. Câu lệnh thứ nhất tăng nó lên 300, đúng bằng ngưỡng của nhóm thứ hai, và câu lệnh thứ hai tăng nó thêm 5% thành 315. Một sản phẩm bị tăng giá hai lần, không ai cố ý, và không có lỗi nào được báo. Vấn đề nằm ở chỗ mỗi câu lệnh nhìn thấy dữ liệu **đã bị câu trước sửa**.

## CASE trong SET: mỗi dòng chỉ được xét một lần

Giải pháp là gom mọi quy tắc vào **một** câu `UPDATE`, và để `CASE` chọn mức điều chỉnh cho từng dòng:

```sql
UPDATE products
SET price = CASE
                WHEN price < 300 THEN ROUND(price * 1.2)
                WHEN price <= 1000 THEN ROUND(price * 1.05)
                ELSE price
            END;
```

✓ Lệnh chạy thành công · 20 dòng bị ảnh hưởng.

```sql
SELECT price FROM products WHERE product_id = 10;
```

**Kết quả:**

| price |
|---|
| 300 |

"Sạc nhanh 20W" giờ có giá 300, đúng như quy định. Trong một câu `UPDATE`, mọi biểu thức đều được tính với giá trị **cũ** của dòng, như bạn đã học ở bài A08. Vì vậy, mỗi sản phẩm chỉ được xét **một lần**, theo giá trước khi điều chỉnh, và không thể "nhảy nhóm".

Câu lệnh này không có `WHERE`, và đó là chủ đích: mọi sản phẩm đều đi qua `CASE`. Những sản phẩm trên 1 triệu rơi vào nhánh `ELSE price`, tức được gán lại đúng giá cũ. Sản phẩm chưa có giá cũng vậy: `NULL < 300` là "không biết", nên nó đi tới `ELSE`, và giá vẫn là `NULL`.

## Đừng quên ELSE

Nhánh `ELSE price` quan trọng hơn vẻ ngoài của nó. Thử bỏ nó đi, trên một bản sao:

```sql
CREATE TABLE products_thieu_else AS SELECT * FROM products_goc;

UPDATE products_thieu_else
SET price = CASE
                WHEN price < 300 THEN ROUND(price * 1.2)
                WHEN price <= 1000 THEN ROUND(price * 1.05)
            END;
```

✓ Lệnh chạy thành công · 20 dòng bị ảnh hưởng.

```sql
SELECT COUNT(*) AS so_sp_mat_gia
FROM products_thieu_else
WHERE price IS NULL;
```

**Kết quả:**

| so_sp_mat_gia |
|---|
| 6 |

Như bạn đã học ở bài I31, một `CASE` không có `ELSE` trả về `NULL` khi không nhánh nào khớp. Kết quả: năm sản phẩm trên 1 triệu bị **mất giá**, cộng với "Áo len cổ lọ" vốn đã không có giá. Đây là cùng một cái bẫy với truy vấn con trong `SET` ở bài A10, chỉ khác hình dạng. Quy tắc chung: **trong `SET`, mọi dòng bị sửa đều phải nhận được một giá trị có nghĩa**. Hoặc giới hạn những dòng bị sửa bằng `WHERE`, hoặc dùng `ELSE cột` để giữ nguyên những dòng còn lại.

## Câu lệnh được xử lý như thế nào?

Hãy xem câu `UPDATE` với `CASE` đúng ở trên xử lý bốn sản phẩm đại diện.

**Bước 1 – Chọn dòng.** Không có `WHERE`, nên cả 20 sản phẩm đều được xét.

**Bước 2 – Tính CASE với giá cũ của từng dòng.** Bảng dưới đây đặt giá cũ của bốn sản phẩm (lấy từ bản sao `products_goc`) cạnh nhánh `CASE` mà chúng rơi vào và giá mới:

**Kết quả:**

| product_id | gia_cu | nhanh | gia_moi |
|---|---|---|---|
| 10 | 250 | tăng 20% | 300 |
| 15 | 990 | tăng 5% | 1040 |
| 16 | 1290 | giữ nguyên | 1290 |
| 18 | NULL | giữ nguyên | NULL |

**Bước 3 – Kiểm tra ràng buộc và ghi.** Giá mới của mọi dòng đều hợp lệ, và 20 dòng được ghi, kể cả những dòng được gán lại đúng giá cũ.

Hãy để ý "Máy xay sinh tố": giá cũ 990 thuộc nhóm tăng 5%, và giá mới là 1040, **vượt** ngưỡng 1000. Với ba câu `UPDATE` nối tiếp, chuyện vượt ngưỡng như vậy có thể kéo theo một lần điều chỉnh nữa; với `CASE`, nó không còn quan trọng, vì mỗi dòng chỉ được xét một lần.

## CASE cho nhiều cột cùng lúc

Mỗi cột trong `SET` có thể có một `CASE` riêng. Cuối ngày 31/12/2025, bộ phận vận hành chốt trạng thái các đơn đang mở theo hai quy tắc: đơn đang giao (`shipping`) được xác nhận đã giao trong ngày; đơn đang chờ (`pending`) đặt trước ngày 25/12 được chuyển sang đang giao.

```sql
UPDATE orders
SET status = CASE
                 WHEN status = 'shipping' THEN 'delivered'
                 WHEN order_date < DATE '2025-12-25' THEN 'shipping'
                 ELSE status
             END,
    delivered_date = CASE
                         WHEN status = 'shipping' THEN DATE '2025-12-31'
                         ELSE delivered_date
                     END
WHERE status IN ('pending', 'shipping');
```

✓ Lệnh chạy thành công · 5 dòng bị ảnh hưởng.

```sql
SELECT order_id, order_date, status, delivered_date
FROM orders
WHERE order_id >= 34
ORDER BY order_id;
```

**Kết quả:**

| order_id | order_date | status | delivered_date |
|---|---|---|---|
| 34 | 2025-11-28 | delivered | 2025-12-31 |
| 35 | 2025-12-05 | delivered | 2025-12-31 |
| 36 | 2025-12-18 | shipping | NULL |
| 37 | 2025-12-22 | shipping | NULL |
| 38 | 2025-12-28 | pending | NULL |

Hai đơn đang giao chuyển sang đã giao, kèm ngày giao; hai đơn chờ đặt trước 25/12 chuyển sang đang giao; đơn 38 đặt ngày 28/12 vẫn đang chờ. Hãy để ý cả hai `CASE` đều kiểm tra `status = 'shipping'`: vì mọi biểu thức dùng giá trị **cũ**, cột `delivered_date` vẫn "thấy" trạng thái `shipping` ban đầu, dù cột `status` của cùng dòng đang được đổi thành `delivered`. Lần này có `WHERE`, nên câu lệnh chỉ đụng tới 5 đơn đang mở, thay vì cả 38 đơn.

## Kết luận

`CASE` trong `SET` cho phép một câu `UPDATE` áp dụng nhiều quy tắc khác nhau cho nhiều nhóm dòng:

- nhiều câu `UPDATE` nối tiếp có thể sửa một dòng nhiều lần, khi dòng đó "nhảy" sang nhóm của câu sau;
- gom các quy tắc vào một `CASE` trong `SET`: mỗi dòng được xét đúng một lần, theo giá trị cũ;
- luôn có `ELSE cột` để giữ nguyên những dòng không thuộc nhóm nào, hoặc giới hạn những dòng bị sửa bằng `WHERE`;
- mỗi cột trong `SET` có thể có `CASE` riêng, và mọi `CASE` đều nhìn thấy giá trị cũ của dòng.

## Quiz

### Câu 1

Một sản phẩm giá 280. Sau hai câu lệnh sau, chạy lần lượt, giá của nó là bao nhiêu?

```sql
UPDATE products SET price = price + 50 WHERE price < 300;
UPDATE products SET price = price + 10 WHERE price >= 300;
```

- A. 280
- B. 330
- C. 340
- D. 290

**Đáp án: C.** Câu thứ nhất đưa giá lên 330; câu thứ hai nhìn thấy giá 330, nên cộng thêm 10.

### Câu 2

Viết lại hai câu lệnh ở Câu 1 thành một câu `UPDATE` với `CASE`, thì sản phẩm giá 280 có giá bao nhiêu?

- A. 280
- B. 330
- C. 340
- D. 290

**Đáp án: B.** Trong một câu lệnh, `CASE` dùng giá cũ 280, nên chỉ nhánh "dưới 300" được áp dụng.

### Câu 3

Câu lệnh sau làm gì với sản phẩm có giá 2000?

```sql
UPDATE products
SET price = CASE WHEN price < 1000 THEN price + 100 END;
```

- A. Giữ nguyên giá 2000
- B. Đặt giá thành `NULL`
- C. Tăng giá thành 2100
- D. Câu lệnh báo lỗi

**Đáp án: B.** Không nhánh nào khớp và không có `ELSE`, nên `CASE` trả về `NULL`.

### Câu 4

Trong câu lệnh sau, với một đơn đang ở trạng thái `shipping`, cột `delivered_date` nhận giá trị gì?

```sql
UPDATE orders
SET status = CASE WHEN status = 'shipping' THEN 'delivered' ELSE status END,
    delivered_date = CASE WHEN status = 'shipping' THEN DATE '2025-12-31' ELSE delivered_date END
WHERE order_id = 34;
```

- A. `DATE '2025-12-31'`, vì `CASE` thứ hai vẫn thấy trạng thái cũ `shipping`
- B. Giữ nguyên, vì `status` đã đổi thành `delivered`
- C. `NULL`
- D. Câu lệnh báo lỗi

**Đáp án: A.** Mọi biểu thức trong `SET` đều dùng giá trị trước khi sửa của dòng.

### Câu 5

Cách nào **không** an toàn khi điều chỉnh giá theo bậc cho mọi sản phẩm?

- A. Một câu `UPDATE` với `CASE … ELSE price END`
- B. Một câu `UPDATE` với `CASE` không có `ELSE`, và không có `WHERE`
- C. Một câu `UPDATE` với `CASE` không có `ELSE`, và `WHERE` chỉ chọn những sản phẩm thuộc các nhánh của `CASE`
- D. Tập dượt bằng `SELECT` với cùng biểu thức `CASE` trước khi chạy

**Đáp án: B.** Những sản phẩm không thuộc nhánh nào sẽ bị đặt giá thành `NULL`.

## Thực hành

### Bài 1. Tăng lương theo phòng ban

Công ty tăng lương theo phòng: phòng Kinh doanh (mã 2) tăng 5%, phòng Kho vận (mã 5) tăng 8%, các phòng còn lại tăng 3%. Giám đốc (nhân viên 1) không thuộc diện điều chỉnh. Mọi mức lương mới làm tròn đến hàng đơn vị. Hãy tập dượt bằng `SELECT` (xem tổng quỹ lương trước và sau), rồi chạy `UPDATE` bằng một câu duy nhất.

Gợi ý: `CASE department_id WHEN … THEN …` là dạng đơn giản của `CASE`, như ở bài I31. Thực tập sinh chưa có phòng ban sẽ rơi vào nhánh nào?

**Lời giải**

```sql
SELECT SUM(salary) AS quy_luong_hien_tai,
       SUM(CASE
               WHEN employee_id = 1 THEN salary
               WHEN department_id = 2 THEN ROUND(salary * 1.05)
               WHEN department_id = 5 THEN ROUND(salary * 1.08)
               ELSE ROUND(salary * 1.03)
           END) AS quy_luong_moi
FROM employees;
```

**Kết quả:**

| quy_luong_hien_tai | quy_luong_moi |
|---|---|
| 394000 | 408370 |

```sql
UPDATE employees
SET salary = CASE department_id
                 WHEN 2 THEN ROUND(salary * 1.05)
                 WHEN 5 THEN ROUND(salary * 1.08)
                 ELSE ROUND(salary * 1.03)
             END
WHERE employee_id <> 1;
```

✓ Lệnh chạy thành công · 16 dòng bị ảnh hưởng.

```sql
SELECT SUM(salary) AS quy_luong_sau_dieu_chinh FROM employees;
```

**Kết quả:**

| quy_luong_sau_dieu_chinh |
|---|
| 408370 |

Quỹ lương tăng từ 394000 lên 408370, đúng con số đã tập dượt. Có hai cách để giữ nguyên lương giám đốc: một nhánh riêng trong `CASE` (như câu tập dượt), hoặc `WHERE employee_id <> 1` (như câu `UPDATE`). Thực tập sinh có `department_id` là `NULL`, không khớp với `WHEN 2` hay `WHEN 5`, nên rơi xuống `ELSE` và được tăng 3%: đúng với quy định "các phòng còn lại", nhưng nếu công ty muốn khác, bạn cần một nhánh riêng.

### Bài 2. Gắn nhãn tồn kho

Thêm cột `muc_ton` vào bảng `products`, rồi điền nhãn cho mọi sản phẩm bằng một câu `UPDATE`: `'Hết hàng'` nếu tồn kho bằng 0, `'Sắp hết'` nếu dưới 20, và `'Đủ hàng'` cho phần còn lại. Đếm số sản phẩm của mỗi nhãn, sắp số lượng giảm dần.

Gợi ý: một `ALTER TABLE`, một `UPDATE` với `CASE`, một `SELECT` có `GROUP BY`.

**Lời giải**

```sql
ALTER TABLE products ADD COLUMN muc_ton VARCHAR;

UPDATE products
SET muc_ton = CASE
                  WHEN stock = 0 THEN 'Hết hàng'
                  WHEN stock < 20 THEN 'Sắp hết'
                  ELSE 'Đủ hàng'
              END;
```

✓ Lệnh chạy thành công · 20 dòng bị ảnh hưởng.

```sql
SELECT muc_ton, COUNT(*) AS so_sp
FROM products
GROUP BY muc_ton
ORDER BY so_sp DESC;
```

**Kết quả:**

| muc_ton | so_sp |
|---|---|
| Đủ hàng | 14 |
| Sắp hết | 4 |
| Hết hàng | 2 |

14 sản phẩm đủ hàng, 4 sản phẩm sắp hết và 2 sản phẩm đã hết. Lần này `ELSE` không phải là "giữ nguyên" mà là một nhãn thật, nên không sản phẩm nào bị bỏ trống. Hãy để ý rằng cột `muc_ton` là dữ liệu **dư thừa**: nó tính được từ `stock`, và sẽ trở nên sai ngay khi tồn kho thay đổi mà không ai cập nhật nhãn. Ở bài A32, bạn sẽ thấy một cách tốt hơn để có nhãn này mà không phải lưu nó: dùng view.
