---
schema_version: 1
title: "Composition giữa các objects"
description: "Thay behavior bằng cách truyền một object cộng tác."
id: python-intermediate-composition
order: 15
status: published
estimated_minutes: 31
time_breakdown:
  reading: 15
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-properties"]
runtime_target: CPython 3.12
---

# Composition giữa các objects

Một class không cần tự làm mọi công việc. **Composition** nghĩa là một object giữ hoặc dùng một object khác để hoàn thành behavior của mình. Quan hệ này được đọc là “có một”: một `Report` có một formatter, thay vì nói `Report` là một loại formatter.

## Điều bạn cần làm được

Bạn cần tách trách nhiệm bằng cách giao một operation cho object cộng tác và nêu rõ hợp đồng tối thiểu giữa các object.

## Giao một việc cho object phù hợp

```python
class UpperFormatter:
    def format(self, text):
        return text.upper()

class Report:
    def __init__(self, title, formatter):
        self.title = title
        self.formatter = formatter

    def heading(self):
        return self.formatter.format(self.title)

report = Report("Weekly notes", UpperFormatter())
print(report.heading())
```

```text
WEEKLY NOTES
```

`Report.heading()` không tự biết quy tắc viết hoa. Nó gọi method của object được đưa vào qua parameter `formatter`. Nếu có formatter khác cũng cung cấp `format(text)`, ta có thể thay behavior trình bày mà không sửa logic còn lại của `Report`.

**Encapsulation** giữ những quyết định nội bộ sau một interface rõ ràng. Caller chỉ cần biết `heading()` trả về gì; nó không cần phụ thuộc vào từng bước format. Dấu `_` ở đầu một attribute là quy ước cho biết phần đó dành cho nội bộ, không phải hàng rào bảo mật.

Đây cũng là lúc nghĩ về trách nhiệm của class. **Single Responsibility** hỏi liệu một class có đang gánh nhiều lý do thay đổi không; `Report` không cần vừa lưu nội dung vừa biết mọi kiểu format. **Interface Segregation** nhắc ta chỉ yêu cầu object cộng tác cung cấp những method thực sự cần — ở đây chỉ là `format()`, không phải một interface khổng lồ.

Composition không tự động tốt hơn mọi cách khác. Nó hữu ích khi hai phần có trách nhiệm riêng và sự thay thế một phần mang ý nghĩa rõ. Ở bài sau, inheritance sẽ mô tả một quan hệ khác: class con là một biến thể của class cha.

## Report cần một hợp đồng nhỏ với formatter

`Report` không cần biết formatter thuộc class nào; nó chỉ gọi `format(text)` và mong nhận string phù hợp. Trong Python, object có method cần thiết có thể tham gia mà không phải kế thừa một base class chung. Cách suy nghĩ ấy thường được gọi là **duck typing**. Một formatter viết hoa, một formatter thêm dấu gạch dưới hoặc một formatter giữ nguyên text đều có thể được đưa vào `Report` nếu cùng đáp ứng lời hứa `format(text)`. Thay formatter ở lúc tạo instance làm behavior thay đổi mà code của `Report.heading()` vẫn đọc như cũ.

Nếu formatter không có `format`, lỗi sẽ xuất hiện khi `heading()` gọi method ấy. Có thể kiểm tra sớm ở constructor, nhưng cũng cần cân nhắc việc kiểm tra có làm code phức tạp hơn hợp đồng nhỏ này không. Test của `Report` có thể đưa vào một formatter đơn giản trả một string biết trước, rồi kiểm tra `heading()` gọi đúng behavior. Như vậy test tập trung vào trách nhiệm của `Report` mà không cần dựa vào mọi chi tiết của `UpperFormatter`. Composition giúp tách phần thay đổi độc lập, đồng thời cho phép đặt các phần lại với nhau ở một chỗ rõ ràng.

## Encapsulation là lời hứa về cách dùng

Khi caller gọi `report.heading()`, nó phụ thuộc vào kết quả của method, không cần biết `Report` đang giữ formatter ở attribute tên gì. Nếu ngày sau class đổi cách lưu formatter nhưng `heading()` vẫn trả cùng kết quả, caller không phải sửa. Đây là giá trị của encapsulation: có một interface ổn định giữa người dùng object và phần thực hiện bên trong. Dấu gạch dưới trong `_formatter` có thể báo attribute là chi tiết nội bộ, nhưng Python vẫn cho truy cập; quy tắc chủ yếu được giữ bằng cách người viết code tôn trọng interface.

**Single Responsibility** không có nghĩa mỗi class chỉ có một method. Nó hỏi những thay đổi nào khiến class phải sửa: thay quy tắc format thuộc formatter, thay nội dung hoặc cách tạo heading thuộc `Report`. **Interface Segregation** nhắc rằng `Report` chỉ cần method `format`, không cần ép formatter cung cấp cả một bộ method không dùng. Nếu `Report` tự làm mọi kiểu format bằng nhiều nhánh `if`, mỗi kiểu mới sẽ kéo nó vào một lần sửa. Nếu hành vi format thực sự cố định và chỉ dùng một nơi, tách class riêng có thể không cần thiết. Hãy dựa vào trách nhiệm và khả năng thay đổi thật của bài toán.
## Biến thể: thay formatter mà không sửa Report

Định nghĩa thêm một object có cùng method `format(text)`. `Report` không phải thay dòng nào:

```python
class PlainFormatter:
    def format(self, text):
        return text

class BracketFormatter:
    def format(self, text):
        return f"[{text}]"

class Report:
    def __init__(self, title, formatter):
        self.title = title
        self.formatter = formatter

    def heading(self):
        return self.formatter.format(self.title)

print(Report("Weekly notes", PlainFormatter()).heading())
print(Report("Weekly notes", BracketFormatter()).heading())
```

```text
Weekly notes
[Weekly notes]
```

`Report` chỉ dựa vào interface nhỏ: method `format` nhận một string và trả một string. Hai class formatter không cần kế thừa cùng base class. Đây là duck typing: dùng object theo behavior nó cung cấp. Nếu `Report` cần thêm method mà formatter không có, hợp đồng phải được cập nhật rõ ràng.

## Biến thể: thay cộng tác viên ở lúc chạy

Composition không bắt buộc object cộng tác phải cố định. Trong ví dụ này, report đang giữ một formatter rồi được gán formatter khác:

```python
class Formatter:
    def __init__(self, prefix):
        self.prefix = prefix

    def format(self, text):
        return self.prefix + text

class Report:
    def __init__(self, title, formatter):
        self.title = title
        self.formatter = formatter

    def heading(self):
        return self.formatter.format(self.title)

report = Report("Notes", Formatter("A: "))
print(report.heading())
report.formatter = Formatter("B: ")
print(report.heading())
```

```text
A: Notes
B: Notes
```

`heading()` đọc `self.formatter` mỗi lần gọi, nên thay reference sẽ thay behavior cho những lần gọi sau. Nếu không muốn caller tự thay formatter, class có thể giữ `_formatter` và cung cấp method thay với quy tắc kiểm tra; dấu `_` vẫn chỉ là quy ước.

## Ba lỗi hay gặp

**Đưa vào object thiếu method.** Constructor chỉ lưu reference, nên lỗi lộ ra khi `heading()` cần gọi `format`:

```python
class Report:
    def __init__(self, formatter):
        self.formatter = formatter

    def heading(self):
        return self.formatter.format("Notes")

print(Report(None).heading())
```

```text
AttributeError: 'NoneType' object has no attribute 'format'
```

Sửa bằng cách truyền formatter có `format(text)`, hoặc kiểm tra `None` sớm trong constructor nếu đó là input có thể xảy ra. Hợp đồng nhỏ vẫn là hợp đồng: caller phải cung cấp object đáp ứng nó.

**Formatter trả sai type.** `heading()` mong một string; nếu formatter trả số, phép ghép string về sau sẽ hỏng:

```python
class NumberFormatter:
    def format(self, text):
        return 7

class Report:
    def __init__(self, formatter):
        self.formatter = formatter

    def heading(self):
        return "Heading: " + self.formatter.format("Notes")

print(Report(NumberFormatter()).heading())
```

```text
TypeError: can only concatenate str (not "int") to str
```

Sửa formatter để return string hoặc làm rõ contract nếu số thực sự hợp lệ. Kiểm tra **result** của collaborator quan trọng không kém kiểm tra method có tồn tại.

**Tạo formatter mới trong mỗi lời gọi.** Nếu `heading()` tự viết `UpperFormatter().format(...)`, formatter được truyền vào constructor sẽ bị bỏ qua. Code có thể chạy nhưng không thể thay behavior. Sửa bằng `self.formatter.format(self.title)` để dùng đúng object đã được giao. Một test với `BracketFormatter` sẽ phát hiện lỗi này dù `UpperFormatter` vẫn cho output có vẻ hợp lý.

## Trường hợp biên và giới hạn

Title rỗng vẫn cho output tùy formatter; nếu report bắt buộc có title, kiểm tra trong `Report.__init__`. Formatter có thể giữ state riêng, nên hai report dùng **cùng một instance formatter** có thể ảnh hưởng nhau nếu formatter thay state. Muốn độc lập, tạo formatter riêng cho mỗi report hoặc dùng formatter không có state thay đổi. Composition thêm một đường gọi nữa, nên với một quy tắc cố định rất nhỏ, một function thường có thể đủ. Chỉ tách object khi trách nhiệm hoặc khả năng thay thế làm thiết kế rõ hơn.

## Thay cách trình bày mà không sửa phép tính

Hãy nhìn ranh giới giữa tính tổng và trình bày. JsonFormatter trong hình là một implementation minh họa khác, không phải dependency mới mà bạn phải cài.

![Report tính total rồi giao formatter tạo string; hai formatter có thể thay thế nếu giữ cùng hợp đồng.](/images/lessons/python-interfaces.svg)

Đổi cách in không cần đổi công thức tổng; đổi công thức không bắt caller hiểu định dạng từng formatter. Tuy nhiên, một object có method format nhưng trả None thay string sẽ phá lời hứa với Report. Composition chỉ hữu ích khi giao diện giữa các phần có ý nghĩa rõ.

```python
class PlainFormatter:
    def format(self, total):
        return f"Total: {total}"

class Report:
    def __init__(self, formatter):
        self.formatter = formatter

    def render(self, values):
        total = sum(values)
        return self.formatter.format(total)

print(Report(PlainFormatter()).render([10, 20]))
```

Output là `Total: 30`. Report biết tính tổng và yêu cầu formatter có format(total) trả string. Nó không cần biết formatter dùng f-string hay một template phức tạp.

### Đặt ranh giới theo phần có lý do thay đổi riêng

Nếu quy tắc tính tổng đổi, sửa Report hoặc một component tính toán riêng. Nếu định dạng đầu ra đổi, thay formatter. Nhưng không cần tách một class cho mọi dấu cộng: chỉ tạo ranh giới khi nó làm contract dễ hiểu hoặc cho phép thay đổi độc lập có ích.

Composition không tự bảo đảm object được truyền vào đúng giao diện. Formatter thiếu method sẽ lỗi khi gọi; formatter trả list thay string có thể làm caller phía sau thất bại. Hãy mô tả cả tên method, argument, return value và cách báo lỗi. Advanced sẽ dùng Protocol và các kỹ thuật kiểm tra để làm hợp đồng ấy rõ hơn.

## Tóm tắt

- Composition cho một object giữ hoặc dùng object khác để hoàn thành behavior.
- Định nghĩa interface nhỏ theo method và result mà collaborator phải cung cấp.
- Truyền collaborator ở constructor giúp thay behavior mà không sửa class chính.
- Kiểm tra cả thiếu method, sai type của result và state chia sẻ ngoài ý muốn.
- Encapsulation giữ caller phụ thuộc vào method công khai, không vào chi tiết lưu formatter.

Bài tiếp theo xét inheritance, nơi quan hệ là “là một loại” thay vì “có một object cộng tác”.
