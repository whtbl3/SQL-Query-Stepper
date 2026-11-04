# Thực hành: Truy vấn đầu tiên

Bạn vừa vào làm ở bộ phận dữ liệu của cửa hàng, và các phòng ban gửi tới bốn yêu cầu đầu tiên. Mỗi yêu cầu là một câu lệnh `SELECT ... FROM ... WHERE ...` hoàn chỉnh. Trước khi viết, hãy đọc kỹ từng yêu cầu và tự trả lời ba câu hỏi: cần những cột nào, đặt tên cột ra sao, và lọc dòng theo điều kiện gì. Nhớ rằng tiền trong database tính bằng nghìn đồng.

## Bài 1. Bảng giá hiển thị trên website

Website cần bảng giá tính bằng **đồng**, trong khi dữ liệu đang lưu bằng nghìn đồng. Hiển thị cho mọi sản phẩm 3 cột: `ten_san_pham` (tên sản phẩm), `gia_nghin_dong` (giá gốc trong bảng) và `gia_dong` (giá × 1000).

Gợi ý: chỉ cần bảng `products` và không cần lọc dòng; cột thứ ba là biểu thức `price * 1000`, và mỗi cột cần một `AS`.

**Lời giải**

```sql
SELECT product_name AS ten_san_pham,
       price AS gia_nghin_dong,
       price * 1000 AS gia_dong
FROM products;
```

**Kết quả:**

| ten_san_pham | gia_nghin_dong | gia_dong |
|---|---|---|
| Áo thun nam basic | 150 | 150000 |
| Áo sơ mi nữ | 320 | 320000 |
| Áo khoác gió | 450 | 450000 |
| Quần jean nam | 420 | 420000 |
| Quần short thể thao | 180 | 180000 |

*… và 15 dòng nữa*

Cẩn thận với cách viết số: `price * 1.000` không nhân với một nghìn, vì trong SQL dấu chấm là dấu thập phân, nên `1.000` chính là số 1. Sản phẩm "Áo len cổ lọ" có `gia_dong` là `NULL`, vì sản phẩm chưa có giá thì giá theo đồng cũng không biết.

## Bài 2. Giá trị hàng tồn của sản phẩm còn hàng

Bộ phận kho cần danh sách sản phẩm **còn hàng** (tồn kho lớn hơn 0), kèm giá trị hàng tồn. Hiển thị `product_name`, `stock`, `price` và `gia_tri_ton` (giá × tồn kho).

Gợi ý: lọc dòng theo `stock`; "còn hàng" là `stock > 0`, và biểu thức tính giá trị tồn đặt trong `SELECT`.

**Lời giải**

```sql
SELECT product_name, stock, price, price * stock AS gia_tri_ton
FROM products
WHERE stock > 0;
```

**Kết quả:**

| product_name | stock | price | gia_tri_ton |
|---|---|---|---|
| Áo thun nam basic | 120 | 150 | 18000 |
| Áo sơ mi nữ | 45 | 320 | 14400 |
| Áo khoác gió | 30 | 450 | 13500 |
| Quần jean nam | 60 | 420 | 25200 |
| Điện thoại Nova 5 | 25 | 5990 | 149750 |
| Điện thoại Nova 5 Pro | 10 | 8990 | 89900 |
| Tai nghe Bluetooth Q2 | 80 | 650 | 52000 |
| Hộp đựng tai nghe | 200 | 90 | 18000 |
| Sạc nhanh 20W | 150 | 250 | 37500 |
| Cáp sạc USB-C | 300 | 90 | 27000 |
| Nồi chiên không dầu | 15 | 1890 | 28350 |
| Bộ dao nhà bếp | 40 | 650 | 26000 |
| Máy xay sinh tố | 22 | 990 | 21780 |
| Tai nghe chụp tai Studio | 12 | 1290 | 15480 |
| Ốp lưng điện thoại | 500 | 120 | 60000 |
| Áo len cổ lọ | 50 | NULL | NULL |
| Bình giữ nhiệt 500ml | 75 | 220 | 16500 |
| Đồng hồ thông minh Fit | 18 | 2490 | 44820 |

Có 18 sản phẩm còn hàng. Nếu bạn viết `stock >= 0`, kết quả sẽ có cả 2 sản phẩm đã hết hàng.

## Bài 3. Thưởng Tết cho nhân viên lâu năm

Nhân viên vào làm **trước ngày 01/01/2020** được thưởng Tết bằng 1,5 tháng lương. Hiển thị `full_name`, `hire_date`, `salary` và `thuong_tet` (lương × 1.5).

Gợi ý: điều kiện lọc trên `hire_date`; "trước ngày 01/01/2020" là `<` và không bao gồm chính ngày đó.

**Lời giải**

```sql
SELECT full_name, hire_date, salary, salary * 1.5 AS thuong_tet
FROM employees
WHERE hire_date < DATE '2020-01-01';
```

**Kết quả:**

| full_name | hire_date | salary | thuong_tet |
|---|---|---|---|
| Nguyễn Minh Quân | 2015-03-01 | 60000 | 90000.0 |
| Trần Thu Hà | 2016-06-15 | 35000 | 52500.0 |
| Lê Hoàng Nam | 2016-09-01 | 38000 | 57000.0 |
| Phạm Ngọc Lan | 2018-02-12 | 32000 | 48000.0 |
| Võ Đức Thịnh | 2017-11-20 | 25000 | 37500.0 |
| Đặng Thị Mai | 2019-04-01 | 15000 | 22500.0 |
| Hoàng Anh Tuấn | 2018-08-01 | 22000 | 33000.0 |
| Đỗ Quang Huy | 2019-10-10 | 28000 | 42000.0 |

Có 8 người được thưởng. Hai lỗi hay gặp ở bài này: viết `salary * 1,5` (dấu phẩy biến thành dấu ngăn cách cột, kết quả thừa một cột), và viết `hire_date < 2020` (so sánh một ngày với một con số, hệ thống báo lỗi).

## Bài 4. Đơn hàng giá trị lớn

Các đơn hàng có tổng tiền từ 5 triệu đồng trở lên được tặng quà. Hiển thị `order_id`, `customer_id`, `status` và `tong_tien_dong` (tổng tiền tính bằng đồng). Chỉ lấy các đơn **không bị hủy**.

Gợi ý: 5 triệu đồng là 5000 nghìn đồng; có hai điều kiện (tổng tiền và trạng thái) ghép bằng `AND`.

**Lời giải**

```sql
SELECT order_id, customer_id, status, total_amount * 1000 AS tong_tien_dong
FROM orders
WHERE total_amount >= 5000 AND status <> 'cancelled';
```

**Kết quả:**

| order_id | customer_id | status | tong_tien_dong |
|---|---|---|---|
| 2 | 2 | delivered | 6110000 |
| 5 | 4 | delivered | 8050000 |
| 10 | 8 | delivered | 8990000 |
| 16 | 6 | delivered | 6240000 |
| 27 | 6 | delivered | 5990000 |
| 31 | 9 | delivered | 9110000 |
| 35 | 10 | shipping | 5990000 |

Có 7 đơn được tặng quà. Nếu quên điều kiện trạng thái, kết quả sẽ có thêm đơn 22, một đơn trị giá gần 9 triệu nhưng đã bị hủy. Còn nếu viết `total_amount >= 5000000`, bạn sẽ không nhận được dòng nào, vì cột `total_amount` lưu bằng nghìn đồng.

Bốn yêu cầu, bốn câu lệnh, và bạn đã dùng đến gần như mọi thứ của chương: chọn cột, biểu thức, alias, so sánh số, ngày và chuỗi, ghép điều kiện. Ba bài thực hành tiếp theo sẽ đi sâu hơn vào từng loại điều kiện lọc.
