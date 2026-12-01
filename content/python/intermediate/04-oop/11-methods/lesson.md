---
schema_version: 1
title: "Instance attributes, self và methods"
description: "Khởi tạo attributes và gọi method trên đúng instance."
id: python-intermediate-methods
order: 11
status: published
estimated_minutes: 32
time_breakdown:
  reading: 16
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-classes"]
runtime_target: CPython 3.12
---

# Instance attributes, self và methods

Class rỗng cho phép tạo instance, nhưng người gọi phải tự thêm từng attribute. Nếu một attribute thiết yếu bị quên, lỗi chỉ lộ ra sau đó. `__init__` tập trung việc chuẩn bị state ban đầu vào một nơi. Một **instance method** dùng `self` để đọc hoặc thay đổi state của đúng instance nhận lời gọi.

## Điều bạn cần làm được

Bạn cần lần theo self để biết instance nào đổi state và thiết kế method trả value hoặc cập nhật state theo một contract rõ.

## Theo dõi một lời gọi

Method có thể gọi method khác trên cùng instance qua `self`. Chẳng hạn `self.summary()` trong một method khác sẽ dùng đúng title và author của object hiện tại. Cách này tránh sao chép cùng quy tắc ghép string vào nhiều nơi. Tuy nhiên, nếu các method gọi vòng lại nhau mà không có điểm dừng, bạn tạo recursion không chủ ý; hãy đọc đường gọi như khi đọc các function thông thường.

```python
class Book:
    def __init__(self, title, author):
        self.title = title
        self.author = author

    def summary(self):
        return f"{self.title} by {self.author}"

first = Book("The Last Map", "Nora Bell")
second = Book("Winter Letters", "Evan Reed")
print(first.summary())
print(second.summary())
```

```text
The Last Map by Nora Bell
Winter Letters by Evan Reed
```

`Book("The Last Map", "Nora Bell")` tạo instance và Python gọi `__init__` để thiết lập nó. `title` và `author` là parameter của lần gọi; `self.title` và `self.author` là attribute được lưu trên instance. `__init__` chuẩn bị object, không cần `return` object đó.

Khi gọi `first.summary()`, Python đưa `first` vào parameter `self`. Khi gọi qua `second`, `self` là `second`. Vì thế, cùng một phần code của method đọc dữ liệu riêng của từng object. Bạn không truyền `self` bằng tay trong cú pháp gọi thông thường.

## Attribute không phải local name

Nếu trong `__init__` chỉ viết `title = title`, value không được gắn lên instance; sau khi method kết thúc, `first.title` vẫn thiếu. Dấu `self.` là phần quyết định dữ liệu sẽ tồn tại cùng object. Ngược lại, một biến tạm chỉ dùng trong một lần tính có thể ở local scope của method.

Method `summary()` **return** string thay vì tự in nó. Caller có thể in, lưu hoặc kiểm tra kết quả. Khi đọc một class, hãy theo dõi từng method đang dùng attribute nào và có thay đổi state của instance hay chỉ trả một value mới.

## Theo dõi state qua lời gọi method

`__init__` chạy khi instance được tạo và nhận object mới qua `self`. Parameter `title` chỉ tồn tại trong lời gọi đang chạy; `self.title` tồn tại trên instance sau khi lời gọi kết thúc. Python không tự lấy tên parameter để tạo attribute cùng tên. Dòng `self.title = title` làm việc đó: phía phải đọc parameter, phía trái gán attribute. Nếu bỏ dòng ấy, method `summary()` sẽ raise `AttributeError` khi đọc `self.title`. Chính vì thế, đọc một constructor nên nhìn từng phép gán `self...` và hỏi invariant nào nó thiết lập.

Lời gọi `first.summary()` có thể hiểu như `Book.summary(first)` về cách truyền instance vào method. Cách viết có dấu chấm dễ đọc hơn, nhưng phép so sánh ấy giải thích vì sao method định nghĩa parameter đầu là `self` mà caller không truyền thêm argument. `self` là tên theo quy ước, không phải keyword đặc biệt của Python; giữ tên ấy giúp người khác lập tức hiểu vai trò. `second.summary()` dùng cùng function code, chỉ thay object được đưa vào, nên kết quả khác. Behavior được dùng chung, state thuộc từng instance.

## Method nên trả gì?

`summary()` trả string để caller quyết định dùng nó ra sao. Nếu method chỉ `print()`, caller không thể dễ dàng ghép summary vào một báo cáo khác; return value mặc định sẽ là `None`. Sự khác nhau này ảnh hưởng test: `assertEqual(book.summary(), "...")` kiểm tra được value trả ra, còn output của `print()` cần cách thu riêng. Một method có thể thay đổi state rồi trả kết quả, nhưng hãy làm rõ hai tác dụng ấy trong tên và mô tả, vì caller cần biết object có bị sửa sau lời gọi không.

Nếu title không được phép rỗng, `__init__` có thể kiểm tra và raise `ValueError` trước khi lưu state. Đặt quy tắc lúc tạo object giúp mọi method khác tin rằng một `Book` hợp lệ đã có title. Tuy vậy, nếu để `book.title = ""` tự do sau khi tạo, invariant lại có thể bị phá; property ở bài sau sẽ cho cách kiểm soát phép gán ấy. Với ví dụ hiện tại, dự đoán `first.summary()` sau khi đổi `second.title`: kết quả của `first` không đổi, vì `self` trong lời gọi ấy là `first` và hai instance có state riêng.
## Biến thể: method thay đổi state

Không phải method nào cũng chỉ đọc. `rename()` dưới đây thay title của instance nhận lời gọi. So sánh hai object sau khi gọi cho thấy `self` không trỏ tới một nơi chung:

```python
class Book:
    def __init__(self, title):
        self.title = title

    def rename(self, title):
        self.title = title

first = Book("The Last Map")
second = Book("Winter Letters")
first.rename("The New Map")
print(first.title)
print(second.title)
```

```text
The New Map
Winter Letters
```

`first.rename(...)` đưa `first` vào `self`; phép gán chỉ sửa `first.title`. `second` vẫn giữ title cũ. Nếu bạn cần giữ cả tên cũ, method phải return nó trước khi thay hoặc lưu lịch sử ở một attribute khác; Python không tự tạo bản sao trước khi sửa.

## Biến thể: nhìn lời gọi method từ class

Cú pháp dấu chấm che đi một argument. Với method thông thường, `first.summary()` và `Book.summary(first)` dùng cùng `first` làm `self`:

```python
class Book:
    def __init__(self, title):
        self.title = title

    def summary(self):
        return self.title

first = Book("The Last Map")
print(first.summary())
print(Book.summary(first))
```

```text
The Last Map
The Last Map
```

Bạn nên dùng `first.summary()` khi gọi method trong code thông thường. Cách thứ hai chỉ giúp thấy Python truyền instance vào parameter đầu. `self` là tên theo quy ước, không phải keyword tự hoạt động nếu không có object được truyền.

## Ba lỗi cần tự nhận ra

**Quên `self.` khi lưu attribute.** Gán `title = title` chỉ làm việc với local name; instance vẫn thiếu title:

```python
class Book:
    def __init__(self, title):
        title = title

book = Book("The Last Map")
print(book.title)
```

```text
AttributeError: 'Book' object has no attribute 'title'
```

Sửa thành `self.title = title`. Hãy đọc phép gán từ phải sang trái: lấy argument `title`, lưu vào attribute `title` của instance hiện tại.

**Return một value từ `__init__`.** Python đã tạo instance trước khi gọi initializer; initializer chỉ chuẩn bị state:

```python
class Book:
    def __init__(self, title):
        self.title = title
        return title

Book("The Last Map")
```

```text
TypeError: __init__() should return None, not 'str'
```

Bỏ dòng `return title`; nếu cần lấy title, đọc `book.title` hoặc gọi method trả value. Một `return` trống được phép nhưng thường không cần.

**Truyền `self` thêm lần nữa.** Khi gọi qua instance, Python đã truyền instance vào method:

```python
class Book:
    def summary(self):
        return "ready"

book = Book()
print(book.summary(book))
```

```text
TypeError: Book.summary() takes 1 positional argument but 2 were given
```

Sửa lời gọi thành `book.summary()`. Nếu chủ động gọi qua class thì mới viết `Book.summary(book)` như biến thể trước; hai cú pháp truyền argument khác nhau.

## Trường hợp biên và cách giữ state hợp lệ

`Book("")` vẫn tạo object trong ví dụ đầu vì `__init__` chưa kiểm tra title rỗng. Nếu title bắt buộc có chữ, kiểm tra `if not title: raise ValueError(...)` trước khi gán. Với `None`, `f"{self.title}"` có thể biến nó thành string `"None"`, che đi dữ liệu sai; constructor nên xác định kiểu và giá trị chấp nhận. Method chỉ đọc state có thể return value, còn method thay đổi state nên nói rõ thay đổi đó và caller có cần result hay không. Một attribute gán từ bên ngoài sau khi tạo vẫn có thể phá quy tắc; property ở bài sau sẽ xử lý ranh giới ấy.

## Một method hoạt động trên instance được gọi

```python
class Counter:
    def __init__(self, start=0):
        self.value = start

    def add(self, amount):
        self.value += amount
        return self.value

first = Counter()
second = Counter(10)
print(first.add(2))
print(second.value)
```

Output là `2` và `10`. Ở first.add(2), self tham chiếu first. second có state riêng nên không đổi. Local name amount chỉ tồn tại trong lời gọi; self.value là attribute còn được instance giữ sau khi method kết thúc.

### Quyết định trước điều gì xảy ra nếu cập nhật không hợp lệ

Nếu counter không cho âm, hãy kiểm tra kết quả dự kiến trước khi ghi self.value. Sửa state rồi mới raise có thể để object ở trạng thái không hợp lệ dù caller đã nhận exception.

Method add trong ví dụ vừa sửa state vừa trả số mới, và contract cần nói rõ điều đó. Một method khác có thể chỉ cập nhật rồi trả None. Điều quan trọng là caller biết có nên dùng return value hay đọc state, và gọi lần hai có tiếp tục thay đổi hay chỉ đọc dữ liệu. Tên method nên giúp thể hiện khác biệt này.

## Tóm tắt

- `__init__` thiết lập state của instance mới; nó không return instance.
- `self.title = title` lưu parameter vào object, còn `title = title` không làm vậy.
- Gọi `book.method()` tự truyền `book` vào parameter `self`.
- Instance method có thể đọc hoặc sửa state của đúng instance nhận lời gọi.
- Kiểm tra invariant trong constructor nếu object không được phép có state rỗng hoặc sai kiểu.

Bài sau đi sâu vào class attribute: data nào thuộc từng instance, data nào được chia sẻ trên class, và vì sao cùng tên attribute có thể cho kết quả khác nhau.
