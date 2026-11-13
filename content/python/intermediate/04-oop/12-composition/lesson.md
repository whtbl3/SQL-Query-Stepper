---
schema_version: 1
title: "Kết hợp đối tượng với composition"
description: "Thay cách trình bày bằng cách truyền một đối tượng khác."
id: python-intermediate-composition
order: 12
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-methods"]
runtime_target: CPython 3.12
---

# Kết hợp đối tượng với composition

## Một báo cáo có thể cần nhiều cách trình bày

Phần tính tổng không thay đổi khi bạn muốn hiển thị `Total: 60` thay vì chỉ `60`. Nếu trộn định dạng vào mọi hàm tính, thay cách trình bày sẽ kéo theo sửa nhiều nơi không liên quan đến phép tính.

Ta có thể giao nhiệm vụ định dạng cho một đối tượng riêng. Đối tượng báo cáo giữ tham chiếu đến người thực hiện nhiệm vụ ấy và gọi nó khi cần. Cách tổ chức một đối tượng bằng cách chứa hoặc dùng các đối tượng khác gọi là **composition**.

```text
Report
  └── formatter ──▶ Labeled
                         └── render(amount)
```

Ở đây `Report` không phải là một loại `Labeled`. Nó **có một** thành phần định dạng. Mối quan hệ này phù hợp với nhu cầu thay thành phần mà không thay bản chất báo cáo.

Trong hàm khởi tạo, tham số `formatter` được lưu vào `self.formatter`. Khi `Report.render` được gọi, nó chuyển công việc sang `self.formatter.render`. Thao tác chuyển tiếp này cho thấy rõ phần nào chịu trách nhiệm cho văn bản cuối cùng.

Cách truyền thành phần từ ngoài vào còn giúp nơi tạo báo cáo lựa chọn cấu hình. `Report` không phải tự đoán đang cần định dạng nào hoặc tự đọc một biến toàn cục để quyết định.

## Theo dõi một lần chạy

```python
class Labeled:
    def render(self, amount):
        return f"Total: {amount}"
class Report:
    def __init__(self, formatter):
        self.formatter = formatter
    def render(self, amount):
        return self.formatter.render(amount)
print(Report(Labeled()).render(60))
```

```text
Total: 60
```

Khi tạo Report(Labeled()), self.formatter giữ đối tượng Labeled. Lời gọi report.render(60) đi qua Report rồi đến Labeled.render. Khi đổi đối tượng được đưa vào, điểm chuyển giao vẫn là render(amount).

## Thay bộ định dạng mà giữ nguyên báo cáo

Ta bổ sung một bộ định dạng chỉ trả số dưới dạng chữ. Cả hai thành phần đều giữ giao diện `render(amount)`, nên phần báo cáo không cần một nhánh kiểm tra lớp cụ thể để chọn cách gọi.

```python
class Plain:
    def render(self, amount):
        return str(amount)

class Labeled:
    def render(self, amount):
        return f"Total: {amount}"

class Report:
    def __init__(self, formatter):
        self.formatter = formatter

    def render(self, amount):
        return self.formatter.render(amount)

print(Report(Plain()).render(60))
print(Report(Labeled()).render(60))
```

```text
60
Total: 60
```

Sự khác biệt nằm ở thành phần được cung cấp khi tạo, không nằm trong `Report.render`. Nếu thêm cách trình bày thứ ba, ta có thể cung cấp đối tượng tương thích khác. Hãy giữ hợp đồng trả chuỗi để nơi gọi sử dụng kết quả một cách nhất quán.

## Theo dõi lời gọi qua hai đối tượng

`Labeled()` tạo bộ định dạng. `Report(Labeled())` tạo báo cáo và đưa bộ định dạng vừa tạo vào nó. Lời gọi `.render(60)` trước tiên đến `Report`, rồi chuyển đến `Labeled.render`. Chuỗi trả về đi ngược lại cùng đường và cuối cùng được in.

Nếu tạo một bộ định dạng khác cũng cung cấp `render(amount)` và trả chuỗi phù hợp, `Report` có thể dùng nó mà không sửa phần chuyển tiếp. Sự thay thế hoạt động nhờ giao diện được thống nhất, không chỉ vì các lớp tình cờ có cùng một tên phương thức.

## Giữ trách nhiệm nhỏ nhưng có ý nghĩa

Không cần tách từng dòng thành một lớp. Ta tách bộ định dạng vì đây là một phần có khả năng thay đổi độc lập. Nếu ứng dụng luôn có đúng một cách in và không có nhu cầu dùng lại, một hàm có thể đơn giản hơn.

Một thành phần tốt nói rõ nó nhận gì, trả gì và có thể thay đổi trạng thái nào. Nếu `render` đôi khi trả chuỗi, đôi khi tự in rồi trả `None`, báo cáo sẽ khó dùng thống nhất. Thiết kế giao diện giúp các thành phần phối hợp mà không phải biết mọi chi tiết bên trong nhau.

Khi kiểm thử, có thể đưa vào một bộ định dạng nhỏ có kết quả dễ dự đoán để xem báo cáo có chuyển đúng dữ liệu hay không. Đây là lợi ích trực tiếp của việc không tự tạo cứng thành phần ở sâu trong phương thức.

Composition phù hợp quan hệ “có một”. Bài tiếp theo xem quan hệ “là một loại”, nơi kế thừa có thể dùng lại hành vi và thay một phần quy tắc.
