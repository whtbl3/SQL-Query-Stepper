---
schema_version: 1
title: "Inheritance, override và super"
description: "Tái sử dụng method rồi thay behavior trong subclass."
id: python-intermediate-inheritance
order: 16
status: published
estimated_minutes: 32
time_breakdown:
  reading: 16
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-composition"]
runtime_target: CPython 3.12
---

# Inheritance, override và super

**Inheritance** cho một class con nhận behavior từ class cha. Khi class con cần behavior khác ở một method, nó có thể **override** method ấy. Python tìm method trên class của instance trước, rồi đi tiếp trong cây inheritance nếu không thấy.

## Điều bạn cần làm được

Bạn cần đánh giá class con có giữ lời hứa của class cha không và dùng super để mở rộng hành vi thay vì chép lại implementation.

## Giữ phần chung, thay phần khác

Python còn có `isinstance(value, Message)` để hỏi một object có thuộc `Message` hoặc subclass của nó không. Nó có ích ở ranh giới cần từ chối type không hợp lệ, nhưng không nên thay mọi lời gọi polymorphic bằng một chuỗi kiểm tra type. Nếu cả hai class đều giữ `display()` đúng hợp đồng, chỉ gọi method là đủ; mỗi object tự chọn implementation qua lookup.

```python
class Message:
    def __init__(self, text):
        self.text = text

    def display(self):
        return self.text

class LoudMessage(Message):
    def display(self):
        return super().display().upper()

messages = [Message("hello"), LoudMessage("hello")]
for message in messages:
    print(message.display())
```

```text
hello
HELLO
```

`LoudMessage` thừa hưởng `__init__` nên vẫn nhận `text`. Nó override `display()`. `super().display()` gọi phần behavior của class cha rồi class con biến kết quả thành chữ hoa. Cùng lời gọi `message.display()` cho behavior phù hợp với type của từng instance; đó là **polymorphism**.

## Class con phải giữ lời hứa

Inheritance không chỉ là cách tái sử dụng vài dòng code. Nếu caller được hứa rằng mọi `Message` đều có `display()` trả string, một `LoudMessage.display()` bất ngờ raise lỗi hoặc trả list sẽ phá vỡ lời hứa ấy. **Liskov Substitution** yêu cầu ta kiểm tra class con có thể dùng ở nơi class cha được mong đợi mà vẫn giữ những behavior quan trọng.

Một custom exception cũng là class con: nó kế thừa `Exception` hoặc một exception thích hợp hơn, rồi có thể được raise và bắt theo quan hệ type. Ta sẽ học sâu hơn về method lookup và các quan hệ inheritance phức tạp ở Advanced. Hiện tại, hãy thử hai instance cùng qua một lời gọi và dự đoán method nào Python sẽ tìm thấy.

## Method lookup đi theo type của instance

Trong vòng `for` của ví dụ, variable `message` lần lượt tham chiếu một `Message` và một `LoudMessage`. Cú pháp `message.display()` giữ nguyên, nhưng Python nhìn type thực của object để tìm method. Với `Message`, nó dùng `Message.display`; với `LoudMessage`, method override trên class con được chọn trước. `super().display()` trong method con tiếp tục tìm behavior ở class cha theo method resolution order, rồi kết quả mới được `upper()`. Điều này khác với việc gọi cứng `Message.display(self)`: `super()` tôn trọng thứ tự lookup của Python, nhất là khi cấu trúc inheritance phức tạp hơn.

Class con thừa hưởng `__init__` vì không tự định nghĩa constructor. Nếu class con thêm state riêng và viết `__init__` mới, nó phải chuẩn bị cả state mà method kế thừa cần, thường bằng `super().__init__(...)`. Nếu quên, `display()` có thể đọc `self.text` chưa tồn tại và raise `AttributeError`. Inheritance là dùng chung một lời hứa về state và behavior, không chỉ là được dùng lại vài dòng code. Một class con hợp lệ phải giữ những điều caller có lý do kỳ vọng từ class cha.

## Kiểm tra quan hệ “là một”

`LoudMessage` là một dạng `Message`: nó vẫn có text và `display()` trả string, chỉ khác cách trình bày. Một formatter thuộc `Report` lại không phải một dạng `Report`; quan hệ đó hợp với composition. Khi chọn inheritance, hãy thử thay instance class cha bằng instance class con trong một đoạn code đang dùng interface chung. Nếu đoạn code phải thêm nhiều kiểm tra `isinstance` hoặc class con làm method cũ không còn ý nghĩa, quan hệ “là một” có thể đang bị ép.

Liskov Substitution không yêu cầu mọi output của class con giống hệt class cha; override chính là chỗ behavior được phép khác. Nó yêu cầu những điều caller dựa vào vẫn đúng. Nếu caller dựa vào `display()` trả string, class con trả list sẽ phá hợp đồng; nếu nó trả string chữ hoa, hợp đồng ấy vẫn giữ. Với list hai message trong ví dụ, dòng đầu là `hello` vì class cha trả text nguyên, dòng sau là `HELLO` vì class con gọi phần cha rồi biến đổi. Dự đoán này dựa vào type của từng object, không dựa vào tên variable trong vòng lặp.
## Biến thể: class con chỉ thêm state

Class con có thể giữ method của class cha nhưng cần thêm attribute riêng. Hãy gọi `super().__init__(...)` để chuẩn bị state mà method kế thừa vẫn dùng:

```python
class Message:
    def __init__(self, text):
        self.text = text

    def display(self):
        return self.text

class TaggedMessage(Message):
    def __init__(self, text, tag):
        super().__init__(text)
        self.tag = tag

    def display(self):
        return f"[{self.tag}] {super().display()}"

print(TaggedMessage("hello", "INFO").display())
```

```text
[INFO] hello
```

`super().__init__(text)` đặt `self.text` trước khi class con đặt `self.tag`. `super().display()` lấy phần text theo quy tắc cha, còn class con thêm tag. `super()` không tạo instance cha riêng; nó tiếp tục tìm method cho **cùng instance**.

## Biến thể: dùng một interface cho nhiều type

Một function nhận `Message` vẫn có thể làm việc với subclass mà không cần nhánh theo type:

```python
class Message:
    def display(self):
        return "normal"

class LoudMessage(Message):
    def display(self):
        return "LOUD"

def show(message):
    print(message.display())

show(Message())
show(LoudMessage())
```

```text
normal
LOUD
```

`show` không hỏi `isinstance` vì cả hai object giữ lời hứa `display()` trả string. Đây là polymorphism ở nơi caller: cùng lời gọi, implementation được chọn từ type thực của object.

## Ba lỗi thường gặp

**Quên khởi tạo phần cha.** Method kế thừa cần `text`, nhưng constructor mới không đặt nó:

```python
class Message:
    def __init__(self, text):
        self.text = text

    def display(self):
        return self.text

class TaggedMessage(Message):
    def __init__(self, text, tag):
        self.tag = tag

print(TaggedMessage("hello", "INFO").display())
```

```text
AttributeError: 'TaggedMessage' object has no attribute 'text'
```

Sửa bằng `super().__init__(text)` trong constructor con. Mỗi invariant mà method cha dựa vào phải còn đúng trên instance con.

**Override rồi gọi lại chính method qua `self`.** `self.display()` bên trong `display()` của class con gọi lại override ấy, không gọi phần cha:

```python
class Message:
    def display(self):
        return "hello"

class LoudMessage(Message):
    def display(self):
        return self.display().upper()

print(LoudMessage().display())
```

```text
RecursionError: maximum recursion depth exceeded
```

Sửa thành `super().display().upper()`. `super()` chuyển lookup tới implementation tiếp theo trong thứ tự inheritance.

**Phá return contract.** Một override trả list thay vì string vẫn chạy nhưng làm caller ghép string bị lỗi:

```python
class Message:
    def display(self):
        return "hello"

class ListMessage(Message):
    def display(self):
        return ["hello"]

print("Message: " + ListMessage().display())
```

```text
TypeError: can only concatenate str (not "list") to str
```

Sửa override để trả string. Class con có thể thay nội dung nhưng cần giữ những điều caller của class cha có lý do kỳ vọng.

## Trường hợp biên và giới hạn

Một class con không override method sẽ dùng implementation cha. Override chỉ thay đúng method cùng tên; các method khác vẫn được kế thừa. Nếu `super()` được gọi trong class không có implementation kế tiếp phù hợp, bạn sẽ gặp `AttributeError`. Với nhiều lớp cha, method resolution order phức tạp hơn chuỗi cha–con đơn giản; phần Advanced sẽ đi sâu. Inheritance không tự thích hợp chỉ vì hai class có vài dòng code giống nhau. Nếu một object chỉ **có** một formatter hoặc collaborator, composition thường diễn tả quan hệ chính xác hơn.

## Cùng giao diện, cùng cách caller được phép sử dụng

```python
class Discount:
    def apply(self, total):
        return total

class FixedDiscount(Discount):
    def apply(self, total):
        return max(0, super().apply(total) - 10)

def checkout(policy, total):
    return policy.apply(total)

print(checkout(FixedDiscount(), 8))
```

Output là `0`. Caller chỉ cần apply(total) trả số tiền còn lại. Class con giữ cách gọi ấy và xử lý tổng nhỏ hơn mức giảm mà không tạo số tiền âm theo contract của ví dụ.

### Kế thừa không chỉ để tái sử dụng vài dòng code

Nếu class con yêu cầu thêm một argument bắt buộc trong apply hoặc trả text thay số, nó có thể không thay được class cha trong checkout. Quan hệ “là một” cần được đánh giá từ góc nhìn của caller, không chỉ từ tên class.

super không có nghĩa “gọi đúng class cha viết ngay phía trên” trong mọi hệ kế thừa. Nó đi theo thứ tự phân giải method của type. Với ví dụ đơn kế thừa, thứ tự dễ nhìn; khi nhiều class cùng tham gia, cần hiểu MRO trước khi mở rộng.

Nếu mục tiêu chỉ là đổi chính sách giảm giá, truyền một policy bằng composition có thể rõ hơn một cây class lớn. Hãy chọn cấu trúc làm thay đổi nghiệp vụ dễ diễn đạt và kiểm tra nhất.

## Tóm tắt

- Inheritance diễn tả class con là một dạng class cha và nhận behavior của nó.
- Override thay method ở class con; lookup chọn method theo type của instance.
- `super()` tiếp tục tìm implementation cha trên cùng instance.
- Constructor con phải giữ state mà method kế thừa cần.
- Một subclass nên giữ return contract mà caller của class cha dựa vào.

Bài sau xem `repr`, `str`, equality và hash: những quy tắc khiến object tự định nghĩa hiển thị và so sánh value.
