# Tasks 051

- [x] T1: Bỏ điều khiển/chế độ Đề bài / Viết SQL, giữ schema đi cùng yêu cầu.
- [x] T2: Thay trạng thái ký tự bằng SVG nét mảnh và nhãn chữ cho nhãn hoàn thành và verdict. Hàng tab bài đã bỏ theo yêu cầu 2026-11-12.
- [x] T3: Giữ undo, gợi ý, Tab, PASS, so sánh output và theo dấu dòng; kiểm tra mobile.
- [ ] T4: make check và build; ghi kết quả thực tế, không coi skip là pass.
- [ ] T5: Xem ảnh, review Bugs/Security/Compliance và commit phần liên quan.

## Bằng chứng

2026-11-12, cập nhật hàng bài tập / chiều cao editor / vị trí Format SQL:

- Biome trên 7 file frontend thay đổi: đạt.
- `npm run build -- --mode e2e`: đạt (TypeScript và Vite).
- Vitest `exercise-practice.test.tsx`, `resultComparison.test.ts`: 14/14 đạt.
- Playwright `practice-editor.spec.ts`, chọn 7 case Tab, Format SQL, PASS/Tiếp tục, chấm muộn, gợi ý schema, mobile và đối chiếu/theo dấu dòng: 7/7 đạt. Đã xem ảnh desktop/mobile; nút Format SQL cao 24px, nằm bên phải, không chồng nhãn PostgreSQL.
- Case inventory cũ không nằm trong lần chạy chọn lọc này; nó đang lệch tên bài basic-05 với content hiện tại. Chưa chạy `make check` toàn repo hoặc case kết nối PostgreSQL thật trong lần cập nhật bố cục này.

Nới chiều ngang và giảm font SQL theo yêu cầu tiếp theo: Biome trên stylesheet và build e2e đạt; 2 case Playwright Format SQL và bố cục mobile đạt. Đã xem ảnh desktop sau thay đổi.

Cập nhật divider và output: Biome trên 5 file frontend đạt; build e2e (bao gồm TypeScript) đạt; 14/14 unit tests và 8/8 case Playwright liên quan đạt. Kiểm tra kéo chuột, phím trái/phải, giữ độ rộng khi chuyển bài và reload, output mẫu chỉ ở đề bài, output thực tế ở console, bỏ nhãn phím tắt và gutter gập dòng, giữ Format SQL/undo/chạy/chấm/theo dấu dòng. Đã xem ảnh desktop/mobile và dropdown gợi ý sáng/tối; không chạy lại case inventory cũ lệch content hoặc toàn bộ make check.

Cập nhật icon/toolbar và dropdown chủ đề: Biome trên 7 file frontend và build e2e đạt; 29/29 unit tests (practice, comparison, curriculum) và 9/9 case Playwright liên quan đạt. Kiểm tra controls ở ngoài SQL editor, icon có aria-label/tooltip, format/undo/lỗi cú pháp, chọn “Các hàm số trong SQL”, giữ quiz gate, quay lại không nhân đôi nút, responsive mobile; đã xem ảnh desktop/mobile. Không chạy toàn bộ make check hoặc case inventory cũ.

Tinh chỉnh dropdown/results và ngôn ngữ editor: Biome trên 11 file frontend, TypeScript/build e2e đạt; 35/35 unit tests (content, practice, comparison, curriculum) và 9/9 case Playwright liên quan đạt. Dropdown tìm kiếm không dấu, không có kết quả, phím lên/xuống/Enter/Escape và đóng khi rời focus/bấm ngoài; giữ quiz gate. Kiểm tra font cột # đúng 10px, counts row/rows, Run SQL/Submit/Next/View steps, trace bằng tiếng Anh; đã xem ảnh kết quả và dropdown sáng/tối/mobile. Cập nhật selectors của kiểm thử content-system/imported-lessons theo nhãn mới; chưa chạy hai suite PostgreSQL thật này hoặc make check toàn repo. Preview :5173 và API :8000 trả HTTP 200 sau khi bật lại UI.

Tinh chỉnh riêng Search topics và feedback PASS: ô search phẳng, bỏ ring/pill từ CSS focus toàn cục; đã xem ảnh sáng/tối. Verdict correct của SQL hiển thị “Matches expected output.”, chỉ dựa vào status server. Biome và build e2e đạt; 3/3 case Playwright chủ đề, PASS/nộp lại và chấm muộn đạt. Các phần giao diện khác giữ nguyên; không thay backend grading.

## Chốt baseline và ngoại lệ Results trước commit

Người dùng đã chốt giao diện và yêu cầu spec/commit, sau đó tạm dừng commit bằng “khoan đã” để sửa Results. Spec đã được gộp thành một baseline hiện hành, cấm tự đổi giao diện ngoài yêu cầu cụ thể. Chưa stage/commit; phần Data Modeling, backend, content, private keys và các archive nằm ngoài phạm vi commit UI dự kiến.

- `make check` đã chạy: lần đầu bị cache uv read-only; chạy lại với `UV_CACHE_DIR=/tmp/chalkline-uv-cache` vào được lint nhưng dừng vì 9 lỗi lint có sẵn ở backend (import order và dòng quá dài). Không coi quality gate là đạt và không sửa backend trong thay đổi UI này.
- Results: sửa vùng scroll và flex constraints; chọn 25/50/100/All returned, chuyển trang có # toàn kết quả; mở rộng/khôi phục/Escape không mất SQL; có thông báo khi runner cắt dữ liệu. Không đổi API, quyền hay giới hạn runner.
- Biome 6 file liên quan và TypeScript/build e2e đạt; Vitest practice/comparison 14/14 đạt. Playwright divider/PASS/trace/Results dài 4/4 đạt; Format SQL cũng đạt trong lượt kiểm tra trước. Test mới dùng 120 dòng dài, kiểm tra cuộn chuột dọc/ngang, phân trang, All returned, expand/restore, Expected output trả 503 và mobile không tràn ngang. Đã xem ảnh desktop/mobile.
- Review Bugs: chấm đúng/sai và diff dùng toàn bộ response, phân trang chỉ đổi phần hiển thị; offset #/diff đúng. Security: không thay auth/policy, không gửi credentials hoặc đưa reference SQL vào UI; values được React escape. Compliance: chỉ bổ sung Results theo ngoại lệ được yêu cầu, baseline còn lại giữ nguyên.
