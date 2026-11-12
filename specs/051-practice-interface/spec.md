# Spec 051: Practice/editor — giao diện đã chốt

Status: Approved UI baseline · Updated: 2026-11-12.

Người dùng đã chốt giao diện bằng “Perfect. Cập nhật spec và commit không thay đổi giao diện này nữa”. Sau đó yêu cầu “khoan đã” để sửa riêng Results. Bước commit đang tạm dừng; bổ sung Results dưới đây là ngoại lệ được yêu cầu trực tiếp, không phải một lần redesign.

## Quyết định hiện hành

- Dùng theme, nền đặc, typography, viền nhẹ và khoảng cách hiện tại. Không thay palette, font, bố cục hay hiệu ứng theo sở thích của agent; không glassmorphism, blur hoặc emoji trạng thái.
- Desktop có đề bài/schema/Expected output bên trái và SQL editor/Results bên phải. Mặc định cột trái 30%, tối thiểu 280px; divider kéo ngang được, hỗ trợ phím trái/phải/Home/End và nhớ độ rộng qua reload/chuyển bài.
- Editor mặc định chiếm 60% chiều cao workbench; divider giữa editor và Results kéo được. Results giữ tối thiểu 200px. Mobile xếp cùng trang, đề/schema cuộn riêng; không có tab Đề bài / Viết SQL hoặc tab Schema.
- Không hiển thị hàng tên các bài tập và bộ đếm Đã xong. Hiện một bài, khôi phục bài chưa làm, chỉ mở bài tiếp theo sau khi chấm đúng. Không đổi quy tắc quiz gate hoặc dữ liệu tiến độ để phục vụ hình thức.
- Tiêu đề chủ đề mở dropdown theo chương, chỉ có bài published có thực hành trong cấp độ hiện tại. Search topics là hàng phẳng, icon nhỏ, không pill hoặc focus ring bao riêng input; đường phân cách thể hiện focus. Tìm không dấu, có dấu chọn bài hiện tại, ArrowUp/ArrowDown/Enter/Escape; đóng khi rời focus hoặc bấm ngoài.
- PostgreSQL và icon Format SQL ở góc phải thanh tiêu đề bài tập, bên ngoài vùng nhập SQL. Icon có tooltip/accessible name. Alt+Shift+F định dạng PostgreSQL, từ khóa viết hoa, thụt lề 2 dấu cách; bảo toàn literal/comment, undo và câu SQL chưa hoàn chỉnh khi formatter từ chối.
- SQL dùng JetBrains Mono, cỡ 15px desktop / 13.5px mobile. Phân biệt keyword, function, table, column, string và number theo theme đã duyệt. Gợi ý code trung tính, icon đơn sắc, chỉ có bảng/cột được phép, kiểu dữ liệu và alias; không thêm màu trang trí.
- Tab nhận gợi ý hoặc thụt lề; Shift+Tab lùi lề; Ctrl/Command+Enter chạy SQL; Escape rồi Tab rời editor. Không hiện dòng hướng dẫn phím tắt hoặc mũi tên gập dòng.
- Chrome quanh editor dùng tiếng Anh: Run SQL, Submit, Next/View summary, View steps, Results, Expected output, row/rows. Tên chủ đề, đề bài, hints, đáp án và nội dung dạy học giữ tiếng Việt; điều khiển của bài lựa chọn/ghép cặp giữ tiếng Việt.
- PASS nằm cạnh editor, kèm đúng câu “Matches expected output.” khi server trả verdict correct. Không suy ra PASS từ preview hoặc mở modal khi chấm đúng. Trạng thái dùng SVG nét mảnh cùng nhãn chữ; phản hồi chấm muộn không hoàn thành SQL đã bị sửa.
- Expected output luôn ở phần đề bài. Dưới editor chỉ có Results, không lặp bảng mong đợi, không tab so sánh hoặc dòng thống kê khớp/số cột. Bảng theo kiểu Sandbox: font SQL, viền mảnh, header nhỏ, cột # rộng 34px / chữ 10px; chỉ dùng màu nhẹ để báo Extra/Missing/Out of order. NULL, duplicate và thứ tự vẫn được so sánh đúng; preview không thay chấm server.
- Sau khi sửa SQL, Results cũ có nhãn stale. View steps chạy đúng dataset của bài, cho theo dấu dòng và lý do bị loại; UI/nhãn engine dùng tiếng Anh, tôn trọng reduced motion và focus bàn phím.

## Bổ sung Results theo yêu cầu trước commit

- Bảng có vùng cuộn dọc/ngang thực sự bị giới hạn chiều cao; header và footer luôn nằm ngoài vùng cuộn. Có thể focus vùng bảng để cuộn bằng bàn phím.
- Rows per page có 25 / 50 / 100 / All returned. Previous page / Next page và khoảng dòng cho xem hết các dòng API đã trả; số # giữ vị trí toàn kết quả, đổi trang/giới hạn đưa viewport về đầu.
- Expand results dành chiều cao cột làm việc cho bảng; Restore editor hoặc Escape đưa editor trở lại, bảo toàn SQL và undo. Dùng được trên desktop/mobile.
- All returned chỉ có nghĩa toàn bộ dữ liệu đã trả về. Khi runner báo truncated, hiển thị Result limit reached và đề nghị thu hẹp query; không giả có dữ liệu ngoài giới hạn và không thay quyền/giới hạn runner.
- Điều khiển Results vẫn hoạt động khi Expected output chưa tải được. Không nhân đôi dữ liệu hoặc lấy thêm reference SQL.

## Acceptance criteria

- [x] Đề/schema/editor cùng bố cục responsive; không tràn ngang hoặc mất SQL/undo khi mở schema.
- [x] Divider ngang/dọc, lưu độ rộng, chuyển bài và quiz gate giữ đúng hành vi.
- [x] Search không dấu, không có kết quả, focus/keyboard và đóng dropdown đúng; search phẳng đã xem ở theme sáng/tối.
- [x] Icon Format SQL ngoài editor; format/undo/invalid SQL và gợi ý schema/alias hoạt động.
- [x] PASS và nhãn editor tiếng Anh; chấm muộn không hoàn thành SQL đã sửa.
- [x] Đối chiếu duplicate/NULL/thứ tự/cột/truncation và theo dấu dòng hoạt động.
- [x] Results cuộn ngang/dọc với bảng dài, chuyển trang/All returned, mở rộng/khôi phục không mất SQL; có thông báo giới hạn.
- [ ] make check toàn repository đạt; ghi rõ lỗi nằm ngoài phạm vi nếu còn.
- [ ] Commit sau khi người dùng cho tiếp tục bước commit đang tạm dừng.

## Quy tắc giữ nguyên giao diện

Đây là baseline bắt buộc cho các thay đổi sau, thay thế quyết định Practice cũ có mâu thuẫn trong spec 050. Không tự thiết kế lại khi refactor, dọn CSS, thay thư viện, viết thêm nội dung hoặc làm màn hình khác. Chỉ thay phần hiển thị khi có yêu cầu cụ thể mới của người dùng; cập nhật spec, plan và kiểm thử tương ứng. Sửa lỗi kỹ thuật phải bảo toàn diện mạo và thao tác đã chốt.

Không đổi semantics SQL, nội dung bài, quyền runner, reference/answer keys, quiz gate hoặc dữ liệu tiến độ trong một thay đổi giao diện. Xem tasks.md cho bằng chứng và các giới hạn kiểm tra thực tế.
