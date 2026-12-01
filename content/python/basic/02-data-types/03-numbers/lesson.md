---
schema_version: 1
title: "Số nguyên, số thực và phép tính"
description: "Dùng phép chia để phân biệt thương, số nhóm đầy và phần dư."
id: python-basic-numbers
order: 5
status: published
estimated_minutes: 33
time_breakdown:
  reading: 17
  practice: 12
  quiz: 4
prerequisites: ["python-basic-run-script"]
runtime_target: CPython 3.12
---

# Số nguyên, số thực và phép tính

Bạn đã nhận ra `int` và `float` qua cách viết của chúng. Giờ ta xem vài operation trên numbers. Python dùng `+`, `-` và `*` theo nghĩa quen thuộc; phép chia cần đọc kỹ hơn vì ba toán tử trả lời ba câu hỏi khác nhau.

Giả sử bạn có 19 tấm vé và muốn chia chúng thành các nhóm bốn. Một câu trả lời có thể là thương chính xác `4.75`; câu khác là bốn nhóm đầy; câu thứ ba là ba vé còn lại. Nếu chỉ dùng một dấu chia cho cả ba câu hỏi, chương trình không thể cho ra điều bạn thực sự muốn biết. Trước khi gõ operator, hãy nói rõ *kết quả cần biểu diễn điều gì*.

## Điều bạn cần làm được

Bạn cần chọn phép chia, chia lấy phần nguyên hoặc phần dư theo bài toán và kiểm tra kết quả ở trường hợp chia hết lẫn không chia hết.

## Mô hình quotient và remainder

Hai numbers đưa vào phép chia gọi là **dividend** (số bị chia) và **divisor** (số chia). Với divisor dương, floor division cho số nhóm đầy và remainder cho phần còn lại. Chúng liên hệ bằng một đẳng thức có thể dùng để tự kiểm tra:

```text
dividend = divisor × quotient_floor + remainder
19       = 4       × 4              + 3
```

Cú pháp `a / b` hỏi thương dạng `float`; `a // b` hỏi kết quả làm tròn xuống của thương; `a % b` hỏi remainder. Ba expression dùng cùng operands nhưng trả lời ba câu hỏi khác nhau. Dấu `//` không có nghĩa “chia hai lần”, và `%` trong Python không phải ký hiệu phần trăm ở đây.

```python
total = 19
size = 4
print(total / size)
print(total // size)
print(total % size)
```

```text
4.75
4
3
```

`/` trả về thương dạng `float`. `//` lấy thương theo **floor division**; với hai số dương ở đây, nó là số nhóm đầy. `%` trả về **remainder**, phần còn lại sau khi chia. Cặp kết quả `4` và `3` khớp với `19 = 4 * 4 + 3`.

Python chạy hai phép gán trước, nên `total` và `size` đều đã có value khi dòng `print()` đầu tiên được đọc. Sau đó nó thực hiện từng phép chia độc lập; dòng `//` không lấy kết quả `4.75` của dòng trước để làm tròn. Mỗi expression đọc lại `total` và `size`, tính một value mới rồi `print()` hiển thị value ấy. Nếu chỉ cần số nhóm đầy, bạn dùng `//`; nếu cần số dư, bạn dùng `%`.

## Ba cách chia, ba loại câu trả lời

Ngay cả khi chia hết, `20 / 4` vẫn cho `5.0`. `//` là floor division: lấy số nguyên lớn nhất không vượt quá quotient thực. Với số dương, cách nói “số nhóm đầy” thường đủ. Nhưng với số âm, floor không phải chỉ đơn giản là bỏ phần thập phân. `-19 // 4` cho `-5`, vì `-5` nhỏ hơn `-4.75` và là integer gần nhất về phía âm. Remainder `-19 % 4` là `1`, để đẳng thức `-19 = 4 * (-5) + 1` vẫn đúng. Khi operands có dấu âm, hãy dựa vào quy tắc floor và đẳng thức kiểm tra, đừng áp dụng máy móc trực giác từ số dương.

Xem hai biến thể cạnh nhau. Trường hợp chia hết có remainder bằng zero; đổi dấu của dividend làm floor đi về phía âm:

```python
print(20 / 4, 20 // 4, 20 % 4)
print(-19 / 4, -19 // 4, -19 % 4)
```

```text
5.0 5 0
-4.75 -5 1
```

Các value ở mỗi dòng được `print()` ngăn bằng khoảng trắng. Với số âm, đừng gọi `-5` là “năm nhóm đầy”; đó là kết quả của quy tắc floor. Cách diễn giải thành nhóm chỉ hữu ích khi bài toán và operands cho phép.

Chia cho zero là một trường hợp riêng: `/`, `//` và `%` đều không có kết quả hợp lệ khi divisor bằng `0`; Python báo `ZeroDivisionError`. Nếu divisor đến từ một name, hãy xem value thực của name đó trước khi nghi ngờ phép toán.

## Dấu ngoặc quyết định điều gì được tính trước

Giống toán học, `*` được tính trước `+`. Dấu ngoặc có thể thay đổi thứ tự ấy:

```python
print(2 + 3 * 4)
print((2 + 3) * 4)
```

```text
14
20
```

Python tính expression trong ngoặc trước. Nếu kết quả không đúng dự đoán, hãy tách expression thành những bước nhỏ, thay vì sửa số cho tới khi output trông đúng.

Python ưu tiên dấu ngoặc trước, rồi lũy thừa `**`, phép nhân/chia, cuối cùng cộng/trừ. Dù bạn nhớ thứ tự, dấu ngoặc vẫn giúp người đọc thấy ý định. So sánh `(19 + 1) // 4` với `19 + 1 // 4`: expression đầu cộng trước rồi chia; expression sau chia 1 trước rồi mới cộng 19. Hãy tính tay từng phần trước khi chạy.

## Nhìn vào type của kết quả

Một operation có thể trả về type khác với operands. `19 / 4` là `float` dù hai operands đều là `int`. Ngược lại, `19 // 4` là `int` trong ví dụ này. Khi học số, hãy dự đoán cả **value** lẫn **type** của kết quả. Bài thực hành dùng `//` và `%`; với `8 / 4`, dự đoán `2.0` thuộc `float`, còn `8 // 4` và `8 % 4` cho `2` và `0` thuộc `int`. Khi kết quả bất ngờ, hãy xem lại operator trước khi sửa operands.

## Value đúng chưa chắc biểu diễn chính xác

`int` lưu integer chính xác với độ lớn phù hợp memory. `float` dùng biểu diễn floating point nhị phân, nên nhiều phân số thập phân không có biểu diễn hữu hạn chính xác. Một expression như `0.1 + 0.2` có thể không hiển thị đúng `0.3` theo cách bạn dự đoán. Đây là tính chất của biểu diễn số, không phải dấu hiệu Python cộng sai. Với phép tính cần quy tắc làm tròn chặt chẽ, bạn sẽ phải chọn cách biểu diễn phù hợp hơn; ở bài này, điều quan trọng là biết `float` mang giới hạn ấy.

```python
print(0.1 + 0.2)
print((0.1 + 0.2) == 0.3)
```

```text
0.30000000000000004
False
```

Dòng thứ hai chỉ kiểm tra bằng nhau; `==` là phép so sánh, khác dấu gán `=`. Kết quả nhắc bạn không dùng equality trực tiếp để kết luận hai phép tính float phức tạp đã cho cùng một value lý tưởng. Với numbers nguyên trong các ví dụ chia nhóm, đẳng thức quotient–remainder vẫn cho cách kiểm tra chính xác.

## Ba lỗi cần nhận ra

Nếu divisor bằng zero, không phép chia nào trong ba phép cho kết quả:

```python
print(19 / 0)
```

```text
ZeroDivisionError: division by zero
```

Sửa bằng cách chọn divisor dương hợp lệ, chẳng hạn `print(19 / 4)`. Khi divisor đến từ input, chương trình về sau cần kiểm tra nó trước khi chia; đổi `/` sang `//` không giải quyết được zero.

Nếu bạn đặt string ở vế chia, Python không tự đổi chữ số thành number:

```python
print(19 // "4")
```

```text
TypeError: unsupported operand type(s) for //: 'int' and 'str'
```

Sửa thành `print(19 // 4)` nếu divisor là number. Việc chuyển data nhập từ text sang number sẽ học ở bài input và conversion. Đọc type của từng operand giúp bạn tìm nguyên nhân nhanh hơn đoán lại toán tử.

Một expression thiếu operand còn không phải phép tính hoàn chỉnh:

```python
print(19 +)
```

```text
SyntaxError: invalid syntax
```

Sửa thành `print(19 + 1)` hoặc bỏ dấu `+` nếu chỉ muốn in 19. `SyntaxError` xuất hiện khi Python chưa hiểu được source; `TypeError` chỉ xảy ra sau khi source hợp lệ và operation được thử với object thật.

## Chia hàng thành các hộp

```python
items = 14
capacity = 6
full_boxes = items // capacity
remaining = items % capacity
print(full_boxes, remaining)
```

Output là `2 2`: hai hộp đầy, còn hai món. Nếu cần số hộp đủ chứa toàn bộ hàng, hai hộp chưa đủ. Với các số nguyên không âm và capacity dương, có thể dùng `(items + capacity - 1) // capacity`, cho 3 trong ví dụ này.

Thử items bằng 0, 6 và 7 để thấy công thức xử lý không có hàng, chia hết và thừa một món. capacity bằng 0 không phải trường hợp có thể “tính tạm”; phép chia báo ZeroDivisionError và chương trình cần một quy tắc từ chối sức chứa không hợp lệ.

### Phần nguyên không luôn là bỏ dấu thập phân

Với số âm, // làm tròn xuống: -7 // 3 bằng -3. Đó không phải -2 như khi bỏ phần lẻ của -2,333... Vì vậy, hãy nêu miền giá trị trước khi dùng công thức đóng hộp cho một bài toán khác.

Với tiền, float còn có sai số biểu diễn nhị phân. Ở Basic, hãy phân biệt việc định dạng để hiển thị hai chữ số với việc xác định một quy tắc tính tiền chính xác; hai việc này không tự tương đương.

## Điều cần mang theo

- `/` trả quotient dạng float; `//` trả floor division; `%` trả remainder.
- Với divisor dương, `a = b * (a // b) + (a % b)` là cách tự kiểm tra kết quả.
- Dấu ngoặc làm rõ thứ tự và có thể thay đổi value của expression.
- Dự đoán cả value lẫn type; float có giới hạn biểu diễn.
- Chia cho zero, phối hợp number với string và expression thiếu operand tạo ba loại lỗi khác nhau.

Bài tiếp theo làm việc với strings. Khi đó, bạn sẽ thấy cùng ký tự số có thể là text, và operation hợp lệ sẽ thay đổi theo type của object.
