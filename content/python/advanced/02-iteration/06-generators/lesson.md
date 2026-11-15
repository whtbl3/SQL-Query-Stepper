---
schema_version: 1
title: "Sinh giá trị với yield"
description: "Viết generator lọc bản ghi từng mục."
id: python-advanced-generators
order: 10
status: published
estimated_minutes: 34
time_breakdown:
  reading: 16
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-iterators"]
runtime_target: CPython 3.12
---

# Sinh giá trị với yield

## Tạo từng value khi được hỏi

Một function thông thường chạy từ đầu tới `return`, rồi kết thúc. Function có `yield` hoạt động khác: khi gọi nó, Python tạo một **generator object**; phần thân chưa chạy ngay. Mỗi lần iterator protocol xin value tiếp theo, function chạy tới `yield`, trả một value và tạm dừng tại đó. Lần xin tiếp theo tiếp tục từ vị trí đã dừng.

Generator vì thế rất hợp với dữ liệu không cần gom hết vào list trước khi xử lý. Nó vẫn là iterator: có state, có thể bị tiêu thụ, và khi hết thì báo `StopIteration`.

## Theo dõi hai lần xin value

```python
def words():
    print("start")
    yield "red"
    yield "blue"

stream = words()
print("created")
print(next(stream))
print(next(stream))
```

```text
created
start
red
blue
```

`"created"` xuất hiện trước `"start"`: lời gọi `words()` chỉ tạo generator. `"start"` được in khi `next(stream)` chạy lần đầu. Sau khi trả `"red"`, function dừng ở `yield` đầu tiên. Lần `next` tiếp theo đưa nó tới `yield` thứ hai.

## Generator giữ cả vị trí lẫn local state

Khi execution dừng ở `yield`, Python giữ lại vị trí trong function và các local variables còn cần thiết. Ở lần `next` kế tiếp, nó tiếp tục sau `yield`, không chạy lại từ đầu. Vì vậy nếu một generator có counter tăng trước mỗi `yield`, counter ấy không tự trở về zero giữa các lần xin value. Đây là state của từng generator object. Hai lời gọi `words()` tạo hai object riêng, mỗi object có tiến độ riêng dù cùng dùng một function definition.

`yield` khác `return`. `yield` đưa một value ra ngoài và để function có thể tiếp tục; `return` kết thúc generator. Khi generator kết thúc tự nhiên, iterator protocol phát ra `StopIteration` cho caller, còn vòng `for` dừng mà không hiển thị exception. Gọi `next` trực tiếp sau khi hết sẽ thấy exception ấy. Nếu muốn xử lý việc hết nguồn mà không dùng `try`, `next(stream, default)` có thể cung cấp value dự phòng.

## Lọc một nguồn theo dòng

```python
def nonempty(lines):
    for line in lines:
        cleaned = line.strip()
        if cleaned:
            yield cleaned

print(list(nonempty([" red ", " ", "blue\n"])))
```

```text
['red', 'blue']
```

`nonempty` tạo từng string sạch khi được duyệt. `list(...)` trong ví dụ cố tình tiêu thụ toàn bộ generator để ta nhìn kết quả; nếu xử lý từng value trong vòng `for`, không cần tạo list ấy. Với nguồn lớn, khác biệt về memory trở nên quan trọng.

Đừng nhầm generator function với generator object. Function là định nghĩa có thể gọi nhiều lần để tạo các generator độc lập. Một generator object đã đi tới cuối sẽ không tự chạy lại từ đầu. Muốn bắt đầu lượt mới, hãy gọi function để lấy object mới.

## Lazy không có nghĩa là miễn phí

Generator thường tiết kiệm memory vì không giữ toàn bộ kết quả, nhưng mỗi value vẫn phải được tính khi người tiêu thụ yêu cầu. `nonempty(lines)` chưa strip dòng nào tại lúc gọi. `list(nonempty(...))` mới đẩy quá trình chạy đến cuối và tạo list kết quả. Nếu thay `list(...)` bằng một vòng `for` xử lý từng dòng, các dòng có thể được xử lý ngay khi đến. Điểm tiết kiệm xuất hiện khi pipeline không giữ lại tất cả những value ấy ở bước sau.

Có một hệ quả quan trọng: lỗi trong thân generator có thể xuất hiện muộn. Nếu một dòng gây exception trong `strip` hoặc trong bước parse kế tiếp, lời gọi tạo generator vẫn thành công; exception chỉ xuất hiện khi iteration chạm tới dòng đó. Khi debug, hãy tìm bước tiêu thụ nguồn, không chỉ nơi generator được tạo. Nếu nguồn là file đã đóng trước khi generator bắt đầu chạy, việc đọc cũng sẽ lỗi dù function tạo generator nằm trong khối `with` lúc đầu.

## Sở hữu nguồn và duyệt lại

Một generator object chỉ đi một lượt. Nếu nhiều function cùng nhận object đó, function đầu có thể tiêu thụ value mà function sau mong đợi. Nếu cần hai lượt, bạn có thể tạo hai generator từ cùng dữ liệu tái duyệt được, hoặc chủ động materialize thành list khi dữ liệu đủ nhỏ. Quyết định này đánh đổi memory lấy khả năng truy cập lại. Đừng âm thầm gọi `list()` cho một nguồn có thể rất lớn hoặc vô hạn.

Tự kiểm tra: sau `stream = words()` và một lần `next(stream)`, `list(stream)` chỉ còn `["blue"]`. `"start"` không in lần nữa vì generator tiếp tục sau `yield` đầu tiên, không khởi động lại function.
## Biến thể: hai generator có tiến độ riêng

Hai lời gọi tới cùng generator function tạo hai cursor độc lập. `next` trên một object không làm object kia tiến:

```python
def numbers():
    yield 1
    yield 2

first = numbers()
second = numbers()
print(next(first))
print(next(first))
print(next(second))
```

```text
1
2
1
```

Sau hai lần `next(first)`, `first` đứng sau value 2; `second` mới bắt đầu nên vẫn trả 1. Function definition được dùng chung, còn vị trí dừng và local state thuộc từng generator object.

## Ba lỗi từ việc tiêu thụ nguồn

**Gọi `next` sau khi generator hết.** `for` dừng êm, nhưng `next` trực tiếp phơi ra tín hiệu iterator protocol:

```python
def one():
    yield "A"

stream = one()
print(next(stream))
print(next(stream))
```

```text
A
StopIteration
```

Nếu hết nguồn là tình huống bình thường, dùng `next(stream, "done")` để nhận default hoặc duyệt bằng `for`. Không gọi lại `next` trên object đã cạn và mong nó bắt đầu từ đầu.

**Duyệt cùng generator hai lần.** Lần đầu đã lấy hết value nên lần sau rỗng:

```python
def numbers():
    yield 1
    yield 2

stream = numbers()
print(list(stream))
print(list(stream))
```

```text
[1, 2]
[]
```

Nếu cần hai lượt độc lập, gọi `numbers()` hai lần để tạo hai generator, hoặc materialize một list khi dữ liệu đủ nhỏ. `list(stream)` không sao chép generator để dùng lại; nó tiêu thụ generator.

**Tạo generator trong `with`, dùng sau khi file đóng.** Thân generator chỉ chạy lúc tiêu thụ, có thể muộn hơn vòng đời file:

```python
from io import StringIO

file = StringIO("A\n")
def lines():
    for line in file:
        yield line.strip()

stream = lines()
file.close()
print(next(stream))
```

```text
ValueError: I/O operation on closed file.
```

Sửa bằng cách tiêu thụ generator trong `with` khi file còn mở, hoặc để generator function tự sở hữu khối `with` bao quanh vòng `yield`. Vị trí gọi `lines()` không phải thời điểm file được đọc.

## Trường hợp biên và giới hạn

Generator không có `yield` nào được chạm tới sẽ cạn ngay khi duyệt; `list(stream)` cho `[]`. `next(stream, default)` chỉ trả default lúc hết, không thêm value vào generator. Việc dùng `list()` với generator từ nguồn rất lớn hoặc vô hạn làm mất lợi ích tiết kiệm memory, thậm chí không kết thúc. Exception trong thân generator xuất hiện ở lần `next` chạm tới dòng lỗi, không xuất hiện khi tạo object. Hãy xác định rõ ai sở hữu nguồn và lúc nào nguồn được đóng.

## Tóm tắt

- Gọi generator function tạo object; thân chạy khi consumer xin value.
- `yield` đưa value ra rồi giữ vị trí và local state cho lần tiếp theo.
- Một generator object bị tiêu thụ một lượt; tạo object mới để duyệt lại.
- `StopIteration` báo hết nguồn cho `next`, còn `for` xử lý nó để dừng.
- Giữ nguồn như file còn mở trong suốt thời gian generator được tiêu thụ.

Bài tiếp theo dùng `itertools` để nối, giới hạn và chia lô các iterator mà vẫn giữ cơ chế lấy value theo nhu cầu.
