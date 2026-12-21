---
schema_version: 1
title: "Bọc hàm với decorator và wraps"
description: "Bổ sung hành vi quanh lời gọi và giữ metadata hàm gốc."
id: python-advanced-decorators
order: 15
status: published
estimated_minutes: 33
time_breakdown:
  reading: 15
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-closures"]
runtime_target: CPython 3.12
---

# Bọc hàm với decorator và wraps

Một function là object: ta có thể giữ nó dưới một name khác, truyền nó vào function khác, rồi gọi nó sau. **Decorator** dùng khả năng ấy để nhận một function và trả về một function thay thế. Cú pháp `@decorator` chỉ là cách viết ngắn cho phép gán lại name của function.

## Điều bạn cần làm được

Bạn cần theo dõi function nào được thay thế khi áp dụng decorator và giữ contract về argument, return value, metadata và exception.

## Đọc wrapper trước khi đọc dấu `@`

```python
from functools import wraps

def trace(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        print("calling", function.__name__)
        return function(*args, **kwargs)
    return wrapper

@trace
def greet(name):
    return f"Hello, {name}"

print(greet("Maya"))
```

```text
calling greet
Hello, Maya
```

Khi định nghĩa `greet`, Python đưa function ấy cho `trace()` và gắn name `greet` với `wrapper` được trả về. Sau đó, `greet("Maya")` thực chất đi vào wrapper. Wrapper in một dòng, gọi function gốc với đúng arguments, rồi **return** kết quả gốc. Nếu quên `return`, caller sẽ nhận `None` dù function gốc đã tạo string đúng.

`*args` và `**kwargs` giúp wrapper chuyển tiếp positional và keyword arguments mà không phải đoán signature của mọi function được bọc. `@wraps(function)` giữ metadata như `__name__` và docstring của function gốc; thiếu nó, công cụ introspection có thể chỉ thấy tên `wrapper`.

## Bóc cú pháp `@` thành phép gán

Để hiểu decorator, tạm viết nó không có dấu `@`: sau khi định nghĩa function `greet`, Python thực hiện tương đương `greet = trace(greet)`. Name `greet` từ đó trỏ tới wrapper do `trace` trả về. Function gốc vẫn tồn tại vì wrapper giữ reference tới nó trong closure. Khi caller gọi `greet("Maya")`, wrapper chạy trước, rồi gọi function gốc. Việc đọc phép gán ấy làm rõ decorator là một bước thay object được gắn với name, không phải một “chú thích” chỉ để trang trí code.

Decorator factory là một tầng nữa: `@limit(3)` trước hết gọi `limit(3)` để lấy decorator, rồi decorator nhận function. Nếu bạn chưa vững decorator đơn, hãy đếm số function và thời điểm gọi ở từng tầng trước khi viết loại có parameter. Nhiều lỗi “chạy quá sớm” xuất phát từ việc gọi function trong lúc định nghĩa thay vì trả về wrapper để gọi về sau.

## Decorator chạy ở hai thời điểm

Phần ngoài `trace(function)` chạy khi function được định nghĩa và decorator được áp dụng. Phần trong `wrapper(...)` chạy **mỗi khi** caller gọi function đã được bọc. Phân biệt hai thời điểm này giúp bạn tìm lỗi khi một dòng in xuất hiện quá sớm hoặc state được dùng chung qua nhiều lời gọi.

Decorator phù hợp với behavior bao quanh một lời gọi, như ghi nhận thông tin hoặc kiểm tra điều kiện chung. Nó không nên âm thầm thay đổi ý nghĩa của kết quả nếu caller không được báo. Ở phần Concurrency, bạn sẽ thấy các function bất đồng bộ cũng là object, nhưng wrapper dành cho chúng phải tôn trọng `await`.

## Wrapper phải giữ hợp đồng của function gốc

`*args` thu các positional arguments vào tuple; `**kwargs` thu keyword arguments vào dict. `function(*args, **kwargs)` chuyển chúng về đúng dạng lời gọi. Nhưng chuyển arguments mới là một nửa hợp đồng. Wrapper cũng phải trả kết quả hoặc raise exception phù hợp. Một decorator ghi log mà quên `return` khiến mọi caller nhận `None`; một decorator bắt mọi exception rồi trả giá trị mặc định có thể che lỗi quan trọng. Hãy viết rõ behavior bổ sung trước và sau lời gọi gốc, và xác định có chủ đích việc thay đổi return value hay exception.

`@wraps(function)` sao chép metadata hữu ích như `__name__`, `__doc__`, đồng thời đặt `__wrapped__` trỏ tới function gốc. Điều này hỗ trợ tài liệu, introspection và công cụ test. Nó không tự bảo đảm wrapper có cùng behavior; phần đó vẫn phụ thuộc code bạn viết. Nếu decorator bọc nhiều tầng, mỗi tầng nên giữ metadata để người đọc và công cụ lần ngược được.

## Trật tự nhiều decorator

Với hai decorator `@outer` và `@inner` trên cùng một function, Python áp dụng `inner` trước rồi `outer`: name cuối nhận `outer(inner(function))`. Khi gọi, wrapper ngoài bắt đầu trước, sau đó mới đến wrapper trong. Trật tự này có thể ảnh hưởng kết quả: kiểm tra quyền trước khi cache khác với cache trước khi kiểm tra quyền. Vì vậy đọc từ dưới lên khi xét lúc định nghĩa, rồi từ trên xuống khi xét đường gọi.

Tự kiểm tra: nếu bỏ `return` trước `function(*args, **kwargs)`, dòng đầu vẫn là `calling greet` nhưng dòng sau là `None`. Nếu bỏ `@wraps`, lời gọi vẫn trả `Hello, Maya`, còn `greet.__name__` sẽ là `wrapper`. Hai thay đổi chạm vào hai trách nhiệm khác nhau.
## Biến thể: bỏ dấu @ để nhìn phép gán

Decorator là function nhận function. Ta có thể viết phép gán tường minh và nhận cùng behavior:

```python
def trace(function):
    def wrapper(name):
        print("calling")
        return function(name)
    return wrapper

def greet(name):
    return f"Hello, {name}"

greet = trace(greet)
print(greet("Maya"))
```

```text
calling
Hello, Maya
```

`trace(greet)` chạy khi gán lại name; `wrapper("Maya")` chạy khi caller gọi name sau đó. Function gốc không biến mất vì wrapper giữ reference tới nó trong closure. Dấu `@trace` chỉ gom hai bước định nghĩa và gán lại cho dễ đọc.

## Ba lỗi trong wrapper

**Quên return kết quả gốc.** Wrapper vẫn gọi function và có thể in log, nhưng caller nhận `None`:

```python
def trace(function):
    def wrapper(name):
        print("calling")
        function(name)
    return wrapper

@trace
def greet(name):
    return f"Hello, {name}"

print(greet("Maya"))
```

```text
calling
None
```

Sửa thành `return function(name)`. Nếu decorator có chủ đích đổi return value, hãy nêu contract mới; decorator chỉ ghi log nên phải giữ value cũ.

**Quên chuyển keyword arguments.** Wrapper chỉ nhận positional argument sẽ từ chối lời gọi hợp lệ của function gốc:

```python
def trace(function):
    def wrapper(*args):
        return function(*args)
    return wrapper

@trace
def greet(name):
    return f"Hello, {name}"

print(greet(name="Maya"))
```

```text
TypeError: trace.<locals>.wrapper() got an unexpected keyword argument 'name'
```

Wrapper chỉ nhận `*args`, nên keyword không có chỗ đi vào dù function gốc nhận được. Sửa tổng quát bằng `def wrapper(*args, **kwargs): return function(*args, **kwargs)`. Đừng suy một wrapper dùng được cho mọi function từ một lời gọi positional chạy đúng.

**Bỏ `@wraps` và mất metadata.** Behavior có thể đúng nhưng introspection thấy tên wrapper:

```python
def trace(function):
    def wrapper(*args, **kwargs):
        return function(*args, **kwargs)
    return wrapper

@trace
def greet(name):
    return f"Hello, {name}"

print(greet.__name__)
```

```text
wrapper
```

Sửa bằng `@wraps(function)` ngay trên `wrapper` sau khi import từ `functools`. Metadata không thay output lời chào, nhưng tài liệu, traceback và công cụ inspection sẽ dễ hiểu hơn.

## Trường hợp biên và thứ tự bọc

Một decorator có thể được áp dụng hai lần. Với `@outer` trên `@inner`, Python tạo `outer(inner(function))`; khi gọi, wrapper ngoài chạy trước rồi tới wrapper trong. Nếu wrapper bắt exception hoặc cache result, thứ tự có thể đổi behavior đáng kể. `@wraps` giữ metadata, không tự bảo đảm argument, return value hay exception vẫn đúng. Với async function, wrapper đồng bộ gọi function chỉ nhận coroutine object; muốn giữ đường chạy async, wrapper cần là `async def` và `await` function gốc. Phần concurrency đã cho bạn mô hình await để nhận ra khác biệt này.

## Một wrapper không được làm mất kết quả của function gốc

```python
from functools import wraps

def traced(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        print("calling", function.__name__)
        return function(*args, **kwargs)
    return wrapper

@traced
def double(value):
    return value * 2

print(double(3))
```

Output là `calling double` rồi `6`. Nếu wrapper chỉ gọi function mà quên return, caller sẽ nhận None. Nếu không chuyển tiếp kwargs, các lời gọi theo keyword trước đây hợp lệ có thể bị lỗi.

### Giữ metadata chưa đủ giữ toàn bộ hành vi

wraps hỗ trợ metadata và __wrapped__, nhưng không tự làm wrapper đồng bộ trở thành wrapper async đúng cách. Decorator dùng cho coroutine cần xét lúc await, lúc bắt exception và lúc đo thời gian thực thi, thay vì chỉ đo lúc coroutine object được tạo.

Thứ tự decorator cũng tạo các lớp wrapper khác nhau: @outer trên @inner tương đương outer(inner(function)). Logging, retry và caching có thể tạo tác động rất khác khi đổi thứ tự. Hãy vẽ đường lời gọi đi vào từng lớp rồi đi ra, gồm cả đường exception, trước khi áp dụng nhiều decorator lên một operation có side effect.

## Tóm tắt

- Decorator nhận function và trả function thay thế.
- `@decorator` là cách viết gọn cho phép gán lại function name.
- Wrapper nên chuyển arguments và return value đúng contract gốc.
- `@wraps` giữ metadata để inspection thấy function được bọc.
- Thứ tự nhiều decorators ảnh hưởng đường gọi và có thể đổi behavior.

Bài tiếp theo chuyển sang `asyncio`; hãy nhớ một async function cũng là object nhưng cần `await` để chạy coroutine mà nó tạo.
