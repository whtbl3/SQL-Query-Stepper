---
schema_version: 1
title: "Descriptors và state của từng instance"
description: "Viết __get__ và __set__ để quản lý attribute mà vẫn giữ value riêng cho từng instance."
id: python-advanced-descriptors
order: 4
status: published
estimated_minutes: 36
time_breakdown:
  reading: 18
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-attribute-lookup"]
runtime_target: CPython 3.12
---

# Descriptors và state của từng instance

Ở bài trước, `__getattribute__` và `__setattr__` cho phép một class can thiệp vào mọi lần đọc hoặc ghi attribute. Nhưng nếu cùng một quy tắc cần áp dụng cho vài attribute trên nhiều class, ta không muốn viết lại toàn bộ các hook ấy. **Descriptor** đặt quy tắc trên một object riêng, rồi gắn object đó vào class.

Giả sử `Score.points` và `Exam.points` đều phải từ chối số âm. Viết property trong từng class sẽ lặp cùng điều kiện. Ta muốn đặt quy tắc ấy vào một object dùng lại được, nhưng điểm của Alice và Ben vẫn phải độc lập. Đây là lúc descriptor hữu ích: một nơi giữ **quy tắc**, nhiều instance giữ **value** riêng. Nếu nhầm hai nơi lưu, điểm của người này có thể xuất hiện trên người kia.

## Điều bạn cần làm được

Bạn cần phân biệt descriptor object dùng chung trên class với dữ liệu riêng của từng instance và thiết kế hành vi khi truy cập qua class.

## Một object quản lý attribute của object khác

Một descriptor định nghĩa `__get__`, `__set__`, hoặc cả hai. Khi descriptor nằm trên class, cú pháp `obj.field` có thể gọi `descriptor.__get__(obj, type(obj))`; phép gán `obj.field = value` có thể gọi `descriptor.__set__(obj, value)`.

`@property` mà bạn đã học là một cách dùng descriptor protocol có sẵn. Tự viết descriptor cho ta khả năng dùng lại cùng một quy tắc cho nhiều attribute; đổi lại, ta phải quan tâm rõ ràng đến nơi giữ value của từng instance.

Mô hình đường đi của `first.width` là:

```text
Rectangle.width → one Positive descriptor (shared rule)
first.width     → Positive.__get__(first, Rectangle) → first.__dict__["_width"]
second.width    → Positive.__get__(second, Rectangle) → second.__dict__["_width"]
```

**Descriptor protocol** là bộ method mà Python nhận ra trên object đặt ở class. **Data descriptor** có `__set__` và được ưu tiên hơn entry cùng tên trong dict của instance khi đọc. Điều đó nối trực tiếp bài attribute lookup trước với bài này: dấu chấm vẫn là cú pháp bên ngoài, nhưng object trên class tham gia điều khiển cách truy cập.

## Cú pháp cần nhận diện

`__get__(self, instance, owner)` nhận descriptor ở `self`, object đang được đọc ở `instance`, và class ở `owner`. Nếu đọc qua class như `Rectangle.width`, `instance` là `None`. `__set__(self, instance, value)` nhận instance và value mới. `__set_name__(self, owner, name)` chạy khi class được tạo, báo descriptor được gắn dưới tên nào. Ba method này không phải ba kho chứa dữ liệu; `instance.__dict__` trong ví dụ mới là nơi lưu value của từng object.

## Value không được nằm trên chính descriptor

Object descriptor gắn vào class thường được các instance chia sẻ. Nếu `__set__` chỉ làm `self.value = value`, mọi instance sẽ nhìn về cùng một chỗ lưu trên descriptor. Đó là lỗi thiết kế dễ mắc.

Ta có thể giữ value trong `instance.__dict__`. `__set_name__` nhận tên attribute khi class được tạo, để descriptor biết phải dùng key nội bộ nào:

```python
class Positive:
    def __set_name__(self, owner, name):
        self.storage_name = "_" + name

    def __get__(self, instance, owner):
        if instance is None:
            return self
        return instance.__dict__[self.storage_name]

    def __set__(self, instance, value):
        if value <= 0:
            raise ValueError("value must be positive")
        instance.__dict__[self.storage_name] = value

class Rectangle:
    width = Positive()

    def __init__(self, width):
        self.width = width

first = Rectangle(3)
second = Rectangle(7)
first.width = 5
print(first.width)
print(second.width)
```

```text
5
7
```

`Rectangle.width` là một descriptor object gắn trên class. Nhưng `_width` được lưu trong `__dict__` của từng instance. Khi `first.width` đổi thành `5`, `second.width` vẫn là `7`.

Theo từng bước, khi Python tạo `Rectangle`, nó thấy `width = Positive()` và gọi `__set_name__` với tên `"width"`. `Rectangle(3)` gọi `__init__`, trong đó `self.width = 3` được chuyển tới `Positive.__set__`. Method kiểm tra rồi ghi `first.__dict__["_width"] = 3`. Instance thứ hai đi qua cùng descriptor nhưng ghi vào dict khác. Phép gán `first.width = 5` chỉ thay dict của `first`.

| Lúc nào | `first.__dict__` | `second.__dict__` |
| --- | --- | --- |
| Sau hai constructor | `{"_width": 3}` | `{"_width": 7}` |
| Sau `first.width = 5` | `{"_width": 5}` | `{"_width": 7}` |

## Phân biệt nơi đặt quy tắc và nơi đặt value

Một descriptor là object gắn vào **class**, còn các value nó quản lý thường thuộc về từng **instance**. Trong ví dụ, chỉ có một `Positive` object ở `Rectangle.width`; Python gọi `__set_name__` khi tạo class để báo nó đang giữ tên `width`. Mỗi lần một instance gán width, descriptor kiểm tra value rồi ghi vào `instance.__dict__["_width"]`. Dùng `instance.__dict__` khiến `first` và `second` có kho lưu riêng dù cùng đi qua một quy tắc. Nếu quên phân biệt hai nơi này, descriptor sẽ vô tình biến value riêng thành state dùng chung.

Bạn có thể theo dấu một lần `first.width = 5`: lookup thấy `Positive` trên class và gọi `__set__` với `first` cùng `5`; method kiểm tra `5 > 0`, rồi đổi entry `_width` của `first`. Một lần đọc `second.width` gọi `__get__` với `second` và lấy `_width` từ dict của `second`. Không có bước nào ghi lên `Positive.value`. Cách theo dấu này quan trọng hơn việc thuộc lòng chữ “descriptor”.

## Vì sao `__get__` nhận `instance` và `owner`?

Truy cập `first.width` đưa `first` vào `instance`; `owner` là class dùng để tìm descriptor. Truy cập `Rectangle.width` từ chính class thì `instance` là `None`. Trong ví dụ, ta trả lại descriptor để cách truy cập qua class vẫn có ý nghĩa.

Descriptor có `__set__` là **data descriptor**. Khi đọc attribute, nó có quyền ưu tiên trước entry cùng tên trong `instance.__dict__`. Đây là ngoại lệ quan trọng đối với quy tắc lookup giản lược “tìm trên instance trước” ở bài trước. Python dùng descriptor protocol để method, `property` và nhiều thành phần khác hoạt động qua cú pháp dấu chấm.

## Khi nào nên dùng descriptor?

Nếu chỉ một attribute cần kiểm tra khi gán, `@property` thường đủ rõ. Descriptor hữu ích hơn khi cùng một quy tắc được đặt trên nhiều attribute hoặc nhiều class. Phần code này cũng khó đọc hơn: hãy giữ `__get__` và `__set__` ngắn, xác định nơi lưu per-instance state, và kiểm tra cả hai instance để bắt lỗi dùng chung state.

Bài thực hành yêu cầu viết một descriptor nhận integer không âm. Hai instance sẽ dùng chung định nghĩa descriptor nhưng phải giữ value độc lập.

## Một vài ranh giới của ví dụ

Trước khi gán width lần đầu, đọc `first.width` sẽ tra `_width` chưa tồn tại và phát sinh `KeyError` trong implementation hiện tại. Một descriptor dùng trong thư viện nên chọn cách báo `AttributeError` hoặc trả default phù hợp với contract, thay vì để lỗi lưu trữ nội bộ rò ra. Ví dụ cũng chưa kiểm tra type: string so với `0` sẽ gây `TypeError`. Điều đó có thể chấp nhận nếu contract chỉ hứa nhận số, nhưng một descriptor tái sử dụng rộng cần thông báo lỗi đủ rõ. Vì descriptor được tái sử dụng, một quy tắc mơ hồ sẽ lan sang nhiều class.

`__set_name__` tạo tên lưu trữ từ tên field. Nếu gắn cùng một descriptor object vào hai tên khác nhau, lần gọi sau có thể ghi đè `storage_name` và cả hai attribute dùng chung key. Cách thông thường là tạo một descriptor instance riêng cho từng field, như `width = Positive()` và `height = Positive()`. Hai object quy tắc có cùng class nhưng được biết tới qua tên riêng của chúng.

Một biến thể chỉ đọc cho thấy `__get__` cũng dùng được khi không có setter. Code dưới đây trả uppercase khi đọc qua instance và trả descriptor khi đọc qua class:

```python
class Uppercase:
    def __get__(self, instance, owner):
        if instance is None:
            return self
        return instance.text.upper()

class Label:
    word = Uppercase()

    def __init__(self, text):
        self.text = text

label = Label("hello")
print(label.word)
print(Label.word is Label.__dict__["word"])
```

```text
HELLO
True
```

Biến thể thứ hai đặt hai descriptor instance thuộc cùng class lên hai field. Mỗi object quy tắc tự nhận đúng tên khi class được tạo:

```python
class Field:
    def __set_name__(self, owner, name):
        self.key = "_" + name

    def __get__(self, instance, owner):
        return self if instance is None else instance.__dict__[self.key]

    def __set__(self, instance, value):
        instance.__dict__[self.key] = value

class Box:
    width = Field()
    height = Field()

box = Box()
box.width, box.height = 3, 4
print(box.__dict__)
```

```text
{'_width': 3, '_height': 4}
```

`width` và `height` không dùng chung một descriptor instance. Nếu gán cùng một `Field()` object cho cả hai tên, `self.key` có thể bị lần gọi `__set_name__` sau ghi đè.

## Chọn mức trừu tượng vừa đủ

Property cũng dùng descriptor protocol, nhưng giữ logic ngay cạnh class sở hữu attribute. Nếu chỉ một class có một field đặc biệt, property giúp người đọc lần theo code dễ hơn. Descriptor đáng giá khi cùng quy tắc thực sự lặp lại và bạn muốn một nơi duy nhất để sửa. Trước khi đưa nó vào nhiều class, hãy kiểm tra truy cập qua class (`Rectangle.width`), hai instance khác nhau, value không hợp lệ và đọc trước khi gán. Bốn tình huống này chạm vào những đường đi quan trọng nhất của protocol.

Với implementation hiện tại, `Rectangle.width` trả descriptor, `first.width` là `5` và `second.width` là `7`. Gán value không dương raise `ValueError` trước khi lưu; đọc trên instance chưa từng được gán sẽ gặp `KeyError` vì `_width` chưa có trong `__dict__`.

## Ba lỗi cần nhìn ra

**Lỗi 1 — lưu value trên descriptor.** Descriptor object chung khiến lần gán thứ hai đè value của instance đầu:

```python
class Shared:
    def __get__(self, instance, owner):
        return self.value

    def __set__(self, instance, value):
        self.value = value

class Seat:
    number = Shared()

first, second = Seat(), Seat()
first.number = 1
second.number = 2
print(first.number)
```

```text
2
```

Sửa bằng cách lưu `instance.__dict__["_number"] = value` và đọc từ chính dict của `instance`. Lúc đó hai seat đi qua cùng quy tắc nhưng không chia sẻ value.

**Lỗi 2 — quên trường hợp đọc qua class.** Khi `Row.x` được đọc, `instance` là `None`:

```python
class Field:
    def __get__(self, instance, owner):
        return instance.__dict__["_x"]

class Row:
    x = Field()

print(Row.x)
```

```text
AttributeError: 'NoneType' object has no attribute '__dict__'. Did you mean: '__dir__'?
```

Thêm `if instance is None: return self` trước khi đọc dict. Khi đó truy cập qua class trả descriptor, còn truy cập qua instance trả value.

**Lỗi 3 — kiểm tra sau khi đã lưu.** Exception xảy ra nhưng state không còn hợp lệ:

```python
class NonNegative:
    def __set__(self, instance, value):
        instance.__dict__["_points"] = value
        if value < 0:
            raise ValueError("negative")

class Score:
    points = NonNegative()

score = Score()
score.points = 3
try:
    score.points = -1
except ValueError:
    pass
print(score.__dict__["_points"])
```

```text
-1
```

Chuyển điều kiện `if value < 0: raise ValueError(...)` lên *trước* assignment vào dict. Value cũ sẽ còn nguyên khi phép gán mới bị từ chối.

## Một descriptor, nhiều instance và nhiều giá trị

Nếu descriptor lưu dữ liệu người dùng vào self.value, self ở đây là **descriptor object**, không phải instance đang được đọc. Vì descriptor được đặt trên class, hai instance có thể vô tình ghi đè cùng một value.

Một cách thường dùng là để __set_name__ ghi tên lưu nội bộ, rồi __set__ và __get__ ghi/đọc trong instance.__dict__ theo tên đó. Descriptor giữ quy tắc và thông tin cấu hình; instance giữ value riêng.

### Luôn xét đường truy cập qua class

Khi đọc Owner.field, __get__ có thể nhận instance là None. Trả self trong trường hợp ấy giúp truy cập metadata của descriptor và tránh cố đọc __dict__ của một instance không tồn tại.

Nếu instance dùng __slots__ và không có __dict__, chiến lược lưu trên dict sẽ không áp dụng trực tiếp. Bạn cần một phương án lưu tương thích với class được hỗ trợ; không nên gọi một descriptor là dùng được cho mọi class chỉ vì ví dụ đầu tiên chạy.

Hãy kiểm tra ít nhất hai instance, hai lần gán xen kẽ và truy cập qua class. Một test trên duy nhất một instance không thể phát hiện lỗi state bị chia sẻ. Descriptor hữu ích khi cùng một quy tắc attribute cần được tái sử dụng nhiều lần; với một field đơn giản, property thường dễ hiểu hơn.

## Ghi nhớ

- Descriptor đặt quy tắc trên class; value của mỗi object nên nằm ở instance.
- `__get__` nhận `instance=None` khi truy cập qua class.
- `__set_name__` cho descriptor biết tên field lúc class được tạo.
- Data descriptor có `__set__` và được ưu tiên trong đường đọc attribute.
- Kiểm tra value trước khi lưu để exception không để lại state sai.

Bài tiếp theo dùng special methods cho `repr` và equality. Bạn sẽ tiếp tục thấy cú pháp Python gọi method do class định nghĩa, nhưng lần này là `print` và `==` thay vì dấu chấm.
