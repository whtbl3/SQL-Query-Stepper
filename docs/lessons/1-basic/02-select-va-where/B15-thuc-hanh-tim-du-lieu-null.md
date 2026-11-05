# Thực hành: Tìm dữ liệu NULL

Trước khi chạy chiến dịch chăm sóc khách hàng, đội dữ liệu cần "khám sức khỏe" cho dữ liệu: những bản ghi nào đang thiếu thông tin quan trọng? Trong database, thông tin bị thiếu được thể hiện bằng `NULL`. Bốn bài dưới đây giúp bạn luyện cách tìm chúng, và cách kết hợp điều kiện `NULL` với `AND`, `OR` mà không bỏ sót dòng nào.

## Bài 1. Khách hàng thiếu thông tin liên lạc

Tìm khách hàng **thiếu email hoặc thiếu số điện thoại** (thiếu một trong hai, hoặc thiếu cả hai). Hiển thị `customer_id`, `full_name`, `email`, `phone`.

Gợi ý: mỗi loại thông tin bị thiếu là một điều kiện `IS NULL`; "thiếu một trong hai hoặc cả hai" là `OR`.

**Lời giải**

```sql
SELECT customer_id, full_name, email, phone
FROM customers
WHERE email IS NULL OR phone IS NULL;
```

Có 4 khách. Nếu dùng `AND`, bạn chỉ nhận được 1 khách, là người thiếu **cả hai** thông tin.

## Bài 2. Khách hàng có đủ thông tin liên lạc

Ngược lại với Bài 1, hãy tìm khách hàng có **đủ cả** email và số điện thoại. Hiển thị `customer_id`, `full_name`.

Gợi ý: "có giá trị" là `IS NOT NULL`; "đủ cả hai" là `AND`.

**Lời giải**

```sql
SELECT customer_id, full_name
FROM customers
WHERE email IS NOT NULL AND phone IS NOT NULL;
```

Có 6 khách, đúng bằng 10 trừ đi 4 khách ở Bài 1. Viết `NOT (email IS NULL OR phone IS NULL)` cũng cho cùng kết quả. Nhưng nếu dùng `OR` giữa hai điều kiện `IS NOT NULL`, bạn sẽ nhận 9 dòng: đó là những khách có **ít nhất một** thông tin.

## Bài 3. Đơn hàng cần theo dõi giao hàng

Đơn hàng chưa có ngày giao (`delivered_date` là `NULL`) có thể là đơn đang giao, đơn đang chờ, hoặc đơn đã hủy. Bộ phận vận chuyển chỉ cần theo dõi những đơn **chưa giao và không bị hủy**. Hiển thị `order_id`, `order_date`, `status`.

Gợi ý: hai điều kiện, chưa có ngày giao **và** trạng thái khác `cancelled`. Cột `status` không có `NULL`, nên dùng `<>` ở đây là an toàn.

**Lời giải**

```sql
SELECT order_id, order_date, status
FROM orders
WHERE delivered_date IS NULL AND status <> 'cancelled';
```

Có 2 đơn. Nếu chỉ viết `delivered_date IS NULL`, bạn sẽ nhận 4 đơn, gồm cả 2 đơn đã hủy. Bài này cho thấy một điều thú vị: cùng là `NULL`, nhưng ý nghĩa nghiệp vụ có thể khác nhau (chưa giao vì đang giao, vì đang chờ, hay vì đã hủy), nên bạn thường phải nhìn thêm cột khác để hiểu đúng.

## Bài 4. Sản phẩm thiếu thông tin

Tìm sản phẩm **chưa có giá hoặc chưa rõ nhà cung cấp**, để bộ phận mua hàng bổ sung. Hiển thị `product_id`, `product_name`, `supplier_id`, `price`.

Gợi ý: hai cột có thể bị thiếu là `price` và `supplier_id`; thiếu một trong hai là đủ để cần bổ sung.

**Lời giải**

```sql
SELECT product_id, product_name, supplier_id, price
FROM products
WHERE price IS NULL OR supplier_id IS NULL;
```

Có 2 sản phẩm: "Wool Sweater" chưa có giá, và "Chef Knife Set" chưa rõ nhà cung cấp. Viết `price = 0 OR supplier_id = 0` sẽ không tìm thấy gì, vì giá trị bị thiếu được lưu là `NULL`, không phải 0.

Đến đây bạn đã hoàn thành chương SELECT & WHERE. Chương tiếp theo sẽ giúp bạn sắp xếp kết quả và chỉ lấy một phần của nó.
