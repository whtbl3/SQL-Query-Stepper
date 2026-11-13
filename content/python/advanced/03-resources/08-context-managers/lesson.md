---
schema_version: 1
title: "Tạo context manager với contextlib"
description: "Chạy việc dọn dẹp khi thoát khối with kể cả lúc có lỗi."
id: python-advanced-context-managers
order: 8
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-itertools"]
runtime_target: CPython 3.12
---

# Tạo context manager với contextlib

## Mở được tài nguyên mới chỉ là một nửa công việc

Khi mở tệp, giữ một khóa hoặc bắt đầu một phiên làm việc, chương trình thường cần một thao tác kết thúc tương ứng. Nếu đặt lệnh dọn ở dòng cuối và phần xử lý phía trước gây lỗi, dòng cuối ấy có thể không được chạy.

Ta đã dùng `with` cho tệp để giải quyết việc này. **Context manager** cung cấp quy tắc khi đi vào và rời khỏi một phạm vi sử dụng. Phần gọi tập trung vào công việc bên trong, còn đối tượng quản lý chịu trách nhiệm chuẩn bị và dọn theo giao thức.

```text
Đi vào with
     ↓
Chuẩn bị tài nguyên
     ↓
Chạy thân with ── có thể thành công hoặc gây lỗi
     ↓
Dọn khi rời phạm vi
     ↓
Tiếp tục hoặc truyền lỗi ra ngoài
```

`contextlib.contextmanager` giúp viết một context manager bằng generator. Phần trước `yield` chuẩn bị; tại `yield`, quyền thực thi chuyển sang thân `with`; phần sau xử lý khi thân kết thúc. Generator dùng cho cơ chế này phải yield đúng một lần.

Trong ví dụ, phiên chỉ in `open` và `close` để bạn thấy thứ tự. Chưa có kết nối mạng hay cơ sở dữ liệu thật. Cơ chế cần hiểu là việc dọn vẫn xảy ra khi thân `with` phát sinh `ValueError`.

## Theo dõi một lần chạy

```python
from contextlib import contextmanager
@contextmanager
def session():
    print("open")
    try:
        yield
    finally:
        print("close")

try:
    with session():
        raise ValueError("bad record")
except ValueError:
    print("handled")
```

```text
open
close
handled
```

Ví dụ in open rồi giao quyền chạy cho thân with ở yield. Thân khối báo lỗi, finally in close, sau đó except bên ngoài in handled. Thứ tự này cho thấy dọn dẹp hoàn tất trước lúc nơi gọi xử lý lỗi.

## Giá trị sau as do context manager cung cấp

Một context manager có thể vừa quản lý vòng đời vừa đưa cho thân `with` đối tượng cần sử dụng. Trong phiên bản generator, giá trị ấy nằm sau `yield`. Đoạn minh họa chỉ dùng tên tài nguyên để tập trung vào luồng điều khiển.

```python
from contextlib import contextmanager

@contextmanager
def resource():
    print("enter")
    try:
        yield "sample"
    finally:
        print("exit")

with resource() as name:
    print("using", name)
```

```text
enter
using sample
exit
```

Dòng `using sample` nằm giữa bước vào và bước ra. Tên `name` không phải tên hàm `resource`, mà là giá trị được giao qua `yield`. Với tệp hoặc kết nối thật, giá trị ấy thường là đối tượng có những thao tác mà thân cần gọi trong phạm vi còn hợp lệ.

## Vì sao yield nằm trong try/finally?

Khi thân `with` gây lỗi, ngoại lệ được đưa trở lại generator tại điểm `yield`. Nếu chỉ viết lệnh dọn sau `yield` mà không bảo vệ bằng `finally`, luồng lỗi có thể bỏ qua nó. `finally` bảo đảm phần dọn được chạy khi rời khối theo cơ chế ngoại lệ thông thường.

Vì thế kết quả có thứ tự `open`, `close`, rồi `handled`. Bộ xử lý bên ngoài chỉ nhận lỗi sau khi context manager đã thực hiện phần kết thúc. Nếu bắt lỗi bên trong manager rồi không truyền tiếp, bạn có thể vô tình làm nơi gọi tưởng công việc đã thành công. Chỉ chủ động chặn lỗi khi đó là hành vi đã được thiết kế.

## Giao thức bên dưới cú pháp tiện dụng

Một lớp context manager có thể định nghĩa `__enter__` và `__exit__`. Giá trị từ `__enter__` được gán cho tên sau `as`; phiên bản generator cung cấp giá trị đó qua `yield value`. `__exit__` còn có thể quyết định chặn ngoại lệ, nên cách viết lớp cần hiểu rõ hợp đồng này.

Dọn tài nguyên không đồng nghĩa với khôi phục mọi tác dụng phụ. Đóng tệp không tự xóa các byte đã ghi; kết thúc một phiên không tự trở thành giao dịch rollback. Nếu cần khả năng phục hồi, công việc phải có thiết kế riêng cho điều ấy.

Cơ chế `finally` cũng không phải lời hứa sống sót qua mọi tình huống như tiến trình bị buộc chấm dứt ngay hoặc mất điện. Trong phạm vi thực thi thông thường, nó giúp tránh phụ thuộc vào việc người gọi có nhớ dọn ở từng nhánh hay không.

Bài tiếp theo nhìn kỹ dữ liệu đi qua tài nguyên, đặc biệt sự khác nhau giữa văn bản Python và byte trong tệp hoặc trên mạng.
