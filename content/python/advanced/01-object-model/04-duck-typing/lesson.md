---
schema_version: 1
title: "Duck typing và thay thế components"
description: "Viết function dựa trên behavior mà object cung cấp."
id: python-advanced-duck-typing
order: 6
status: published
estimated_minutes: 37
time_breakdown:
  reading: 19
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-special-methods"]
runtime_target: CPython 3.12
---

# Duck typing và thay thế components

Bạn có function gửi một dòng trạng thái như `"ready"` tới nơi nhận text. Hôm nay nơi nhận là một buffer trong memory để kiểm tra; ngày mai nó có thể là file text hay một object ghi log. Nếu function phải hỏi “đây có đúng class `StringIO` không?” trước mỗi lần ghi, mỗi component mới lại buộc bạn sửa function cũ. Điều thực sự cần biết là target có ghi được string theo cùng hợp đồng hay không.

## Điều bạn cần làm được

Bạn cần mô tả giao diện bằng hành vi và kiểm tra cả ý nghĩa đầu ra, thay vì chỉ kiểm tra object có một method cùng tên.

## Một function thực sự cần biết điều gì?

Khi một function nhận object, nó thường không dùng mọi chi tiết của class đó. Nó có thể chỉ gọi một method. Nếu function chỉ cần `write(text)`, việc ép argument phải thuộc đúng một class cụ thể sẽ làm phạm vi sử dụng hẹp đi không cần thiết.

**Duck typing** là cách suy nghĩ dựa trên hành vi: object nào cung cấp operation cần thiết với cùng ý nghĩa thì có thể tham gia. Điều quan trọng không chỉ là tên method. Kiểu argument, value trả về, lỗi và tác dụng phụ cũng thuộc hợp đồng hành vi.

Mô hình của `send` nhỏ hơn class của target rất nhiều:

```text
send(target, message)
  └─ builds one str ending in newline
      └─ calls target.write(str)
```

**Behavioral contract** là lời hứa về operation mà function dùng: ở đây `write` nhận `str` và thực sự ghi text. Đây không phải phép đoán mù dựa trên tên method. Một object có `write` nhưng chỉ nhận `bytes`, hoặc bỏ data đi mà không báo, không đáp ứng cùng lời hứa. Càng nêu hợp đồng chính xác, bạn càng thay component an toàn.

## Cú pháp của một lời gọi dựa trên behavior

Trong `def send(target, message)`, `target` là parameter nhận object bất kỳ đáp ứng hợp đồng. Dòng `target.write(message + "\n")` tra `write` trên object tại runtime, ghép newline vào string rồi truyền một argument. `send` không dùng `isinstance` và cũng không cần một class cha chung. Nếu `write` không có, Python raise `AttributeError`; nếu argument không phù hợp, implementation có thể raise `TypeError`. Hai lỗi ấy cho biết hợp đồng đã bị vi phạm ở đâu.

## Cùng một lời gọi với object khác type

```python
from io import StringIO

def send(target, message: str) -> None:
    target.write(message + "\n")

memory = StringIO()
send(memory, "ready")
print(memory.getvalue(), end="")
```

```text
ready
```

`send` gọi `write` trên object được truyền vào. Nó không cần biết `StringIO` giữ text trong memory. Ta có thể tự tạo một object khác có hành vi tương thích:

Theo từng bước, `memory = StringIO()` tạo target nhận text. `send(memory, "ready")` tạo string `"ready\n"`, rồi `memory.write(...)` lưu nó. `memory.getvalue()` trả toàn bộ text đã lưu, còn `print(..., end="")` không thêm newline thứ hai. Bảng theo dõi cho thấy function phụ thuộc vào một operation, không phụ thuộc vào cách StringIO cất dữ liệu:

| Bước | Value quan trọng | Tác động |
| --- | --- | --- |
| `message + "\n"` | `"ready\n"` | Tạo một dòng hoàn chỉnh |
| `target.write(...)` | Target nhận `str` | Lưu dòng |
| `memory.getvalue()` | `"ready\n"` | Cho kiểm tra nội dung |

```python
class Collector:
    def __init__(self):
        self.parts = []

    def write(self, text: str) -> int:
        self.parts.append(text)
        return len(text)

def send(target, message: str) -> None:
    target.write(message + "\n")

target = Collector()
send(target, "ready")
print("".join(target.parts), end="")
```

```text
ready
```

`Collector` không kế thừa `StringIO`. Nó chỉ đáp ứng phần interface mà `send` dùng. Nhưng một object có `write(bytes)` thay vì `write(str)` sẽ không thay thế được trong lời gọi này, dù method có cùng tên.

Thử gửi hai message vào cùng target. Function không phải đổi; state của target quyết định hai dòng được nối ra sao:

```python
from io import StringIO

def send(target, message):
    target.write(message + "\n")

memory = StringIO()
send(memory, "queued")
send(memory, "ready")
print(memory.getvalue(), end="")
```

```text
queued
ready
```

Biến thể khác có `write` trả `None` nhưng vẫn ghi đúng text. `send` bỏ qua return value, nên nó vẫn hoạt động:

```python
class ConsoleWriter:
    def write(self, text):
        print(text, end="")

def send(target, message):
    target.write(message + "\n")

send(ConsoleWriter(), "ready")
```

```text
ready
```

Nếu sau này `send` bắt đầu dùng số ký tự do `write` trả về, `ConsoleWriter` phải thay đổi hoặc không còn tương thích. Hợp đồng là những gì caller *thực sự dùng*, không chỉ những gì một implementation tình cờ cung cấp.

## Hành vi tương thích có nghĩa gì?

Một method cùng tên chỉ là điểm bắt đầu của một interface. `send()` truyền một `str` đã có newline vào `write`; vì vậy target phải chấp nhận string theo cách ấy. Function này bỏ qua value trả về, nên ví dụ không phụ thuộc vào việc `write` trả số ký tự hay `None`. Nếu sau này `send()` cần kiểm tra số ký tự đã ghi, hợp đồng sẽ rộng hơn. Khi thiết kế function, hãy nói chính xác nó dựa vào phần nào của object. Hợp đồng nhỏ giúp nhiều implementation tham gia mà vẫn dễ kiểm tra.

Hãy thử tưởng tượng truyền một file được mở ở binary mode. Nó cũng có `write`, nhưng yêu cầu `bytes`. Lời gọi hiện tại đưa vào `str` nên sẽ lỗi. Duck typing không có nghĩa bỏ qua type; nó có nghĩa đánh giá type theo operation đang dùng thay vì chỉ theo tên class hoặc nhánh inheritance. Sự tương thích còn bao gồm ý nghĩa: một object có `write` nhưng âm thầm vứt text đi có thể chạy không lỗi mà vẫn không đáp ứng nhu cầu ghi dữ liệu.

## Hợp đồng nên nhỏ và rõ

Đừng viết một chuỗi kiểm tra `isinstance` cho mọi class có thể ghi. Cũng đừng bắt mọi lỗi rồi im lặng, vì object không tương thích sẽ trông như đã ghi thành công. Hãy mô tả đúng khả năng function cần và để lỗi bộc lộ khi hợp đồng bị vi phạm. `Protocol` ở phần tiếp theo sẽ cho ta cách viết rõ interface này để type checker hỗ trợ, mà không buộc mọi class phải cùng một cây inheritance.

## Không cần kiểm tra class trước mọi lời gọi

Một chuỗi `if isinstance(target, StringIO)` rồi `elif isinstance(target, Collector)` thường buộc `send()` biết trước từng implementation. Khi thêm một target mới, ta phải sửa function vốn chỉ cần gọi `write`. Cách thiết kế dựa trên behavior chuyển trách nhiệm thực hiện operation cho object được truyền vào. Đây là một dạng polymorphism rất tự nhiên trong Python: cùng một lời gọi, mỗi object xử lý theo cách của mình.

Dù vậy, đừng hiểu câu trên thành yêu cầu không bao giờ validate. Ở ranh giới nhận input không đáng tin, kiểm tra hoặc chuyển đổi có thể cần thiết để đưa ra lỗi tốt. Bên trong code đã có hợp đồng rõ, gọi operation trực tiếp thường dễ đọc hơn một danh sách type. Nếu operation thất bại, exception giúp ta biết implementation nào không đáp ứng hợp đồng. Bắt `AttributeError` hoặc `TypeError` rồi lặng lẽ bỏ qua sẽ biến lỗi thành mất dữ liệu.

## Mở rộng interface bằng Protocol

Một type annotation như `target: StringIO` mô tả implementation cụ thể, làm người đọc tưởng `Collector` không hợp lệ. Một `Protocol` có method `write(self, text: str) -> int` có thể mô tả cấu trúc mà `send()` cần, để static type checker kiểm tra nhiều implementation. `Protocol` không tự làm runtime validation cho mọi lời gọi. Runtime vẫn gọi `write` thật, và exception vẫn có thể xảy ra nếu object nói một đằng làm một nẻo.

Tự thử đổi `Collector.write` thành method chỉ nhận `bytes`. Bạn sẽ sửa `send` hay sửa `Collector`? Câu trả lời phụ thuộc vào hợp đồng bạn muốn giữ cho mọi target. Bài tập này buộc ta nói rõ interface trước khi quyết định sửa code.

Nếu hợp đồng của `send` là gửi text vào một target nhận `str`, ta sửa `Collector` để nó nhận `str`. Chỉ sửa `send` sang bytes khi mọi target của API cũng được định nghĩa là nơi nhận bytes; đổi một bên mà không đổi hợp đồng sẽ làm `StringIO` không còn phù hợp.

## Ba lỗi dễ gặp

**Lỗi 1 — object không có operation cần dùng.** Tên class không quan trọng, nhưng `write` phải tồn tại:

```python
def send(target, message):
    target.write(message + "\n")

send(object(), "ready")
```

```text
AttributeError: 'object' object has no attribute 'write'
```

Sửa bằng cách truyền một target có `write(str)`, như `StringIO()` hoặc `Collector()` trong ví dụ; đừng che lỗi bằng cách trả thành công giả.

**Lỗi 2 — cùng tên method nhưng khác loại argument.** Target này chủ ý chỉ nhận `bytes`:

```python
class BinaryWriter:
    def write(self, data):
        if not isinstance(data, bytes):
            raise TypeError("bytes required")

def send(target, message):
    target.write(message + "\n")

send(BinaryWriter(), "ready")
```

```text
TypeError: bytes required
```

Nếu API của `send` là text, sửa hoặc thay target để nó nhận `str`. Chỉ đổi `send` sang `.encode()` khi bạn đang thiết kế một API dành cho binary writer; làm vậy sẽ phá `StringIO` vốn nhận string.

**Lỗi 3 — nuốt lỗi rồi báo đã xong.** Function dưới đây in `done` dù message không đi đâu:

```python
def send(target, message):
    try:
        target.write(message + "\n")
    except AttributeError:
        pass

send(object(), "ready")
print("done")
```

```text
done
```

Sửa bằng cách bỏ `except` im lặng, hoặc bắt lỗi ở ranh giới chương trình để báo target không phù hợp. Lỗi hợp đồng không phải một message có thể bỏ qua.

## Trường hợp biên và giới hạn

Message rỗng vẫn làm `send` ghi một newline; đó là lựa chọn của contract, không phải hành vi tự nhiên của mọi writer. `None` không thể cộng với `"\n"`, nên caller phải truyền string hoặc function phải quy định cách chuyển đổi. Với message rất lớn, một target có thể ghi một phần rồi trả số ký tự đã ghi; phiên bản `send` hiện tại không kiểm tra trường hợp ấy. Một writer có `write` nhưng side effect khác, chẳng hạn gửi qua network, có thể làm lời gọi chậm hoặc thất bại theo cách `StringIO` không làm. Duck typing giúp tách interface, chứ không tự đảm bảo mọi implementation đáng tin như nhau.

## Cùng có send nhưng chưa chắc thay thế được nhau

Giả sử một component gọi sender.send(message) và cần một mã xác nhận dạng string. Một sender khác cũng có send nhưng chỉ in message rồi trả None không giữ cùng lời hứa, dù không gây AttributeError.

Duck typing cần hợp đồng nhỏ nhưng đủ: argument nào được chấp nhận, return value là gì, exception nào có thể xảy ra và có side effect gì. Tên method chỉ là phần bề mặt của hợp đồng.

### Test qua góc nhìn của caller

Thay vì test xem object thuộc class nào, hãy chạy cùng một tập tình huống qua những implementation được coi là tương đương. Message rỗng xử lý thế nào? Nếu gửi thất bại, caller nhận exception hay một trạng thái thất bại? Gửi lại cùng message có thể tạo hai lần tác động không?

Không cần một cây kế thừa chỉ để chứng minh hai implementation có thể dùng chung. Tuy nhiên, cũng không nên dùng hasattr như bằng chứng đầy đủ cho tính tương thích: nó không xác nhận signature, return type hay quy tắc nghiệp vụ.

Khi giao diện được dùng qua nhiều module, Protocol hoặc tài liệu type giúp biểu đạt các yêu cầu tĩnh; tests và quy tắc hành vi bổ sung phần mà kiểm tra cấu trúc không tự chứng minh được.

## Ghi nhớ

- Duck typing đánh giá object qua behavior mà caller cần dùng.
- Hợp đồng gồm argument, return value được sử dụng, lỗi và ý nghĩa của side effect.
- Function nhỏ có thể chấp nhận nhiều implementation không cùng inheritance.
- Lỗi thiếu method hoặc sai argument nên được báo rõ, không nuốt im lặng.
- Protocol ở bài sau giúp mô tả interface này cho static type checker.

Bài tiếp theo dùng ABC và Protocol để ghi rõ hợp đồng behavior ở cấp type. Bạn sẽ thấy sự khác nhau giữa một interface cần inheritance tường minh và một interface được kiểm tra theo cấu trúc.
