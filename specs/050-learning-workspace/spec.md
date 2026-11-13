# Spec 050: Không gian học SQL theo bước
Status: Implemented · Intent: yêu cầu redesign trong hội thoại, 2026-11-09 · Author: user

## Problem
Bài học và công cụ SQL bị chia nhỏ; người học cần nhìn schema, câu lệnh và bảng của bước đang chọn trong cùng một không gian.

## Outcome
Một màn hình học với schema thu gọn bên trái, bài học và gợi ý phía trên, editor, pipeline và bảng ở giữa. Màu và huy hiệu phản ánh dữ liệu thật.

## Users and scenarios
Người học chạy SELECT, chọn WHERE để hiểu dòng bị loại, chọn GROUP BY để xem thành viên nhóm rồi phát các bước bằng bàn phím.

## Acceptance criteria
- [x] Schema liệt kê bảng, cột, kiểu thật và thu gọn được bằng bàn phím.
- [x] Bài học, đề bài, gợi ý hiện có nằm trên editor; bài legacy giữ thông báo đang viết lại.
- [x] Pipeline theo thứ tự API, click nhảy bước; huy hiệu editor cùng thứ tự, highlight đồng bộ và biến mất khi sửa SQL.
- [x] Dòng giữ xanh, loại đỏ với gạch nhẹ; nhóm tím với nhãn và dải chung từ members; chú thích chỉ phản ánh trạng thái có thật.
- [x] Trước / Phát hoặc Tạm dừng / Sau và bộ đếm bước; phím mũi tên, Space; tốc độ nhanh 1,2 giây.
- [x] Không thêm dịch vụ mạng, dependency hoặc thay đổi backend/contract Step.
- [x] Focus rõ, tương phản AA, layout hẹp dùng được; chuyển bước tối đa 250ms và tôn trọng reduced motion.
- [x] make check đạt; kiểm tra app local với SELECT có GROUP BY trong ngữ cảnh Basic, ghi rõ giới hạn legacy.

## Out of scope
Viết lại nội dung 048, tạo gợi ý nhiều tầng 049, đổi semantics SQL, contract backend, dữ liệu giả hoặc mở khóa bài legacy.

## Decisions that change
Bố cục học của 042/044 dùng schema trái và bài học trên editor thay vì hai cột bài học/công cụ. Giữ output-first của 049: pipeline mở khi yêu cầu.
Mockup HTML không tìm thấy sau hai lệnh người dùng chỉ định; mô tả trong hội thoại là chuẩn giao diện.
Huy hiệu đánh số bước thực tế, không số cố định theo loại mệnh đề. Highlight chỉ định vị SQL; row_status và detail.members chỉ định dòng/nhóm. Chỉ một hint được mở nếu bài chỉ có một hint.

## Open questions
Không có thay đổi backend cần xin duyệt.

## Điều chỉnh sau review
Theo yêu cầu mới của người dùng: bỏ schema sidebar bên trái, để bài học/editor/bảng dùng toàn bộ chiều ngang. Yêu cầu sidebar trong bản spec gốc được rút lại; dữ liệu bảng và phần mô tả bảng trong đề bài giữ nguyên.
