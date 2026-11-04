# Bài: basic-01

## Learn

Chị Hà bán quần áo online. Chị cùng Lan và Minh theo dõi đơn hàng trong **một Google Sheet dùng chung**. Cách này tiện: ai cũng xem được thông tin mới nhất, không phải gửi file qua lại.

Một hôm, khách gọi hỏi đơn số 7. Lan thấy ô trạng thái ghi "Đã giao", nhưng Minh nói hàng vẫn ở kho. Hóa ra một người đã đổi trạng thái khi chưa xác nhận với kho. Cả nhóm dùng chung một bảng, nhưng bảng tính tự nó không biết thế nào mới là một đơn đã giao hợp lệ.

Khi công việc lớn dần, chị Hà cần quản lý dữ liệu theo quy tắc rõ ràng: ai được đổi trạng thái, giá trị nào hợp lệ, và việc cập nhật đơn cùng tồn kho phải đi cùng nhau.

[Vẽ]
Tên: basic-01-ba-ban-file
Loại: so sánh hai cột
Bố cục: Cột trái ghi "Sửa trực tiếp trong Sheet"; cột phải ghi "Sửa qua ứng dụng". Không vẽ nhiều bản sao của Sheet.
Cột trái: Một bảng có hàng "Đơn 7 | Đã giao"; bên dưới là nhãn "Kho: chưa xác nhận giao". Mũi tên từ người dùng đi thẳng tới ô trạng thái, ô này được tô màu cảnh báo.
Cột phải: Người dùng → Ứng dụng → kiểm tra "Kho đã xác nhận?" → nếu "Chưa", dừng và giữ nguyên trạng thái trong database; nếu "Rồi", gửi yêu cầu cập nhật qua DBMS → Database.
Chú thích dưới hình: "Quy tắc kiểm tra phải được thiết kế; database không tự biết kho đã giao hay chưa."

### Database là gì

**Database** (cơ sở dữ liệu) là tập hợp dữ liệu được tổ chức để lưu trữ, tìm kiếm và cập nhật. Trong trường hợp của chị Hà, database lưu thông tin đơn hàng, khách hàng và sản phẩm theo cấu trúc xác định.

Google Sheet cũng có thể lưu những dữ liệu ấy và cho nhiều người dùng chung. Khác biệt cần chú ý ở đây không phải số bản dữ liệu, mà là **cách quản lý dữ liệu**: ứng dụng gửi yêu cầu đọc hoặc sửa tới hệ quản trị cơ sở dữ liệu (DBMS), nơi có thể áp dụng các quy tắc đã thiết lập trước khi ghi thay đổi.

Chẳng hạn, thay vì sửa trực tiếp ô trạng thái, Lan gửi yêu cầu cập nhật đơn 7 qua ứng dụng. Ứng dụng và DBMS phối hợp kiểm tra quyền của Lan, trạng thái hợp lệ và những điều kiện cần thiết rồi mới ghi. Các quy tắc nghiệp vụ cụ thể, như phải có xác nhận từ kho, cần được thiết kế trong ứng dụng hoặc database; chúng không tự xuất hiện chỉ vì dùng database.

### DBMS

**DBMS** (Database Management System, hệ quản trị cơ sở dữ liệu) là phần mềm quản lý database. Ứng dụng gửi yêu cầu đọc hoặc ghi đến DBMS; DBMS xử lý yêu cầu và trả kết quả.

DBMS giúp lưu và tìm dữ liệu, kiểm soát quyền truy cập, áp dụng các ràng buộc được khai báo và xử lý các giao dịch khi có nhiều thay đổi. Việc sao lưu, khôi phục cần được cấu hình và thực hiện phù hợp; DBMS không tự bảo đảm mọi dữ liệu đều có bản sao lưu.

Một số DBMS phổ biến:

- MySQL, PostgreSQL, SQL Server, Oracle: chạy trên máy chủ, phục vụ nhiều người cùng lúc.
- SQLite, DuckDB: chạy ngay trong một chương trình trên máy.

Trong cách nói hằng ngày, người ta hay gọi "database MySQL". Nói cho chính xác, MySQL là DBMS, còn database là dữ liệu mà MySQL quản lý.

[Vẽ]
Tên: basic-01-vai-tro-dbms
Loại: sơ đồ luồng trái sang phải
Bố cục: Ba khối theo hàng ngang: "Lan trên ứng dụng bán hàng" → "DBMS" → "Database". Dưới Database vẽ hai bảng nhỏ ghi "orders" và "products".
Mũi tên đi: Lan → ứng dụng: "Xem đơn 7"; ứng dụng → DBMS: "Yêu cầu đọc dữ liệu"; DBMS → Database: "Đọc bảng orders"; mũi tên ngược về Lan: "Trạng thái đơn 7".
Nhấn mạnh: DBMS là phần mềm nhận và xử lý yêu cầu; database là dữ liệu được quản lý. Không vẽ Lan hoặc ứng dụng sửa trực tiếp ô dữ liệu.

### SQL

**SQL** (Structured Query Language) là ngôn ngữ để viết những yêu cầu gửi đến DBMS. Khi khách gọi hỏi đơn số 7, Lan không mở file ra dò từng dòng. Cô gửi đến DBMS câu sau:

SELECT order_id, status
FROM orders
WHERE order_id = 7

> Câu này hỏi: trong `orders`, nơi lưu các đơn hàng, cho xem mã đơn và trạng thái của đơn số 7.

Câu lệnh chỉ nói muốn lấy gì, không nói lấy bằng cách nào. Đơn 7 nằm ở đâu trên đĩa, đọc nó ra sao là việc của DBMS. Minh gõ đúng câu đó cũng nhận đúng kết quả đó, vì cả hai cùng hỏi một database.

Việc sửa dữ liệu, như đổi trạng thái đơn 7 thành "Đã giao", cũng được viết bằng SQL. Hầu hết DBMS đều hiểu SQL, nên học một lần là dùng được ở nhiều nơi. Cách viết từng câu lệnh sẽ học từ các bài sau.

### Khi nào cần database thay vì bảng tính?

Google Sheet rất hữu ích khi nhóm nhỏ cần cùng xem và sửa một bảng. Nó cũng có phân quyền, xác thực dữ liệu và lịch sử phiên bản. Không cần chuyển sang database chỉ vì có thêm người cùng làm.

Khi dữ liệu gồm nhiều loại có liên hệ với nhau, như đơn hàng, sản phẩm và tồn kho, hệ thống có thể cần những khả năng chặt chẽ hơn:

- **Cấu trúc và ràng buộc**: quy định kiểu dữ liệu, buộc mã đơn không trùng hoặc số tiền không âm.
- **Truy vấn**: tìm và kết hợp dữ liệu từ nhiều bảng bằng SQL.
- **Giao dịch**: gom các thay đổi liên quan thành một việc; nếu một bước lỗi, có thể hủy cả nhóm thay đổi.
- **Quyền truy cập**: cấp quyền theo vai trò cho ứng dụng và người dùng, tùy cách hệ thống được thiết kế.

Ví dụ, khi ghi nhận đơn 7 được bán, hệ thống cần vừa tạo đơn vừa cập nhật tồn kho. Nếu chỉ làm được một nửa, số liệu sẽ sai. Một giao dịch trong database giúp hai thay đổi cùng thành công hoặc cùng bị hủy.

[Vẽ]
Tên: basic-01-xep-luot
Loại: sơ đồ hai nhánh của một giao dịch
Bố cục: Khối đầu "Bắt đầu giao dịch" → hai bước liên tiếp "Tạo đơn 7" → "Trừ 1 sản phẩm khỏi tồn kho" → nút quyết định "Cả hai bước thành công?".
Nhánh Có: "Lưu cả hai thay đổi" → kết quả "Có đơn 7; tồn kho giảm 1" (màu xanh).
Nhánh Không: "Hủy cả hai thay đổi" → kết quả "Không có đơn 7 mới; tồn kho giữ nguyên" (màu cảnh báo).
Nhấn mạnh: không có kết quả "đã tạo đơn nhưng tồn kho chưa giảm".

Database không tự hiểu quy trình bán hàng của chị Hà. Nhóm cần định nghĩa quy tắc nào đặt trong ứng dụng, quy tắc nào đặt thành ràng buộc trong database. Nếu chỉ chuyển dữ liệu từ Sheet sang database mà không thiết kế các quy tắc đó, lỗi nhập liệu vẫn có thể xảy ra.

### Tóm tắt

- **Database** là tập hợp dữ liệu được tổ chức để lưu trữ, tìm kiếm và cập nhật.
- **DBMS** là phần mềm quản lý database, như MySQL, PostgreSQL và DuckDB.
- **SQL** là ngôn ngữ dùng để gửi yêu cầu tới DBMS, chẳng hạn hỏi trạng thái đơn 7.
- **Bảng tính dùng chung vẫn hữu ích.** Khi cần ràng buộc dữ liệu, truy vấn nhiều bảng và giao dịch gồm nhiều bước, database có thể phù hợp hơn. Quy tắc nghiệp vụ vẫn phải được thiết kế rõ ràng.

Chị Hà không cần bỏ Google Sheet chỉ vì nhóm có ba người. Khi quy trình đòi hỏi đơn hàng và tồn kho luôn khớp nhau, chị mới có lý do cụ thể để cân nhắc database. Bài sau sẽ xem dữ liệu trong database được sắp xếp ra sao.

## Quiz

### Câu 1: Tình huống đơn 7 cho thấy điều gì?

- [ ] Dùng chung Google Sheet sẽ tạo ra nhiều bản dữ liệu
  Vì: Cả nhóm đang dùng chung một bảng.
- [x] Dùng chung bảng chưa bảo đảm trạng thái đơn phản ánh đúng quy trình
  Vì: Ô trạng thái có thể bị đổi trước khi kho xác nhận giao hàng.
- [ ] Muốn tránh lỗi chỉ cần chuyển bảng tính sang database
  Vì: Database không tự biết khi nào kho đã xác nhận; quy tắc đó phải được thiết kế.

Gợi ý: Cả nhóm có một bảng, nhưng đơn 7 vẫn bị ghi sai trạng thái.

### Câu 2: Nhận định nào đúng về Google Sheet và database?

- [x] Google Sheet có thể dùng chung và có các kiểm soát; database phù hợp hơn khi cần ràng buộc và giao dịch phức tạp
  Vì: Khác biệt không phải ở việc có một hay nhiều bản, mà ở nhu cầu quản lý dữ liệu của hệ thống.
- [ ] Database chỉ có một bản dữ liệu, còn Google Sheet có nhiều bản
  Vì: Google Sheet dùng chung cũng là một bảng chung.
- [ ] Database luôn nằm trên cloud, còn Google Sheet thì không
  Vì: Google Sheet cũng nằm trên cloud, và database có thể chạy ngay trên máy, như DuckDB.

### Câu 3: MySQL là gì?

- [ ] Một database
  Vì: Người ta hay nói vậy, nhưng database là dữ liệu; MySQL là phần mềm quản lý dữ liệu đó.
- [x] Một DBMS
  Vì: MySQL là phần mềm đứng giữa người dùng và dữ liệu, nhận yêu cầu và xử lý chúng.
- [ ] Một ngôn ngữ truy vấn
  Vì: Ngôn ngữ là SQL; MySQL là phần mềm hiểu và chạy SQL.

### Câu 4: Câu SQL Lan gửi để hỏi đơn 7 nói điều gì?

SELECT order_id, status
FROM orders
WHERE order_id = 7

- [ ] Cách DBMS phải tìm đơn 7 trên đĩa
  Vì: SQL không nói cách tìm; việc đó DBMS tự lo.
- [ ] Đổi trạng thái đơn 7 thành "Đã giao"
  Vì: Câu này chỉ đọc dữ liệu, không sửa gì.
- [x] Muốn xem mã đơn và trạng thái của đơn 7
  Vì: SQL chỉ nói muốn lấy gì; DBMS tự tìm và trả kết quả.

### Câu 5: Lan và Minh cùng sửa đơn 7 một lúc. Database xử lý khác file ở điểm nào?

- [x] DBMS xếp lượt hai thay đổi, và mọi người thấy cùng một kết quả cuối
  Vì: Thay đổi này xong mới tới thay đổi kia, nên chỉ có một trạng thái cho đơn 7.
- [ ] Cả hai sửa song song, mỗi người giữ một kết quả
  Vì: Đó chính là chuyện xảy ra với các bản file.
- [ ] Database khóa đơn 7 lại, không ai sửa được nữa
  Vì: DBMS chỉ cho từng thay đổi chờ lượt, không cấm sửa.