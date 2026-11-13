# Plan 050: Không gian học SQL theo bước
From: spec.md (Approved 2026-11-09) · Approved by: yêu cầu triển khai trực tiếp của user

## Files that change
Frontend: UnitPage, SchemaSidebar mới, CSS riêng cho workspace học, PlayerBar/playback, GroupOutline, StepBody, DataTable và kiểm thử liên quan. Giữ diff sẵn có của StepDiagram, diagrams và styles.css.
Docs: spec 050 và mục bổ sung trong project-spec/roadmap.

## Order of work
1. Ghi spec và map dữ liệu thật.
2. Kiểm thử hành vi rồi triển khai layout/schema, pipeline, màu và điều khiển.
3. make check, build app local, kiểm tra trình duyệt; cập nhật checklist và bằng chứng.

## Risks and rollback
CSS giới hạn trong màn hình học để không làm hỏng Sandbox. GROUP BY ở Basic hiện legacy: kiểm tra đúng thông báo và chạy truy vấn GROUP BY trên bài Basic đang có nội dung, không sửa chương trình học. Không gọi mô hình khi kiểm tra.

## Proof
Schema/collapse, pipeline/highlight, phím tắt, trạng thái và legacy: Playwright trên app local. Playback: Vitest. Chất lượng chung: make check. Reduced motion, màu/focus và layout hẹp: kiểm tra DOM/CSS và ảnh trình duyệt. Checklist chỉ đánh dấu khi thực sự hoàn tất.
