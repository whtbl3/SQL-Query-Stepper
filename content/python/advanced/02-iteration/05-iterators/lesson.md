---
schema_version: 1
title: "Iterator với iter và next"
description: "Theo dõi tiến độ duyệt và phát hiện khi đã hết dữ liệu."
id: python-advanced-iterators
order: 5
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-duck-typing"]
runtime_target: CPython 3.12
---

# Iterator với iter và next

## Nguồn dữ liệu và vị trí đang đọc là hai việc khác nhau

Bạn đã dùng `for` với danh sách và tệp. Một danh sách có thể bắt đầu duyệt lại nhiều lần, còn đối tượng đang đọc một luồng cần nhớ đã đi đến đâu. Nếu không phân biệt nguồn với vị trí đọc, bạn có thể ngạc nhiên khi vòng lặp thứ hai không còn phần tử.

Một **iterable** là đối tượng có thể cung cấp iterator. Một **iterator** giữ trạng thái của lượt duyệt và cung cấp mục kế tiếp. `iter(source)` xin iterator; `next(cursor)` yêu cầu nó tiến thêm một bước.

```text
Nguồn [4, 7]
    ↓ iter(...)
Iterator ở đầu
    ↓ next → 4
Iterator sau mục đầu
    ↓ next → 7
Iterator ở cuối
    ↓ next → hết dữ liệu
```

`for` dùng cơ chế tương tự ở phía sau. Nó lấy iterator rồi yêu cầu mục tiếp theo cho đến khi gặp tín hiệu hết dữ liệu. Vì thế một đối tượng không cần là list để dùng được trong vòng `for`; nó cần đáp ứng giao thức duyệt.

Trong ví dụ, tham số thứ hai của `next` là giá trị mặc định khi đã hết. Nếu không cung cấp mặc định, lần yêu cầu vượt cuối gây `StopIteration`, tín hiệu mà vòng `for` xử lý để kết thúc bình thường.

## Theo dõi một lần chạy

```python
cursor = iter([4, 7])
print(next(cursor))
print(next(cursor))
print(next(cursor, "end"))
```

```text
4
7
end
```

Lần next đầu lấy 4. Lần sau dùng cùng cursor nên lấy 7. Lần thứ ba đi đến cuối và trả giá trị dự phòng end. Tạo iterator khác từ cùng list sẽ có vị trí ban đầu riêng.

## Một iterator được dùng tiếp từ vị trí hiện tại

Sau một lần `next`, chuyển phần còn lại thành list không lấy lại mục đầu. Đoạn mã cuối cùng in chính danh sách nguồn để phân biệt việc tiêu thụ iterator với xóa các mục khỏi nguồn.

```python
source = [4, 7, 9]
cursor = iter(source)
print(next(cursor))
print(list(cursor))
print(list(cursor))
print(source)
```

```text
4
[7, 9]
[]
[4, 7, 9]
```

Ta lần lượt nhận 4, rồi hai mục còn lại, rồi danh sách rỗng. Nguồn vẫn có đủ ba số vì iterator chỉ giữ trạng thái duyệt. Với nguồn khác như luồng mạng, không nhất thiết có một danh sách gốc để bắt đầu lại; khả năng đọc lại thuộc nguồn cụ thể.

## Đã đọc thì vị trí không tự quay lại

Sau hai lần `next`, cả 4 và 7 đã được lấy. Lần thứ ba trả `"end"`. Gọi tiếp trên cùng iterator không tạo lại lượt đọc đầu. Nếu còn giữ danh sách gốc, `iter` trên danh sách có thể tạo một iterator mới độc lập. Với một iterator, `iter(cursor)` thường trả chính nó theo giao thức, không phải một bản sao vị trí.

`list(cursor)` tiêu thụ các mục còn lại để xây danh sách. Đây là cách tiện để xem dữ liệu nhỏ, nhưng cũng làm cursor tiến đến cuối. Một lệnh in phục vụ gỡ lỗi có thể vô tình tiêu thụ nguồn nếu bạn chuyển iterator thành list mà quên rằng chương trình còn cần nó.

## Giao thức nhỏ đứng sau vòng for

Ở mức lớp tự tạo, `__iter__` cung cấp iterator và `__next__` cung cấp mục tiếp theo hoặc báo `StopIteration`. Bạn không cần tự viết cả hai cho mọi nguồn; generator ở bài sau thường diễn đạt quá trình sinh dữ liệu đơn giản hơn.

Iterator không đồng nghĩa với “không tốn bộ nhớ”. Nếu nguồn là một danh sách lớn đã có sẵn, danh sách ấy vẫn nằm trong bộ nhớ. Lợi ích là quá trình tiêu thụ có thể lấy từng mục mà không bắt buộc tạo thêm mọi kết quả một lượt.

Cũng không nên mặc định một iterator có thể được nhiều tác vụ cùng tiêu thụ mà không cần phối hợp. Mỗi lần lấy đều làm thay đổi trạng thái đọc. Xác định ai sở hữu việc duyệt sẽ giúp các bước xử lý không giành mất dữ liệu của nhau.
