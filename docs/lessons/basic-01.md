# Lesson: basic-01  
## Learn

### Khi thông tin ngày càng nhiều


Mỗi ngày, chúng ta phải nhớ rất nhiều thông tin: việc cần làm, lịch hẹn, số điện thoại, đơn hàng, chi tiêu hoặc thông tin khách hàng. Khi thông tin còn ít, bạn có thể nhớ chúng, ghi vào sổ hoặc lưu trong một tệp trên điện thoại.

[Vẽ]  
Loại: tình huống đời sống  
Nội dung: Một người có ba nguồn thông tin rời rạc: giấy ghi chú “Họp lúc 9h”, ứng dụng ghi chú có danh sách việc cần làm, và một tệp trên máy tính có tên khách hàng. Một vài ghi chú bị che khuất hoặc lặp lại.  
Dữ liệu: minh họa chung, không cần dữ liệu thật  
Nhấn mạnh: thông tin nằm ở nhiều nơi và người dùng phải tự nhớ nơi cần tìm.  
Thông điệp: Khi thông tin ít, cách lưu đơn giản vẫn có thể hoạt động.

Vấn đề xuất hiện khi thông tin ngày càng nhiều và thay đổi thường xuyên. Bạn muốn tìm một việc đã ghi từ tuần trước, sửa số điện thoại của một khách hàng, hoặc xem tất cả đơn hàng của một người. Nếu dữ liệu nằm trong nhiều tệp hoặc nhiều ghi chú, việc tìm kiếm trở nên chậm, dễ nhầm và dễ bỏ sót.

[Vẽ]  
Loại: trước/sau — dữ liệu tăng lên  
Nội dung: Bên trái là vài ghi chú đơn giản, dễ nhìn. Bên phải là rất nhiều tệp, ghi chú và bảng tính có tên gần giống nhau; một người đang tìm kiếm với vẻ bối rối. Đánh dấu một thông tin khách hàng xuất hiện ở ba nơi khác nhau, trong đó một nơi đã cũ.  
Dữ liệu: minh họa chung, không cần dữ liệu thật  
Nhấn mạnh: cùng một thông tin bị lặp lại và không còn giống nhau ở mọi nơi.  
Thông điệp: Khi dữ liệu lớn lên, lưu trữ rời rạc khiến việc tìm và cập nhật trở nên khó khăn.

### Database là gì

Ta không chỉ cần một nơi để **cất** thông tin. Ta cần một cách để thông tin được tổ chức, có thể tìm nhanh, cập nhật đúng và sử dụng lâu dài. Đây là vấn đề mà **database** — cơ sở dữ liệu — được tạo ra để giải quyết.

Database là một tập hợp dữ liệu được tổ chức để máy tính có thể lưu trữ, tìm kiếm và lấy lại dữ liệu nhanh chóng. Ví dụ, một cửa hàng có thể dùng database để quản lý khách hàng, sản phẩm, đơn hàng và thanh toán.

[Vẽ]  
Loại: chuyển đổi từ vấn đề sang giải pháp  
Nội dung: Bên trái là nhiều tệp và ghi chú rời rạc. Một mũi tên ở giữa ghi “Tổ chức dữ liệu”. Bên phải là một khối lớn có nhãn “Database”, bên trong có các nhóm dữ liệu: “Khách hàng”, “Đơn hàng”, “Sản phẩm”, “Thanh toán”.  
Dữ liệu: minh họa chung, không cần dữ liệu thật  
Nhấn mạnh: Dữ liệu không biến mất; chúng được sắp xếp lại thành một hệ thống.  
Thông điệp: Database biến dữ liệu rời rạc thành dữ liệu có tổ chức.

### Cấu trúc: schema và metadata

Một tệp thông thường có thể có cấu trúc mà con người dễ đọc, chẳng hạn danh sách việc cần làm. Tuy nhiên, database có cấu trúc rõ ràng để máy tính có thể hiểu, kiểm tra và xử lý dữ liệu một cách nhất quán.

Cấu trúc này giúp database biết mỗi thông tin có ý nghĩa gì, dữ liệu nào được phép lưu và các phần dữ liệu liên quan với nhau như thế nào. Cách mô tả tổ chức dữ liệu được gọi là **schema**. Thông tin mô tả cấu trúc hoặc đặc điểm của dữ liệu được gọi là **metadata**.

[Vẽ]  
Loại: đối chiếu  
Nội dung: Chia hình thành hai bên. Bên trái là tệp “Việc cần làm.txt” với các dòng viết tự do, một số dòng có ngày tháng, một số không. Bên phải là “Database” với các nhãn cấu trúc cố định: “Tên việc”, “Hạn hoàn thành”, “Trạng thái”, “Người phụ trách”.  
Dữ liệu: minh họa chung, không cần dữ liệu thật  
Nhấn mạnh: Tệp thường cho phép ghi tự do; database dùng cấu trúc đã được xác định.  
Thông điệp: Database dùng cấu trúc để máy tính lưu và xử lý dữ liệu một cách đáng tin cậy.

### DBMS

Database không tự quản lý chính nó. Phần mềm tạo, lưu, tìm kiếm và kiểm soát dữ liệu trong database được gọi là **Database Management System**, viết tắt là **DBMS**.

Bạn có thể hình dung DBMS như người quản lý kho. Database là kho chứa dữ liệu; DBMS biết dữ liệu được lưu ở đâu, kiểm tra ai được phép dùng và tìm đúng thông tin khi có yêu cầu.

MySQL, PostgreSQL, SQLite và DuckDB đều là các DBMS.

[Vẽ]  
Loại: sơ đồ vai trò  
Nội dung: Ba thành phần: người dùng ở bên trái, “DBMS” ở giữa và “Database” ở bên phải. Người dùng gửi yêu cầu đến DBMS; DBMS đọc hoặc cập nhật dữ liệu trong database rồi trả kết quả lại cho người dùng.  
Dữ liệu: minh họa chung, không cần dữ liệu thật  
Nhấn mạnh: Người dùng không làm việc trực tiếp với dữ liệu được lưu bên trong.  
Thông điệp: DBMS là cầu nối giữa người dùng và database.

### DBMS giúp gì

DBMS giúp dữ liệu hữu ích hơn một tệp thông thường theo nhiều cách. Nó giúp tìm dữ liệu nhanh, cho phép truy cập từ nhiều thiết bị, kiểm soát ai được xem hoặc sửa dữ liệu, và hỗ trợ sao lưu để có thể khôi phục khi có sự cố.

Một lợi ích quan trọng khác là **tính nhất quán của dữ liệu**. Bạn có thể đặt quy tắc, chẳng hạn một đơn hàng phải có mã đơn hàng riêng hoặc một khoản thanh toán phải gắn với một đơn hàng có thật. DBMS kiểm tra các quy tắc đó khi dữ liệu được thêm hoặc sửa.

[Vẽ]  
Loại: kiểm tra dữ liệu  
Nội dung: Một người cố nhập đơn hàng có “Mã khách hàng: 999”, nhưng danh sách khách hàng không có mã 999. DBMS hiển thị dấu cảnh báo và không cho lưu. Bên cạnh là một đơn hàng có mã khách hợp lệ, được đánh dấu đúng.  
Dữ liệu: minh họa chung, không cần dữ liệu thật  
Nhấn mạnh: DBMS kiểm tra quy tắc trước khi chấp nhận dữ liệu.  
Thông điệp: Quy tắc giúp database tránh lưu dữ liệu sai hoặc không nhất quán.

Database cũng phù hợp khi nhiều người cùng làm việc với dữ liệu. Với tệp thông thường, hai người cùng sửa một nội dung có thể vô tình ghi đè thay đổi của nhau. DBMS có cơ chế để quản lý các cập nhật đồng thời và giảm rủi ro mất dữ liệu.

### SQL

Để yêu cầu DBMS làm việc với database, chúng ta thường dùng **SQL**. SQL là một ngôn ngữ để yêu cầu dữ liệu, ví dụ yêu cầu xem danh sách khách hàng hoặc tìm những đơn hàng chưa thanh toán.

```sql
SELECT name
FROM customers
```

> Đây là một ví dụ về SQL. Nó yêu cầu DBMS lấy cột `name` từ dữ liệu khách hàng. Bạn chưa cần hiểu hay tự viết câu lệnh này ở bài học này.

[Vẽ]  
Loại: luồng các bước  
Nội dung: Bước 1: Người dùng hỏi “Cho tôi tên khách hàng”. Bước 2: SQL biểu diễn yêu cầu bằng `SELECT name FROM customers`. Bước 3: DBMS tìm trong database. Bước 4: Danh sách tên được trả về cho người dùng.  
Dữ liệu: minh họa chung, không cần dữ liệu thật  
Nhấn mạnh: SQL là yêu cầu; DBMS xử lý yêu cầu; database là nơi dữ liệu được lưu.  
Thông điệp: SQL giúp người dùng yêu cầu dữ liệu mà không phải tự tìm trong các tệp.

### Tóm tắt

Hãy nhớ ba vai trò khác nhau:

- **Database** là nơi dữ liệu được tổ chức và lưu trữ.  
- **DBMS** là phần mềm quản lý database.  
- **SQL** là ngôn ngữ dùng để yêu cầu và làm việc với dữ liệu.  

Ở bài tiếp theo, bạn sẽ xem database quan hệ tổ chức dữ liệu thành bảng như thế nào.

## Quiz

### Question 1: Vấn đề nào thường xảy ra khi thông tin được lưu trong quá nhiều tệp và ghi chú rời rạc?
- [ ] Máy tính không thể mở tệp nữa
  Why: Máy tính vẫn có thể mở tệp, nhưng việc tìm, đối chiếu và cập nhật thông tin trở nên khó khăn.
- [x] Thông tin dễ bị lặp, khó tìm và có thể không còn giống nhau ở mọi nơi
  Why: Một thông tin có thể được lưu ở nhiều chỗ; khi chỉ một chỗ được cập nhật, các chỗ khác trở nên lỗi thời.
- [ ] Mọi thông tin tự động được biến thành database
  Why: Tệp thông thường không tự trở thành database chỉ vì chứa dữ liệu.
Hint: Nghĩ về việc một khách hàng đổi số điện thoại nhưng số cũ vẫn nằm trong một tệp khác.

### Question 2: Database khác với một tệp thông thường chủ yếu ở điểm nào?
- [ ] Database chỉ lưu được chữ, còn tệp lưu được mọi loại dữ liệu
  Why: Database có thể lưu nhiều kiểu dữ liệu khác nhau, không chỉ chữ.
- [x] Database có cấu trúc để máy tính lưu, tìm kiếm và xử lý dữ liệu một cách có tổ chức
  Why: Database dùng cấu trúc rõ ràng để quản lý dữ liệu hiệu quả và nhất quán.
- [ ] Database không thể cập nhật sau khi tạo
  Why: Cập nhật dữ liệu là một chức năng quan trọng của database.
Hint: Hãy so sánh danh sách viết tự do với dữ liệu có các trường được xác định trước.

### Question 3: DBMS là gì?
- [ ] Một loại dữ liệu được lưu trong database
  Why: DBMS không phải dữ liệu; nó là phần mềm làm việc với dữ liệu.
- [x] Phần mềm tạo, quản lý và kiểm soát dữ liệu trong database
  Why: DBMS làm trung gian giữa người dùng và database, đồng thời xử lý việc lưu, tìm và bảo vệ dữ liệu.
- [ ] Một tên khác của SQL
  Why: SQL là ngôn ngữ gửi yêu cầu; DBMS là phần mềm nhận và xử lý yêu cầu đó.
Hint: Hãy nhớ hình “người dùng → DBMS → database”.

### Question 4: Lợi ích nào của DBMS giúp tránh dữ liệu sai hoặc không nhất quán?
- [ ] Chỉ cho phép lưu dữ liệu trên giấy
  Why: DBMS quản lý dữ liệu điện tử.
- [ ] Bắt người dùng nhớ toàn bộ dữ liệu
  Why: Database được tạo ra để không phải phụ thuộc vào trí nhớ của người dùng.
- [x] Kiểm tra các quy tắc và ràng buộc khi dữ liệu được thêm hoặc sửa
  Why: DBMS có thể áp dụng các quy tắc để ngăn dữ liệu không hợp lệ được lưu.
Hint: Hãy nghĩ đến trường hợp một đơn hàng dùng mã khách hàng không tồn tại.

### Question 5: Câu nào ghép đúng khái niệm với vai trò?
- [ ] SQL lưu dữ liệu, database quản lý dữ liệu, DBMS là ngôn ngữ
  Why: Ba vai trò này đã bị đảo ngược.
- [x] Database lưu dữ liệu, DBMS quản lý dữ liệu, SQL gửi yêu cầu về dữ liệu
  Why: Ba thành phần phối hợp để người dùng có thể làm việc với dữ liệu.
- [ ] Database và DBMS luôn là cùng một thứ
  Why: Database là dữ liệu có tổ chức; DBMS là phần mềm quản lý dữ liệu đó.
Hint: Đặt ba khái niệm vào sơ đồ: người dùng → DBMS → database.