---
schema_version: 1
title: "Python và các core data types"
description: "Tìm hiểu người tạo ra Python, object, built-in functions và những type bạn sẽ gặp từ đầu khóa."
id: python-basic-orientation
order: 1
status: published
estimated_minutes: 25
time_breakdown:
  reading: 25
  practice: 0
  quiz: 0
prerequisites: []
runtime_target: CPython 3.12
---

# Python và các core data types

Python được tạo ra bởi **Guido van Rossum**. Ông bắt đầu phát triển ngôn ngữ này vào cuối năm 1989 và lấy tên *Python* từ chương trình hài *Monty Python’s Flying Circus*.

Lúc ấy đã có C, C++ và nhiều ngôn ngữ lập trình khác. Về sau còn có Java, JavaScript và thêm nhiều lựa chọn nữa. Mỗi ngôn ngữ có quy tắc riêng để biểu diễn data. Với C hoặc C++, người viết chương trình thường phải lo nhiều hơn về cách data được tổ chức trong memory. Python đã cung cấp sẵn các type thông dụng, để ta có thể bắt đầu từ data mình muốn xử lý.

Trước khi viết một chương trình, hãy xem Python hiểu những value ta viết ra như thế nào.

## Điều bạn cần làm được

Bạn cần nhận ra đầu vào, bước xử lý và đầu ra của một chương trình nhỏ; biết cách học bằng dự đoán rồi đối chiếu khi chạy.

## Object và type

Nhìn vào hai value này:

```python
42
"hello"
```

Cả hai đều là **object**. Nhưng `42` là number, còn `"hello"` là text. Python ghi nhận sự khác biệt ấy bằng **type** của object. Type quyết định object hỗ trợ những operation nào.

Ta có thể hỏi Python bằng built-in function `type()`:

```python
>>> type(42)
<class 'int'>
>>> type("hello")
<class 'str'>
```

Kết quả cho biết `42` có type `int`, còn `"hello"` có type `str`. Python không yêu cầu khai báo type trước khi viết một value; nó theo dõi type của object khi chương trình chạy. Vì vậy, một phần quan trọng của việc học Python là nhận ra các type mà ngôn ngữ cung cấp sẵn.

Hãy giữ một mô hình nhỏ trong đầu. Ký tự trong chương trình tạo object; type của object quyết định operation nào hợp lệ. Cùng một người có thể viết các ký tự gần giống nhau nhưng khiến Python tạo object khác nhau:

```text
42       → int object → arithmetic
"42"     → str object → text operations
[42]     → list object → collection operations
```

Mũi tên không có nghĩa Python tự đổi `"42"` thành `42`. Nó cho thấy ba cách viết tạo ba object khác type. Sau này, khi bạn gặp một lỗi, câu hỏi đầu tiên sẽ là: Python đang có object nào, và type của nó cho phép operation bạn vừa yêu cầu không?

## Built-in functions đã có sẵn cho bạn

`type()` là một **built-in function**: bạn có thể gọi nó ngay mà chưa phải tự định nghĩa. Khi gọi function, ta viết tên rồi đặt thông tin cần đưa vào giữa dấu ngoặc tròn. Chẳng hạn, `type(42)` đưa object `42` cho `type()`.

Bạn sẽ gặp ba built-in functions ngay ở những bài đầu:

| Function | Nó làm gì? | Một lời gọi |
| --- | --- | --- |
| `type()` | Trả về type của object | `type("hello")` |
| `print()` | Hiển thị value | `print("hello")` |
| `len()` | Trả về số ký tự hoặc số element | `len("hello")` |

Thử nhìn kết quả của `len()` và `print()`:

```python
>>> len("hello")
5
>>> print("hello")
hello
```

Khi chỉ gõ `"hello"` ở dấu nhắc tương tác, Python hiển thị cách biểu diễn của string, gồm cả dấu nháy. Còn `print()` in nội dung string, nên dòng kết quả không có dấu nháy. `len()` không dùng cho mọi object: `len(42)` sẽ báo lỗi vì một integer không có độ dài theo nghĩa ấy. Built-in functions có sẵn, nhưng mỗi lời gọi vẫn phải phù hợp với type của object.

## Numbers: `int` và `float`

`int` là **integer**: number không có phần thập phân. `float` là number ở dạng **floating point**; Python dùng dấu chấm để viết phần thập phân.

```python
42       # int
-15      # int
42.0     # float
-15.75   # float
```

`42` và `42.0` có thể biểu thị cùng một lượng, nhưng Python tạo object thuộc hai type khác nhau. Một số giá trị thập phân không thể được lưu chính xác hoàn toàn bằng `float`; ta sẽ trở lại điều này khi học phép tính.

## Strings: `str`

**String** là một sequence các ký tự, có type `str`. Dấu nháy đơn hoặc dấu nháy kép cho Python biết ta đang viết string:

```python
"hello"
'Python'
"42"
```

Dấu nháy tạo ra khác biệt: `42` là `int`, còn `"42"` là `str` gồm hai ký tự. Python không tự coi string là number chỉ vì nội dung của nó trông giống chữ số. `""` là **empty string**; nó không chứa ký tự nào nhưng vẫn có type `str`.

## Lists và tuples

Một **list** chứa nhiều element theo thứ tự và được viết trong dấu ngoặc vuông:

```python
["red", "green", "blue"]
```

List giữ các value trùng nhau nếu chúng xuất hiện nhiều lần. Nó cũng là một **mutable type**: sau khi tạo list, ta có thể thay đổi các element bên trong.

Một **tuple** cũng chứa element theo thứ tự, thường được viết với dấu ngoặc tròn:

```python
("red", "green", "blue")
```

Tuple vẫn cho phép value trùng, nhưng nó **immutable**: ta không thể thay riêng một element sau khi tuple được tạo. Vì thế, list và tuple không phải hai cách viết của cùng một type.

## Dictionaries và sets

**Dictionary**, hay `dict`, chứa các cặp **key–value**:

```python
{"first": "red", "second": "blue"}
```

Trong cặp `"first": "red"`, `"first"` là key và `"red"` là value. Dict là một **mapping**: mỗi key liên kết với một value. Các key trong cùng một dict phải là duy nhất. Dict là mutable, nên các cặp bên trong có thể thay đổi.

**Set** là một collection không giữ element trùng nhau:

```python
{"red", "green", "blue"}
```

Set không cung cấp position để đọc element bằng index như list hoặc tuple. Cả dict và set đều có thể dùng dấu ngoặc nhọn, nhưng dict có dấu `:` giữa key và value. Riêng `{}` tạo **empty dict**; để tạo **empty set**, ta viết `set()`.

## Boolean, `None` và file objects

`bool` có đúng hai value: `True` và `False`. Chúng là **truth values**; chữ cái đầu phải viết hoa.

`None` là một value đặc biệt biểu thị **không có value**. Type của nó là `NoneType`. Nó khác number `0`, empty string `""` và `False`: đó là những value thuộc các type khác nhau.

Khi Python mở một file, nó trả về một **file object** để chương trình làm việc với file đang mở. File object không phải filename và cũng không phải toàn bộ nội dung file. Built-in function `open()` tạo ra kết nối ấy; cách đọc, ghi và đóng file sẽ được học sau.

## Nhìn lại toàn bộ bản đồ

| Type | Cách viết mẫu | Điều cần nhớ |
| --- | --- | --- |
| `int` | `42` | Integer, không có phần thập phân |
| `float` | `42.5` | Floating point number |
| `str` | `"hello"` | Sequence các ký tự |
| `list` | `["red", "blue"]` | Có thứ tự, mutable |
| `tuple` | `("red", "blue")` | Có thứ tự, immutable |
| `dict` | `{"first": "red"}` | Gồm các cặp key–value |
| `set` | `{"red", "blue"}` | Không giữ element trùng |
| `bool` | `True` | Chỉ có `True` và `False` |
| `NoneType` | `None` | Biểu thị không có value |
| File object | Được trả về khi mở file | Dùng để làm việc với file đang mở |

## Học bằng một vòng dự đoán, chạy và giải thích

Hãy bắt đầu với một yêu cầu nhỏ: cửa hàng bán hai món, mỗi món giá 15. Chương trình cần tính số tiền và hiển thị kết quả.

```python
print(2 * 15)
```

Output là `30`. Hai số là dữ liệu đầu vào đang được viết trực tiếp trong source; dấu nhân là bước xử lý; print tạo đầu ra. Nếu đổi 2 thành 3, bạn nên dự đoán 45 trước khi bấm chạy. Sau đó giải thích thay đổi nào trong code làm kết quả đổi.

### Đọc hiểu khác với nhớ mặt ví dụ

Khi một ví dụ đã chạy, hãy thay đúng một yếu tố: số lượng, giá hoặc operation. Thay nhiều thứ cùng lúc khiến bạn khó biết nguyên nhân nếu output khác dự đoán. Khi có lỗi, giữ lại thông báo và xem dòng nào gây lỗi; đừng xóa cả chương trình để thử một phiên bản khác không liên quan.

Bạn chưa cần viết chương trình bán hàng đầy đủ. Mục tiêu ban đầu là theo được dữ liệu qua từng biểu thức và giải thích một kết quả nhỏ. Các bài sau lần lượt thêm names, collections, điều kiện, vòng lặp và functions để mở rộng đúng mô hình đầu vào–xử lý–đầu ra này.

## Điều cần nhớ trước khi viết nhiều code

- Python được Guido van Rossum tạo ra; nó cung cấp sẵn nhiều type để biểu diễn data.
- Mỗi value bạn viết tạo một object có type, và type quyết định các operation hợp lệ.
- `type()`, `print()` và `len()` là built-in functions; có sẵn không có nghĩa dùng được trên mọi object.
- Numbers, strings, collections, `bool`, `None` và file objects phục vụ các dạng data khác nhau.
- Dấu nháy, dấu ngoặc và dấu `:` có thể đổi type của object dù nội dung nhìn gần giống.

Bây giờ, khi nhìn một value, bạn đã có câu hỏi đầu tiên để hỏi Python: object này có type gì? Bài tiếp theo cho bạn tự đọc vài value gần giống nhau và kiểm tra dự đoán bằng `type()`.
