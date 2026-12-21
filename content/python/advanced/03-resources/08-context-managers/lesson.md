---
schema_version: 1
title: "Tạo context manager với contextlib"
description: "Chạy việc dọn dẹp khi thoát khối with kể cả lúc có lỗi."
id: python-advanced-context-managers
order: 12
status: published
estimated_minutes: 33
time_breakdown:
  reading: 15
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-itertools"]
runtime_target: CPython 3.12
---

# Tạo context manager với contextlib

## Điều bạn cần làm được

Bạn cần thiết kế vòng đời tài nguyên bao phủ cả thành công, exception và thoát sớm; phân biệt cleanup với hoàn tất nghiệp vụ thành công.

## Mở một thứ thì phải biết lúc nào đóng

File, kết nối và một số tài nguyên khác có vòng đời: ta lấy chúng để làm việc rồi cần trả lại, kể cả khi code giữa chừng báo lỗi. `with` diễn đạt ranh giới ấy ngay trong cấu trúc chương trình. Khi đi vào khối, context manager chuẩn bị tài nguyên; khi rời khối, nó dọn dẹp.

Một class có thể tự định nghĩa `__enter__` và `__exit__`. Nếu chỉ cần quản lý một đoạn ngắn quanh phần thân, `contextlib.contextmanager` cho phép viết cùng ý tưởng bằng generator. Phần trước `yield` chạy lúc vào; phần sau chạy lúc ra.

## Theo dõi ba thời điểm của `with`

Một khối `with` có đường vào, phần thân và đường ra. Với context manager dạng class, Python gọi `__enter__` trước phần thân và `__exit__` khi rời khối. `__enter__` có thể trả object cho biến sau `as`; chính object ấy được dùng trong thân khối. Với `@contextmanager`, phần trước `yield` đóng vai trò đường vào, value được `yield` là value gắn cho `as`, và phần sau `yield` đóng vai trò đường ra. Cả hai cách đều diễn đạt cùng một ranh giới sở hữu tài nguyên.

Nếu phần thân raise exception, Python vẫn chuyển quyền điều khiển về context manager để dọn dẹp. Trong generator có `try/finally`, khối `finally` chạy rồi exception tiếp tục ra ngoài. Điều này không có nghĩa mọi lỗi đều được chữa: tài nguyên được trả lại, còn caller vẫn cần quyết định xử lý lỗi công việc. Với context manager dạng class, `__exit__` nhận thông tin exception và có thể trả truthy để chặn nó; hãy làm điều đó chỉ khi việc chặn lỗi là một phần rõ ràng của contract.

## `finally` giữ lời hứa dọn dẹp

```python
from contextlib import contextmanager

@contextmanager
def session():
    print("open")
    try:
        yield
    finally:
        print("close")

with session():
    print("work")
```

```text
open
work
close
```

`yield` chuyển quyền điều khiển cho thân khối `with`. Khi khối kết thúc, code trong `finally` chạy. Nếu thân khối raise exception, `finally` vẫn chạy trước khi exception tiếp tục đi ra ngoài. Đây là lý do không nên đặt việc dọn dẹp chỉ sau một lời gọi có thể thất bại mà không có `finally`.

## Context manager không tự nuốt lỗi

Trong ví dụ trên, `session` không bắt và bỏ exception. Nó chỉ bảo đảm `close` được in trước khi lỗi tiếp tục. Một context manager có thể chọn xử lý lỗi, nhưng điều đó phải là quyết định rõ ràng; im lặng nuốt lỗi dễ làm người gọi tưởng công việc đã thành công.

`with open(...)` dùng đúng cơ chế này để đóng file. Khi tự viết context manager, hãy hỏi tài nguyên được lấy ở đâu, phần nào cần chạy chắc chắn khi ra khỏi khối, và ai chịu trách nhiệm xử lý lỗi. Ba câu hỏi ấy quan trọng hơn việc thuộc lòng decorator hay special method.

## Sở hữu tài nguyên phải có một nơi rõ ràng

Một file được mở trong `with open(...)` sẽ được đóng khi khối kết thúc. Nếu bạn trả file object ra ngoài và cố đọc sau khối, bạn đang dùng nó sau thời hạn sống. Tương tự, một generator lười đọc file có thể được tạo bên trong khối nhưng chỉ bắt đầu đọc sau khi file đã đóng. Khi thiết kế function trả dữ liệu từ tài nguyên, hãy quyết định function sẽ trả một kết quả đã đọc xong, hay trả một iterator mà caller phải dùng trong ranh giới đang mở. Cả hai đều hợp lý nếu ownership rõ.

Với nhiều tài nguyên, thứ tự dọn dẹp cũng quan trọng. Các context manager lồng nhau đóng theo chiều ngược với lúc mở. Nếu kết nối được mở trước transaction, transaction phải kết thúc trước rồi kết nối mới đóng. Cấu trúc `with` cho thấy thứ tự ấy bằng indentation, giúp người đọc kiểm tra vòng đời dễ hơn nhiều dòng `close()` rải rác.

## Dọn dẹp không chỉ là đóng file

Context manager còn có thể khôi phục trạng thái tạm thời, giải phóng lock, kết thúc transaction hoặc ghi thời gian thực hiện. Điểm chung là có một cặp hành động phải bao quanh phần thân, kể cả khi phần thân không thành công. Tuy nhiên, một `@contextmanager` phải `yield` đúng một lần trên đường chạy bình thường; nếu không, `with` không có điểm để giao quyền điều khiển cho phần thân.

Tự kiểm tra: nếu thay `print("work")` bằng một lệnh raise lỗi, `"close"` vẫn xuất hiện trước khi exception đến caller. Lý do là `finally` chạy trong đường ra của `with`; nó bảo đảm dọn dẹp nhưng không xử lý lỗi thay caller.
## Biến thể: lỗi trong body vẫn chạy cleanup

Bọc caller bằng `try/except` để quan sát thứ tự rõ mà không làm ví dụ kết thúc bằng traceback:

```python
from contextlib import contextmanager

@contextmanager
def session():
    print("open")
    try:
        yield "resource"
    finally:
        print("close")

try:
    with session() as resource:
        print(resource)
        raise ValueError("failed")
except ValueError as error:
    print(error)
```

```text
open
resource
close
failed
```

Value sau `yield` trở thành `resource` trong thân `with`. Exception đẩy execution ra khỏi thân, `finally` in `close`, rồi caller mới bắt `ValueError` và in `failed`. Cleanup và xử lý lỗi là hai trách nhiệm khác nhau.

## Ba lỗi khi tự viết context manager

**Không tới `yield`.** `@contextmanager` cần một điểm giao quyền cho thân `with`:

```python
from contextlib import contextmanager

@contextmanager
def session():
    print("open")
    if True:
        return
    yield

with session():
    print("work")
```

```text
open
RuntimeError: generator didn't yield
```

Sửa bằng cách bảo đảm đường vào thành công sẽ tới đúng một `yield`. Nếu bước chuẩn bị thất bại, raise exception có ý nghĩa thay vì return lặng lẽ; body không thể chạy khi chưa có resource.

**`yield` hai lần.** Body của `with` chỉ có một lần vào và một lần ra; generator không được giao thêm resource sau khi body xong:

```python
from contextlib import contextmanager

@contextmanager
def session():
    yield "first"
    yield "second"

with session() as value:
    print(value)
```

```text
first
RuntimeError: generator didn't stop
```

Sửa bằng một `yield`, đặt cleanup phía sau nó trong `finally`. Nếu cần nhiều resources, gom chúng vào một tuple hoặc dùng các context managers lồng nhau.

**Nuốt lỗi của body mà không chủ ý.** Catch rồi `pass` làm caller tưởng work đã thành công:

```python
from contextlib import contextmanager

@contextmanager
def session():
    try:
        yield
    except ValueError:
        print("ignored")

with session():
    raise ValueError("failed")
print("after")
```

```text
ignored
after
```

Nếu context chỉ cần cleanup, dùng `finally` hoặc raise lại sau khi ghi log. Chỉ chặn lỗi khi chính contract của context manager nói nó sẽ xử lý lỗi ấy.

## Trường hợp biên và ownership

Nếu bước lấy resource raise trước `yield`, body `with` không chạy; việc dọn phần đã lấy dở vẫn do context manager chịu trách nhiệm. Nếu body chạy bình thường, `finally` vẫn dọn. Nếu body raise, `finally` dọn rồi lỗi tiếp tục ra ngoài trừ khi bạn chủ ý chặn. Context managers lồng nhau thoát theo thứ tự ngược lúc vào. Với file hoặc lock, không trả object sống ngắn ra ngoài rồi dùng sau `with`; hãy trả data đã xử lý hoặc cho caller dùng iterator trong vòng đời context còn mở.

## Cleanup phải chạy kể cả khi phần sử dụng bị lỗi

```python
from contextlib import contextmanager

@contextmanager
def session():
    print("open")
    try:
        yield "resource"
    finally:
        print("close")

with session() as resource:
    print(resource)
```

Output là `open`, `resource`, `close`. Với contextmanager, code trước yield chuẩn bị tài nguyên; value yield được gán cho biến sau as; finally dọn dẹp khi rời with, kể cả khi body raise.

### Không nuốt lỗi chỉ để luôn cleanup

finally đủ để làm cleanup mà vẫn cho exception truyền tiếp. Nếu bắt exception quanh yield rồi không raise lại, bạn có thể khiến caller tưởng body đã thành công. Việc cố ý suppress lỗi cần một contract rõ, không phải tác dụng phụ của một except rộng.

Context manager đồng bộ cần yield đúng một lần. Nó cũng không tự tạo transaction: mở và đóng file không hoàn tác các bytes đã ghi trước một lỗi. Muốn “tất cả hoặc không gì cả” cần thêm cơ chế phù hợp như ghi file tạm rồi thay thế, hoặc transaction do database hỗ trợ. Vòng đời tài nguyên và tính nguyên tử là hai lời hứa khác nhau.

## Tóm tắt

- `with` cho resource một ranh giới vào, dùng và ra rõ ràng.
- Với `@contextmanager`, code trước `yield` chuẩn bị; `yield` giao value; `finally` dọn.
- Cleanup vẫn chạy khi body raise exception.
- Một context manager dạng generator phải `yield` đúng một lần trên đường thành công.
- Đừng nuốt lỗi body trừ khi việc xử lý lỗi thuộc contract công khai.

Bài tiếp theo xét một ranh giới dữ liệu khác: encode text thành bytes rồi decode theo UTF-8.
