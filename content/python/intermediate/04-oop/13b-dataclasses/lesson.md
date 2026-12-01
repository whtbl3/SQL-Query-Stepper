---
schema_version: 1
title: "Dataclass và field mặc định"
description: "Dùng dataclass tạo các method theo field và tránh dùng chung mutable default."
id: python-intermediate-dataclasses
order: 18
status: published
estimated_minutes: 36
time_breakdown:
  reading: 17
  practice: 15
  quiz: 4
prerequisites: ["python-intermediate-representation-equality"]
runtime_target: CPython 3.12
---

# Dataclass và field mặc định

## Điều bạn cần làm được

Bạn cần chọn field, default và default_factory theo vòng đời dữ liệu; hiểu phần code dataclass sinh ra không thay quy tắc nghiệp vụ.

## Bớt code lặp, giữ nguyên ý nghĩa

Ở bài trước, ta đã tự viết `__init__`, `__repr__` và `__eq__`. Với một class chủ yếu giữ data, các method ấy thường lặp lại đúng danh sách attribute. `@dataclass` đọc các **field** đã khai báo và tạo những method thông thường này giúp ta.

```python
from dataclasses import dataclass

@dataclass(frozen=True, order=True)
class Card:
    rank: int
    suit: str

first = Card(2, "Hearts")
second = Card(2, "Hearts")
print(first)
print(first == second)
print(sorted([Card(10, "Spades"), first]))
```

```text
Card(rank=2, suit='Hearts')
True
[Card(rank=2, suit='Hearts'), Card(rank=10, suit='Spades')]
```

Ở đây, `@dataclass` tạo `__init__`, `__repr__` và `__eq__`. `order=True` còn tạo các phép so sánh thứ tự theo các field, từ trái sang phải. `frozen=True` chặn phép gán lại field sau khi tạo object; nó cũng cho phép dataclass tạo hash phù hợp khi các field hashable. Những lựa chọn này phải phản ánh ý nghĩa của type, không phải cứ bật hết theo thói quen.

## Mutable default cần một object mới cho mỗi instance

Giả sử mỗi instance có một list. Viết một list làm default trực tiếp sẽ khiến câu hỏi “list này thuộc về ai?” trở nên nguy hiểm. Với dataclass, dùng `field(default_factory=list)` để tạo list mới mỗi lần tạo instance:

```python
from dataclasses import dataclass, field

@dataclass
class ReadingList:
    name: str
    titles: list[str] = field(default_factory=list)

first = ReadingList("First")
second = ReadingList("Second")
first.titles.append("Atlas")
print(first.titles)
print(second.titles)
```

```text
['Atlas']
[]
```

Hai list được tạo riêng. `default_factory` không phải list dùng chung; nó là function được gọi cho từng instance mới.

## Dataclass vẫn là class

Bạn vẫn có thể thêm method do mình viết, dùng property, hoặc cho dataclass tham gia composition. `@dataclass` chỉ tạo phần code lặp dựa trên field; nó không tự quyết định class nên có hành vi nào. Khi nhìn một dataclass, hãy đọc thứ tự field, các default, và các option của decorator trước khi dự đoán `repr`, equality hay ordering.

## Field declaration quyết định nhiều behavior

`@dataclass` đọc các field có type annotation theo thứ tự khai báo. Nó dùng thứ tự ấy cho argument của `__init__`, cho `repr` và cho comparison khi bật `order=True`. Vì vậy `Card(2, "Hearts")` gắn `2` vào `rank` và `"Hearts"` vào `suit`; khi sort, `rank` được so trước `suit`. Điều đó là quy tắc máy móc, chưa chắc trùng thứ tự bạn muốn trong một trò chơi. Nếu suit phải được so trước rank, bạn cần thiết kế lại field hoặc viết quy tắc so sánh riêng. Decorator tạo method, nhưng không tự hiểu ý nghĩa business của field.

Type annotation `rank: int` giúp người đọc và công cụ kiểm tra, nhưng bản thân dataclass thông thường không ép runtime value phải là integer. `Card("high", "Hearts")` có thể được tạo; lỗi có thể chỉ lộ ra khi sort cùng card có rank integer. Nếu class cần bảo vệ invariant, bạn có thể viết `__post_init__` để kiểm tra sau `__init__` được tạo tự động. Với `frozen=True`, phép gán lại field bị chặn, nhưng nếu một field chứa mutable object như list, object bên trong vẫn có thể bị sửa. “Frozen” không tự biến mọi thứ lồng bên trong thành immutable.

## Default factory tạo đúng thời điểm

Trong `ReadingList`, `field(default_factory=list)` giữ function `list`, rồi gọi nó cho từng instance mới cần default. Nó không gọi `list()` một lần khi định nghĩa class. Bởi vậy `first.titles` và `second.titles` là hai list khác nhau, và append vào một list không ảnh hưởng list kia. Nếu caller truyền `titles` của họ, dataclass dùng list đó; default factory chỉ chạy khi argument bị bỏ qua. Quy tắc này giống bài mutable default của function, nhưng áp dụng vào field của instance.

Dataclass thích hợp khi class chủ yếu mang value và những method tự tạo phản ánh đúng ý nghĩa equality, representation và ordering. Một class có nhiều state biến đổi hoặc behavior đặc thù vẫn có thể là dataclass, nhưng decorator không thay phần thiết kế ấy. Với ví dụ `Card`, hai card cùng rank và suit bằng nhau vì `__eq__` được tạo từ field; `sorted` đặt card rank 2 trước rank 10 do `order=True` so rank trước. Nếu bỏ `order=True`, phép sort hai card sẽ raise `TypeError` vì class không có phép so thứ tự được tạo. Đọc option trên decorator trước khi dự đoán behavior.
## Biến thể: caller cấp list của mình

`default_factory` chỉ chạy khi argument bị bỏ qua. Nếu caller đưa vào một list, dataclass dùng chính list ấy:

```python
from dataclasses import dataclass, field

@dataclass
class ReadingList:
    name: str
    titles: list[str] = field(default_factory=list)

source = ["Atlas"]
reading = ReadingList("Weekend", source)
source.append("Orbit")
print(reading.titles)
```

```text
['Atlas', 'Orbit']
```

`reading.titles` và `source` trỏ cùng list vì caller đã truyền nó vào. `default_factory` không sao chép argument. Nếu class cần sở hữu list riêng ngay cả khi caller truyền vào, bạn phải chủ động sao chép trong `__post_init__` hoặc constructor tự viết.

## Biến thể: default factory có value khởi đầu

Factory có thể là function tạo collection mới với phần tử ban đầu. Mỗi instance vẫn nhận list riêng:

```python
from dataclasses import dataclass, field

@dataclass
class ReadingList:
    titles: list[str] = field(default_factory=lambda: ["Untitled"])

first = ReadingList()
second = ReadingList()
first.titles.append("Atlas")
print(first.titles)
print(second.titles)
```

```text
['Untitled', 'Atlas']
['Untitled']
```

`lambda` được gọi cho mỗi instance cần default. Nó không phải list được tạo một lần ở thời điểm khai báo class. Khi default có logic dài, viết một function có tên sẽ dễ đọc hơn một `lambda` phức tạp.

## Ba lỗi hay gặp

**Dùng list trực tiếp làm default field.** Dataclass từ chối mutable default phổ biến này ngay khi class được định nghĩa:

```python
from dataclasses import dataclass

@dataclass
class ReadingList:
    titles: list[str] = []
```

```text
ValueError: mutable default <class 'list'> for field titles is not allowed: use default_factory
```

Sửa thành `titles: list[str] = field(default_factory=list)` và import thêm `field`. Quy tắc này tạo collection mới cho mỗi lần gọi constructor mà không đưa cùng list vào nhiều instance.

**Tưởng `frozen=True` chặn mọi object bên trong.** Frozen chặn gán lại field, nhưng list lồng bên trong vẫn sửa được:

```python
from dataclasses import dataclass, field

@dataclass(frozen=True)
class ReadingList:
    titles: list[str] = field(default_factory=list)

reading = ReadingList()
reading.titles.append("Atlas")
print(reading.titles)
```

```text
['Atlas']
```

Nếu cần value object bất biến sâu hơn, dùng tuple cho field (`tuple[str, ...]`) và tránh giữ mutable object bên trong. `frozen=True` không biến list thành tuple.

**Dựa vào type annotation để kiểm tra runtime.** `rank: int` không tự chặn string:

```python
from dataclasses import dataclass

@dataclass
class Card:
    rank: int

card = Card("high")
print(card.rank)
```

```text
high
```

Nếu `rank` phải là integer, thêm `__post_init__` để kiểm tra và raise lỗi rõ. Annotation giúp người đọc và công cụ static analysis; dataclass thông thường không ép type lúc tạo instance.

## Trường hợp biên và giới hạn

`field(default_factory=list)` dùng cho argument bị bỏ qua, nhưng `ReadingList("Weekend", None)` sẽ giữ `None`, không tự tạo list. Nếu `None` có nghĩa “dùng default”, hãy xử lý nó rõ trong `__post_init__`. `order=True` so field theo thứ tự khai báo, không theo thứ tự bạn ngầm nghĩ từ domain. Với `Card`, rank được so trước suit; nếu rank đôi lúc là string, phép sort trộn int và string có thể báo `TypeError`. Frozen dataclass chỉ hashable khi các field tham gia hash cũng hashable; list vẫn làm `hash(reading)` thất bại. Chọn decorator option theo contract thật của value object.

## Mỗi đơn hàng cần list dòng hàng riêng

```python
from dataclasses import dataclass, field

@dataclass
class Order:
    code: str
    items: list[str] = field(default_factory=list)

first = Order("O1")
second = Order("O2")
first.items.append("pen")
print(first)
print(second.items)
```

Output là `Order(code='O1', items=['pen'])` rồi `[]`. default_factory được gọi cho mỗi instance cần default, nên hai orders không dùng chung một list mặc định.

### Annotation mô tả type, không tự xác thực runtime

Khai báo code: str không tự ngăn caller truyền một integer. Dataclass hỗ trợ sinh các method lặp lại như __init__, repr và equality; nó không tự biết mã đơn phải theo format nào hay items có được rỗng không.

Nếu caller truyền một list có sẵn, dataclass thông thường giữ tham chiếu list đó, không tự copy. Hai orders được truyền cùng list vẫn có thể chia sẻ state dù field dùng default_factory. Factory chỉ xử lý trường hợp caller không cung cấp value.

Hãy quyết định object là một record có thể thay đổi hay một value cần ổn định, field nào tham gia equality và quy tắc nào phải được kiểm tra khi tạo. Các lựa chọn ấy đến từ domain, không đến từ việc decorator giúp viết ít dòng hơn.

## Tóm tắt

- `@dataclass` tạo các method thông thường từ field và option đã chọn.
- Thứ tự khai báo field ảnh hưởng constructor, repr và ordering.
- Dùng `field(default_factory=list)` cho collection mặc định riêng từng instance.
- Factory không sao chép collection mà caller chủ động truyền vào.
- `frozen=True` chặn gán lại field, không bảo đảm mọi object lồng bên trong bất biến.

Bài sau chuyển từ mô hình object sang cách kiểm tra chương trình: viết test cho behavior thay vì chỉ nhìn output bằng mắt.
