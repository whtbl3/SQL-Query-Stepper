# Sắp xếp nhiều cột, theo biểu thức; vị trí của NULL

*4 phút đọc*

Phòng nhân sự cần danh sách nhân viên "theo phòng ban, trong mỗi phòng thì người lương cao đứng trước". Một tiêu chí sắp xếp là không đủ: bạn cần hai. Và còn một chuyện tưởng nhỏ mà không nhỏ: nếu bạn sắp sản phẩm theo giá giảm dần trên một hệ quản trị khác, sản phẩm **chưa có giá** có thể nhảy lên đầu bảng "sản phẩm đắt nhất".

Bài này giúp bạn kiểm soát cả hai điều đó: sắp xếp theo nhiều tiêu chí, và quyết định `NULL` đứng ở đâu.

## Sắp xếp theo nhiều cột

Bạn có thể liệt kê nhiều cột sau `ORDER BY`, cách nhau bằng dấu phẩy:

```sql
ORDER BY cột_1 [ASC|DESC], cột_2 [ASC|DESC], ...
```

Hệ thống sắp theo `cột_1` trước. Chỉ những dòng **bằng nhau ở `cột_1`** mới được sắp tiếp theo `cột_2`, và cứ thế. Giống như cách xếp sách trong thư viện: xếp theo kệ trước, trong mỗi kệ mới xếp theo tên.

```sql
SELECT full_name, department_id, salary
FROM employees
ORDER BY department_id, salary DESC;
```

**Kết quả:**

| full_name | department_id | salary |
|---|---|---|
| Nguyễn Minh Quân | 1 | 60000 |
| Trần Thu Hà | 2 | 35000 |
| Hoàng Anh Tuấn | 2 | 22000 |
| Đặng Thị Mai | 2 | 15000 |
| Bùi Văn Long | 2 | 15000 |
| Ngô Thị Hương | 2 | 13000 |
| Lê Hoàng Nam | 3 | 38000 |
| Đỗ Quang Huy | 3 | 28000 |
| Lý Thanh Tâm | 3 | 28000 |
| Trịnh Bảo Ngọc | 3 | 20000 |
| Phạm Ngọc Lan | 4 | 32000 |
| Phan Gia Bảo | 4 | 18000 |
| Mai Thùy Linh | 4 | 17000 |
| Võ Đức Thịnh | 5 | 25000 |
| Huỳnh Văn Phúc | 5 | 11000 |
| Châu Ngọc Ánh | 5 | 11000 |
| Tạ Minh Khoa | NULL | 6000 |

Phòng ban tăng dần (1, 2, 3…), và trong mỗi phòng, lương giảm dần.

> **Lưu ý.** Mỗi cột có chiều sắp xếp riêng. `DESC` chỉ áp dụng cho **cột đứng ngay trước nó**. Trong ví dụ trên, `department_id` vẫn sắp tăng dần theo mặc định.

## Sắp xếp theo biểu thức

`ORDER BY` nhận cả biểu thức, và biểu thức đó không cần xuất hiện trong `SELECT`:

```sql
SELECT product_name, price, stock
FROM products
ORDER BY price * stock DESC;
```

**Kết quả:**

| product_name | price | stock |
|---|---|---|
| Điện thoại Nova 5 | 5990 | 25 |
| Điện thoại Nova 5 Pro | 8990 | 10 |
| Ốp lưng điện thoại | 120 | 500 |
| Tai nghe Bluetooth Q2 | 650 | 80 |

*… và 16 dòng nữa*

## NULL đứng ở đâu?

Khi sắp xếp, `NULL` phải được đặt ở đâu đó, hoặc đầu hoặc cuối. Đáng tiếc là các hệ quản trị không thống nhất với nhau:

| Hệ quản trị | Khi `ASC` | Khi `DESC` |
|---|---|---|
| Môi trường học | `NULL` ở cuối | `NULL` ở cuối |
| PostgreSQL, Oracle | `NULL` ở cuối | `NULL` ở **đầu** |
| MySQL, SQL Server, SQLite | `NULL` ở **đầu** | `NULL` ở cuối |

Vì vậy, khi vị trí của `NULL` quan trọng, đừng dựa vào mặc định. Hãy **nói rõ** bằng `NULLS FIRST` (đặt `NULL` lên đầu) hoặc `NULLS LAST` (đặt xuống cuối):

```sql
SELECT product_name, price
FROM products
ORDER BY price NULLS FIRST;
```

**Kết quả:**

| product_name | price |
|---|---|
| Áo len cổ lọ | NULL |
| Hộp đựng tai nghe | 90 |
| Cáp sạc USB-C | 90 |

*… và 17 dòng nữa*

```sql
SELECT product_name, price
FROM products
ORDER BY price DESC NULLS LAST;
```

**Kết quả:**

| product_name | price |
|---|---|
| Điện thoại Nova 5 Pro | 8990 |
| Điện thoại Nova 5 | 5990 |
| Đồng hồ thông minh Fit | 2490 |

*… và 17 dòng nữa*

Câu thứ hai cho cùng một kết quả trên mọi hệ hỗ trợ cú pháp này: sản phẩm chưa có giá luôn nằm ở cuối.

## Sắp xếp cho tới khi thứ tự là duy nhất

Nếu hai dòng bằng nhau ở **mọi** cột sắp xếp, thứ tự giữa chúng vẫn không được đảm bảo. Khi cần một thứ tự cố định, chẳng hạn để in báo cáo hay để phân trang (bài B19), hãy thêm một cột phân biệt ở cuối, ví dụ tên hoặc mã: `ORDER BY department_id, salary DESC, full_name`.

## Câu lệnh được xử lý như thế nào?

```sql
SELECT full_name, department_id, salary
FROM employees
ORDER BY department_id NULLS FIRST, salary DESC, full_name;
```

**Bước 1 – FROM employees.** Hệ thống lấy 17 nhân viên.

**Bước 2 – SELECT full_name, department_id, salary.** Không có biểu thức nào cần tính; hệ thống giữ 3 cột.

**Bước 3 – ORDER BY.** Ba khóa sắp xếp được áp dụng lần lượt. Khóa thứ nhất `department_id NULLS FIRST` đưa thực tập sinh chưa có phòng lên đầu, rồi đến phòng 1, 2, 3… Khóa thứ hai `salary DESC` xếp người lương cao lên trước trong cùng một phòng. Khóa thứ ba `full_name` xếp hai người cùng phòng, cùng lương (như hai nhân viên kinh doanh lương 15000) theo tên.

**Kết quả:**

| full_name | department_id | salary |
|---|---|---|
| Tạ Minh Khoa | NULL | 6000 |
| Nguyễn Minh Quân | 1 | 60000 |
| Trần Thu Hà | 2 | 35000 |
| Hoàng Anh Tuấn | 2 | 22000 |
| Bùi Văn Long | 2 | 15000 |
| Đặng Thị Mai | 2 | 15000 |
| Ngô Thị Hương | 2 | 13000 |
| Lê Hoàng Nam | 3 | 38000 |
| Lý Thanh Tâm | 3 | 28000 |
| Đỗ Quang Huy | 3 | 28000 |
| Trịnh Bảo Ngọc | 3 | 20000 |
| Phạm Ngọc Lan | 4 | 32000 |
| Phan Gia Bảo | 4 | 18000 |
| Mai Thùy Linh | 4 | 17000 |
| Võ Đức Thịnh | 5 | 25000 |
| Châu Ngọc Ánh | 5 | 11000 |
| Huỳnh Văn Phúc | 5 | 11000 |

## Hai lỗi hay gặp

**Tưởng DESC áp dụng cho mọi cột.** `ORDER BY department_id, salary DESC` khác hẳn `ORDER BY department_id DESC, salary DESC`: ở câu đầu, chỉ có `salary` được sắp giảm dần.

**Dựa vào vị trí NULL mặc định.** Câu `ORDER BY price DESC` trong môi trường học đặt sản phẩm chưa có giá xuống cuối. Nhưng cùng câu đó trên PostgreSQL lại đặt nó **lên đầu**, và "sản phẩm đắt nhất" bỗng trở thành sản phẩm chưa có giá. Hãy ghi rõ `NULLS LAST`, hoặc loại `NULL` bằng `WHERE price IS NOT NULL`.

> **Trên các hệ khác.** MySQL **không** hỗ trợ `NULLS FIRST` và `NULLS LAST`. Một cách thay thế là sắp theo một biểu thức đúng/sai trước, ví dụ `ORDER BY price IS NULL, price DESC`: với các dòng có giá, `price IS NULL` là `false` và đứng trước các dòng `true`. Cách này chạy được trên MySQL, PostgreSQL và môi trường học. Bạn cũng có thể gặp cách viết `ORDER BY 2` (sắp theo cột thứ hai của `SELECT`), nhưng không nên dùng: chỉ cần thêm hay đổi thứ tự một cột là kết quả sắp xếp thay đổi theo.

## Kết luận

Bạn đã có thể kiểm soát thứ tự kết quả một cách chính xác:

- nhiều khóa sắp xếp được áp dụng lần lượt; khóa sau chỉ có tác dụng với các dòng bằng nhau ở khóa trước;
- mỗi cột có chiều sắp xếp riêng, `DESC` chỉ áp dụng cho cột đứng ngay trước nó;
- `ORDER BY` nhận cả biểu thức;
- vị trí mặc định của `NULL` khác nhau giữa các hệ; dùng `NULLS FIRST` / `NULLS LAST` để nói rõ;
- muốn thứ tự cố định, thêm một cột phân biệt vào cuối danh sách sắp xếp.

## Quiz

### Câu 1

Trong `ORDER BY department_id, salary DESC`, cột nào được sắp **giảm dần**?

- A. Cả hai cột
- B. Chỉ `department_id`
- C. Chỉ `salary`
- D. Không cột nào, vì `DESC` phải đứng đầu

**Đáp án: C.** `DESC` chỉ áp dụng cho cột đứng ngay trước nó; `department_id` dùng mặc định `ASC`.

### Câu 2

Phòng 2 có 5 nhân viên với lương 35000, 22000, 15000, 15000 và 13000. Trong kết quả dưới đây, nhân viên phòng 2 nào đứng **đầu tiên** trong nhóm phòng 2?

```sql
SELECT full_name, department_id, salary
FROM employees
ORDER BY department_id, salary DESC;
```

- A. Người lương 13000
- B. Người lương 35000 (Trần Thu Hà)
- C. Người có tên đứng đầu bảng chữ cái
- D. Không xác định được

**Đáp án: B.** Trong cùng `department_id = 2`, khóa thứ hai `salary DESC` đưa người lương cao nhất lên trước.

**Kết quả:**

| full_name | department_id | salary |
|---|---|---|
| Nguyễn Minh Quân | 1 | 60000 |
| Trần Thu Hà | 2 | 35000 |
| Hoàng Anh Tuấn | 2 | 22000 |
| Đặng Thị Mai | 2 | 15000 |
| Bùi Văn Long | 2 | 15000 |
| Ngô Thị Hương | 2 | 13000 |
| Lê Hoàng Nam | 3 | 38000 |

*… và 10 dòng nữa*

### Câu 3

Dòng đầu tiên của kết quả là sản phẩm nào?

```sql
SELECT product_name, price
FROM products
ORDER BY price NULLS FIRST;
```

- A. Sản phẩm rẻ nhất (giá 90)
- B. Sản phẩm đắt nhất
- C. "Áo len cổ lọ", sản phẩm chưa có giá
- D. Báo lỗi vì không thể sắp `NULL`

**Đáp án: C.** `NULLS FIRST` đưa các dòng có `price` là `NULL` lên đầu, trước cả sản phẩm rẻ nhất.

**Kết quả:**

| product_name | price |
|---|---|
| Áo len cổ lọ | NULL |
| Hộp đựng tai nghe | 90 |
| Cáp sạc USB-C | 90 |

*… và 17 dòng nữa*

### Câu 4

Bạn muốn danh sách "giá giảm dần, sản phẩm chưa có giá ở cuối" cho kết quả **giống nhau trên PostgreSQL và môi trường học**. Viết thế nào?

- A. `ORDER BY price DESC`
- B. `ORDER BY price DESC NULLS LAST`
- C. `ORDER BY price NULLS LAST DESC`
- D. `ORDER BY NULLS LAST price DESC`

**Đáp án: B.** A cho kết quả khác nhau giữa hai hệ; C và D sai cú pháp, vì `NULLS LAST` phải đứng sau chiều sắp xếp.

### Câu 5

Hai nhân viên cùng phòng, cùng lương. Với `ORDER BY department_id, salary DESC`, ai đứng trước?

- A. Người có mã nhân viên nhỏ hơn
- B. Người có tên đứng trước theo bảng chữ cái
- C. Không được đảm bảo; cần thêm một khóa sắp xếp nữa
- D. Người vào làm sớm hơn

**Đáp án: C.** Hai dòng bằng nhau ở mọi khóa sắp xếp có thể đứng theo thứ tự bất kỳ.

## Thực hành

### Bài 1. Danh sách nhân sự theo phòng

Hiển thị `full_name`, `department_id`, `salary` của mọi nhân viên. Sắp theo phòng ban tăng dần, **người chưa có phòng ban đứng đầu**; trong mỗi phòng, lương cao trước; cùng lương thì theo họ tên.

Gợi ý: có ba khóa sắp xếp; khóa đầu tiên cần `NULLS FIRST`, khóa thứ hai giảm dần.

**Lời giải**

```sql
SELECT full_name, department_id, salary
FROM employees
ORDER BY department_id NULLS FIRST, salary DESC, full_name;
```

**Kết quả:**

| full_name | department_id | salary |
|---|---|---|
| Tạ Minh Khoa | NULL | 6000 |
| Nguyễn Minh Quân | 1 | 60000 |
| Trần Thu Hà | 2 | 35000 |
| Hoàng Anh Tuấn | 2 | 22000 |
| Bùi Văn Long | 2 | 15000 |
| Đặng Thị Mai | 2 | 15000 |
| Ngô Thị Hương | 2 | 13000 |
| Lê Hoàng Nam | 3 | 38000 |
| Lý Thanh Tâm | 3 | 28000 |
| Đỗ Quang Huy | 3 | 28000 |
| Trịnh Bảo Ngọc | 3 | 20000 |
| Phạm Ngọc Lan | 4 | 32000 |
| Phan Gia Bảo | 4 | 18000 |
| Mai Thùy Linh | 4 | 17000 |
| Võ Đức Thịnh | 5 | 25000 |
| Châu Ngọc Ánh | 5 | 11000 |
| Huỳnh Văn Phúc | 5 | 11000 |

Nếu thiếu `NULLS FIRST`, thực tập sinh sẽ xuống cuối danh sách, vì môi trường học mặc định đặt `NULL` ở cuối.

### Bài 2. Sản phẩm theo giá trị hàng tồn

Hiển thị `product_name`, `price`, `stock` và `gia_tri_ton` (giá × tồn kho). Sắp theo giá trị tồn giảm dần, sản phẩm **chưa có giá** ở cuối; nếu bằng nhau thì theo tên sản phẩm.

Gợi ý: sắp theo alias `gia_tri_ton` được, vì `ORDER BY` chạy sau `SELECT`; ghi rõ vị trí của `NULL`.

**Lời giải**

```sql
SELECT product_name, price, stock, price * stock AS gia_tri_ton
FROM products
ORDER BY gia_tri_ton DESC NULLS LAST, product_name;
```

**Kết quả:**

| product_name | price | stock | gia_tri_ton |
|---|---|---|---|
| Điện thoại Nova 5 | 5990 | 25 | 149750 |
| Điện thoại Nova 5 Pro | 8990 | 10 | 89900 |
| Ốp lưng điện thoại | 120 | 500 | 60000 |
| Tai nghe Bluetooth Q2 | 650 | 80 | 52000 |
| Đồng hồ thông minh Fit | 2490 | 18 | 44820 |
| Sạc nhanh 20W | 250 | 150 | 37500 |
| Nồi chiên không dầu | 1890 | 15 | 28350 |
| Cáp sạc USB-C | 90 | 300 | 27000 |
| Bộ dao nhà bếp | 650 | 40 | 26000 |
| Quần jean nam | 420 | 60 | 25200 |
| Máy xay sinh tố | 990 | 22 | 21780 |
| Hộp đựng tai nghe | 90 | 200 | 18000 |
| Áo thun nam basic | 150 | 120 | 18000 |
| Bình giữ nhiệt 500ml | 220 | 75 | 16500 |
| Tai nghe chụp tai Studio | 1290 | 12 | 15480 |
| Áo sơ mi nữ | 320 | 45 | 14400 |
| Áo khoác gió | 450 | 30 | 13500 |
| Chảo chống dính 26cm | 320 | 0 | 0 |
| Quần short thể thao | 180 | 0 | 0 |
| Áo len cổ lọ | NULL | 50 | NULL |

Có hai cặp sản phẩm bằng nhau về giá trị tồn (cùng 18000, và cùng 0 do hết hàng); khóa phụ `product_name` giúp thứ tự của chúng luôn cố định. "Áo len cổ lọ" nằm ở dòng cuối cùng.
