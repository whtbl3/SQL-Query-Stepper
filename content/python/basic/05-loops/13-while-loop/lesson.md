---
schema_version: 1
title: "Lặp theo điều kiện với while"
description: "Theo dõi điều kiện, giá trị thay đổi và lúc dừng vòng lặp."
id: python-basic-while-loop
order: 14
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-for-loop"]
runtime_target: CPython 3.12
---

# Lặp theo điều kiện với while

## Số lượt có thể phụ thuộc vào trạng thái

Với `for`, nguồn dữ liệu quyết định còn phần tử để xử lý hay không. Một số công việc lại phụ thuộc vào trạng thái đang thay đổi. Đồng hồ đếm ngược tiếp tục khi còn thời gian; một chương trình tương tác có thể tiếp tục đến khi người dùng yêu cầu thoát.

Ta cần kiểm tra một điều kiện trước mỗi lượt. `while remaining > 0:` yêu cầu thực hiện phần thân chừng nào `remaining` còn lớn hơn 0. Sau khi hết thân, chương trình quay lại kiểm tra điều kiện, không tự chuyển sang số tiếp theo như khi duyệt danh sách.

```text
remaining = 3
      ↓
remaining > 0? ── sai ──▶ in Go, kết thúc
      │ đúng
      ▼
in remaining
      ↓
giảm remaining đi 1
      └──────────▶ quay lại kiểm tra
```

Ba phần cần nhìn cùng nhau là giá trị ban đầu, điều kiện tiếp tục và cách trạng thái thay đổi. Nếu một phần thiếu, vòng lặp có thể không chạy hoặc chạy mãi. Trong ví dụ, `remaining -= 1` tương đương `remaining = remaining - 1` đối với số nguyên.

Đây là mô phỏng đếm số, không phải đồng hồ đo thời gian thật. Mỗi lượt in ngay khi được thực thi; chương trình chưa có yêu cầu chờ một giây giữa các số.

## Theo dõi một lần chạy

```python
remaining = 3
while remaining > 0:
    print(remaining)
    remaining -= 1
print("Go")
```

```text
3
2
1
Go
```

Theo dõi lượt cuối. Python thấy 1 lớn hơn 0, in 1 rồi giảm còn 0. Nó quay lên kiểm tra lần nữa. Chỉ sau lần kiểm tra sai đó, chương trình mới đi đến dòng in Go.

## Điều kiện được kiểm tra trước cả lượt đầu

Một chương trình đếm ngược có thể nhận 0 ngay từ đầu. Trường hợp ấy giúp nhìn rõ `while` khác với ý tưởng “cứ làm một lần rồi xem có tiếp tục không”. Câu lệnh sau vòng lặp vẫn có thể chạy dù thân chưa chạy lần nào.

```python
remaining = 0
while remaining > 0:
    print("inside", remaining)
    remaining -= 1
print("outside", remaining)
```

```text
outside 0
```

Không có dòng nào bắt đầu bằng `inside`. Đây là hành vi đúng của điều kiện đã viết, không phải vòng lặp bị lỗi. Khi một vòng lặp không làm gì, kiểm tra giá trị ban đầu và điều kiện trước khi tìm vấn đề trong thân.

## Lần kiểm tra cuối cũng quan trọng

Khi `remaining` là 1, điều kiện đúng, chương trình in 1 rồi giảm xuống 0. Nó quay lên kiểm tra lần nữa, nhận kết quả sai và mới đi đến `print("Go")`. Vì vậy có ba lượt chạy thân nhưng bốn lần kiểm tra điều kiện nếu bắt đầu ở 3.

Nếu bắt đầu ở 0, thân không chạy lần nào. `while` không bảo đảm có ít nhất một lượt. Đây là lý do cần nghĩ về giá trị đầu vào trước khi dựa vào một tên chỉ được tạo bên trong vòng lặp.

## Một vòng lặp không tự biết khi nào nên dừng

Nếu bỏ dòng giảm, `remaining` vẫn là 3 sau mọi lượt và điều kiện luôn đúng. Khi chạy ở terminal, có thể ngắt một chương trình như vậy bằng Ctrl+C. Nhưng sửa lỗi phải quay lại tìm trạng thái nào đáng lẽ cần thay đổi, không chỉ tìm cách dừng chương trình đang mắc kẹt.

Điều kiện cũng có thể thay đổi do dữ liệu nhập mới, không nhất thiết do phép trừ. Với chương trình đọc lệnh, mỗi lượt cần đọc lại lệnh; nếu chỉ đọc trước vòng lặp rồi không cập nhật, người dùng không có cơ hội đưa lựa chọn mới.

Trong ví dụ này, `for` và `range` cũng có thể đếm ngược. Ta dùng `while` để nhìn rõ cơ chế điều kiện. Chọn công cụ dựa vào điều điều khiển sự tiếp tục, không dựa vào quan niệm rằng một loại vòng lặp luôn tốt hơn loại kia. Bài sau sẽ xử lý nhu cầu dừng sớm hoặc bỏ qua riêng một lượt.
