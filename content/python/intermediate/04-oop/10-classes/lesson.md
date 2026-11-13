---
schema_version: 1
title: "Lớp và đối tượng đầu tiên"
description: "Phân biệt một lớp với các đối tượng được tạo từ lớp."
id: python-intermediate-classes
order: 10
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-json-data"]
runtime_target: CPython 3.12
---

# Lớp và đối tượng đầu tiên

## Khi nhiều bản ghi có cùng vai trò

Bạn đã dùng dictionary để nhóm thông tin. Một đơn hàng có thể giữ giá, số lượng và trạng thái. Khi chương trình có nhiều đơn, bạn bắt đầu cần quy tắc chung cho cách tạo đơn và những thao tác mà mỗi đơn có thể thực hiện.

Hàm và dictionary vẫn có thể giải quyết nhiều việc. Hướng đối tượng trở nên hữu ích khi muốn mô tả một loại đối tượng có trạng thái cùng hành vi liên quan, rồi tạo nhiều đối tượng theo mô tả đó. **Lớp**, hay class, cung cấp mô tả ấy; một **thể hiện**, hay instance, là đối tượng cụ thể được tạo từ lớp.

```text
Lớp Order
    ├── first  → một đơn cụ thể, total = 30
    └── second → một đơn khác, total = 25
```

Lớp không phải một đơn hàng duy nhất dùng chung cho tất cả. Trong ví dụ, `Order()` được gọi hai lần, tạo hai đối tượng riêng. `first.total` và `second.total` là dữ liệu gắn với từng đối tượng, gọi là thuộc tính.

Ta bắt đầu bằng một lớp rỗng để nhìn rõ sự phân biệt này. `pass` là câu lệnh không làm gì, dùng để có một thân hợp lệ khi chưa thêm hành vi. Nó không phải lời yêu cầu Python tự hoàn thiện lớp.

## Theo dõi một lần chạy

```python
class Order:
    pass
first = Order()
second = Order()
first.total = 30
second.total = 25
print(first.total)
print(second.total)
```

```text
30
25
```

Hai lời gọi Order tạo first và second. Khi ghi first.total, dữ liệu đi vào đối tượng first. Khi ghi second.total, đối tượng kia nhận giá khác. Hai dòng in cho thấy thuộc tính thuộc về từng đơn.

## Hai tên chưa chắc là hai đơn hàng

Số tên trong chương trình không quyết định số đối tượng. Ta tạo một đơn rồi gán thêm tên cho nó để nhìn lại quy tắc tham chiếu trong bối cảnh lớp tự định nghĩa. Không có lời gọi `Order()` thứ hai ở đây.

```python
class Order:
    pass

first = Order()
first.total = 30
alias = first
alias.total = 50
print(first.total)
print(first is alias)
```

```text
50
True
```

Giá trị nhìn qua `first` trở thành 50 vì cả hai tên trỏ cùng một đơn. Phép `is` xác nhận điều đó. Khi muốn một đơn độc lập, cần tạo đối tượng mới và xác định dữ liệu nào được dùng để khởi tạo, không chỉ đặt thêm một tên nghe có vẻ khác.

## Dấu chấm cho biết dữ liệu thuộc về ai

Khi đọc `first.total`, hãy đọc thành “total của first”. Gán 30 vào thuộc tính ấy không gán 30 cho thuộc tính của `second`. Vì hai đối tượng độc lập, mỗi đơn có thể giữ trạng thái riêng trong cùng chương trình.

Nếu viết `alias = first`, ta lại có hai tên cho cùng một đơn. Sửa `alias.total` sẽ được nhìn thấy qua `first.total`. Quy tắc tham chiếu đã học với danh sách vẫn áp dụng; việc tạo lớp không làm phép gán tự trở thành sao chép.

Trong lớp trống này, đọc thuộc tính chưa được gán như `first.customer` gây `AttributeError`. Điều đó cho thấy cách thêm thuộc tính rời rạc sau khi tạo chưa bảo đảm mọi đơn có đủ thông tin cần thiết. Bài phương thức sẽ đưa việc khởi tạo vào một chỗ nhất quán.

## Khi nào chưa cần tự tạo lớp?

Nếu chỉ đọc một bảng, tính tổng rồi xuất kết quả, một hàm nhận danh sách có thể đã đủ rõ. Tạo lớp cho mọi số và mọi dòng dữ liệu không tự làm chương trình tốt hơn. Hãy tìm một khái niệm có trạng thái riêng, những thao tác liên quan và nhu cầu dùng nhiều thể hiện.

Python vốn đã dùng đối tượng cho số, chuỗi và danh sách. Viết `class Order` là cách bạn định nghĩa một kiểu phù hợp công việc của mình, không phải bước chuyển từ thế giới “không có đối tượng” sang “có đối tượng”.

Đến đây, ta đã có các đơn hàng riêng nhưng vẫn phải tự gán dữ liệu sau mỗi lần tạo. Bài tiếp theo giải quyết việc tạo trạng thái ban đầu và đặt thao tác tính toán vào chính đối tượng.
