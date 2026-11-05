# Thực hành: Tìm sản phẩm

Đội website đang làm bộ lọc sản phẩm. Mỗi khi khách chọn một bộ lọc hay gõ một từ khóa, ứng dụng sẽ gửi một câu SQL tới database. Nhiệm vụ của bạn là viết những câu SQL đó.

Nhắc lại mã danh mục: 1 là Clothing, 2 là Electronics, 3 là Home, 4 là Tops, 5 là Phones, 6 là Accessories. Giá tính bằng đô la.

## Bài 1. Sản phẩm hết hàng

Hiển thị `product_id`, `product_name`, `stock` của các sản phẩm đã hết hàng, để bộ phận mua hàng nhập thêm.

Gợi ý: "hết hàng" nghĩa là tồn kho bằng 0.

**Lời giải**

```sql
SELECT product_id, product_name, stock
FROM products
WHERE stock = 0;
```

Có 2 sản phẩm. Hết hàng là một giá trị **đã biết** (bằng 0), nên viết `stock IS NULL` sẽ không tìm được gì.

## Bài 2. Bộ lọc giá cho đồ gia dụng

Khách chọn danh mục Home (3) và khoảng giá từ 40 đến 100 đô la (tính cả hai mức). Hiển thị `product_name`, `price`.

Gợi ý: hai điều kiện, một cho danh mục và một cho khoảng giá với `BETWEEN`.

**Lời giải**

```sql
SELECT product_name, price
FROM products
WHERE category_id = 3 AND price BETWEEN 40 AND 100;
```

Có 2 sản phẩm. Viết `BETWEEN 4000 AND 10000` (tính theo cent) sẽ không ra dòng nào, vì giá lưu bằng đô la.

## Bài 3. Ô tìm kiếm "shirt"

Khách gõ "shirt" vào ô tìm kiếm. Tìm mọi sản phẩm có chữ "shirt" ở bất kỳ vị trí nào trong tên, không phân biệt hoa thường. Hiển thị `product_id`, `product_name`, `price`.

Gợi ý: trong tên sản phẩm, chữ "Shirt" viết hoa chữ đầu.

**Lời giải**

```sql
SELECT product_id, product_name, price
FROM products
WHERE LOWER(product_name) LIKE '%shirt%';
```

Kết quả gồm "Basic T-Shirt" và "Linen Shirt". Nếu bỏ `LOWER`, bạn sẽ không tìm thấy gì, vì cả hai tên đều viết "Shirt" với chữ S hoa. Còn nếu gõ mẫu `'%shirts%'` (số nhiều), kết quả cũng rỗng: `LIKE` so từng ký tự, không hiểu nghĩa của từ.

## Bài 4. Phụ kiện giá mềm từ hai nhà cung cấp

Tìm sản phẩm của nhà cung cấp 2 hoặc 4, giá dưới 100 và còn hàng. Hiển thị `product_name`, `supplier_id`, `price`, `stock`.

Gợi ý: dùng `supplier_id IN (2, 4)` thay cho chuỗi `OR`; cách này còn giúp bạn tránh được lỗi thiếu ngoặc.

**Lời giải**

```sql
SELECT product_name, supplier_id, price, stock
FROM products
WHERE supplier_id IN (2, 4) AND price < 100 AND stock > 0;
```

Có 3 sản phẩm. Nếu viết `supplier_id = 2 OR supplier_id = 4 AND price < 100 AND stock > 0` mà không có ngoặc, bạn sẽ nhận 5 dòng, trong đó có cả hai chiếc điện thoại giá 599 và 899, vì điều kiện giá và tồn kho chỉ còn áp dụng cho nhà cung cấp 4.
