---
schema_version: 1
title: "Đối số có tên và giá trị mặc định"
description: "Dùng None để tạo list riêng mỗi lần gọi."
id: python-intermediate-defaults
order: 2
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-scope"]
runtime_target: CPython 3.12
---

# Đối số có tên và giá trị mặc định

## Không phải lần gọi nào cũng cần viết mọi lựa chọn

Một hàm thêm dòng có thể tạo danh sách mới khi người gọi chưa có danh sách, hoặc thêm vào danh sách đã được cung cấp. Nếu tách thành hai hàm gần giống nhau, ta phải duy trì hai cách làm cho cùng một nhiệm vụ.

Tham số mặc định cho phép người gọi bỏ qua một lựa chọn. Đối số có tên giúp diễn đạt rõ vai trò, như `add_row(row="An")`. Tên `row` ở đây thuộc giao diện hàm; đổi tên tham số có thể làm những nơi gọi kiểu này bị lỗi.

Điểm dễ nhầm nằm ở thời điểm tạo giá trị mặc định. Python tính biểu thức mặc định khi thực hiện định nghĩa hàm, không tính lại ở mỗi lần gọi. Nếu viết mặc định là `[]`, cùng một danh sách có thể được dùng lại qua nhiều lần gọi và giữ các dòng đã thêm trước đó.

```text
Mặc định là một danh sách
lần gọi 1 ─┐
           ├──▶ cùng danh sách mặc định
lần gọi 2 ─┘

Mặc định None, tạo [] trong thân
lần gọi 1 ───▶ danh sách mới 1
lần gọi 2 ───▶ danh sách mới 2
```

`None` trong ví dụ đánh dấu “chưa cung cấp danh sách”. Khi gặp trạng thái ấy, thân hàm tạo danh sách mới cho lần gọi hiện tại. Ta dùng `is None` để kiểm tra đúng giá trị đánh dấu này.

## Theo dõi một lần chạy

```python
def add_row(row, rows=None):
    if rows is None:
        rows = []
    rows.append(row)
    return rows
print(add_row(row="An"))
print(add_row(row="Mai"))
```

```text
['An']
['Mai']
```

Trong ví dụ, cả hai lời gọi bỏ qua rows nên đều đi vào nhánh tạo list mới. Lần đầu in danh sách chỉ có An. Lần sau in danh sách chỉ có Mai. Tên tham số row làm rõ vai trò của đối số.

## Một mặc định có thể nhớ dữ liệu từ lần gọi trước

Đây là phiên bản cố ý dùng danh sách mặc định để quan sát cơ chế, không phải cách sửa được khuyên dùng. Mỗi lời gọi bỏ qua `rows` sẽ dùng đối tượng đã được tạo lúc định nghĩa hàm.

```python
def add_row(row, rows=[]):
    rows.append(row)
    return rows

print(add_row("An"))
print(add_row("Mai"))
```

```text
['An']
['An', 'Mai']
```

Lần thứ hai có cả An và Mai, dù nơi gọi chỉ truyền Mai. Quay lại phiên bản `None` ở ví dụ chính, thao tác tạo list được chuyển vào thân hàm và chỉ chạy khi không có danh sách được cung cấp. Thời điểm tạo đối tượng là phần quyết định khác biệt.

## Khi truyền danh sách vào thì chuyện gì xảy ra?

Nếu nơi gọi có `existing = ["Bình"]` và gọi `add_row("An", existing)`, tham số `rows` tham chiếu chính danh sách đó. Nhánh tạo danh sách mới không chạy. `append()` thêm An vào danh sách mà nơi gọi đang giữ. Đây là hành vi có chủ ý của hàm, cần được mô tả rõ để người sử dụng không tưởng rằng luôn nhận bản sao.

Đừng thay `rows is None` bằng `if not rows` mà không nghĩ về ý nghĩa. Danh sách rỗng được cung cấp chủ động cũng là giá trị falsey. Kiểm tra kiểu đó sẽ thay nó bằng danh sách khác, làm mất yêu cầu sửa đúng đối tượng người gọi đưa vào.

## Đọc lời gọi trước khi đọc thân hàm

Đối số theo vị trí được ghép theo thứ tự tham số; đối số có tên chỉ rõ tham số đích. Một tham số không được nhận hai giá trị trong cùng lời gọi. Khi chữ ký có nhiều lựa chọn cùng kiểu, tên đối số giúp tránh đảo thứ tự mà chương trình vẫn chạy được.

Với hàm nhận số lượng đối số thay đổi, `*args` gom đối số vị trí thành tuple và `**kwargs` gom đối số có tên thành dictionary. Ta sẽ gặp chúng trong bài decorator để chuyển tiếp lời gọi. Chúng không cần thiết cho `add_row`; một chữ ký cụ thể vẫn dễ đọc hơn khi số vai trò đã biết.

Điều cần nhớ không phải “mọi mặc định đều nguy hiểm”, mà là biết nó được tạo lúc nào và đối tượng ấy có bị sửa hay không. Với `None`, số và chuỗi bất biến, việc dùng mặc định thường đơn giản hơn.
