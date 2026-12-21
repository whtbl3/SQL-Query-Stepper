---
schema_version: 1
title: "Iterator với iter và next"
description: "Theo dõi tiến độ duyệt và phát hiện khi đã hết dữ liệu."
id: python-advanced-iterators
order: 9
status: published
estimated_minutes: 36
time_breakdown:
  reading: 18
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-solid-interfaces"]
runtime_target: CPython 3.12
---

# Iterator với iter và next

Bạn có một danh sách điểm và muốn xử lý từng điểm khi cần, không lấy lại điểm đầu mỗi lần function được gọi. Một loop `for` che phần tiến độ ấy rất tốt, nhưng đôi lúc bạn cần tự xin đúng một value rồi giữ chỗ đang đọc cho bước kế tiếp. Nếu gọi `iter(scores)` mới ở mỗi bước, bạn lại bắt đầu từ đầu. Ta cần hiểu object nào giữ **vị trí hiện tại**.

## Điều bạn cần làm được

Bạn cần phân biệt iterable có thể tạo iterator mới với iterator giữ vị trí tiêu thụ và thiết kế hành vi khi đã cạn dữ liệu.

## Vòng `for` xin value như thế nào?

Một vòng `for item in source` làm việc với rất nhiều loại source: list, file, generator hay một collection do bạn tự viết. Python không cần biết dữ liệu được lưu ở đâu. Nó yêu cầu `iter(source)` trả về một **iterator**, rồi gọi `next()` trên iterator ấy mỗi khi cần element mới. Khi không còn element, iterator raise `StopIteration`; vòng `for` nhận tín hiệu này và kết thúc bình thường.

Hai vai trò nằm sau cú pháp đó. **Iterable** là object có thể cung cấp iterator qua `__iter__`. **Iterator** là object giữ vị trí duyệt hiện tại, có `__next__` để trả từng value, và thường có `__iter__` trả về chính nó. `__next__` không thể dùng `None` làm dấu hết nguồn vì `None` cũng có thể là một element hợp lệ. Protocol tách nguồn dữ liệu khỏi cơ chế tiến từng bước, nên cùng một cấu trúc loop dùng được với nhiều nguồn.

Hãy xem list như quyển sổ còn iterator như bookmark. Quyển sổ không bị tiêu thụ, nhưng bookmark tiến sau mỗi lần đọc:

```text
values (iterable): [red, blue]
cursor (iterator): position 0 → position 1 → position 2 → StopIteration
```

**Exhaustion** là trạng thái iterator đã hết value. Nó khác với element có value `None` hoặc string rỗng. Một iterator đã hết thường vẫn hết; để đọc lại một list, bạn tạo iterator mới từ list ấy. Mô hình bookmark sẽ giúp bạn dự đoán chuyện gì xảy ra khi hai function cùng nhận một cursor.

## Cú pháp dưới một vòng `for`

`cursor = iter(source)` yêu cầu `source` cung cấp iterator. `value = next(cursor)` xin element kế tiếp; nếu đã hết, Python raise `StopIteration`. Dạng `next(cursor, default)` trả `default` lúc hết thay vì raise. `for value in source` thực hiện việc xin iterator và gọi `next` cho bạn, rồi xem `StopIteration` là kết thúc bình thường. Không có cú pháp nào trong đó copy dữ liệu nguồn; điều được giữ là vị trí đọc.

## Một cursor đi qua list

`iter(values)` tạo cursor trên list. Lời gọi `next` đầu đọc element đầu và đẩy cursor tới vị trí tiếp theo; lời gọi thứ hai tiếp tục từ đó.

```python
values = ["red", "blue"]
cursor = iter(values)
print(next(cursor))
print(next(cursor))
```

```text
red
blue
```

Bây giờ cursor đã hết. `next(cursor)` lần nữa raise `StopIteration`, còn `next(cursor, "done")` trả `"done"`. Value mặc định này phù hợp khi bạn chủ động xin một phần tử ngoài vòng `for`, nhưng nên chọn value không thể nhầm với dữ liệu hợp lệ. Một lỗi parse như `ValueError` thì khác: đừng biến nó thành `StopIteration`, vì vòng lặp sẽ im lặng hiểu dữ liệu lỗi là hết nguồn.

Theo từng dòng: `iter(values)` đặt cursor trước `"red"`. `next(cursor)` đầu trả `"red"` rồi để cursor trước `"blue"`; lời gọi thứ hai trả `"blue"` rồi để cursor ở cuối. List `values` vẫn có đủ hai element. Bảng nhỏ này phân biệt output và state của cursor:

| Sau operation | Value trả về | Vị trí tiếp theo |
| --- | --- | --- |
| `iter(values)` | iterator | `"red"` |
| `next(cursor)` lần 1 | `"red"` | `"blue"` |
| `next(cursor)` lần 2 | `"blue"` | hết |

Đổi nguồn thành rỗng và dùng default. Hai lần xin value đều nhận dấu kết thúc do bạn chọn:

```python
values = []
cursor = iter(values)
print(next(cursor, "end"))
print(next(cursor, "end"))
```

```text
end
end
```

`"end"` không được thêm vào list; nó chỉ là return value của `next` khi cursor hết. Nếu data thật cũng có thể là `"end"`, hãy chọn sentinel khác hoặc xử lý `StopIteration` tường minh.

## Collection và cursor có vòng đời khác nhau

List `values` vẫn còn nguyên sau hai lời gọi `next`. Muốn bắt đầu lại, ta gọi `iter(values)` để lấy cursor mới. Hai cursor được tạo riêng có tiến độ độc lập:

```python
values = ["red", "blue"]
first = iter(values)
second = iter(values)
print(next(first))
print(next(first))
print(next(second))
```

```text
red
blue
red
```

`first` đã tới cuối, trong khi `second` mới lấy element đầu. Nếu viết một class collection để dùng trong vòng lặp lồng nhau, `__iter__` nên cấp cursor mới cho mỗi lượt; nếu luôn trả một cursor dùng chung, vòng trong có thể lấy mất element mà vòng ngoài đang chờ. Một stream từ network lại có thể chỉ đọc được một lượt. Cả hai interface đều hợp lý, nhưng người dùng cần biết source có duyệt lại được không.

Có một phép quan sát nhanh: nếu `iter(source) is source`, source thường là iterator tự thân, nên việc truyền nó qua nhiều function sẽ chia sẻ cùng tiến độ. Nếu `iter(source)` tạo object mới mỗi lần, source có thể cho nhiều lượt duyệt. Đây chỉ là dấu hiệu ban đầu; hãy xem contract của source, đặc biệt khi nó giữ file hoặc kết nối có vòng đời riêng.

## Khi tự viết iterator

Một `__next__` đúng trả đúng một value cho mỗi lần gọi, cập nhật vị trí, và raise `StopIteration` chỉ khi thật sự hết. Không nên âm thầm bỏ qua record bị lỗi rồi báo hết nguồn. Một `__iter__` của iterator thường trả `self`, còn `__iter__` của collection có thể tạo iterator mới. Quyết định ấy ảnh hưởng trực tiếp tới việc hai vòng `for` có độc lập hay không. Generator ở bài kế tiếp giúp viết đường đi từng value ngắn hơn, nhưng vẫn tuân cùng protocol này.

Đây là một iterator tối giản. Nó tự giữ `position`, trả `self` từ `__iter__`, và dừng sau hai value:

```python
class Counter:
    def __init__(self):
        self.position = 0

    def __iter__(self):
        return self

    def __next__(self):
        if self.position == 2:
            raise StopIteration
        self.position += 1
        return self.position

counter = Counter()
print(list(counter))
print(list(counter))
```

```text
[1, 2]
[]
```

`list(counter)` đầu gọi `iter(counter)`, nhận chính `counter`, rồi xin từng số tới khi hết. Lời gọi thứ hai nhận cùng object đã hết nên cho list rỗng. Nếu bạn muốn một collection duyệt lại được, `__iter__` của collection nên tạo cursor mới thay vì trả `self`.

## Dừng sớm và sửa nguồn trong lúc duyệt

Một vòng `for` có thể kết thúc vì `break` trước khi iterator hết. Nếu bạn còn giữ cursor và dùng nó sau vòng lặp, nó sẽ tiếp tục ở vị trí kế tiếp, chứ không tự quay về đầu. Tương tự, `islice` ở bài sau có thể chỉ lấy vài element rồi để phần còn lại trong source. Hãy nghĩ iterator như một người đọc đang cầm bookmark, không phải bản sao của toàn bộ dữ liệu.

Sửa collection trong lúc một iterator đang đi qua nó thường làm luồng đọc khó đoán. Xóa một element phía trước cursor có thể khiến element kế tiếp bị bỏ qua; thêm element có thể kéo dài lượt duyệt tùy loại collection. Nếu cần biến đổi dữ liệu, hãy tạo collection kết quả hoặc duyệt trên một bản sao có chủ đích. Quy tắc an toàn là phân biệt việc **đọc theo vị trí** với việc **thay cấu trúc nguồn** trong cùng một lượt.

## Ba lỗi hay gặp

**Lỗi 1 — gọi `next` trực tiếp trên list.** List là iterable nhưng không tự giữ cursor:

```python
scores = [4, 7]
print(next(scores))
```

```text
TypeError: 'list' object is not an iterator
```

Sửa bằng `cursor = iter(scores)` rồi `next(cursor)`. Nếu mục tiêu là duyệt toàn bộ, vòng `for` còn rõ hơn.

**Lỗi 2 — xin thêm value khi không có default.** Sau element cuối, `next` báo hết bằng exception:

```python
cursor = iter([4])
next(cursor)
print(next(cursor))
```

```text
StopIteration
```

Nếu hết nguồn là bình thường ở vị trí này, dùng `next(cursor, "end")`; nếu đang viết loop, để `for` nhận `StopIteration`. Đừng bắt mọi exception rồi coi là hết dữ liệu.

**Lỗi 3 — tưởng một cursor tự bắt đầu lại.** Code chạy nhưng lần duyệt thứ hai rỗng:

```python
values = ["red", "blue"]
cursor = iter(values)
print(list(cursor))
print(list(cursor))
```

```text
['red', 'blue']
[]
```

Sửa bằng `list(values)` cho mỗi lượt, hoặc xin `iter(values)` mới trước lượt thứ hai. Một cursor là tiến độ đọc, không phải bản sao của collection.

## Trường hợp biên và giới hạn

`[]` cho một iterator hết ngay; `next(iter([]), default)` trả default. Một iterator hoàn toàn có thể yield `None`, nên `None` không tự động báo kết thúc. Với nguồn rất lớn, iterator có thể giúp lấy từng phần mà không xây cả list kết quả, nhưng `list(iterator)` vẫn gom toàn bộ vào memory. `break` để lại cursor ở vị trí hiện tại. Một số nguồn như file hoặc network stream chỉ đi một lượt; gọi `iter(source)` lại có thể vẫn trả cùng stream chứ không tái tạo dữ liệu cũ. Sửa collection trong lúc duyệt cũng dễ đổi vị trí element theo cách khó dự đoán.

## Hai vòng for trên cùng nguồn có thể cho kết quả khác nhau

Màu nhạt đánh dấu những phần tử đã đi qua cursor. Nguồn list vẫn tồn tại, nhưng trạng thái iterator đã thay đổi.

![next tiêu thụ 1, list tiêu thụ 2 và 3, gọi lại nhận list rỗng vì cursor đã cạn.](/images/lessons/python-iterator.svg)

Đưa cùng cursor vào một function khác không tạo một lượt duyệt mới. Nếu API cần đọc hai lần, phải chọn collection, factory hoặc một bước cache có giới hạn rõ. Một implementation chỉ được thử với list dễ che lỗi này vì list tạo được iterator mới khi bắt đầu mỗi vòng for.

```python
values = [1, 2, 3]
cursor = iter(values)
print(next(cursor))
print(list(cursor))
print(list(cursor))
print(list(values))
```

Output là `1`, `[2, 3]`, `[]`, `[1, 2, 3]`. cursor đã giữ vị trí sau phần tử 1, rồi bị list tiêu thụ đến hết. values vẫn là một list có thể tạo iterator mới từ đầu.

### API nhận iterable có được duyệt hai lần không?

Nếu function đầu tiên tính tổng rồi lại duyệt để đếm, nó có thể hoạt động với list nhưng sai với iterator dùng một lượt. Hãy xử lý tổng và số lượng trong cùng vòng lặp, hoặc chủ động materialize nếu contract cho phép dữ liệu vừa bộ nhớ.

Gọi iter(iterator) thông thường trả chính iterator ấy, không reset nó. Nếu cần khả năng đọc lại, hãy nhận một collection, một factory tạo iterator mới hoặc nói rõ việc cache dữ liệu.

Khi tự viết iterator, __next__ cần raise StopIteration lúc hết dữ liệu và tiếp tục giữ trạng thái cạn ở các lần gọi sau. Quy tắc này giúp các công cụ chuẩn như for, list và next(default) phối hợp được với object của bạn mà không cần biết implementation bên trong.

## Ghi nhớ

- Iterable cung cấp iterator; iterator giữ vị trí và trả từng value.
- `iter(source)` xin cursor, `next(cursor)` tiến một bước.
- `StopIteration` là tín hiệu hết nguồn, không phải một data value.
- Muốn duyệt lại collection, thường cần iterator mới.
- `list(iterator)` gom toàn bộ phần còn lại của cursor vào memory.

Bài tiếp theo dùng `yield` để viết iterator mà không phải tự quản lý `position` và `__next__`. Những quy tắc về tiến độ và exhaustion vẫn giữ nguyên.
