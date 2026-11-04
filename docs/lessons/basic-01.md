# Database là gì?
*5 phút đọc*

Hãy hình dung một cửa hàng quần áo nhỏ vừa khai trương. Những ngày đầu, chủ cửa hàng ghi mọi đơn hàng vào một cuốn sổ: ngày bán, tên khách, món hàng, số tiền. Vài tháng sau, cuốn sổ kín trang, chị chuyển sang ghi bằng file bảng tính trên máy. Rồi cửa hàng mở bán online, thuê thêm ba nhân viên, mỗi ngày có hàng trăm đơn. Một hôm, chị muốn biết: *"Tháng trước, khách nào mua nhiều nhất?"* Và chị nhận ra rằng để trả lời câu hỏi tưởng chừng đơn giản ấy, mình phải lục lại hàng chục file, mỗi file lại do một người ghi theo một kiểu khác nhau.


![Ba chặng: từ cuốn sổ ghi tay, sang một file bảng tính, rồi thành nhiều file lộn xộn với tên và cột đặt khác nhau, kèm câu hỏi "Tháng trước, khách nào mua nhiều nhất?"](images/basic-01/fig-01-tu-so-den-file.svg)

*Hình 1. Dữ liệu tăng dần theo thời gian, và cách ghi chép cũ bắt đầu không theo kịp.*

Câu chuyện này không hề hiếm. Mỗi ngày có thêm rất nhiều dữ liệu mới, và điều quan trọng không chỉ là *giữ* được dữ liệu, mà là giữ cho nó **ngăn nắp, an toàn, và tìm lại được ngay khi cần**. Đó chính là việc mà database được sinh ra để làm.

## Database

**Database** (cơ sở dữ liệu) là một tập hợp dữ liệu được tổ chức theo một cấu trúc xác định, để máy tính có thể lưu trữ, tìm kiếm và cập nhật một cách nhanh chóng.

Điểm mấu chốt nằm ở chữ *cấu trúc*. Một file thông thường có thể có cấu trúc, cũng có thể không. Chẳng hạn, đây là một file ghi chú công việc:

Thứ 2: gọi nhà cung cấp May Việt
Thứ 3 - kiểm kho áo thun (gấp!)
gửi báo giá cho anh An trước thứ 5

Với chúng ta, file này khá dễ hiểu: mỗi dòng là một việc cần làm. Nhưng với máy tính, nó chỉ là một chuỗi ký tự. Máy không biết đâu là ngày, đâu là nội dung, việc nào gấp. Muốn tìm "những việc có hạn trong tuần này", bạn phải viết riêng một chương trình đọc từng dòng và đoán xem người viết đã ghi theo kiểu gì.

Database thì khác. Dữ liệu được sắp xếp theo một khuôn mẫu đã khai báo trước, ví dụ một bảng với các cột rõ ràng:

| ngay_han | noi_dung | muc_do |
|---|---|---|
| 2025-12-01 | Gọi nhà cung cấp May Việt | bình thường |
| 2025-12-02 | Kiểm kho áo thun | gấp |
| 2025-12-04 | Gửi báo giá cho anh An | bình thường |

Mỗi cột chứa một loại thông tin, mỗi dòng là một việc. Nhờ vậy, câu hỏi "việc gấp nào có hạn trước ngày 03/12?" được trả lời gần như ngay lập tức, kể cả khi danh sách có cả triệu dòng.

> **Bạn có biết?** Bên trong, database thường không lưu dữ liệu dưới dạng văn bản để con người đọc, mà dưới dạng nhị phân, được nén và sắp xếp sao cho máy tính đọc ghi nhanh nhất. Bạn không mở một file database bằng trình soạn thảo văn bản như cách mở một file ghi chú.

## Hệ quản trị cơ sở dữ liệu

Nếu dữ liệu được lưu ở dạng chỉ máy tính hiểu, vậy ai đọc và ghi nó cho đúng? Đó là việc của một phần mềm gọi là **hệ quản trị cơ sở dữ liệu** (Database Management System, viết tắt là **DBMS**).

DBMS là người trung gian giữa bạn và dữ liệu. Bạn không trực tiếp mở và sửa các file dữ liệu; bạn gửi yêu cầu cho DBMS, chẳng hạn *"cho tôi danh sách đơn hàng tháng 11"*, và DBMS lo phần còn lại: dữ liệu nằm ở đâu, đọc theo cách nào cho nhanh, rồi trả kết quả về cho bạn. DBMS cũng là người gác cổng: nó kiểm tra bạn có được phép xem dữ liệu đó không, và dữ liệu bạn ghi vào có hợp lệ không.


![Ba người dùng ở cửa hàng, kho và nơi khác gửi câu lệnh SQL tới DBMS; DBMS kiểm tra quyền và tính hợp lệ, đọc ghi kho dữ liệu nhị phân đã khóa, rồi trả bảng kết quả về cho người dùng](images/basic-01/fig-02-dbms-trung-gian.svg)

*Hình 2. Mọi yêu cầu đều đi qua DBMS. Người dùng không chạm trực tiếp vào file dữ liệu.*

Một số DBMS phổ biến mà bạn sẽ hay nghe tên: MySQL, PostgreSQL, Microsoft SQL Server, Oracle, SQLite. Môi trường học trong app này cũng là một DBMS.

Để "nói chuyện" với DBMS, bạn dùng một ngôn ngữ gọi là **SQL** (Structured Query Language). Điều thú vị của SQL là bạn chỉ cần **mô tả kết quả mình muốn có**, chứ không cần chỉ ra từng bước để lấy nó. DBMS sẽ tự tìm cách thực hiện hiệu quả nhất.

> **Một ngôn ngữ, nhiều hệ quản trị.** Mỗi DBMS có vài điểm riêng, nhưng hầu hết các hệ quản trị cơ sở dữ liệu quan hệ đều tuân theo chuẩn SQL. Vì vậy, những gì bạn học trong khóa này dùng được trên hầu hết các hệ. Ở chỗ nào các hệ làm khác nhau, bài học sẽ ghi chú rõ.

Nếu đã biết một ngôn ngữ lập trình như Python hay Java, bạn cũng có thể làm việc với database thông qua thư viện của ngôn ngữ đó. Nhưng bên dưới, các thư viện ấy vẫn gửi câu lệnh SQL tới DBMS, nên hiểu SQL giúp bạn biết chính xác chuyện gì đang diễn ra.

## Bảng, dòng và cột

Phần lớn database ngày nay là **database quan hệ** (relational database): dữ liệu được lưu trong các **bảng**, giống như bảng công việc ở trên.

- Mỗi **bảng** chứa một loại đối tượng: khách hàng, sản phẩm, đơn hàng…
- Mỗi **dòng** (row) là một đối tượng cụ thể: một khách hàng, một sản phẩm.
- Mỗi **cột** (column) là một thuộc tính của đối tượng: tên, giá, ngày đặt hàng… Mỗi cột có một kiểu dữ liệu xác định; ví dụ, cột ngày chỉ nhận giá trị là ngày.


![Bảng customers 4 dòng, 4 cột, có chú thích: viền ngoài là bảng, một dòng tô xanh là một khách hàng, một cột tô cam là một thuộc tính, các tag kiểu dữ liệu INTEGER, TEXT, DATE dưới tiêu đề cột](images/basic-01/fig-03-bang-dong-cot.svg)

*Hình 3. Dòng nằm ngang và là một đối tượng. Cột nằm dọc và là một thuộc tính, với kiểu dữ liệu riêng.*

Một database thường gồm nhiều bảng có liên quan với nhau. Database của khóa học này mô phỏng một cửa hàng với 10 bảng, và bạn sẽ làm quen với chúng ở bài tiếp theo.

## Vì sao không dùng file thông thường?

Đến đây, có thể bạn đang nghĩ: học thêm một ngôn ngữ mới khá tốn công, sao không cứ dùng file như trước?

Với vài chục dòng dữ liệu, file vẫn ổn. Nhưng khi dữ liệu lớn dần, database mang lại những thứ mà file không làm được.

**Tìm kiếm nhanh.** Database biết rõ dữ liệu của mình được tổ chức thế nào và giữ thêm các thông tin hỗ trợ việc tìm kiếm. Nhờ đó, nó không phải đọc lần lượt từng dòng để tìm thứ bạn cần.

> **Lược đồ** (schema) mô tả cách dữ liệu được tổ chức: có những bảng nào, mỗi bảng có những cột nào, kiểu dữ liệu gì, các bảng liên quan với nhau ra sao.
>
> **Siêu dữ liệu** (metadata) là "dữ liệu về dữ liệu": cấu trúc, số lượng dòng, thống kê về các giá trị… DBMS dùng chúng để chọn cách tìm nhanh nhất.

**Truy cập từ nhiều nơi.** Database thường chạy trên một máy chủ. Nhân viên ở cửa hàng, ở kho, hay đang đi công tác đều làm việc trên **cùng một** nguồn dữ liệu, thay vì mỗi người giữ một bản sao file riêng.

**Phân quyền.** Bạn có thể cho nhân viên kho xem số lượng tồn kho nhưng không xem được bảng lương, cho kế toán xem doanh thu nhưng không được sửa đơn hàng.

## Dữ liệu luôn đúng và an toàn

Một trong những điểm mạnh nhất của DBMS là giữ cho dữ liệu **nhất quán**, tức là luôn tuân theo các quy tắc đã đặt ra.

**Quy tắc được kiểm tra tự động.** DBMS không tự biết thế nào là đúng, nhưng khi bạn khai báo quy tắc (giá sản phẩm không được âm, mỗi khách hàng có một mã riêng không trùng, ngày đặt hàng phải là một ngày có thật…), nó sẽ từ chối mọi dữ liệu vi phạm, bất kể ai là người nhập.

**Nhiều người cùng sửa một lúc.** Giả sử hai nhân viên cùng mở file tồn kho. Người thứ nhất ghi "đã bán 2 áo thun", người thứ hai ghi "nhập thêm 50 áo thun", rồi cả hai cùng lưu. Với file thông thường, **ai lưu sau thì người đó thắng**: một trong hai thay đổi biến mất, số tồn kho bị sai mà không ai hay biết. DBMS thì tách biệt thao tác của từng người và xử lý xung đột theo quy tắc, nên không thay đổi nào bị mất.


![Hai làn thời gian so sánh. Với file: tồn kho 100, nhân viên A bán 2 còn 98, nhân viên B nhập 50 thành 150, B lưu sau đè lên A, kết quả 150 là sai. Với DBMS: 100 thành 98 rồi thành 148, kết quả đúng](images/basic-01/fig-04-hai-nguoi-cung-sua.svg)

*Hình 4. Với file, người lưu sau ghi đè thay đổi của người lưu trước. Với DBMS, cả hai thay đổi đều được giữ.*

**Sao lưu và khôi phục.** Nếu một file bị hỏng hoặc lỡ tay xóa nhầm, dữ liệu có thể mất vĩnh viễn. Với DBMS, bạn có thể sao lưu định kỳ và khôi phục dữ liệu về thời điểm trước khi sự cố xảy ra.

> Về lý thuyết, bạn hoàn toàn có thể tự viết chương trình làm tất cả những việc trên. Nhưng các DBMS đã được hàng triệu người kiểm nghiệm qua hàng chục năm, nên trước hết, hãy học cách dùng chúng thật tốt.

## Kết luận

Làm quen với database đòi hỏi một chút công sức lúc đầu, nhưng đổi lại, bạn có trong tay những công cụ mà file thông thường không thể mang lại. Với database và DBMS, bạn có thể:

- lưu trữ, tìm kiếm và cập nhật dữ liệu theo một cấu trúc rõ ràng;
- tìm thấy thông tin cần thiết gần như ngay lập tức, kể cả với dữ liệu rất lớn;
- làm việc trên cùng một nguồn dữ liệu từ nhiều nơi;
- giới hạn mỗi người chỉ được xem và sửa phần dữ liệu của mình;
- để nhiều người cùng cập nhật mà không mất dữ liệu;
- tự động kiểm tra các quy tắc để dữ liệu luôn đúng;
- sao lưu và khôi phục khi có sự cố.

Trong một thế giới vận hành bằng dữ liệu, đây là những khả năng vô cùng quý giá. Chào mừng bạn đến với SQL!

## Quiz

### Câu 1
Điểm khác biệt quan trọng nhất giữa một database và một file thông thường là gì?

- A. Database luôn lớn hơn file thông thường
- B. Database có cấu trúc xác định, giúp máy tính lưu trữ, tìm kiếm và cập nhật dữ liệu nhanh chóng
- C. Database chỉ lưu được số, còn file lưu được cả chữ
- D. Database chỉ dùng được trên máy chủ

**Đáp án: B.** Cấu trúc là điều tạo nên database. Một file có thể "có cấu trúc" với người đọc, nhưng với máy tính nó chỉ là chuỗi ký tự cho tới khi có chương trình quản lý nó.

### Câu 2
Hệ quản trị cơ sở dữ liệu (DBMS) là gì?

- A. Một file chứa toàn bộ dữ liệu của công ty
- B. Ngôn ngữ dùng để viết câu truy vấn
- C. Phần mềm đứng giữa người dùng và dữ liệu, giúp định nghĩa, lưu trữ, truy xuất và bảo vệ dữ liệu
- D. Một loại bảng tính có nhiều trang

**Đáp án: C.** Bạn gửi yêu cầu cho DBMS, DBMS đọc ghi dữ liệu cho bạn. Ngôn ngữ để gửi yêu cầu là SQL (B).

### Câu 3
Phát biểu nào đúng về SQL?

- A. Với SQL, bạn mô tả kết quả muốn có, còn DBMS tự tìm cách thực hiện
- B. Mỗi DBMS dùng một ngôn ngữ hoàn toàn khác nhau, không liên quan gì tới SQL
- C. SQL chỉ dùng được khi biết lập trình Python hoặc Java
- D. SQL là tên một hệ quản trị cơ sở dữ liệu

**Đáp án: A.** Hầu hết các DBMS quan hệ đều tuân theo chuẩn SQL (B sai). Bạn dùng SQL trực tiếp, không cần biết lập trình (C sai). SQL là ngôn ngữ, không phải một DBMS (D sai).

### Câu 4
"Lược đồ" (schema) của database mô tả điều gì?

- A. Danh sách người dùng được phép truy cập
- B. Cách dữ liệu được tổ chức: có những bảng nào, cột nào, kiểu dữ liệu gì, các bảng liên quan ra sao
- C. Lịch sao lưu dữ liệu
- D. Tốc độ của máy chủ

**Đáp án: B.** Lược đồ là "bản thiết kế" của dữ liệu. Thông tin thống kê để tìm kiếm nhanh thuộc về siêu dữ liệu (metadata).

### Câu 5
Hai nhân viên cùng mở một file tồn kho, mỗi người sửa một chỗ rồi cùng lưu lại. Chuyện gì thường xảy ra?

- A. File tự gộp cả hai thay đổi
- B. File báo lỗi và không cho lưu
- C. Ai lưu sau thì thay đổi của người đó được giữ, thay đổi của người kia bị mất
- D. Cả hai thay đổi đều bị mất

**Đáp án: C.** Với file thông thường, "ai lưu sau người đó thắng". DBMS tách biệt thao tác của từng người để không thay đổi nào bị mất.

### Câu 6
Trong một bảng `khach_hang`, mỗi **dòng** đại diện cho điều gì?

- A. Một khách hàng cụ thể
- B. Một thuộc tính như tên hay số điện thoại
- C. Toàn bộ database
- D. Một kiểu dữ liệu

**Đáp án: A.** Mỗi dòng là một đối tượng cụ thể; thuộc tính là **cột** (B).

## Thực hành

### Bài 1. Câu lệnh SQL đầu tiên
Database của khóa học có bảng `departments` chứa danh sách phòng ban của cửa hàng. Hãy chạy câu lệnh sau để xem toàn bộ bảng:

SELECT * FROM departments;

Câu lệnh đọc là: "lấy (`SELECT`) tất cả các cột (`*`) từ (`FROM`) bảng `departments`". Dấu chấm phẩy đánh dấu kết thúc câu lệnh. Bạn sẽ học kỹ về `SELECT` ở bài B04; lúc này, chỉ cần quan sát kết quả.

Sau khi chạy, trả lời: bảng có bao nhiêu **cột** và bao nhiêu **dòng**? Mỗi dòng là gì?

**Lời giải**

SELECT * FROM departments;

**Kết quả:**

| department_id | department_name | location |
|---|---|---|
| 1 | Ban Giám đốc | Hà Nội |
| 2 | Kinh doanh | Hà Nội |
| 3 | Kỹ thuật | TP. Hồ Chí Minh |
| 4 | Marketing | TP. Hồ Chí Minh |
| 5 | Kho vận | Đà Nẵng |
| 6 | Pháp chế | Hà Nội |

Bảng có **3 cột** (`department_id`, `department_name`, `location`) và **6 dòng**, mỗi dòng là một phòng ban.

### Bài 2. Tự viết câu lệnh
Bảng `suppliers` chứa danh sách nhà cung cấp. Dựa vào câu lệnh ở Bài 1, hãy tự viết câu lệnh xem toàn bộ bảng này, rồi cho biết nhà cung cấp nào **chưa có số điện thoại**.

Gợi ý: ô không có giá trị được hiển thị là `NULL`.

**Lời giải**

SELECT * FROM suppliers;

**Kết quả:**

| supplier_id | supplier_name | contact_name | phone | city |
|---|---|---|---|---|
| 1 | Công ty May Việt | Nguyễn Thị Hoa | 0241000001 | Hà Nội |
| 2 | Điện máy Sao Mai | Trần Văn Bình | 0281000002 | TP. Hồ Chí Minh |
| 3 | Gia dụng An Phú | Lê Văn Cường | 0236100003 | Đà Nẵng |
| 4 | Phụ kiện Tân Tiến | Phạm Thị Dung | NULL | Cần Thơ |
| 5 | Thời trang Lụa Xanh | Hoàng Thị Yến | 0234100005 | Huế |
| 6 | Linh kiện Bắc Hà | NULL | 0225100006 | Hải Phòng |

Nhà cung cấp **Phụ kiện Tân Tiến** có cột `phone` là `NULL`, tức là chưa có số điện thoại. `NULL` nghĩa là "không có giá trị", khác với số 0 hay một chuỗi rỗng; bạn sẽ tìm hiểu kỹ về `NULL` ở bài B10.