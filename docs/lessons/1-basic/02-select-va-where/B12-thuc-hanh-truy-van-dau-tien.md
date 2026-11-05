# Thực hành: Truy vấn đầu tiên

Bạn vừa vào làm ở bộ phận dữ liệu của cửa hàng, và các phòng ban gửi tới bốn yêu cầu đầu tiên. Mỗi yêu cầu là một câu lệnh `SELECT ... FROM ... WHERE ...` hoàn chỉnh. Trước khi viết, hãy đọc kỹ từng yêu cầu và tự trả lời ba câu hỏi: cần những cột nào, đặt tên cột ra sao, và lọc dòng theo điều kiện gì. Nhớ rằng tiền trong database tính bằng đô la.

## Bài 1. Bảng giá hiển thị trên website

Hệ thống thanh toán cần giá tính bằng **cent**, trong khi dữ liệu đang lưu bằng đô la. Hiển thị cho mọi sản phẩm 3 cột: `product_name` (tên sản phẩm), `price_usd` (giá gốc trong bảng) và `price_cents` (giá × 100).

Gợi ý: chỉ cần bảng `products` và không cần lọc dòng; cột thứ ba là biểu thức `price * 100`, và mỗi cột cần một `AS`.

**Lời giải**

```sql
SELECT product_name AS product_name,
       price AS price_usd,
       price * 100 AS price_cents
FROM products;
```

Cẩn thận với cách viết số: trong SQL dấu chấm là dấu thập phân, nên `price * 1.00` chỉ là nhân với 1. Sản phẩm "Wool Sweater" có `price_cents` là `NULL`, vì sản phẩm chưa có giá thì giá theo cent cũng không biết.

## Bài 2. Giá trị hàng tồn của sản phẩm còn hàng

Bộ phận kho cần danh sách sản phẩm **còn hàng** (tồn kho lớn hơn 0), kèm giá trị hàng tồn. Hiển thị `product_name`, `stock`, `price` và `stock_value` (giá × tồn kho).

Gợi ý: lọc dòng theo `stock`; "còn hàng" là `stock > 0`, và biểu thức tính giá trị tồn đặt trong `SELECT`.

**Lời giải**

```sql
SELECT product_name, stock, price, price * stock AS stock_value
FROM products
WHERE stock > 0;
```

Có 10 sản phẩm còn hàng. Nếu bạn viết `stock >= 0`, kết quả sẽ có cả 2 sản phẩm đã hết hàng.

## Bài 3. Thưởng cuối năm cho nhân viên lâu năm

Nhân viên vào làm **trước ngày 01/01/2020** được thưởng cuối năm bằng 1,5 tháng lương. Hiển thị `full_name`, `hire_date`, `salary` và `year_end_bonus` (lương × 1.5).

Gợi ý: điều kiện lọc trên `hire_date`; "trước ngày 01/01/2020" là `<` và không bao gồm chính ngày đó.

**Lời giải**

```sql
SELECT full_name, hire_date, salary, salary * 1.5 AS year_end_bonus
FROM employees
WHERE hire_date < DATE '2020-01-01';
```

Có 8 người được thưởng. Hai lỗi hay gặp ở bài này: viết `salary * 1,5` (dấu phẩy biến thành dấu ngăn cách cột, kết quả thừa một cột), và viết `hire_date < 2020` (so sánh một ngày với một con số, hệ thống báo lỗi).

## Bài 4. Đơn hàng giá trị lớn

Các đơn hàng có tổng tiền từ 500 đô la trở lên được tặng quà. Hiển thị `order_id`, `customer_id`, `status` và `total_cents` (tổng tiền tính bằng cent). Chỉ lấy các đơn **không bị hủy**.

Gợi ý: so sánh `total_amount` (đô la) với 500; có hai điều kiện (tổng tiền và trạng thái) ghép bằng `AND`.

**Lời giải**

```sql
SELECT order_id, customer_id, status, total_amount * 100 AS total_cents
FROM orders
WHERE total_amount >= 500 AND status <> 'cancelled';
```

Có 4 đơn được tặng quà. Nếu quên điều kiện trạng thái, kết quả sẽ có thêm đơn 12, một đơn trị giá 899 đô la nhưng đã bị hủy. Còn nếu viết `total_amount >= 50000` (tính theo cent), bạn sẽ không nhận được dòng nào, vì cột `total_amount` lưu bằng đô la.

Bốn yêu cầu, bốn câu lệnh, và bạn đã dùng đến gần như mọi thứ của chương: chọn cột, biểu thức, alias, so sánh số, ngày và chuỗi, ghép điều kiện. Ba bài thực hành tiếp theo sẽ đi sâu hơn vào từng loại điều kiện lọc.
