---
schema_version: 1
title: "Bọc hàm với decorator và wraps"
description: "Bổ sung hành vi quanh lời gọi và giữ metadata hàm gốc."
id: python-advanced-decorators
order: 11
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-closures"]
runtime_target: CPython 3.12
---

# Bọc hàm với decorator và wraps

## Một hành vi phụ cần dùng quanh nhiều hàm

Bạn muốn ghi nhận mỗi lần một thao tác được chạy. Nếu thêm cùng lệnh thông báo vào mọi hàm, phần tính chính bị trộn với hành vi phụ và thay mẫu thông báo phải sửa nhiều nơi. Ta cần một cách đặt hành vi quanh lời gọi mà vẫn dùng lại hàm gốc.

Một **decorator** nhận một đối tượng, thường là hàm, rồi trả đối tượng thay thế. Trong ví dụ, `trace` nhận `func`, tạo `wrapper` có thêm thông báo và trả hàm bọc. Closure giúp `wrapper` nhớ `func` sau khi `trace` kết thúc.

```text
Nơi gọi award(10)
       ↓
wrapper nhận đối số
       ↓ in running
func(10) chạy hàm gốc
       ↓ nhận 15
wrapper trả 15 về nơi gọi
```

Cú pháp `@trace` phía trên định nghĩa hàm tương ứng với việc định nghĩa hàm rồi gán `award = trace(award)`. Tên `award` sau đó trỏ tới đối tượng do decorator trả về. Hiểu phép biến đổi này giúp cú pháp `@` không trở thành một ký hiệu khó đoán.

`*args` và `**kwargs` gom các đối số của nơi gọi; khi đưa lại vào `func(*args, **kwargs)`, chúng được mở ra để chuyển tiếp. Hàm bọc vì thế có thể phục vụ nhiều chữ ký gọi thay vì chỉ một tham số điểm.

## Theo dõi một lần chạy

```python
from functools import wraps
def trace(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print("running")
        return func(*args, **kwargs)
    return wrapper

@trace
def award(score):
    return score + 5

print(award(10))
print(award.__name__)
```

```text
running
15
award
```

Khi gọi award(10), wrapper in running rồi chuyển 10 tới hàm gốc. Hàm gốc trả 15. Dòng return trong wrapper gửi 15 tiếp cho nơi gọi. Dòng in cuối vẫn thấy tên award nhờ wraps.

## Viết tường minh phép gán mà ký hiệu @ đại diện

Đoạn mã không dùng cú pháp `@` cho hàm nghiệp vụ. Ta gọi decorator rồi gán lại tên để thấy đúng cơ chế thay thế. Hàm bọc ghi thông báo trước và sau một phép tính, đồng thời giữ nguyên giá trị trả về.

```python
from functools import wraps

def trace(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print("before")
        result = func(*args, **kwargs)
        print("after")
        return result
    return wrapper

def double(value):
    return value * 2

double = trace(double)
print(double(3))
```

```text
before
after
6
```

`before` và `after` bao quanh việc tính, rồi nơi gọi in 6. Nếu hàm gốc gây lỗi, lệnh `after` trong cách viết này không chạy. Muốn một hành động luôn thực hiện khi rời lời gọi, cần `finally`; đừng nhầm dòng sau lời gọi với một bảo đảm dọn tài nguyên.

## Chuyển tiếp cả kết quả, không chỉ lời gọi

Nếu bỏ `return` trước `func(...)`, hàm gốc vẫn chạy nhưng kết quả bị bỏ qua. Người gọi nhận `None` từ wrapper. Một decorator đúng cho mục đích này phải giữ được giao diện sử dụng, bao gồm đối số, kết quả và cách ngoại lệ truyền ra.

Decorator trong bài chỉ xử lý hàm đồng bộ. Một hàm `async` cần hàm bọc phù hợp để `await` công việc bên trong nếu muốn bao quanh quá trình thực thi thật. Việc dùng cùng cú pháp `@` không tự làm mọi wrapper thích hợp với mọi loại callable.

## Giữ thông tin để gỡ lỗi và đọc tài liệu

Nếu không dùng `functools.wraps`, tên và docstring nhìn từ ngoài có thể thuộc về wrapper. `@wraps(func)` sao chép các thông tin cần thiết và thiết lập liên kết `__wrapped__` tới hàm gốc. Vì thế ví dụ vẫn in tên `award`. Nó không tự bảo đảm hành vi wrapper đúng, cũng không thay thế việc chuyển tiếp đối số và kết quả.

Khi chồng decorator, thứ tự áp dụng ảnh hưởng kết quả. Với `@outer` trên `@inner`, hàm được biến thành `outer(inner(function))`. Hành vi gần định nghĩa được áp dụng trước trong bước tạo, còn khi gọi, lớp bọc ngoài thường được đi vào trước.

Chỉ dùng decorator khi hành vi lặp lại có ranh giới rõ. Nếu người đọc phải đi qua nhiều lớp bọc mới biết một hàm làm gì, một lời gọi tường minh có thể tốt hơn. Các bài tiếp theo chuyển sang tác vụ có thời gian chờ, nơi hiểu đúng thời điểm chạy trở nên đặc biệt quan trọng.
