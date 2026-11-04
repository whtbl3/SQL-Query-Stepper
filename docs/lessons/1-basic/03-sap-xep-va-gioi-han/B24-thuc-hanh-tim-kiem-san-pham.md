# Thực hành: Tìm kiếm sản phẩm

Mỗi thao tác của khách trên website, gõ từ khóa, chọn khoảng giá, bấm "Trang sau", đều được ứng dụng chuyển thành một câu SQL. Bốn bài dưới đây mô phỏng chức năng tìm kiếm sản phẩm, kết hợp kiến thức của chương 2 (`LIKE`, `BETWEEN`) với chương 3 (`ORDER BY`, `LIMIT`, `OFFSET`).

## Bài 1. Tìm "áo", rẻ nhất trước

Khách gõ "áo". Tìm các sản phẩm có "áo" trong tên, không phân biệt hoa thường. Hiển thị `product_id`, `product_name`, `price`, sắp giá tăng dần, sản phẩm chưa có giá ở cuối.

Gợi ý: `LOWER(product_name) LIKE '%áo%'`; khi sắp theo giá, ghi rõ vị trí của `NULL`.

**Lời giải**

```sql
SELECT product_id, product_name, price
FROM products
WHERE LOWER(product_name) LIKE '%áo%'
ORDER BY price NULLS LAST;
```

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 1 | Áo thun nam basic | 150 |
| 2 | Áo sơ mi nữ | 320 |
| 3 | Áo khoác gió | 450 |
| 18 | Áo len cổ lọ | NULL |

Có 4 sản phẩm, "Áo len cổ lọ" chưa có giá nằm cuối. Nếu bỏ `LOWER`, bạn không tìm được sản phẩm nào, vì tên nào cũng bắt đầu bằng chữ "Á" hoa. Còn nếu gõ mẫu không dấu `'%ao%'`, kết quả cũng rỗng.

## Bài 2. Danh mục phụ kiện, trang 2

Khách xem danh mục Phụ kiện điện tử (7), sắp giá tăng dần, mỗi trang 3 sản phẩm. Hiển thị **trang 2**: `product_id`, `product_name`, `price`. Việc phân trang phải ổn định.

Gợi ý: trang 2 với 3 sản phẩm mỗi trang là `OFFSET 3`; có hai phụ kiện cùng giá 90, nên cần khóa phụ.

**Lời giải**

```sql
SELECT product_id, product_name, price
FROM products
WHERE category_id = 7
ORDER BY price, product_id
LIMIT 3 OFFSET 3;
```

**Kết quả:**

| product_id | product_name | price |
|---|---|---|
| 10 | Sạc nhanh 20W | 250 |
| 8 | Tai nghe Bluetooth Q2 | 650 |
| 16 | Tai nghe chụp tai Studio | 1290 |

Trang 2 gồm sản phẩm 10, 8 và 16. Thiếu `product_id` trong `ORDER BY`, hai sản phẩm giá 90 ở trang 1 có thể đổi chỗ cho nhau giữa các lần chạy.

## Bài 3. Tìm "điện thoại", đắt nhất trước

Khách gõ "điện thoại". Tìm các sản phẩm có cụm này trong tên (không phân biệt hoa thường), **còn hàng**, sắp giá giảm dần. Hiển thị `product_name`, `price`, `stock`.

Gợi ý: có ba phần, gồm từ khóa, tồn kho và sắp xếp. Kết quả có thể gồm cả phụ kiện có chữ "điện thoại" trong tên.

**Lời giải**

```sql
SELECT product_name, price, stock
FROM products
WHERE LOWER(product_name) LIKE '%điện thoại%' AND stock > 0
ORDER BY price DESC;
```

**Kết quả:**

| product_name | price | stock |
|---|---|---|
| Điện thoại Nova 5 Pro | 8990 | 10 |
| Điện thoại Nova 5 | 5990 | 25 |
| Ốp lưng điện thoại | 120 | 500 |

Ngoài hai chiếc điện thoại, kết quả còn có "Ốp lưng điện thoại". Đó là kết quả hợp lệ, vì khách tìm kiếm theo **từ khóa trong tên**. Nếu bạn lọc theo `category_id = 6`, bạn sẽ bỏ sót sản phẩm này.

## Bài 4. Bộ lọc khoảng giá, 5 sản phẩm đầu

Khách chọn khoảng giá 100–500 (tính cả hai mức), chỉ xem hàng còn trong kho, sắp giá tăng dần, và chỉ hiện 5 sản phẩm đầu. Hiển thị `product_name`, `price`, `stock`.

Gợi ý: `BETWEEN` cho khoảng giá, `stock > 0` cho tồn kho; thêm khóa phụ để thứ tự luôn ổn định.

**Lời giải**

```sql
SELECT product_name, price, stock
FROM products
WHERE price BETWEEN 100 AND 500 AND stock > 0
ORDER BY price, product_id
LIMIT 5;
```

**Kết quả:**

| product_name | price | stock |
|---|---|---|
| Ốp lưng điện thoại | 120 | 500 |
| Áo thun nam basic | 150 | 120 |
| Bình giữ nhiệt 500ml | 220 | 75 |
| Sạc nhanh 20W | 250 | 150 |
| Áo sơ mi nữ | 320 | 45 |

"Quần short thể thao" (180) nằm trong khoảng giá nhưng không xuất hiện vì đã hết hàng. Câu lệnh sắp theo `product_id` dù cột này không có trong `SELECT`; điều đó hoàn toàn hợp lệ khi câu lệnh không có `DISTINCT`.

Bạn đã hoàn thành chương Sắp xếp & giới hạn. Chương tiếp theo sẽ giới thiệu các hàm xử lý chuỗi, số và ngày tháng.
