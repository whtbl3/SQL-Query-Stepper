# Prompt chạy hết hàng đợi, tự lưu tiến độ

Dán khối dưới vào Codex (mở bằng `codex --search` ở thư mục `app/`) hoặc bất kỳ agent nào có quyền
đọc/ghi file trong repo và duyệt web. Hết quota giữa chừng thì mở model khác, dán **đúng khối
này**: nó sẽ đọc `incoming/PROGRESS.md` và làm tiếp từ chỗ dở.

```text
THƯ MỤC LÀM VIỆC: /home/dev/projects/sql-visualizer/app
Mọi đường dẫn bên dưới tính từ thư mục này. Nếu bạn đang ở chỗ khác, chuyển vào đó trước
(cd /home/dev/projects/sql-visualizer/app). Các file đã có sẵn ở đó, không tạo lại thư mục specs.

Bạn viết nội dung System Design cho Chalkline, lần lượt từng đơn vị trong hàng đợi. Có thể bạn
đang tiếp tục việc của một model khác vừa hết quota. Đừng làm lại phần đã xong.

BẮT ĐẦU
1. Đọc specs/067-system-interview/incoming/PROGRESS.md.
2. Đọc specs/067-system-interview/area-authoring-prompt.md. Đây là spec chính: giọng văn (mục 1),
   nguồn (mục 2), mảng (mục 3–8), công cụ (mục 9).
3. Chọn đơn vị để làm:
   - Có đơn vị đang `doing`: làm tiếp đơn vị đó. Xem "Chi tiết đơn vị đang làm" và các file đã
     có trong specs/067-system-interview/incoming/<id>/ để biết đã tới đâu. Đọc lại phần đã viết
     để giữ cùng kịch bản và giọng văn.
   - Không có: lấy đơn vị `todo` đầu tiên trong bảng.
   - Nếu PROGRESS.md ghi owner duyệt bản thử Modeling là "chưa" và area:modeling đã `done`:
     chỉ làm các đơn vị `tool:`, bỏ qua các `area:` còn lại.
4. Đặt đơn vị đó thành `doing`, ghi tên model của bạn, ghi danh sách chủ đề vào "Chi tiết đơn vị
   đang làm", rồi lưu PROGRESS.md ngay.

LÀM MỘT ĐƠN VỊ (id là phần sau dấu hai chấm, ví dụ modeling)
- Mảng (`area:`): làm theo mục 3–8 của spec. Ghi vào incoming/<id>/: system_content_<id>.py,
  <id>-figures.md, <id>-self-review.md.
- Công cụ (`tool:`): làm theo mục 9. Ghi vào incoming/<id>/: system_content_<id>.py,
  <id>-self-review.md.
- Tra cứu web cho mọi khẳng định và mọi link; chỉ ghi URL đã mở được. Không viết từ trí nhớ.
  Không duyệt web được thì dừng hẳn, ghi `blocked` và lý do.
- Để schema đúng, được đọc (không sửa) scripts/system_content.py và
  scripts/system_content_observability.py.

LƯU TIẾN ĐỘ (bắt buộc, để model khác làm tiếp được)
- Ghi file ngay khi xong từng phần nhỏ, đừng giữ trong đầu rồi ghi một lần cuối:
  - mảng: sau bài nhóm, sau mỗi chủ đề (bài đọc, rồi câu hỏi), sau case;
  - công cụ: sau mỗi cấp Basic / Intermediate / Advanced.
- File Python phải luôn chạy được sau mỗi lần ghi (danh sách có thể chưa đủ, nhưng cú pháp đúng).
- Sau mỗi phần, cập nhật PROGRESS.md: đánh dấu [x] trong "Chi tiết đơn vị đang làm", sửa cột
  "Bước xong gần nhất", thêm một dòng vào Nhật ký: ngày giờ · model · việc vừa xong.
- Ghi chú nguồn (khẳng định → URL) vào incoming/<id>/notes.md để model sau không phải tra lại.

KẾT THÚC MỘT ĐƠN VỊ
1. Chạy: python3 scripts/check_system_unit.py specs/067-system-interview/incoming/<id>/system_content_<id>.py
   Sửa tới khi in "ok".
2. Mảng: chạy checklist mục 8 của spec, tìm và sửa các cụm cấm ở mục 1.6.
3. Đặt đơn vị thành `done`, xóa phần "Chi tiết đơn vị đang làm", ghi Nhật ký, lưu PROGRESS.md.
4. Chuyển sang đơn vị tiếp theo theo bước 3 của BẮT ĐẦU. Hết hàng đợi thì in tóm tắt toàn bộ.

LUẬT CỨNG (lượt chạy trước vi phạm, Claude đã trả về làm lại)
- KHÔNG tạo file giữ chỗ. Cấm link example.com, nội dung kiểu "Topic 1 content", "Content for
  ...". Chưa viết được thì để đơn vị ở `doing` và ghi chính xác còn thiếu gì.
- Chỉ được ghi `done` khi lệnh check (KHÔNG có --offline) in "ok". Dán dòng cuối của lệnh check
  vào Nhật ký làm bằng chứng. Check báo lỗi thì sửa, hoặc để `doing`.
- Lệnh check tự mở từng link: link 404 là link sai, phải tìm trang thật trên site chính thức.
- Tôn trọng chốt duyệt: owner duyệt Modeling còn "chưa" thì không làm các `area:` khác.
- Làm chậm mà đúng còn hơn làm nhanh cho đủ số. Hết hàng đợi không phải mục tiêu.

GIỚI HẠN
- Chỉ tạo hoặc sửa file trong specs/067-system-interview/incoming/. Không sửa file nào khác trong
  repo. Không git add, commit hay push.
- Không chấm "PASS". Báo cáo ghi "self-review, chờ owner review".
- Không chắc thì ghi vào báo cáo cho owner, đừng đoán.
```

## Owner làm gì

- **Trước khi chạy:** không cần làm gì, `incoming/PROGRESS.md` đã có sẵn hàng đợi 16 đơn vị.
  Muốn đổi thứ tự thì sửa bảng trong file đó.
- **Bản thử:** model sẽ làm `area:modeling` trước, rồi chỉ làm các công cụ. Đọc Modeling xong mà
  thấy được thì sửa dòng "Owner duyệt bản thử Modeling: **chưa**" thành **rồi**. Model sẽ làm
  tiếp các mảng còn lại.
- **Hết quota:** mở model khác ở cùng thư mục, dán lại khối prompt trên. Không cần giải thích gì
  thêm.
- **Gộp vào app:** báo Claude "đã xong <id> trong incoming" (một hoặc nhiều đơn vị). Claude mở lại
  từng nguồn, gộp, dựng hình, chạy test, viết review, commit local; không deploy khi owner chưa
  duyệt.
