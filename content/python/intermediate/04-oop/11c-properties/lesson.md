---
schema_version: 1
title: "Property và setter"
description: "Tính một attribute khi đọc và kiểm tra value ở mỗi lần gán."
id: python-intermediate-properties
order: 14
status: published
estimated_minutes: 35
time_breakdown:
  reading: 16
  practice: 15
  quiz: 4
prerequisites: ["python-intermediate-class-methods"]
runtime_target: CPython 3.12
---

# Property và setter

## Điều bạn cần làm được

Bạn cần đặt quy tắc dữ liệu trên mọi đường gán được công khai và giữ state cũ khi một giá trị mới bị từ chối.

## Khi một attribute cần quy tắc

Với instance attribute thông thường, `item.value = new_value` thay value trực tiếp. Cú pháp ấy rất dễ đọc, nhưng đôi khi class cần kiểm tra trước khi chấp nhận phép gán. Một trường hợp khác là value có thể tính từ attribute hiện có, nên lưu thêm một bản riêng sẽ khiến hai bản không còn khớp.

**Property** cho phép class chạy code khi người dùng đọc hoặc gán attribute, trong khi cách dùng bên ngoài vẫn là `item.value`, không phải `item.value()`.

## Value được tính khi đọc

```python
class Percentage:
    def __init__(self, value):
        self.value = value

    @property
    def fraction(self):
        return self.value / 100

rate = Percentage(25)
print(rate.fraction)
rate.value = 40
print(rate.fraction)
```

```text
0.25
0.4
```

`fraction` không được lưu riêng. Mỗi lần đọc `rate.fraction`, method bên dưới `@property` tính lại từ `rate.value`. Vì chỉ có getter, phép gán vào `rate.fraction` sẽ bị từ chối.

## Setter kiểm tra mỗi phép gán

Ta cũng có thể đặt getter và setter cho cùng một tên. Value thật được giữ trong `_value`; dấu gạch dưới đầu tên báo đây là phần nội bộ theo quy ước.

```python
class Percentage:
    def __init__(self, value):
        self.value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        if not 0 <= new_value <= 100:
            raise ValueError("value must be between 0 and 100")
        self._value = new_value

rate = Percentage(25)
rate.value = 40
print(rate.value)
```

```text
40
```

`self.value = value` trong `__init__` cũng đi qua setter. Vì vậy value sai bị chặn ngay khi tạo instance, chứ không chỉ ở những lần sửa về sau. Trong setter, ta gán vào `self._value`; nếu lại gán vào `self.value`, setter sẽ tự gọi lại mãi.

## Không cần property cho mọi attribute

Attribute thông thường là điểm bắt đầu tốt. Khi thật sự cần một value tính ra hoặc quy tắc kiểm tra lúc gán, property cho phép thêm quy tắc ấy mà cách đọc `item.value` ở bên ngoài vẫn giữ nguyên. Hãy xác định phần nào là data được lưu và phần nào được tính mỗi lần đọc.

## Property nằm trong đường lookup attribute

Bên ngoài class, `rate.fraction` trông như đọc value lưu sẵn. Nhưng `@property` biến method `fraction` thành descriptor mà Python gọi khi attribute được đọc. Vì phép tính chạy mỗi lần, thay `rate.value` từ 25 thành 40 làm `rate.fraction` đổi từ 0.25 thành 0.4 mà không cần đồng bộ hai field. Lưu cả `value` và `fraction` riêng sẽ tạo câu hỏi khó: nếu một field đổi mà field kia không đổi thì value nào đúng? Value tính được nên thường chỉ có một nguồn dữ liệu gốc.

Setter cũng nằm trong đường gán attribute. Trong `__init__`, `self.value = value` gọi setter, nên constructor kiểm tra value ngay từ đầu. Sau đó `rate.value = 40` lại qua cùng quy tắc. Setter lưu vào `self._value` để tránh tự gọi lại. Nếu setter viết `self.value = new_value`, phép gán lại kích hoạt chính setter đó và tiếp tục lặp cho tới khi lỗi recursion xuất hiện. Dấu gạch dưới không chặn ai đọc `_value`; nó chỉ báo đây là chi tiết nội bộ, còn interface mà class muốn người khác dùng là `value`.

## Một quy tắc cần áp dụng ở mọi lối vào

Giả sử chỉ kiểm tra value trong `__init__`, rồi để caller gán tự do `rate.value = 200`. Object hợp lệ lúc tạo nhưng sai sau khi cập nhật. Property có ích khi quy tắc “value nằm trong 0 đến 100” phải đúng cho mọi phép gán. Nếu value sai, setter raise `ValueError` trước khi thay `_value`, nên value cũ vẫn còn. Ví dụ `rate.value = -1` thất bại và một lần đọc `rate.value` tiếp theo vẫn thấy 40, vì dòng lưu value mới không được thực hiện.

Đừng dùng property để giấu một operation tốn thời gian hoặc có side effect bất ngờ. Người đọc thường kỳ vọng `item.value` là phép đọc tương đối đơn giản; nếu nó tải file hoặc gọi network, method có tên rõ sẽ giúp hiểu chi phí hơn. Property cũng không cần thiết cho field công khai không có quy tắc đặc biệt. Hãy bắt đầu từ attribute bình thường, rồi thêm getter hoặc setter khi xuất hiện một invariant thật sự hoặc một value tính từ state khác. Như vậy cú pháp đơn giản của caller vẫn đi cùng behavior có thể dự đoán.
## Biến thể: value tính từ hai attributes

Property có thể ghép nhiều nguồn dữ liệu mà không lưu kết quả phụ. Khi một nguồn đổi, lần đọc sau tự tính lại:

```python
class Rectangle:
    def __init__(self, width, height):
        self.width = width
        self.height = height

    @property
    def area(self):
        return self.width * self.height

shape = Rectangle(3, 4)
print(shape.area)
shape.width = 5
print(shape.area)
```

```text
12
20
```

`area` không có một ô lưu riêng trong instance. Hai lần đọc gọi cùng getter nhưng thấy `width` khác nhau. Nếu phép tính rất nặng hoặc kết quả cần giữ cố định ở một thời điểm, một method hay cache có quy tắc rõ sẽ phù hợp hơn.

## Biến thể: setter giữ value cũ khi bị từ chối

Một setter nên kiểm tra trước khi gán. Nếu raise `ValueError`, state cũ vẫn nguyên:

```python
class Percentage:
    def __init__(self, value):
        self.value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, new_value):
        if not 0 <= new_value <= 100:
            raise ValueError("out of range")
        self._value = new_value

rate = Percentage(25)
try:
    rate.value = 120
except ValueError as error:
    print(error)
print(rate.value)
```

```text
out of range
25
```

`__init__` gọi setter khi tạo object. Sau đó phép gán `120` cũng đi qua setter, nhưng dừng ở `raise` trước khi chạm `_value`. Tách bước kiểm tra và bước lưu giúp invariant “0 đến 100” không bị phá bởi một lần gán thất bại.

## Ba lỗi hay gặp

**Gán lại chính property trong setter.** Mỗi lần gán gọi lại setter, tạo recursion:

```python
class Box:
    @property
    def size(self):
        return self._size

    @size.setter
    def size(self, value):
        self.size = value

box = Box()
box.size = 2
```

```text
RecursionError: maximum recursion depth exceeded
```

Sửa dòng cuối của setter thành `self._size = value`. Getter đọc `_size`, còn setter quản lý đường gán công khai `size`.

**Gán vào property chỉ có getter.** `fraction` ở ví dụ đầu là value tính toán, không có setter:

```python
class Percentage:
    @property
    def fraction(self):
        return 0.25

rate = Percentage()
rate.fraction = 0.5
```

```text
AttributeError: property 'fraction' of 'Percentage' object has no setter
```

Nếu muốn thay `fraction`, hãy thay dữ liệu gốc mà getter dùng, hoặc thiết kế setter tương ứng. Đừng lưu hai value độc lập rồi phải tự đồng bộ chúng.

**Để lọt value sai qua đường khác.** Trong ví dụ có setter, `rate._value = 200` bỏ qua kiểm tra vì `_value` là attribute thường. Code vẫn chạy nhưng phá invariant. Dấu `_` chỉ là quy ước cho người dùng class; nó không phải cơ chế bảo mật. Hãy giữ thao tác nội bộ trong class và hướng caller gán qua `rate.value`.

## Trường hợp biên và giới hạn

Với setter `0 <= value <= 100`, cả `0` và `100` đều hợp lệ vì dùng `<=`. `None` sẽ gây `TypeError` ở phép so sánh trước khi có thông báo `ValueError` tùy biến. Nếu `None` có thể tới từ input, hãy kiểm tra type hoặc đặt thông báo lỗi riêng trước phép so sánh. `float("nan")` cũng không nằm trong khoảng theo phép so sánh thông thường, nhưng đừng dựa vào một biểu thức ngắn để thay mọi quy tắc validation. Property getter chạy mỗi lần đọc, nên tránh giấu I/O hay thay đổi state khó đoán trong đó.

## Xác thực trước khi thay state

```python
class Stock:
    def __init__(self, quantity):
        self.quantity = quantity

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        if value < 0:
            raise ValueError("quantity must be non-negative")
        self._quantity = value

stock = Stock(3)
print(stock.quantity)
```

Output là `3`. __init__ gán qua property nên cũng chịu cùng quy tắc với các phép gán sau này. Trong setter, kiểm tra diễn ra trước khi cập nhật _quantity; gán -1 bị từ chối và value hợp lệ cũ vẫn còn.

### Dấu gạch dưới là quy ước sử dụng

Caller vẫn có thể chủ động ghi stock._quantity. Một dấu gạch dưới báo đây là chi tiết nội bộ cần được tôn trọng; nó không tạo một vùng dữ liệu không thể truy cập.

Property phù hợp khi bạn muốn giữ giao diện attribute đơn giản nhưng cần kiểm soát đọc hoặc ghi. Không nên giấu một tác vụ network chậm hay một thay đổi lớn sau thao tác đọc trông như truy cập dữ liệu rẻ. Người dùng object cần dự đoán được chi phí, lỗi và side effect của giao diện họ gọi.

## Tóm tắt

- `@property` cho phép tính value khi đọc bằng cú pháp attribute.
- `@name.setter` chạy khi gán vào property cùng tên, kể cả trong `__init__`.
- Setter nên kiểm tra trước rồi mới lưu vào backing attribute để giữ invariant.
- Getter không có setter là read-only qua tên property ấy.
- Dùng method rõ tên nếu operation tốn thời gian hoặc có side effect đáng chú ý.

Bài tiếp theo quay lại cách ghép object: composition cho một object giữ và dùng object khác thay vì dồn mọi state vào một class.
