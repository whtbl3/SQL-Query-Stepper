# Prompt chạy một đơn vị (Codex hoặc model khác)

Thay `<...>` bằng một dòng trong bảng ở mục 0 của `area-authoring-prompt.md`, rồi dán khối
prompt vào model.

## Cách 1: Codex chạy trong repo (nên dùng)

Mở Codex ở thư mục `app/` và bật web search trực tiếp: `codex --search`, hoặc đặt
`web_search = "live"` trong `~/.codex/config.toml`. Không có web thì nguồn sẽ không kiểm chứng
được.

### Mảng (`area:`): viết đầy đủ

```text
THƯ MỤC LÀM VIỆC: /home/dev/projects/sql-visualizer/app
Mọi đường dẫn bên dưới tính từ thư mục này. Nếu bạn đang ở chỗ khác, chuyển vào đó trước
(cd /home/dev/projects/sql-visualizer/app). Các file đã có sẵn ở đó, không tạo lại thư mục specs.

Bạn viết một đơn vị nội dung System Design cho Chalkline.

Đơn vị: <area:modeling> · <Modeling> · chủ đề: <normalization, star schema, fact và dimension, grain, SCD type 1/2, OLTP và OLAP>

1. Đọc kỹ toàn bộ specs/067-system-interview/area-authoring-prompt.md. Đó là spec chính: giọng
   văn, nguồn, cấu trúc bài, câu hỏi, schema. Làm đúng spec đó, với đơn vị ở trên.
2. Đọc để hiểu schema và mức chất lượng mong muốn (chỉ đọc, không sửa):
   - scripts/system_content.py (các helper J, M, S, vi, bilingual, opt)
   - scripts/system_content_observability.py (một nhóm hoàn chỉnh đã được tích hợp)
   Lưu ý: file mẫu viết về pattern; đơn vị của bạn là mảng hoặc công cụ, và giọng văn phải dễ
   hiểu hơn mẫu theo mục 1 của spec.
3. Tra cứu trên web cho từng chủ đề, tối thiểu 2 nguồn, ưu tiên tài liệu chính thức. Chỉ ghi URL
   bạn đã mở được trong phiên này. Không viết từ trí nhớ. Nếu không duyệt web được, dừng lại và
   báo.
4. Chỉ tạo file trong thư mục specs/067-system-interview/incoming/<id>/ (id là phần sau dấu hai
   chấm, ví dụ modeling):
   - system_content_<id>.py   (phần A của spec)
   - <id>-figures.md          (phần B)
   - <id>-self-review.md      (phần C)
   Không sửa, không xóa bất kỳ file nào khác trong repo. Không git add, commit hay push.
5. Kiểm tra rồi sửa cho tới khi qua:
     python3 scripts/check_system_unit.py specs/067-system-interview/incoming/<id>/system_content_<id>.py
   Kết quả phải in "ok". Dòng "note (needs a spec...)" không phải lỗi, nhưng mỗi hình được nhắc tới
   phải có spec trong <id>-figures.md. Dòng "single answers at A/B/C/D" phải rải tương đối đều.
6. Chạy checklist mục 8 của spec. Tìm các cụm cấm ở mục 1.6 trong file và sửa hết.
7. Cuối cùng in tóm tắt: số chủ đề, số câu theo J/M/S, kết quả check, các URL không mở được và
   các khẳng định còn "chưa kiểm chứng".
```

### Công cụ (`tool:`): mục lục kèm link, ngắn

```text
THƯ MỤC LÀM VIỆC: /home/dev/projects/sql-visualizer/app
Mọi đường dẫn bên dưới tính từ thư mục này. Nếu bạn đang ở chỗ khác, chuyển vào đó trước
(cd /home/dev/projects/sql-visualizer/app). Các file đã có sẵn ở đó, không tạo lại thư mục specs.

Bạn làm một roadmap công cụ cho Chalkline: mục lục các chủ đề, mỗi chủ đề nói sơ qua 1–2 câu và
kèm link để đi sâu. Không viết bài học, không viết câu hỏi.

Công cụ: <tool:dbt> · <dbt> · cần phủ: <model và ref, materialization, incremental model, test, snapshot, Slim CI>

1. Đọc mục 0, 1, 2 và 9 của specs/067-system-interview/area-authoring-prompt.md và làm đúng mục 9.
   Bỏ qua mục 3–8.
2. Tra cứu web. Mỗi link phải mở được trong phiên này; ưu tiên tài liệu chính thức. Không viết từ
   trí nhớ. Nếu không duyệt web được, dừng lại và báo.
3. Chỉ tạo hai file trong specs/067-system-interview/incoming/<id>/:
   system_content_<id>.py và <id>-self-review.md. Không sửa file nào khác, không git add,
   commit hay push.
4. Chạy python3 scripts/check_system_unit.py specs/067-system-interview/incoming/<id>/system_content_<id>.py
   và sửa cho tới khi in "ok".
5. In tóm tắt: số chủ đề theo Basic/Intermediate/Advanced, số link, URL không mở được, chủ đề còn
   thiếu link tốt.
```

Xong thì báo Claude: "đã xong <id> trong incoming". Claude sẽ đọc hết file, mở lại từng URL,
gộp vào build, dựng hình, chạy test, viết review và commit local. Claude không deploy cho tới khi
owner duyệt.

## Cách 2: model chat không có repo (ChatGPT, Gemini…)

Model phải duyệt web được.

1. Sửa dòng 4 của `area-authoring-prompt.md` thành đơn vị cần viết.
2. Dán **toàn bộ** file đó vào model, kèm thêm dòng này ở cuối:

```text
Trả về ba phần A, B, C trong ba khối riêng, mỗi khối mở đầu bằng tên file:
system_content_<id>.py, <id>-figures.md, <id>-self-review.md. Không viết gì ngoài ba khối đó.
```

3. Lưu ba khối thành ba file, nén lại thành `chalkline-<id>.zip` rồi thả vào
   `specs/067-system-interview/`, sau đó báo Claude "đã load".

## Chạy nhiều đơn vị song song

Mỗi phiên Codex một đơn vị. Vì mỗi phiên chỉ ghi vào `incoming/<id>/` riêng nên các phiên không
đụng nhau. Nên duyệt bản thử `area:modeling` trước khi chạy hàng loạt.
