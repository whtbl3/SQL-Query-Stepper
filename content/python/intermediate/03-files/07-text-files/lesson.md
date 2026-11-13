---
schema_version: 1
title: "Tệp văn bản, pathlib và with"
description: "Mở tệp UTF-8 và đọc nội dung trong khối with."
id: python-intermediate-text-files
order: 7
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-exceptions"]
runtime_target: CPython 3.12
---

# Tệp văn bản, pathlib và with

## Dữ liệu cần tồn tại sau khi chương trình kết thúc

Danh sách trong bộ nhớ biến mất khi lần chạy kết thúc. Nếu muốn lưu tên người tham gia cho ngày mai hoặc nhận dữ liệu từ người khác, chương trình cần đọc và ghi tệp. Lúc này xuất hiện thêm những câu hỏi mà danh sách viết sẵn không có, như tệp ở đâu, chữ được mã hóa thế nào và ai đóng tệp sau khi dùng.

`pathlib.Path` biểu diễn đường dẫn. Nó giúp ghép tên thư mục và tệp mà không tự nối dấu phân cách của từng hệ điều hành. `Path(directory) / "players.txt"` tạo đường dẫn con; dấu `/` ở đây là thao tác của đối tượng đường dẫn, không phải chia số.

```text
Đường dẫn → mở tệp → đối tượng để đọc
                         ↓
                   dùng trong khối with
                         ↓
                  đóng khi rời khối
```

`with` quản lý vòng đời tài nguyên. Khi thân kết thúc bình thường hoặc vì ngoại lệ, phần quản lý tệp thực hiện đóng. Ta không cần nhớ đặt `close()` ở từng đường thoát.

Ví dụ dùng `TemporaryDirectory` để tạo thư mục thử tạm thời rồi tự dọn đi. Công cụ này chỉ giúp minh họa không để lại tệp trên máy. Trong ứng dụng thật, bạn có thể dùng một đường dẫn đã chọn như `Path("players.txt")` và dữ liệu sẽ nằm ở đó cho đến khi bị sửa hoặc xóa.

## Theo dõi một lần chạy

```python
from pathlib import Path
from tempfile import TemporaryDirectory
with TemporaryDirectory() as directory:
    path = Path(directory) / "players.txt"
    path.write_text("An\nBình", encoding="utf-8")
    with path.open(encoding="utf-8") as source:
        print(source.read())
```

```text
An
Bình
```

Trong ví dụ, thư mục tạm chuẩn bị một tệp nhỏ. Khối with bên trong mở tệp, read trả về chữ và print hiện hai tên. Rời khối bên trong thì tệp đóng. Rời khối ngoài thì thư mục tạm được dọn.

## Một lần ghi thay nội dung cũ

Tên `write_text` nói việc ghi nhưng không tự nhắc bạn về dữ liệu đã có. Thư mục tạm dưới đây giúp quan sát việc ghi hai lần cùng đường dẫn. Đây là lý do chế độ và đích ghi phải được chọn có chủ ý.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "note.txt"
    path.write_text("first", encoding="utf-8")
    path.write_text("second", encoding="utf-8")
    print(path.read_text(encoding="utf-8"))
```

```text
second
```

Chỉ `second` còn trong tệp. Không có lỗi nào vì thay nội dung chính là hành vi yêu cầu. Nếu mục đích là nối nhật ký, cần mở chế độ append thay vì mong `write_text` tự giữ cả hai lần. Việc xác nhận kết quả nên bao gồm cả dữ liệu cũ có được giữ theo yêu cầu hay không.

## Đọc đúng những gì đã ghi

`write_text()` ghi chuỗi vào đường dẫn và đóng tệp sau khi ghi. Nếu tệp đã tồn tại, nội dung cũ bị thay thế. Trong chuỗi mẫu, `\n` biểu thị ký tự xuống dòng nên hai tên xuất hiện trên hai dòng. `encoding="utf-8"` xác định cách chuyển giữa văn bản Python và byte trong tệp, giúp tên tiếng Việt được xử lý nhất quán.

`path.open()` mặc định mở để đọc văn bản. `source.read()` đọc toàn bộ phần còn lại thành chuỗi. Khi tệp lớn, có thể duyệt `for line in source` để xử lý từng dòng thay vì giữ toàn bộ nội dung cùng lúc. Dòng đọc thường còn ký tự xuống dòng; chỉ bỏ những phần mà yêu cầu dữ liệu cho phép.

## Đường dẫn tương đối tính từ đâu?

`Path("players.txt")` được hiểu theo thư mục làm việc hiện tại của tiến trình, không tự động theo nơi chứa tệp mã nguồn. Chạy cùng chương trình từ thư mục khác có thể đọc một tệp khác hoặc gây `FileNotFoundError`. Khi gặp lỗi “không tìm thấy”, hãy kiểm tra cả đường dẫn lẫn nơi chương trình đang chạy.

Chế độ ghi `"w"` thay nội dung, `"a"` nối thêm, và `"r"` đọc. Chọn sai chế độ có thể xóa dữ liệu cũ dù chương trình không báo lỗi. Bài này dùng tệp thử để thấy hành vi an toàn và rõ ràng.

Tệp văn bản giải quyết việc lưu lâu dài, nhưng mỗi dòng còn cần một cấu trúc nếu chứa nhiều trường. Bài CSV tiếp theo sẽ giải thích vì sao không thể cứ tách bằng dấu phẩy là đọc đúng mọi bản ghi.
