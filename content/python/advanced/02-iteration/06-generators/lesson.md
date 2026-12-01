---
schema_version: 1
title: "Sinh giá trị với yield"
description: "Viết generator lọc bản ghi từng mục."
id: python-advanced-generators
order: 10
status: published
estimated_minutes: 34
time_breakdown:
  reading: 16
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-iterators"]
runtime_target: CPython 3.12
---

# Sinh giá trị với yield

Bài iterator cho thấy `next()` tiến con trỏ của nguồn thêm một mục. Hãy dùng cách đọc đó cho tệp kiểm kê Chalkline Store. Mỗi dòng ghi số lượng của một mặt hàng. Tệp có dòng trống, còn màn hình kiểm tra chỉ cần **số lượng hợp lệ đầu tiên**. Ta sẽ xây một nguồn đã lọc để màn hình có thể xin thêm kết quả nếu cần, đồng thời xác định chính xác lúc nào Python chạm tới các dòng phía sau.

## Giới hạn của một hàm trả list

Dùng năm dòng nhỏ để nhìn thấy công việc đang diễn ra. Dòng 1 và 3 trống. Các dòng 2, 4 và 5 lần lượt chứa số 2, 5, 3. Một cách quen thuộc là bỏ dòng trống, chuyển từng dòng còn lại thành số nguyên và đếm số dòng đã chấp nhận. In số thứ tự dòng lúc đọc để kiểm tra hàm đi xa tới đâu.

```python
lines = ["\n", " 2\n", "\n", "5\n", " 3\n"]


def collect_quantities(lines):
    quantities = []
    for line_no, raw_line in enumerate(lines, start=1):
        print("read", line_no)
        text = raw_line.strip()
        if text:
            quantities.append((len(quantities) + 1, int(text)))
    return quantities


print("preview", collect_quantities(lines)[0])
```

```text
read 1
read 2
read 3
read 4
read 5
preview (1, 2)
```

Cặp `(1, 2)` nghĩa là bản ghi hợp lệ thứ nhất có số lượng 2. Hàm biết cặp này khi vừa đọc xong dòng 2, nhưng màn hình phải đợi đến khi `collect_quantities` đã đọc nốt cả tệp. Đổi `return quantities` thành một lệnh trả ngay bên trong vòng lặp sẽ cho được kết quả đầu sớm. Lần sau muốn xin bản ghi thứ hai, lời gọi mới lại bắt đầu vòng lặp từ đầu. Ta cần đưa một kết quả ra sớm và vẫn giữ được tiến độ đang dở.

## yield trả một mục rồi giữ chỗ để tiếp tục

Dùng một biến `accepted` để đánh số bản ghi hợp lệ, vì giờ hàm sẽ bỏ danh sách đệm. Nghiệp vụ lọc dòng trống và chuyển đổi số giữ nguyên. Python nhận ra hàm chứa `yield` là **generator function**. Khi gọi hàm đó, ta nhận **generator object**, tức một iterator có thể tiếp tục thực thi chính đoạn mã đã tạo ra nó. Thân hàm bắt đầu khi consumer gọi `next()` lần đầu.

```python
def iter_quantities(lines):
    accepted = 0
    for line_no, raw_line in enumerate(lines, start=1):
        print("read", line_no)
        text = raw_line.strip()
        if not text:
            continue
        quantity = int(text)
        accepted += 1
        yield accepted, quantity


stream = iter_quantities(lines)
print("created")
print("preview", next(stream))
```

```text
created
read 1
read 2
preview (1, 2)
```

Dòng `created` đứng trước cả hai dòng `read`. Khi `next(stream)` xin một kết quả, vòng lặp đọc dòng 1, bỏ qua vì trống, rồi đọc dòng 2 và dừng tại `yield`. Một lần `next()` yêu cầu một **kết quả**, vì vậy lần đó có thể đọc nhiều dòng đầu vào. Ngay tại điểm dừng, con trỏ nguồn đã đi qua dòng 2 và biến cục bộ `accepted` đang là 1. Hai thông tin này đủ để lần tiếp theo tìm đúng bản ghi và đánh tiếp số thứ tự.

## Một lần next kế tiếp bắt đầu từ đâu?

Đọc bảng từ trên xuống ngay trên object `stream` vừa tạo. Cột “Dòng đọc thêm” cho biết con trỏ nguồn tiến bao nhiêu. Cột `accepted` là trạng thái bên trong hàm ở điểm dừng, dùng để tính số thứ tự cho lần sau.

| Thao tác trên `stream` | Dòng đọc thêm | `accepted` ở điểm dừng | Consumer nhận |
| --- | --- | ---: | --- |
| Gọi `iter_quantities(lines)` | chưa đọc | chưa khởi tạo | generator object |
| `next(stream)` lần 1 | 1, 2 | 1 | `(1, 2)` |
| `next(stream)` lần 2 | 3, 4 | 2 | `(2, 5)` |
| `next(stream)` lần 3 | 5 | 3 | `(3, 3)` |
| `next(stream, None)` | hết nguồn | kết thúc hàm | `None` |

Đến lần 2, Python tiếp tục ngay sau `yield` của dòng 2. Vòng lặp lấy tiếp dòng 3. Dòng này trống nên phép tăng `accepted` diễn ra ở dòng 4, ngay trước khi cho ra `(2, 5)`. Lần thứ tư, vòng lặp hết dữ liệu. Hàm đi tới cuối, giống như khi gặp một `return` kết thúc, và iterator báo `StopIteration`. Tham số thứ hai của `next(stream, None)` đổi tín hiệu hết nguồn thành giá trị dự phòng. Vòng `for` cũng hiểu tín hiệu ấy và tự kết thúc.

```python
print(next(stream))
print(next(stream))
print(next(stream, None))
```

```text
read 3
read 4
(2, 5)
read 5
(3, 3)
None
```

Cách dự đoán này kế thừa hình con trỏ của bài iterator. Trước khi nhìn hình, lấy trạng thái sau lần preview làm mốc. Hãy đọc mỗi vị trí trong hình như vị trí nguồn còn lại, rồi ghép thêm biến `accepted` từ bảng trên.

![Con trỏ iterator tiến từ mục này sang mục kế và giữ nguyên vị trí khi cùng object được dùng tiếp.](/images/lessons/python-iterator.svg)

Hình theo dõi phần của nguồn đã đi qua. Bảng cho thấy một dòng trống vẫn làm con trỏ tiến giữa hai lần dừng. Bộ đếm chỉ tăng khi tạo ra kết quả. Nếu cần xem lại từ đầu với list `lines`, tạo `iter_quantities(lines)` mới. Hai generator mới có biến cục bộ riêng và tạo hai con trỏ riêng cho list. Nếu truyền cho cả hai cùng một iterator nguồn, chúng sẽ đọc nối tiếp trên con trỏ chung của iterator ấy.

## Tính theo yêu cầu dời cả thời điểm báo lỗi

Khi kiểm kê, thay dòng số 4 bằng `"bad"` để xem điều gì xảy ra lúc đọc một dòng sai. Người viết chương trình có thể đặt `try` quanh lời gọi hàm vì tưởng rằng lúc đó `int()` đã chạy. Dùng lại cùng số dòng và cùng consumer để thấy khối này thực sự bao bọc phần công việc nào.

```python
bad_lines = ["\n", " 2\n", "\n", "bad\n", " 3\n"]
try:
    broken = iter_quantities(bad_lines)
except ValueError:
    print("invalid quantity")

print("created")
print("preview", next(broken))
print("next", next(broken))
```

```text
created
read 1
read 2
preview (1, 2)
read 3
read 4
ValueError: invalid literal for int() with base 10: 'bad'
```

Dòng 2 đã được trả hoàn chỉnh. Lỗi xuất hiện ở lần `next` sau, khi dòng 4 đi tới `int()`, và generator kết thúc vì exception đã thoát khỏi thân hàm. Đặt khối xử lý quanh đoạn **tiêu thụ** để xử lý lỗi thực sự phát sinh ở đó. Vẫn để generator quản lý quy tắc lọc; consumer quyết định có báo lỗi hay thay đổi cách nhập lại dữ liệu.

```python
broken = iter_quantities(bad_lines)
print("preview", next(broken))
try:
    print("next", next(broken))
except ValueError:
    print("invalid quantity")
print(next(broken, "done"))
```

```text
read 1
read 2
preview (1, 2)
read 3
read 4
invalid quantity
done
```

Thời điểm đọc còn quyết định vòng đời tài nguyên. Nếu `lines` là file mở bằng `with`, gọi `iter_quantities(file)` trong khối rồi đem generator ra ngoài vẫn để lần đọc đầu xảy ra sau khi file đã đóng. Hãy thực hiện preview hoặc vòng lặp trong lúc file mở. Nếu muốn generator tự mở file, hãy đặt khối `with` trong thân generator, bao quanh chính vòng lặp. Khi consumer dừng trước khi duyệt hết, đóng generator một cách rõ ràng để khối `with` bên trong có thể dọn tài nguyên.

## Từ một lượt preview đến nhiều bước xử lý

Với nguồn chỉ có các dòng trống, lần `next(stream, None)` đầu tiên quét đến hết nguồn và trả `None`. Với một nguồn dài và có ngay dòng hợp lệ, preview dừng sớm như ở dòng 2. Trong cả hai trường hợp, consumer chỉ xin một mục. Nguồn đọc đến khi tạo được mục ấy hoặc hết dữ liệu. Nếu bước sau gọi `list(stream)`, nó chủ động đọc hết các kết quả còn lại và giữ chúng trong bộ nhớ. Mỗi bước giữ thêm dữ liệu đến đâu quyết định bộ nhớ của cả pipeline.

Ở phần Practice, dùng cách suy luận vừa làm để xem trước **dòng chữ** đầu tiên có nội dung. Sau `strip()`, bỏ dòng chỉ có khoảng trắng. Lần xin đầu phải dừng khi gặp dòng có nội dung. Đầu vào chỉ gồm dòng trống sẽ hết nguồn trước khi sinh giá trị nào.

Một preview biết lấy đúng một mục. Bài [itertools](/#/lesson/python-advanced-itertools/learn) giữ cơ chế kéo dữ liệu ấy để nối hai nguồn, lấy tối đa một số mục hoặc chia những mục đọc được thành từng lô.
