# Bài: basic-01

## Learn

Chị Hà bán quần áo online. Lúc đầu chị ghi mọi đơn hàng vào một file Excel trên máy mình. Khi đơn nhiều lên, chị thuê thêm Lan và Minh, và mỗi người giữ một bản của file để làm việc.

Một hôm, khách gọi hỏi đơn số 105. Bản của Lan ghi "Đã giao", bản của Minh ghi "Chưa giao", còn số điện thoại của khách ở hai bản cũng khác nhau. Cả ba người đều đã nhập đúng những gì mình biết, nhưng không ai nói được bản nào mới là thật.

Vấn đề không nằm ở Excel hay ở người nhập. Vấn đề là có nhiều bản dữ liệu, mỗi bản được sửa riêng. Dữ liệu cần được cất ở một chỗ để mọi người cùng làm mà không lệch nhau.

[Vẽ]
Loại: before / after
Nội dung: Ba bản của cùng một file đơn hàng, của chị Hà, Lan và Minh. Cùng đơn 105 nhưng ở mỗi bản trạng thái và số điện thoại khác nhau: "Đã giao", "Chưa giao", "Đang đóng gói".
Dữ liệu: không dùng dữ liệu thật
Nhấn mạnh: ô trạng thái của đơn 105 ở ba bản, tô cùng một màu để thấy chúng mâu thuẫn; không cần vẽ thêm chi tiết khác của file
Thông điệp: Nhiều bản của cùng dữ liệu, mỗi bản sửa riêng, sớm muộn sẽ lệch nhau.
Tên: basic-01-ba-ban-file

### Database là gì

**Database** (cơ sở dữ liệu) là một tập hợp dữ liệu được tổ chức theo cấu trúc định sẵn, lưu ở một nơi, để nhiều người và nhiều chương trình cùng đọc và ghi.

Định nghĩa này có ba ý. Có tổ chức: mỗi đơn hàng được ghi theo cùng một khuôn, cùng những thông tin như nhau. Lưu ở một nơi: chỉ có một bản dữ liệu, nên chỉ có một câu trả lời cho câu hỏi "đơn 105 đã giao chưa". Dùng chung: Lan, Minh, chị Hà và cả trang web bán hàng đều làm việc trên cùng bản đó.

File Excel cũng chứa dữ liệu, nhưng nó là một tài liệu: ai mở thì người đó giữ, sao chép ra thì thành nhiều bản. Database không được mở ra như một tài liệu. Người dùng gửi yêu cầu đến nó, như "cho tôi xem đơn 105" hay "đổi trạng thái đơn 105 thành Đã giao", và nhận lại kết quả.

### DBMS

**DBMS** (Database Management System, hệ quản trị cơ sở dữ liệu) là phần mềm đứng giữa người dùng và dữ liệu. Không ai chạm thẳng vào dữ liệu; mọi yêu cầu đọc hay ghi đều đi qua DBMS.

Việc của DBMS gồm lưu dữ liệu xuống đĩa, tìm dữ liệu khi được hỏi, kiểm tra ai được xem hay sửa gì, xếp lượt khi nhiều người cùng ghi, và sao lưu để khôi phục khi có sự cố.

Một số DBMS phổ biến:

- MySQL, PostgreSQL, SQL Server, Oracle: chạy trên máy chủ, phục vụ nhiều người cùng lúc.
- SQLite, DuckDB: chạy ngay trong một chương trình trên máy. Ứng dụng này dùng DuckDB.

Trong cách nói hằng ngày, người ta hay gọi "database MySQL". Nói cho chính xác, MySQL là DBMS, còn database là dữ liệu mà MySQL quản lý.

[Vẽ]
Loại: roles
Nội dung: Chị Hà, Lan, Minh và trang web bán hàng ở bên trái, mỗi bên gửi một yêu cầu. Tất cả yêu cầu đi vào một khối "DBMS" ở giữa. Bên phải là một khối "Database" duy nhất, chỉ DBMS nối được tới nó.
Dữ liệu: không dùng dữ liệu thật
Nhấn mạnh: mọi mũi tên đều đi qua DBMS, không mũi tên nào đi thẳng vào Database
Thông điệp: Mọi yêu cầu đều đi qua DBMS; không ai chạm thẳng vào dữ liệu.
Tên: basic-01-vai-tro-dbms

### SQL

**SQL** (Structured Query Language) là ngôn ngữ để gửi yêu cầu đến DBMS. Bạn viết ra mình muốn dữ liệu gì, DBMS tự tìm cách lấy dữ liệu đó.

```sql
SELECT name, city
FROM customers
WHERE city = 'Hanoi'
```

> Đọc gần như một câu tiếng Anh: lấy tên và thành phố của những khách hàng ở Hà Nội.

Hầu hết DBMS đều hiểu SQL, nên học một lần là dùng được ở nhiều nơi; giữa các DBMS chỉ có vài khác biệt nhỏ. Ở bài này bạn chỉ cần nhận ra SQL là gì. Cách viết từng câu lệnh sẽ học từ các bài sau.

### Vì sao không dùng file

Với vài chục dòng ghi chép của một người, file là đủ. Khi dữ liệu lớn lên và nhiều người cùng dùng, database cho những thứ file không cho được:

- **Tìm nhanh**: tìm một đơn trong hàng triệu đơn mà không phải đọc hết từ đầu.
- **Phân quyền**: nhân viên kho xem được đơn hàng nhưng không xem được doanh thu.
- **Nhiều người cùng ghi**: DBMS xếp lượt các thay đổi, nên không ai ghi đè lên người khác.
- **Giữ dữ liệu đúng**: có thể đặt luật như "số tiền không được âm", và DBMS từ chối mọi thay đổi vi phạm luật.
- **Sao lưu và khôi phục**: khi máy hỏng hay xóa nhầm, dữ liệu lấy lại được.

Quay lại đơn 105. Nếu Lan và Minh cùng sửa đơn này một lúc, với file thì mỗi người giữ một kết quả. Với database, DBMS cho thay đổi của người này xong trước rồi mới tới người kia, và mọi người đều thấy cùng một kết quả cuối.

[Vẽ]
Loại: flow
Nội dung: Lan gửi "Đơn 105: Đã giao" và Minh gửi "Đơn 105: Đã hủy" cùng lúc vào DBMS. DBMS xếp hai yêu cầu thành hàng, thứ tự 1 rồi 2. Database chỉ có một đơn 105 với một trạng thái cuối, và cả Lan lẫn Minh đều nhìn thấy trạng thái đó.
Dữ liệu: không dùng dữ liệu thật
Nhấn mạnh: hai yêu cầu đến cùng lúc nhưng được đánh số 1 và 2; chỉ có một ô trạng thái ở cuối
Thông điệp: Nhiều người cùng ghi, DBMS xếp lượt, mọi người thấy cùng một kết quả.
Tên: basic-01-xep-luot

Giờ chị Hà, Lan và Minh cùng làm việc trên một database. Khách gọi hỏi đơn 105, ai trả lời cũng ra một đáp án. Câu hỏi tiếp theo là bên trong database, dữ liệu được sắp xếp ra sao. Bài sau sẽ trả lời câu đó.

## Quiz

### Câu 1: Vấn đề thật sự ở cửa hàng chị Hà là gì?

- [ ] File Excel không chứa nổi nhiều đơn hàng
  Vì: Excel chứa được hàng nghìn đơn; vấn đề không nằm ở dung lượng.
- [ ] Lan và Minh nhập sai dữ liệu
  Vì: Dù cả hai nhập đúng, mỗi người sửa bản của mình nên các bản vẫn lệch nhau.
- [x] Có nhiều bản của cùng dữ liệu, mỗi bản được sửa riêng
  Vì: Khi có nhiều bản, không có bản nào là "bản thật", nên các bản sớm muộn sẽ mâu thuẫn.

Gợi ý: Nghĩ xem vì sao cả ba người đều nhập đúng mà vẫn ra ba đáp án.

### Câu 2: Điểm khác cốt lõi giữa database và một file Excel là gì?

- [x] Database là một nơi lưu chung; mọi người gửi yêu cầu đến nó thay vì mỗi người giữ một bản
  Vì: Chỉ có một bản dữ liệu, nên chỉ có một câu trả lời cho mỗi câu hỏi.
- [ ] Database luôn nằm trên cloud, còn file nằm trên máy
  Vì: Database có thể chạy ngay trên máy tính, như SQLite hay DuckDB.
- [ ] Database không chứa số liệu như Excel
  Vì: Database chứa đủ loại dữ liệu: chữ, số, ngày tháng.

### Câu 3: MySQL là gì?

- [ ] Một database
  Vì: Người ta hay nói vậy, nhưng database là dữ liệu; MySQL là phần mềm quản lý dữ liệu đó.
- [x] Một DBMS
  Vì: MySQL là phần mềm đứng giữa người dùng và dữ liệu, nhận yêu cầu và xử lý chúng.
- [ ] Một ngôn ngữ truy vấn
  Vì: Ngôn ngữ là SQL; MySQL là phần mềm hiểu và chạy SQL.

### Câu 4: Lan và Minh cùng sửa đơn 105 một lúc. Database xử lý khác file ở điểm nào?

- [ ] Cả hai sửa song song, mỗi người giữ một kết quả
  Vì: Đó chính là chuyện xảy ra với các bản file.
- [ ] Database khóa đơn 105 lại, không ai sửa được nữa
  Vì: DBMS chỉ cho từng thay đổi chờ lượt, không cấm sửa.
- [x] DBMS xếp lượt hai thay đổi, và mọi người thấy cùng một kết quả cuối
  Vì: Thay đổi này xong mới tới thay đổi kia, nên chỉ có một trạng thái cho đơn 105.