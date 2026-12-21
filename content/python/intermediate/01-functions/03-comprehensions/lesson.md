---
schema_version: 1
title: "List comprehension"
description: "Viết lại vòng lọc đơn giản thành comprehension."
id: python-intermediate-comprehensions
order: 3
status: published
estimated_minutes: 36
time_breakdown:
  reading: 20
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-defaults"]
runtime_target: CPython 3.12
---

# List comprehension

Bạn có một list tên màu và cần một list mới chỉ chứa những tên dài hơn ba ký tự, viết bằng chữ hoa. Cách quen thuộc là tạo list rỗng, duyệt từng tên, kiểm tra độ dài rồi `append`. Cách ấy đúng và vẫn rất hữu ích. Nhưng khi toàn bộ vòng lặp chỉ làm một việc duy nhất là tạo collection mới, người đọc phải đi qua vài dòng điều khiển để nhận ra kết quả muốn tạo. List comprehension đưa câu trả lời “list mới chứa gì?” lên cùng một dòng.

Một vòng `for` có thể làm nhiều việc. Nhưng nếu toàn bộ vòng lặp chỉ nhằm tạo một list mới từ một iterable, **list comprehension** diễn đạt ý đó gọn hơn. Hãy đọc nó như một phép duyệt có kết quả: lấy từng element, có thể lọc bớt, rồi tạo element cho list mới.

## Điều bạn cần làm được

Bạn cần chuyển qua lại giữa comprehension và vòng lặp tương đương, đồng thời chọn vòng lặp khi việc xử lý có nhiều nhánh hoặc side effect.

## Mô hình và cú pháp

Một **comprehension** là expression tạo collection từ một lượt duyệt. Với list, dạng cơ bản là `[value_expression for item in source if condition]`. `source` được duyệt từ trái sang phải; mỗi lượt gắn một element vào `item`. Nếu có `if condition` ở cuối, Python chỉ giữ những lượt điều kiện đúng. `value_expression` tạo element được thêm vào list mới.

```text
source → get item → test if (if present) → evaluate value_expression → new list
```

Phần `if` ở cuối là *lọc*: nó có thể làm kết quả ngắn hơn nguồn. Còn `A if condition else B` ở đầu là expression chọn value cho **mọi** element, nên thường giữ nguyên số phần tử. Hai vị trí của `if` không thể hoán đổi tùy tiện. Khi đọc một comprehension, hãy đọc từ `for` để xác định nguồn, rồi `if` để biết phần nào bị bỏ, sau cùng mới đọc expression đầu.

## Từ vòng lặp sang comprehension

Iterable nguồn không nhất thiết là list: string, tuple hoặc `range` cũng có thể được duyệt. Kết quả của list comprehension vẫn là list dù nguồn là type khác. Nguồn được duyệt khi comprehension chạy, theo thứ tự iterable cung cấp. Một nguồn chỉ đi được một lượt, như generator bạn sẽ học sau, có thể bị tiêu thụ trong quá trình ấy.

```python
words = ["red", "blue", "green"]
lengths = []
for word in words:
    lengths.append(len(word))
print(lengths)

print([len(word) for word in words])
```

```text
[3, 4, 5]
[3, 4, 5]
```

Trong `[len(word) for word in words]`, phần `for` cho biết nguồn và thứ tự duyệt; `len(word)` cho biết value nào được đưa vào list mới. Comprehension tạo một list mới, không sửa `words`.

Ở phiên bản vòng lặp, `lengths = []` tạo đích rồi `append` thêm lần lượt `3`, `4` và `5`. Phiên bản comprehension thực hiện cùng ba lượt nhưng tự tạo và trả list đích. Nó không biến đổi `words` tại chỗ. Bạn có thể kiểm tra điều đó bằng cách in `words` sau hai cách: ba string gốc vẫn còn nguyên.

Ta có thể thêm một condition ở cuối:

```python
words = ["red", "blue", "green"]
print([word.upper() for word in words if len(word) > 3])
```

```text
['BLUE', 'GREEN']
```

Python kiểm tra `len(word) > 3` cho từng element. Chỉ element vượt qua condition mới được biến đổi bằng `upper()` và thêm vào kết quả. Nếu không element nào đạt, kết quả là `[]`.

| `word` | `len(word) > 3` | Đưa vào kết quả? | Value mới |
| --- | --- | --- | --- |
| `"red"` | `False` | Không | — |
| `"blue"` | `True` | Có | `"BLUE"` |
| `"green"` | `True` | Có | `"GREEN"` |

Đổi đúng một yếu tố để thấy expression co giãn: với `["a", "bb", "ccc"]` và condition `len(word) > 2`, kết quả của `[word.upper() for word in words if len(word) > 2]` là `["CCC"]`. Nếu bỏ `if`, kết quả là `["A", "BB", "CCC"]`. Nếu giữ `if` nhưng đổi expression đầu thành `len(word)`, kết quả là `[3]`. Mỗi biến thể thay một phần của công thức, nên bạn nhìn rõ phần nào quyết định lọc và phần nào quyết định value.

Đừng ép mọi vòng lặp thành comprehension. Khi phần thân cần nhiều bước, nhiều nhánh hoặc chủ yếu tạo side effect như `print()`, vòng `for` thường dễ đọc hơn. Ở đây, comprehension phù hợp vì câu hỏi rất rõ: *list mới chứa gì?* Các dạng set và dict comprehension dùng cùng ý tưởng nhưng tạo collection khác; ta sẽ nhận diện chúng khi cần.

## Đọc theo thứ tự data được xử lý

Cách đọc chắc chắn là bắt đầu ở `for word in words`: mỗi lần duyệt gắn một element vào `word`. Nếu có `if` ở cuối, condition quyết định element ấy có đi tiếp không. Expression đầu tiên tạo value cho collection kết quả. Trong `[word.upper() for word in words if len(word) > 3]`, `"red"` bị loại trước khi gọi `upper()`; `"blue"` tạo `"BLUE"`. List kết quả theo thứ tự nguồn được duyệt. Comprehension không tự sort, không sửa list nguồn, và không giữ element trượt condition.

`if` ở cuối và `if ... else ...` trong expression làm hai việc khác nhau. `[word for word in words if len(word) > 3]` lọc nên list có thể ngắn đi. `[word.upper() if len(word) > 3 else word for word in words]` tạo một value cho mỗi element nên độ dài giữ nguyên. Nhìn thấy `else`, hãy tìm value của nhánh còn lại; nhìn thấy `if` sau `for`, hãy tìm element bị bỏ qua. Nếu nguồn là list rỗng, cả hai trả `[]` vì không có lần duyệt nào diễn ra.

## Chọn collection kết quả

Dấu `[...]` tạo list khi thứ tự và các value trùng nhau quan trọng. `{expression for ...}` tạo set, nên value trùng nhau được gộp và không có thứ tự list để dựa vào. `{key: value for ...}` tạo dict; nếu nhiều element tạo cùng key, value được gán sau cùng thắng. Nếu hai word có cùng độ dài và bạn cần giữ cả hai, set các độ dài sẽ làm mất thông tin. Nếu muốn tra word theo một key, dict có thể hợp hơn list. Dữ liệu cần giữ quyết định loại collection, không phải số ký tự tiết kiệm được.

Expression trong comprehension vẫn chạy cho từng element được giữ. Nếu nó gọi function có side effect, cách viết ngắn không làm side effect biến mất mà chỉ khiến nó khó nhìn hơn. Vòng `for` nhiều dòng dễ đọc hơn khi cần ghi log, bắt lỗi từng element hay giữ nhiều bước trung gian. Bạn có thể tự kiểm tra bằng cách viết lại comprehension thành vòng `for` và `append()`. Với list có value trùng và một element không qua condition, hai cách phải cho cùng thứ tự và cùng số element; nếu không, rất có thể bạn đã đặt condition ở sai vị trí.

## Ba lỗi hay gặp

Lỗi thứ nhất là đặt `if` của bộ lọc vào vị trí của expression chọn value, nhưng quên `else`. Python không thể hoàn tất expression đầu:

```python
words = ["red", "blue"]
print([word.upper() if len(word) > 3 for word in words])
```

```text
Traceback (most recent call last):
SyntaxError: expected 'else' after 'if' expression
```

Nếu mục tiêu là *bỏ* tên ngắn, đặt `if` sau `for`:

```python
words = ["red", "blue"]
print([word.upper() for word in words if len(word) > 3])
```

```text
['BLUE']
```

Lỗi thứ hai là tưởng `word` của comprehension còn là name dùng được ở ngoài. Trong Python 3, name duyệt của comprehension có phạm vi riêng:

```python
words = ["red"]
upper = [word.upper() for word in words]
print(word)
```

```text
Traceback (most recent call last):
NameError: name 'word' is not defined
```

Đọc kết quả từ list mới, hoặc viết vòng `for` nhiều dòng nếu cần giữ name duyệt:

```python
words = ["red"]
upper = [word.upper() for word in words]
print(upper[0])
```

```text
RED
```

Lỗi thứ ba là giả định mọi element đều là string. `len(None)` không hợp lệ, và lỗi dừng toàn bộ comprehension:

```python
words = ["red", None]
print([len(word) for word in words])
```

```text
Traceback (most recent call last):
TypeError: object of type 'NoneType' has no len()
```

Nếu `None` là dữ liệu cần bỏ qua, lọc nó trước khi tính độ dài:

```python
words = ["red", None]
print([len(word) for word in words if word is not None])
```

```text
[3]
```

Đừng thêm điều kiện lọc một cách máy móc: nếu `None` biểu thị “chưa biết”, có thể bạn cần giữ một placeholder thay vì xóa nó. Quy tắc của data quyết định cách xử lý value thiếu.

## Ranh giới và chọn cách viết

Nguồn rỗng tạo `[]` mà không chạy condition hay expression đầu lần nào. Value trùng trong list nguồn được giữ nếu nó qua lọc; comprehension không tự loại trùng. Một source rất lớn vẫn tạo toàn bộ list kết quả trong memory. Nếu bạn chỉ cần xử lý từng element rồi bỏ qua, vòng `for` có thể rõ hơn và không cần giữ list mới. Generator expression sẽ được học khi bạn cần tạo value dần.

Set và dict comprehension dùng cùng mô hình duyệt nhưng tạo collection khác. `{len(word) for word in words}` có thể gộp những độ dài trùng; `{word: len(word) for word in words}` tạo mapping theo word. Chọn dấu bao theo dữ liệu cần giữ, không theo số ký tự code. Khi logic có nhiều nhánh, bắt lỗi riêng từng record hoặc side effect, vài dòng `for` thường dễ kiểm tra hơn một comprehension dài.

## Tách lọc và biến đổi khi đọc biểu thức

```python
raw = ["  pen ", "", " book", "   "]
cleaned = [text.strip() for text in raw if text.strip()]
print(cleaned)
```

Output là `['pen', 'book']`. Đọc theo luồng: lấy từng text, kiểm tra kết quả strip có nội dung, rồi đưa string đã strip vào list mới. Biểu thức đứng đầu source nhưng được dùng sau bước for và if cho từng phần tử.

### Khi viết ngắn làm công việc bị lặp

Ví dụ gọi strip hai lần cho mỗi text được giữ. Với operation rẻ và đơn giản, điều này có thể chấp nhận. Nếu biến đổi tốn kém hoặc cần giải thích lỗi theo dòng, vòng lặp tường minh với một biến trung gian thường dễ hiểu hơn. Đừng cố nhét parse, validate, ghi log và cập nhật state vào cùng comprehension.

List comprehension tạo toàn bộ list kết quả. Generator expression dùng ngoặc tròn trì hoãn việc tạo từng value và có đặc điểm duyệt khác; Advanced sẽ xét khi nào cần nó. Dict comprehension với key lặp giữ value gán sau, còn set comprehension bỏ trùng. Chọn dấu ngoặc là chọn cả kiểu đầu ra và cách xử lý trùng, không chỉ chọn kiểu trình bày source.

## Ghi nhớ

- Dạng list là `[expression for item in source if condition]`; `if` cuối lọc element.
- Đọc từ nguồn `for` qua điều kiện `if`, rồi tới expression tạo value.
- `if ... else` ở đầu chọn value cho mọi element, khác với lọc ở cuối.
- List comprehension tạo list mới và giữ thứ tự cùng element trùng của nguồn được chọn.
- Name duyệt không được dùng như một local name ở ngoài comprehension.
- Nếu logic dài, nhiều side effect hoặc cần xử lý lỗi từng lượt, dùng vòng `for` rõ ràng hơn.

Bài tiếp theo đặt các function và data vào module riêng. Bạn sẽ thấy cùng một expression có thể được viết ở tệp khác, nhưng cần hiểu lúc nào module được chạy và name được tìm ở đâu.
