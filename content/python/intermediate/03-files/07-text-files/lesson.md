---
schema_version: 1
title: "Tệp văn bản, pathlib và with"
description: "Mở tệp UTF-8 và đọc nội dung trong khối with."
id: python-intermediate-text-files
order: 7
status: published
estimated_minutes: 31
time_breakdown:
  reading: 15
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-exceptions"]
runtime_target: CPython 3.12
---

# Tệp văn bản, pathlib và with

Values trong memory biến mất khi chương trình kết thúc. File cho phép data tồn tại ngoài lần chạy ấy. Python không xem filename là nội dung file: `open()` tạo một **file object** để chương trình đọc hoặc ghi qua object đó.

## Điều bạn cần làm được

Bạn cần chọn mode đọc ghi có chủ ý, quản lý vòng đời file bằng with và phân biệt dòng rỗng với dấu hiệu hết file.

## Giới hạn thời gian file được mở

Đường dẫn tương đối được hiểu dựa trên working directory của process, không nhất thiết dựa trên thư mục chứa file `.py`. Vì vậy cùng một script chạy từ hai thư mục có thể tìm `names.txt` ở hai nơi khác nhau. Nếu file “có trên đĩa” nhưng `open()` vẫn không thấy, hãy kiểm tra working directory và đường dẫn thực được ghép, rồi quyết định chương trình muốn nhận đường dẫn từ caller hay tự xác định vị trí của tài nguyên.

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "names.txt"
    path.write_text("Alice\nBen\n", encoding="utf-8")
    with path.open(encoding="utf-8") as file:
        print(file.read().strip())
```

```text
Alice
Ben
```

`Path` biểu diễn đường dẫn. `write_text()` tạo nội dung UTF-8 trong file tạm. `path.open()` trả file object, và `file.read()` đọc text từ vị trí hiện tại đến hết file. `with` gọi phần dọn dẹp khi khối kết thúc, kể cả khi có exception. `TemporaryDirectory` trong ví dụ chỉ giúp code chạy độc lập; bài học chính là thời gian file được mở nằm trong khối `with` bên trong.

`read()` không tự xóa newline cuối nội dung; ở đây `strip()` bỏ phần whitespace ấy trước khi in. Nếu cần giữ nguyên mọi ký tự trong file, đừng gọi `strip()` theo thói quen. Cũng cần phân biệt mode đọc và mode ghi: mở một file ở mode ghi có thể thay nội dung cũ. Hãy đọc rõ mode trước khi chạy code trên một file quan trọng.

Trong bài thực hành, file tạm đã được tạo từ input. Bạn cần mở nó, đọc đúng text và để `with` đóng file. Khi gặp traceback ở phần đọc file, hãy xem exception đến từ đường dẫn, encoding hay operation trên file object; ba nguyên nhân đó cần cách xử lý khác nhau.

## File object giữ vị trí đọc

`file.read()` đọc từ vị trí hiện tại đến cuối file. Sau lần đọc đầu, vị trí ở cuối nên `file.read()` lần nữa thường trả string rỗng; nội dung file không bị xóa. `seek(0)` có thể đưa vị trí về đầu, nhưng đọc theo luồng một lần thường đơn giản hơn. `for line in file` duyệt từng dòng mà không cần giữ toàn bộ nội dung trong một string lớn. Với file dài, lựa chọn giữa đọc toàn bộ và đọc từng dòng ảnh hưởng tới memory.

Text file có hai lớp: bytes được lưu trên đĩa và string Python trong chương trình. `encoding="utf-8"` nói cho Python cách giải mã bytes khi đọc và mã hóa string khi ghi. Encoding sai có thể gây `UnicodeDecodeError` dù đường dẫn đúng và file tồn tại. Newline là ký tự thật trong nội dung. `read().strip()` bỏ whitespace ở cả hai đầu; nếu khoảng trắng đầu dòng có ý nghĩa, hãy dùng thao tác hẹp hơn như `rstrip("\n")` hoặc giữ nguyên text. Không nên bỏ ký tự chỉ vì output ví dụ nhìn gọn hơn.

## Mode là một quyết định về data

Mode mặc định là đọc text. Mode `"w"` ghi và thay nội dung cũ ngay khi mở; `"a"` thêm vào cuối; `"x"` chỉ tạo file mới và báo lỗi nếu file đã tồn tại. Nếu một báo cáo cũ không được phép ghi đè, `"x"` thể hiện quy tắc ấy rõ hơn `"w"`. Nếu muốn cập nhật file hiện có, chỉ append khi thực sự muốn giữ toàn bộ nội dung trước. Chọn mode không phải thao tác phụ sau khi đã viết logic; nó quyết định điều gì xảy ra với data hiện có.

`Path` mô tả vị trí chứ không đảm bảo file tồn tại. `path.open()` mới thử truy cập và có thể raise `FileNotFoundError` hoặc `PermissionError`. `with` bảo đảm đóng file đã mở khi khối kết thúc; nó không tự sửa đường dẫn sai. Nếu gọi `read()` hai lần trên cùng file object, lần thứ hai rỗng vì vị trí đọc; nếu lần đọc đầu raise exception, `with` vẫn đóng file vì quản lý vòng đời. Hai kết quả này đến từ hai cơ chế khác nhau, nên khi debug cần biết mình đang kiểm tra vị trí đọc hay việc dọn tài nguyên.
## Biến thể: đọc hai lần không quay về đầu

File object giữ vị trí đọc. Lần đầu lấy hết text, lần thứ hai gặp cuối file và trả string rỗng:

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "notes.txt"
    path.write_text("A\n", encoding="utf-8")
    with path.open(encoding="utf-8") as file:
        print(repr(file.read()))
        print(repr(file.read()))
        file.seek(0)
        print(repr(file.read()))
```

```text
'A\n'
''
'A\n'
```

`repr` cho thấy newline thật trong string. `seek(0)` đưa vị trí đọc về đầu; file chưa bị xóa hay thay đổi. Với file lớn, thường duyệt từng dòng thay vì `read()` toàn bộ rồi quay lại.

## Ba lỗi cần phân biệt

**Đường dẫn không có file.** `Path` chỉ biểu diễn vị trí; nó chưa mở hay tạo file:

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "missing.txt"
    path.read_text(encoding="utf-8")
```

```text
FileNotFoundError: [Errno 2] No such file or directory
```

Sửa đường dẫn hoặc tạo file trước khi đọc. Nếu thiếu file là trường hợp bình thường, dùng `path.exists()` để quyết định behavior, nhưng nhớ trạng thái trên đĩa có thể đổi giữa lúc kiểm tra và lúc mở. Catch đúng `FileNotFoundError` khi cần xử lý chắc chắn.

**Dùng file object sau khi rời `with`.** `with` đã đóng file đúng như dự định:

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "notes.txt"
    path.write_text("A", encoding="utf-8")
    with path.open(encoding="utf-8") as file:
        text = file.read()
    print(file.read())
```

```text
ValueError: I/O operation on closed file.
```

Sửa bằng cách dùng `text` đã lưu sau `with`, hoặc đặt mọi operation cần file object trong block. `with` quản lý vòng đời object, không giữ nó mở cho code phía sau.

**Mở mode `"w"` khi chỉ muốn đọc.** Mode ghi thay nội dung cũ ngay khi mở:

```python
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    path = Path(directory) / "notes.txt"
    path.write_text("original", encoding="utf-8")
    with path.open("w", encoding="utf-8") as file:
        file.write("new")
    print(path.read_text(encoding="utf-8"))
```

```text
new
```

Code không báo lỗi nhưng `original` đã mất. Nếu chỉ đọc, dùng mode mặc định hoặc `"r"`; nếu muốn thêm mà giữ nội dung, dùng `"a"` theo đúng contract. Chọn mode trước khi chạy trên data quan trọng.

## Trường hợp biên và giới hạn

File rỗng làm `read()` trả `""`; đây khác `FileNotFoundError`. `strip()` bỏ cả khoảng trắng đầu/cuối, có thể xóa dữ liệu có ý nghĩa; chỉ dùng khi thật sự muốn loại whitespace ấy. Đường dẫn tương đối dựa vào working directory. Với text không phải UTF-8, đọc bằng `encoding="utf-8"` có thể báo `UnicodeDecodeError`; bạn cần biết encoding nguồn, không chỉ đổi tùy tiện để lỗi biến mất. `with` đóng file kể cả khi thân block raise exception, nhưng không bảo đảm operation ghi đã hợp lệ về mặt business.

## Đọc đến hết mà không làm mất dòng trống

```python
from io import StringIO

with StringIO("first\n\nthird\n") as source:
    for line in source:
        print(repr(line))
```

Output biểu diễn ba string: `'first\n'`, `'\n'`, `'third\n'`. Dòng trống vẫn có ký tự xuống dòng. Với readline(), chỉ string rỗng `''` mới báo hết file; một dòng chỉ có newline không phải EOF.

### strip có thể xóa nhiều hơn phần xuống dòng

strip bỏ khoảng trắng ở cả hai đầu, gồm cả khoảng trắng có thể là dữ liệu. Nếu chỉ muốn bỏ newline, hãy chọn thao tác phù hợp như rstrip("\n") rồi quyết định riêng việc xử lý khoảng trắng. Không dùng một phép chuẩn hóa cho mọi loại file.

Mode w có thể làm mất nội dung cũ ngay khi mở thành công, trước khi bạn ghi xong bản mới. Mode a nối thêm; mode r đọc. Với file thật, chỉ rõ encoding khi định dạng yêu cầu UTF-8 và dùng with để đóng file kể cả khi parse bị lỗi.

Ví dụ dùng StringIO để bạn thử ngay mà không tạo file trên máy; file text thật cũng được duyệt theo từng dòng theo cùng ý tưởng. File quá lớn không cần được read toàn bộ chỉ để tính một tổng có thể cập nhật dần.

## Tóm tắt

- `Path` mô tả đường dẫn; `open` hoặc `read_text` mới truy cập file.
- `with` giới hạn vòng đời file object và đóng nó khi rời block.
- `read()` tiến vị trí đọc tới cuối; `seek(0)` có thể quay về đầu.
- Chọn mode đọc/ghi rõ ràng vì `"w"` thay nội dung cũ.
- Phân biệt file rỗng, file vắng mặt và lỗi encoding.

Bài tiếp theo đọc CSV thành các record và kiểm tra dữ liệu từng cột trước khi tính.
