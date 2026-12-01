---
schema_version: 1
title: "Nhập dữ liệu và chuyển kiểu"
description: "Đọc dữ liệu nhập và chuyển chuỗi chữ số sang số nguyên."
id: python-basic-input-conversion
order: 7
status: published
estimated_minutes: 34
time_breakdown:
  reading: 18
  practice: 12
  quiz: 4
prerequisites: ["python-basic-strings"]
runtime_target: CPython 3.12
---

# Nhập dữ liệu và chuyển kiểu

`input()` đợi một dòng từ người dùng rồi trả về **string**. Điều này không phụ thuộc vào việc dòng ấy trông như số hay chữ. Vì vậy, `"12"` nhận từ `input()` vẫn là `str` cho tới khi bạn chuyển nó sang một number type.

Bạn có thể hỏi người dùng một số lượng rồi cộng thêm ba. Nếu chỉ nhìn màn hình, dòng `12` họ gõ trông giống number literal `12` trong code. Nhưng bàn phím gửi ký tự; `input()` giao lại text. Phép cộng ngay lúc ấy sẽ nối strings hoặc báo lỗi khi trộn với number. Bài này đặt một ranh giới rõ: **đọc text trước, chuyển type sau, rồi mới tính toán**.

## Điều bạn cần làm được

Bạn cần lần theo dữ liệu từ text đầu vào qua bước chuyển kiểu đến phép tính và nhận ra lỗi định dạng khác với giá trị ngoài miền cho phép.

## Đường đi của một dòng input

Hãy hình dung mỗi bước tạo một object mới:

```text
keyboard "12" → input() → str "12" → int("12") → int 12 → 12 + 3 → 15
```

`input(prompt)` có thể hiển thị một lời nhắc, nhưng value trả về vẫn là string. `int(text)` thử tạo integer từ text; `float(text)` thử tạo floating-point number. Hai lời gọi ấy là **conversion** hoặc **parsing**. Chúng có thể thất bại nếu text không theo định dạng mà constructor chấp nhận. Việc text được parse thành number cũng chưa chứng minh number ấy hợp lệ cho bài toán của bạn.

```python
text = "12"
print(type(text))
number = int(text)
print(type(number))
print(number + 3)
```

```text
<class 'str'>
<class 'int'>
15
```

`int()` cố tạo integer từ value được đưa vào. `float()` làm điều tương tự cho floating-point number. Việc chuyển type là một bước riêng; Python không tự làm nó chỉ vì bạn dùng dấu `+`.

Theo dõi năm dòng trong ví dụ: dòng đầu gắn `text` với string object. Dòng hai chỉ kiểm tra type và không đổi object. Dòng ba đưa string vào `int()`, rồi gắn `number` với integer kết quả. Dòng bốn xác nhận type của object mới. Dòng cuối cộng hai integers và in `15`. Nếu thay `number` bằng `text` ở dòng cuối, Python sẽ phải cộng `str` với `int` và dừng bằng `TypeError`.

## `input()` chỉ giao lại text

Lời nhắc truyền cho `input()` được hiển thị để người dùng biết cần gõ gì. Khi người dùng nhấn Enter, function trả về phần text đã nhập, không gồm ký tự newline kết thúc dòng. Python không đọc lời nhắc để tự chọn type, và cũng không kiểm tra text có giống một number hay không. Vì thế, `age_text = input("Age: ")` luôn cho một `str` nếu người dùng hoàn tất việc nhập.

Nếu ghép hai string bằng `+`, Python nối text. Với `"12" + "3"`, kết quả là `"123"`, không phải 15. Muốn cộng số, bạn phải chuyển value: `int("12") + int("3")`. Hãy quyết định type cần dùng *sau* khi đọc input và *trước* khi làm phép toán. Đặt name như `age_text` cho bản gốc và `age` cho integer đã chuyển giúp bạn nhìn thấy ranh giới ấy trong code.

```python
print("12" + "3")
print(int("12") + int("3"))
```

```text
123
15
```

Hai dòng có cùng ký tự số trong source, nhưng dòng đầu làm việc với strings, dòng sau làm việc với integers sau conversion. Hãy nhìn dấu nháy và lời gọi `int()` chứ đừng đoán type từ hình dáng của output.

## Đọc rồi chuyển

Đây là một chương trình ngắn nhận hai dòng input, mỗi dòng chứa một integer hợp lệ:

```python
first = int(input())
second = int(input())
print(first + second)
```

Nếu hai dòng input là `12` và `3`, chương trình in `15`. Phần trong cùng, `input()`, lấy string; `int(...)` chuyển string ấy thành integer; phép `+` sau đó cộng hai integers. Hãy đọc lời gọi lồng nhau từ trong ra ngoài.

| Bước | `first` | `second` | Điều xảy ra |
| --- | ---: | ---: | --- |
| `int(input())` thứ nhất | 12 | chưa có | đọc dòng `12`, chuyển thành `int` |
| `int(input())` thứ hai | 12 | 3 | đọc dòng `3`, chuyển thành `int` |
| `print(first + second)` | 12 | 3 | cộng số và in `15` |

Nếu đảo thứ tự hai dòng nhập, `first` và `second` đổi value nhưng phép cộng vẫn cho cùng tổng. Với phép trừ, thứ tự nhập lại quan trọng. Bảng giúp bạn xác định statement nào tiêu thụ dòng input nào thay vì tưởng `input()` đọc toàn bộ text một lần.

## Conversion có điều kiện riêng

`int()` hiểu dấu cộng hoặc trừ và một số khoảng trắng bao quanh text, nên `int(" -7 ")` cho `-7`. Nhưng `int("7.5")` không tự cắt phần thập phân; nó báo `ValueError` vì string ấy không phải cách viết integer hợp lệ. `float("7.5")` phù hợp hơn nếu bạn cần số có phần thập phân. Khi một conversion thất bại, hãy hỏi: text thực tế là gì và constructor đang chờ định dạng nào?

```python
print(int(" -7 "))
print(float("7.5"))
print(int("0"))
```

```text
-7
7.5
0
```

Đây là ba biến thể của định dạng text, không phải ba lần `input()` thật. `int()` chấp nhận dấu âm và surrounding whitespace; `float()` phù hợp với dấu chấm thập phân; chữ số zero vẫn là một integer hợp lệ. Hãy thử dự đoán type của từng output trước khi chạy.

Empty string `""` và string chỉ có space đều không chứa chữ số để `int()` chuyển. Một câu trả lời như `"twelve"` cũng không thể chuyển theo cách ấy. Ở giai đoạn này, bạn có thể quan sát `ValueError` để hiểu giới hạn của conversion. Sau khi học branching và exception handling, chương trình sẽ có cách phản hồi người dùng rõ ràng hơn thay vì dừng.

## Ba lỗi và cách sửa

Một từ tiếng Anh không phải cách viết integer cho `int()`:

```python
print(int("twelve"))
```

```text
ValueError: invalid literal for int() with base 10: 'twelve'
```

Đổi input thành text chữ số như `"12"`, hoặc giữ `"twelve"` là string nếu bài toán thực sự cần chữ. Sau này, khi học exceptions, bạn sẽ bắt lỗi nhập sai thay vì để script dừng.

Một text có dấu chấm thập phân cũng không phải integer literal:

```python
print(int("7.5"))
```

```text
ValueError: invalid literal for int() with base 10: '7.5'
```

Nếu cần giữ phần thập phân, sửa thành `print(float("7.5"))`. Đừng mặc định `int()` sẽ cắt `.5`; nó không làm vậy với string này. Nếu cần integer theo quy tắc làm tròn, bạn phải định nghĩa quy tắc ấy riêng.

Trộn string với integer bằng `+` lại là lỗi operation, không phải lỗi parse:

```python
print("12" + 3)
```

```text
TypeError: can only concatenate str (not "int") to str
```

Nếu muốn cộng số, dùng `print(int("12") + 3)`. Nếu muốn nối text, dùng `print("12" + "3")`. Hai cách sửa trả hai ý nghĩa khác nhau; hãy chọn theo câu hỏi của chương trình, đừng chỉ chọn cách không báo lỗi.

## Chuyển type rồi vẫn kiểm tra ý nghĩa

Chuyển thành công chỉ cho biết text có thể biểu diễn number; nó không bảo đảm number phù hợp yêu cầu. `int("-3")` là hợp lệ, nhưng nếu chương trình cần số lượng không âm thì `-3` vẫn phải được kiểm tra riêng. Hãy phân biệt **parse** từ text thành number với **validate** quy tắc của bài toán. Hai bước có thể thất bại vì những lý do khác nhau.

## Trường hợp biên

Nếu không còn dòng nào trong input, `input()` không trả empty string; nó raise `EOFError`. Đó là một lỗi khác với việc người dùng nhấn Enter trên một dòng trống: trường hợp ấy `input()` trả `""`, rồi `int("")` mới gây `ValueError`. Text chỉ chứa spaces cũng không có chữ số để parse. Đọc traceback giúp bạn biết chương trình đã dừng ở `input()` hay `int()`.

## Vì sao hai lần nhập số có thể tạo ra phép nối?

Nếu người dùng nhập 12 và 3, input() trả hai string "12" và "3". Cộng trực tiếp hai string cho "123". Muốn tổng số học, cần chuyển kiểu trước phép cộng.

```python
first_text = "12"
second_text = "3"
first = int(first_text)
second = int(second_text)
print(first + second)
```

Output là `15`. Trong script tương tác, hai value text có thể đến từ input(); ở đây chúng được viết trực tiếp để bạn dễ chạy và đối chiếu.

### Chuyển kiểu thành công chưa đủ

int("-3") hợp lệ về định dạng, nhưng số lượng mua âm có thể không hợp lệ về nghiệp vụ. int("3.5") lại báo ValueError vì đây không phải cách viết integer mà int nhận từ string. Đừng khắc phục bằng cách chuyển float rồi cắt phần lẻ nếu yêu cầu không cho phép số lượng lẻ.

Hãy tách ba bước khi đọc chương trình: nhận text, chuyển sang type cần dùng, kiểm tra miền giá trị. Các bài điều kiện và exceptions sẽ bổ sung cách báo lỗi thân thiện; ngay lúc này cần hiểu lỗi nằm ở ranh giới nào để không sửa sai phép tính phía sau.

## Điều cần nhớ

- `input()` trả string của một dòng, bất kể text trông giống number ra sao.
- `int()` và `float()` tạo number object từ text hợp lệ; chúng không tự được gọi khi bạn dùng `+`.
- String `+` nối text, numeric `+` cộng numbers; type của operands quyết định operation.
- `ValueError` báo conversion thất bại; `TypeError` báo operation không hợp type; `EOFError` báo hết input.
- Parse thành công không thay validation theo yêu cầu của bài toán.

Bài sau bắt đầu với lists và tuples. Bạn sẽ đặt nhiều value vào một collection, nhưng vẫn cần biết type của mỗi value và operation nào nó hỗ trợ.
