---
schema_version: 1
title: "Văn bản, bytes và UTF-8"
description: "Chuyển văn bản sang byte và xử lý byte UTF-8 sai."
id: python-advanced-text-bytes
order: 13
status: published
estimated_minutes: 33
time_breakdown:
  reading: 15
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-context-managers"]
runtime_target: CPython 3.12
---

# Văn bản, bytes và UTF-8

## Điều bạn cần làm được

Bạn cần xác định ranh giới encode/decode và phân biệt số ký tự Unicode với số bytes trong một encoding cụ thể.

## Ký tự và byte không phải cùng một thứ

Một `str` là text: Python làm việc với các ký tự của nó. Một `bytes` là dãy các giá trị byte từ 0 đến 255. Khi text cần đi qua file hoặc một giao diện nhận byte, ta phải chọn một **encoding** để biến string thành bytes. Khi nhận bytes, ta cần biết encoding đã dùng để **decode** chúng trở lại text.

UTF-8 là một encoding phổ biến. Đừng mặc định một ký tự tương ứng một byte: nhiều ký tự cần nhiều byte trong UTF-8. Cũng đừng gọi `str(bytes_value)` để giải mã; thao tác ấy tạo biểu diễn của object bytes, không diễn giải nội dung theo encoding.

## Hai hướng chuyển đổi

```python
text = "café"
raw = text.encode("utf-8")
print(raw.hex())
print(raw.decode("utf-8"))
```

```text
636166c3a9
café
```

`encode` đi từ `str` sang `bytes`; `decode` đi từ `bytes` về `str`. Hex string cho thấy ký tự cuối dùng nhiều hơn một byte. Nếu dùng sai encoding hoặc gặp chuỗi byte không hợp lệ, `decode` có thể raise `UnicodeDecodeError`.

## Encoding là một quyết định ở ranh giới

Một string trong Python là text, còn file nhị phân hoặc socket chuyển các byte. Để chuyển qua ranh giới ấy, hai bên phải thống nhất encoding. `text.encode("utf-8")` không chỉ “đổi type”; nó chọn quy tắc biểu diễn các ký tự thành byte. `raw.decode("utf-8")` áp dụng quy tắc ngược. Nếu một bên encode bằng một encoding và bên kia decode bằng encoding khác, kết quả có thể sai dù code không raise exception. Vì vậy encoding là một phần của contract dữ liệu, giống format của file.

Trong ví dụ, ba ký tự đầu của `"café"` có byte tương ứng với ASCII, còn ký tự cuối được biểu diễn bằng hai byte `c3 a9` trong UTF-8. `len(text)` và `len(raw)` vì thế không nhất thiết bằng nhau. Khi giới hạn độ dài của một field, hãy hỏi giới hạn đó tính theo character hay byte của format lưu trữ. API nhận tối đa 20 byte không thể được kiểm tra chỉ bằng `len()` trên `str` rồi mặc định mỗi ký tự là một byte.

## Giữ ranh giới rõ ràng

Trong code xử lý text, hãy giữ dữ liệu là `str` càng lâu càng hợp lý. Chuyển sang `bytes` tại ranh giới thực sự yêu cầu bytes, rồi decode ngay khi nhận bytes từ ranh giới ấy. Một lỗi hay gặp là trộn `str` và `bytes` như thể chúng cùng type; Python không đoán encoding giúp ta.

Khi đọc một file text, truyền encoding rõ ràng cho `open()` giúp kết quả ổn định giữa các máy. Với bytes không giải mã được, chương trình phải quyết định báo lỗi, thay thế ký tự lỗi hoặc bỏ dữ liệu. Quyết định đó thuộc yêu cầu xử lý data, không nên được giấu trong một phép chuyển đổi mơ hồ.

## Decode lỗi nên làm gì?

Một chuỗi byte không hợp lệ theo UTF-8 sẽ làm `decode` raise `UnicodeDecodeError` theo mặc định. Đây là hành vi tốt khi dữ liệu phải chính xác, vì nó chỉ ra ranh giới đang nhận input sai. `errors="replace"` chèn ký tự thay thế vào chỗ không giải mã được; `errors="ignore"` bỏ byte lỗi. Hai lựa chọn ấy có thể hữu ích khi hiển thị dữ liệu không tin cậy, nhưng có thể làm mất thông tin. Với tên, mã định danh hoặc dữ liệu cần đối chiếu chính xác, im lặng bỏ byte là quyết định nguy hiểm.

Cũng cần phân biệt lỗi decode với lỗi hiển thị. Một `str` đã decode đúng vẫn có thể trông lạ nếu font không có glyph hoặc terminal cấu hình sai. Đổi encoding bừa ở nhiều bước thường làm vấn đề khó tìm hơn. Hãy kiểm tra byte nguồn, encoding được khai báo, rồi mới kiểm tra nơi hiển thị.

## Giữ type nhất quán trong pipeline

`b"hello"` là bytes; `"hello"` là str. Chúng trông gần giống khi in ra, nhưng không được nối trực tiếp bằng `+`. Một function xử lý nội dung nên có contract rõ: nhận text đã decode hay nhận raw bytes? Nếu nhận text, hãy decode một lần ở ranh giới file/network. Nếu xử lý binary protocol, giữ bytes và chỉ decode những field thật sự là text. Trộn hai tầng làm mỗi function phải đoán lại encoding.

Tự kiểm tra: `text` là `str` dài bốn character, còn `raw` là `bytes` dài năm byte trong ví dụ. `str(raw)` không trả lại `"café"` vì nó tạo representation của bytes object; phải dùng `raw.decode("utf-8")` để diễn giải byte thành text.
## Biến thể: đếm byte và chọn cách xử lý byte lỗi

Giới hạn theo character khác giới hạn theo byte. Với dữ liệu không giải mã được, `errors="replace"` giữ vị trí lỗi bằng ký tự thay thế:

```python
text = "café"
raw = text.encode("utf-8")
print(len(text), len(raw))
print(b"A\xffB".decode("utf-8", errors="replace"))
```

```text
4 5
A�B
```

`é` dùng hai byte UTF-8 nên số byte lớn hơn số character. Byte `ff` không hợp lệ theo UTF-8, được thay bằng `�`. Cách này hữu ích khi mục tiêu là hiển thị phần đọc được; với identifier cần chính xác, thay ký tự có thể làm mất thông tin quan trọng.

## Ba lỗi ở ranh giới text và bytes

**Nối `str` trực tiếp với `bytes`.** Python không tự chọn encoding cho bạn:

```python
text = "Hello "
raw = b"Maya"
print(text + raw)
```

```text
TypeError: can only concatenate str (not "bytes") to str
```

Nếu `raw` là UTF-8 text, sửa thành `text + raw.decode("utf-8")`. Nếu output phải là bytes, encode `text` trước rồi nối hai bytes objects. Chọn một type thống nhất ở ranh giới.

**Decode byte sai theo UTF-8.** Mode mặc định là báo lỗi để data không bị sửa im lặng:

```python
raw = b"A\xffB"
print(raw.decode("utf-8"))
```

```text
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 1
```

Nếu nguồn thật không phải UTF-8, dùng encoding đúng của nguồn. Nếu chỉ cần hiển thị phần có thể đọc, chọn `errors="replace"` có chủ ý. `errors="ignore"` bỏ byte lỗi và có thể làm hai identifier khác nhau trông giống nhau.

**Dùng `str(raw)` để “decode”.** Lời gọi này tạo representation của bytes object:

```python
raw = "café".encode("utf-8")
print(str(raw))
print(raw.decode("utf-8"))
```

```text
b'caf\xc3\xa9'
café
```

Sửa bằng `.decode("utf-8")` nếu cần text. Representation `b'...'` giúp debug các byte, nhưng nó không phải nội dung text ban đầu.

## Trường hợp biên và giới hạn

String rỗng encode thành `b""`; bytes rỗng decode thành `""`. ASCII nằm trong UTF-8 nên `"A"` có một byte, còn nhiều ký tự khác cần nhiều byte. `len(str)` đếm code points Python đang giữ, chưa chắc trùng cách người đọc đếm “ký tự nhìn thấy” với dấu kết hợp. Một API giới hạn theo byte phải đo `len(text.encode("utf-8"))`, không chỉ `len(text)`. Khi lỗi hiển thị, phân biệt byte nguồn, bước decode và font/terminal; đổi encoding bừa có thể làm data sai thêm.

## Một ký tự có thể cần nhiều bytes

```python
text = "café"
payload = text.encode("utf-8")
print(len(text), len(payload))
print(payload.decode("utf-8") == text)
```

Output là `4 5` rồi True. String chứa Unicode code points; bytes chứa các số byte. Chữ é trong ví dụ cần hai bytes ở UTF-8, nên độ dài byte không bằng độ dài string.

### Không cắt bytes như cắt text tùy ý

Cắt payload giữa các bytes của một ký tự rồi decode có thể gây UnicodeDecodeError. Với dữ liệu nhận từng chunk từ network, cần giữ phần chuỗi byte chưa đủ hoặc dùng incremental decoder; ranh giới chunk không bảo đảm trùng ranh giới ký tự.

Chọn errors="ignore" có thể làm chương trình chạy tiếp bằng cách bỏ dữ liệu không giải mã được. Điều đó không phải một cách xác nhận dữ liệu đúng. Nếu dùng chính sách thay thế hoặc bỏ qua, cần nói rõ chỗ nào được phép mất thông tin.

Ngay cả len(str) cũng không luôn là số ký tự người dùng nhìn thấy: dấu kết hợp và một số emoji có thể gồm nhiều code points. Hãy chọn đơn vị đo theo yêu cầu: bytes cho giao thức, code points cho một số thao tác Python, hoặc cụm ký tự hiển thị cho giao diện người dùng.

## Tóm tắt

- `encode` đổi `str` thành `bytes` theo encoding đã chọn.
- `decode` đổi `bytes` thành `str` theo cùng encoding.
- Số character và số byte UTF-8 có thể khác nhau.
- Không nối trực tiếp `str` với `bytes` và không dùng `str(raw)` để decode.
- Chọn cách xử lý byte lỗi theo yêu cầu giữ dữ liệu chính xác hay hiển thị.

Bài tiếp theo dùng closure và decorator để gắn behavior quanh lời gọi function mà vẫn giữ rõ state được lưu ở đâu.
