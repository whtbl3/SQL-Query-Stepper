---
schema_version: 1
title: "Attribute lookup và chặn truy cập"
description: "Theo dõi Python tìm attribute và phân biệt __getattr__, __getattribute__, __setattr__."
id: python-advanced-attribute-lookup
order: 3
status: published
estimated_minutes: 39
time_breakdown:
  reading: 21
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-properties"]
runtime_target: CPython 3.12
---

# Attribute lookup và chặn truy cập

Bạn đã đọc `item.name` và gọi `item.summary()`. Dấu chấm có vẻ đơn giản, nhưng Python phải quyết định tìm attribute ấy ở đâu. Hiểu quá trình này giúp bạn giải thích vì sao hai instance có thể nhìn thấy cùng một class attribute, và vì sao một instance có thể che nó bằng attribute riêng.

Hãy nghĩ tới object quản lý các flag như `flag_dark` và `flag_beta`. Tên flag có thể xuất hiện sau khi chương trình chạy, nên bạn không thể khai báo sẵn từng property. Nếu lấy value bằng dấu chấm, object cần biết cách tìm flag đã lưu, trả value dự phòng khi chưa có, và ghi flag mới. Ba đường này không giống nhau. Trước khi viết hook, ta phải thấy đường tìm attribute mặc định của Python hoạt động ra sao; nếu không, một hook quá rộng sẽ làm cả attribute nội bộ biến mất.

## Điều bạn cần làm được

Bạn cần lần theo thứ tự lookup và phân biệt thiếu attribute thực sự với lỗi xảy ra bên trong một property hoặc hook.

## Mô hình cho một lần đọc attribute

**Attribute lookup** là quá trình Python tìm value cho `obj.name`. Mô hình rút gọn dưới đây đặt hook ở đúng chỗ; data descriptor như property có ưu tiên riêng mà ta sẽ thấy ở bài sau:

```text
read obj.name → __getattribute__ → ordinary lookup
                                  ↳ on AttributeError: __getattr__
write obj.name = value → __setattr__
```

`__getattribute__` nhận *mọi* lần đọc. `__getattr__` chỉ được hỏi khi đường trước báo thiếu. `__setattr__` nhận *mọi* phép gán. Những method này được gọi bởi cú pháp của Python; bạn không phải tự gọi chúng trong code sử dụng object. Vì chúng có phạm vi rộng, một lỗi trong hook có thể ảnh hưởng cả việc đọc những attribute bình thường.

## Cú pháp của ba hook

Trong class, viết `def __getattribute__(self, name)` để nhận tên cần đọc, `def __getattr__(self, name)` để xử lý tên còn thiếu, và `def __setattr__(self, name, value)` để nhận phép gán. `name` là string như `"flag_dark"`, không phải value của flag. Khi cần đường lookup gốc, gọi `object.__getattribute__(self, name)`; khi cần lưu trực tiếp mà không quay vào hook, gọi `object.__setattr__(self, name, value)`. `raise AttributeError(name)` là tín hiệu có chủ đích rằng name ấy không tồn tại.

## Tìm attribute ở instance và class

Với một attribute thông thường, Python tìm trên instance trước. Nếu không có, nó tiếp tục tìm trên class rồi các class cha theo thứ tự lookup của chúng. Method cũng được tìm qua class; khi truy cập bằng instance, Python gắn instance vào lời gọi method làm `self`.

```python
class Label:
    color = "blue"

first = Label()
second = Label()
first.color = "red"
print(first.color)
print(second.color)
print(Label.color)
```

```text
red
blue
blue
```

Lệnh gán `first.color = "red"` tạo attribute trên `first`. Nó không sửa `Label.color`, nên `second` vẫn đọc value từ class. Đây là bước lookup bình thường; ta chưa viết hook nào để thay đổi nó.

Theo từng dòng, Python tạo hai instance cùng nhìn thấy class attribute `color`. Phép gán trên `first` đặt `"red"` ở instance đó. Ba lần đọc sau dừng ở ba nơi khác nhau: `first` có entry riêng; `second` phải tìm tới class; `Label.color` bắt đầu từ class luôn. Không có lần nào sửa class attribute.

| Expression | Nơi tìm thấy `color` | Value |
| --- | --- | --- |
| `first.color` | `first` | `"red"` |
| `second.color` | `Label` | `"blue"` |
| `Label.color` | `Label` | `"blue"` |

## `__getattr__`: chỉ chạy khi lookup thông thường thất bại

Nếu Python không tìm được attribute, nó gọi `__getattr__(self, name)` nếu class có method ấy. Ta có thể trả về một value dự phòng, nhưng phải báo `AttributeError` cho name thật sự không được hỗ trợ.

```python
class Label:
    def __init__(self, text):
        self.text = text

    def __getattr__(self, name):
        if name == "short":
            return self.text[:3]
        raise AttributeError(name)

label = Label("Python")
print(label.text)
print(label.short)
```

```text
Python
Pyt
```

`text` đã có sẵn nên Python không hỏi `__getattr__`. `short` không có, vì thế method tính nó từ `text`. Nếu method trả value cho mọi name, một lỗi gõ sai attribute có thể bị che mất.

## `__getattribute__`: chạy với mọi lần đọc

`__getattribute__(self, name)` nằm ở đầu đường đọc attribute, kể cả khi attribute tồn tại. Điều đó mạnh hơn `__getattr__`, nhưng cũng dễ gây recursion. Nếu viết `self.value` trong chính `__getattribute__`, lần đọc đó lại gọi `__getattribute__`, và quá trình cứ lặp lại.

Hãy dùng `object.__getattribute__(self, name)` khi cần tiếp tục lookup mà không gọi lại hook của mình:

```python
class Number:
    def __init__(self, value):
        self.value = value

    def __getattribute__(self, name):
        if name == "double":
            value = object.__getattribute__(self, "value")
            return value * 2
        return object.__getattribute__(self, name)

number = Number(7)
print(number.value)
print(number.double)
```

```text
7
14
```

Một lần đọc `number.double` được xử lý ngay trong hook. Với `number.value`, hook giao việc lại cho lookup thông thường. `__getattr__` vẫn có thể chạy sau đó nếu `__getattribute__` báo `AttributeError`.

## `__setattr__`: chạy với mọi lần gán

Khi code gán `obj.name = value`, Python gọi `__setattr__(self, name, value)` nếu class định nghĩa nó. Điều này cũng xảy ra trong `__init__`. Để thật sự lưu attribute mà không gọi lại chính hook ấy, dùng `object.__setattr__`.

```python
class Volume:
    def __setattr__(self, name, value):
        if name == "level" and not 0 <= value <= 100:
            raise ValueError("level must be between 0 and 100")
        object.__setattr__(self, name, value)

volume = Volume()
volume.level = 25
print(volume.level)
```

```text
25
```

Với một attribute đã biết trước như `level`, `@property` thường là cách viết gọn hơn. Các hook ở bài này hữu ích khi quy tắc áp dụng cho nhiều name hoặc khi object phải chuyển tiếp những name chưa biết trước.

## Ghép các bước lookup lại thành một đường đi

Quy tắc “instance trước, class sau” giúp bắt đầu, nhưng không phải toàn bộ câu chuyện. Một **data descriptor** trên class, như `property`, có thể được ưu tiên trước entry cùng tên trong `instance.__dict__`. Nếu không có data descriptor, Python mới xét entry của instance, rồi đến non-data descriptor hoặc value trên class. Sau khi đường đọc thông thường không tìm được attribute và báo `AttributeError`, `__getattr__` có thể đưa ra phương án dự phòng. Thứ tự này giải thích vì sao gán `first.color` có thể che class attribute thường, trong khi gán vào một property lại đi qua setter.

`__getattribute__` đứng ở đầu mọi lần đọc qua dấu chấm. Vì thế nó cũng gặp những lần đọc phát sinh bên trong method của chính object. Nếu hook ghi log bằng cách đọc `self.log`, lần đọc ấy lại vào hook và có thể recursion. Cách dùng `object.__getattribute__` trong ví dụ là một lối gọi trực tiếp tới hành vi cơ sở. Tương tự, `object.__setattr__` cho phép lưu value mà không lặp lại hook gán. Khi override các hook cấp thấp này, hãy xem từng dòng truy cập `self.something` là một lời gọi có thể quay về chính hook.

## Giữ lỗi chính xác

`__getattr__` nên chỉ tính những name mà nó thật sự hỗ trợ. Với name khác, `raise AttributeError(name)` giữ đúng tín hiệu “attribute này không có”. Những built-in như `hasattr()` dựa vào tín hiệu ấy. Nếu bạn trả `None` cho mọi name, `hasattr(obj, "typo")` có thể trả `True`; lỗi gõ sai sẽ bị giấu. Ngược lại, nếu một property bên trong raise `AttributeError`, Python cũng có thể chuyển sang `__getattr__`. Vì vậy nên tránh dùng `AttributeError` cho lỗi nghiệp vụ không liên quan đến việc thiếu attribute.

`__setattr__` cũng có tác dụng rộng hơn một setter riêng lẻ. Nó nhận cả việc khởi tạo, gán value hợp lệ và gán name khác. Một quy tắc quá rộng có thể làm class khó mở rộng: thêm attribute nội bộ mới cũng bị hook chặn. Khi yêu cầu chỉ liên quan đến `level`, property thường diễn đạt chính xác hơn. Hook tổng quát phù hợp khi nhiều name chia sẻ quy tắc hoặc object đóng vai trò proxy cho một object khác.

Một biến thể ngắn cho thấy `hasattr()` phụ thuộc vào `AttributeError`. `status` có fallback, còn `missing` được báo thiếu thật:

```python
class Record:
    def __getattr__(self, name):
        if name == "status":
            return "pending"
        raise AttributeError(name)

record = Record()
print(record.status)
print(hasattr(record, "missing"))
```

```text
pending
False
```

`hasattr()` thử đọc attribute và chỉ trả `False` khi nhận `AttributeError`. Bởi vậy fallback cho *mọi* name không chỉ tạo value mặc định; nó còn thay đổi câu trả lời cho câu hỏi “attribute có tồn tại không?”.

## Ba lỗi khi viết hook

**Lỗi 1 — `__getattr__` trả value cho cả typo.** Code không crash, nhưng câu trả lời của `hasattr` sai với ý định:

```python
class Record:
    def __getattr__(self, name):
        return None

print(hasattr(Record(), "sttaus"))
```

```text
True
```

Nếu chỉ hỗ trợ `status`, hãy `return` cho đúng name đó và dùng `raise AttributeError(name)` cho name khác. Sửa như vậy khiến typo hiện ra thay vì biến thành một attribute tưởng có thật.

**Lỗi 2 — đọc `self.value` trong `__getattribute__`.** Lần đọc bên trong lại đi vào chính hook đang chạy:

```python
class Number:
    def __getattribute__(self, name):
        return self.value

print(Number().value)
```

```text
RecursionError: maximum recursion depth exceeded
```

Đường sửa là `return object.__getattribute__(self, name)`, rồi chỉ thêm logic riêng cho những name thực sự cần can thiệp. Đừng dùng `getattr(self, name)` trong hook để “tránh” recursion: lời gọi đó cũng quay vào đường đọc attribute.

**Lỗi 3 — gán `self.name` trong `__setattr__`.** Mỗi phép gán lại bắt đầu một phép gán khác:

```python
class Box:
    def __setattr__(self, name, value):
        self.name = value

Box().size = 3
```

```text
RecursionError: maximum recursion depth exceeded
```

Sửa bằng `object.__setattr__(self, name, value)` để lưu trực tiếp. Nếu chỉ một field có quy tắc riêng, một property thường ngắn và an toàn hơn override toàn bộ `__setattr__`.

## Trường hợp biên và giới hạn

Một name bắt đầu bằng `_` như `_flags` cũng đi qua hook; nó không được miễn vì là “private” theo convention. `None` có thể là value hợp lệ của attribute, nên không thể dùng `None` làm tín hiệu “không tìm thấy”; dùng `AttributeError`. Khi class có property, lookup của data descriptor có thể đi trước entry trong instance `__dict__`; câu “instance trước, class sau” chỉ là bước mở đầu. Một proxy nhận mọi name nên phải giới hạn name nào nó tự xử lý để không che lỗi gõ sai. Với object chỉ có một field cần kiểm tra, dùng property sẽ dễ đọc hơn ba hook tổng quát.

Hãy dự đoán bốn lần đọc: `first.color`, `second.color`, `Label.color` và `label.short`. Mỗi lần dừng ở bước nào của lookup? Nếu bạn nêu được đường đi khác nhau mà không gộp tất cả vào “Python tìm attribute”, bạn sẽ dễ xử lý bài descriptor kế tiếp.

Trong ví dụ đầu, `first.color` dừng ở instance, còn `second.color` và `Label.color` lấy class attribute. Trong ví dụ `Label` được định nghĩa lại, `label.short` không có sẵn nên lookup chuyển tới `__getattr__` và tính `"Pyt"`. Hai đoạn code dùng hai định nghĩa `Label` riêng, không chạy liền như một chương trình.

## Một AttributeError bên trong property có thể gây hiểu nhầm

Giả sử property profile đọc self._record.name, nhưng _record không có name. Việc đọc obj.profile có thể raise AttributeError từ bên trong getter. Nếu __getattr__ luôn trả một giá trị mặc định cho mọi name, lỗi thiết kế này có thể bị che như thể profile chỉ đơn giản là thiếu.

Vì vậy, __getattr__ nên giới hạn rõ những attribute động mà nó hỗ trợ và raise AttributeError cho các name khác. Không nên biến mọi lỗi lookup thành None, vì caller khó phân biệt một field thực sự không có với một bug trong code tính field.

### Đọc và ghi không đi qua cùng hook

__getattribute__ can thiệp các lần đọc thông thường; __setattr__ can thiệp phép gán. Bên trong chúng, dùng object.__getattribute__ hoặc object.__setattr__ khi cần truy cập nền tảng để tránh tự gọi lại vô hạn.

Với data descriptor, instance dict không luôn thắng khi đọc attribute cùng tên. Với non-data descriptor, instance attribute có thể che nó. Đây là lý do property có thể kiểm soát truy cập ngay cả khi người học quen mô hình đơn giản “tìm instance trước rồi class”.

Chỉ viết hook khi cần hành vi bao quát mà property hoặc method riêng không diễn đạt tốt. Một hook tác động nhiều name là một thay đổi rộng đối với khả năng debug và dự đoán hành vi của cả object.

## Ghi nhớ

- `__getattribute__` đứng đầu mọi lần đọc attribute qua instance.
- `__getattr__` chỉ là fallback sau khi lookup báo `AttributeError`.
- `__setattr__` nhận cả các phép gán trong `__init__`.
- Dùng method của `object` để ủy quyền mà không gọi lại hook của mình.
- Với một field cố định, property thường rõ hơn hook tổng quát.

Bài tiếp theo đi sâu vào descriptor, cơ chế đứng sau property và nhiều attribute do thư viện cung cấp. Bạn sẽ thấy vì sao một attribute trên class đôi khi được ưu tiên trước value cùng tên ở instance.
