---
schema_version: 1
title: "Class và instance đầu tiên"
description: "Phân biệt class với các instance được tạo từ class."
id: python-intermediate-classes
order: 10
status: published
estimated_minutes: 31
time_breakdown:
  reading: 15
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-json-data"]
runtime_target: CPython 3.12
---

# Class và instance đầu tiên

Ở những bài trước, bạn lưu một cuốn sách bằng dict: `{"title": "The Last Map"}`. Nếu có nhiều cuốn, mỗi dict có thể vô tình dùng key khác nhau: cuốn này là `title`, cuốn kia là `name`. Code đọc dữ liệu phải kiểm tra liên tục. Ta muốn nói rõ “đây là một Book” và tạo nhiều cuốn theo cùng một cách. **Class** cho Python một type do bạn định nghĩa; **instance** là một object cụ thể được tạo từ class ấy.

Bài này tập trung vào ranh giới giữa class, instance và name tham chiếu instance. Ta chưa cần method hay inheritance. Nếu nắm được ranh giới ấy, bạn sẽ hiểu vì sao hai object cùng type vẫn có state khác nhau và vì sao `second = first` không tạo cuốn sách thứ hai.

## Điều bạn cần làm được

Bạn cần quyết định state nào thuộc một instance và phân biệt tạo instance mới với thêm một name tham chiếu instance đang có.

## Hình dung class và instance

Python đã có các type như `str`, `list`, `dict`. `class Book:` tạo một type mới có name `Book`. Gọi `Book()` tạo một object thuộc type đó. **Attribute** là value bạn đọc hoặc gán qua dấu chấm, ví dụ `first.title`. **Identity** trả lời hai name có trỏ tới đúng cùng một object hay không; toán tử `is` dùng để hỏi điều đó.

```text
Book (class object)
  ├─ Book() → instance A ← first
  └─ Book() → instance B ← second
```

Class giống một quy tắc tạo object; instance là object đã được tạo. Nhưng phép so sánh cũng có giới hạn: class bản thân là một object trong Python, có thể gán cho name khác và truyền vào function. Hai lần gọi cùng class tạo hai instance độc lập. Hai name chỉ cùng trỏ tới một instance nếu bạn chủ động gán một name từ name kia.

## Cú pháp tạo object

Dạng ngắn nhất là `class Book:` rồi một phần thân thụt vào. `pass` làm phần thân hợp lệ khi chưa định nghĩa gì. Viết `first = Book()` để tạo instance mới và gán name `first`. Dấu ngoặc sau `Book` rất quan trọng: `Book` là class object; `Book()` là instance mới. Python sẽ chạy phần thân class một lần khi thực thi định nghĩa, còn lời gọi class có thể diễn ra nhiều lần về sau.

Gán `first.title = "The Last Map"` đặt attribute trên instance `first`. Đọc `first.title` tìm value ấy. Trong class trống, Python chưa tự tạo `title`; nếu bạn quên gán, đọc nó sẽ raise `AttributeError`. Bài sau đưa `__init__` vào để đặt state bắt buộc ngay lúc tạo instance.

## Chạy hai instance và theo dõi name

```python
class Book:
    pass

first = Book()
second = Book()
first.title = "The Last Map"
second.title = "Winter Letters"
print(first.title)
print(second.title)
print(first is second)
```

```text
The Last Map
Winter Letters
False
```

Dòng `class Book` tạo class object và gắn name `Book` vào nó. Hai dòng `Book()` tạo hai instance khác nhau. Phép gán `first.title` đặt string trên instance đầu; `second.title` đặt string khác trên instance sau. Hai lệnh `print` đọc từ đúng instance của mình. Dòng cuối in `False` vì `is` kiểm tra identity, không kiểm tra hai object có cùng class hay có cùng attribute name.

| Sau dòng | `first.title` | `second.title` | `first is second` |
| --- | --- | --- | --- |
| Hai lần `Book()` | chưa có | chưa có | `False` |
| Gán title cho first | `"The Last Map"` | chưa có | `False` |
| Gán title cho second | `"The Last Map"` | `"Winter Letters"` | `False` |

Bảng giúp tách hai câu hỏi: “attribute nằm trên object nào?” và “name nào tham chiếu object ấy?”. Cùng type không có nghĩa chung state.

## Biến thể: một instance có hai name

Nếu gán `second = first`, Python chỉ gán thêm một name cho object đang có. Không có lần gọi `Book()` thứ hai:

```python
class Book:
    pass

first = Book()
first.title = "The Last Map"
second = first
second.title = "New Title"
print(first.title)
print(first is second)
```

```text
New Title
True
```

Thay đổi qua `second` được nhìn thấy qua `first` vì cả hai mũi tên đi tới một instance. Đây là cùng quy tắc tham chiếu bạn đã gặp với list. Đừng dùng `is` để hỏi hai cuốn sách có cùng nội dung; nó chỉ hỏi có phải cùng object.

## Biến thể: class cũng là value

Không có cú pháp đặc biệt khi truyền class vào function. Name `factory` dưới đây giữ cùng class object với `Book`; gọi nó vẫn tạo `Book` instance:

```python
class Book:
    pass

factory = Book
item = factory()
print(factory is Book)
print(type(item) is Book)
```

```text
True
True
```

`type(item)` trả class của instance. Việc gán `factory = Book` không biến class thành instance; chỉ lời gọi `factory()` mới tạo object. Sau này, khả năng truyền class như value giúp viết function nhận “cách tạo object” mà không phải biết trước class cụ thể.

## Ba lỗi hay gặp

**Quên tạo instance.** Name `Book` là class object, nên gán `Book.title` đặt attribute trên class, không phải trên một cuốn sách riêng:

```python
class Book:
    pass

Book.title = "Shared Title"
print(Book.title)
```

```text
Shared Title
```

Code chạy, nhưng `title` giờ là class attribute dùng chung. Nếu bạn định lưu title cho từng cuốn, hãy tạo `book = Book()` rồi gán `book.title`. Bài về class attribute sẽ giải thích thêm lúc nào state dùng chung là đúng ý.

**Đọc attribute chưa tồn tại.** Class trống không tự cấp title:

```python
class Book:
    pass

book = Book()
print(book.title)
```

```text
AttributeError: 'Book' object has no attribute 'title'
```

Sửa bằng cách gán `book.title = "The Last Map"` trước khi đọc. Về lâu dài, đặt attribute thiết yếu trong `__init__` đáng tin cậy hơn việc mong caller nhớ gán sau.

**Nhầm name với bản sao.** Phép gán `second = first` không sao chép instance. Nếu sửa `second.title`, `first.title` cũng đổi như biến thể đầu. Khi cần một object độc lập, hãy gọi `Book()` lần nữa rồi cấp state cho nó. Một class có constructor phù hợp sẽ làm việc này rõ ràng hơn.

## Giới hạn của class rỗng

`Book()` hiện tạo instance không có title. **Invariant** là điều bạn muốn luôn đúng với một instance hợp lệ, chẳng hạn “mọi Book đều có title”. Class rỗng chưa bảo vệ invariant ấy. Nó cũng chưa định nghĩa cách so sánh value: hai instance riêng có cùng title không tự động được coi là bằng nhau. `is` vẫn `False`; với class trống, `==` cũng không so nội dung. Phần equality ở bài sau sẽ cho bạn chọn quy tắc này.

Không phải dữ liệu nào cũng cần class. Nếu chỉ có vài value tạm và không có behavior đi kèm, dict có thể đủ. Class có ích khi nhiều object độc lập phải đi theo cùng cấu trúc và các operation sẽ gắn với state đó. `None` không phải instance của `Book`; đọc `None.title` báo lỗi. Vì vậy khi một function có thể trả `None`, caller phải kiểm tra trước khi truy cập attribute.

## Có cần class cho dữ liệu này không?

Hai cuốn sách đều có title, nhưng mỗi cuốn cần giữ title riêng. Class tạo một type chung; mỗi lần gọi Book() tạo một instance để giữ state của một cuốn.

```python
class Book:
    pass

first = Book()
first.title = "The Last Map"
second = Book()
second.title = "Quiet River"
alias = first
alias.title = "New Map"
print(first.title)
print(second.title)
```

Output là `New Map` rồi `Quiet River`. alias không phải cuốn sách thứ ba. Nó chỉ tạo đường tham chiếu thứ hai tới first; second vẫn độc lập.

### Class không tự bảo vệ mọi thuộc tính

Trong class trống này, bạn có thể quên gán title hoặc viết nhầm tittle mà Python vẫn cho tạo attribute mới. Vì vậy, riêng việc dùng class chưa tạo một contract dữ liệu đầy đủ. Các bài __init__, methods và property sẽ lần lượt đưa quy tắc vào đúng nơi.

Nếu chỉ truyền một ít dữ liệu không có hành vi hay vòng đời riêng, dict có thể đã đủ. Class có ích khi một type và các operation liên quan giúp diễn đạt domain rõ hơn. Đừng chuyển mọi dict thành class chỉ để source trông có vẻ hướng đối tượng.

## Tóm tắt

- `class Book:` định nghĩa một type mới; `Book()` tạo một instance của type ấy.
- Mỗi lời gọi class tạo object riêng, có identity và instance attributes riêng.
- `second = first` chỉ thêm name cho cùng object; nó không tạo bản sao.
- `Book` là class object, còn `Book()` là instance: dấu ngoặc thay đổi ý nghĩa.
- Class trống chưa bảo đảm attribute thiết yếu tồn tại; hãy thiết kế state ban đầu.

Bài tiếp theo dùng `__init__` và method để mỗi `Book` có state hợp lệ ngay khi được tạo, thay vì gán từng attribute thủ công.
