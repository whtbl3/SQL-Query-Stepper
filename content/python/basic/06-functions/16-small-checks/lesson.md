---
schema_version: 1
title: "Kiểm tra hàm bằng ví dụ nhỏ"
description: "Chọn trường hợp kiểm tra có kết quả tính tay và tra mô tả hàm."
id: python-basic-small-checks
order: 17
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-functions"]
runtime_target: CPython 3.12
---

# Kiểm tra hàm bằng ví dụ nhỏ

## Chạy được chưa có nghĩa là tính đúng

Một hàm có thể chạy xong mà không báo lỗi nhưng vẫn trả sai kết quả. Nếu công thức bỏ quên món cuối, Python không biết ý định của bạn để phát hiện. Ta cần đối chiếu hành vi thật với kết quả đã biết trước.

Bắt đầu bằng dữ liệu nhỏ là một cách rất hiệu quả. Với giỏ rỗng, tổng phải là 0. Với một món giá 30, tổng phải là 30. Bạn có thể xác định hai kết quả mà không cần chạy chương trình, rồi dùng chúng làm mốc kiểm tra.

Đừng chỉ chọn các ví dụ thuận lợi có nhiều phần tử. Giỏ rỗng kiểm tra việc hàm có trả được kết quả khi thân vòng lặp không chạy. Giỏ một món kiểm tra lần cập nhật đầu. Giỏ nhiều món kiểm tra việc các lượt có giữ và cộng tiếp tổng cũ hay không.

```text
Yêu cầu công việc
      ↓
Chọn đầu vào nhỏ → tính kết quả mong đợi
      ↓
Chạy hàm với cùng đầu vào
      ↓
Đối chiếu kết quả thật với kết quả mong đợi
```

Kết quả mong đợi phải đến từ yêu cầu, không phải chép từ kết quả mà chương trình hiện tại vừa in. Nếu chép theo chương trình, lỗi có thể trở thành điều bạn vô tình coi là đúng.

## Theo dõi một lần chạy

```python
def total_price(prices):
    total = 0
    for price in prices:
        total += price
    return total

print(total_price([]))
print(total_price([30]))
```

```text
0
30
```

Với giỏ rỗng, lệnh trong for không chạy và return vẫn phải có một giá trị hợp lệ. Với giỏ một món, tổng phải bằng đúng giá của món đó.

## Một trường hợp nhỏ làm lộ khởi tạo sai

Giả sử tổng vô tình bắt đầu ở 1. Ví dụ sau vẫn chạy hợp lệ về cú pháp, nhưng đối chiếu với kết quả tính tay làm sai lệch hiện rõ. Dòng in cuối không sửa hàm; nó chỉ cho thấy điều kỳ vọng chưa được đáp ứng.

```python
def total_price(prices):
    total = 1
    for price in prices:
        total += price
    return total

actual = total_price([])
expected = 0
print(actual)
print(actual == expected)
```

```text
1
False
```

Hàm trả 1 và phép đối chiếu sai. Với đầu vào rỗng, không có phần tử nào gây nhiễu việc phân tích, nên ta có thể tập trung ngay vào giá trị khởi tạo. Đây là ví dụ cố ý có lỗi logic để giải thích cách kiểm tra, không phải phiên bản hàm dùng cho dự án.

## Dùng kết quả sai để khoanh vùng

Nếu giỏ rỗng báo tên `total` chưa tồn tại, có thể việc tạo `total` đang nằm trong vòng lặp. Nếu giỏ nhiều món chỉ cho giá cuối, có thể tổng bị đặt lại mỗi lượt. Nếu hàm trả sau món đầu, hãy xem vị trí `return`. Mỗi trường hợp nhỏ làm lộ một phần cấu trúc cần kiểm tra.

Các phép thử không chứng minh hàm đúng với mọi dữ liệu có thể có. Chúng giúp tăng độ tin cậy ở những hành vi đã xác định. Một giới hạn như “giá luôn là số nguyên không âm” cũng cần được nói rõ. Nếu muốn chấp nhận chuỗi hoặc xử lý số âm, yêu cầu và cách kiểm tra phải thay đổi tương ứng.

## Đọc tài liệu sau khi đã có câu hỏi

Python có sẵn `sum(prices)` cho nhu cầu cộng các số. Ta tự viết vòng lặp để hiểu quá trình tích lũy, rồi có thể dùng công cụ sẵn có khi mục đích đã rõ. Trong phiên tương tác, `help(sum)` cho biết cách gọi và hành vi của hàm. Việc tra tài liệu sẽ dễ hơn khi bạn đang hỏi cụ thể “giỏ rỗng được xử lý ra sao?” thay vì cố đọc thuộc cả trang.

Bạn cũng có thể mô tả hàm bằng một chuỗi ngay đầu thân, gọi là docstring. Mô tả hữu ích nói rõ hàm nhận gì, trả gì và điều kiện của dữ liệu. Nó không cần nhắc lại từng dòng mã.

Ở Intermediate, những đối chiếu hiện đang quan sát bằng mắt sẽ được viết thành kiểm thử tự động với `unittest`. Trước đó, bài tổng hợp Basic kết hợp hàm, danh sách và điều kiện thành một báo cáo hoàn chỉnh.
