# Tiêu chuẩn giảng dạy SQL Chalkline

- Mở đầu bằng việc người học cần làm. Nêu một dòng đầu vào và đầu ra đại diện cho gì, rồi chỉ ra kiến thức tiên quyết giúp giải quyết phần nào của vấn đề.
- Giới thiệu thuật ngữ và cơ chế tại lần dùng đầu tiên. Dạy cú pháp tối thiểu trước khi ghép nhiều kỹ thuật. Đặt mục tiêu dưới dạng việc người học tự làm được, như dự đoán dòng bị lọc hoặc chọn cách xử lý đồng hạng.
- Dùng một tập dữ liệu nhỏ xuyên suốt. Cho người học dự đoán, theo dấu một vài dòng qua từng bước quan trọng, xem bảng trung gian và đối chiếu output với phép tính. Ghi rõ dữ liệu minh họa tự chứa hoặc bảng Chalkline Store đang dùng.
- Giải thích hành vi mặc định ngay khi việc bỏ tùy chọn ảnh hưởng kết quả. Đổi một điều kiện để bộc lộ cách hiểu sai thường gặp. Chốt khi nào áp dụng kỹ thuật và giới hạn của nó. Ghi rõ phiên bản và điều kiện đo đối với execution plan.
- Dùng sơ đồ khi người học cần theo dấu dòng hoặc trạng thái. Đặt sơ đồ cạnh dữ liệu và lời giải thích, dùng cùng tên cột và giá trị, viết alt text có ý nghĩa theo ngôn ngữ bài.
- Giữ bản VI/EN tương đương về nội dung, SQL và kết quả. Dùng định dạng và vị trí hoạt động của hệ thống hiện có. [CONTENT_GUIDE.md](../docs/content-handoff/CONTENT_GUIDE.md)

## Bài tham chiếu

- Đọc `lesson.md` và `lesson.en.md` của bốn bài Window Functions hiện hành. Cả chương dùng chín đơn hàng để nối từ cấp nhóm và cấp dòng đến xếp hạng, frame, offset và phân phối. [Ranking](../content/sql/intermediate/03-phan-tich-nang-cao/11-ranking-window/) · [Aggregate](../content/sql/intermediate/03-phan-tich-nang-cao/12-aggregate-window/) · [Value / Offset](../content/sql/intermediate/03-phan-tich-nang-cao/13-value-offset-window/) · [Distribution](../content/sql/intermediate/03-phan-tich-nang-cao/14-distribution-window/)
- Đọc mục InitPlan/SubPlan trong bài EXPLAIN. Bài tính tay trên cùng năm sản phẩm, theo dấu tham số lấy từ dòng ngoài, rồi đọc nút thực thi và `loops` đo được trên PostgreSQL 16. [VI](../content/sql/intermediate/04-tong-hop-va-hieu-nang/17-explain-plan/lesson.md) · [EN](../content/sql/intermediate/04-tong-hop-va-hieu-nang/17-explain-plan/lesson.en.md)
