"""The two tools used in the S3-to-Oracle incremental load interview."""

from system_content import vi

NODES = [
    {
        "id": "tool:s3",
        "kind": "group",
        "title": vi("Amazon S3"),
        "summary": vi("Lưu các tệp nguồn và theo dõi phiên bản đã nạp."),
        "reading": vi(
            "Trong bài nạp tăng dần, đơn vị đầu vào là một phiên bản tệp. Chọn cách nhận biết "
            "tệp đã ghi xong và lưu định danh phiên bản đã xử lý. Khi một tệp đến muộn, đối chiếu "
            "với sổ theo dõi để đưa nó vào lô tiếp theo."
        ),
    },
    {
        "id": "tool:oracle",
        "kind": "group",
        "title": vi("Oracle Database"),
        "summary": vi("Nạp theo lô, cập nhật theo khóa và đối soát dữ liệu đích."),
        "reading": vi(
            "Đưa bản ghi vào bảng staging cùng mã lô. Trước khi MERGE vào bảng đích, kiểm tra "
            "khóa trùng và chọn phiên bản mới nhất cho mỗi khóa. Ghi nhận lô hoàn thành cùng "
            "giao dịch cập nhật đích để có thể chạy lại sau sự cố."
        ),
    },
]
QUESTIONS = []
