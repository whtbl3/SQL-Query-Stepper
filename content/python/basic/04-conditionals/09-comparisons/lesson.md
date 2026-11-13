---
schema_version: 1
title: "Phép so sánh và Boolean"
description: "Đọc kết quả so sánh và nhận ra trường hợp đúng tại ngưỡng."
id: python-basic-comparisons
order: 10
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-dicts-sets"]
runtime_target: CPython 3.12
---

# Phép so sánh và Boolean

## Từ con số đến một nhận định

Chương trình đã giữ được điểm và hiển thị chúng, nhưng chưa biết một người có đạt yêu cầu hay không. Bạn có thể đọc số rồi tự quyết định. Khi cần xử lý nhiều người, ta muốn diễn đạt quy tắc ấy để chương trình kiểm tra nhất quán.

Giả sử quy định là đạt từ 15 điểm trở lên. Ta cần hỏi “điểm hiện tại có lớn hơn hoặc bằng 15 không?”. Phép `>=` biến câu hỏi đó thành một biểu thức. Kết quả không phải điểm mới mà là một trong hai giá trị **Boolean**, `True` hoặc `False`, thuộc kiểu `bool`.

```text
Điểm 14 ── hỏi >= 15 ──▶ False
Điểm 15 ── hỏi >= 15 ──▶ True
Điểm 16 ── hỏi >= 15 ──▶ True
```

Chú ý trường hợp đúng 15. Nó giúp ta phân biệt `>` với `>=`. Khi dịch một quy định sang mã, những từ như “trên”, “từ”, “không quá” có thể làm đổi phép so sánh. Máy tính chỉ thực hiện dấu bạn viết, không tự đối chiếu với ý định ban đầu.

Các phép `<`, `<=`, `>`, `>=` so thứ tự. `==` hỏi hai giá trị có bằng nhau hay không, còn `!=` hỏi chúng có khác nhau không. Ta sẽ dùng kết quả ấy để điều khiển chương trình ở bài sau; trước hết hãy hiểu việc kiểm tra tự nó tạo ra dữ liệu.

## Theo dõi một lần chạy

```python
print(14 >= 15)
print(15 >= 15)
print(15 == 15)
```

```text
False
True
True
```

Hai dòng đầu giữ nguyên ngưỡng và thay điểm từ 14 lên 15. Kết quả đổi từ False sang True ngay tại ranh giới. Dòng cuối kiểm tra một câu hỏi hẹp hơn là hai giá trị có bằng nhau hay không.

## Kết quả so sánh được giữ tại lúc kiểm tra

Một tên Boolean không phải một điều kiện sống tự cập nhật. Nếu bạn lưu kết quả so sánh rồi thay điểm, tên đó vẫn giữ kết quả trước. Muốn biết điều kiện với điểm mới, phải thực hiện biểu thức so sánh lần nữa.

```python
score = 14
passed = score >= 15
score = 20
print(passed)
print(score >= 15)
```

```text
False
True
```

`False` thuộc lần kiểm tra với 14. `True` thuộc lần kiểm tra với 20. Đây vẫn là quy tắc gán đã học, chỉ khác đối tượng được giữ bây giờ là Boolean. Khi gỡ lỗi, hãy hỏi kết quả được tạo lúc nào, không chỉ nhìn điểm hiện tại.

## Dấu bằng nào đang được dùng?

Trong `score = 15`, dấu `=` gắn tên với dữ liệu. Trong `score == 15`, hai dấu bằng yêu cầu so sánh và tạo kết quả Boolean. Dòng thứ hai không cập nhật điểm. Khi đọc mã, hãy xác định bạn đang thấy một thao tác thay đổi liên kết hay một câu hỏi về dữ liệu.

Bạn có thể giữ kết quả vào tên như `passed = score >= 15`. Tên `passed` khi đó tham chiếu `True` hoặc `False`. Nếu sau này điểm thay đổi, kết quả đã giữ không tự tính lại. Muốn kiểm tra điểm mới, biểu thức so sánh phải được thực hiện lại, giống cách phép gán hoạt động ở bài biến.

## So sánh đúng loại thông tin

`10 == "10"` cho `False` vì một bên là số và một bên là văn bản. Với so thứ tự, `10 < "20"` gây `TypeError` thay vì tự chuyển chuỗi thành số. Nếu dữ liệu đến từ `input()`, hãy chuyển sang kiểu phù hợp trước khi so theo ý nghĩa số học.

Đôi khi điều kiện là một khoảng. Python cho phép viết `0 <= score <= 100` để hỏi điểm có nằm trong giới hạn từ 0 đến 100 hay không. Đây là hai phép kiểm tra liên kết, không phải việc so một kết quả Boolean với 100.

Sau bài này, chương trình có thể nói “đúng” hoặc “sai” về một quy định. Nó chưa tự chọn thông báo khác nhau vì chúng ta mới in kết quả so sánh. `if` sẽ giúp biến nhận định đó thành một lựa chọn hành động.
