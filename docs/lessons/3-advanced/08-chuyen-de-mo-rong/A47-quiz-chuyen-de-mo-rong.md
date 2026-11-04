# Quiz: Chuyên đề mở rộng

Chương cuối của khóa học đưa bạn tới những bài toán mà các kỹ thuật cơ bản giải rất vất vả: báo cáo có dòng tổng nhiều cấp với `ROLLUP`, `GROUPING SETS`, `CUBE` và hàm `GROUPING()`; dữ liệu phân cấp với CTE đệ quy, từ điểm dừng tới cách duyệt cây; các chuỗi liên tiếp và khoảng trống với `ROW_NUMBER`; và cách chọn kỹ thuật phù hợp giữa truy vấn con, CTE, window function và bảng tạm. Bài quiz này gom lại câu hỏi của từng bài, rồi kết thúc bằng vài câu hỏi tổng hợp.

## Ôn lại quiz của từng bài

### A41 · Dòng tổng cộng với ROLLUP

#### Câu 1

`GROUP BY ROLLUP (nam, quy)` tạo ra những cấp gộp nhóm nào?

- A. `(nam, quy)` và `(quy)`
- B. `(nam, quy)`, `(nam)` và toàn bộ bảng
- C. `(nam, quy)`, `(nam)`, `(quy)` và toàn bộ bảng
- D. Chỉ `(nam, quy)`

**Đáp án: B.** `ROLLUP` bỏ dần các cột từ phải sang trái; tổng theo `(quy)` không nằm trong thứ bậc đó.

#### Câu 2

Trong kết quả của `ROLLUP (nam, quy)`, một dòng có `nam` là 2025 và `quy` là `NULL`. Dòng đó là gì?

- A. Doanh thu của những đơn không có quý
- B. Tổng doanh thu của năm 2025, gộp mọi quý
- C. Tổng cộng của cả bảng
- D. Một lỗi của câu truy vấn

**Đáp án: B.** `NULL` ở cột `quy` nghĩa là cột đó đã được cuộn lại.

#### Câu 3

Báo cáo có 3 năm, mỗi năm 4 quý. `ROLLUP (nam, quy)` trả về bao nhiêu dòng?

- A. 12
- B. 15
- C. 16
- D. 20

**Đáp án: C.** 12 dòng chi tiết, 3 dòng tổng của năm, và 1 dòng tổng cộng.

#### Câu 4

Vì sao `ROLLUP` tốt hơn cách ghép ba câu `GROUP BY` bằng `UNION ALL`?

- A. Vì nó cho kết quả khác
- B. Vì điều kiện lọc chỉ viết một lần, dữ liệu chỉ đọc một lần, và các dòng tổng luôn khớp với các dòng chi tiết
- C. Vì `UNION ALL` không dùng được với `GROUP BY`
- D. Vì `ROLLUP` không cần `GROUP BY`

**Đáp án: B.** Kết quả của hai cách là như nhau; khác biệt nằm ở độ gọn, độ an toàn và công sức của hệ quản trị.

#### Câu 5

Bạn cần tổng doanh thu theo **nhóm sản phẩm cha**, chi tiết theo nhóm con, và một dòng tổng cộng. Cách viết nào đúng?

- A. `GROUP BY ROLLUP (nhom_con, nhom_cha)`
- B. `GROUP BY ROLLUP (nhom_cha, nhom_con)`
- C. `GROUP BY nhom_cha, ROLLUP`
- D. `GROUP BY ROLLUP (nhom_cha)`

**Đáp án: B.** Cột cấp cao, nhóm cha, đứng trước. A cho tổng theo nhóm con, vốn đã là chi tiết, mà không có tổng theo nhóm cha; D không có chi tiết theo nhóm con.

### A42 · GROUPING SETS, CUBE và hàm GROUPING

#### Câu 1

`GROUP BY GROUPING SETS ((nam), (payment_method), ())` tạo ra những cấp gộp nhóm nào?

- A. Theo năm và phương thức thanh toán cùng lúc
- B. Theo năm; theo phương thức thanh toán; và toàn bộ bảng
- C. Mọi tổ hợp của năm và phương thức thanh toán
- D. Chỉ toàn bộ bảng

**Đáp án: B.** `GROUPING SETS` tạo đúng những cấp được liệt kê, không hơn không kém.

#### Câu 2

`CUBE (a, b, c)` tạo ra bao nhiêu cấp gộp nhóm?

- A. 3
- B. 4
- C. 6
- D. 8

**Đáp án: D.** Mỗi cột có mặt hoặc không, nên có 2³ = 8 tổ hợp, kể cả tổ hợp rỗng cho toàn bộ bảng.

#### Câu 3

Cách viết nào tương đương với `ROLLUP (nam, quy)`?

- A. `GROUPING SETS ((nam, quy), (nam), ())`
- B. `GROUPING SETS ((nam, quy), (quy), ())`
- C. `CUBE (nam, quy)`
- D. `GROUPING SETS ((nam), (quy))`

**Đáp án: A.** `ROLLUP` bỏ dần các cột từ phải sang trái. C có thêm cấp `(quy)`.

#### Câu 4

Trong kết quả của `ROLLUP (department_name)`, một dòng có `department_name` là `NULL` và `GROUPING(department_name)` là 0. Dòng đó là gì?

- A. Dòng tổng của toàn công ty
- B. Nhóm những nhân viên có `department_name` thật sự là `NULL` trong dữ liệu
- C. Một lỗi
- D. Không thể xảy ra

**Đáp án: B.** `GROUPING()` bằng 0 nghĩa là cột không bị cuộn lại, nên `NULL` ở đây là giá trị thật của dữ liệu.

#### Câu 5

Vì sao `COALESCE(department_name, 'Toàn công ty')` có thể gắn nhãn sai trong một báo cáo `ROLLUP`?

- A. Vì `COALESCE` không dùng được với `ROLLUP`
- B. Vì nó gắn nhãn "Toàn công ty" cho mọi dòng có `department_name` là `NULL`, kể cả nhóm có `NULL` thật trong dữ liệu
- C. Vì `COALESCE` chỉ nhận số
- D. Vì dòng tổng không có cột `department_name`

**Đáp án: B.** Chỉ `GROUPING()` biết một `NULL` đến từ dữ liệu hay từ việc cuộn lại.

### A43 · CTE đệ quy và điểm dừng

#### Câu 1

Trong một CTE đệ quy, phần mỏ neo chạy bao nhiêu lần?

- A. Một lần, ở đầu
- B. Mỗi vòng một lần
- C. Hai lần
- D. Cho tới khi phần đệ quy dừng

**Đáp án: A.** Phần mỏ neo tạo ra những dòng khởi đầu; mọi vòng sau đó chỉ chạy phần đệ quy.

#### Câu 2

Câu truy vấn sau trả về bao nhiêu dòng?

```sql
WITH RECURSIVE so AS (
    SELECT 1 AS n
    UNION ALL
    SELECT n + 2 FROM so WHERE n < 10
)
SELECT n FROM so;
```

- A. 5
- B. 6
- C. 10
- D. Không dừng

**Đáp án: B.** 1, 3, 5, 7, 9, rồi 11: dòng 9 thỏa `9 < 10`, nên phần đệ quy vẫn tạo ra 11; tới dòng 11 thì `11 < 10` sai, nên dừng. Điều kiện được kiểm tra trên dòng **cũ**, trước khi cộng, nên dãy có thể vượt quá 10 một bước.

#### Câu 3

Ở mỗi vòng, phần đệ quy nhìn thấy những dòng nào của CTE?

- A. Mọi dòng đã có từ trước tới giờ
- B. Chỉ những dòng mới được tạo ra ở vòng ngay trước
- C. Chỉ dòng của phần mỏ neo
- D. Không dòng nào

**Đáp án: B.** Vì vậy, mỗi vòng đi thêm đúng một bước, chứ không lặp lại những bước đã đi.

#### Câu 4

Chuỗi quản lý được tìm bằng phép nối `e.employee_id = c.manager_id`. Vì sao câu truy vấn dừng lại ở giám đốc điều hành?

- A. Vì có một giới hạn 4 vòng
- B. Vì giám đốc có `manager_id` là `NULL`, nên phép nối ở vòng tiếp theo không tìm thấy ai
- C. Vì `UNION ALL` tự loại dòng trùng
- D. Vì bảng `employees` chỉ có 17 dòng

**Đáp án: B.** Đây là điểm dừng "dữ liệu tự hết". C sai: `UNION ALL` không loại dòng nào.

#### Câu 5

Một bảng quan hệ giới thiệu giữa các khách hàng có thể có chu trình do lỗi nhập liệu. Bạn chỉ cần biết những khách nào nằm trong mạng lưới của khách 1. Cách nào an toàn?

- A. `UNION ALL`, không có điều kiện gì thêm
- B. `UNION`, và chỉ giữ cột mã khách trong CTE
- C. `UNION`, kèm một cột số tầng tăng dần, không có giới hạn
- D. Không thể dùng CTE đệ quy với dữ liệu có chu trình

**Đáp án: B.** Không có cột tăng dần, mọi dòng lặp lại đều trùng nhau và bị `UNION` loại bỏ. C vẫn chạy mãi, vì mỗi dòng có một số tầng khác nhau.

### A44 · Duyệt cây phân cấp

#### Câu 1

Để duyệt cây tổ chức từ giám đốc **xuống**, phần đệ quy nên nối theo điều kiện nào?

- A. `e.employee_id = c.manager_id`
- B. `e.manager_id = c.employee_id`
- C. `e.manager_id = c.manager_id`
- D. `e.employee_id = c.employee_id`

**Đáp án: B.** "Những người có quản lý là người vừa tìm được". A là chiều đi lên, như ở bài A43.

#### Câu 2

Phần mỏ neo của câu truy vấn sơ đồ tổ chức chọn những ai?

- A. Mọi nhân viên
- B. Những người không có quản lý, tức gốc của cây
- C. Những người không quản lý ai
- D. Nhân viên có mã nhỏ nhất

**Đáp án: B.** Cây được duyệt từ gốc. C là các lá: điểm kết thúc, không phải điểm khởi đầu.

#### Câu 3

Vì sao sắp xếp theo cột đường dẫn lại cho đúng thứ tự của một sơ đồ tổ chức?

- A. Vì đường dẫn chứa số cấp
- B. Vì đường dẫn của mỗi người bắt đầu bằng đường dẫn của người quản lý, nên mỗi người đứng ngay sau quản lý của mình, và cả nhóm của một người đứng liền nhau
- C. Vì tên được sắp theo bảng chữ cái
- D. Vì `ORDER BY` luôn sắp theo cấp

**Đáp án: B.** Đường dẫn của cha là phần đầu của đường dẫn của mọi con cháu.

#### Câu 4

Cây có 4 cấp. Phần đệ quy chạy bao nhiêu vòng, kể cả vòng cuối không tìm được ai?

- A. 3
- B. 4
- C. 5
- D. 17

**Đáp án: B.** Ba vòng tìm ra cấp 2, 3 và 4; vòng thứ tư trả về 0 dòng và kết thúc quá trình.

#### Câu 5

Muốn biết tổng lương của toàn bộ khối do Lê Hoàng Nam phụ trách, bạn thay đổi gì trong câu truy vấn duyệt cây?

- A. Phần mỏ neo bắt đầu từ `employee_id = 3`
- B. Phần đệ quy thêm `WHERE manager_id = 3`
- C. Thêm `WHERE cap = 2` ở câu `SELECT` cuối
- D. Không thể làm được bằng một câu truy vấn

**Đáp án: A.** Bắt đầu từ một nút cho cây con của nút đó. B chỉ tìm được cấp dưới trực tiếp; C trả về các trưởng phòng.

### A45 · Chuỗi liên tiếp và khoảng trống

#### Câu 1

Vì sao "ngày trừ số thứ tự" không đổi trong một chuỗi ngày liên tiếp?

- A. Vì `ROW_NUMBER` luôn bằng ngày
- B. Vì trong chuỗi, ngày tăng 1 và số thứ tự cũng tăng 1, nên hiệu của chúng giữ nguyên
- C. Vì `GROUP BY` làm cho hiệu không đổi
- D. Vì ngày được làm tròn

**Đáp án: B.** Khi chuỗi đứt, ngày tăng nhiều hơn số thứ tự, và hiệu đổi sang một giá trị mới.

#### Câu 2

Một khách điểm danh các ngày 05, 06, 07, 09, 10 của một tháng. Kỹ thuật trong bài cho bao nhiêu chuỗi, và chuỗi dài nhất có mấy ngày?

- A. 1 chuỗi, 5 ngày
- B. 2 chuỗi, chuỗi dài nhất 3 ngày
- C. 3 chuỗi, chuỗi dài nhất 2 ngày
- D. 5 chuỗi, mỗi chuỗi 1 ngày

**Đáp án: B.** Ngày 05–07 là một chuỗi 3 ngày, ngày 09–10 là một chuỗi 2 ngày; ngày 08 là khoảng trống.

#### Câu 3

Nếu một khách có **hai** dòng cùng ngày 06, kỹ thuật này sẽ ra sao?

- A. Vẫn đúng như thường
- B. Chuỗi bị cắt sai, vì hai dòng cùng ngày nhận hai số thứ tự khác nhau, làm hiệu thay đổi giữa chuỗi
- C. Câu truy vấn báo lỗi
- D. Dòng trùng tự bị bỏ qua

**Đáp án: B.** Hãy lấy `DISTINCT` các ngày trước khi đánh số, hoặc dùng `DENSE_RANK` thay cho `ROW_NUMBER`.

#### Câu 4

Trong câu truy vấn tìm khoảng trống, vì sao dòng điểm danh đầu tiên của mỗi khách không xuất hiện trong kết quả?

- A. Vì `LAG` bỏ qua dòng đầu
- B. Vì `ngay_truoc` của nó là `NULL`, nên điều kiện `ngay - ngay_truoc > 1` là "không biết", và `WHERE` loại dòng đó
- C. Vì `ROW_NUMBER` bắt đầu từ 0
- D. Vì dòng đầu luôn là một khoảng trống

**Đáp án: B.** Đây là logic ba giá trị của bài B10, làm việc đúng như mong muốn.

#### Câu 5

Hai ngày điểm danh liền kề là 07/01 và 10/01. Có bao nhiêu ngày bị bỏ lỡ giữa chúng?

- A. 1
- B. 2
- C. 3
- D. 4

**Đáp án: B.** Ngày 08 và 09: hiệu của hai ngày là 3, trừ 1.

### A46 · Chọn kỹ thuật cho bài toán

#### Câu 1

Vì sao cách viết bằng CTE thường dễ đọc hơn cách viết bằng truy vấn con lồng nhau?

- A. Vì CTE luôn chạy nhanh hơn
- B. Vì mỗi bước có một cái tên, được viết một lần, và đọc theo thứ tự từ trên xuống
- C. Vì truy vấn con không dùng được với `GROUP BY`
- D. Vì CTE không cần `SELECT`

**Đáp án: B.** Về tốc độ, bộ tối ưu thường xử lý hai cách gần như nhau.

#### Câu 2

Một window function như `AVG(…) OVER ()` không dùng được trực tiếp ở đâu?

- A. Trong `SELECT`
- B. Trong `WHERE` của cùng câu lệnh
- C. Trong `ORDER BY`
- D. Trong một CTE

**Đáp án: B.** Window function được tính sau `WHERE`; muốn lọc theo nó, hãy đặt nó trong một truy vấn con hay CTE, rồi lọc ở lớp ngoài.

#### Câu 3

Khi nào bảng tạm hợp hơn CTE?

- A. Khi kết quả trung gian chỉ dùng một lần trong một câu lệnh
- B. Khi kết quả trung gian được dùng lại cho nhiều câu lệnh khác nhau trong cùng phiên
- C. Khi cần đệ quy
- D. Khi muốn chia sẻ kết quả với người dùng khác

**Đáp án: B.** CTE chỉ sống trong một câu lệnh. D cần một bảng thật hay một view, vì bảng tạm chỉ thuộc về phiên đã tạo nó.

#### Câu 4

Hai sản phẩm trong cùng nhóm hòa nhau ở vị trí bán chạy nhất. Lọc `hang = 1` với `RANK` và lọc `stt = 1` với `ROW_NUMBER` cho kết quả thế nào?

- A. Giống nhau
- B. `RANK` giữ cả hai sản phẩm; `ROW_NUMBER` chỉ giữ một
- C. `RANK` không giữ sản phẩm nào
- D. `ROW_NUMBER` giữ cả hai

**Đáp án: B.** Với `ROW_NUMBER`, hãy thêm khóa phụ vào `ORDER BY` để sản phẩm được giữ luôn cố định.

#### Câu 5

Theo thứ tự ưu tiên của bài, điều gì quan trọng nhất khi viết một câu truy vấn nhiều bước?

- A. Viết ngắn nhất có thể
- B. Kết quả đúng, kiểm tra được từng bước
- C. Chạy nhanh nhất có thể
- D. Dùng nhiều kỹ thuật nâng cao nhất có thể

**Đáp án: B.** Một câu truy vấn nhanh nhưng sai còn tệ hơn không có câu truy vấn nào.

## Câu hỏi tổng hợp

### Câu 1

Ghép mỗi yêu cầu với kỹ thuật phù hợp nhất:

1. Sơ đồ tổ chức của công ty, thụt lề theo cấp.
2. Doanh thu theo năm và quý, có tổng của từng năm và tổng cộng.
3. Những giai đoạn liên tục mà một cửa hàng có doanh thu mỗi ngày.
4. Doanh thu theo vùng **và** theo nhóm sản phẩm trong cùng một báo cáo, có cả hai loại dòng tổng, không cần chi tiết vùng theo nhóm.

- A. 1: CTE đệ quy; 2: `ROLLUP`; 3: ngày trừ `ROW_NUMBER`; 4: `GROUPING SETS`
- B. 1: `ROLLUP`; 2: CTE đệ quy; 3: `GROUPING SETS`; 4: ngày trừ `ROW_NUMBER`
- C. 1: CTE đệ quy; 2: `CUBE`; 3: `LAG`; 4: `ROLLUP`
- D. 1: window function; 2: bảng tạm; 3: CTE đệ quy; 4: `ROLLUP`

**Đáp án: A.** Với yêu cầu 4, `CUBE` cũng cho đủ hai loại dòng tổng, nhưng kèm thêm cả phần chi tiết vùng theo nhóm mà báo cáo không cần; `GROUPING SETS ((vung), (nhom), ())` cho đúng những gì được hỏi.

### Câu 2

Báo cáo nhân viên dùng `GROUP BY ROLLUP (d.department_name, e.job_title)`, trong đó thực tập sinh chưa có phòng ban. Có bao nhiêu dòng mà `department_name` là `NULL`, và đó là những dòng nào?

- A. Một dòng: tổng cộng
- B. Hai dòng: thực tập sinh, và tổng cộng
- C. Ba dòng: chi tiết của thực tập sinh, tổng của "phòng ban `NULL`", và tổng cộng
- D. Không dòng nào

**Đáp án: C.** Nhóm của những người không có phòng ban cũng có dòng chi tiết theo chức danh và dòng tổng của nhóm, như mọi phòng ban khác. Chỉ dòng tổng cộng có `GROUPING(d.department_name)` bằng 1; hai dòng kia có giá trị 0, vì `NULL` của chúng là dữ liệu thật.

### Câu 3

Mã đơn hàng lẽ ra phải liên tiếp từ 1 tới 38, nhưng ba đơn 7, 8 và 20 đã bị xóa. Áp dụng kỹ thuật "giá trị trừ số thứ tự" cho các mã còn lại, bạn nhận được bao nhiêu chuỗi liên tiếp?

- A. 1
- B. 2
- C. 3
- D. 35

**Đáp án: C.** Mã 1–6, 9–19 và 21–38. Kỹ thuật của bài A45 không chỉ dành cho ngày tháng: mọi chuỗi số nguyên đều dùng được, và những khoảng trống chính là các mã bị thiếu.

### Câu 4

Khi duyệt cây tổ chức từ giám đốc xuống, dùng `UNION ALL` hay `UNION` trong CTE đệ quy cho cùng kết quả. Vì sao?

- A. Vì `UNION` và `UNION ALL` luôn giống nhau
- B. Vì cây tổ chức không có chu trình, nên mỗi nhân viên chỉ được tìm thấy đúng một lần, và không có dòng trùng nào để `UNION` loại bỏ
- C. Vì CTE đệ quy không cho phép `UNION`
- D. Vì bảng `employees` có khóa chính

**Đáp án: B.** Với dữ liệu là một cây thật sự, `UNION ALL` là lựa chọn tự nhiên và rẻ hơn, vì không phải tìm dòng trùng. `UNION` chỉ cần thiết khi dữ liệu có thể có chu trình, như mạng lưới giới thiệu ở bài A43.

### Câu 5

Một báo cáo `ROLLUP` cần chạy được trên cả PostgreSQL lẫn MySQL. Cách sắp xếp nào đặt các dòng tổng xuống dưới các dòng chi tiết trên cả hai hệ?

- A. `ORDER BY nam NULLS LAST`
- B. `ORDER BY GROUPING(nam), nam`
- C. Không cần `ORDER BY`, vì dòng tổng luôn ở cuối
- D. `ORDER BY nam DESC`

**Đáp án: B.** MySQL không có `NULLS LAST`, nhưng có `GROUPING()`. C sai: không có `ORDER BY`, thứ tự các dòng không được bảo đảm, kể cả với `ROLLUP`.

### Câu 6

Bạn cần một dãy mọi ngày của năm 2026 để nối với bảng đơn hàng. Bảng lịch `months` chỉ có một dòng cho mỗi tháng. Cách nào hợp lý?

- A. Một CTE đệ quy bắt đầu từ 01/01/2026, cộng 1 ngày mỗi vòng, dừng ở 31/12/2026
- B. Một CTE đệ quy không có điều kiện dừng, rồi `LIMIT 365`
- C. Nhập tay 365 câu `INSERT`
- D. `ROLLUP` trên cột ngày của bảng đơn hàng

**Đáp án: A.** B dựa vào việc hệ quản trị biết dừng sinh dòng khi đủ `LIMIT`, một điều không được bảo đảm ở mọi hệ; luôn đặt điểm dừng trong chính phần đệ quy. D chỉ cho những ngày đã có đơn, đúng những ngày mà bạn không cần dãy lịch để tìm.
