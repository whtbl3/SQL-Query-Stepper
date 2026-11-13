---
schema_version: 1
title: "Traceback, try/except và raise"
description: "Bắt lỗi chuyển kiểu và báo lỗi khi dữ liệu sai quy tắc."
id: python-intermediate-exceptions
order: 6
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-venv"]
runtime_target: CPython 3.12
---

# Traceback, try/except và raise

## Một dòng dữ liệu sai có nên làm mất cả báo cáo?

Trước đây `int("two")` làm chương trình dừng. Điều đó giúp bạn thấy dữ liệu không hợp lệ, nhưng khi đọc nhiều dòng độc lập, có thể ta muốn đánh dấu dòng sai rồi tiếp tục. Ngược lại, nếu không mở được nguồn đầu vào, tiếp tục như thể mọi thứ bình thường sẽ tạo báo cáo gây hiểu nhầm.

Ta cần phân biệt nơi phát hiện vấn đề với nơi quyết định phản ứng. **Ngoại lệ** truyền thông tin về một tình huống không hoàn thành thao tác như dự kiến. `try` đặt phạm vi thao tác được theo dõi; `except` chọn loại ngoại lệ mà chương trình biết cách xử lý.

```text
Đọc một dòng
     ↓
Thử chuyển và kiểm tra
     ├── thành công → dùng kết quả
     └── ValueError → ghi nhận dòng không hợp lệ
                            ↓
                      sang dòng tiếp theo
```

Trong ví dụ, `int()` tự báo lỗi khi chữ không phải số nguyên. Sau chuyển đổi, quy tắc nghiệp vụ còn yêu cầu số vé không âm. Hàm dùng `raise ValueError(...)` để báo rằng giá trị âm không được chấp nhận. Cùng loại ngoại lệ có thể đến từ thao tác có sẵn hoặc từ kiểm tra do chúng ta viết.

## Theo dõi một lần chạy

```python
def count_tickets(text):
    count = int(text)
    if count < 0:
        raise ValueError("negative ticket count")
    return count

for row in ["2", "two", "-2"]:
    try:
        print(count_tickets(row))
    except ValueError:
        print("invalid")
```

```text
2
invalid
invalid
```

Lời gọi với “2” đi đến return. Lời gọi với “two” dừng ở int. Lời gọi với “-2” đi qua int rồi dừng ở raise. Khối except chuyển hai lỗi đó thành cùng một kết quả ở giao diện báo cáo.

## Else tách phần thành công khỏi phần chuyển đổi

Một thông báo thành công chỉ nên xuất hiện sau khi chuyển dữ liệu xong. Cấu trúc dưới giữ `try` nhỏ và đặt phần sử dụng kết quả trong `else`. Nhờ vậy người đọc biết rõ thao tác nào được dự kiến có thể gây `ValueError`.

```python
for text in ["12", "bad"]:
    try:
        value = int(text)
    except ValueError:
        print("invalid")
    else:
        print("accepted", value)
```

```text
accepted 12
invalid
```

Với `12`, khối `else` dùng số vừa tạo. Với `bad`, nhánh bắt lỗi chạy và `else` bị bỏ qua. Không có lần dùng lại nhầm giá trị 12 cho dòng hỏng vì đường xử lý thành công được gắn đúng với lần chuyển hiện tại.

## Theo dõi ba đầu vào

Chuỗi `"2"` chuyển được thành số 2 và vượt qua kiểm tra nên được in. Chuỗi `"two"` thất bại ngay khi chuyển kiểu. Chuỗi `"-2"` chuyển được nhưng bị quy tắc không âm từ chối. Hai đường lỗi cùng đi vào `except ValueError`, còn vòng `for` bên ngoài tiếp tục đọc mục kế tiếp.

Nếu lỗi xảy ra bên trong `try`, Python bỏ phần còn lại của khối ấy để tìm bộ xử lý phù hợp. Nó không quay lại dòng lỗi và thử tiếp từ đó sau khi chạy `except`. Muốn thử lại, chương trình cần một luồng điều khiển thể hiện rõ việc thử lại.

## Bắt đúng lỗi mà mình có thể xử lý

Không nên bọc toàn bộ chương trình bằng `except:` rồi in “invalid”. Lỗi gõ sai tên, lỗi lập trình và thao tác người dùng ngắt chương trình có thể bị che lấp. Bắt loại cụ thể ở phạm vi nhỏ giúp phản ứng đúng với điều đã dự kiến và để lỗi chưa dự kiến hiện ra để sửa.

`else` sau `try/except` chạy khi khối `try` hoàn thành không có ngoại lệ. Nó hữu ích để đặt phần xử lý thành công ngoài phạm vi bắt lỗi. `finally` dành cho việc cần thực hiện khi rời khối, như dọn tài nguyên, kể cả khi có ngoại lệ. Bài về tệp sẽ dùng `with` để tổ chức việc dọn tài nguyên tự động.

Traceback vẫn là công cụ tìm nguyên nhân khi lỗi không được xử lý. Đọc loại lỗi và thông báo cuối, rồi lần theo vị trí trong mã của mình. Bắt lỗi không phải cách làm mọi thông báo biến mất; nó là quyết định chương trình nên làm gì trước một tình huống đã hiểu.
