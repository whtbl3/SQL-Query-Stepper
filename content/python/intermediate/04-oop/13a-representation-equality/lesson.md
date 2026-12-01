---
schema_version: 1
title: "Representation, equality và hash"
description: "Điều khiển repr, str, == và cách object tham gia set hoặc dict key."
id: python-intermediate-representation-equality
order: 17
status: published
estimated_minutes: 35
time_breakdown:
  reading: 16
  practice: 15
  quiz: 4
prerequisites: ["python-intermediate-inheritance"]
runtime_target: CPython 3.12
---

# Representation, equality và hash

## Điều bạn cần làm được

Bạn cần phân biệt identity với equality và giữ quy tắc equality–hash nhất quán khi object được dùng làm key hoặc thành viên set.

## Hai câu hỏi khác nhau về cùng một object

Khi in một instance mới tạo, Python chỉ có một representation mặc định chứa type và địa chỉ object. Representation ấy giúp nhận diện object, nhưng không cho thấy data nào làm nó khác object khác. Ta có thể tự định nghĩa cách hiển thị bằng special methods.

`__repr__` tạo representation hữu ích khi debug hoặc nhìn object trong REPL. `__str__` tạo string dễ đọc khi gọi `print()` hoặc `str()`. Nếu class không viết `__str__`, Python dùng `__repr__` làm phương án thay thế.

## Representation và equality

```python
class Coordinate:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Coordinate({self.x}, {self.y})"

    def __str__(self):
        return f"({self.x}, {self.y})"

    def __eq__(self, other):
        if not isinstance(other, Coordinate):
            return NotImplemented
        return (self.x, self.y) == (other.x, other.y)

    def __hash__(self):
        return hash((self.x, self.y))

first = Coordinate(2, 3)
second = Coordinate(2, 3)
print(repr(first))
print(str(first))
print(first == second)
print(len({first, second}))
```

```text
Coordinate(2, 3)
(2, 3)
True
1
```

`first` và `second` là hai instance khác nhau. `__eq__` cho `==` so sánh data `(x, y)`, nên kết quả là `True`. Với type khác, method trả `NotImplemented` để Python có cơ hội thử phía còn lại, thay vì tự khẳng định `False` quá sớm.

## Equality và hash phải nhất quán

Set và dict key dùng **hash** để tìm object. Nếu hai object được xem là bằng nhau, hash của chúng cũng phải bằng nhau. Ở ví dụ trên, `__eq__` và `__hash__` đều dựa vào đúng cặp `(x, y)`, nên set giữ một element cho hai coordinate bằng nhau.

Python cố ý làm một class trở nên không hashable nếu bạn định nghĩa `__eq__` mà không định nghĩa `__hash__`. Điều này ngăn set hoặc dict dùng một quy tắc hash không khớp với equality mới. Ngay cả khi đã viết `__hash__`, đừng thay đổi các field tham gia hash trong lúc object đang nằm trong set hoặc làm dict key. Buổi sau, `frozen dataclass` sẽ giúp ta biểu diễn loại object ít có nguy cơ bị sửa như vậy.

Khi đọc một class có các special methods, hãy nối cú pháp bên ngoài với method được gọi: `repr(x)` tới `__repr__`, `str(x)` tới `__str__`, và `a == b` tới `__eq__`.

## Identity, equality và representation giải quyết ba việc

`first is second` là `False` vì hai lần gọi constructor tạo hai object. `first == second` là `True` vì `__eq__` so sánh cặp `(x, y)`. `repr(first)` là string mô tả object để người viết code xem được state. Ba kết quả không mâu thuẫn: một object có identity riêng, nhưng có thể có cùng value với object khác và cùng cách biểu diễn. Đừng dùng `is` thay `==` khi muốn so sánh data. `is` thích hợp khi kiểm tra một singleton như `None` hoặc hỏi hai name có trỏ cùng object hay không.

`__repr__` nên đủ rõ để người debug nhận ra class và các field quan trọng. Cú pháp giống constructor như `Coordinate(2, 3)` là một lựa chọn hữu ích khi có thể, nhưng không phải mọi representation đều cần chạy lại để tạo object. `__str__` phục vụ cách hiển thị thân thiện hơn. Nếu chỉ định nghĩa `__repr__`, `print(first)` vẫn có output dùng được qua fallback; nếu định nghĩa cả hai, `repr(first)` và `str(first)` có thể khác. Khi list chứa các instance được in ra, Python thường dùng `repr` của từng element, nên method ấy có giá trị vượt ngoài lời gọi trực tiếp.

## Hash yêu cầu state ổn định

Set và dict tra cứu bằng hash rồi dùng equality để phân biệt object. Quy tắc bắt buộc là nếu `a == b` thì `hash(a) == hash(b)`. Chiều ngược lại không bắt buộc: hai object khác nhau có thể tình cờ cùng hash. Ở ví dụ, cả equality và hash đều dựa trên `(x, y)` nên hai coordinate có cùng value được set xem như một element. Nhưng class cho phép sửa `x` sau khi object đã nằm trong set. Khi đó hash mới không còn phù hợp vị trí đã lưu, khiến tra cứu có thể hành xử lạ. Một object dùng làm key nên có field tham gia hash ổn định trong thời gian nó nằm trong collection.

Python vô hiệu hash mặc định nếu bạn tự viết `__eq__` mà không có `__hash__` tương ứng. Đây là tín hiệu bảo vệ, không phải lỗi ngẫu nhiên của set. Nếu object cần mutable, thường không cho nó làm key; nếu cần làm key, hãy cân nhắc value object bất biến, chẳng hạn frozen dataclass ở bài sau. Với ví dụ hiện tại, `len({first, second})` là 1 vì equality nói hai value bằng nhau và hash cũng nhất quán. Nếu bỏ `__hash__`, việc tạo set sẽ raise `TypeError` thay vì in 2; Python không thể tin quy tắc hash của class nữa.
## Biến thể: chỉ viết repr

Nếu không định nghĩa `__str__`, `str(object)` dùng `__repr__` như đường dự phòng. Điều này hữu ích khi bạn mới cần một cách nhìn state rõ ràng:

```python
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Point({self.x}, {self.y})"

point = Point(1, 2)
print(repr(point))
print(str(point))
```

```text
Point(1, 2)
Point(1, 2)
```

Một `__str__` riêng chỉ cần thiết khi cách trình bày cho người dùng khác cách debug. Nếu bạn in list các `Point`, representation của từng element cũng được dùng, nên `__repr__` thường là điểm bắt đầu tốt.

## Biến thể: equality khác identity

Hai lần gọi class tạo hai object, dù bạn định nghĩa equality theo cùng dữ liệu:

```python
class Point:
    def __init__(self, x):
        self.x = x

    def __eq__(self, other):
        if not isinstance(other, Point):
            return NotImplemented
        return self.x == other.x

first = Point(4)
second = Point(4)
print(first is second)
print(first == second)
```

```text
False
True
```

`is` không gọi `__eq__`; nó chỉ xét identity. `==` gọi quy tắc equality. `NotImplemented` báo cho Python rằng class này chưa biết so với type kia, không phải value boolean `False` để caller dùng trực tiếp.

## Ba lỗi thường gặp

**Định nghĩa equality rồi dùng object làm set element mà không có hash.** Python vô hiệu hash mặc định khi bạn thêm `__eq__`:

```python
class Point:
    def __eq__(self, other):
        return isinstance(other, Point)

print({Point()})
```

```text
TypeError: unhashable type: 'Point'
```

Nếu object cần mutable, có thể chấp nhận việc không hashable. Nếu nó cần làm key, thiết kế value object có state ổn định và quy tắc `__hash__` nhất quán với `__eq__`.

**Return value không phải string từ `__repr__`.** `repr` cần một string:

```python
class Point:
    def __repr__(self):
        return 7

print(repr(Point()))
```

```text
TypeError: __repr__ returned non-string (type int)
```

Sửa thành `return "Point(...)"` hoặc một f-string mô tả field. Đừng return dict hay tuple dù chúng chứa data bạn muốn hiển thị.

**Return value không phải integer từ `__hash__`.** Set và dict cần một integer hash:

```python
class Point:
    def __hash__(self):
        return "point"

print(hash(Point()))
```

```text
TypeError: __hash__ method should return an integer
```

Sửa bằng `return hash((self.x, self.y))` khi equality cũng dựa vào cùng cặp field và các field ổn định. Viết một số ngẫu nhiên hoặc string không đáp ứng contract.

## Trường hợp biên và giới hạn

`__eq__` so với object type khác nên trả `NotImplemented` để Python thử phía còn lại; nếu cả hai phía không biết so, kết quả `==` thường là `False`. Hai object khác nhau có thể cùng hash mà không bằng nhau; hash chỉ giúp tìm vùng tra cứu, equality mới quyết định chúng có là cùng value. Không nên sửa `x` hoặc `y` của một coordinate đã dùng làm set element hoặc dict key nếu hash dựa vào chúng. Set có thể không tìm lại được object vì vị trí lưu dựa trên hash cũ. `frozen dataclass` ở bài sau giảm nguy cơ sửa field trực tiếp, nhưng không làm mutable object lồng bên trong tự nhiên trở nên bất biến.

## Hai bản ghi cùng value vẫn có identity khác

```python
class ProductCode:
    def __init__(self, value):
        self._value = value

    @property
    def value(self):
        return self._value

    def __eq__(self, other):
        if not isinstance(other, ProductCode):
            return NotImplemented
        return self.value == other.value

    def __hash__(self):
        return hash(self.value)

first = ProductCode("P1")
second = ProductCode("P1")
print(first == second)
print(first is second)
print(len({first, second}))
```

Output là True, False, 1. Hai instance được tạo riêng, nhưng class này định nghĩa equality theo mã. Set dùng equality cùng hash nên xem chúng là cùng một value logic. Property chỉ đọc thể hiện rằng caller không nên đổi mã sau khi tạo.

### Đại diện dễ đọc không quyết định bằng nhau

repr giúp bạn nhìn object khi debug. Hai repr giống nhau không tự khiến == đúng; đó là một hợp đồng khác. Tương tự, hai object bằng nhau không nhất thiết có cùng identity.

Nếu tự viết equality theo code, hash cũng phải dựa trên dữ liệu nhất quán với quy tắc ấy: hai object bằng nhau phải có hash bằng nhau. Dữ liệu quyết định hash cần ổn định trong thời gian object nằm trong dict hoặc set. Sửa field tham gia hash có thể khiến cấu trúc tra cứu không còn tìm đúng vị trí.

Ví dụ giữ mã bằng string và không công bố setter. Dấu gạch dưới vẫn chỉ là quy ước: caller phải tôn trọng việc không sửa _value. Nếu domain cần cho phép mã thay đổi, hãy cân nhắc để object không hashable thay vì đưa nó vào set rồi sửa dữ liệu quyết định hash.

## Tóm tắt

- `__repr__` phục vụ representation, còn `__str__` phục vụ string hiển thị.
- `is` so identity; `==` dùng quy tắc `__eq__` để so value.
- Nếu hai object bằng nhau và hashable, hash của chúng phải bằng nhau.
- Viết `__eq__` mà không có hash phù hợp khiến instance không hashable.
- Giữ những field tham gia hash ổn định khi object nằm trong set hoặc làm dict key.

Bài sau dùng dataclass để tạo các method thường gặp từ danh sách field và xử lý default cho collection đúng cách.
