---
schema_version: 1
title: "Nhận diện type qua cách viết value"
description: "Phân biệt những value trông gần giống nhau và kiểm tra type bằng type()."
id: python-basic-core-types
order: 2
status: published
estimated_minutes: 28
time_breakdown:
  reading: 19
  practice: 5
  quiz: 4
prerequisites: ["python-basic-orientation"]
runtime_target: CPython 3.12
---

# Nhận diện type qua cách viết value

Ở bài trước, bạn đã có bản đồ các core data types. Giờ hãy nhìn kỹ cách Python đọc một value. Chỉ cần thay dấu nháy hoặc dấu ngoặc, ta có thể tạo một object thuộc type khác.

Giả sử một tờ ghi chép có số lượng vé `18` và một nhãn in trên vé cũng viết là `"18"`. Mắt người đọc thấy cùng hai chữ số; Python thì cần biết đâu là number để tính toán, đâu là text để hiển thị nguyên dạng. Nếu chỉ nhìn dòng chữ được in ra màn hình, bạn dễ bỏ sót sự khác biệt này. Cách chắc chắn hơn là đọc cú pháp tạo value rồi kiểm tra type của object.

## Điều bạn cần làm được

Bạn cần dự đoán type của một value từ cách viết và dùng type ấy để giải thích một operation được phép hay gây lỗi.

## Từ ký tự nguồn đến object

Một **literal** là cách viết trực tiếp một value trong chương trình, như `18`, `"18"` hoặc `[18]`. Python đọc những ký tự ấy, tạo **object** mang value và gắn **type** cho object. Bạn có thể hình dung dòng đi như sau:

```text
source → literal → object/type → operation
 "18"  →  str object       → len("18")
  18   →  int object       → 18 + 1
```

Mô hình này giải thích vì sao `type()` không làm value biến thành type khác. Nó chỉ cho bạn biết type của object đã được tạo. Muốn chuyển một string gồm chữ số thành number là một operation riêng, học sau. Trước mắt, hãy luyện nhận ra object được tạo *trước* khi hỏi nó có thể làm gì.

## Cú pháp tạo value là một lời cam kết

Khi đọc một literal, Python không hỏi người viết định dùng nó cho việc gì. Nó dựa vào ký tự trong source code để tạo object. `5` và `5.0` có thể so sánh bằng nhau về mặt số học, nhưng object đầu thuộc `int`, object sau thuộc `float`. Còn `"5"` là `str`: ký tự `5` nằm giữa dấu nháy không tham gia phép cộng số học cho tới khi có một bước conversion rõ ràng. Vì vậy, hãy tách hai câu hỏi: *value này được viết thế nào?* và *sau đó chương trình muốn làm gì với nó?*

Một object có thể đổi cách hiển thị mà không đổi type. `print("5")` và `print(5)` đều đưa ra ký tự 5 trên màn hình. Chỉ nhìn output ấy, bạn chưa thể biết object ban đầu là string hay integer. `type()` trả lời câu hỏi về object; `print()` chỉ tạo cách trình bày cho người đọc. Khi cần kiểm tra, hãy giữ hai công việc này riêng biệt.

## Dấu nháy thay đổi type

Trước khi nhìn kết quả, thử đoán `type()` sẽ trả về gì cho từng dòng:

```python
>>> type(42)
<class 'int'>
>>> type("42")
<class 'str'>
>>> type(42.0)
<class 'float'>
```

`42` là integer. Dấu nháy biến `"42"` thành string; dấu chấm trong `42.0` tạo floating-point number. Python không đoán ý định của bạn từ hình dáng các ký tự bên trong string. Nó đọc cú pháp bạn thực sự viết.

## Dấu ngoặc cũng quan trọng

Cùng hai string có thể nằm trong những collection khác nhau:

```python
>>> type(["red", "blue"])
<class 'list'>
>>> type(("red", "blue"))
<class 'tuple'>
>>> type({"red", "blue"})
<class 'set'>
>>> type({"first": "red", "second": "blue"})
<class 'dict'>
```

Dấu `[]` tạo list. Cặp value ngăn bằng dấu phẩy trong `()` tạo tuple. Dấu `{}` với các element riêng lẻ tạo set; thêm cặp key–value có dấu `:` thì Python tạo dict.

Với collection rỗng, đừng suy đoán từ dấu ngoặc nhọn:

```python
>>> type({})
<class 'dict'>
>>> type(set())
<class 'set'>
```

## Dấu phẩy tạo tuple

Với một element, `(7)` chỉ là expression `7` được đặt trong ngoặc để nhóm; type vẫn là `int`. Tuple một element cần dấu phẩy: `(7,)`. Tương tự, `()` là empty tuple, còn `[]` là empty list. Các dấu ngoặc trông gần giống nhau nhưng Python không suy ra type từ nội dung bên trong. Cách viết cú pháp là yếu tố quyết định.

Các dấu ngoặc nhọn có một ngoại lệ dễ quên. `{}` là empty dict, vì Python đã dành cách viết đó cho mapping. Empty set phải được tạo bằng `set()`. Khi một collection đã có element, dấu `:` phân biệt cặp key–value của dict với element của set. So sánh `{"red"}` với `{"color": "red"}`: expression đầu là set có một string; expression sau là dict có một key và một value.

## Những value đặc biệt

`True`, `False` và `None` không cần dấu nháy. Chúng là những value mà Python đã định nghĩa:

```python
>>> type(True)
<class 'bool'>
>>> type(None)
<class 'NoneType'>
>>> type("True")
<class 'str'>
```

`"True"` có dấu nháy nên vẫn là string. Đây là một thói quen đọc code đáng luyện: nhìn cả dấu bao quanh value, không chỉ đọc chữ ở giữa.

## Một chương trình nhỏ đọc từ trên xuống

Trong interactive prompt, bạn đã thấy `type()` trả một type object. Trong script, `print()` có thể hiển thị kết quả đó. Chạy năm dòng sau theo đúng thứ tự:

```python
print(type(18))
print(type("18"))
print(type([18, 20]))
print(type((18, 20)))
print(type(None))
```

```text
<class 'int'>
<class 'str'>
<class 'list'>
<class 'tuple'>
<class 'NoneType'>
```

Ở dòng đầu, Python tạo integer object `18`, đưa nó vào `type()`, rồi đưa type nhận được vào `print()`. Dòng thứ hai khác ở đúng dấu nháy nên kết quả là `str`. Dòng ba và bốn cùng chứa hai numbers, nhưng dấu ngoặc chọn hai collection khác nhau. Dòng cuối cho thấy `None` cũng là một object, không phải một khoảng trống trong source code. Khi đọc code lồng các lời gọi, hãy đi từ cặp ngoặc trong cùng ra ngoài: tạo value, hỏi type, rồi hiển thị.

Một vài thay đổi nhỏ đủ làm kết quả đổi. Hãy đoán trước khi đọc khối kết quả:

```python
print(type(18.0))
print(type((18)))
print(type((18,)))
print(type({"color": "blue"}))
print(type({"blue", "green"}))
print(type(set()))
```

```text
<class 'float'>
<class 'int'>
<class 'tuple'>
<class 'dict'>
<class 'set'>
<class 'set'>
```

Thêm `.0` đổi integer literal thành float literal. Thêm dấu phẩy bên trong ngoặc tròn mới tạo tuple một element. Trong dấu ngoặc nhọn, dấu `:` báo cặp key–value của dict; không có dấu ấy, các element tạo set. `set()` là lời gọi constructor dựng empty set, vì cặp `{}` đã được dành cho empty dict. Đây là biến thể của *cú pháp tạo object*, chưa phải thay đổi cách `print()` hoạt động.

## Ba lỗi dễ gặp khi tự kiểm tra

Lỗi thứ nhất là quên đóng dấu nháy. Dòng dưới không tạo được string, nên Python dừng trước khi gọi `type()`:

```python
print(type("red))
```

```text
SyntaxError: unterminated string literal (detected at line 1)
```

Viết lại `print(type("red"))`: hai dấu nháy bao trọn text, và `type()` trả `str`. Một dấu ngoặc đóng không thể thay cho dấu nháy đóng.

Lỗi thứ hai là bỏ dấu nháy hoàn toàn:

```python
print(type(red))
```

```text
NameError: name 'red' is not defined
```

Không có dấu nháy, `red` được đọc như một *name* mà chương trình chưa tạo. Bài sau sẽ học name. Nếu bạn muốn text, sửa thành `print(type("red"))`. Lỗi này khác lỗi thứ nhất: code có cú pháp hợp lệ, nhưng Python không tìm được object mà name `red` phải tham chiếu.

Lỗi thứ ba là nghĩ built-in function nào cũng dùng được với mọi type:

```python
print(len(18))
```

```text
TypeError: object of type 'int' has no len()
```

`len()` cần object có độ dài như string hoặc list; integer `18` không có số ký tự theo nghĩa đó. Sửa thành `print(len("18"))` nếu bạn muốn đếm hai ký tự của string. Nếu bạn muốn làm toán với 18, hãy giữ nó là `int` và chọn operation số học. Đọc type trước sẽ giúp bạn phân biệt hai mục tiêu.

## Cùng chữ số 12, hai kiểu hành vi

```python
print(12 + 3)
print("12" + "3")
print(type(12).__name__)
print(type("12").__name__)
```

Output lần lượt là `15`, `123`, `int`, `str`. Dấu nháy khiến Python tạo text thay vì một số để cộng. Cùng ký hiệu + nhưng hai operand kiểu số làm phép cộng, còn hai string làm phép nối.

Nếu viết `12 + "3"`, Python không tự quyết định bạn muốn 15 hay "123". Nó báo TypeError. Đây là thông tin hữu ích: trước khi sửa dấu +, hãy xác định chương trình cần tính số hay ghép văn bản.

### Không chọn type theo vẻ ngoài trên màn hình

print của số 12 và string "12" có thể trông giống nhau. Muốn biết hành vi, phải xem value được tạo thế nào hoặc kiểm tra type. Giá trị False, số 0 và None cũng có ý nghĩa riêng dù sau này có thể cùng được xem là falsy trong điều kiện.

Hãy đặt câu hỏi “value này hỗ trợ operation nào?” thay vì chỉ hỏi “trông nó giống gì?”. Cách suy nghĩ đó sẽ tiếp tục hữu ích khi gặp list, dict và các type do chính bạn định nghĩa.

## Những điều cần giữ lại

- Cách viết literal quyết định object được tạo, rồi type quyết định operation hợp lệ.
- `type(value)` kiểm tra type; nó không chuyển value sang type khác.
- Dấu nháy tạo string, dấu chấm trong number tạo float, dấu phẩy tạo tuple một element.
- Dấu `:` phân biệt dict có key–value với set có element; `set()` tạo empty set.
- `print()` có thể hiển thị hai object giống nhau, nên output một mình chưa đủ để kết luận type.

Bài sau đưa các object này vào **name** để có thể dùng lại value. Khi đó, bạn sẽ phân biệt rõ value, object và cái tên đang tham chiếu tới object ấy.
