# Hàm tổng hợp và NULL

*3 phút đọc*

"Giá trung bình của các sản phẩm thuộc danh mục Áo là bao nhiêu?" Câu hỏi nghe thật đơn giản, nhưng có một chi tiết: một trong bốn chiếc áo chưa được định giá. Vậy bạn tính trung bình trên 4 sản phẩm hay 3 sản phẩm? Chiếc áo chưa có giá được coi là "không tính", hay là "giá 0"?

Hệ thống đã có sẵn một lựa chọn cho bạn. Và trước khi báo cáo bất kỳ con số trung bình nào, bạn cần biết lựa chọn đó là gì.

## Quy tắc chung

| Hàm | Với các dòng có `NULL` | Khi không có dòng nào |
|---|---|---|
| `COUNT(*)` | đếm cả | trả về `0` |
| `COUNT(cột)` | bỏ qua | trả về `0` |
| `SUM`, `AVG`, `MIN`, `MAX` | bỏ qua | trả về `NULL` |

Nói ngắn gọn: **mọi hàm tổng hợp, trừ `COUNT(*)`, đều bỏ qua `NULL`**.

## AVG chỉ tính trên các giá trị có mặt

Danh mục Áo (4) có 4 sản phẩm, với giá 150, 320, 450 và `NULL`:

```sql
SELECT COUNT(*) AS so_san_pham,
       COUNT(price) AS co_gia,
       SUM(price) AS tong_gia,
       AVG(price) AS gia_tb,
       SUM(price) * 1.0 / COUNT(*) AS chia_cho_tat_ca
FROM products
WHERE category_id = 4;
```

**Kết quả:**

| so_san_pham | co_gia | tong_gia | gia_tb | chia_cho_tat_ca |
|---|---|---|---|---|
| 4 | 3 | 920 | 306.6666666666667 | 230.0 |

Hai cột cuối là hai cách hiểu khác nhau về "giá trung bình":

- `AVG(price)` bằng 920 chia cho **3**, khoảng 306,7: sản phẩm chưa có giá **không được tính**.
- `SUM(price) / COUNT(*)` bằng 920 chia cho **4**, tức 230: sản phẩm chưa có giá bị coi như **giá 0**.

Cách nào đúng? Điều đó phụ thuộc vào câu hỏi. Thường thì `AVG` đúng với ý người hỏi: "giá trung bình của những sản phẩm đã được định giá". Nhưng điều quan trọng là bạn phải **chủ động chọn**, và khi báo cáo, nên nói rõ con số được tính trên bao nhiêu sản phẩm. Nếu muốn coi `NULL` là 0 một cách tường minh, bạn sẽ dùng hàm `COALESCE` ở bài I33.

## Khi không có dòng nào

Điều gì xảy ra khi `WHERE` không giữ lại dòng nào?

```sql
SELECT COUNT(*) AS so_don, SUM(total_amount) AS doanh_thu, MAX(order_date) AS ngay_gan_nhat
FROM orders
WHERE status = 'returned';
```

**Kết quả:**

| so_don | doanh_thu | ngay_gan_nhat |
|---|---|---|
| 0 | NULL | NULL |

`COUNT` trả về 0, nhưng `SUM` lại là `NULL`, không phải 0. Trên một báo cáo hay một trang dashboard, ô `NULL` thường hiện thành một ô trống, và người đọc có thể hiểu nhầm đó là "lỗi" hoặc "chưa có số liệu".

## Khi cả cột đều là NULL

Nếu mọi giá trị của cột trong phạm vi tính toán đều là `NULL`, kết quả cũng là `NULL`. Chẳng hạn, các đơn bị hủy đều không có ngày giao:

```sql
SELECT MAX(delivered_date) AS ngay_giao_gan_nhat
FROM orders
WHERE status = 'cancelled';
```

**Kết quả:**

| ngay_giao_gan_nhat |
|---|
| NULL |

## Câu lệnh được xử lý như thế nào?

```sql
SELECT COUNT(*) AS so_dong, COUNT(price) AS co_gia, AVG(price) AS gia_tb
FROM products
WHERE category_id = 4;
```

**Bước 1 – FROM products, WHERE category_id = 4.** Còn lại 4 sản phẩm, một sản phẩm có giá `NULL`:

**Kết quả:**

| product_name | price |
|---|---|
| Áo thun nam basic | 150 |
| Áo sơ mi nữ | 320 |
| Áo khoác gió | 450 |
| Áo len cổ lọ | NULL |

**Bước 2 – Tổng hợp.** `COUNT(*)` đếm cả 4 dòng. `COUNT(price)` bỏ qua dòng `NULL`, còn 3. `AVG(price)` cộng 3 giá trị có mặt, được 920, rồi chia cho **3**:

**Kết quả:**

| so_dong | co_gia | gia_tb |
|---|---|---|
| 4 | 3 | 306.6666666666667 |

## Ba lời khuyên khi báo cáo số liệu

**Nói rõ phạm vi của con số trung bình.** "Giá trung bình là 306,7" là đúng, nhưng chỉ cho 3 trên 4 sản phẩm. Khi dữ liệu có `NULL`, hãy báo kèm `COUNT(cột)` để người đọc biết con số được tính trên bao nhiêu dòng.

**Đừng mặc định tổng của "không có gì" là 0.** `SUM` trên tập rỗng là `NULL`. Nếu báo cáo cần hiển thị số 0, bạn sẽ học cách đổi `NULL` thành 0 ở bài I33.

**Cẩn thận với "trung bình của các trung bình".** Lương trung bình của cả công ty **không** bằng trung bình cộng của lương trung bình từng phòng, khi các phòng có số người khác nhau. Bạn sẽ thấy rõ điều này bằng số liệu ở bài B47.

## Kết luận

`NULL` âm thầm ảnh hưởng tới mọi con số tổng hợp. Hãy nhớ:

- mọi hàm tổng hợp trừ `COUNT(*)` đều bỏ qua `NULL`;
- `AVG(cột)` chia cho số giá trị có mặt, khác với `SUM(cột) / COUNT(*)`;
- trên tập rỗng, `COUNT` trả về 0, còn `SUM`, `AVG`, `MIN`, `MAX` trả về `NULL`;
- cột toàn `NULL` cho kết quả tổng hợp là `NULL`;
- khi báo cáo, nói rõ con số được tính trên bao nhiêu dòng.

## Quiz

### Câu 1

Câu lệnh sau trả về gì?

```sql
SELECT AVG(x) AS tb
FROM (VALUES (100), (NULL), (200)) AS t(x);
```

- A. 100.0
- B. 150.0
- C. `NULL`
- D. 300.0

**Đáp án: B.** `AVG` bỏ qua `NULL`: (100 + 200) / 2 = 150. Nếu coi `NULL` là 0, kết quả sẽ là 100.

**Kết quả:**

| tb |
|---|
| 150.0 |

### Câu 2

Không có đơn hàng nào có trạng thái `returned`. Câu lệnh sau trả về gì?

```sql
SELECT SUM(total_amount) AS doanh_thu
FROM orders
WHERE status = 'returned';
```

- A. 0
- B. `NULL`
- C. Không có dòng nào
- D. Báo lỗi

**Đáp án: B.** `SUM` trên tập rỗng trả về `NULL`, và kết quả vẫn có một dòng. Chỉ có `COUNT` là trả về 0.

**Kết quả:**

| doanh_thu |
|---|
| NULL |

### Câu 3

Hàm tổng hợp nào **tính cả** các dòng có `NULL`?

- A. `COUNT(*)`
- B. `COUNT(phone)`
- C. `AVG(price)`
- D. `MAX(delivered_date)`

**Đáp án: A.** `COUNT(*)` đếm dòng, không quan tâm giá trị của cột nào. Các hàm còn lại đều bỏ qua `NULL`.

### Câu 4

Danh mục 4 có giá 150, 320, 450 và `NULL`. Câu lệnh sau trả về gì?

```sql
SELECT SUM(price) * 1.0 / COUNT(*) AS ket_qua
FROM products
WHERE category_id = 4;
```

- A. 230.0
- B. 306.666…
- C. `NULL`
- D. 920.0

**Đáp án: A.** `SUM(price)` bỏ qua `NULL` nên bằng 920, nhưng `COUNT(*)` đếm cả 4 dòng: 920 / 4 = 230. Đây không phải là `AVG(price)`.

**Kết quả:**

| ket_qua |
|---|
| 230.0 |

### Câu 5

Câu lệnh sau trả về gì, biết rằng mọi đơn bị hủy đều chưa có ngày giao?

```sql
SELECT MAX(delivered_date) AS ket_qua
FROM orders
WHERE status = 'cancelled';
```

- A. Ngày giao gần nhất của đơn bị hủy
- B. `NULL`
- C. 0
- D. Báo lỗi

**Đáp án: B.** Cả cột trong phạm vi tính toán đều là `NULL`, nên kết quả tổng hợp cũng là `NULL`.

**Kết quả:**

| ket_qua |
|---|
| NULL |

## Thực hành

### Bài 1. Hai cách tính giá trung bình

Với toàn bộ sản phẩm, hãy tính: số sản phẩm (`so_sp`), số sản phẩm có giá (`co_gia`), giá trung bình của các sản phẩm có giá (`gia_tb`, làm tròn 1 chữ số), và giá trung bình nếu coi sản phẩm chưa có giá là giá 0 (`gia_tb_tinh_ca_null`, làm tròn 1 chữ số).

Gợi ý: `AVG(price)` tự bỏ qua `NULL`; coi `NULL` là 0 tương đương với chia tổng cho **số dòng**.

**Lời giải**

```sql
SELECT COUNT(*) AS so_sp,
       COUNT(price) AS co_gia,
       ROUND(AVG(price), 1) AS gia_tb,
       ROUND(SUM(price) * 1.0 / COUNT(*), 1) AS gia_tb_tinh_ca_null
FROM products;
```

**Kết quả:**

| so_sp | co_gia | gia_tb | gia_tb_tinh_ca_null |
|---|---|---|---|
| 20 | 19 | 1344.7 | 1277.5 |

Hai con số trung bình là 1344.7 và 1277.5. Cách nào "đúng"? Ở đây, một sản phẩm chưa có giá không có nghĩa là nó có giá 0, nên `gia_tb` hợp lý hơn. Lưu ý đừng viết `AVG(price) * 1.0 / COUNT(*)`: `AVG` đã là trung bình rồi, chia thêm nữa là chia hai lần.

### Bài 2. Trạng thái không tồn tại

Ứng dụng hỏi số liệu của trạng thái `returned` (hàng bị trả lại), trong khi cửa hàng chưa có đơn nào như vậy. Viết câu lệnh trả về `so_don` và `doanh_thu` cho trạng thái này, rồi giải thích vì sao hai cột có giá trị thuộc hai "loại" khác nhau.

Gợi ý: lọc `status = 'returned'`, dùng `COUNT(*)` và `SUM(total_amount)`, rồi so với bảng quy tắc ở đầu bài.

**Lời giải**

```sql
SELECT COUNT(*) AS so_don, SUM(total_amount) AS doanh_thu
FROM orders
WHERE status = 'returned';
```

**Kết quả:**

| so_don | doanh_thu |
|---|---|
| 0 | NULL |

`so_don` là 0, vì `COUNT` đếm được 0 dòng. `doanh_thu` là `NULL`, vì không có giá trị nào để cộng. Câu lệnh hoàn toàn đúng; ô trống trong kết quả là một kết quả hợp lệ, không phải lỗi.
