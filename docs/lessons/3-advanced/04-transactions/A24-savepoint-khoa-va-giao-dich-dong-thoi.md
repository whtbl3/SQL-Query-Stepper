# SAVEPOINT, khóa và giao dịch đồng thời

*6 phút đọc*

Từ đầu khóa học đến giờ, bạn luôn là người duy nhất làm việc với database. Một cửa hàng trực tuyến thật thì khác: cùng một lúc, hàng trăm khách đang đặt hàng, nhân viên kho đang cập nhật tồn kho, và một báo cáo doanh thu đang chạy. Mỗi người là một **phiên làm việc** riêng, với transaction riêng của mình. Chuyện gì xảy ra khi hai khách cùng bấm "Mua" chiếc điện thoại cuối cùng, trong cùng một giây?

Bài này bàn về ba chủ đề: `SAVEPOINT` để hủy **một phần** của transaction, **khóa** (lock) để các phiên không giẫm lên nhau, và những vấn đề kinh điển của giao dịch đồng thời. Môi trường học chỉ có một phiên làm việc và chưa hỗ trợ `SAVEPOINT`, nên phần lớn bài là khái niệm; nhưng kỹ thuật quan trọng nhất của bài thì chạy được ở mọi nơi.

## SAVEPOINT: quay lại một điểm giữa chừng

Ở bài A23, một dòng hàng gõ sai mã sản phẩm đã buộc bạn hủy **cả** transaction, kể cả câu `INSERT` đơn hàng không có lỗi gì. `SAVEPOINT` cho phép đặt một "điểm lưu" bên trong transaction, rồi quay lại đúng điểm đó khi có sự cố, giữ nguyên những gì đã làm trước nó. Trên PostgreSQL, đơn hàng 40 có thể được ghi như sau:

```sql
BEGIN TRANSACTION;

INSERT INTO orders (order_id, customer_id, employee_id, order_date,
                    status, payment_method, total_amount)
VALUES (40, 1, NULL, DATE '2026-01-04', 'pending', 'cod', 640);

SAVEPOINT truoc_dong_hang;

-- Lỗi khóa ngoại: không có sản phẩm 99
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES (40, 4, 1, 420), (40, 99, 1, 220);

ROLLBACK TO SAVEPOINT truoc_dong_hang;

INSERT INTO order_items (order_id, product_id, quantity, unit_price)
VALUES (40, 4, 1, 420), (40, 19, 1, 220);

COMMIT;
```

`ROLLBACK TO SAVEPOINT` hủy mọi thay đổi **sau** điểm lưu, giữ lại những thay đổi trước nó, và transaction tiếp tục như chưa từng có lỗi. Đơn hàng 40 không cần ghi lại từ đầu. Điểm lưu đặc biệt hữu ích khi nhập một lô dữ liệu lớn: đặt điểm lưu trước mỗi dòng, và khi một dòng lỗi, chỉ dòng đó bị bỏ qua.

Môi trường học chưa hỗ trợ cú pháp này:

```sql
SAVEPOINT truoc_dong_hang;
```

**Lỗi**

```text
Parser Error: syntax error at or near "SAVEPOINT"
```

Ở đây, khi một câu lệnh lỗi, cách duy nhất vẫn là `ROLLBACK` cả transaction rồi làm lại, như bạn đã làm ở bài A23.

> **Trên các hệ khác.** PostgreSQL, MySQL, Oracle và SQLite dùng `SAVEPOINT tên`, `ROLLBACK TO SAVEPOINT tên`, và `RELEASE SAVEPOINT tên` để bỏ một điểm lưu không còn cần. SQL Server viết `SAVE TRANSACTION tên` và `ROLLBACK TRANSACTION tên`.

## Khi hai phiên cùng sửa một dòng

Giả sử điện thoại Nova 5 Pro (sản phẩm 7) chỉ còn đúng một chiếc:

```sql
UPDATE products SET stock = 1 WHERE product_id = 7;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

Ứng dụng của cửa hàng xử lý mỗi lần mua theo cách tự nhiên nhất: đọc tồn kho, nếu còn hàng thì tính tồn kho mới, rồi ghi lại. Khách An và khách Bình cùng bấm "Mua":

| Thời điểm | Phiên của An | Phiên của Bình |
|---|---|---|
| 1 | Đọc tồn kho: 1. Còn hàng! | |
| 2 | | Đọc tồn kho: 1. Còn hàng! |
| 3 | Ghi `stock = 0`, tạo đơn hàng | |
| 4 | | Ghi `stock = 0`, tạo đơn hàng |

Cả hai đều mua thành công, nhưng cửa hàng chỉ có một chiếc điện thoại để giao. Tồn kho cuối cùng là 0, trông hoàn toàn bình thường: cập nhật của An đã bị cập nhật của Bình **ghi đè** mà không ai hay biết. Hiện tượng này có tên là **mất cập nhật** (*lost update*). Gốc rễ của nó nằm ở cách làm "đọc vào ứng dụng, tính toán, rồi ghi một giá trị cố định": giữa lúc đọc và lúc ghi, giá trị trong database có thể đã thay đổi.

## Khóa dòng và cập nhật có điều kiện

Cách sửa nằm ở hai ý tưởng đi cùng nhau.

Thứ nhất, hãy để database **vừa kiểm tra vừa ghi trong cùng một câu lệnh**, thay vì đọc ra ứng dụng:

```sql
UPDATE products SET stock = stock - 1
WHERE product_id = 7 AND stock >= 1;
```

Câu lệnh này chỉ trừ hàng khi còn hàng, và trả về số dòng bị ảnh hưởng: 1 nghĩa là mua được, 0 nghĩa là đã hết.

Thứ hai, khi một transaction sửa một dòng, database **khóa** dòng đó cho tới khi transaction kết thúc. Một transaction khác muốn sửa cùng dòng phải chờ:

| Thời điểm | Phiên của An | Phiên của Bình |
|---|---|---|
| 1 | `BEGIN TRANSACTION;` và câu `UPDATE` trên: khóa dòng sản phẩm 7, 1 dòng bị ảnh hưởng | |
| 2 | | `BEGIN TRANSACTION;` và cùng câu `UPDATE`: dòng đang bị khóa, **phải chờ** |
| 3 | Tạo đơn hàng, `COMMIT;`: khóa được nhả | |
| 4 | | Tiếp tục: tồn kho giờ là 0, điều kiện `stock >= 1` sai, 0 dòng bị ảnh hưởng |

Bình không thể đọc một giá trị cũ rồi ghi đè lên, vì việc kiểm tra diễn ra trên giá trị mới nhất, sau khi An đã xong. Khóa chỉ chặn những phiên muốn **sửa** cùng dòng; các phiên chỉ đọc, như một báo cáo, thường vẫn chạy bình thường nhờ tính cô lập.

> **Bạn có biết?** Không phải hệ nào cũng bắt phiên thứ hai chờ. Có những hệ để cả hai phiên chạy tiếp, rồi báo lỗi **xung đột** cho phiên ghi sau; ứng dụng khi đó phải chạy lại transaction từ đầu. Cách thứ nhất gọi là kiểm soát đồng thời **bi quan** (khóa trước cho chắc), cách thứ hai là **lạc quan** (cứ làm, có xung đột thì làm lại). Môi trường học thuộc nhóm thứ hai. Dù theo cách nào, câu `UPDATE` có điều kiện vẫn cho kết quả đúng.

## Câu lệnh được xử lý như thế nào?

Môi trường học chỉ có một phiên, nên hãy chạy lần lượt hai lần mua: đúng như những gì xảy ra ở bảng trên, khi Bình phải chờ An xong.

**Bước 1 – Phiên của An.** Câu `UPDATE` có điều kiện ảnh hưởng 1 dòng: An mua được, ứng dụng ghi đơn hàng rồi xác nhận.

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE products SET stock = stock - 1
WHERE product_id = 7 AND stock >= 1;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

**Bước 2 – Phiên của Bình.** Cùng câu lệnh, nhưng giờ ảnh hưởng 0 dòng. Ứng dụng hiểu là đã hết hàng, hủy transaction, và báo cho Bình.

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE products SET stock = stock - 1
WHERE product_id = 7 AND stock >= 1;
```

✓ Lệnh chạy thành công · 0 dòng bị ảnh hưởng.

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

**Bước 3 – Kiểm tra.** Tồn kho là 0, không âm, và chỉ một khách mua được.

```sql
SELECT product_id, product_name, stock
FROM products
WHERE product_id = 7;
```

**Kết quả:**

| product_id | product_name | stock |
|---|---|---|
| 7 | Điện thoại Nova 5 Pro | 0 |

Điểm mấu chốt: quyết định "còn hàng hay không" được đưa vào **bên trong** câu `UPDATE`, nơi database bảo đảm không ai chen ngang, chứ không nằm ở một câu `SELECT` chạy trước đó.

## Khóa chết

![Hai phiên theo thời gian: phiên A khóa dòng 6, phiên B khóa dòng 7; rồi A chờ dòng 7 còn B chờ dòng 6, hai bên chờ nhau mãi; DBMS hủy phiên B để phiên A chạy tiếp](images/advanced-24/khoa-chet.svg)

Khóa giải quyết được một vấn đề nhưng lại tạo ra một vấn đề khác. Hãy xem hai nhân viên cùng cập nhật hai sản phẩm, theo thứ tự ngược nhau:

| Thời điểm | Phiên A | Phiên B |
|---|---|---|
| 1 | Sửa sản phẩm 4: khóa dòng 4 | |
| 2 | | Sửa sản phẩm 8: khóa dòng 8 |
| 3 | Sửa sản phẩm 8: chờ B nhả dòng 8 | |
| 4 | | Sửa sản phẩm 4: chờ A nhả dòng 4 |

Mỗi phiên chờ phiên kia, và không phiên nào có thể đi tiếp. Tình huống này gọi là **khóa chết** (*deadlock*). Database tự phát hiện nó, chọn một transaction để hủy, và báo lỗi cho phiên đó; ứng dụng phải chạy lại transaction bị hủy. Cách phòng tránh đơn giản nhất: mọi transaction sửa nhiều dòng theo **cùng một thứ tự**, chẳng hạn theo mã tăng dần. Nếu cả A và B đều sửa sản phẩm 4 trước rồi mới tới sản phẩm 8, phiên đến sau chỉ phải chờ, không bao giờ bị kẹt.

## Mức cô lập

Bài A22 nói rằng một transaction không nhìn thấy trạng thái nửa chừng của transaction khác. Thực ra, mức độ "không nhìn thấy" có thể điều chỉnh, qua **mức cô lập** (*isolation level*). Chuẩn SQL định nghĩa bốn mức, từ lỏng đến chặt, theo những hiện tượng mà mỗi mức ngăn được:

| Mức cô lập | Đọc bản nháp của phiên khác | Đọc lại một dòng thấy giá trị khác | Chạy lại truy vấn thấy thêm dòng mới |
|---|---|---|---|
| `READ UNCOMMITTED` | có thể | có thể | có thể |
| `READ COMMITTED` | không | có thể | có thể |
| `REPEATABLE READ` | không | không | có thể |
| `SERIALIZABLE` | không | không | không |

Mức càng chặt, các transaction càng ít ảnh hưởng nhau, nhưng càng phải chờ nhau hoặc bị hủy vì xung đột nhiều hơn. PostgreSQL, SQL Server và Oracle mặc định dùng `READ COMMITTED`; MySQL (InnoDB) mặc định dùng `REPEATABLE READ`. Mức cô lập được chọn bằng `SET TRANSACTION ISOLATION LEVEL …`, một câu lệnh mà môi trường học không có. Với người mới, chỉ cần nhớ: mức mặc định đủ tốt cho phần lớn ứng dụng, **miễn là** bạn dùng cập nhật có điều kiện cho những chỗ như tồn kho hay số dư.

## Giữ transaction thật ngắn

Khóa được giữ cho tới khi transaction kết thúc, nên một transaction mở lâu sẽ bắt những phiên khác chờ lâu. Vài quy tắc thực tế:

- không bao giờ để một transaction mở trong lúc chờ người dùng gõ phím hay bấm nút;
- chuẩn bị dữ liệu, tính toán, gọi các dịch vụ bên ngoài **trước** `BEGIN TRANSACTION`;
- chỉ gộp vào transaction những câu lệnh thật sự phải cùng thành công.

## Kết luận

Nhiều phiên làm việc cùng lúc đòi hỏi thêm vài công cụ và vài thói quen:

- `SAVEPOINT` đặt điểm lưu trong transaction; `ROLLBACK TO SAVEPOINT` hủy phần sau điểm lưu và cho transaction tiếp tục; môi trường học chưa hỗ trợ;
- "đọc vào ứng dụng, tính, rồi ghi giá trị cố định" gây ra **mất cập nhật** khi hai phiên chạy cùng lúc;
- **cập nhật có điều kiện** (`SET stock = stock - 1 WHERE … AND stock >= 1`) kiểm tra và ghi trong một câu lệnh; số dòng bị ảnh hưởng cho biết thành công hay không;
- database khóa những dòng đang được sửa cho tới hết transaction; một số hệ báo lỗi xung đột thay vì bắt chờ;
- **khóa chết** xảy ra khi hai transaction chờ nhau; sửa các dòng theo cùng một thứ tự để tránh nó;
- mức cô lập điều chỉnh mức độ các transaction nhìn thấy nhau; hãy giữ transaction thật ngắn.

## Quiz

### Câu 1

Trên PostgreSQL, sau `ROLLBACK TO SAVEPOINT sp1`, điều gì xảy ra?

- A. Toàn bộ transaction bị hủy
- B. Những thay đổi sau `sp1` bị hủy, những thay đổi trước `sp1` được giữ, và transaction tiếp tục
- C. Transaction được `COMMIT` đến điểm `sp1`
- D. Điểm lưu `sp1` bị xóa, còn dữ liệu không đổi

**Đáp án: B.** Không có gì được lưu vĩnh viễn cho tới khi transaction được `COMMIT`.

### Câu 2

Hai phiên cùng đọc `stock = 5`, cùng tính `5 - 1 = 4`, rồi cùng chạy `UPDATE products SET stock = 4 WHERE product_id = 2;`. Tồn kho cuối cùng là bao nhiêu, và đúng ra phải là bao nhiêu?

- A. 4; đúng ra là 4
- B. 3; đúng ra là 3
- C. 4; đúng ra là 3
- D. 5; đúng ra là 3

**Đáp án: C.** Đây là hiện tượng mất cập nhật: lần ghi thứ hai đè lên lần ghi thứ nhất. `SET stock = stock - 1` sẽ cho đúng 3.

### Câu 3

Tồn kho của sản phẩm 16 là 2. Câu lệnh `UPDATE products SET stock = stock - 3 WHERE product_id = 16 AND stock >= 3;` cho kết quả gì?

- A. Tồn kho thành -1
- B. Câu lệnh báo lỗi
- C. 0 dòng bị ảnh hưởng, tồn kho vẫn là 2
- D. Tồn kho thành 0

**Đáp án: C.** Điều kiện sai nên không dòng nào bị sửa. Không có lỗi nào cả: ứng dụng phải tự đọc số dòng bị ảnh hưởng để biết lần mua thất bại.

### Câu 4

Transaction A sửa tài khoản 1 rồi tài khoản 2; transaction B, chạy cùng lúc, sửa tài khoản 2 rồi tài khoản 1. Nguy cơ là gì, và cách tránh?

- A. Mất dữ liệu; dùng `SAVEPOINT`
- B. Khóa chết; cho mọi transaction sửa các tài khoản theo cùng một thứ tự, chẳng hạn mã tăng dần
- C. Đọc bản nháp; dùng `READ UNCOMMITTED`
- D. Không có nguy cơ gì

**Đáp án: B.** Mỗi transaction giữ khóa trên dòng mà transaction kia cần.

### Câu 5

Vì sao không nên mở transaction rồi chờ người dùng xác nhận trên màn hình trước khi `COMMIT`?

- A. Vì transaction sẽ tự động `ROLLBACK` sau một phút
- B. Vì các khóa được giữ suốt thời gian đó, khiến những phiên khác muốn sửa cùng dữ liệu phải chờ
- C. Vì người dùng không được phép thấy dữ liệu chưa xác nhận
- D. Không có lý do gì

**Đáp án: B.** Người dùng có thể mất vài phút, hoặc bỏ đi luôn; trong suốt thời gian đó, mọi phiên khác cần những dòng bị khóa đều phải đứng chờ.

## Thực hành

### Bài 1. Giữ hàng có giới hạn

Tai nghe chụp tai Studio (sản phẩm 16) còn 12 chiếc. Khách An đặt 5 chiếc, sau đó khách Bình đặt 8 chiếc. Với mỗi khách, hãy giữ hàng bằng một câu `UPDATE` có điều kiện trong một transaction, `COMMIT` nếu giữ được, `ROLLBACK` nếu không. Kiểm tra tồn kho cuối cùng.

Gợi ý: điều kiện là "tồn kho còn ít nhất bằng số lượng khách đặt".

**Lời giải**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE products SET stock = stock - 5
WHERE product_id = 16 AND stock >= 5;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
COMMIT;
```

✓ Lệnh chạy thành công.

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE products SET stock = stock - 8
WHERE product_id = 16 AND stock >= 8;
```

✓ Lệnh chạy thành công · 0 dòng bị ảnh hưởng.

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

```sql
SELECT stock FROM products WHERE product_id = 16;
```

**Kết quả:**

| stock |
|---|
| 7 |

An giữ được 5 chiếc; còn lại 7 chiếc, không đủ cho 8 chiếc của Bình, nên lần đặt thứ hai không làm thay đổi gì. Ứng dụng có thể báo cho Bình rằng chỉ còn 7 chiếc.

### Bài 2. Viết lại cách "đọc rồi ghi"

Một đoạn mã cũ xử lý việc bán 2 chiếc đồng hồ thông minh Fit (sản phẩm 20) như sau: đọc tồn kho bằng `SELECT stock FROM products WHERE product_id = 20;`, thấy 18, tính ra 16 trong ứng dụng, rồi chạy `UPDATE products SET stock = 16 WHERE product_id = 20;`. Hãy viết lại thành một câu lệnh duy nhất an toàn khi nhiều khách mua cùng lúc, chạy nó, và kiểm tra kết quả.

Gợi ý: hai thay đổi: tính tồn kho mới **từ giá trị hiện tại** trong database, và đưa điều kiện "còn đủ hàng" vào `WHERE`.

**Lời giải**

```sql
UPDATE products SET stock = stock - 2
WHERE product_id = 20 AND stock >= 2;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
SELECT stock FROM products WHERE product_id = 20;
```

**Kết quả:**

| stock |
|---|
| 16 |

Kết quả giống hệt khi chỉ có một khách. Khác biệt chỉ lộ ra khi có hai khách cùng mua: với cách cũ, cả hai đều ghi `stock = 16`, nên bốn chiếc đồng hồ được bán nhưng kho chỉ bị trừ hai; với cách mới, tồn kho giảm đúng 4. Câu lệnh đứng một mình cũng là một transaction (nhờ autocommit), nên ở đây không cần `BEGIN TRANSACTION`.

### Bài 3. Đổi hàng theo đúng thứ tự

Một khách trả lại một điện thoại Nova 5 (sản phẩm 6) để đổi lấy một Nova 5 Pro (sản phẩm 7). Việc đổi hàng gồm hai câu lệnh: cộng 1 vào tồn kho sản phẩm 6, và trừ 1 khỏi tồn kho sản phẩm 7 nếu còn hàng. Viết transaction này sao cho các dòng được sửa theo mã sản phẩm tăng dần, và hủy toàn bộ nếu không còn Nova 5 Pro để đổi. Kiểm tra tồn kho của hai sản phẩm sau đó.

Gợi ý: đọc số dòng bị ảnh hưởng của câu thứ hai để quyết định `COMMIT` hay `ROLLBACK`.

**Lời giải**

```sql
BEGIN TRANSACTION;
```

✓ Lệnh chạy thành công.

```sql
UPDATE products SET stock = stock + 1 WHERE product_id = 6;
```

✓ Lệnh chạy thành công · 1 dòng bị ảnh hưởng.

```sql
UPDATE products SET stock = stock - 1
WHERE product_id = 7 AND stock >= 1;
```

✓ Lệnh chạy thành công · 0 dòng bị ảnh hưởng.

Câu thứ hai ảnh hưởng 0 dòng: chiếc Nova 5 Pro cuối cùng đã được bán cho khách An ở phần đầu bài. Việc đổi hàng không thể thực hiện, nên phần trả hàng cũng phải bị hủy:

```sql
ROLLBACK;
```

✓ Lệnh chạy thành công.

```sql
SELECT product_id, product_name, stock
FROM products
WHERE product_id IN (6, 7)
ORDER BY product_id;
```

**Kết quả:**

| product_id | product_name | stock |
|---|---|---|
| 6 | Điện thoại Nova 5 | 25 |
| 7 | Điện thoại Nova 5 Pro | 0 |

Tồn kho của Nova 5 vẫn là 25, như chưa từng có ai trả hàng. Nếu thiếu transaction, kho sẽ ghi nhận một chiếc Nova 5 được trả lại trong khi khách vẫn đang cầm nó. Còn thứ tự "mã tăng dần" không làm thay đổi kết quả ở đây, nhưng bảo đảm rằng mọi transaction đổi hàng khác cũng khóa các dòng theo cùng một thứ tự, và không bao giờ gây ra khóa chết với transaction này.
