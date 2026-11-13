---
schema_version: 1
title: "Phương thức đặc biệt cho repr và =="
description: "Định nghĩa cách hiển thị và so sánh một đối tượng giá trị."
id: python-advanced-special-methods
order: 3
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-properties"]
runtime_target: CPython 3.12
---

# Phương thức đặc biệt cho repr và ==

## Đối tượng tự tạo cần tham gia các thao tác quen thuộc

Khi in một đối tượng mới, bạn có thể thấy biểu diễn mặc định ít hữu ích. Khi so hai mặt hàng cùng mã, bạn muốn biết chúng có biểu thị cùng mặt hàng theo quy tắc nghiệp vụ hay không, dù được tạo ở hai thời điểm khác nhau.

Python cho phép lớp định nghĩa một số **phương thức đặc biệt** để tham gia các giao thức của ngôn ngữ. `__repr__` cung cấp biểu diễn hữu ích cho người đọc mã và gỡ lỗi. `__eq__` tham gia phép so sánh bằng `==`.

```text
repr(item)       → Item.__repr__ → chuỗi mô tả
first == second  → xử lý equality → kết quả bằng nhau
first is second  → kiểm tra cùng đối tượng
```

Trong ví dụ, mã hàng `code` quyết định equality. Hai thể hiện có mã `"A"` được xem là bằng nhau theo quy tắc ấy, nhưng vẫn là hai đối tượng riêng. Đây là lúc khác biệt giữa giá trị và định danh trở thành một lựa chọn thiết kế lớp cụ thể.

Cú pháp `{self.code!r}` trong f-string dùng biểu diễn `repr` của mã, giữ dấu nháy và escape cần thiết. Nhờ đó `Item('A')` mô tả đối tượng rõ hơn một chuỗi chỉ có chữ A mà thiếu ngữ cảnh.

## Theo dõi một lần chạy

```python
class Item:
    def __init__(self, code):
        self.code = code

    def __repr__(self):
        return f"Item({self.code!r})"

    def __eq__(self, other):
        if not isinstance(other, Item):
            return NotImplemented
        return self.code == other.code

first = Item("A")
second = Item("A")
print(repr(first))
print(first == second)
print(first is second)
```

```text
Item('A')
True
False
```

Ba dòng in lần lượt cho chuỗi mô tả, kết quả so theo mã và kết quả so định danh. Hai Item được tạo riêng nên phép is sai, dù phép == đúng theo quy tắc của lớp.

## Tên hiển thị và định danh không quyết định equality

Hai đối tượng tạo riêng có thể có cùng biểu diễn dễ đọc nhưng vẫn cần quy tắc bằng nhau được định nghĩa rõ. Ta dùng lại mô hình mã hàng và so thêm với một chuỗi để thấy trường hợp không thuộc loại hỗ trợ.

```python
class Item:
    def __init__(self, code):
        self.code = code

    def __eq__(self, other):
        if not isinstance(other, Item):
            return NotImplemented
        return self.code == other.code

print(Item("A") == Item("A"))
print(Item("A") == "A")
```

```text
True
False
```

Hai mặt hàng cùng mã được xem là bằng nhau. Mặt hàng và chuỗi mã không được xem là cùng giá trị theo giao diện này. Trả `NotImplemented` cho toán hạng không hỗ trợ để Python xử lý giao thức không đồng nghĩa với việc làm mọi so sánh đều đúng.

## Vì sao trả NotImplemented?

Khi đối tượng bên kia không phải loại mà lớp biết so sánh, `__eq__` trả `NotImplemented`. Đây là giá trị đặc biệt báo rằng phép so sánh này chưa được phương thức hỗ trợ, cho phép Python tiếp tục cơ chế so sánh phù hợp. Nó khác với việc lập tức kết luận `False`, và cũng khác ngoại lệ `NotImplementedError`.

Không dùng `NotImplemented` như một giá trị đúng sai của công việc. Trong phương thức so sánh, nó là một phần giao thức giữa lớp và Python. Với hai `Item` trong ví dụ, phương thức có đủ thông tin nên trả kết quả so `code` trực tiếp.

## Thiết kế equality kéo theo trách nhiệm khác

Nếu hai đối tượng bằng nhau có thể được dùng làm khóa dictionary, quy tắc hash của chúng phải nhất quán. Trong trường hợp định nghĩa `__eq__` mà không cung cấp `__hash__` thích hợp, Python thường làm thể hiện không hashable. Đừng thêm hash một cách máy móc, đặc biệt khi trường quyết định equality có thể thay đổi.

`__repr__` phải trả chuỗi. Nó nên giúp hiểu trạng thái nhưng tránh đưa bí mật như token hoặc mật khẩu vào log. Một biểu diễn giống lời gọi khởi tạo là hữu ích khi khả thi, không phải lời hứa mọi `repr` đều có thể chạy để tái tạo đối tượng.

Ngoài hai phương thức này, Python có các giao thức cho chiều dài, duyệt và quản lý ngữ cảnh. Chúng ta sẽ học mỗi giao thức tại nhu cầu sử dụng tương ứng. Mục đích là làm đối tượng phối hợp tự nhiên với công cụ có sẵn, không phải nhồi mọi phương thức đặc biệt vào mỗi lớp.
