# Plan 051: Giữ giao diện Practice nhất quán

Approved: yêu cầu triển khai và commit trực tiếp của người dùng, 2026-11-11.

1. Bỏ state và điều khiển chuyển Đề bài / Viết SQL; giữ đề/schema/editor trong cùng bố cục responsive.
2. Dùng `PracticeStatusIcon` cho các trạng thái chấm và hoàn thành; CSS giới hạn trong Practice, không thay màu/ngữ nghĩa của dữ liệu.
3. Giữ editor, đối chiếu và theo dấu dòng đã duyệt. Bổ sung kiểm thử cấu trúc và kiểm tra bài Tồn kho trên UI.
   Cập nhật 2026-11-12: bỏ hàng tab/bộ đếm, dành thêm chiều cao cho editor, thu nhỏ Format SQL ở góc phải; xác minh Tiếp tục và khôi phục bài chưa làm.
   Theo yêu cầu tiếp theo: tăng phần editor/kết quả lên khoảng 70% chiều ngang desktop, giữ đề/schema tối thiểu 320px và giảm font SQL còn 15px (mobile 13.5px).
   Lần chỉnh tiếp theo: thêm divider dọc có pointer capture, điều khiển bàn phím và lưu độ rộng; chuyển Output mẫu vào đề bài, gộp header output thực tế, bỏ summary/tab so sánh và nhãn phím tắt. Thu gọn dropdown completion về màu trung tính, ẩn gutter gập dòng. Xác minh kéo, lưu cấu hình, vị trí output trên desktop/mobile và giữ thao tác chạy/chấm/undo.
   Lần chỉnh thanh công cụ/chủ đề: đưa icon Format SQL và PostgreSQL ra thanh tiêu đề bài tập; giữ command và undo bằng extension CodeMirror gắn controls vào container ngoài editor. Tiêu đề chủ đề có native select, chỉ liệt kê bài published có exercises theo chương trong cùng course; kiểm tra điều hướng, quiz gate và không nhân đôi controls khi đổi chủ đề.
   Lần tinh chỉnh dropdown/results: thay select bằng popover có search không dấu, nhóm chương và hỗ trợ bàn phím/focus; dùng bảng SQL gọn với cột # nhỏ như Sandbox. Chuyển chrome của editor, kết quả và trình xem các bước sang tiếng Anh; giữ nội dung bài học bằng tiếng Việt. Kiểm tra tìm kiếm, trạng thái không có kết quả, Escape/focus, chọn chủ đề, bố cục sáng/tối/mobile, SQL runner, format/undo và trace.
   Tinh chỉnh riêng search theo phản hồi: tăng độ ưu tiên CSS đúng phạm vi để bỏ focus ring toàn cục và hình pill của input; dùng hàng tìm kiếm phẳng, kiểm tra ảnh sáng/tối/mobile bằng case chủ đề hiện có.
   Chuẩn hóa riêng feedback correct của SQL thành “Matches expected output.” cạnh PASS; giữ quyết định đúng/sai từ server, kiểm tra nộp lại và phản hồi chấm muộn.
   Ngoại lệ Results trước commit theo yêu cầu “khoan đã”: bảo đảm flex/scroll bị giới hạn chiều cao, thêm Rows per page 25/50/100/All returned và phân trang; thêm Expand results/Restore editor/Escape giữ SQL. Kiểm tra bảng dài/rộng, Expected output unavailable, báo truncated và mobile; chưa thực hiện commit đang tạm dừng.
4. Chạy make check, build và kiểm thử trình duyệt; xem ảnh sáng/tối/mobile; review Bugs, Security, Compliance theo REVIEW.md.
5. Ghi bằng chứng rồi commit phần Practice/editor và spec liên quan; không gộp thay đổi backend, nội dung khóa học hoặc tiến độ đang làm dở.

## Rủi ro

CSS cũ có thể ghi đè theme hoặc làm vùng editor bị ẩn sau khi bỏ chế độ xem. Xác minh cả desktop/mobile và lịch sử undo. Icon phải có nhãn trạng thái bên cạnh; không suy ra đúng/sai từ dữ liệu mock hoặc từ một phần output.

## Nguồn chuẩn

`spec.md` là nguồn quyết định bố cục; nhận xét mã ở stylesheet và kiểm thử hợp đồng trỏ về spec này để các lần chỉnh sau không tự tạo lại tab hoặc emoji trạng thái.
