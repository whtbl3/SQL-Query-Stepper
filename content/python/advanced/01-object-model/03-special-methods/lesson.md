---
schema_version: 1
title: "Special methods cho repr và equality"
description: "Định nghĩa cách hiển thị và so sánh value objects."
id: python-advanced-special-methods
order: 5
status: published
estimated_minutes: 39
time_breakdown:
  reading: 21
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-descriptors"]
runtime_target: CPython 3.12
---

# Special methods cho repr và equality

Bạn tạo hai `Item` cho cùng một mã sách rồi in chúng để kiểm tra. Nếu chưa định nghĩa cách biểu diễn, output mặc định cho biết type và identity nhưng ít giúp tìm mã sách. Bạn cũng muốn so hai mã bằng `==`; nếu chỉ dựa vào identity, hai instance được tạo riêng sẽ không bằng nhau dù dữ liệu mang cùng ý nghĩa. Python cần class nói rõ cách hiển thị và cách so sánh.

## Điều bạn cần làm được

Bạn cần thiết kế object tuân theo kỳ vọng của các operation chuẩn, đặc biệt khi định nghĩa equality và hashing.

## Những operation quen thuộc đi đâu khi gặp object mới?

`print(obj)`, `repr(obj)` và `a == b` trông như những operation chung của Python. Khi object thuộc class do bạn viết, Python tìm các **special methods** tương ứng trên class để biết phải làm gì. Vì thế việc định nghĩa special method không phải đặt một tên tùy ý: ta đang nối class của mình với cú pháp và built-in functions của ngôn ngữ.

`__repr__` tạo biểu diễn hữu ích khi debug hoặc nhìn object trong REPL. `__str__` ưu tiên cách hiển thị dễ đọc cho người dùng; thiếu nó, Python dùng `__repr__` để thay thế. `__eq__` quyết định ý nghĩa của `==`.

Hãy hình dung cú pháp quen thuộc là một lời đề nghị gửi tới object:

```text
repr(item)       → Item.__repr__(item) → string for debugging
print(item)      → Item.__str__(item) or __repr__ → display string
first == second  → equality protocol → boolean or intermediate NotImplemented
```

**Representation** là string mô tả object để người lập trình nhận diện nó. **Equality** là quy tắc quyết định hai value có được xem là bằng nhau hay không. Đây là các quyết định của type; Python tìm special method ở class chứ không coi một function gắn tùy tiện lên từng instance là quy tắc cho operator.

## Cú pháp: method nào phục vụ operation nào?

Trong thân class, `def __repr__(self): ...` phải trả `str`. `def __str__(self): ...` cũng trả `str`, nhưng có thể dùng câu ngắn thân thiện hơn. `def __eq__(self, other): ...` nhận object bên phải của phép `==`; nếu không biết so với type đó, trả singleton `NotImplemented` để Python thử đường xử lý còn lại. Dấu `!r` trong f-string gọi representation của value nằm bên trong, nên một mã string được đặt trong quote hợp lệ. Đừng nhầm `NotImplemented` với `NotImplementedError`: cái đầu là tín hiệu của operator, cái sau là exception.

## Hai object bằng nhau mà vẫn riêng biệt

```python
class Item:
    def __init__(self, code: str):
        self.code = code

    def __repr__(self) -> str:
        return f"Item({self.code!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Item):
            return NotImplemented
        return self.code == other.code

first = Item("BK104")
second = Item("BK104")
print(repr(first))
print(first == second)
print(first is second)
```

```text
Item('BK104')
True
False
```

`first == second` là `True` vì `__eq__` so `code`. `first is second` là `False` vì chúng là hai instance khác nhau. Khi `other` không phải `Item`, method trả `NotImplemented` để Python có cơ hội thử cách so sánh còn lại; đó không phải Boolean `False`.

Python chạy ví dụ theo thứ tự: hai lời gọi `Item(...)` cấp hai instance và đặt cùng `code`. `repr(first)` tìm `Item.__repr__`, tạo `Item('BK104')`; dấu quote đến từ `!r`. Phép `==` dùng quy tắc `__eq__`, so hai code và cho `True`. Phép `is` không hỏi code; nó so identity của hai instance nên cho `False`.

| Expression | Câu hỏi Python trả lời | Kết quả |
| --- | --- | --- |
| `repr(first)` | Biểu diễn để debug? | `Item('BK104')` |
| `first == second` | Hai code có bằng nhau? | `True` |
| `first is second` | Có cùng một instance? | `False` |

## Python gọi special method ở đâu?

Cú pháp `first == second` khiến Python tìm cách so sánh theo protocol của object. Ta thường diễn đạt gọn là nó gọi `first.__eq__(second)`, dù quá trình xử lý đầy đủ còn xét type của toán hạng bên phải và giá trị `NotImplemented`. Điểm quan trọng là Python tìm special method trên **class**, không dựa vào việc bạn gán một function tên `__eq__` lên riêng một instance. Đây là lý do special methods mô tả hành vi của cả type. Built-in `repr(first)` cũng đi qua `__repr__` của class.

`__repr__` nên tạo string đủ rõ để nhận ra object khi debug. Với `Item`, biểu diễn `Item('BK104')` cho thấy cả class lẫn code. Dấu `!r` trong f-string dùng representation của `code`, nên dấu quote quanh string xuất hiện đúng cách. `__str__` có mục tiêu khác: một dòng dễ đọc cho người dùng cuối. Bạn có thể viết cả hai, nhưng đừng mặc định rằng một câu quảng cáo đẹp là representation tốt để điều tra lỗi.

Thử thêm `__str__` nhưng giữ `__repr__`. Hai cách nhìn bây giờ khác nhau có chủ đích:

```python
class Item:
    def __init__(self, code):
        self.code = code

    def __repr__(self):
        return f"Item({self.code!r})"

    def __str__(self):
        return f"Book {self.code}"

item = Item("BK104")
print(item)
print(repr(item))
```

```text
Book BK104
Item('BK104')
```

Một biến thể khác dùng `@dataclass(frozen=True)`, kiến thức bạn đã gặp ở Intermediate. Decorator có thể tạo `repr`, equality và hash nhất quán từ field immutable; lần này ta kiểm tra hai instance cùng mã trong set:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Item:
    code: str

first = Item("BK104")
second = Item("BK104")
print(first == second)
print(len({first, second}))
```

```text
True
1
```

Set giữ một phần tử vì hai object có cùng equality và cùng hash theo `code`. Decorator không biết ý nghĩa domain của `code`; nếu hai mã bằng nhau vẫn có thể chỉ hai vật khác nhau trong bài toán của bạn, phải chọn field hoặc quy tắc khác.

## Equality kéo theo hashing

Object dùng làm dict key hoặc set element cần một hash. Nếu bạn tự viết `__eq__`, Python không giữ hash dựa trên identity như trước. Muốn class vẫn hashable, phải định nghĩa `__hash__` sao cho hai object được xem là bằng nhau luôn có cùng hash. Những field dùng để tính hash cũng không nên thay đổi khi object đang ở trong dict hoặc set.

`@dataclass` có thể tạo nhiều special methods từ khai báo field; bạn đã gặp nó trong phần OOP. Tuy nhiên, hiểu `__repr__` và `__eq__` bằng tay giúp bạn đọc được hành vi mà decorator tạo ra. Ở các bài tiếp theo, `__iter__` và những method khác sẽ nối object của ta với loop và các operation trên collection.

## So sánh đúng ý nghĩa của value

`is` trả lời câu hỏi về identity: hai name có trỏ đến đúng cùng một object không. `==` hỏi về equality do type định nghĩa. Với một value object như `Item`, so `code` có thể hợp lý nếu code xác định chính object về mặt domain. Nếu code chỉ là nhãn có thể đổi, quyết định ấy cần xem lại. Khi viết `__eq__`, hãy hỏi: hai instance khác nhau với cùng code có thực sự thay thế cho nhau trong toàn bộ bài toán không? Các field nào tham gia vào equality phải được chọn theo ý nghĩa của dữ liệu, không chỉ theo sự tiện tay.

Trả `NotImplemented` khi gặp type khác không có nghĩa là phép so sánh sẽ trả nguyên object ấy. Nó là tín hiệu để Python thử phản hồi của toán hạng bên kia hoặc một cơ chế fallback. Trả thẳng `False` quá sớm có thể ngăn type bên kia xử lý phép so sánh mà nó biết. Cũng không nên raise `TypeError` cho mọi type khác nếu phép so sánh bình thường chỉ cần cho kết quả không bằng nhau.

## Equality và dict key là một hợp đồng chung

Một dict tìm key bằng hash trước rồi mới xét equality khi cần. Nếu hai object bằng nhau mà hash khác nhau, dict và set có thể cư xử trái với trực giác. Nếu hash dựa trên `code` mà `code` đổi sau khi object đã làm key, vị trí lưu không tự chuyển theo hash mới; có thể bạn không tìm lại được key ấy. Vì thế một value object hashable thường giữ các field liên quan đến equality bất biến. Python tự đặt `__hash__ = None` khi bạn định nghĩa `__eq__` mà không định nghĩa hash, giúp bạn tránh vô tình dùng một object mutable làm key.

Dự đoán `print(first)`, `print(str(first))` và `print(repr(first))` với class trong bài. Sau đó nghĩ xem câu trả lời nào sẽ đổi nếu thêm `__str__`. Đây là cách kiểm tra bạn đã phân biệt hai kênh hiển thị.

Cả ba cách đều hiển thị `Item('BK104')` vì class có `__repr__` nhưng chưa có `__str__`. Nếu thêm `__str__`, `print(first)` và `print(str(first))` dùng string mới; `repr(first)` vẫn dùng `__repr__`.

## Ba lỗi khi tự viết special method

**Lỗi 1 — `__repr__` không trả string.** Python không thể dùng integer làm biểu diễn:

```python
class Item:
    def __repr__(self):
        return 104

print(repr(Item()))
```

```text
TypeError: __repr__ returned non-string (type int)
```

Sửa bằng cách trả string có thể giúp nhận diện object:

```python
class Item:
    def __repr__(self):
        return "Item('BK104')"
```

**Lỗi 2 — cho rằng `other` luôn cùng type.** Truy cập `other.code` trên string gây exception:

```python
class Item:
    def __init__(self, code):
        self.code = code

    def __eq__(self, other):
        return self.code == other.code

print(Item("BK104") == "BK104")
```

```text
AttributeError: 'str' object has no attribute 'code'. Did you mean: 'encode'?
```

Kiểm tra type trước khi đọc field của `other`:

```python
    def __eq__(self, other):
        if not isinstance(other, Item):
            return NotImplemented
        return self.code == other.code
```

**Lỗi 3 — định nghĩa equality rồi dùng object làm dict key.** Python vô hiệu hash mặc định khi class tự định nghĩa `__eq__`:

```python
class Item:
    def __eq__(self, other):
        return isinstance(other, Item)

prices = {Item(): 10}
```

```text
TypeError: unhashable type: 'Item'
```

Nếu chỉ cần tra cứu theo mã, dùng một key immutable đã có sẵn, chẳng hạn string. Muốn dùng `Item` làm key, hãy thiết kế equality/hash dựa trên field không đổi:

```python
code = "BK104"
prices = {code: 10}
print(prices[code])
```

## Trường hợp biên và giới hạn

`repr` và `str` vẫn phải trả string khi code rỗng; một biểu diễn `Item('')` giúp bạn nhìn thấy cái rỗng thay vì mất dấu value. `__eq__` cần xử lý object khác type mà không dựa vào attribute chưa chắc tồn tại. Hai object không bằng nhau có thể có cùng hash; điều cấm là hai object bằng nhau mà hash khác nhau. Với object mutable, đừng lấy field có thể đổi làm hash khi object đang ở trong set hoặc dict. `__repr__` cũng không nên in thông tin bí mật chỉ vì nó giúp debug; log và exception có thể làm representation xuất hiện ở nơi rộng hơn bạn nghĩ.

## Trả NotImplemented để Python có cơ hội thử phía còn lại

```python
class Code:
    def __init__(self, value):
        self.value = value

    def __eq__(self, other):
        if not isinstance(other, Code):
            return NotImplemented
        return self.value == other.value

    __hash__ = None

print(Code("A") == Code("A"))
print(Code("A") == "A")
```

Output là True rồi False. NotImplemented là một tín hiệu cho cơ chế operator dispatch, không phải exception NotImplementedError. Khi cả hai phía không cung cấp so sánh bằng phù hợp, phép == có quy tắc dự phòng riêng.

### Chưa có hash là một lựa chọn hợp lệ

Code trong ví dụ có value mutable, nên chủ động không cho dùng làm hash key. Thêm __hash__ dựa trên value rồi cho value đổi có thể phá giả định của dict/set. Không cần làm mọi object hashable.

Special methods nên giữ đúng ý nghĩa mà caller trông đợi từ operation: repr phục vụ nhận diện/debug, equality so value theo domain, len trả số nguyên không âm. Cài đặt một method cho có tên nhưng trả type hoặc side effect bất ngờ sẽ khiến object khó thay thế trong code Python thông thường.

## Ghi nhớ

- `__repr__` và `__str__` trả string cho hai mục đích hiển thị khác nhau.
- `==` dùng equality do type định nghĩa; `is` kiểm tra identity.
- `__eq__` cần xử lý type của `other` trước khi đọc field.
- Equal objects phải có cùng hash nếu muốn dùng trong set hoặc dict.
- Chọn field cho equality theo ý nghĩa domain, không theo tiện tay.

Bài kế tiếp chuyển sang duck typing: thay vì hỏi object thuộc class nào, bạn sẽ thử xem nó có cung cấp behavior cần dùng hay không.
