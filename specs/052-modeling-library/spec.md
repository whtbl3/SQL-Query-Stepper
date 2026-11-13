# Spec 052: Thư viện Thiết kế dữ liệu đầy đủ

Status: Implemented · Approved: chọn trực tiếp trong hội thoại, 2026-11-11.

## Mục tiêu

Trang `#/practice/modeling` có 43 bài thiết kế dữ liệu đầy đủ (đề, câu hỏi nghiệp vụ, ràng buộc, gợi ý, lời giải, schema mẫu), đã dịch sang tiếng Việt, và chấm bảng nháp schema theo tiêu chí của từng bài.

Nguồn: dữ liệu public của LeetData.ai (`/modeling/index.json`, `/modeling/{slug}/problem.json`), crawl ngày 2026-11-11. Chỉ dùng cá nhân trên máy local (xem docs/intent.md); không phát hành lại.

## Quyết định đã duyệt

- **Trang riêng mỗi bài**: thẻ trong thư viện mở `#/practice/modeling/<slug>`. Desktop: đề bên trái, bảng nháp schema bên phải. Mobile: xếp dọc. Nút quay lại thư viện. Trang Interviews giữ dialog như cũ.
- **Dịch toàn bộ** chữ hiển thị sang tiếng Việt: tiêu đề, bối cảnh, câu hỏi nghiệp vụ, ràng buộc, gợi ý, cách tiếp cận khác, lời giải, mô tả tiêu chí. Giữ nguyên tên bảng/cột, kiểu dữ liệu, code và thuật ngữ chuyên ngành (grain, fact, dimension, SCD Type 2, hub/satellite/link…).
- **Thay 15 bài cũ bằng 43 bài.** 15 bài trùng giữ lại tóm tắt và các ý “Cần làm rõ” tiếng Việt đã viết.
- **Chấm theo `validationRules`** của bài:
  - Mỗi thực thể bắt buộc: khớp bảng theo `nameHints` (chứa nhau, không phân biệt hoa thường), nếu không thì theo trùng ≥ 50% cột bắt buộc. Báo đạt / thiếu cột / chưa có bảng.
  - Cột bắt buộc: tên khớp một trong các phương án `a|b`; đủ số khóa ngoại tối thiểu.
  - Quan hệ bắt buộc: bảng `from` có khóa ngoại trỏ tới bảng `to` (đã khớp vai trò).
  - Anti-pattern tự động: mọi bảng có khóa chính; không có bảng tách rời khi có ≥ 2 bảng. Anti-pattern và điểm cộng còn lại là danh sách tự kiểm tra, ghi rõ là tự đánh giá.
- **Bảng nháp là sơ đồ ER** (đổi 2026-11-12 theo yêu cầu: form + dropdown FK khó dùng). Canvas React Flow (`@xyflow/react`, tải cùng trang bài): bảng là thẻ kéo được theo tiêu đề; "+ Bảng" hoặc nhấp đúp nền để thêm; bấm tên bảng/cột để sửa tại chỗ; ô "+ thêm cột" nhận `tên kiểu`; bấm biểu tượng khóa để bật/tắt PK; **kéo từ chấm của một cột sang cột ở bảng khác để nối FK** (bấm chấm này rồi chấm kia cũng được); chọn đường nối rồi Delete/"Xóa đường nối" để bỏ; "Sắp xếp" tự dàn bảng; zoom/pan. Đề thu gọn được để canvas rộng hơn. Kết quả chấm ở thanh dưới canvas; bảng thiếu được viền đỏ. Schema mẫu trong lời giải là cùng sơ đồ, chỉ xem. Bản nháp (kể cả vị trí) lưu theo bài trong trình duyệt.
- Gợi ý mở lần lượt. Lời giải (bài giải, schema mẫu, cách tiếp cận khác) gập mặc định.
- Giữ theme, typography và quyết định của spec 051 (không emoji làm icon trạng thái; trạng thái có nhãn chữ).

## Acceptance criteria

- [ ] Thư viện hiện 43 bài; lọc chủ đề, độ khó, tìm kiếm vẫn chạy.
- [ ] Mở thẻ → URL `#/practice/modeling/<slug>`; tải lại trang vẫn mở đúng bài; slug lạ báo không tìm thấy, có link về thư viện.
- [ ] Nội dung bài hiển thị tiếng Việt; markdown (tiêu đề, danh sách, đậm, code) hiển thị đúng.
- [ ] Dựng lại schema mẫu trong bảng nháp → mọi thực thể, quan hệ và anti-pattern tự động đều đạt (kiểm thử cho cả 43 bài).
- [ ] Bảng nháp rỗng → mọi thực thể báo chưa có bảng.
- [ ] Không tràn ngang ở viewport hẹp. `make check` và build đạt.
