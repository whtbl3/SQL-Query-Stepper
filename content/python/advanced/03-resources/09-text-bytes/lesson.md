---
schema_version: 1
title: "Văn bản, bytes và UTF-8"
description: "Chuyển văn bản sang byte và xử lý byte UTF-8 sai."
id: python-advanced-text-bytes
order: 9
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-context-managers"]
runtime_target: CPython 3.12
---

# Văn bản, bytes và UTF-8

## Chữ trên màn hình phải có cách biểu diễn để lưu

Trong Python, bạn có thể thao tác với chuỗi `"é"` mà không cần nghĩ tới byte. Nhưng tệp và đường truyền cần một biểu diễn cụ thể. Nếu bên ghi và bên đọc không thống nhất cách mã hóa, cùng dữ liệu byte có thể bị đọc sai hoặc không giải mã được.

`str` biểu diễn văn bản Unicode. `bytes` biểu diễn dãy giá trị byte. **Encoding** là quy tắc chuyển từ văn bản sang byte; **decoding** đi theo chiều ngược lại. UTF-8 là một cách mã hóa Unicode được sử dụng rộng rãi và được chọn rõ trong các tệp của khóa học.

```text
str "é"
    ↓ encode("utf-8")
bytes b'\xc3\xa9'
    ↓ decode("utf-8")
str "é"
```

Một ký tự không nhất thiết là một byte. Chữ trong ví dụ được biểu diễn bằng hai byte UTF-8. Vì vậy giới hạn “100 byte” trong một giao thức không đồng nghĩa với “100 ký tự” của văn bản. Cần xác định đơn vị trước khi cắt hoặc đếm dữ liệu.

Trong các bài tệp, `encoding="utf-8"` đã giao việc chuyển đổi này cho đối tượng tệp văn bản. Bây giờ ta tách hai bước ra để nhìn thấy điều đang xảy ra.

## Theo dõi một lần chạy

```python
text = "é"
payload = text.encode("utf-8")
print(len(text))
print(len(payload))
print(payload.decode("utf-8"))
```

```text
1
2
é
```

Ví dụ đo cùng dữ liệu ở hai dạng. Dạng str có độ dài 1. Dạng UTF-8 có hai byte. Sau decode, chữ hiện lại như ban đầu. Hai phép đo trả lời hai câu hỏi khác nhau.

## Biểu diễn bytes khác văn bản đã giải mã

Khi ghi log, tiền tố `b` và những escape là dấu hiệu bạn đang nhìn biểu diễn bytes. Ví dụ in hai cách chuyển thường bị nhầm. Cả hai cho chuỗi khi đưa vào `print`, nhưng nội dung của chúng không cùng ý nghĩa.

```python
payload = "é".encode("utf-8")
print(str(payload))
print(payload.decode("utf-8"))
```

```text
b'\xc3\xa9'
é
```

Dòng đầu mô tả đối tượng byte, hữu ích khi cần nhìn dữ liệu nhị phân. Dòng sau phục hồi chữ để người dùng đọc. Khi tên người xuất hiện thành một dãy escape trên báo cáo, cần kiểm tra bạn đã decode đúng ranh giới hay chỉ dùng biểu diễn gỡ lỗi của đối tượng.

## Len đang đếm loại phần tử nào?

`len(text)` trong ví dụ cho 1 vì chuỗi có một mã ký tự Unicode. `len(payload)` cho 2 vì đối tượng bytes có hai byte. Với một số chữ ghép hoặc biểu tượng, một ký tự người dùng nhìn thấy có thể gồm nhiều mã ký tự. Do đó ngay cả độ dài `str` cũng không luôn bằng số ký tự cảm nhận trên màn hình.

Cắt bytes tùy ý có thể tách giữa một chuỗi byte của cùng ký tự UTF-8. Phần còn lại khi đó có thể gây `UnicodeDecodeError`. Với văn bản, hãy giải mã đúng trước khi thao tác theo ký tự, trừ khi bạn đang chủ động xử lý giao thức nhị phân hoặc giải mã theo luồng.

## Đừng chữa lỗi mã hóa bằng cách bỏ dữ liệu một cách vô thức

Tùy chọn bỏ qua lỗi giải mã có thể làm chương trình chạy tiếp, nhưng những byte không đọc được sẽ biến mất. Với tên, mã định danh hoặc nội dung cần giữ chính xác, đó có thể là mất dữ liệu. Trước hết hãy xác định encoding thật từ hợp đồng nguồn hoặc thông tin đi kèm.

`str(payload)` không tương đương `payload.decode("utf-8")`. Với bytes, `str` tạo biểu diễn văn bản của đối tượng, thường còn tiền tố `b` và escape, chứ không tự đọc nội dung theo encoding mong muốn. Chọn đúng thao tác để khỏi đưa biểu diễn gỡ lỗi vào báo cáo.

Một quy tắc tổ chức hữu ích là làm việc bằng `str` trong phần xử lý văn bản, rồi encode hoặc decode ở ranh giới đã xác định. Nhờ đó phép làm sạch, so sánh và định dạng không phải liên tục đoán mình đang nhận chữ hay byte.
