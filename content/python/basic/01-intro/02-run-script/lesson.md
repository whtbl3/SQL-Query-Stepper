---
schema_version: 1
title: "Chạy chương trình Python và đọc thông báo lỗi"
description: "Chạy tệp Python và xác định loại lỗi, tệp và dòng cần xem."
id: python-basic-run-script
order: 4
status: published
estimated_minutes: 32
time_breakdown:
  reading: 16
  practice: 12
  quiz: 4
prerequisites: ["python-basic-variables"]
runtime_target: CPython 3.12
---

# Chạy chương trình Python và đọc thông báo lỗi

Ở dấu nhắc `>>>`, Python xử lý từng dòng bạn gõ. Một **script** gom các dòng code trong một file `.py` để bạn lưu và chạy lại. Khi chạy script, Python đi qua các statement theo thứ tự từ trên xuống. Một name phải được gắn với object trước lúc chương trình đọc nó.

Tưởng tượng bạn đã thử tính điểm trong REPL và muốn ngày mai chạy lại đúng các bước ấy. Nếu chỉ giữ các lệnh trong trí nhớ, bạn sẽ phải gõ lại và dễ đổi thứ tự. Một file `.py` giữ các statement thành một chương trình có thể đọc lại, sửa và chạy nhiều lần. Vì thế, học chạy script cũng là học nhìn **thứ tự thực hiện**, chứ không chỉ học một lệnh terminal.

## Điều bạn cần làm được

Bạn cần chạy lại script từ đầu, xác định dòng gây lỗi và sửa nguyên nhân thay vì chỉ thay đổi output cho giống ví dụ.

## Từ file nguồn đến output

File `scores.py` chứa text của chương trình. **Interpreter** đọc file đó, hiểu từng statement và thực hiện lần lượt. Chỉ những statement yêu cầu hiển thị mới tạo output trên terminal:

```text
scores.py → Python interpreter → statement 1 → statement 2 → ... → output
```

Lệnh terminal `python scores.py` chọn file để chạy; nó không phải một statement viết *trong* file Python. Trên một số máy, tên lệnh là `python3` hoặc `py`. Cùng một file có thể cho kết quả khác sau khi bạn sửa source, nhưng chỉ khi bạn lưu rồi chạy lại.

```python
score = 12
bonus = 3
new_score = score + bonus
print(new_score)
```

```text
15
```

Nếu lưu code này thành `scores.py`, bạn có thể chạy `python scores.py` trong terminal. Lệnh ấy đưa file cho Python interpreter. `print()` tạo dòng output; các phép gán không tự in value như biểu thức bạn gõ trực tiếp ở REPL.

| Statement vừa chạy | `score` | `bonus` | `new_score` | Output |
| --- | ---: | ---: | ---: | --- |
| `score = 12` | 12 | chưa có | chưa có | chưa có |
| `bonus = 3` | 12 | 3 | chưa có | chưa có |
| `new_score = score + bonus` | 12 | 3 | 15 | chưa có |
| `print(new_score)` | 12 | 3 | 15 | `15` |

Bảng này là cách lần theo script. Ở dòng ba, Python đọc hai name đã tồn tại và gắn `new_score` với kết quả. Dòng bốn mới in. Nếu bạn đổi vị trí hai dòng cuối, `print(new_score)` chạy khi name chưa có value và chương trình dừng; Python không nhìn trước xuống dòng sau để đoán ý bạn.

## REPL và script trả lời hai nhu cầu khác nhau

Trong REPL, expression bạn gõ trực tiếp thường được hiển thị để bạn khám phá nhanh. Script chạy toàn bộ file và chỉ hiển thị khi code yêu cầu, chẳng hạn bằng `print()`. Vì vậy, viết riêng `score + bonus` ở cuối `scores.py` sẽ tính expression nhưng không tạo một dòng output có chủ đích. Nếu kết quả cần xuất hiện khi chạy file, hãy gọi `print(score + bonus)` hoặc gán nó cho một name rồi in name ấy.

Thử một biến thể nhỏ: expression được tính nhưng không thay đổi name `score` và không tự in kết quả trong script.

```python
score = 7
score + 2
print(score)
```

```text
7
```

Đổi dòng giữa thành `score = score + 2`, output sẽ là `9`: phép gán thêm đã chuyển name sang kết quả mới. Biến thể thứ hai chỉ có hai lời gọi `print()` để làm rõ thứ tự:

```python
print("start")
print("end")
```

```text
start
end
```

Script không gom hai dòng output lại hoặc tự đảo chúng. Nếu muốn dòng `end` xuất hiện trước, bạn phải đổi thứ tự các statement trong file.

## Chạy đúng file, đúng phiên bản

Lệnh chạy phụ thuộc máy của bạn: có nơi là `python scores.py`, có nơi dùng `python3 scores.py` hoặc `py scores.py`. Điều cốt yếu là interpreter chạy file bạn vừa lưu. Nếu output vẫn giống bản cũ, hãy kiểm tra bạn đã lưu file chưa và terminal đang chạy đúng đường dẫn chưa. Một script có thể chạy thành công nhưng cho output sai nếu bạn chạy nhầm bản sao của file.

## Đọc ba lỗi trong một script

Một **traceback** là thông báo chỉ ra nơi chương trình dừng vì lỗi. Trong script ngắn, hãy bắt đầu ở dòng cuối để biết exception type, rồi nhìn lên tên file, số dòng và statement liên quan. Đừng sửa mọi thứ cùng lúc: chọn một nguyên nhân có thể kiểm tra, sửa nó, lưu file và chạy lại.

Lỗi đầu tiên là đọc name quá sớm:

```python
print(total)
total = 5
```

```text
NameError: name 'total' is not defined
```

Dù `total = 5` có trong file, Python chưa đến dòng ấy. Sửa bằng cách đặt `total = 5` trước `print(total)`. Nếu script nằm trong `scores.py`, traceback cũng nêu tên file và dòng `print(total)`; dòng lỗi cho biết nơi *phát hiện*, còn nguyên nhân là thứ tự statement.

Lỗi thứ hai xảy ra trước cả khi chương trình chạy, vì Python không hiểu source code:

```python
print("ready"
```

```text
SyntaxError: '(' was never closed
```

Thêm dấu `)` để thành `print("ready")`. Không có output `ready` trước khi sửa, vì Python chưa tạo được một lời gọi function hoàn chỉnh.

Lỗi thứ ba là cú pháp hợp lệ nhưng operation không hợp với object:

```python
score = 7
print(score + "2")
```

```text
TypeError: unsupported operand type(s) for +: 'int' and 'str'
```

`score` là integer, còn `"2"` là string. Nếu muốn cộng số, sửa thành `print(score + 2)`. Nếu bạn chỉ muốn in text cạnh number, `print("Score:", score)` là một lời gọi khác. Traceback giúp bạn phân biệt vấn đề type với một name bị viết sai.

## Ranh giới của việc chạy lại

Mỗi lần bạn chạy `python scores.py`, script bắt đầu lại từ dòng đầu; những name tạo ở lần chạy trước không tự còn trong lần chạy mới. Một script không có `print()` có thể hoàn thành mà không in gì. File rỗng cũng như vậy. Nếu terminal báo không tìm thấy file, interpreter thậm chí chưa đọc source: hãy kiểm tra đường dẫn và thư mục hiện tại trước khi sửa code. Nếu script chạy nhưng output khác dự đoán, hãy chắc chắn bạn vừa lưu đúng file và đang chạy đúng bản sao.

## Chạy lại sau khi sửa

Sửa source file không làm lần chạy cũ tự đổi kết quả. Hãy chạy script một lần nữa và kiểm tra output mới. Bài thực hành cố ý để một name sai ở dòng in; bạn sẽ xác định name đúng bằng cách lần theo các assignment trước đó.

## Đọc lỗi như một phần của quá trình chạy

```python
quantity = 3
print("Quantity:", quantity)
print(total)
print("Finished")
```

Dòng in Quantity chạy được. Khi đọc total, Python báo NameError vì chưa có phép gán name ấy; dòng Finished không chạy. Một script có lỗi ở giữa không có nghĩa mọi dòng trước đó đều chưa từng được thực thi.

Sửa bằng cách định nghĩa total từ dữ liệu phù hợp trước khi đọc nó, rồi chạy lại cả script. Nếu bạn chỉ chạy riêng dòng cuối trong một môi trường còn giữ state cũ, kết quả có thể khiến bạn tưởng file đã đúng dù thứ tự trong file vẫn sai.

### Phân biệt ba lớp vấn đề

SyntaxError cho biết source chưa được parser chấp nhận; lỗi lúc chạy như NameError phát sinh khi thực thi một thao tác; còn kết quả sai nghiệp vụ có thể không có exception nào. Ví dụ `total = quantity + 15` chạy bình thường nhưng sai nếu yêu cầu là ba món, mỗi món giá 15.

Sau mỗi lần sửa, kiểm tra cả việc chương trình chạy hết lẫn việc kết quả đáp ứng yêu cầu. Một lần chạy không còn thông báo lỗi mới xác nhận được phần đầu.

## Mang theo khi mở terminal

- Script là file `.py` giữ các statement để chạy lại; lệnh terminal chọn file cho interpreter.
- Python chạy các statement theo thứ tự; assignment phải đi trước lần đọc name.
- Trong script, expression trần không tự hiện output; dùng `print()` khi cần hiển thị.
- Đọc traceback từ exception type ở cuối rồi xem file, dòng và state ở ngay trước lỗi.
- Sửa một nguyên nhân, lưu file và chạy lại để đối chiếu kết quả.

Bài tiếp theo đi vào numbers và những phép tính mà các script này có thể thực hiện. Khi đọc một phép tính mới, bạn vẫn sẽ lần theo các name và output theo đúng thứ tự như ở đây.
