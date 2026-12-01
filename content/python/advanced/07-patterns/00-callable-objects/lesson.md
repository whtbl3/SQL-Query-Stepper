---
schema_version: 1
title: "Callable objects"
description: "Dùng `__call__` để object giữ state và vẫn gọi được như function."
id: python-advanced-callable-objects
order: 16
status: published
estimated_minutes: 36
time_breakdown:
  reading: 16
  practice: 15
  quiz: 5
prerequisites: ["python-advanced-decorators"]
runtime_target: CPython 3.12
---

# Callable objects

## Điều bạn cần làm được

Bạn cần chọn callable object khi hành vi cần state hoặc cấu hình riêng và phân biệt state giữa các lần gọi với state giữa các instance.

## Function không phải thứ duy nhất gọi được

Ta đã quen với `function(argument)`. Trong Python, một instance cũng có thể dùng cú pháp ấy nếu class của nó định nghĩa special method `__call__`. Khi đó instance là một **callable object**.

```python
class Prefixer:
    def __init__(self, prefix: str):
        self.prefix = prefix

    def __call__(self, text: str) -> str:
        return self.prefix + text

label = Prefixer("tag:")
print(callable(label))
print(label("blue"))
```

```text
True
tag:blue
```

`label("blue")` dẫn tới `Prefixer.__call__(label, "blue")`. Như instance method khác, `self` là instance đang được gọi. Built-in function `callable()` cho biết object có thể dùng cú pháp gọi hay không; nó không bảo đảm mọi argument đều hợp lệ.

## Cú pháp gọi đi qua type

Một instance trở nên callable khi class định nghĩa `__call__`. Trong `label("blue")`, Python tìm special method trên type `Prefixer` rồi truyền `label` làm `self` và `"blue"` làm argument. Đây là cùng cơ chế instance method mà bạn đã học, chỉ được nối với cú pháp ngoặc tròn. Gán một attribute tên `__call__` lên riêng một instance không phải cách đáng tin để biến instance ấy thành callable; special method lookup dành cho operation này dựa vào type.

Built-in `callable(label)` trả `True` vì object hỗ trợ cú pháp gọi. Nó không kiểm tra rằng `label()`, `label(42)` hay mọi bộ argument khác sẽ thành công. Signature của `__call__` vẫn quan trọng. Trong ví dụ, `label("blue")` hợp lệ; gọi thiếu `text` sẽ raise `TypeError`. Khi một API nhận callback, nó thường có thêm contract về arguments và return value, vượt quá câu hỏi Boolean của `callable()`.

## State sống qua nhiều lần gọi

Một callable object có thể giữ state trong instance attributes. Hai instance của cùng class giữ state độc lập, giống những instance đã học trước đó.

```python
class Numberer:
    def __init__(self):
        self.count = 0

    def __call__(self, text: str) -> str:
        self.count += 1
        return f"{self.count}:{text}"

number = Numberer()
print(number("red"))
print(number("blue"))
```

```text
1:red
2:blue
```

Function dùng closure cũng có thể giữ state. Callable class hữu ích khi state cần được đọc rõ qua attributes, khi object cần thêm method như `reset()`, hoặc khi nhiều instance phải có cấu hình riêng. Vì instance gọi được như function, ta cũng có thể truyền nó vào một nơi nhận callable. Bài Strategy tiếp theo sẽ dùng chính khả năng thay thế hành vi ấy.

## State của từng lần gọi và từng instance

`Numberer` có `count` nằm trên instance. Một lần gọi tăng nó trước khi dựng string, nên output đầu có số `1`. Lần gọi sau trên cùng `number` thấy state đã đổi và tạo `2`. Nếu tạo `other = Numberer()`, `other` bắt đầu lại từ `0`. Đây là khác biệt giữa state của một callable instance và class attribute dùng chung: hai instance có cùng code của `__call__` nhưng không chia sẻ `count`.

State làm kết quả của callback phụ thuộc lịch sử lời gọi. Điều đó có thể đúng với counter, cache hoặc rate limiter, nhưng cũng khiến tests cần kiểm soát thứ tự. Một function thuần nhận cùng input và trả cùng output dễ dự đoán hơn. Khi dùng callable object, hãy làm cho state quan trọng dễ thấy qua attribute hoặc method có tên; nếu state phải reset, một `reset()` rõ ràng tốt hơn một phép gán bí mật vào field nội bộ.

## So với closure và function thường

Function thường là lựa chọn gọn khi hành vi không cần state hoặc cấu hình. Closure giữ một ít cấu hình từ scope tạo nó, như ngưỡng lọc ở bài trước. Callable class có ích khi cần nhiều field, nhiều operation trên cùng state, hoặc muốn type annotation và representation rõ ràng cho object cấu hình. Ba cách đều có thể truyền vào nơi cần callable. Chọn cách mà người đọc dễ thấy dữ liệu được giữ ở đâu và khi nào nó thay đổi.

Một callable object không nhất thiết chỉ có `__call__`. Nó có thể có `reset`, `describe` hoặc property để quan sát cấu hình. Nhưng nếu object cần nhiều phương thức với nghĩa khác nhau, việc chỉ gọi nó bằng ngoặc có thể mơ hồ. Hãy đặt tên cho operation chính thật rõ trong class.

Một callback được truyền cho hệ thống khác đôi khi sống lâu hơn object tạo ra nó. Nếu callable instance giữ file hoặc kết nối, hãy xác định ai đóng tài nguyên và khi nào. Cú pháp gọi gọn không xóa trách nhiệm quản lý vòng đời của state.

Tự kiểm tra: sau hai lần gọi `number` trong ví dụ, tạo `other = Numberer()` rồi gọi `other("green")` sẽ trả `"1:green"`. `other.count` độc lập với `number.count` dù cả hai dùng cùng method `__call__`.
## Biến thể: hai counter là hai state độc lập

Tạo hai instance làm rõ `count` thuộc object nào:

```python
class Numberer:
    def __init__(self):
        self.count = 0

    def __call__(self, text):
        self.count += 1
        return f"{self.count}:{text}"

first = Numberer()
second = Numberer()
print(first("red"))
print(first("blue"))
print(second("green"))
```

```text
1:red
2:blue
1:green
```

`first` đã gọi hai lần nhưng `second` mới gọi lần đầu. Cùng một implementation của `__call__` phục vụ cả hai, còn mỗi instance có `self.count` riêng. Khi test callback có state, tạo instance mới cho từng test để không phụ thuộc lịch sử lời gọi trước.

## Ba lỗi ở cú pháp gọi và state

**Gọi instance không có `__call__`.** Một method tên khác không tự biến instance thành callable:

```python
class Prefixer:
    def format(self, text):
        return "tag:" + text

label = Prefixer()
print(label("blue"))
```

```text
TypeError: 'Prefixer' object is not callable
```

Sửa bằng `label.format("blue")`, hoặc định nghĩa `__call__` trên class nếu cú pháp gọi là interface bạn muốn cung cấp. `callable(label)` sẽ là `False` trong version này.

**Thiếu argument của `__call__`.** `callable()` chỉ cho biết cú pháp gọi được hỗ trợ, không xác nhận lời gọi cụ thể đúng signature:

```python
class Prefixer:
    def __call__(self, text):
        return "tag:" + text

label = Prefixer()
print(callable(label))
print(label())
```

```text
True
TypeError: Prefixer.__call__() missing 1 required positional argument: 'text'
```

Sửa bằng `label("blue")`. Nếu callback được truyền cho API khác, đọc rõ API sẽ gọi nó với những arguments nào.

**Đặt counter trên class khi cần state riêng.** Mutation qua tên class làm mọi instance nhìn cùng count:

```python
class Numberer:
    count = 0

    def __call__(self):
        Numberer.count += 1
        return Numberer.count

first = Numberer()
second = Numberer()
print(first(), second(), first.count)
```

```text
1 2 2
```

Nếu mỗi numberer cần đếm riêng, đặt `self.count = 0` trong `__init__` và tăng `self.count` trong `__call__`. Nếu mục tiêu là bộ đếm toàn cục của class, version này có thể đúng; phải chọn theo contract.

## Trường hợp biên và giới hạn

Một callable object có thể nhận input rỗng nếu `__call__` cho phép, nhưng có thể trả kết quả như chỉ có prefix; hãy định nghĩa rule ấy. `callable(obj)` không chứng minh callback return đúng type, không raise lỗi, hoặc không có side effect. State của instance có thể bị chia sẻ nếu cùng một callable object được truyền vào nhiều nơi; hai caller khi ấy cùng tăng một counter. Nếu cần behavior thuần và không có state, một function thường đơn giản hơn. Nếu cần reset, thêm method `reset()` rõ ràng thay vì mong tạo lại object ở một nơi khó thấy.

## Một operation mang theo cấu hình

```python
class Multiplier:
    def __init__(self, factor):
        self.factor = factor
        self.calls = 0

    def __call__(self, value):
        self.calls += 1
        return value * self.factor

double = Multiplier(2)
print(double(3), double(4))
print(double.calls)
```

Output là `6 8` rồi `2`. Cú pháp lời gọi giống function, nhưng object còn giữ factor và số lần đã gọi. Một instance Multiplier khác có counter riêng.

### State làm contract phức tạp hơn

Nếu caller dùng cùng instance qua nhiều tác vụ, calls là state được chia sẻ. Với thread hoặc những cập nhật tách qua await, bạn phải xét cách bảo vệ hay tránh state dùng chung. Callable không có nghĩa function thuần.

Nếu chỉ cần một phép nhân cố định không cần quan sát state, closure hoặc function thường có thể đủ. Callable object phù hợp khi cấu hình, reset, thống kê hoặc các operation liên quan cần một nơi rõ ràng.

Khi đưa callable vào một interface, mô tả cả signature và hành vi: một lần gọi có thể được lặp an toàn không, có sửa state không, khi raise thì counter đã tăng hay chưa? Cú pháp obj(...) không nên che những lời hứa caller cần biết.

## Tóm tắt

- Class định nghĩa `__call__` cho phép instance dùng cú pháp ngoặc như function.
- State trong `self` thuộc từng instance và sống qua nhiều lời gọi.
- `callable()` kiểm tra khả năng gọi, không kiểm tra signature hay result contract.
- Class attribute dùng chung sẽ khiến các instance nhìn cùng state nếu sửa qua class.
- Chọn function, closure hay callable class theo mức state cần quản lý.

Bài sau dùng những callable có thể thay thế để áp dụng Strategy và Command mà không buộc caller biết từng implementation.
