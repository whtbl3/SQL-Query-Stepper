---
schema_version: 1
title: "Duck typing và thay thế thành phần"
description: "Viết hàm dựa trên hành vi mà đối tượng cung cấp."
id: python-advanced-duck-typing
order: 4
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-special-methods"]
runtime_target: CPython 3.12
---

# Duck typing và thay thế thành phần

## Hàm cần một khả năng, hay cần đúng một lớp?

Hàm gửi thông báo có thể ghi ra tệp thật khi chạy và ghi vào bộ nhớ khi kiểm thử. Nếu nó chỉ chấp nhận đúng lớp tệp trên ổ đĩa, việc kiểm thử bị kéo theo nhu cầu tạo tệp dù điều cần xem chỉ là chuỗi đã ghi.

Ta có thể đặt yêu cầu nhỏ hơn, đối tượng đích phải cung cấp `write(text)` với hành vi phù hợp. Hàm không cần biết đối tượng được tạo từ lớp nào. Cách tập trung vào giao thức và khả năng sử dụng thay vì yêu cầu cùng một cây kế thừa thường được gọi là **duck typing**.

```text
send(target, message)
        ↓ yêu cầu write(text)
        ├── tệp văn bản → ghi ra tệp
        └── StringIO   → giữ trong bộ nhớ
```

Trong ví dụ, `StringIO` hỗ trợ `write` nên có thể đóng vai trò đích. `getvalue()` cho phép đọc lại toàn bộ nội dung đã giữ để kiểm tra. Hàm `send` không gọi `getvalue`; thao tác đó thuộc nơi sử dụng đích cụ thể.

Đây là cùng ý tưởng giao diện đã gặp ở composition. Khi báo cáo gọi bộ định dạng, nó cũng quan tâm hành vi `render` hơn là cấu trúc bên trong của lớp thực hiện.

## Theo dõi một lần chạy

```python
from io import StringIO
def send(target, message):
    target.write(message + "\n")

memory = StringIO()
send(memory, "ready")
print(memory.getvalue(), end="")
```

```text
ready
```

StringIO nhận dòng qua write. Sau lời gọi, getvalue đọc nội dung đã giữ. Hàm send không gọi getvalue, nên nơi nhận khác chỉ cần thực hiện hợp đồng write.

## Một đối tượng do mình tạo cũng có thể làm đích

Ta không cần kế thừa từ lớp tệp để cung cấp giao diện ghi văn bản. Đối tượng dưới đây giữ các đoạn đã nhận vào danh sách. Nó phục vụ đúng phần giao thức mà hàm `send` dùng, nên có thể thay `StringIO` trong tình huống này.

```python
class Collector:
    def __init__(self):
        self.parts = []

    def write(self, text):
        self.parts.append(text)
        return len(text)

def send(target, message):
    target.write(message + "\n")

target = Collector()
send(target, "ready")
print("".join(target.parts), end="")
```

```text
ready
```

`send` không biết đến `parts`; đó là chi tiết của Collector và chỉ nơi kiểm tra dùng đến. `write` trả số ký tự đã nhận theo giao diện ghi văn bản quen thuộc, dù `send` hiện không dùng kết quả ấy. Giao diện càng rõ, việc thay đích càng dễ kiểm chứng.

## Có cùng tên phương thức vẫn chưa đủ

Một đích ghi nhị phân có thể cũng có `write`, nhưng yêu cầu `bytes` thay vì `str`. Truyền chuỗi văn bản vào sẽ không đáp ứng giao thức đó. Hành vi tương thích gồm kiểu dữ liệu, ý nghĩa kết quả, cách báo lỗi và tác dụng phụ, không chỉ có một thuộc tính mang đúng tên.

Nếu hàm cần đích luôn mở trong lúc gọi, điều kiện đó cũng thuộc hợp đồng. `send` ở đây không tự đóng đích vì nó không tạo và không sở hữu vòng đời đích. Nơi mở tệp sẽ quản lý bằng `with`. Quyền sở hữu tài nguyên cần rõ ràng để một thành phần không vô tình đóng tài nguyên mà phần khác còn dùng.

## Giữ lỗi ở nơi có thể hiểu nó

Không cần viết chuỗi `isinstance` cho mọi lớp có thể ghi. Giao diện nhỏ giúp mở rộng sang đích mới mà không sửa hàm. Nhưng cũng không nên bắt mọi lỗi truy cập rồi im lặng, vì như vậy đối tượng không tương thích trông giống một lần ghi thành công.

Type hint có thể mô tả giao diện để công cụ kiểm tra hỗ trợ người viết. Chẳng hạn `Protocol` trong `typing` diễn tả những phương thức cần có mà không buộc các lớp phải kế thừa trực tiếp. Các chú thích ấy không tự kiểm tra mọi đối tượng lúc chạy; giao diện vẫn cần được triển khai đúng.

Bài học thực tế là xác định phần nhỏ nhất mà hàm thực sự sử dụng. Tiếp theo, giao thức duyệt sẽ cho thấy một khả năng chung khác, nhiều loại nguồn có thể cung cấp từng mục cho cùng một vòng `for`.
