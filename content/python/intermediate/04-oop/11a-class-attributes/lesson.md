---
schema_version: 1
title: "Instance attribute và class attribute"
description: "Phân biệt dữ liệu riêng của từng instance với dữ liệu đặt trên class."
id: python-intermediate-class-attributes
order: 12
status: published
estimated_minutes: 36
time_breakdown:
  reading: 17
  practice: 15
  quiz: 4
prerequisites: ["python-intermediate-methods"]
runtime_target: CPython 3.12
---

# Instance attribute và class attribute

## Điều bạn cần làm được

Bạn cần xác định dữ liệu dùng chung ở class và dữ liệu riêng ở instance, đặc biệt khi value là list hoặc dict mutable.

## Dữ liệu nằm ở đâu?

Ở bài trước, `self.price` được tạo trong `__init__`. Mỗi instance giữ `price` của riêng mình. Đó là **instance attribute**. Nếu viết một attribute ngay trong thân class, attribute ấy thuộc về **class**. Các instance có thể đọc nó qua tên của mình, nhưng giá trị ban đầu chỉ được đặt ở một nơi.

Điều này dễ bị bỏ qua vì hai cách đọc trông giống nhau: `badge.name` và `badge.prefix` đều dùng dấu chấm. Khác biệt nằm ở nơi Python tìm thấy value.

## Theo dõi hai instance

```python
class Badge:
    prefix = "MEM"
    issued = 0

    def __init__(self, name):
        self.name = name
        Badge.issued += 1

    def label(self):
        return f"{self.prefix}-{self.name}"

first = Badge("Ada")
second = Badge("Ben")
print(Badge.issued, first.label(), second.label())
```

```text
2 MEM-Ada MEM-Ben
```

`name` được gán qua `self`, nên `first.name` và `second.name` độc lập. `prefix` và `issued` được viết trong thân class. Mỗi lần tạo `Badge`, code tăng `Badge.issued`; sau hai lần, bộ đếm của class là 2.

## Đọc qua instance, gán trên instance

Khi đọc `first.prefix`, Python tìm trên `first` trước. Không thấy attribute ấy ở instance, nó tìm tiếp trên `Badge` và nhận `"MEM"`. Nhưng phép gán `first.prefix = "VIP"` tạo một instance attribute mới trên `first`:

```python
first.prefix = "VIP"
print(first.label(), second.label(), Badge.prefix)
```

```text
VIP-Ada MEM-Ben MEM
```

Class attribute vẫn là `"MEM"`. Instance attribute mới của `first` đã **che** nó khi đọc qua `first`. Nếu muốn đổi một giá trị chung, hãy gán qua tên class.

Đặc biệt cẩn thận khi class attribute là list hoặc dict có thể sửa: các instance sẽ cùng nhìn thấy một object đó. Nếu mỗi instance cần collection riêng, hãy tạo nó trong `__init__` qua `self`.

## Chọn đúng nơi lưu

Một thuộc tính mô tả trạng thái riêng đi vào instance. Một giá trị mặc định hoặc bộ đếm dùng chung có thể đặt trên class. Khi đọc một lời gán, hãy nhìn phần đứng trước dấu chấm: `self.x` đang gắn attribute lên instance; `Badge.x` đang gắn nó lên class.

## Attribute lookup có hai nơi thường gặp

Khi đọc `item.category`, Python xem instance trước rồi mới tìm trên class. Class attribute là một default chung để các instance có thể nhìn thấy. Nếu instance chưa có attribute cùng tên, đọc qua instance vẫn trả value trên class; điều đó không chứng minh value được lưu riêng trên instance. `Item.category` nói rõ bạn đang đọc từ class. Khi gán `item.category = "Special"`, phép gán thông thường tạo instance attribute mới che class attribute; nó không sửa `Item.category`. Còn `Item.category = "General"` thay value chung mà các instance chưa che vẫn nhìn thấy.

Hình chụp trạng thái logic sau khi first.prefix = "VIP". Đường nét đứt biểu diễn việc tìm tiếp trên class khi instance chưa giữ attribute ấy.

![first có prefix VIP riêng; second dùng prefix MEM của Badge vì không có attribute riêng.](/images/lessons/python-class-attributes.svg)

Không có mũi tên từ first lên prefix của class ở kết quả đọc này, vì first đã che nó bằng value riêng. Badge.prefix vẫn là MEM và second vẫn dùng được value chung. Hãy phân biệt phép gán attribute lên instance với việc sửa một list mutable được tìm thấy trên class.

Có thể kiểm tra nơi lưu bằng `item.__dict__` cho instance thông thường và `Item.__dict__` cho class, nhưng đừng dựa vào việc mọi object đều có `__dict__`: class dùng `__slots__` có quy tắc lưu khác. Ý chính không phải thuộc cấu trúc nội bộ, mà là phân biệt nơi phép gán đi tới. Nếu hai instance cùng đọc `category` ban đầu, rồi một instance gán value khác, instance còn lại vẫn đọc class attribute. Nếu sau đó class đổi value chung, instance đã che vẫn giữ value riêng của nó. Đây là kết quả trực tiếp của thứ tự lookup.

## Mutable class attribute cần chủ ý

Một list đặt trên class được chia sẻ giữa các instance khi không có attribute che nó. Nếu viết `items = []` trong class rồi gọi `first.items.append("A")`, thao tác `append` sửa list chung; `second.items` sẽ thấy `"A"`. Khác với `first.items = ["A"]`: phép gán này tạo instance attribute, không sửa list chung. Cùng cú pháp dấu chấm nhưng operation trên object và phép gán name có hậu quả khác nhau, giống bài scope. Collection thuộc từng instance nên được tạo trong `__init__` bằng `self.items = []`.

Class attribute phù hợp cho một constant hoặc thông tin thực sự được chia sẻ, như nhãn mặc định. Đối với bộ đếm tổng số instance, class attribute cũng có thể phù hợp, nhưng lúc cập nhật phải xác định class nào sở hữu bộ đếm, đặc biệt khi có inheritance. Với một thuộc tính như title của từng `Book`, đặt trên instance rõ hơn vì mỗi object có value riêng. Để tự kiểm tra ví dụ trong bài, sau `first.category = "Special"`, `Item.category` vẫn là value chung cũ; lý do là phép gán đi vào `first` chứ không vào class.
## Biến thể: đổi default ở class

Nếu sửa class attribute, những instance chưa có attribute riêng cùng tên sẽ đọc value mới. Instance đã che attribute thì vẫn giữ value riêng:

```python
class Badge:
    prefix = "MEM"

first = Badge()
second = Badge()
first.prefix = "VIP"
Badge.prefix = "NEW"
print(first.prefix, second.prefix, Badge.prefix)
```

```text
VIP NEW NEW
```

Đọc `first.prefix` dừng ở instance vì nó có `VIP`. Đọc `second.prefix` không thấy ở instance nên đi tới class và nhận `NEW`. Phép gán `Badge.prefix = ...` thay value trên class; nó không xóa attribute riêng của `first`. Hãy vẽ hai ô lưu khác nhau để tránh tưởng một phép gán làm mọi instance đồng loạt đổi.

## Biến thể: kiểm tra nơi lưu

Với instance thông thường, `vars(object)` cho dict chứa các instance attributes đã gán. Một value đọc được qua instance vẫn có thể vắng mặt trong dict này:

```python
class Badge:
    prefix = "MEM"

item = Badge()
item.name = "Ada"
print(vars(item))
print(item.prefix)
```

```text
{'name': 'Ada'}
MEM
```

`prefix` được tìm thấy trên class, nên `vars(item)` chỉ có `name`. Đây là công cụ quan sát khi học, không phải lời hứa mọi Python object đều dùng dict để giữ attributes. Với class có `__slots__`, cách lưu có thể khác.

## Ba lỗi thường gặp

**Đặt collection riêng trên class.** `append` sửa chính list đang được chia sẻ. Kết quả sau thường làm người mới học bất ngờ:

```python
class Cart:
    items = []

first = Cart()
second = Cart()
first.items.append("book")
print(second.items)
```

```text
['book']
```

Nếu mỗi cart phải có items riêng, sửa thành `def __init__(self): self.items = []`. Khi ấy mỗi lời gọi `Cart()` tạo list mới. Đừng nhầm `first.items.append(...)` với `first.items = [...]`: lời gọi method sửa list đang có, còn phép gán tạo attribute trên `first`.

**Tăng bộ đếm qua `self`.** `self.issued += 1` đọc class attribute rồi gán lại trên instance. Nó không tăng bộ đếm chung:

```python
class Badge:
    issued = 0

    def __init__(self):
        self.issued += 1

first = Badge()
second = Badge()
print(Badge.issued, first.issued, second.issued)
```

```text
0 1 1
```

Sửa thành `Badge.issued += 1` khi bạn muốn tổng số instance. Output `0 1 1` không có traceback, nhưng không đáp ứng mục tiêu bộ đếm chung; hãy luôn kiểm tra cả class và hai instance.

**Đọc attribute chưa được định nghĩa ở đâu.** Python tìm trên instance rồi trên class; nếu cả hai đều thiếu, việc đọc báo lỗi:

```python
class Badge:
    prefix = "MEM"

item = Badge()
print(item.name)
```

```text
AttributeError: 'Badge' object has no attribute 'name'
```

Sửa bằng cách đặt `self.name` trong `__init__` trước khi dùng. Class attribute `prefix` không khiến các attribute khác tự xuất hiện.

## Trường hợp biên và quyết định thiết kế

Một class attribute là string hay integer thường được dùng như default chung vì các value ấy immutable. Khi cần đổi default cho các instance tạo sau, gán trên class; các instance hiện có chưa che name đó cũng sẽ nhìn thấy value mới. Nếu điều bạn muốn là “đóng băng default lúc tạo”, hãy sao chép value vào `self.prefix` trong `__init__` thay vì chỉ đọc từ class. Với `None`, bạn vẫn phải quyết định `None` là một default hợp lệ hay tín hiệu thiếu dữ liệu. Nếu class attribute là list, dict hoặc set, việc sửa tại chỗ tác động tới mọi instance còn đọc cùng object; chỉ đặt collection ở class khi chia sẻ ấy thật sự là chủ ý.

## Một giỏ hàng cho mỗi khách hay một list cho cả class?

```python
class Cart:
    currency = "USD"

    def __init__(self):
        self.items = []

first = Cart()
second = Cart()
first.items.append("pen")
print(second.items)
print(first.currency, second.currency)
```

Output là `[]` và `USD USD`. currency là thông tin dùng chung qua class; items được tạo mới trong mỗi lần __init__. Nếu đặt items = [] ở thân class, hai cart chưa có attribute riêng có thể đọc cùng một list và nhìn thấy món của nhau.

### Đọc qua instance và gán trên instance không đối xứng

Đọc first.currency có thể tìm thấy attribute của class. Gán first.currency = "EUR" thường tạo attribute ở instance first, che giá trị class khi đọc qua first; nó không đổi currency của second. Nhưng first.items.append(...) là sửa object list đã tìm thấy, không phải gán lại một attribute.

Hãy phân biệt hai hành động “gán attribute” và “sửa object được attribute tham chiếu”. Nhiều lỗi state dùng chung xuất hiện vì hai hành động có source gần giống nhau nhưng tác động ở vị trí khác nhau. Vẽ nơi lưu attribute ở class và từng instance sẽ làm sự khác biệt rõ hơn.

## Tóm tắt

- Gán `self.x` tạo hoặc sửa instance attribute; gán `Class.x` sửa class attribute.
- Khi đọc `item.x`, Python tìm trên instance trước, rồi mới trên class.
- Instance attribute cùng tên che class attribute mà không xóa value trên class.
- Mutable class attribute bị chia sẻ khi các instance sửa cùng object ấy.
- Chọn class attribute cho default hoặc state thực sự chung; chọn instance attribute cho state riêng.

Bài tiếp theo so sánh instance method, class method và static method; vị trí của dữ liệu sẽ giúp bạn chọn đúng loại method.
