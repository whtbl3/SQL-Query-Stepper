---
schema_version: 1
title: "Tham chiếu và sao chép dữ liệu lồng nhau"
description: "Phân biệt bản sao nông với việc sao chép danh sách con cần sửa."
id: python-advanced-references-copying
order: 1
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-intermediate-project-sales-report"]
runtime_target: CPython 3.12
---

# Tham chiếu và sao chép dữ liệu lồng nhau

## Bản thử đã sao chép nhưng dữ liệu gốc vẫn đổi

Ở Basic, danh sách điểm chỉ chứa số nguyên nên `.copy()` đủ để thêm điểm thử mà không thay danh sách chính. Khi mỗi phần tử trở thành một danh sách điểm của một đội, ta có thêm một tầng đối tượng. Sao chép lớp ngoài không tự sao chép mọi thứ phía trong.

Giả sử `teams` giữ hai danh sách con. Sau `trial = teams.copy()`, `teams` và `trial` là hai danh sách ngoài riêng nhưng các mục của chúng vẫn trỏ tới cùng danh sách con. Sửa `trial[0]` bằng một đối tượng mới khác với sửa chính danh sách con đang ở `trial[0]`.

```text
Sau bản sao nông của lớp ngoài
teams ──▶ danh sách ngoài A ── mục 0 ─┐
                                     ├──▶ [10]
trial ──▶ danh sách ngoài B ── mục 0 ─┘
```

Nếu gọi `trial[0].append(20)`, bạn đi qua lớp ngoài B rồi sửa đối tượng dùng chung. Vì vậy nhìn từ `teams` cũng thấy 20. Không có lỗi trong `.copy()`; kết quả đúng với phạm vi sao chép nông mà ta yêu cầu.

Ở ví dụ giải pháp, comprehension tạo danh sách ngoài mới và gọi `.copy()` cho từng danh sách đội. Ta chủ động sao chép đúng hai tầng cần sửa trong cấu trúc cụ thể này.

## Theo dõi một lần chạy

```python
teams = [[10], [15]]
trial = [team.copy() for team in teams]
trial[0].append(20)
print(teams)
print(trial)
```

```text
[[10], [15]]
[[10, 20], [15]]
```

Trong đoạn mã, comprehension sao chép từng sổ điểm bằng team.copy(). Vì vậy append chỉ thêm vào đội thuộc bảng thử. In hai bảng cho thấy 20 chỉ xuất hiện ở bản thử.

## Sửa phần tử con và thay tham chiếu con

Ta bắt đầu bằng bản sao nông rồi thay nguyên mục đầu của bản thử. Đây không phải thao tác `append` lên danh sách con dùng chung, nên kết quả khác. Ví dụ giúp xác định đúng tầng đối tượng bị tác động.

```python
teams = [[10], [15]]
trial = teams.copy()
trial[0] = [99]
print(teams)
print(trial)
print(teams[1] is trial[1])
```

```text
[[10], [15]]
[[99], [15]]
True
```

Đội đầu ở bảng gốc không đổi, vì phép gán chỉ thay một tham chiếu trong lớp ngoài của bản thử. Đội thứ hai vẫn được dùng chung và phép `is` cho `True`. Một cấu trúc có thể vừa chứa phần đã độc lập vừa chứa phần còn chia sẻ; không nên mô tả toàn bộ bằng một câu “đã copy rồi”.

## Vẽ tham chiếu trước khi chọn cách sao chép

Trong kết quả, danh sách gốc vẫn là `[[10], [15]]`, còn bản thử có thêm 20 ở đội đầu. Mỗi danh sách đội đã độc lập ở tầng cần thay đổi. Nếu đội lại chứa dictionary có danh sách bên trong, cách sao chép hai tầng này chưa đủ để cô lập mọi thao tác sâu hơn.

`copy.deepcopy()` hỗ trợ sao chép đệ quy nhiều cấu trúc. Nó dùng cơ chế ghi nhớ đối tượng đã xử lý để làm việc với tham chiếu lặp và chu trình. Tuy nhiên, không nên coi deep copy là đáp án mặc định cho mọi dữ liệu. Tài nguyên như tệp đang mở, kết nối và các đối tượng có quy tắc riêng không phải lúc nào cũng có ý nghĩa khi nhân bản.

## Bằng nhau và cùng một đối tượng

Hai bản sao có thể so sánh bằng nhau về giá trị nhưng khác định danh. `==` hỏi theo quy tắc bằng nhau của kiểu, còn `is` hỏi có cùng đối tượng không. Dùng `is` để kiểm tra số bằng 10 có thể gây kết luận sai do cách triển khai tái sử dụng một số đối tượng. Hãy dùng `==` cho câu hỏi về giá trị và dành `is` cho định danh, như kiểm tra `None`.

Tuple cũng không làm mọi thứ bên trong bất biến. Một tuple chứa danh sách không cho thay tham chiếu ở vị trí đó, nhưng danh sách được tham chiếu vẫn có thể thay đổi. Hãy tiếp tục vẽ đối tượng và mũi tên thay vì gắn nhãn “bất biến” cho cả một cây dữ liệu theo đối tượng ngoài cùng.

Quyết định cần sao chép đến đâu xuất phát từ thao tác mà bản thử được phép thực hiện. Khi mô tả được thao tác ấy, bạn có thể chọn chia sẻ, sao chép có chọn lọc hoặc tạo dữ liệu kết quả mới rõ ràng hơn.
