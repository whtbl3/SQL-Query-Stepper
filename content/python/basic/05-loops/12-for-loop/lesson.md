---
schema_version: 1
title: "Duyệt danh sách với for"
description: "Lấy từng phần tử và tính tổng tích lũy."
id: python-basic-for-loop
order: 13
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-boolean-operators"]
runtime_target: CPython 3.12
---

# Duyệt danh sách với for

## Cùng một việc cho nhiều phần tử

Bạn đã có danh sách giá nhưng chưa có tổng. Với ba món, có thể cộng trực tiếp ba vị trí. Đến khi giỏ có bốn món hoặc không có món nào, biểu thức viết riêng cho ba vị trí không còn phù hợp.

Ta muốn mô tả một công việc được áp dụng cho từng mục, bất kể có bao nhiêu mục. Vòng lặp `for` lấy lần lượt các phần tử từ một đối tượng có thể duyệt. Với danh sách, thứ tự lấy chính là thứ tự trong danh sách.

Trong `for price in prices:`, `prices` là nguồn dữ liệu và `price` là tên nhận từng phần tử. Bạn tự chọn tên này; Python không yêu cầu danh sách số nhiều phải đi với tên số ít. Ta đặt vậy để người đọc nhận ra một giá đang được lấy từ nhiều giá.

Phần thụt vào là thân vòng lặp. Cùng một dòng cộng được chạy nhiều lần, nhưng mỗi lần `price` nhận một giá trị khác. Tổng cần được giữ ở ngoài vòng lặp để các lượt dùng tiếp kết quả của nhau.

```text
Trước vòng lặp: total = 0
Lượt 1: price = 30 → total = 30
Lượt 2: price = 20 → total = 50
Lượt 3: price = 50 → total = 100
Hết phần tử → đi tiếp sau vòng lặp
```

## Theo dõi một lần chạy

```python
prices = [30, 20, 50]
total = 0
for price in prices:
    total = total + price
print(total)
```

```text
100
```

Hãy dừng sau món thứ hai. Giá vừa đọc là 20, còn tổng đã thành 50. Sang món cuối, giá đang đọc cũng là 50. Hai số trùng nhau nhưng giữ hai vai trò khác nhau.

## Vị trí in quyết định bạn đang xem gì

Đôi khi bạn muốn quan sát từng bước để biết tổng sai từ lượt nào. Đặt một lệnh in bên trong vòng lặp và một lệnh sau vòng lặp giúp phân biệt trạng thái đang hình thành với kết quả đã hoàn tất.

```python
total = 0
for price in [30, 20, 50]:
    total += price
    print("partial", total)
print("final", total)
```

```text
partial 30
partial 50
partial 100
final 100
```

Ba dòng `partial` cho ba lần cập nhật; dòng `final` chỉ chạy một lần sau khi hết nguồn. Nếu danh sách rỗng, không có dòng `partial`, nhưng `final 0` vẫn xuất hiện vì tổng đã được tạo trước vòng lặp.

## Vị trí của một dòng làm đổi cả kết quả

Nếu đặt `total = 0` bên trong thân vòng lặp, mỗi lượt sẽ xóa tổng trước đó. Kết quả cuối chỉ còn giá của món cuối. Nếu đặt `print(total)` trong vòng lặp, chương trình in các tổng tạm 30, 50, 100. Đặt nó ở ngoài như ví dụ thì chỉ in tổng hoàn tất.

Viết `total += price` là dạng cập nhật ngắn thường gặp cho phép cộng dồn này. Ta dùng dạng dài trước để nhìn rõ việc đọc tổng cũ rồi gán kết quả mới.

## Khi cần số lần hoặc vị trí

`for` không chỉ dành cho danh sách. `range(3)` cung cấp các số 0, 1, 2 để lặp ba lượt; điểm kết thúc 3 không được lấy. `range(1, 4)` cung cấp 1, 2, 3. Khi chỉ cần xử lý từng giá, không cần tạo chỉ số rồi dùng chỉ số để lấy lại giá.

Nếu cần cả vị trí lẫn giá trị, `enumerate(prices, start=1)` cung cấp từng cặp số thứ tự và giá. Ta có thể tách cặp bằng hai tên như cách tách tuple đã học. `zip(names, scores)` ghép từng cặp từ hai nguồn và mặc định dừng ở nguồn ngắn nhất; chỉ dùng khi hiểu rõ quan hệ giữa chúng.

Không nên thêm hoặc xóa mục trong chính danh sách đang duyệt khi chưa chủ động thiết kế việc đó. Vị trí các mục có thể thay đổi khiến việc xử lý khó theo dõi. Tạo danh sách kết quả riêng thường rõ ràng hơn.

`for` phù hợp khi công việc gắn với các phần tử của một nguồn. Nếu câu hỏi là “tiếp tục chừng nào điều kiện còn đúng”, chẳng hạn đếm ngược đến 0, ta sẽ dùng `while`.
