---
schema_version: 1
title: "Kết hợp điều kiện với and, or, not"
description: "Diễn đạt yêu cầu đồng thời, lựa chọn và phủ định."
id: python-basic-boolean-operators
order: 13
status: published
estimated_minutes: 30
time_breakdown:
  reading: 14
  practice: 12
  quiz: 4
prerequisites: ["python-basic-conditionals"]
runtime_target: CPython 3.12
---

# Kết hợp điều kiện với and, or, not

Một comparison thường chưa đủ để diễn tả điều kiện. Python có `and`, `or` và `not` để kết hợp các truth values. `and` cần cả hai vế đúng; `or` cần ít nhất một vế đúng; `not` đảo một truth value.

```python
score = 15
present = True
print(score >= 15 and present)
print(score >= 20 or present)
print(not present)
```

```text
True
True
False
```

Ở đây hai vế đều là Boolean, nên kết quả dễ đọc. Sau này bạn sẽ thấy `and` và `or` có thể trả về chính một operand thay vì luôn tạo `bool`; hãy giữ sự khác biệt ấy trong đầu khi đọc expression có string hoặc list.

## Điều bạn cần làm được

Bạn cần diễn đạt điều kiện kết hợp và dùng short-circuit để chỉ thực hiện operation khi tiền đề của nó đã đúng.

## Đọc từng operator như một yêu cầu

`and` diễn đạt việc các điều kiện phải cùng đúng; `or` diễn đạt ít nhất một điều kiện đúng; `not` phủ định một truth value. Với ba biểu thức `passed and present`, `passed or present`, `not present`, hãy thử đủ bốn cặp `True`/`False` cho `passed` và `present`. Một bảng nhỏ sẽ cho thấy `and` chỉ đúng ở cặp cùng đúng, còn `or` chỉ sai ở cặp cùng sai. Đó là nền để đọc condition dài mà không phải đoán theo tiếng tự nhiên.

Python ưu tiên `not` trước `and`, rồi mới tới `or`. Dù vậy, dấu ngoặc làm ý định rõ hơn. `passed and (present or excused)` khác với `(passed and present) or excused`: ở expression thứ hai, `excused` đúng có thể khiến toàn bộ expression đúng ngay cả khi `passed` sai. Khi yêu cầu có nhiều điều khoản, hãy viết dấu ngoặc theo quy tắc bạn muốn diễn đạt, rồi thử một trường hợp có khả năng phân biệt hai cách nhóm.

## Python có thể dừng trước vế phải

`and` không cần đọc vế phải nếu vế trái đã sai. `or` không cần đọc vế phải nếu vế trái đã đúng. Cách đánh giá này gọi là **short-circuit**.

```python
denominator = 0
safe = denominator != 0 and 10 / denominator > 1
print(safe)
```

```text
False
```

Vế trái sai nên Python không chạy phép chia cho `0`. Đổi `and` thành `or` sẽ thay đổi cả ý nghĩa lẫn thứ tự đánh giá. Khi kết hợp điều kiện, hãy chỉ rõ mỗi vế hỏi điều gì và dự đoán vế nào thật sự được đánh giá. Bài thực hành yêu cầu score đạt ngưỡng **và** trạng thái có mặt là `yes`.

## Short-circuit là một phần của cách chạy

Python đánh giá từ trái sang phải. Với `and`, vế trái false đủ để biết kết quả, nên vế phải không chạy. Với `or`, vế trái true đủ để biết kết quả, nên vế phải không chạy. Điều này cho phép kiểm tra an toàn như `denominator != 0 and total / denominator > 1`. Đảo thứ tự hai vế sẽ không an toàn, vì phép chia có thể được thực hiện trước khi kiểm tra zero. Thứ tự condition vì vậy ảnh hưởng tới hành vi chương trình, không chỉ tới cách đọc.

`and` và `or` còn trả về một trong các operands, chứ không luôn tạo `bool`. `"" or "unknown"` trả về string `"unknown"`; `"Maya" or "unknown"` trả về `"Maya"`. Trong condition, Python xét truthiness của value được trả về nên cách viết này vẫn hoạt động. Nhưng nếu bạn cần kết quả đúng type `bool`, hãy dùng comparison rõ ràng hoặc `bool()`.

## Giữ điều kiện kiểm chứng được

Với yêu cầu “score từ 15 trở lên và có mặt”, tách thành hai câu hỏi: `score >= 15` và trạng thái có mặt có đúng không. Thử score 14, 15 và 16 với cả hai trạng thái. Nếu một trường hợp sai, kiểm tra từng vế trước khi kiểm tra operator nối chúng. Điều kiện dài thường dễ sửa hơn khi mỗi vế có name diễn tả rõ ý nghĩa và bảng trường hợp biên nhỏ đi kèm.

Đáp án cho trường hợp score: với trạng thái có mặt là `False`, cả 14, 15 và 16 đều cho `False` vì `and` cần cả hai vế đúng. Khi có mặt là `True`, 14 cho `False`, còn 15 và 16 cho `True`. Dấu `>=` nhận đúng boundary 15. Với `passed = False` và `excused = True`, hai cách nhóm ở trên khác nhau: `passed and (present or excused)` vẫn sai, còn `(passed and present) or excused` đúng.
## Ba lỗi khi ghép conditions

**Đảo thứ tự của guard.** `and` đánh giá từ trái qua phải; phép chia đặt trước guard sẽ chạy trước:

```python
denominator = 0
safe = 10 / denominator > 1 and denominator != 0
print(safe)
```

```text
ZeroDivisionError: division by zero
```

Sửa thành `denominator != 0 and 10 / denominator > 1`. Khi vế trái sai, Python không cần chạy phép chia. Thứ tự này là một phần của cách chương trình an toàn, không chỉ là lựa chọn trình bày.

**Dùng `or` cho yêu cầu đồng thời.** Nếu phải vừa đạt điểm vừa có mặt, một vế đúng không đủ:

```python
passed = False
present = True
print(passed or present)
print(passed and present)
```

```text
True
False
```

Sửa bằng `and`. Đọc yêu cầu thành hai mệnh đề riêng rồi hỏi “cả hai” hay “ít nhất một”. Một ví dụ mà hai vế khác nhau sẽ phân biệt hai operator rõ nhất.

**Tưởng `or` luôn trả Boolean.** Với operands không phải Boolean, Python trả lại một operand:

```python
name = ""
print(name or "unknown")
print(type(name or "unknown").__name__)
```

```text
unknown
str
```

Đây là cú pháp chọn fallback tiện dụng, nhưng result là string. Nếu cần Boolean thực sự, dùng `bool(name)` hoặc comparison như `name != ""`. `and` cũng có thể trả một operand; đừng suy type của result chỉ từ tên operator.

## Ranh giới và thứ tự ưu tiên

`not` chạy trước `and`, còn `and` trước `or`. Dùng dấu ngoặc khi policy có nhiều vế để người đọc thấy cách nhóm. `0`, `""`, `[]` và `None` đều falsey, nhưng có ý nghĩa khác nhau; `value or fallback` sẽ thay cả số `0` hợp lệ bằng fallback. Nếu chỉ `None` nghĩa là thiếu, viết `fallback if value is None else value`. Với `and`, vế phải có thể không chạy; đừng giấu một operation bắt buộc phải thực hiện ở đó rồi mong nó luôn xảy ra.

## Bảo vệ một phép chia bằng điều kiện trước

```python
count = 0
total = 50
has_average = count > 0 and total / count >= 10
print(has_average)
```

Output là False, không có ZeroDivisionError. Vì count > 0 sai, and không đánh giá vế phải. Đảo hai vế thành phép chia trước sẽ mất sự bảo vệ này.

Short-circuit còn giúp kiểm tra text có nội dung trước khi đọc ký tự đầu, hoặc kiểm tra một object tồn tại trước khi dùng attribute. Thứ tự các điều kiện vì vậy có thể ảnh hưởng cả tính đúng đắn khi operation phía sau có tiền đề.

### and và or không luôn trả bool

`"ready" or "unknown"` trả "ready"; `"" or "unknown"` trả "unknown". Các toán tử trả một operand theo truthiness, không tự chuyển kết quả thành True hoặc False. Quy tắc này tiện cho một số mặc định nhưng dễ làm sai khi value hợp lệ là 0 hoặc string rỗng.

Khi kết hợp and với or, dùng dấu ngoặc để thể hiện nhóm điều kiện theo nghiệp vụ. Hãy kiểm tra một trường hợp chỉ thỏa nhánh trái, một trường hợp chỉ thỏa nhánh phải và một trường hợp không thỏa nhánh nào.

## Tóm tắt

- `and` cần cả hai điều kiện đúng; `or` cần ít nhất một; `not` phủ định.
- Python đánh giá từ trái sang phải và có thể bỏ qua vế phải.
- Đặt guard trước operation có thể lỗi, như phép chia cho zero.
- Dùng ngoặc để diễn đạt đúng cách nhóm khi có nhiều operator.
- `and` và `or` có thể trả operand, không luôn trả Boolean.

Bài tiếp theo lặp qua collection bằng `for`, dùng điều kiện để chọn việc làm với từng element.
