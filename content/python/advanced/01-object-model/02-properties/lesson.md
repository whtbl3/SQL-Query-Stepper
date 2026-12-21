---
schema_version: 1
title: "Kiểm soát attributes với property"
description: "Giữ cú pháp gán attribute và kiểm tra data trước khi lưu."
id: python-advanced-properties
order: 2
status: published
estimated_minutes: 39
time_breakdown:
  reading: 21
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-references-copying"]
runtime_target: CPython 3.12
---

# Kiểm soát attributes với property

Một chương trình quản lý stock có thể bắt đầu bằng `item.quantity = 2`. Sau đó một phần code khác gán `item.quantity = -4`. Python cho phép gán như vậy nếu `quantity` chỉ là instance attribute thông thường, nhưng số lượng âm làm những phép tính sau khó hiểu. Bạn có thể nhớ kiểm tra ở từng nơi gán. Cách ấy dễ sót khi class được dùng ở nhiều module. Ta muốn giữ cú pháp attribute đơn giản, đồng thời buộc mọi phép gán đi qua cùng một quy tắc.

## Điều bạn cần làm được

Bạn cần giữ invariant của object qua mọi đường công khai và đánh giá tính tương thích khi chuyển attribute thường thành property.

## Attribute có thể mang theo một quy tắc

Một instance attribute thông thường cho phép code bên ngoài đọc và gán trực tiếp. Điều đó đơn giản và thường là đủ. Nhưng nếu một value phải luôn thỏa một điều kiện, mọi lần gán đều cần đi qua cùng một bước kiểm tra. `property` đặt bước ấy phía sau cú pháp attribute quen thuộc.

Hãy xem **property** như một cổng cho một attribute: khi đọc thì đi qua **getter** (method trả value), khi ghi thì đi qua **setter** (method nhận value mới). Bên ngoài vẫn viết `item.quantity`, còn class quyết định cách đọc và cách lưu. Mô hình luồng chạy là:

```text
item.quantity          → getter → self._quantity
item.quantity = value  → setter → check → self._quantity = value
```

Đây là interface của object, không phải hai biến `quantity` và `_quantity` tự đồng bộ. Bạn phải viết getter và setter sao cho chúng cùng dùng một nơi lưu.

Ta bắt đầu bằng một getter. `@property` khiến method được đọc như `item.quantity`, không cần cặp ngoặc `()`. Nếu chỉ có getter, code bên ngoài không thể gán vào property. Muốn cho phép gán có kiểm tra, ta thêm setter.

## Đọc cú pháp của một property

Mẫu thường gặp là `@property` trên method `def quantity(self)`, tiếp theo là `@quantity.setter` trên method cũng tên `quantity` nhưng có thêm parameter `value`. Tên ở hai decorator phải khớp. Getter được gọi khi biểu thức cần value; setter được gọi khi assignment nhắm tới attribute ấy. `self._quantity` là attribute lưu state thật. Dấu `_` chỉ là convention, giúp người đọc thấy đây là chi tiết bên trong class. Property object được tạo trong thân class; Python dùng nó khi truy cập qua instance.

## Một đường vào cho mọi phép gán

```python
class Stock:
    def __init__(self, quantity: int):
        self.quantity = quantity

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        if value < 0:
            raise ValueError("quantity cannot be negative")
        self._quantity = value

item = Stock(2)
item.quantity = 5
print(item.quantity)
```

```text
5
```

Trong `__init__`, phép gán `self.quantity = quantity` cũng đi qua setter. Như vậy cả lúc tạo instance lẫn lúc đổi value đều tuân cùng quy tắc. Value thật được giữ ở `_quantity`; dấu `_` là quy ước rằng attribute ấy dành cho phần cài đặt bên trong class.

Theo từng bước, `Stock(2)` tạo instance rồi gọi `__init__` với `quantity=2`. Assignment trong `__init__` gọi setter; điều kiện `2 < 0` sai nên `_quantity` nhận `2`. Dòng `item.quantity = 5` lại gọi setter; `_quantity` được thay bằng `5`. Dòng `print` gọi getter và nhận `5`. Có một nơi kiểm tra và một nơi lưu, nên không có đường riêng cho value lúc mới tạo. Bảng sau giúp phân biệt lời gọi với state:

| Operation | Method chạy | `_quantity` sau đó |
| --- | --- | ---: |
| `Stock(2)` | `__init__`, rồi setter | `2` |
| `item.quantity = 5` | setter | `5` |
| `print(item.quantity)` | getter | `5` |

Nếu setter viết `self.quantity = value` thay cho `self._quantity = value`, nó sẽ gọi lại chính setter, rồi tiếp tục lặp. Khi đọc một property, hãy lần theo chính xác tên attribute ở mỗi phía của phép gán.

## Theo luồng đọc và ghi qua property

Một property tạo ra một interface giống attribute, nhưng hai hướng truy cập đi qua hai method khác nhau. Khi đọc `item.quantity`, Python gọi getter và dùng value nó trả về. Khi ghi `item.quantity = 5`, Python gọi setter với `5`; chỉ setter quyết định có lưu hay báo lỗi. Vì vậy `item.quantity += 1` không phải một thao tác sửa trực tiếp `_quantity`: Python đọc property, cộng một, rồi ghi value mới qua setter. Nếu setter từ chối value mới, value cũ vẫn nằm ở nơi lưu ban đầu.

Hãy nhìn kỹ lúc khởi tạo `Stock`. `self.quantity = quantity` trong `__init__` là một phép gán property, dù object đang được tạo. Điều này tránh có hai đường kiểm tra khác nhau giữa construction và update. Nhưng nó cũng có nghĩa getter hoặc setter không được phụ thuộc vào những attribute chưa khởi tạo. Khi một class có nhiều property liên quan, hãy xác định thứ tự thiết lập state trước khi dùng chúng.

## Computed property

Property còn hữu ích khi một value được tính từ các attribute khác. Ta không cần lưu thêm một bản dễ bị cũ đi:

```python
class Rectangle:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height

    @property
    def area(self) -> int:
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

`area` được tính khi đọc, nên phản ánh width mới. Hãy dùng attribute thường khi chưa cần quy tắc đặc biệt; chuyển sang property khi việc kiểm tra hoặc tính toán thực sự làm interface rõ hơn.

Biến thể thứ hai trả một boolean thay vì number. Nó cho thấy computed property có thể biểu diễn một câu hỏi về state hiện tại:

```python
class Ticket:
    def __init__(self, used):
        self.used = used

    @property
    def open(self):
        return self.used < 5

ticket = Ticket(4)
print(ticket.open)
ticket.used = 5
print(ticket.open)
```

```text
True
False
```

Getter chạy ở cả hai dòng `print`; kết quả thay đổi vì `used` thay đổi. Ta không cần lưu riêng `_open` rồi cố nhớ cập nhật mỗi khi `used` đổi. Đây là trường hợp property cải thiện interface: người đọc hỏi `ticket.open` như một trạng thái hiện thời.

## Chọn invariant và cách báo lỗi

Điều kiện `quantity >= 0` là một **invariant**: bất cứ lúc nào instance được quan sát bình thường, quantity phải hợp lệ. Setter là nơi thuận tiện để giữ invariant khi người dùng gán giá trị. Nó nên nêu lỗi rõ ràng. Nếu `value` là string, phép so sánh với `0` sẽ gây `TypeError`; nếu interface của bạn đòi integer, bạn có thể kiểm tra type và báo lỗi riêng. Đừng âm thầm ép mọi input thành integer nếu điều đó khiến lỗi dữ liệu bị che đi. Quy tắc của property cần nhất quán với hợp đồng của class.

Dấu `_` ở `_quantity` chỉ là convention, không khóa truy cập. Code bên ngoài vẫn có thể gán trực tiếp `_quantity` và bỏ qua setter. Property giúp thiết kế một interface rõ ràng cho người dùng class; nó không phải cơ chế bảo mật. Nếu cần object bất biến, phải thiết kế toàn bộ cách khởi tạo và cập nhật, thay vì trông đợi một setter duy nhất.

## Khi nào tính, khi nào lưu?

`area` trong ví dụ là một computed property: nó tính từ width và height ở thời điểm đọc. Nếu lưu sẵn một `_area`, mỗi lần đổi width hoặc height bạn phải nhớ cập nhật nó. Việc lưu thêm state trùng lặp mở đường cho hai value mâu thuẫn. Ngược lại, nếu tính toán rất đắt và các input hiếm đổi, caching có thể hợp lý, nhưng lúc ấy cần quy tắc invalidation rõ ràng. Ở đây phép nhân rẻ, nên tính lại vừa đơn giản vừa đúng.

Thử tự lần theo `item.quantity = -1`: setter được gọi lúc nào, có dòng nào thay `_quantity` không, và sau exception thì `item.quantity` là bao nhiêu? Trả lời bằng thứ tự thực thi, không cần chạy code trước.

Sự kiểm tra `value < 0` xảy ra trước dòng gán `self._quantity = value`, nên setter raise `ValueError` và `_quantity` vẫn là `5`. Đọc `item.quantity` sau khi bắt lỗi vẫn trả `5`.

## Ba lỗi cần nhận ra

**Lỗi 1 — setter tự gọi lại chính mình.** Nếu gán vào tên property trong setter, mỗi lời gọi setter lại sinh lời gọi setter khác:

```python
class BadStock:
    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        self.quantity = value

item = BadStock()
item.quantity = 2
```

```text
RecursionError: maximum recursion depth exceeded
```

Sửa bằng cách ghi vào backing attribute, không ghi vào cổng đang chạy:

```python
    @quantity.setter
    def quantity(self, value):
        self._quantity = value
```

**Lỗi 2 — getter đọc nhưng không `return`.** Method kết thúc mà không `return` sẽ trả `None`, dù `_quantity` đã có value:

```python
class Box:
    def __init__(self):
        self._quantity = 2

    @property
    def quantity(self):
        self._quantity

print(Box().quantity)
```

```text
None
```

Getter phải trả value cho người gọi:

```python
    @property
    def quantity(self):
        return self._quantity
```

**Lỗi 3 — gọi property như method.** `item.quantity` đã là một `int` sau khi getter chạy; thêm `()` yêu cầu gọi chính `int` ấy:

```python
class Box:
    @property
    def quantity(self):
        return 2

print(Box().quantity())
```

```text
TypeError: 'int' object is not callable
```

Chỉ đọc attribute khi property biểu diễn value:

```python
print(Box().quantity)
```

## Trường hợp biên và giới hạn

Nếu quantity bằng `0`, setter ở ví dụ chấp nhận vì điều kiện chỉ từ chối số âm. Nếu `None` hoặc string đi vào, phép so sánh `value < 0` sẽ raise `TypeError`; một contract yêu cầu `int` nên kiểm tra type rõ ràng trước khi so sánh. `float('nan')` là trường hợp tinh tế: so sánh với `0` không báo âm, vì thế nếu domain đòi số hữu hạn, quy tắc kiểm tra phải chặt hơn. Với property tính toán tốn kém, mỗi lần đọc có thể làm lại công việc; hãy cân nhắc tên method nếu operation không hề rẻ hoặc có side effect. Property không ngăn code cố tình sửa `_quantity` trực tiếp và không thay thế một thiết kế immutable hoàn chỉnh.

## Một quy tắc cần đúng sau cả khi khởi tạo lẫn cập nhật

Giả sử giá không được âm. Nếu __init__ ghi thẳng _price còn setter kiểm tra value, object có thể được tạo với giá âm nhưng không được cập nhật sang giá âm. Hai lối vào đang áp dụng hai contract khác nhau.

Hãy cho constructor đi qua cùng bước validation hoặc gọi cùng một helper kiểm tra thuần. Với setter, xác thực trước khi ghi state mới để khi exception xảy ra, object vẫn giữ value hợp lệ cũ.

### Computed property không phải cache tự động

Một property total tính từ các dòng hàng sẽ được tính mỗi lần đọc trừ khi bạn chủ động cache. Nếu lưu cả total và các dòng hàng rồi cho sửa cả hai độc lập, bạn phải giải quyết việc đồng bộ. Giá trị dẫn xuất thường nên được tính từ một nguồn sự thật, hoặc có một cơ chế cập nhật/cache rõ ràng.

Chuyển public attribute thành property giúp giữ cú pháp obj.price, nhưng có thể thay đổi hành vi: phép gán trước đây thành công nay raise; đọc trước đây rẻ nay tốn thời gian. Vì vậy, tương thích cú pháp chưa đủ để kết luận tương thích giao diện.

Khi chọn property, hãy nêu rõ đọc có side effect không, ghi thất bại để lại state nào và caller có quyền phụ thuộc vào chi phí truy cập hay không. Những lời hứa đó quan trọng khi object được dùng ở nhiều module.

## Ghi nhớ

- Property giữ cú pháp attribute trong khi cho class kiểm soát việc đọc hoặc ghi.
- Getter trả value; setter nhận value mới và có thể kiểm tra trước khi lưu.
- Dùng backing attribute khác tên property để tránh setter gọi lại chính nó.
- Gán trong `__init__` qua property cũng đi vào setter.
- Computed property giảm state trùng lặp nhưng có thể tốn công mỗi lần đọc.

Bài tiếp theo xét các special methods: Python còn có những cú pháp tưởng đơn giản như `print(obj)` hoặc `obj == other` nhưng thực ra cũng gọi method của object.
