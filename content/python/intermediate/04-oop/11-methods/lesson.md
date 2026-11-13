---
schema_version: 1
title: "Thuộc tính, self và phương thức"
description: "Khởi tạo thuộc tính và tính kết quả cho đúng instance."
id: python-intermediate-methods
order: 11
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-classes"]
runtime_target: CPython 3.12
---

# Thuộc tính, self và phương thức

## Tạo một đơn hàng ở trạng thái có thể dùng được

Với lớp trống, bạn có thể quên gán giá trước khi tính tổng. Nếu nhiều nơi cùng tạo đơn, mỗi nơi lại phải nhớ các bước chuẩn bị. Ta muốn một cách tạo nhất quán, sao cho sau khi nhận được đối tượng, các thông tin thiết yếu đã có.

`__init__` là phương thức khởi tạo trạng thái, được gọi trong quá trình tạo đối tượng thông thường. Với `Order(30)`, giá 30 được chuyển vào để thiết lập `self.price`. `__init__` không trả về đối tượng mới bằng `return`; ở mức này, hãy hiểu nó là bước chuẩn bị đối tượng đang được tạo.

```text
Order(30)
    ↓
Đối tượng mới được khởi tạo
self trỏ tới đối tượng đó
self.price nhận 30
    ↓
order tham chiếu đối tượng đã sẵn sàng
```

**Phương thức** là hàm được định nghĩa trong lớp và có thể được gọi gắn với đối tượng. Khi gọi `order.total(2)`, Python truyền đối tượng `order` vào tham số đầu `self`, còn 2 vào `quantity`. Tên `self` là quy ước rất quan trọng để người đọc nhận ra đối tượng đang được thao tác.

Như vậy nơi gọi không cần truyền giá lại mỗi lần. Giá là trạng thái của đơn, còn số lượng là dữ liệu của lần tính hiện tại theo thiết kế ví dụ.

## Theo dõi một lần chạy

```python
class Order:
    def __init__(self, price):
        self.price = price

    def total(self, quantity):
        return self.price * quantity

order = Order(30)
print(order.total(2))
```

```text
60
```

Order(30) khởi tạo price trước khi phần còn lại của chương trình dùng đối tượng. Đến order.total(2), self là order, quantity là 2. Phương thức đọc 30 từ self.price và trả 60.

## Cùng phương thức nhưng đọc trạng thái của từng đơn

Một phương thức không có một giá dùng chung mặc định cho mọi thể hiện. Khi gọi qua từng đối tượng, `self` trỏ tới đối tượng nhận lời gọi đó. Ví dụ giữ số lượng bằng 2 và thay giá riêng để thấy sự khác biệt.

```python
class Order:
    def __init__(self, price):
        self.price = price

    def total(self, quantity):
        return self.price * quantity

first = Order(30)
second = Order(25)
print(first.total(2))
print(second.total(2))
```

```text
60
50
```

Hai lời gọi dùng cùng mã phương thức nhưng kết quả là 60 và 50. Dữ liệu đến từ đối tượng đang nhận lời gọi. Đây là lý do không cần viết hai hàm khác nhau chỉ vì hai đơn có giá khác nhau, và cũng không cần đưa giá vào biến toàn cục.

## Thuộc tính và biến cục bộ có vai trò khác nhau

Trong `total`, `quantity` là tham số cục bộ của lần gọi. `self.price` là thuộc tính có thể được dùng lại ở những lời gọi sau khi đối tượng còn tồn tại. Nếu viết `price = price` trong `__init__`, bạn chỉ gán lại tên cục bộ và chưa lưu giá vào đối tượng. Dấu `self.` thể hiện rõ điều cần tồn tại cùng đơn hàng.

Hàm `total` trả kết quả thay vì in. Nhờ đó chương trình có thể dùng cùng kết quả cho màn hình, báo cáo JSON hoặc phép kiểm thử. Hướng đối tượng không làm mất nguyên tắc tách tính toán khỏi hiển thị đã học ở Basic.

## Dữ liệu nào thuộc từng đối tượng?

Thuộc tính được gán qua `self` trong `__init__` thường dùng cho trạng thái riêng của từng thể hiện. Nếu đặt một danh sách ở ngay thân lớp rồi mọi đối tượng cùng sửa nó, bạn có thể vô tình dùng chung dữ liệu. Danh sách các dòng của từng đơn nên được tạo trong quá trình khởi tạo từng đơn khi yêu cầu là độc lập.

Tên bắt đầu bằng một gạch dưới như `_price` thể hiện quy ước nội bộ, không phải một khóa bảo mật ngăn truy cập. Advanced sẽ dùng property khi cần kiểm tra một phép gán thuộc tính. Hiện tại, điều quan trọng là thiết kế trạng thái và thao tác sao cho người gọi hiểu nghĩa.

Một đối tượng không cần tự làm mọi việc. Khi cần đổi cách trình bày báo cáo, ta có thể giao phần đó cho một đối tượng khác. Bài composition sẽ phát triển cách phối hợp ấy.
