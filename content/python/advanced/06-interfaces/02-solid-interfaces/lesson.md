---
schema_version: 1
title: "Thiết kế qua interface"
description: "Áp dụng Open/Closed và Dependency Inversion vào các class cộng tác."
id: python-advanced-solid-interfaces
order: 8
status: published
estimated_minutes: 35
time_breakdown:
  reading: 15
  practice: 15
  quiz: 5
prerequisites: ["python-advanced-abc-protocol"]
runtime_target: CPython 3.12
---

# Thiết kế qua interface

## Điều bạn cần làm được

Bạn cần dùng nguyên tắc thiết kế để xử lý một thay đổi cụ thể, thay vì áp dụng thêm lớp trừu tượng chỉ để khớp tên một nguyên tắc.

## Khi một class biết quá nhiều class khác

Giả sử mỗi lần thêm một kiểu formatter, ta lại sửa một chuỗi `if` trong hàm xử lý chính. Hàm ấy phải biết tên mọi formatter. Nó lớn dần theo số lựa chọn và một thay đổi nhỏ có thể ảnh hưởng nhánh cũ.

**Open/Closed Principle** gợi ý một hướng khác: phần xử lý đã ổn định vẫn dùng được khi ta thêm cách format mới. Ta mở rộng bằng cách thêm object có cùng interface, thay vì thêm nhánh vào hàm cũ.

**Dependency Inversion Principle** đi cùng ý tưởng đó. Phần xử lý cấp cao nhận một object qua interface nó cần; nó không tự tạo và phụ thuộc cứng vào một formatter cụ thể.

## Để object nhận hành vi từ bên ngoài

```python
from typing import Protocol

class Formatter(Protocol):
    def format(self, text: str) -> str:
        ...

class UpperFormatter:
    def format(self, text: str) -> str:
        return text.upper()

class BracketFormatter:
    def format(self, text: str) -> str:
        return f"[{text}]"

def render_all(formatter: Formatter, items: list[str]) -> str:
    return " | ".join(formatter.format(item) for item in items)

print(render_all(BracketFormatter(), ["red", "blue"]))
```

```text
[red] | [blue]
```

`render_all` chỉ gọi `format`. Nó không hỏi formatter thuộc class nào. `UpperFormatter` và `BracketFormatter` khác nhau về hành vi nhưng cùng đáp ứng hợp đồng mà hàm cần. Một class mới cũng có thể tham gia mà không sửa thân `render_all`.

## Đường phụ thuộc nhìn từ nơi gọi

Trong ví dụ, `render_all` nhận formatter qua parameter. Code tạo `BracketFormatter` nằm ở nơi gọi, nên nơi gọi quyết định cách format cho lần chạy ấy. `render_all` chỉ điều phối việc duyệt items và nối kết quả. Nếu ngày mai thêm `TitleFormatter`, ta viết class mới và truyền nó vào; phần điều phối không cần thêm nhánh. Đây là ý chính của Dependency Inversion trong bài: phần cấp cao dựa vào khả năng `format`, còn lựa chọn implementation được đưa từ ngoài vào.

Tuy nhiên “không sửa code cũ” không phải mục tiêu tuyệt đối. Nếu yêu cầu mới làm thay đổi chính hợp đồng của `render_all`, ta phải sửa nó và tests của nó. Open/Closed nói về những biến thể đã được dự kiến tại một ranh giới ổn định, không hứa thiết kế sẽ chịu mọi thay đổi tương lai. Tạo interface cho mọi khả năng tưởng tượng trước khi có nhu cầu thực sẽ làm code khó hiểu hơn.

## Không phải cứ có interface là thiết kế tốt

Interface nên mô tả phần thật sự được sử dụng. Nếu `render_all` chỉ cần `format`, đừng bắt formatter có thêm hàng chục method không liên quan. Đó cũng là tinh thần của **Interface Segregation**: nơi sử dụng chỉ phụ thuộc vào những khả năng nó cần.

Việc truyền formatter từ bên ngoài còn làm ranh giới trách nhiệm rõ hơn. `render_all` điều phối nhiều item; formatter quyết định cách biến một item thành string. Mỗi phần có một lý do riêng để thay đổi. Khi đọc code, hãy xác định object nào tạo formatter, object nào nhận nó, và nơi nào thực sự gọi `format`.

## Ranh giới trách nhiệm

Interface Segregation nhìn từ phía consumer: `render_all` chỉ cần `format`. Một interface lớn bắt cả formatter có `save_to_file` hay `connect` sẽ khiến nơi dùng phụ thuộc những operation không liên quan. Single Responsibility cũng hiện ra ở đây: formatter quyết định một item biến thành string thế nào; `render_all` quyết định xử lý nhiều item và ghép chúng. Khi output separator đổi, ta sửa nơi điều phối. Khi quy tắc viết hoa đổi, ta sửa formatter. Hai lý do thay đổi nằm ở hai nơi.

Liskov Substitution nhắc thêm rằng implementation mới phải giữ lời hứa của interface. Nếu `format` được hiểu là trả string cho mọi input string, một formatter đôi khi trả `None` sẽ làm `" | ".join(...)` lỗi. Method đúng tên và type hint đúng trên giấy chưa đủ; behavior phải phù hợp ở những tình huống caller dựa vào. Trong thực hành, một bộ tests dùng chung cho mọi formatter giúp giữ lời hứa ấy.

## Khi nào bỏ bớt lớp trừu tượng?

Nếu chương trình chỉ có một cách format và không có nhu cầu thay đổi, truyền một function có thể đủ; đôi khi gọi trực tiếp một method còn rõ hơn. Protocol ở đây hữu ích vì có hai implementation và `render_all` chỉ biết một khả năng. Mức trừu tượng hợp lý là mức làm đường phụ thuộc dễ nhìn và việc thêm behavior mới có chỗ rõ ràng để đặt, không phải số lượng interface càng nhiều càng tốt.

Tự kiểm tra: thay `BracketFormatter()` bằng `UpperFormatter()` cho hai item trong ví dụ sẽ in `RED | BLUE`. `render_all` không đổi, vì nó gọi cùng method `format` trên object được truyền vào.
## Biến thể: thêm implementation mà không sửa consumer

Consumer dưới đây chỉ biết `format(text)`. Một formatter mới có thể được truyền vào cùng function:

```python
class TitleFormatter:
    def format(self, text):
        return text.title()

def render_all(formatter, items):
    return " | ".join(formatter.format(item) for item in items)

print(render_all(TitleFormatter(), ["red pen", "blue book"]))
```

```text
Red Pen | Blue Book
```

`render_all` không có nhánh mới cho `TitleFormatter`; chỉ nơi gọi đổi object được đưa vào. Đây là ý nghĩa cụ thể của ranh giới mở rộng trong ví dụ, không phải lời hứa mọi yêu cầu tương lai đều không cần sửa code cũ.

## Ba lỗi làm interface mất tác dụng

**Implementation trả sai type.** Method tồn tại nhưng `join` cần string từ mỗi item:

```python
class BadFormatter:
    def format(self, text):
        return None

def render_all(formatter, items):
    return " | ".join(formatter.format(item) for item in items)

print(render_all(BadFormatter(), ["red"]))
```

```text
TypeError: sequence item 0: expected str instance, NoneType found
```

Sửa formatter để luôn trả string theo contract. Annotation `-> str` giúp người đọc và type checker, nhưng nếu implementation vẫn trả `None` ở runtime, caller vẫn lỗi.

**Truyền thứ không có method.** `render_all` cần object có `format`, không chỉ bất kỳ value nào:

```python
def render_all(formatter, items):
    return " | ".join(formatter.format(item) for item in items)

print(render_all(None, ["red"]))
```

```text
AttributeError: 'NoneType' object has no attribute 'format'
```

Sửa bằng `UpperFormatter()` hoặc một object khác giữ đúng interface. Nếu CLI có thể không nhận được formatter và đưa `None`, hãy báo lỗi ở ranh giới CLI hoặc chọn một formatter mặc định trước khi gọi core function.

**Nhét logic lựa chọn vào consumer.** Chuỗi nhánh chạy nhưng buộc consumer sửa mỗi khi thêm style:

```python
def render(text, style):
    if style == "upper":
        return text.upper()
    if style == "bracket":
        return f"[{text}]"
    return "unknown"

print(render("red", "title"))
```

```text
unknown
```

Nếu `"title"` là style cần hỗ trợ, thêm `TitleFormatter` rồi đưa object vào consumer thay vì mở rộng chuỗi `if` mãi. Với chỉ một hoặc hai style cố định, nhánh có thể đủ; quyết định dựa vào nơi thay đổi thật của chương trình.

## Trường hợp biên và giới hạn

Với `items=[]`, `" | ".join(...)` trả string rỗng và không gọi formatter; một formatter lỗi có thể chưa bị phát hiện. Test thêm ít nhất một item cho mỗi implementation. Một formatter có state mutable có thể cho output khác sau nhiều lần gọi; nếu consumer cần kết quả ổn định, contract phải nói rõ điều đó. Interface nhỏ không tự bảo vệ khỏi side effect, return sai type hoặc exception sai. Khi chỉ có một cách format cố định, một function thường có thể rõ hơn cả Protocol và nhiều class; abstraction nên giải quyết một nhu cầu biến thể thật.

## Một thay đổi báo cáo cho thấy ranh giới trách nhiệm

Giả sử function đang đọc CSV, tính tổng và gửi email. Khi thêm đầu vào JSON, bạn không muốn sửa công thức tính. Khi đổi email sang tải file, bạn không muốn sửa parser. Hai thay đổi ấy chỉ ra các phần có lý do thay đổi độc lập.

Xem hình như một bài kiểm tra thiết kế: nếu chỉ đổi định dạng output, phần nào thực sự có lý do phải đổi?

![Tính toán và trình bày có ranh giới nhỏ, có thể thay một phần mà không sửa phần còn lại.](/images/lessons/python-interfaces.svg)

Một interface nhỏ giữ việc thay formatter không lan vào công thức tính tổng. Nhưng nếu output đổi từ một string sang luồng nhiều phần, contract cũng đổi và cần được thiết kế lại. Không nên giữ nguyên tên interface rồi giấu khác biệt lớn về return value hoặc side effect bên trong implementation.

Có thể tách thành read_records, summarize và deliver, với dữ liệu trung gian được mô tả rõ. Không bắt buộc mỗi phần phải là class. Một function thuần nhận records và trả summary thường đã là một ranh giới kiểm thử tốt.

### Thay thế phải giữ điều caller đang dựa vào

Một reader mới không chỉ cần có method read. Nếu reader cũ trả iterator record hợp lệ còn reader mới trả cả lỗi dưới dạng string lẫn record, caller phải biết thêm một hợp đồng khác. Hoặc chuẩn hóa lỗi ở ranh giới reader, hoặc cập nhật giao diện một cách tường minh.

Dependency injection chỉ có ích khi làm dependency rõ và cho phép một thay đổi có ý nghĩa. Truyền mười service vào một object nhỏ có thể là dấu hiệu trách nhiệm chưa được chia hợp lý, không tự chứng minh thiết kế linh hoạt.

Hãy đánh giá thiết kế bằng hai câu hỏi thực tế: một thay đổi dự kiến cần sửa những phần nào, và mỗi phần có thể kiểm tra độc lập bằng dữ liệu nhỏ không? Số lượng pattern hay interface không phải thước đo chất lượng.

## Tóm tắt

- Consumer nhận behavior qua interface thay vì tự tạo implementation cụ thể.
- Thêm implementation mới có thể mở rộng behavior tại một ranh giới ổn định.
- Interface nên chỉ đòi những method consumer thực sự dùng.
- Implementation phải giữ return type và behavior mà consumer dựa vào.
- Đừng tạo abstraction khi một function đơn giản đã diễn đạt đủ yêu cầu.

Bài sau dùng callable object để giữ behavior và state trong một instance có thể được gọi như function.
