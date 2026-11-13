---
schema_version: 1
title: "Kiểm soát thuộc tính với property"
description: "Giữ cú pháp gán thuộc tính và kiểm tra dữ liệu trước khi lưu."
id: python-advanced-properties
order: 2
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-references-copying"]
runtime_target: CPython 3.12
---

# Kiểm soát thuộc tính với property

## Một thuộc tính công khai có thể cần giữ quy tắc

Một đơn hàng không nên có số lượng âm. Kiểm tra trong `__init__` giúp lúc tạo, nhưng sau đó người dùng lớp vẫn có thể gán `order.quantity = -1`. Nếu mọi nơi gọi phải tự kiểm tra, quy tắc bị phân tán và dễ bỏ sót.

Ta muốn giữ giao diện đọc và gán thuộc tính quen thuộc, đồng thời tập trung việc kiểm tra vào một chỗ. **Property** cho phép một thao tác truy cập thuộc tính đi qua phương thức mà lớp định nghĩa.

```text
order.quantity = giá trị mới
             ↓
      phương thức setter
        ├─ không hợp lệ → báo lỗi, giữ giá trị cũ
        └─ hợp lệ → lưu vào _quantity

đọc order.quantity → getter → đọc _quantity
```

`@property` đánh dấu phương thức đọc, thường gọi là getter. `@quantity.setter` bổ sung cách xử lý phép gán. Đây là cú pháp decorator; bài này giới thiệu cách sử dụng công cụ có sẵn cho thuộc tính, còn chương decorator sẽ giải thích cơ chế bọc và thay thế đối tượng hàm.

Tên `_quantity` là nơi lưu trạng thái nội bộ theo quy ước. Getter và setter dùng tên khác với `quantity` để tránh việc đọc hoặc gán lại chính property rồi gọi đệ quy mãi.

## Theo dõi một lần chạy

```python
class Order:
    def __init__(self, quantity):
        self.quantity = quantity

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        if value < 0:
            raise ValueError("negative quantity")
        self._quantity = value

order = Order(2)
try:
    order.quantity = -1
except ValueError:
    print(order.quantity)
```

```text
2
```

Order(2) gán qua setter và lưu 2. Khi thử gán -1, setter phát sinh lỗi trước khi đụng tới _quantity. Khối except đọc lại giá trị cũ và thấy 2.

## Property có thể biểu diễn một giá trị dẫn xuất

Không phải property nào cũng cần lưu một bản dữ liệu riêng. Tổng tiền có thể được tính từ giá và số lượng mỗi lần đọc. Ví dụ không cung cấp setter cho tổng, vì ghi trực tiếp vào một kết quả dẫn xuất sẽ làm quan hệ với dữ liệu gốc khó hiểu.

```python
class Order:
    def __init__(self, price, quantity):
        self.price = price
        self.quantity = quantity

    @property
    def total(self):
        return self.price * self.quantity

order = Order(30, 2)
print(order.total)
order.quantity = 3
print(order.total)
```

```text
60
90
```

Khi số lượng đổi, lần đọc tổng mới cho 90 thay vì 60. Không có một biến tổng cũ cần đồng bộ thủ công. Đây là phép tính nhỏ phù hợp với dạng thuộc tính; nếu việc đọc có thể gọi mạng hoặc mất nhiều thời gian, một phương thức rõ ràng thường dễ dự đoán hơn.

## Khởi tạo và cập nhật đi qua cùng quy tắc

Trong `__init__`, dòng `self.quantity = quantity` đi qua setter giống phép gán sau này. Vì thế kiểm tra không bị viết hai lần. Setter kiểm tra trước khi lưu, nên khi gán -1 gây `ValueError`, giá trị hợp lệ 2 vẫn còn nguyên và được in trong ví dụ.

Quy tắc minh họa mới kiểm tra dấu. Nếu yêu cầu số lượng phải là số nguyên, cần quy định và kiểm tra thêm kiểu được chấp nhận. Một property không tự biết mọi điều kiện nghiệp vụ chỉ vì nó có setter. Điều được bảo đảm luôn phải khớp mã kiểm tra thực sự.

## Khi nào property làm giao diện rõ hơn?

Property phù hợp với dữ liệu mà người dùng lớp vẫn nên đọc như một thuộc tính. Nó có thể kiểm tra cập nhật hoặc tính một giá trị dẫn xuất đơn giản. Một tác vụ tốn thời gian, gọi mạng hay có nhiều tác dụng phụ thường nên mang dạng phương thức rõ ràng hơn, để người gọi không ngỡ rằng mình chỉ đang đọc dữ liệu.

Nếu không định nghĩa setter, phép gán thông thường vào property sẽ bị từ chối. Điều này giúp tạo giao diện chỉ đọc, nhưng không làm cả đối tượng bất biến hay biến dấu gạch dưới thành cơ chế bảo mật. Mã khác vẫn cần tôn trọng giao diện đã công bố.

Property cho phép thay đổi cách lưu bên trong mà giữ cách gọi phía ngoài. Tuy nhiên, cần giữ hành vi ổn định, đặc biệt loại lỗi và ý nghĩa của dữ liệu. Bài sau mở rộng cách một lớp phối hợp với những thao tác Python quen thuộc như `repr` và `==`.
