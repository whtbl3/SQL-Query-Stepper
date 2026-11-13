---
schema_version: 1
title: "Truyền hàm và tạo closure"
description: "Tạo một bộ lọc ghi nhớ ngưỡng đã chọn."
id: python-advanced-closures
order: 10
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-text-bytes"]
runtime_target: CPython 3.12
---

# Truyền hàm và tạo closure

## Khi cùng một quy tắc cần nhiều cấu hình

Bạn muốn lọc người đạt 15 điểm trong một báo cáo và đạt 20 điểm trong báo cáo khác. Có thể viết hai hàm gần giống nhau, nhưng điểm khác biệt chỉ là ngưỡng. Ta muốn tạo những hàm cùng cách làm nhưng giữ cấu hình riêng.

Trong Python, hàm cũng là đối tượng. Một tên có thể tham chiếu hàm, hàm có thể được truyền vào nơi khác hoặc được trả về từ một hàm. Không có dấu ngoặc gọi thì ta đang chuyển chính hàm; có dấu ngoặc thì ta yêu cầu thực hiện nó.

`make_filter(minimum)` định nghĩa hàm `passes` bên trong rồi trả về hàm ấy. `passes` dùng biến `minimum` từ phạm vi bao ngoài. Khi hàm trong còn dùng liên kết đó sau lúc hàm ngoài kết thúc, ta có một **closure**.

```text
make_filter(15)
     ↓
hàm passes ── giữ liên kết tới minimum = 15
     ↓ được gọi với từng score
trả score >= minimum
```

Closure giúp đóng gói một lượng cấu hình nhỏ cùng hành vi. Nó không đòi hỏi lớp riêng khi công việc chỉ cần một hàm đã được cấu hình.

## Theo dõi một lần chạy

```python
def make_filter(minimum):
    def passes(score):
        return score >= minimum
    return passes

print(list(filter(make_filter(15), [10, 15, 20])))
```

```text
[15, 20]
```

Lời gọi make_filter(15) tạo hàm passes có thể đọc minimum của lần gọi đó. filter lần lượt đưa 10, 15 và 20 vào passes. Chỉ hai lần cuối cho True.

## Mỗi lời gọi hàm tạo giữ một cấu hình riêng

Ta giữ hai bộ lọc rồi đưa cùng điểm 17 vào cả hai. Sự khác biệt không đến từ mã hàm trong, vì chúng có cùng cách so sánh, mà từ ngưỡng thuộc từng lần gọi hàm tạo.

```python
def make_filter(minimum):
    def passes(score):
        return score >= minimum
    return passes

basic = make_filter(15)
advanced = make_filter(20)
print(basic(17))
print(advanced(17))
```

```text
True
False
```

Kết quả đúng ở bộ lọc 15 và sai ở bộ lọc 20. Không có biến ngưỡng toàn cục bị sửa qua lại giữa hai lần gọi. Khi cấu hình nhỏ và hành vi là một phép kiểm tra, closure cung cấp một đơn vị gọn nhưng vẫn có đầu vào và kết quả rõ ràng.

## Đọc biểu thức từ trong ra ngoài

`make_filter(15)` trả một hàm nhận một điểm. `filter` dùng hàm ấy để quyết định giữ từng mục trong `[10, 15, 20]`. Nó trả một iterator, nên `list(...)` trong ví dụ tiêu thụ kết quả để hiển thị `[15, 20]`. `filter` không thay đổi danh sách nguồn.

Có thể giữ hàm bằng tên `passes_basic = make_filter(15)` rồi gọi nhiều lần. Một lần gọi khác `make_filter(20)` có phạm vi riêng cho ngưỡng khác. Việc trả hàm không có nghĩa là chép toàn bộ khung làm việc thành văn bản; Python giữ những liên kết cần thiết để hàm hoạt động.

## Closure giữ liên kết, không luôn chụp giá trị ngay lúc tạo

Nếu nhiều hàm được tạo trong cùng một vòng lặp và cùng tham chiếu một biến vòng lặp, chúng có thể đọc giá trị cuối của biến khi được gọi sau đó. Đây là hiện tượng thường được gọi là late binding. Khi cần mỗi hàm giữ cấu hình riêng, một hàm tạo với tham số như ví dụ giúp tạo các phạm vi riêng rõ ràng.

`nonlocal` cho phép gán lại tên trong một phạm vi hàm bao ngoài, khác `global` hướng tới mô-đun. Nó hữu ích khi closure cần trạng thái thay đổi, nhưng cũng làm các lời gọi phụ thuộc lịch sử. Nếu trạng thái có nhiều phần và nhiều thao tác, một lớp có thể dễ đọc và kiểm thử hơn.

Bài decorator sẽ dùng khả năng nhận hàm và trả hàm để thêm hành vi quanh một lời gọi. Closure là nền tảng giúp hàm bọc nhớ hàm gốc mà nó cần chuyển tiếp đến.
