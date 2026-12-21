---
schema_version: 1
title: "ABC và Protocol"
description: "Phân biệt hợp đồng qua inheritance với hợp đồng dựa trên cấu trúc."
id: python-advanced-abc-protocol
order: 7
status: published
estimated_minutes: 35
time_breakdown:
  reading: 15
  practice: 15
  quiz: 5
prerequisites: ["python-advanced-duck-typing"]
runtime_target: CPython 3.12
---

# ABC và Protocol

## Điều bạn cần làm được

Bạn cần chọn kiểm soát kế thừa bằng ABC hay mô tả cấu trúc bằng Protocol và biết giới hạn của kiểm tra runtime.

## Một method cùng tên đã là một hợp đồng chưa?

Hai class có thể cùng định nghĩa `format(text)`. Để thay thế được cho nhau, chúng còn phải thống nhất về argument, value trả về và cách xử lý lỗi. Ta gọi tập yêu cầu ấy là một **interface**. Python có nhiều cách diễn đạt interface; hai cách đáng học là `ABC` và `Protocol`.

## ABC: class con phải hoàn thiện method

`ABC` là một class cha có thể khai báo **abstract method**. Class con phải cài đặt method ấy trước khi tạo instance. Ràng buộc được kiểm tra ngay lúc tạo object.

```python
from abc import ABC, abstractmethod

class Formatter(ABC):
    @abstractmethod
    def format(self, text: str) -> str:
        ...

class UpperFormatter(Formatter):
    def format(self, text: str) -> str:
        return text.upper()

print(UpperFormatter().format("hello"))
```

```text
HELLO
```

`Formatter` nói rõ các class con cần `format`. Bản thân `Formatter` chưa có cách format hoàn chỉnh, nên không thể tạo `Formatter()` để dùng. ABC hữu ích khi các class thực sự thuộc cùng một họ và có thể chia sẻ code từ class cha.

## Protocol: chỉ cần đúng cấu trúc

Với `Protocol`, class thực hiện interface không cần ghi tên Protocol trong danh sách class cha. Chỉ cần nó cung cấp đúng method mà Protocol mô tả. Đây là **structural typing**.

```python
from typing import Protocol

class Formattable(Protocol):
    def format(self, text: str) -> str:
        ...

class LowerFormatter:
    def format(self, text: str) -> str:
        return text.lower()

def render(formatter: Formattable, text: str) -> str:
    return formatter.format(text)

print(render(LowerFormatter(), "HELLO"))
```

```text
hello
```

`LowerFormatter` không kế thừa `Formattable`. Type checker vẫn có thể nhận ra method phù hợp. Type hint không tự kiểm tra mọi lời gọi lúc chạy; nếu truyền một object thiếu `format`, lời gọi method vẫn lỗi như bình thường.

## Interface nằm ở nơi sử dụng

Bắt đầu từ `render`: function này cần object có `format(text)` trả về string. Nó không cần biết object được tạo thế nào, lưu state gì hay kế thừa từ đâu. Vì thế interface tốt nên mô tả đúng nhu cầu của nơi sử dụng. Nếu thêm `save`, `reset` và `describe` chỉ vì một formatter cụ thể có các method ấy, ta buộc những implementation khác gánh trách nhiệm mà `render` không dùng.

Interface được xác định từ phần caller cần dùng. Report không cần toàn bộ API mà một formatter tình cờ cung cấp.

![Caller cần formatter.format(total) trả str; nhiều class không cùng cha có thể giữ cùng giao diện.](/images/lessons/python-interfaces.svg)

ABC có thể yêu cầu một họ class hoàn thiện các abstract methods; Protocol mô tả cấu trúc để các implementation không cùng cây kế thừa vẫn được kiểm tra tĩnh. Cả hai không tự chứng minh việc trả đúng tổng, giữ đúng ý nghĩa text hoặc xử lý lỗi theo contract.

Type annotation giúp người đọc và type checker biết ý định, nhưng nó không thay thế kiểm tra behavior. Một class có signature đúng vẫn có thể trả string sai nội dung hoặc phát sinh exception trái với hợp đồng. Tests nên dùng cùng một bộ tình huống cho các implementation: input rỗng, chữ hoa và chữ thường, và dữ liệu không hợp lệ nếu interface có quy định. ABC và Protocol mô tả hình dạng; ý nghĩa của kết quả vẫn phải được viết và thử.

## Chọn cách nào?

Dùng ABC khi muốn quan hệ class cha–class con rõ ràng, dùng chung phần cài đặt, hoặc chặn class chưa hoàn thiện ngay khi tạo instance. Dùng Protocol khi chỉ cần một khả năng và không muốn ép các class vào cùng cây inheritance. Trong cả hai trường hợp, tên method thôi chưa đủ: hành vi mà method cam kết mới là hợp đồng cần giữ.

## Hai thời điểm kiểm tra khác nhau

Với ABC, Python chặn việc tạo instance của class còn abstract method chưa được hoàn thiện. Điều này phát hiện một loại thiếu sót ở runtime. Nhưng việc class con có method đúng tên không bảo đảm logic đúng. Với Protocol, type checker so cấu trúc khi phân tích code; class có thể tham gia mà không tuyên bố kế thừa. Nếu không chạy type checker, annotation chỉ còn là thông tin cho người đọc và công cụ khác. Một object thiếu method vẫn có thể được truyền vào `render` cho tới lúc dòng `formatter.format(text)` chạy và gây lỗi.

Một Protocol thường không cần `@runtime_checkable`. Decorator đó chỉ cho phép một số kiểm tra `isinstance` ở runtime và không kiểm tra đầy đủ signature hay ý nghĩa của method. Dùng nó như xác nhận rằng object “đúng hoàn toàn” sẽ tạo cảm giác an toàn giả. Ranh giới input không tin cậy có thể cần validation riêng.

## Quan hệ class hay khả năng?

ABC phù hợp khi các implementation thực sự thuộc một họ, cùng chia sẻ code hoặc cần lifecycle chung. Protocol phù hợp khi các class vốn độc lập nhưng đều cung cấp một khả năng nhỏ. Một file-like object, một buffer tự viết và một adapter từ thư viện khác có thể cùng có `write` mà không nên bị ép kế thừa cùng class cha. Hãy chọn theo quan hệ trong thiết kế, không theo thói quen chỉ dùng một công cụ.

Tự kiểm tra: `LowerFormatter` trong ví dụ có thể truyền vào `render` dù không kế thừa `Formattable` vì nó có method `format(str)` phù hợp. Nếu bỏ method ấy, static type checker sẽ báo không đáp ứng Protocol; khi chạy, lời gọi trong `render` sẽ raise `AttributeError`.
## Ba lỗi về chỗ hợp đồng được kiểm tra

**Tạo instance của ABC chưa hoàn thiện.** `@abstractmethod` chặn constructor cho tới khi subclass cài đặt method:

```python
from abc import ABC, abstractmethod

class Formatter(ABC):
    @abstractmethod
    def format(self, text):
        ...

Formatter()
```

```text
TypeError: Can't instantiate abstract class Formatter without an implementation for abstract method 'format'
```

Sửa bằng subclass cài `format`, rồi tạo instance của subclass. ABC phát hiện method còn thiếu ở lúc tạo object; nó không chứng minh method được cài đã trả string đúng.

**Tưởng Protocol tự chặn object sai ở runtime.** Annotation giúp type checker, nhưng Python vẫn cho lời gọi đến lúc truy cập method:

```python
from typing import Protocol

class Formattable(Protocol):
    def format(self, text: str) -> str:
        ...

def render(formatter: Formattable):
    return formatter.format("hello")

print(render(object()))
```

```text
AttributeError: 'object' object has no attribute 'format'
```

Sửa bằng cách truyền object có method phù hợp. Nếu dữ liệu đến từ nguồn không tin cậy, validation runtime cũng có thể cần thiết; type hint không thực thi hợp đồng thay cho bạn.

**Dùng `isinstance` với Protocol chưa cho phép runtime check.** Protocol thông thường phục vụ static typing:

```python
from typing import Protocol

class Formattable(Protocol):
    def format(self, text: str) -> str:
        ...

print(isinstance(object(), Formattable))
```

```text
TypeError: Instance and class checks can only be used with @runtime_checkable protocols
```

Nếu thật sự cần phép kiểm tra này, thêm `@runtime_checkable` vào Protocol. Nhưng phép kiểm tra runtime chỉ nhìn sự hiện diện của thành phần cần thiết, không xác nhận signature hoặc behavior đầy đủ; đừng dùng nó như test của cả contract.

## Biến thể: nhiều implementation không cùng cha

Một `UpperFormatter` kế thừa ABC và một `LowerFormatter` chỉ phù hợp Protocol đều có thể được caller dùng qua lời gọi `format`. Điều khác là **lúc phát hiện thiếu method**: ABC chặn class con chưa hoàn chỉnh khi tạo instance; Protocol được type checker phân tích nếu bạn chạy công cụ ấy, còn runtime vẫn có thể nhận object sai cho đến khi method được gọi. Việc một method cùng tên không bảo đảm cả hai cùng xử lý input rỗng hay cùng trả string; một bộ tests dùng chung mới kiểm tra lời hứa behavior ấy.

## Trường hợp biên và giới hạn

Một implementation có `format` nhưng return `None` vẫn có thể qua một kiểm tra hiện diện method; caller ghép string sẽ lỗi về sau. Một Protocol quá rộng buộc class cung cấp method consumer không dùng và khiến interface khó đáp ứng. ABC có ích khi muốn chia code chung hoặc chặn class con chưa đủ method; Protocol hợp khi class độc lập chỉ cần cùng khả năng. `@runtime_checkable` không biến Protocol thành bộ kiểm chứng data hay behavior. Với input không hợp lệ, exception và return contract phải được ghi riêng, rồi kiểm tra bằng test.

## Khi implementation không thuộc quyền kiểm soát của bạn

Một thư viện bên ngoài có object cung cấp read(size) đúng nhu cầu. Nếu API của bạn yêu cầu kế thừa một base class riêng, người dùng có thể phải viết adapter chỉ để thỏa quan hệ danh nghĩa. Protocol cho phép mô tả hành vi cần dùng mà không bắt implementation sửa cây kế thừa.

ABC hữu ích khi bạn muốn một họ class có các điểm mở rộng rõ và muốn ngăn tạo instance khi còn abstract methods. Protocol hữu ích khi caller chỉ cần một cấu trúc giao diện, kể cả object đã tồn tại từ trước.

### Static contract và runtime behavior khác nhau

Type checker có thể kiểm tra method và signature theo annotation, nhưng annotation không tự xác thực input lúc chương trình chạy. Một Protocol được đánh dấu runtime_checkable hỗ trợ một số kiểm tra runtime về hiện diện attribute, không chứng minh method có đúng toàn bộ type và ý nghĩa bạn cần.

Hai implementation có cùng signature vẫn có thể khác về side effect, lỗi hoặc cách xử lý dữ liệu rỗng. Vì vậy, hãy có các ví dụ contract chung cho mọi implementation: cùng đầu vào, cùng loại đầu ra, cùng quy tắc thất bại.

Đừng tạo một interface lớn chỉ vì object hiện tại có nhiều methods. Interface nhỏ theo nhu cầu caller làm việc thay implementation dễ hơn và giúp mỗi dependency có trách nhiệm rõ hơn.

## Tóm tắt

- Interface gồm signature, return value và behavior mà consumer dựa vào.
- ABC chặn tạo instance của class còn abstract method chưa cài.
- Protocol diễn đạt khả năng theo cấu trúc mà không ép inheritance.
- Type hints và runtime checks không tự chứng minh method làm đúng việc.
- Giữ interface nhỏ theo những method consumer thực sự cần.

Bài sau áp dụng interface vào đường phụ thuộc giữa phần xử lý chính và những implementation có thể thay thế.
