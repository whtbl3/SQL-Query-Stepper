---
schema_version: 1
title: "Gán và sao chép list"
description: "Phân biệt gán thêm name với tạo bản sao của list phẳng."
id: python-basic-list-copy
order: 9
status: published
estimated_minutes: 31
time_breakdown:
  reading: 15
  practice: 12
  quiz: 4
prerequisites: ["python-basic-lists-tuples"]
runtime_target: CPython 3.12
---

# Gán và sao chép list

Dấu `=` gắn một name với một object; nó không tự tạo bản sao. Với list mutable, quy tắc này dễ nhận ra vì một thay đổi có thể được nhìn thấy qua nhiều name.

```python
first = ["red", "blue"]
second = first
second.append("green")
print(first)
print(second)
```

```text
['red', 'blue', 'green']
['red', 'blue', 'green']
```

`first` và `second` cùng tham chiếu một list. `append()` sửa object ấy, nên cả hai name đều nhìn thấy `"green"`. Bây giờ thử một thao tác khác: gắn lại một name với list mới.

```python
first = ["red", "blue"]
second = first
second = ["yellow"]
print(first)
print(second)
```

```text
['red', 'blue']
['yellow']
```

Lần này `second = ...` chỉ đổi object mà `second` tham chiếu. `first` vẫn giữ list cũ. Vì vậy, **rebinding** một name và **mutating** một object là hai việc khác nhau.

## Điều bạn cần làm được

Bạn cần dự đoán một thay đổi tác động đến name nào và phân biệt gán cùng list, shallow copy và sửa object lồng bên trong.

## Hai name không tạo hai list

Hai ví dụ phía trên chỉ khác một hành động: `second.append("green")` sửa object chung, còn `second = ["yellow"]` gắn lại một name. Hãy vẽ hai mũi tên từ `first` và `second` tới cùng list ở ví dụ đầu. Ở ví dụ sau, chỉ mũi tên `second` chuyển sang list mới. Bản vẽ này giải thích vì sao hai dòng `print()` đầu giống nhau nhưng hai dòng `print()` sau khác nhau.

Bạn có thể kiểm tra object identity bằng `is`: `alias is original` đúng ngay sau assignment, vì hai name dẫn tới cùng object. `==` hỏi hai list có các element bằng nhau không, nên hai list riêng biệt vẫn có thể `==` nhau. Khi phân tích một thay đổi bất ngờ, câu hỏi cần đặt là “hai name có cùng object không?”, không chỉ “hai list đang có cùng nội dung không?”.

## Tạo một list phẳng độc lập

Một slice toàn bộ `[:]` tạo list mới từ các element hiện có:

```python
original = [1, 2]
copy = original[:]
copy.append(3)
print(original)
print(copy)
```

```text
[1, 2]
[1, 2, 3]
```

Đây là **shallow copy**. List ngoài là object mới, nhưng những element bên trong vẫn được tham chiếu. Với list phẳng chỉ gồm numbers hoặc strings, kết quả thường đúng như bạn mong đợi. Với list lồng nhau, sửa một list con có thể vẫn hiện ở cả hai bản; phần đó sẽ được học sâu hơn sau. Bài thực hành yêu cầu thêm điểm vào bản sao và giữ nguyên list gốc.

## Copy một tầng hoạt động ra sao?

`original.copy()`, `list(original)` và `original[:]` là ba cách tạo outer list mới. Chúng đều chỉ đi một tầng. Vì vậy, hãy phân biệt `copied[0] = [9]` với `copied[0].append(9)`: lệnh đầu thay vị trí 0 của outer list mới; lệnh sau sửa inner list đang được chia sẻ. Một dấu ngoặc `[]` và một dấu chấm method dẫn tới hai kiểu thay đổi khác nhau.

Với list lồng, chỉ vẽ một ô cho mỗi name là chưa đủ. Hình dùng original = [["pen"]] để phân biệt lớp ngoài và lớp bên trong.

![Hai outer lists khác nhau cùng trỏ một inner list; append vào inner list xuất hiện qua cả hai name.](/images/lessons/python-copying.svg)

Hai khung trên là hai list ngoài độc lập, nhưng hai mũi tên cùng tới một list con. draft.append(...) sửa lớp ngoài của bản nháp; draft[0].append(...) đi theo mũi tên rồi sửa list con chung. Đó là lý do hai lệnh đều có append nhưng phạm vi ảnh hưởng khác nhau.

Hình dung `rows = [[1, 2], [3, 4]]` rồi `copied = rows.copy()`. `copied` và `rows` là hai outer lists khác nhau. Nhưng `copied[0]` và `rows[0]` vẫn là cùng inner list. `copied.append([5, 6])` chỉ thêm vào outer list mới; còn `copied[0].append(9)` sửa inner list mà cả hai outer lists cùng giữ. Hãy vẽ hai tầng mũi tên nếu một kết quả làm bạn ngạc nhiên.

## Xác định điều cần độc lập

Trước khi copy, hãy hỏi mình sẽ thay điều gì: cấu trúc outer list, element mutable bên trong, hay chỉ rebinding một name? Nếu chỉ cần thêm/xóa ở tầng ngoài của list phẳng, shallow copy đủ. Nếu các inner lists cũng sẽ được sửa độc lập, bạn cần tạo bản sao cho cả những object ấy; một lần `.copy()` ở tầng ngoài chưa đáp ứng yêu cầu.

Tự kiểm tra ba trường hợp: `alias = original`, `copy = original.copy()`, và `same_values = ["red", "blue"]`. Với mỗi name, hãy dự đoán `is` so với `original`, `==` so với `original`, và điều xảy ra khi `append()` vào list được tham chiếu. Trả lời được ba cột ấy sẽ giúp bạn không nhầm assignment với copying nữa.

Đáp án: ngay lúc tạo, `alias is original` là `True`; `copy is original` và `same_values is original` đều là `False`. Cả ba so sánh `== original` đều đúng nếu nội dung vẫn là `"red", "blue"`. `alias.append()` sửa list mà `original` đang tham chiếu; `copy.append()` chỉ sửa bản copy; `same_values.append()` chỉ sửa list được tạo riêng. `is` hỏi identity, `==` hỏi nội dung.
## Hai tầng reference trong list lồng nhau

Thử chạy đúng thao tác mà phần lý thuyết vừa dự đoán:

```python
rows = [[1, 2], [3, 4]]
copied = rows.copy()
copied[0].append(9)
copied.append([5, 6])
print(rows)
print(copied)
```

```text
[[1, 2, 9], [3, 4]]
[[1, 2, 9], [3, 4], [5, 6]]
```

`rows` không có inner list mới `[5, 6]` vì outer lists khác nhau. Nhưng cả hai cùng thấy `9` trong inner list đầu. Nếu cần hai tầng độc lập, có thể tạo `copied = [row.copy() for row in rows]` khi mọi `row` đều là list; đó vẫn chỉ sao chép đúng hai tầng đã biết, không phải lời giải chung cho data lồng tùy ý.

## Bằng nội dung nhưng khác object

`==` và `is` trả lời hai câu hỏi riêng. Copy có nội dung ban đầu giống original, nhưng là outer object khác:

```python
original = ["red", "blue"]
copied = original.copy()
print(copied == original)
print(copied is original)
copied[0] = "green"
print(original[0], copied[0])
```

```text
True
False
red green
```

Đọc từng dòng: `.copy()` tạo list ngoài mới; `==` so element và thấy bằng; `is` kiểm tra identity và thấy khác; phép gán index chỉ sửa list mới. Đó là kết quả bạn cần khi muốn chỉnh bản nháp mà giữ dữ liệu nguồn.

## Một lỗi cú pháp gọi method dễ bỏ sót

Viết `.copy` mà không có `()` lấy method object, chưa gọi nó:

```python
original = ["red"]
copied = original.copy
copied.append("blue")
```

```text
AttributeError: 'builtin_function_or_method' object has no attribute 'append'
```

Sửa thành `copied = original.copy()`. Sau đó `copied` mới là list. Đây là lỗi khác với `copied = original`: cách đó vẫn cho list, nhưng là cùng object. Và khác với `copied = original.append("blue")`: cách đó gán `None` vì `append` không trả list.

## Trường hợp biên

Copy list rỗng vẫn tạo list rỗng mới: nội dung bằng nhau nhưng identity khác nhau. Với element immutable như string, việc “chia sẻ element” trong shallow copy thường không gây vấn đề vì bạn không sửa string tại chỗ. Với inner list, mutation mới làm cả hai outer lists cùng thấy thay đổi. Nếu không chắc một operation sửa object hay gán lại name, nhìn phần bên trái dấu `=` và object nhận method call.

## Tạo bản nháp mà không sửa bản gốc

```python
original = ["pen", "book"]
draft = original.copy()
draft.append("bag")
print(original)
print(draft)
```

Hai output là `['pen', 'book']` và `['pen', 'book', 'bag']`. Hai list ngoài độc lập nên thêm một phần tử vào draft không thay original. Nếu viết draft = original, cả hai name cùng thấy bag.

### Bản sao một lớp vẫn có thể chia sẻ phần bên trong

```python
original = [["pen"]]
draft = original.copy()
draft[0].append("book")
print(original)
```

Output là `[['pen', 'book']]`. copy tạo list ngoài mới, nhưng ô đầu của hai list vẫn tham chiếu cùng list con. Sửa list con vì thế được nhìn thấy từ cả hai phía.

Trước khi chọn cách sao chép, hãy xác định bạn định thêm bớt phần tử của list ngoài hay sửa object bên trong. Đừng mặc định .copy() tạo một thế giới dữ liệu hoàn toàn độc lập. Ở Basic, vẽ hai lớp mũi tên là đủ để dự đoán các ví dụ này; Advanced sẽ mở rộng sang deep copy và những object có quy tắc sao chép phức tạp hơn.

## Tóm tắt

- Assignment thêm hoặc đổi reference; nó không copy object.
- `.copy()`, `[:]` và `list(original)` tạo outer list mới.
- Shallow copy giữ reference tới các element, kể cả inner list mutable.
- `is` so identity, `==` so nội dung theo quy tắc của list.
- Phải gọi `.copy()` với dấu ngoặc để nhận list mới.

Bài tiếp theo chuyển sang dict và set, nơi key và membership thay thế việc tìm theo index.
