---
schema_version: 1
title: "Chuỗi và f-string"
description: "Làm sạch chữ ở hai đầu chuỗi và chèn giá trị vào thông báo."
id: python-basic-strings
order: 6
status: published
estimated_minutes: 35
time_breakdown:
  reading: 19
  practice: 12
  quiz: 4
prerequisites: ["python-basic-numbers"]
runtime_target: CPython 3.12
---

# Chuỗi và f-string

String là một sequence ký tự có type `str`. Các ký tự có vị trí: Python đếm từ `0`, nên trong `"Python"`, ký tự ở index `0` là `"P"`. Dấu ngoặc vuông đọc một vị trí hoặc một **slice**. Với slice, điểm dừng không được lấy vào kết quả.

Một dòng tên lấy từ danh sách có thể có space ở hai đầu, còn thông báo bạn muốn in lại cần tên gọn gàng. Nếu sửa từng ký tự bằng tay, bạn phải biết trước tên dài bao nhiêu và space nằm ở đâu. String có sẵn các operation để đọc phần mình cần, tạo một bản sạch rồi đặt value vào câu thông báo. Điều quan trọng là phân biệt operation nào **đọc** string, operation nào **trả string mới**, và name nào đang giữ kết quả.

## Điều bạn cần làm được

Bạn cần tạo text từ value mà không nhầm định dạng hiển thị với thay đổi dữ liệu gốc và xử lý đúng khoảng trắng ở đầu vào.

## Mô hình một sequence không sửa tại chỗ

Hãy hình dung string như các ký tự có vị trí cố định. `"Maya"` có bốn vị trí `0`, `1`, `2`, `3`; index âm đếm từ cuối. Một lời gọi `strip()` tạo object kết quả mới, không tẩy ký tự trong object cũ:

```text
"  Maya  " (raw) ──strip()──→ "Maya" (clean)
 index:                    0 1 2 3
```

**Immutable** nghĩa là không thay riêng một ký tự trên object string đã tạo. Nó không cấm bạn gắn lại name `raw` với một string mới. Đó vẫn là rebinding đã học ở bài trước. Nếu bạn cần giữ cả bản gốc lẫn bản sạch để so sánh, hãy dùng hai name.

Ba cú pháp cần nhớ có mục đích khác nhau: `text[index]` lấy một ký tự; `text[start:stop]` lấy một đoạn và bỏ `stop`; `text.strip()` gọi method trên string để trả về bản bỏ whitespace hai đầu. Chữ `f` trước dấu nháy ở `f"...{value}..."` tạo một string mới bằng cách chèn expression trong `{}`. Không cú pháp nào trong bốn dạng ấy sửa string gốc.

```python
word = "Python"
print(word[0])
print(word[1:4])
```

```text
P
yth
```

String là **immutable**. Một method như `strip()` không sửa string gốc; nó trả về string mới đã bỏ whitespace ở hai đầu. Nếu cần value mới, hãy giữ kết quả trả về.

```python
name = "  Maya  "
clean = name.strip()
print(repr(name))
print(repr(clean))
```

```text
'  Maya  '
'Maya'
```

`repr()` làm khoảng trắng hiện rõ hơn bằng cách hiển thị dấu nháy. Đừng nhầm việc một method **trả về** string mới với việc nó **thay đổi** object cũ.

Theo dõi chương trình từ trên xuống: dòng đầu tạo object có tám ký tự, trong đó bốn ký tự là space ở hai đầu. `strip()` trả object bốn ký tự và `clean` nhận nó. `name` vẫn tham chiếu bản tám ký tự, nên hai lời gọi `repr()` hiển thị khác nhau. `repr()` chỉ giúp bạn *nhìn thấy* whitespace; nó cũng không sửa string.

## Index và slice đọc một sequence

`word[-1]` đọc ký tự cuối. Index âm đếm từ phải sang trái, nhưng `-1` vẫn chọn một ký tự, không phải một slice. Với `"Python"`, `word[-2]` sẽ đọc `"o"`; index âm giúp đọc từ cuối mà không cần biết trước `len(word)`. Nếu index vượt ra ngoài string, Python báo `IndexError`. Với empty string `""`, không có ký tự nào ở index `0` hoặc `-1`.

Slice dùng dạng `word[start:stop]`. Nó lấy từ `start` tới ngay trước `stop`, vì vậy độ dài của `word[1:4]` là ba ký tự. Có thể bỏ `start` để bắt đầu từ đầu hoặc bỏ `stop` để lấy tới cuối. Slice rỗng, chẳng hạn khi hai mốc bằng nhau, trả về empty string. Khác với đọc một index vượt biên, slice vượt biên thường được giới hạn ở đầu hoặc cuối sequence; điều này hữu ích nhưng cũng có thể che một mốc tính sai, nên vẫn cần kiểm tra dự đoán.

`strip()` mặc định bỏ whitespace ở hai đầu, gồm space và newline, chứ không bỏ whitespace nằm giữa các từ. `"  Ada Lovelace  ".strip()` giữ khoảng trắng giữa `Ada` và `Lovelace`. Khi đọc text nhập vào, sự phân biệt này quyết định bạn có vô tình thay đổi nội dung ở giữa hay không.

Thử đổi dữ liệu thành tên có hai từ và dùng thêm `upper()` trên bản sạch. Mỗi dòng dưới cho thấy một string kết quả khác, còn `title` gốc vẫn giữ space ở đầu và cuối:

```python
title = "  Ada Lovelace  "
print(repr(title.strip()))
print(repr(title.strip().upper()))
print(repr(title[-1]))
```

```text
'Ada Lovelace'
'ADA LOVELACE'
' '
```

Lời gọi `title[-1]` đọc ký tự cuối của bản gốc, là một space. `repr()` làm nó hiện thành `' '`. `upper()` chỉ đổi chữ hoa trong string mới mà `strip()` vừa trả; không có assignment nào chuyển `title` sang kết quả ấy.

## Đưa value vào text

Một **f-string** bắt đầu bằng chữ `f` trước dấu nháy. Python đánh giá expression trong `{}` rồi đưa kết quả vào string:

```python
name = "Maya"
score = 15
print(f"{name}: {score}")
```

```text
Maya: 15
```

Trong ví dụ, Python đọc object của `name` và `score` tại thời điểm f-string được tạo. Nó biến value số thành text để đặt vào string kết quả `"Maya: 15"`, rồi `print()` hiển thị string ấy. Dấu hai chấm và space nằm ngoài `{}` là ký tự cố định, còn phần trong ngoặc nhọn thay đổi theo value. Nếu đổi `score` trước khi tạo f-string, thông báo sẽ mang value mới; một string đã tạo trước đó không tự cập nhật.

Một chương trình đầy đủ có thể kết hợp các operation vừa học mà không cần sửa string tại chỗ:

```python
raw = "  Maya  "
clean = raw.strip()
first = clean[0]
message = f"{first}: {clean}"
print(message)
```

```text
M: Maya
```

Sau dòng hai, `raw` và `clean` trỏ tới hai string khác nhau. Dòng ba đọc ký tự đầu của bản sạch; dòng bốn tạo một string mới bằng f-string. Dòng cuối chỉ hiển thị `message`. Nếu `raw` chỉ gồm whitespace, `clean` sẽ rỗng và `clean[0]` gây `IndexError`; vì vậy hãy hiểu giới hạn của chương trình mẫu, không xem nó là lời giải cho mọi input.

Bài thực hành kết hợp `strip()` và f-string. Hãy giữ name đã làm sạch trước khi tạo dòng output; nếu chỉ gọi `name.strip()` rồi bỏ kết quả, whitespace ban đầu vẫn còn trong `name`.

## f-string là expression tạo string

Phần trong `{}` không nhất thiết chỉ là một name: `f"{score + 1}"` tính `score + 1` rồi chèn kết quả. Phần ngoài dấu ngoặc nhọn vẫn là text nguyên dạng. Nếu bỏ chữ `f`, `{name}` chỉ là các ký tự bình thường và không được thay bằng value. Một f-string tạo **string mới**; nó không thay đổi object mà `name` hoặc `score` tham chiếu.

## Ba lỗi thường gặp

Đọc một index không tồn tại gây lỗi thay vì trả empty string:

```python
print("Maya"[9])
```

```text
IndexError: string index out of range
```

`"Maya"` chỉ có index `0` đến `3`. Sửa thành `print("Maya"[3])` để lấy `a`, hoặc dùng slice `"Maya"[9:]` nếu bạn thật sự muốn một đoạn có thể rỗng. Index đơn và slice có quy tắc vượt biên khác nhau.

Cố gán vào một ký tự của string sẽ gặp tính immutable:

```python
name = "Maya"
name[0] = "L"
```

```text
TypeError: 'str' object does not support item assignment
```

Muốn tên bắt đầu bằng `L`, tạo string mới: `name = "L" + name[1:]`. Phép cộng nối hai strings, còn `name = ...` gắn lại name với kết quả. Object `"Maya"` ban đầu không bị sửa.

Bỏ chữ `f` không tạo exception, nhưng tạo output sai ý định:

```python
name = "Maya"
print("{name}")
```

```text
{name}
```

Sửa thành `print(f"{name}")` để Python đánh giá `name` trong ngoặc nhọn. Khi thấy `{name}` nguyên vẹn trong output, hãy kiểm tra chữ `f` trước dấu nháy trước khi nghi ngờ value của name.

## Trường hợp biên và giới hạn

Empty string `""` có độ dài `0` và slice của nó vẫn là string rỗng, nhưng bất kỳ index đơn nào cũng gây `IndexError`. `strip()` trên `""` cũng trả string rỗng. Whitespace ở giữa hai từ không bị `strip()` xóa; nếu bạn muốn thay đổi phần giữa, cần operation khác và phải nói rõ quy tắc mong muốn. Với string rất dài, mỗi lần `strip()` hay nối string tạo kết quả mới; tránh tưởng rằng các lời gọi lặp lại miễn phí.

## Tạo một nhãn mà vẫn giữ số để tính

```python
product = "  Notebook  "
price = 12.5
label = f"{product.strip()}: {price:.2f}"
print(label)
print(price * 2)
```

Output là `Notebook: 12.50` rồi `25.0`. strip tạo string không có khoảng trắng hai đầu cho nhãn; nó không sửa product tại chỗ. Phần :.2f điều khiển cách price được biểu diễn trong string, không đổi price thành một số khác để tính toán.

### Tách ba quyết định về văn bản

Một tên sản phẩm có thể cần giữ cách viết để hiển thị, nhưng cần một bản chuẩn hóa để tìm kiếm. Hãy giữ bản gốc nếu người dùng còn cần nhìn thấy nó, rồi tạo kết quả xử lý riêng. Không tự lower mọi tên chỉ vì thao tác đó thuận tiện.

String rỗng có length bằng 0; string chỉ chứa khoảng trắng có length lớn hơn 0 nhưng có thể thành rỗng sau strip. Nếu quy tắc không cho phép tên trống, cần kiểm tra đúng phiên bản đã chuẩn hóa.

Thử product bằng "Notebook", " Notebook " và "   ". Ba trường hợp giúp bạn phân biệt text có khoảng trắng trang trí với đầu vào thực sự thiếu nội dung.

## Giữ lại trước khi học input

- Index đọc một ký tự; slice đọc một đoạn và bỏ điểm dừng.
- `strip()` trả string mới đã bỏ whitespace hai đầu; string gốc immutable.
- `repr()` giúp nhìn thấy space và dấu nháy khi kiểm tra kết quả.
- F-string đánh giá expression trong `{}` để tạo string mới; thiếu `f` thì ngoặc nhọn chỉ là text.
- Empty string không có ký tự để đọc bằng index, dù slice rỗng vẫn hợp lệ.

Bài sau đưa text từ người dùng vào chương trình. Vì input luôn bắt đầu là string, bạn sẽ cần phân biệt khi nào giữ nguyên text và khi nào chuyển nó thành number.
