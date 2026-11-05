# Thực hành: Giá trị tồn kho

Kế toán cần biết bao nhiêu vốn của cửa hàng đang "nằm" trong kho. Giá trị tồn của một sản phẩm bằng giá nhân với số lượng tồn; giá trị tồn của cả cửa hàng là tổng của tất cả những con số đó. Bốn bài dưới đây luyện cách tổng hợp trên biểu thức, và cách để ý tới những sản phẩm chưa có giá. Tiền tính bằng nghìn đồng.

## Bài 1. Tổng giá trị tồn kho

Tính tổng giá trị tồn kho của cửa hàng (`tong_gia_tri_ton`), và số sản phẩm thực sự được tính vào tổng này (`so_sp_duoc_tinh`).

Gợi ý: `SUM(price * stock)`; sản phẩm chưa có giá cho biểu thức `price * stock` là `NULL` và bị `SUM` bỏ qua. Để đếm số sản phẩm được tính, hãy đếm chính biểu thức đó.

**Lời giải**

```sql
SELECT SUM(price * stock) AS tong_gia_tri_ton,
       COUNT(price * stock) AS so_sp_duoc_tinh
FROM products;
```

**Kết quả:**

| tong_gia_tri_ton | so_sp_duoc_tinh |
|---|---|
| 658180 | 19 |

Tổng giá trị tồn khoảng 658 triệu đồng, tính trên 19 trong số 20 sản phẩm. Một lỗi hay gặp là viết `SUM(price) * SUM(stock)`: tổng giá nhân với tổng tồn kho không phải tổng giá trị tồn. Phép nhân phải được thực hiện **trên từng sản phẩm** trước, rồi mới cộng lại.

## Bài 2. Giá trị tồn của nhóm hàng điện tử

Tính tổng giá trị tồn của nhóm hàng điện tử, gồm danh mục Điện thoại (6) và Phụ kiện điện tử (7). So với kết quả của Bài 1, nhóm này chiếm khoảng bao nhiêu phần trăm?

Gợi ý: `WHERE category_id IN (6, 7)`; tính phần trăm bằng tay từ hai kết quả. Cách tính tỉ lệ này trong một câu lệnh duy nhất sẽ được học ở khóa Intermediate.

**Câu hỏi về kết quả**

So với tổng giá trị tồn ở Bài 1, nhóm hàng điện tử chiếm khoảng bao nhiêu?

- A. Khoảng một phần tư
- B. Khoảng một nửa
- C. Khoảng ba phần tư

**Đáp án: C.**

**Lời giải**

```sql
SELECT SUM(price * stock) AS gia_tri_ton_dien_tu
FROM products
WHERE category_id IN (6, 7);
```

**Kết quả:**

| gia_tri_ton_dien_tu |
|---|
| 494450 |

494450 / 658180 ≈ 75%: ba phần tư vốn tồn kho đang nằm ở hàng điện tử. Đây là thông tin rất đáng để bộ phận mua hàng lưu tâm.

## Bài 3. Giá trị tồn trung bình mỗi sản phẩm

Tính giá trị tồn trung bình của một sản phẩm (`tb_gia_tri_ton`, làm tròn đến hàng đơn vị), chỉ tính các sản phẩm đã có giá.

Gợi ý: `AVG(price * stock)` tự bỏ qua những sản phẩm có biểu thức `NULL`.

**Lời giải**

```sql
SELECT ROUND(AVG(price * stock), 0) AS tb_gia_tri_ton
FROM products;
```

**Kết quả:**

| tb_gia_tri_ton |
|---|
| 34641.0 |

Kết quả là 34641. Nếu bạn viết `SUM(price * stock) / COUNT(*)`, bạn sẽ chia cho cả 20 sản phẩm, kể cả sản phẩm chưa có giá, và nhận về khoảng 32909.

## Bài 4. Sản phẩm tồn kho giá trị lớn

(a) Có bao nhiêu sản phẩm có giá trị tồn **trên 50000** (50 triệu đồng), và tổng giá trị tồn của chúng là bao nhiêu? (b) Sản phẩm nào có giá trị tồn lớn nhất?

Gợi ý: với (a), lọc bằng biểu thức `price * stock > 50000` trong `WHERE`, rồi `COUNT` và `SUM`. Với (b), `MAX` chỉ cho giá trị, nên cần `ORDER BY ... LIMIT 1` để biết tên sản phẩm.

**Câu hỏi về kết quả**

Sản phẩm nào có giá trị tồn lớn nhất?

- A. Điện thoại Nova 5 Pro
- B. Điện thoại Nova 5
- C. Ốp lưng điện thoại
- D. Tai nghe Bluetooth Q2

**Đáp án: B.**

**Lời giải**

(a)

```sql
SELECT COUNT(*) AS so_sp, SUM(price * stock) AS tong_gia_tri
FROM products
WHERE price * stock > 50000;
```

**Kết quả:**

| so_sp | tong_gia_tri |
|---|---|
| 4 | 351650 |

(b)

```sql
SELECT product_name, price * stock AS gia_tri_ton
FROM products
ORDER BY gia_tri_ton DESC NULLS LAST
LIMIT 1;
```

**Kết quả:**

| product_name | gia_tri_ton |
|---|---|
| Điện thoại Nova 5 | 149750 |

Chỉ 4 sản phẩm đã chiếm hơn một nửa tổng giá trị tồn kho, trong đó "Điện thoại Nova 5" đứng đầu với gần 150 triệu đồng. Ở câu (a), nhớ viết lại biểu thức trong `WHERE` thay vì dùng alias; ở câu (b), `SELECT product_name, MAX(price * stock)` sẽ báo lỗi.

Chương Hàm tổng hợp đến đây là hết. Chương tiếp theo sẽ cho bạn sức mạnh thật sự: tính tổng hợp **theo từng nhóm**, như theo từng phòng ban hay từng tháng, chỉ trong một câu lệnh.
