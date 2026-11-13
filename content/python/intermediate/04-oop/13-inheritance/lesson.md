---
schema_version: 1
title: "Kế thừa, ghi đè và super"
description: "Tái sử dụng một phương thức rồi bổ sung hành vi ở lớp con."
id: python-intermediate-inheritance
order: 13
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-composition"]
runtime_target: CPython 3.12
---

# Kế thừa, ghi đè và super

## Một biến thể chỉ thay đổi một phần quy tắc

Một đơn thông thường tính tiền bằng giá nhân số lượng. Một loại đơn khác có cùng phép tính nhưng cộng thêm phí cố định. Chép lại toàn bộ lớp khiến quy tắc chung bị lặp; thay đổi cách tính cơ bản sau này phải tìm sửa nhiều bản.

**Kế thừa** cho phép lớp con sử dụng hành vi từ lớp cha và cung cấp phiên bản riêng cho một số phương thức. Trong `class FeeOrder(Order)`, `FeeOrder` là lớp con của `Order`. Nó giữ cùng giao diện tính tổng nhưng điều chỉnh kết quả.

```text
FeeOrder.total(price, quantity)
            ↓ super().total(...)
Phép tính cơ bản của Order
            ↓ trả tiền hàng
Cộng phí 3
            ↓ trả tổng của loại đơn có phí
```

Việc định nghĩa `total` trong lớp con gọi là ghi đè. Khi gọi phương thức qua một đối tượng `FeeOrder`, Python chọn phiên bản phù hợp với lớp của đối tượng. `super()` cho phép tiếp tục tìm phương thức theo thứ tự phân giải kế thừa; trong ví dụ một lớp cha này, lời gọi đi đến `Order.total`.

Ta không cần khởi tạo thêm một đối tượng cha để tính phần cơ bản. Lời gọi qua `super()` vẫn phục vụ đối tượng hiện tại.

## Theo dõi một lần chạy

```python
class Order:
    def total(self, price, quantity):
        return price * quantity
class FeeOrder(Order):
    def total(self, price, quantity):
        return super().total(price, quantity) + 3
print(FeeOrder().total(30, 2))
```

```text
63
```

Với 30 và 2, lời gọi super trả 60 trước. FeeOrder mới cộng 3 để ra 63. Nếu công thức cơ sở thay đổi, lời gọi qua super tiếp tục lấy kết quả từ công thức chung.

## Giao diện chung giúp nơi gọi không cần phân loại

Một vòng lặp có thể gọi `total` trên cả đơn thường và đơn có phí. Ví dụ này giữ cùng dữ liệu đầu vào và để mỗi đối tượng thực hiện phiên bản phương thức của mình. Nơi gọi chỉ phụ thuộc vào giao diện đã thống nhất.

```python
class Order:
    def total(self, price, quantity):
        return price * quantity

class FeeOrder(Order):
    def total(self, price, quantity):
        return super().total(price, quantity) + 3

for order in [Order(), FeeOrder()]:
    print(order.total(30, 2))
```

```text
60
63
```

Kết quả 60 và 63 đến từ hai quy tắc bên trong, không phải một `if` ở vòng lặp để xét tên lớp. Khả năng thay thế này có giá trị khi lớp con giữ lời hứa của giao diện. Nếu đổi kiểu kết quả hoặc cách gọi, lợi ích dùng chung sẽ bị phá vỡ.

## Giữ lời hứa của lớp cha

Nơi gọi đang kỳ vọng `total(price, quantity)` trả một con số. Lớp con có thể thêm phí nhưng nên giữ giao diện và ý nghĩa có thể sử dụng thay thế. Nếu lớp con đổi sang yêu cầu ba đối số bắt buộc hoặc chỉ in kết quả, mã dùng `Order` trước đó có thể không còn dùng được với nó.

Không phải mọi quan hệ dùng chung vài dòng mã đều là quan hệ kế thừa tốt. Một báo cáo dùng bộ định dạng không phải “một loại bộ định dạng”, nên composition ở bài trước diễn tả đúng hơn. Hãy nhìn mối quan hệ của các khái niệm trước khi chọn cơ chế tái sử dụng.

## Tránh gọi lại chính phiên bản đang chạy

Nếu bên trong `FeeOrder.total` viết `self.total(...)` để tìm phép tính cơ bản, lời gọi lại chọn phương thức của `FeeOrder` và có thể lặp đệ quy vô hạn. `super().total(...)` thể hiện ý định dùng bước tiếp theo trong chuỗi kế thừa.

Với nhiều lớp và nhiều nhánh kế thừa, thứ tự tìm phức tạp hơn mô hình “đi thẳng lên cha”. Chưa cần dùng đa kế thừa trong dự án này. Một cấu trúc lớp nông, vai trò rõ và giao diện ổn định sẽ dễ kiểm tra hơn một cây lớp lớn chỉ để tiết kiệm vài dòng.

Ví dụ phí 3 là quy tắc minh họa, không phải hướng dẫn tính phí thực tế cho mọi đơn rỗng. Quy tắc cần được định nghĩa trước rồi viết kiểm thử. Bài tiếp theo tự động hóa những đối chiếu để việc sửa lớp hoặc hàm không âm thầm thay kết quả cũ.
