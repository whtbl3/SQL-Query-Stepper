# Thực hành: Tìm sản phẩm

Đội website đang làm bộ lọc sản phẩm. Mỗi khi khách chọn một bộ lọc hay gõ một từ khóa, ứng dụng sẽ gửi một câu SQL tới database. Nhiệm vụ của bạn là viết những câu SQL đó.

Nhắc lại mã danh mục: 4 là Áo, 5 là Quần, 6 là Điện thoại, 7 là Phụ kiện điện tử, 8 là Nhà bếp. Giá tính bằng nghìn đồng.

## Bài 1. Sản phẩm hết hàng

Hiển thị `product_id`, `product_name`, `stock` của các sản phẩm đã hết hàng, để bộ phận mua hàng nhập thêm.

Gợi ý: "hết hàng" nghĩa là tồn kho bằng 0.

**Lời giải**

```sql
SELECT product_id, product_name, stock
FROM products
WHERE stock = 0;
```

**Kết quả:**

| product_id | product_name | stock |
|---|---|---|
| 5 | Quần short thể thao | 0 |
| 14 | Chảo chống dính 26cm | 0 |

Có 2 sản phẩm. Hết hàng là một giá trị **đã biết** (bằng 0), nên viết `stock IS NULL` sẽ không tìm được gì.

## Bài 2. Bộ lọc giá cho đồ nhà bếp

Khách chọn danh mục Nhà bếp (8) và khoảng giá từ 200 đến 1000 (nghìn đồng, tính cả hai mức). Hiển thị `product_name`, `price`.

Gợi ý: hai điều kiện, một cho danh mục và một cho khoảng giá với `BETWEEN`.

**Lời giải**

```sql
SELECT product_name, price
FROM products
WHERE category_id = 8 AND price BETWEEN 200 AND 1000;
```

**Kết quả:**

| product_name | price |
|---|---|
| Bộ dao nhà bếp | 650 |
| Chảo chống dính 26cm | 320 |
| Máy xay sinh tố | 990 |
| Bình giữ nhiệt 500ml | 220 |

Có 4 sản phẩm. Viết `BETWEEN 200000 AND 1000000` sẽ không ra dòng nào, vì giá lưu bằng nghìn đồng.

## Bài 3. Ô tìm kiếm "sạc"

Khách gõ "sạc" vào ô tìm kiếm. Tìm mọi sản phẩm có chữ "sạc" ở bất kỳ vị trí nào trong tên, không phân biệt hoa thường. Hiển thị `product_id`, `product_name`, `price`.

Gợi ý: một sản phẩm có chữ "Sạc" viết hoa ở ngay đầu tên.

**Lời giải**

```sql
SELECT product_id, product_name, price
FROM products
WHERE LOWER(product_name) LIKE '%sạc%';
```

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 10 | Sạc nhanh 20W | 250 |
| 11 | Cáp sạc USB-C | 90 |

Kết quả gồm "Sạc nhanh 20W" và "Cáp sạc USB-C". Nếu bỏ `LOWER`, bạn sẽ mất "Sạc nhanh 20W". Còn nếu gõ mẫu không dấu `'%sac%'`, kết quả sẽ rỗng, vì tên sản phẩm có dấu tiếng Việt; tìm kiếm không dấu cần những kỹ thuật riêng, nằm ngoài phạm vi khóa học này.

## Bài 4. Phụ kiện giá mềm từ hai nhà cung cấp

Tìm sản phẩm của nhà cung cấp 2 hoặc 4, giá dưới 1000 và còn hàng. Hiển thị `product_name`, `supplier_id`, `price`, `stock`.

Gợi ý: dùng `supplier_id IN (2, 4)` thay cho chuỗi `OR`; cách này còn giúp bạn tránh được lỗi thiếu ngoặc.

**Lời giải**

```sql
SELECT product_name, supplier_id, price, stock
FROM products
WHERE supplier_id IN (2, 4) AND price < 1000 AND stock > 0;
```

**Kết quả:**

| product_name | supplier_id | price | stock |
|---|---|---|---|
| Tai nghe Bluetooth Q2 | 4 | 650 | 80 |
| Hộp đựng tai nghe | 4 | 90 | 200 |
| Sạc nhanh 20W | 2 | 250 | 150 |
| Cáp sạc USB-C | 4 | 90 | 300 |
| Ốp lưng điện thoại | 4 | 120 | 500 |

Có 5 sản phẩm. Nếu viết `supplier_id = 2 OR supplier_id = 4 AND price < 1000 AND stock > 0` mà không có ngoặc, bạn sẽ nhận 8 dòng, trong đó có cả hai chiếc điện thoại giá 5990, 8990 và chiếc đồng hồ giá 2490, vì điều kiện giá và tồn kho chỉ còn áp dụng cho nhà cung cấp 4.
