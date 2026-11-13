# Thực hành: Đếm sản phẩm

Bộ phận mua hàng muốn kiểm tra "độ hoàn thiện" của danh mục sản phẩm: bao nhiêu sản phẩm đã có đủ thông tin, hàng còn bao nhiêu, và nguồn cung có đang phụ thuộc vào quá ít nhà cung cấp hay không. Bốn bài dưới đây luyện ba dạng `COUNT` và cách tính tỉ lệ phần trăm sao cho đúng trên mọi hệ quản trị.

## Bài 1. Hồ sơ danh mục sản phẩm

Trong một câu lệnh, tính số sản phẩm (`so_sp`), số sản phẩm đã có giá (`co_gia`), số sản phẩm đã có nhà cung cấp (`co_ncc`), số danh mục có sản phẩm (`so_danh_muc`) và số nhà cung cấp đang cung cấp hàng (`so_ncc`).

Gợi ý: `COUNT(*)` cho số sản phẩm, `COUNT(cột)` cho các cột có thể `NULL`, `COUNT(DISTINCT ...)` cho số danh mục và số nhà cung cấp.

**Lời giải**

```sql
SELECT COUNT(*) AS so_sp,
       COUNT(price) AS co_gia,
       COUNT(supplier_id) AS co_ncc,
       COUNT(DISTINCT category_id) AS so_danh_muc,
       COUNT(DISTINCT supplier_id) AS so_ncc
FROM products;
```

**Kết quả:**

| so_sp | co_gia | co_ncc | so_danh_muc | so_ncc |
|---|---|---|---|---|
| 20 | 19 | 19 | 5 | 5 |

Cửa hàng có 20 sản phẩm thuộc 5 danh mục, đến từ 5 nhà cung cấp. Nếu bạn đếm số danh mục trên bảng `categories`, bạn sẽ nhận 9: bảng đó có cả các danh mục cha và danh mục "Sách" chưa có sản phẩm nào.

## Bài 2. Tỉ lệ thông tin đầy đủ

Tính tỉ lệ phần trăm sản phẩm đã có giá (`ti_le_co_gia`) và đã có nhà cung cấp (`ti_le_co_ncc`), làm tròn 1 chữ số thập phân. Phép chia phải cho kết quả đúng trên mọi hệ.

Gợi ý: tỉ lệ = số có giá trị / tổng số × 100; đưa phép tính về số thập phân trước khi chia (bài B26).

**Lời giải**

```sql
SELECT ROUND(100.0 * COUNT(price) / COUNT(*), 1) AS ti_le_co_gia,
       ROUND(100.0 * COUNT(supplier_id) / COUNT(*), 1) AS ti_le_co_ncc
FROM products;
```

**Kết quả:**

| ti_le_co_gia | ti_le_co_ncc |
|---|---|
| 95.0 | 95.0 |

Cả hai tỉ lệ đều là 95%. Cách viết `COUNT(price) / COUNT(*) * 100` vẫn đúng trong môi trường học, nhưng trên PostgreSQL, `19 / 20` bằng 0, nên tỉ lệ thành 0. Còn cách viết `COUNT(price) * 100 / 20` thì không nên dùng: số 20 viết cứng sẽ sai ngay khi cửa hàng có thêm sản phẩm.

## Bài 3. Phụ kiện giá rẻ còn hàng

Có bao nhiêu sản phẩm thuộc danh mục Phụ kiện điện tử (7), còn hàng, và có giá dưới 500? Đặt tên cột kết quả là `so_sp`.

Gợi ý: ba điều kiện trong `WHERE`, rồi đếm.

**Lời giải**

```sql
SELECT COUNT(*) AS so_sp
FROM products
WHERE category_id = 7 AND stock > 0 AND price < 500;
```

**Kết quả:**

| so_sp |
|---|
| 4 |

Có 4 sản phẩm. Viết `price <= 500` cũng ra cùng kết quả vì không phụ kiện nào có giá đúng 500, nhưng "dưới 500" vẫn là `<`.

## Bài 4. Mức độ phụ thuộc nhà cung cấp

Danh mục Phụ kiện điện tử (7) có bao nhiêu sản phẩm (`so_sp`), và các sản phẩm đó đến từ bao nhiêu nhà cung cấp khác nhau (`so_ncc`)? Từ hai con số, hãy nhận xét về rủi ro nguồn cung.

Gợi ý: lọc danh mục 7, rồi dùng `COUNT(*)` và `COUNT(DISTINCT supplier_id)`.

**Lời giải**

```sql
SELECT COUNT(*) AS so_sp, COUNT(DISTINCT supplier_id) AS so_ncc
FROM products
WHERE category_id = 7;
```

**Kết quả:**

| so_sp | so_ncc |
|---|---|
| 7 | 2 |

7 sản phẩm chỉ đến từ 2 nhà cung cấp. Nếu một trong hai nhà cung cấp gặp sự cố, phần lớn danh mục phụ kiện sẽ bị ảnh hưởng. Đó chính là kiểu nhận xét mà một con số đếm đơn giản có thể mang lại.
