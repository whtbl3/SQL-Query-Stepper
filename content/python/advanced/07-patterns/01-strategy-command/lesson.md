---
schema_version: 1
title: "Strategy và Command"
description: "Phân biệt việc thay thuật toán với việc đóng gói một yêu cầu."
id: python-advanced-strategy-command
order: 17
status: published
estimated_minutes: 35
time_breakdown:
  reading: 15
  practice: 15
  quiz: 5
prerequisites: ["python-advanced-callable-objects"]
runtime_target: CPython 3.12
---

# Strategy và Command

## Điều bạn cần làm được

Bạn cần phân biệt thay thuật toán của một operation với biểu diễn một yêu cầu để thực hiện sau và không giả định Command tự cung cấp undo.

## Hai cách đưa hành vi vào object

Một class không cần giữ mọi cách xử lý trong một chuỗi `if`. Nó có thể nhận một object khác để quyết định một phần hành vi. Cách tổ chức ấy gọi là **Strategy**: các strategy có cùng interface, nhưng mỗi object thực hiện một thuật toán khác nhau.

**Command** giải quyết câu hỏi khác. Nó đóng gói một yêu cầu thành object có thể gọi sau, xếp vào hàng đợi hoặc lưu lại. Một command thường giữ cả dữ liệu cần cho lần thực hiện ấy.

## Strategy: thay cách làm

```python
class Upper:
    def apply(self, text: str) -> str:
        return text.upper()

class Lower:
    def apply(self, text: str) -> str:
        return text.lower()

def transform(strategy, text: str) -> str:
    return strategy.apply(text)

print(transform(Upper(), "Hello"))
print(transform(Lower(), "Hello"))
```

```text
HELLO
hello
```

`transform` chỉ cần biết interface `apply`. Thay object strategy là thay thuật toán; bản thân `transform` không đổi.

## Command: giữ một yêu cầu để thực hiện

```python
class Upper:
    def apply(self, text: str) -> str:
        return text.upper()

class TransformCommand:
    def __init__(self, strategy, text: str):
        self.strategy = strategy
        self.text = text

    def execute(self) -> str:
        return self.strategy.apply(self.text)

command = TransformCommand(Upper(), "Hello")
print(command.execute())
```

```text
HELLO
```

Command giữ cả strategy và text. Lời gọi `execute()` có thể xảy ra sau thời điểm tạo command. Đó là khác biệt chính: Strategy là cách xử lý được thay thế; Command là một yêu cầu có thể chuyển giao hoặc trì hoãn. Hai pattern có thể xuất hiện cùng nhau như trong ví dụ, nhưng không bắt buộc.

## Nhìn vào thời điểm ra quyết định

Trong Strategy, nơi gọi chọn một thuật toán rồi truyền vào nơi xử lý. `transform(Upper(), "Hello")` và `transform(Lower(), "Hello")` có cùng cấu trúc lời gọi; khác biệt nằm trong object strategy. `transform` không giữ yêu cầu để chạy sau. Nó gọi `apply` ngay. Nếu cần đổi cách xử lý theo cấu hình, lựa chọn người dùng hoặc môi trường chạy, ta thay strategy mà giữ luồng điều phối.

Command chuyển một lời gọi thành một object có identity và dữ liệu. `TransformCommand` giữ `strategy` cùng `text` khi được tạo, nhưng chỉ thực hiện khi `execute()` được gọi. Khoảng cách giữa hai thời điểm ấy là giá trị của pattern: command có thể nằm trong queue, được ghi log, hoặc chuyển cho một worker. Nếu cần retry, phải quyết định command có thể thực hiện nhiều lần hay không; một yêu cầu gửi email có tác dụng phụ khác một phép đổi chữ hoa thuần túy.

## Khi nào một function là đủ?

Trong Python, một function cũng là object và có thể được truyền đi. Nếu strategy chỉ có một thao tác, function thường gọn hơn một class. Class trở nên hữu ích khi hành vi cần state, nhiều method hoặc một interface được kiểm tra rõ. Đừng thêm class chỉ để code trông giống sơ đồ pattern; hãy xem object đang giải quyết nhu cầu nào.

## Hợp đồng và state của object

Các strategy cần cùng contract `apply(text) -> str`. Nếu một strategy trả `None` hoặc sửa text theo cách caller không mong đợi, `transform` không thể thay thế nó an toàn. Bạn có thể dùng `Protocol` để mô tả contract cho type checker, nhưng tests vẫn phải kiểm tra ý nghĩa của output. Trong ví dụ, hai strategy đều không giữ state; class làm rõ pattern, còn function sẽ ngắn hơn nếu chỉ có hai phép biến đổi đơn giản.

Command có thể giữ kết quả, trạng thái đã chạy hoặc lỗi, nhưng thêm state ấy làm lifecycle phức tạp. Object có được gọi `execute()` hai lần không? Nếu lần đầu raise exception, lần hai được thử lại không? Nếu command được đưa vào queue, ai sở hữu nó và khi nào xóa? Pattern không tự trả lời; API của bạn phải quyết định. Với command chỉ gói `strategy` và `text` như ví dụ, hai lần `execute()` cho cùng kết quả vì operation không có tác dụng phụ.

## Hai pattern có thể phối hợp

Ví dụ Command đang chứa Strategy. Điều đó không làm hai khái niệm đồng nhất. Strategy trả lời “làm theo cách nào?”, Command trả lời “yêu cầu nào sẽ được thực hiện, và khi nào?”. Một command có thể gọi một function trực tiếp mà không có strategy; một strategy có thể được gọi ngay mà không cần command. Phân biệt câu hỏi thiết kế giúp tránh tạo object thừa.

Tự kiểm tra: tạo `command = TransformCommand(Lower(), "Hello")` rồi chưa gọi `execute()` thì chưa có string kết quả nào được tạo. Khi gọi, kết quả là `"hello"`. Strategy đã được chọn lúc tạo command, còn operation xảy ra lúc `execute()`.
## Ba lỗi khi thay hoặc trì hoãn hành vi

**Đưa strategy thiếu interface.** Consumer gọi `apply`, nên một object chỉ có `format` không đáp ứng contract:

```python
class Formatter:
    def format(self, text):
        return text.upper()

def transform(strategy, text):
    return strategy.apply(text)

print(transform(Formatter(), "Hello"))
```

```text
AttributeError: 'Formatter' object has no attribute 'apply'
```

Sửa bằng method `apply(text)` hoặc một adapter đổi interface `format` thành `apply`. Thay object chỉ an toàn khi nó đáp ứng cùng lời hứa về argument và result, không phải chỉ có behavior gần giống.

**Thực hiện command có side effect hai lần.** Command object không tự ghi nhớ đã chạy:

```python
class AddCommand:
    def __init__(self, target, value):
        self.target = target
        self.value = value

    def execute(self):
        self.target.append(self.value)

items = []
command = AddCommand(items, "A")
command.execute()
command.execute()
print(items)
```

```text
['A', 'A']
```

Nếu yêu cầu chỉ được thực hiện một lần, command phải lưu trạng thái đã chạy và từ chối lần sau, hoặc hệ thống gọi nó phải bảo đảm không retry. Với operation có side effect ngoài chương trình, còn cần idempotency key hay quy tắc kiểm tra kết quả; pattern Command tự nó không ngăn việc lặp tác dụng.

**Tưởng command chụp bản sao của object cấu hình.** Nó đang giữ reference tới strategy, nên mutation sau khi tạo có thể đổi kết quả lúc execute:

```python
class Prefix:
    def __init__(self, text):
        self.text = text

    def apply(self, value):
        return self.text + value

class Command:
    def __init__(self, strategy):
        self.strategy = strategy

    def execute(self):
        return self.strategy.apply("Book")

prefix = Prefix("Old: ")
command = Command(prefix)
prefix.text = "New: "
print(command.execute())
```

```text
New: Book
```

Nếu command phải giữ cấu hình tại lúc tạo, lưu value immutable cần thiết hoặc tạo một object cấu hình riêng. Nếu muốn nhận cấu hình mới nhất lúc chạy, giữ reference như trên là chủ ý hợp lý; phải ghi rõ thời điểm ra quyết định.

## Biến thể và ranh giới thiết kế

Strategy có thể chỉ là function khi interface gồm một phép biến đổi không state: `transform(strategy, text)` có thể gọi `strategy(text)` thay `.apply(text)`. Command cũng có thể giữ function và arguments để thực thi sau. Chọn class khi cần state, metadata, khả năng retry hoặc method như `undo`. Một command với dữ liệu mutable cần quyết định snapshot hay reference. Một strategy có state mutable cần quyết định nó có được dùng lại giữa nhiều command không. Những câu hỏi đó quan trọng hơn tên pattern.

## Trường hợp biên

Text rỗng vẫn được `Upper.apply` chuyển thành string rỗng; caller cần biết đó là input hợp lệ hay phải từ chối. Command chưa gọi `execute` chưa gây tác dụng phụ. Một command đã chạy có thể được gọi lại nếu code không chặn. Khi queue lưu command lâu, resource mà strategy giữ phải còn hợp lệ lúc chạy. Tests nên kiểm tra cả lần đầu, lần lặp và cấu hình thay đổi trước lúc execute.

## Cùng dùng object nhưng phục vụ hai loại thay đổi

Một checkout có thể dùng chính sách giảm cố định hoặc giảm theo phần trăm. Đó là lựa chọn thuật toán cho cùng câu hỏi “tính số tiền sau giảm”, phù hợp với Strategy.

Một hàng đợi công việc giữ yêu cầu xuất báo cáo ngày mai cần lưu việc gì sẽ làm, tham số nào và lúc nào thực thi. Đó là hướng Command: biến yêu cầu thành một đơn vị có thể chuyển, xếp lịch hoặc ghi nhận.

### Một command chạy lại có thể tạo tác động hai lần

Command gửi email không tự biết lần gọi trước đã gửi thành công chưa. Nếu retry, có thể gửi hai email. Muốn an toàn cần contract về idempotency, trạng thái xử lý hoặc quy tắc chấp nhận lặp.

Undo cũng không tự có khi bọc một hành động trong class. Trừ tiền, gửi request và xóa file có các khả năng hoàn tác khác nhau. Có khi chỉ có thể thực hiện một hành động bù, không thể đưa thế giới bên ngoài về đúng trạng thái cũ.

Khi chọn pattern, hãy bắt đầu từ thay đổi cần hỗ trợ: đổi công thức, lưu yêu cầu để chạy sau hay kiểm soát retry. Nếu chỉ có một operation đơn giản, function hoặc callable đã đủ. Pattern là cách đặt ranh giới trách nhiệm, không phải yêu cầu phải tăng số class.

## Tóm tắt

- Strategy thay thuật toán qua một interface chung.
- Command đóng gói yêu cầu cùng data để gọi ở thời điểm khác.
- Thay strategy cần giữ contract argument, result và lỗi.
- Command có side effect cần quy tắc gọi lại hoặc retry rõ ràng.
- Object trong command được giữ theo reference nếu bạn không chủ động snapshot.

Bài cuối so sánh Observer và State: thông báo cho nơi khác khác với việc object tự đổi cách phản ứng theo trạng thái.
