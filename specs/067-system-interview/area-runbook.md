# Chạy spec viết mảng / công cụ bằng model khác

Dành cho owner. Spec chính là `area-authoring-prompt.md`. Prompt chạy (Codex trong repo, hoặc
model chat) nằm trong `codex-run-prompt.md`; với Codex thì không cần zip, file nằm sẵn trong
`incoming/<id>/`.

## Mỗi lượt

1. Mở `area-authoring-prompt.md`, sửa **dòng 4** thành đơn vị cần viết, ví dụ:
   `Đơn vị lần này: **area:modeling** · **Modeling** · các chủ đề: **normalization, star schema,
   fact và dimension, grain, SCD type 1/2, OLTP và OLAP**.`
   Chủ đề lấy từ bảng ở mục 0 của prompt.
2. Dán toàn bộ file vào model. Model phải **duyệt web được**: nếu không mở được trang, model sẽ
   dừng lại.
3. Lưu ba phần trả về vào một thư mục rồi nén thành `chalkline-<id>.zip`, ví dụ
   `chalkline-modeling.zip`:
   - `system_content_<id>.py`
   - `<id>-figures.md` (spec hình)
   - `<id>-self-review.md` (báo cáo)
4. Thả zip vào `specs/067-system-interview/` rồi báo Claude "đã load". Claude sẽ:
   - đọc hết file và mở lại từng URL nguồn;
   - build; nếu sai schema thì sửa hoặc báo lại;
   - dựng hình, nối trang vào Roadmap và chạy test;
   - viết `reviews/<id>.md` và commit **local**;
   - không deploy cho tới khi owner duyệt.

## Thứ tự gợi ý

1. `area:modeling`: **làm thử trước**. Owner đọc và duyệt giọng văn rồi mới chạy tiếp.
2. Các `tool:`: chỉ là mục lục kèm link nên nhanh. Có thể chạy song song cả 10 cái.
3. `area:foundations`, `area:batch`.
4. `area:serving`, `area:platform`.
5. `area:cases`: viết sau cùng, khi các mảng khác đã có để case dẫn sang.

Các đơn vị độc lập với nhau, nên sau khi duyệt bản thử có thể chạy nhiều lượt song song. Nên thả
zip **từng cái một** để Claude gộp lần lượt.

## Model rẻ hay sai ở đâu (để soát nhanh)

- Bịa URL hoặc số phiên bản: Claude mở lại từng link khi gộp.
- Văn dài, nhiều cụm rỗng: dò danh sách cấm ở mục 1.6 của prompt.
- Đáp án đúng luôn là option dài nhất hoặc luôn ở cùng một vị trí.
- `case` có `options` ở cấp câu, `correct` không phải list, thêm khóa lạ: build sẽ báo.
