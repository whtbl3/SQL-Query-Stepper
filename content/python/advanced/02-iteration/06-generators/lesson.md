---
schema_version: 1
title: "Sinh giá trị với yield"
description: "Viết generator lọc bản ghi từng mục."
id: python-advanced-generators
order: 6
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-iterators"]
runtime_target: CPython 3.12
---

# Sinh giá trị với yield

## Chỉ tạo kết quả khi có người cần lấy

Một hàm làm sạch hàng triệu dòng có thể xây một danh sách kết quả rồi trả về. Nhưng nếu nơi gọi chỉ cần vài dòng đầu hoặc có thể xử lý từng dòng, việc chuẩn bị toàn bộ kết quả trước gây độ trễ và giữ dữ liệu không cần thiết.

**Generator** cho phép hàm cung cấp từng giá trị rồi tạm dừng, giữ trạng thái để tiếp tục ở yêu cầu kế tiếp. Từ khóa `yield` là điểm giao giá trị và tạm dừng. Nó khác `return`, vốn kết thúc lời gọi hàm thông thường.

```text
Gọi clean(lines) → nhận generator, chưa duyệt nguồn
        ↓ next
Đọc đến dòng hợp lệ → yield giá trị → tạm dừng
        ↓ next
Tiếp tục sau yield → tìm giá trị kế → tạm dừng
        ↓ hết nguồn
Generator kết thúc
```

Trong ví dụ, dòng chỉ có khoảng trắng bị loại. Dòng `" An "` được làm sạch thành `"An"` rồi giao cho người gọi. Hàm chưa cần xử lý Mai cho đến lần `next` tiếp theo. Đây là cách tính theo nhu cầu, thường gọi là lazy evaluation trong ngữ cảnh này.

Chỉ cần có `yield` trong thân, hàm trở thành generator function. Gọi hàm tạo đối tượng generator; thân được thực hiện khi bắt đầu tiêu thụ, không phải chạy hết ngay ở lời gọi tạo.

## Theo dõi một lần chạy

```python
def clean(lines):
    for line in lines:
        value = line.strip()
        if value:
            yield value

rows = clean([" ", " An ", "Mai"])
print(next(rows))
print(next(rows))
```

```text
An
Mai
```

Lần next đầu đi qua dòng chỉ có khoảng trắng và gặp An. Tại yield, hàm tạm dừng. Lần next sau tiếp tục từ vị trí đó và đọc Mai.

## Nhìn thời điểm thân generator bắt đầu chạy

Một lệnh in đầu thân giúp thấy lời gọi tạo generator chưa thực hiện ngay công việc. Các dòng bên ngoài được đặt trước và sau lần `next` để mốc thời gian xuất hiện rõ trong output.

```python
def values():
    print("body starts")
    yield 10
    print("body resumes")
    yield 20

stream = values()
print("created")
print(next(stream))
print(next(stream))
```

```text
created
body starts
10
body resumes
20
```

`created` xuất hiện trước `body starts`. Lần lấy thứ nhất chạy đến `yield 10` rồi dừng; lần lấy tiếp theo mới in `body resumes`. Vì vậy những thao tác và lỗi đặt trong thân thuộc thời gian tiêu thụ, không nhất thiết thuộc thời gian tạo generator.

## Kết quả không được giữ để tự đọc lại

Generator là một iterator nên sau khi tiêu thụ hết, vòng duyệt tiếp theo không tự phát lại dữ liệu. Muốn xử lý lại, tạo một generator mới từ nguồn có thể đọc lại hoặc lưu những kết quả cần giữ. Nếu nguồn ban đầu cũng là luồng đã cạn, chỉ gọi hàm mới chưa đủ để có dữ liệu trở lại.

Generator expression như `(line.strip() for line in lines)` có cùng ý tưởng tạo từng mục bằng một biểu thức ngắn. Dấu ngoặc tròn khác với ngoặc vuông của list comprehension ở thời điểm tạo kết quả. Chuyển nó thành `list(...)` lại yêu cầu lấy hết các mục và giữ chúng.

## Thời điểm thực hiện cũng là thời điểm phát hiện lỗi

Nếu phép xử lý một dòng gây lỗi, lỗi thường xuất hiện khi nơi gọi yêu cầu đến dòng đó. Việc tạo generator thành công không chứng minh mọi dữ liệu bên trong đã được kiểm tra. Đây là điều cần nhớ khi đặt khối `try` quanh lời gọi tạo mà quên quá trình duyệt.

Generator có thể giữ tham chiếu tới nguồn và biến cục bộ trong lúc tạm dừng. Khi nguồn liên quan tệp, hãy tổ chức vòng đời tệp để nó còn mở trong quá trình tiêu thụ và được đóng có chủ ý. Không nên dựa vào việc bộ gom rác sẽ dọn mọi tài nguyên đúng thời điểm mong muốn.

Ở bài này ta đã tách nguồn khỏi từng bước làm sạch và đầu ra. `itertools` tiếp theo cung cấp những khối ghép có sẵn để nối nguồn, lấy một phần và chia lô mà vẫn giữ cơ chế lấy từng mục.
