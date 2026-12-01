# Quy trình biên soạn SQL Chalkline

Phiên Codex CLI chính là Orchestrator. Mở phiên ở Git root Chalkline, đọc [tiêu chuẩn giảng dạy](TEACHING_STANDARD.md) và [tiến độ](PROGRESS.md), rồi xác định lesson ID, tệp VI/EN và prerequisite theo curriculum hiện hành. Dùng native custom agents theo trường `name` trong `.codex/agents/`.

1. Gọi `sql_expert` để lập Knowledge Contract cho bài theo tiêu chuẩn. Lấy contract rồi đóng thread.
2. Mở `lesson_reviewer` trong thread mới để đọc bài hiện hành và prerequisite. Chuyển lesson ID, đường dẫn nguồn và Knowledge Contract. Nhận `PASS` hoặc `FAIL` kèm bằng chứng rồi đóng thread.
3. Nếu `PASS`, giữ nguyên bài và chuyển sang kiểm tra kỹ thuật.
4. Nếu `FAIL`, giao `textbook_author` contract, các phát hiện cần sửa và danh sách tệp VI/EN được phép sửa. Chờ lượt sửa hoàn tất và đóng thread trước khi mở lượt review.
5. Mở một `lesson_reviewer` mới với context độc lập, tắt kế thừa lịch sử thread chính. Giao cùng đầu vào như ở bước 2 để Reviewer tự đọc bản trên đĩa. Lặp bước 4–5 khi `FAIL` và còn lượt. Mỗi bài có tối đa hai lượt sửa. Sau lượt thứ hai, ghi các phát hiện còn lại và giữ trạng thái `FAIL` nếu chưa đạt.
6. Orchestrator chạy `make content-validate` từ Git root, chạy lại SQL liên quan trên PostgreSQL 16 và so với bảng kết quả trong bài. Kiểm tra khối `sql runnable` qua runner hiện có và phần render VI/EN khi thay đổi nội dung nhúng, sơ đồ hoặc hoạt động liên quan. Đối chiếu diff với phạm vi được giao và ghi kết quả hoặc blocker.
7. Cập nhật một dòng cho lesson trong `PROGRESS.md`. Chỉ ghi `PASS` khi review và kiểm tra kỹ thuật đều đạt.
8. Tiếp tục lesson hoặc chapter kế tiếp trong phạm vi người dùng đã giao, không xin phê duyệt từng bài.

Mỗi tệp chỉ có một agent được giao quyền sửa tại một thời điểm. Orchestrator là người ghi tiến độ. Đóng từng agent ngay khi đã nhận kết quả để giải phóng slot theo giới hạn phiên. Giữ nguyên 54 bài SQL, syllabus, dataset, IDs, routes, UI, runtime và grading trong toàn bộ quy trình.

Để chạy cả quy trình, nhập “Dùng native subagents theo `content-authoring/WORKFLOW.md` cho `<lesson ID>`.” Có thể gọi riêng bằng tên, chẳng hạn “Spawn `sql_expert` để lập Knowledge Contract”, “Spawn `textbook_author` để sửa các phát hiện trong hai tệp được giao”, hoặc “Spawn `lesson_reviewer` trong thread mới, tắt kế thừa lịch sử, để đánh giá lesson theo contract”. Dùng `/subagents` để xem thread trong CLI. [Tài liệu Codex về subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
