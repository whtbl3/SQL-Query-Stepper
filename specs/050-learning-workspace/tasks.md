# Tasks 050: Không gian học SQL theo bước

- [x] T1: đọc nguồn, tìm mockup, đối chiếu Step và ghi phạm vi.
- [x] T2: viết kiểm thử cho tốc độ/điều khiển và workspace.
- [x] T3: schema thu gọn, bài học/đề/gợi ý trên editor; giữ legacy.
- [x] T4: pipeline chip, trạng thái thật, nhóm, huy hiệu và điều khiển đồng bộ.
- [x] T5: màu giới hạn, focus, responsive và reduced motion tối đa 250ms.
- [x] T6: make check và kiểm tra app local; ghi kết quả thực tế.
- [x] T7: cập nhật docs và trạng thái spec theo bằng chứng.

## Bằng chứng verify (2026-11-09)
- Playback test trước triển khai: 2 fail đúng kỳ vọng (1,2 giây và thông báo tiếng Việt); sau triển khai pass.
- make check: lint backend/frontend và tsc pass; pytest 1244 passed, 675 skipped; Vitest 223 passed / 34 files. Các skip không được coi là đã kiểm thử.
- make e2e: 87/87 passed sau sửa sticky, mục lục và chip mobile. Sau thay đổi cuối đưa Gợi ý lên đề bài: build e2e và playwright test workspace.spec.ts đạt 2/2, gồm focus-visible 2px, mở gợi ý thật, schema, pipeline, highlight, bàn phím, reduced motion, mobile và legacy.
- App thật: make dev (8000) và make dev-ui (5173); thao tác Chromium bằng script trên Basic 06/practice, SELECT employees với WHERE/GROUP BY/HAVING/ORDER BY/LIMIT. API có 7 bước, 8 dòng đầu vào, 3 nhóm với 4 thành viên; không fake dữ liệu. Space và mũi tên pass. Bài Basic 41 vẫn báo đang viết lại.
- Đã xem ảnh Chromium desktop/mobile: /tmp/sql-workspace-final-desktop.png và /tmp/sql-workspace-final-mobile.png; ảnh là artifact tạm, không thêm vào repo. Việc kiểm tra dùng trình duyệt tự động và xem ảnh, không phải thao tác GUI vật lý.
- Palette chữ/nền chính đo được tối thiểu 6,25:1; reduced motion không có animation kể cả bật motion trong app; request ngoài localhost: 0 trong kịch bản app thật.
- Không đổi backend, api.ts, dependencies hoặc lockfile. Các diff có trước trong StepDiagram.tsx, diagrams.ts, diagrams.test.ts và styles.css giữ nguyên.
- Giới hạn: bài GROUP BY chính thức đang legacy; kiểm tra bằng truy vấn GROUP BY trên bài Basic đang mở thay vì sửa/mở khóa bài legacy. Gợi ý chỉ có một mục khi dữ liệu bài chỉ cung cấp một hint.
