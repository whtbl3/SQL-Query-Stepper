---
schema_version: 1
title: "Instance method, classmethod và staticmethod"
description: "Nhận ra method nhận self, method nhận cls và function đặt trong class."
id: python-intermediate-class-methods
order: 13
status: published
estimated_minutes: 35
time_breakdown:
  reading: 16
  practice: 15
  quiz: 4
prerequisites: ["python-intermediate-class-attributes"]
runtime_target: CPython 3.12
---

# Instance method, classmethod và staticmethod

## Điều bạn cần làm được

Bạn cần chọn instance method, classmethod hay staticmethod theo dữ liệu lời gọi cần dùng và giữ constructor thay thế tương thích với subclass.

## Cùng nằm trong class, nhưng nhận gì?

Method quen thuộc như `book.summary()` nhận instance qua `self`. Nó đọc hoặc thay đổi state của chính instance ấy. Python còn cho phép một method nhận **class** thay cho instance, hoặc không tự nhận cả hai. Nhìn parameter đầu tiên và decorator, bạn sẽ biết lời gọi đang làm việc ở cấp nào.

| Cách định nghĩa | Đối tượng được Python truyền vào | Thường gọi qua |
| --- | --- | --- |
| Instance method | `self` — instance | `item.method()` |
| `@classmethod` | `cls` — class | `Item.method()` |
| `@staticmethod` | Không có `self` hoặc `cls` tự động | `Item.method()` |

## Classmethod làm constructor thay thế

Một class chỉ có một `__init__`, nhưng có thể nhận data ban đầu ở nhiều dạng. `@classmethod` cho ta một tên rõ ràng cho cách tạo khác. Nó nhận class đang gọi qua `cls`, rồi dùng `cls(...)` để tạo instance.

`@classmethod` còn phù hợp với operation cần đọc cấu hình trên class nhưng không cần một instance. Khi gọi qua class con, `cls` cho phép operation đọc attribute đã được class con override. `@staticmethod` không nhận `cls`, nên nếu bên trong nó viết cứng tên class cha, subclass sẽ không tự thay tên ấy. Sự khác biệt này quan trọng khi một hệ class được mở rộng, dù ví dụ conversion ban đầu còn nhỏ.

```python
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    def display(self):
        return f"{self.celsius:.1f} C"

    @classmethod
    def from_fahrenheit(cls, fahrenheit):
        return cls((fahrenheit - 32) * 5 / 9)

    @staticmethod
    def is_valid_celsius(value):
        return value >= -273.15

reading = Temperature.from_fahrenheit(68)
print(reading.display())
print(Temperature.is_valid_celsius(-300))
```

```text
20.0 C
False
```

`from_fahrenheit()` đổi input rồi gọi `cls(...)`. Viết `cls` thay vì viết cứng `Temperature` còn có ích khi class con kế thừa constructor này: lời gọi trên class con sẽ tạo object của class con.

## Staticmethod không nhận object hay class

`is_valid_celsius()` chỉ tính từ argument `value`; nó không cần `self` hoặc `cls`. `@staticmethod` giữ function này trong class nhưng không đưa thêm argument vào lời gọi. Nếu một function hoàn toàn không gắn với class, đặt nó ở cấp module cũng là lựa chọn tốt. Staticmethod có ý nghĩa khi tên của nó rõ ràng thuộc nhóm operation của class.

Đừng chọn decorator chỉ vì muốn gọi một method qua tên class. Hãy hỏi method cần đọc gì: state của một instance, thông tin của class, hay chỉ các argument được truyền vào?

## Lời gọi trông giống nhau, argument ngầm khác nhau

Cả `item.method()` và `Item.method()` đều có dấu chấm, nhưng decorator quyết định Python tự đưa gì vào method. Instance method nhận đúng object đang gọi qua `self`. Classmethod nhận class qua `cls`, ngay cả khi bạn gọi nó từ một instance. Staticmethod không nhận argument ngầm nào. Vì vậy, nếu đổi decorator mà không đổi signature, lỗi thường là thiếu hoặc thừa argument. Đọc định nghĩa cùng lời gọi sẽ rõ hơn chỉ nhìn cú pháp tại nơi gọi.

Trong `from_fahrenheit`, `cls((fahrenheit - 32) * 5 / 9)` gọi class đang nhận method. Nếu `CelsiusReading` là class con phù hợp và gọi `CelsiusReading.from_fahrenheit(68)`, `cls` là `CelsiusReading` nên kết quả là instance class con. Viết cứng `Temperature(...)` sẽ luôn tạo class cha, làm mất khả năng ấy. Đây là lý do constructor thay thế thường là classmethod. Nó biến một dạng input khác thành những argument mà `__init__` hiểu, rồi để class tạo object.

## Staticmethod nên gần class tới mức nào?

`is_valid_celsius(value)` không đọc instance và không cần biết class cụ thể. Staticmethod giữ tên operation gần `Temperature`, cho caller tìm thấy một quy tắc liên quan. Nhưng nếu function được dùng rộng rãi ngoài class hoặc không nói gì về khái niệm của class, function cấp module có thể rõ hơn. Đặt trong class không làm function có thêm quyền đặc biệt; nó chỉ thay nơi name được tổ chức. Đừng biến mọi helper thành staticmethod chỉ vì file đã có class.

Một phép kiểm tra đơn giản là hỏi data cần thiết đến từ đâu. `display()` cần `self.celsius` nên là instance method. `from_fahrenheit()` cần tạo đúng type đang gọi nên dùng `cls`. `is_valid_celsius()` chỉ cần `value` nên không cần object ngầm. Với `Temperature.from_fahrenheit(32)`, conversion cho `0.0` Celsius; `display()` sẽ cho `"0.0 C"` vì format một chữ số thập phân. Với `Temperature.is_valid_celsius(-300)`, kết quả `False` do value nhỏ hơn giới hạn; không có instance nào được tạo trong phép kiểm tra này.
## Biến thể: class con nhận đúng type

`cls` không bị khóa vào class nơi method được viết. Khi class con gọi constructor thay thế, Python truyền class con vào `cls`:

```python
class Temperature:
    def __init__(self, celsius):
        self.celsius = celsius

    @classmethod
    def from_fahrenheit(cls, value):
        return cls((value - 32) * 5 / 9)

class RoomTemperature(Temperature):
    pass

reading = RoomTemperature.from_fahrenheit(32)
print(type(reading).__name__, reading.celsius)
```

```text
RoomTemperature 0.0
```

`RoomTemperature` chưa định nghĩa lại method, nhưng `cls` là `RoomTemperature` vì đó là class nhận lời gọi. Nếu thay `cls(...)` bằng `Temperature(...)`, kết quả sẽ mang type cha. Dùng classmethod cho constructor thay thế giúp giữ đúng type khi mở rộng class.

## Biến thể: staticmethod chỉ nhận argument tường minh

Một staticmethod cũng có thể được gọi qua instance, nhưng instance không được truyền vào function:

```python
class Temperature:
    @staticmethod
    def above_freezing(value):
        return value > 0

reading = Temperature()
print(Temperature.above_freezing(5))
print(reading.above_freezing(-2))
```

```text
True
False
```

Hai lời gọi chỉ truyền `5` và `-2`. Cú pháp `reading.above_freezing(...)` không khiến function đọc state của `reading`; nếu cần `reading.celsius`, hãy dùng instance method.

## Ba lỗi thường gặp

**Quên decorator của classmethod.** Nếu định nghĩa parameter `cls` nhưng không thêm `@classmethod`, lời gọi qua class không tự truyền class vào:

```python
class Temperature:
    def from_fahrenheit(cls, value):
        return value

print(Temperature.from_fahrenheit(68))
```

```text
TypeError: Temperature.from_fahrenheit() missing 1 required positional argument: 'value'
```

Sửa bằng `@classmethod` nếu mục tiêu là nhận class. Đừng chỉ đổi tên `cls` thành `self`: tên parameter không tạo binding; decorator và nơi gọi mới quyết định.

**Mang `self` vào staticmethod.** Staticmethod không tự nhận instance, nên signature dưới đây đòi hai argument thật từ caller:

```python
class Temperature:
    @staticmethod
    def check(self, value):
        return value > 0

print(Temperature.check(5))
```

```text
TypeError: Temperature.check() missing 1 required positional argument: 'value'
```

Nếu operation chỉ cần số, sửa thành `def check(value)`. Nếu cần state của instance, bỏ `@staticmethod` và gọi qua instance.

**Viết cứng class cha trong constructor thay thế.** Code vẫn chạy nhưng tạo sai type cho class con:

```python
class Temperature:
    @classmethod
    def make(cls, value):
        return Temperature(value)

    def __init__(self, value):
        self.value = value

class RoomTemperature(Temperature):
    pass

print(type(RoomTemperature.make(5)).__name__)
```

```text
Temperature
```

Nếu muốn giữ subclass, sửa dòng return thành `return cls(value)`. Đây là lỗi về contract, không phải lỗi cú pháp, nên cần kiểm tra type của object trả về.

## Trường hợp biên và cách chọn

`from_fahrenheit` nhận `None` sẽ báo `TypeError` khi trừ `32`; nếu dữ liệu đầu vào có thể thiếu, hãy kiểm tra trước khi tính. Một staticmethod dùng hoàn toàn các argument bên ngoài có thể được viết ở cấp module nếu nó không thực sự thuộc khái niệm của class. Một classmethod thường dùng `cls` để đọc class attribute hoặc tạo instance; nếu method phải sửa state của một object cụ thể, dùng instance method. Khi `__init__` của subclass yêu cầu thêm argument, classmethod kế thừa dùng `cls(...)` cũng phải được điều chỉnh để cấp đủ argument. `cls` giữ type, nhưng không tự giải quyết mọi khác biệt về constructor.

## Tạo object từ một dạng đầu vào khác

```python
class Product:
    def __init__(self, code):
        self.code = code

    @classmethod
    def from_text(cls, text):
        return cls(text.strip().upper())

class SpecialProduct(Product):
    pass

product = SpecialProduct.from_text(" pen ")
print(type(product).__name__, product.code)
```

Output là `SpecialProduct PEN`. cls là class nhận lời gọi, nên constructor thay thế tạo đúng subclass. Viết Product(...) cứng trong from_text sẽ luôn tạo Product, làm mất ý nghĩa thay thế khi gọi qua class con.

### Một decorator không tự giải quyết sự khác biệt constructor

Ví dụ hoạt động vì subclass dùng constructor tương thích. Nếu SpecialProduct bắt buộc thêm argument, from_text kế thừa có thể không tạo được object hợp lệ. Thiết kế constructor thay thế cần nói rõ thông tin nào đủ để tạo mọi type được hỗ trợ.

Instance method dùng self khi cần state riêng. Classmethod dùng cls khi cần tạo hoặc làm việc với class nhận lời gọi. Staticmethod chỉ nhận những argument được truyền tường minh; nếu function không liên quan chặt với domain của class, để ở module có thể dễ tìm và tái sử dụng hơn. Chọn theo dependency thực tế của operation, không theo mục tiêu gom tất cả functions vào class.

## Tóm tắt

- Instance method nhận `self`, nên dùng cho state của một object cụ thể.
- `@classmethod` nhận `cls`, thích hợp cho constructor thay thế và state của class.
- `@staticmethod` không tự nhận object hay class; nó chỉ dùng argument caller cung cấp.
- Chọn method type theo dữ liệu cần đọc, không theo vị trí dấu chấm lúc gọi.
- Trong constructor thay thế, `cls(...)` giữ type của subclass nếu constructor tương thích.

Bài tiếp theo dùng property để kiểm soát việc đọc và gán một attribute mà vẫn giữ cú pháp dấu chấm quen thuộc.
