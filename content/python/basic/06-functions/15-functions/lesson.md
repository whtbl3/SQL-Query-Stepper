---
schema_version: 1
title: "Tham số và return"
description: "Viết hàm nhận dữ liệu và trả kết quả cho nơi gọi."
id: python-basic-functions
order: 16
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-loop-control"]
runtime_target: CPython 3.12
---

# Tham số và return

## Một phép tính được dùng ở nhiều nơi

Khi cùng quy tắc cộng điểm xuất hiện ở màn hình và báo cáo, chép mã giúp bạn làm nhanh lúc đầu. Đến khi quy tắc thay đổi, bạn phải nhớ sửa mọi bản sao. Nếu bỏ sót một chỗ, hai phần của chương trình có thể đưa ra hai kết quả khác nhau.

Ta cần một phần mã có tên, nhận dữ liệu từ bên ngoài và trả kết quả. Đó là vai trò của **hàm**. Với hàm `award`, nơi gọi chỉ cần cung cấp điểm và phần thưởng. Cách tính được giữ ở một chỗ.

```text
Nơi gọi đưa 10 và 5
         ↓
award(score, bonus)
         ↓ tính score + bonus
return chuyển 15 về nơi gọi
         ↓
Nơi gọi có thể in hoặc dùng tiếp
```

`def` bắt đầu định nghĩa hàm. Các tên trong ngoặc là **tham số**, dùng để nhận dữ liệu khi gọi. Các giá trị thật truyền vào, như 10 và 5, là **đối số**. Thân hàm thụt vào và chỉ được thực hiện khi hàm được gọi, không phải ngay khi Python gặp dòng `def`.

Trong `print(award(10, 5))`, Python cần kết quả của lời gọi bên trong trước. Nó gọi `award`, nhận 15, rồi truyền 15 cho `print`. Vì vậy đọc từ biểu thức bên trong ra ngoài sẽ thấy rõ luồng dữ liệu.

## Theo dõi một lần chạy

```python
def award(score, bonus):
    return score + bonus

print(award(10, 5))
```

```text
15
```

Ở lời gọi award(10, 5), 10 vào tham số score và 5 vào bonus. Dòng return tính và gửi 15 ra ngoài. Dòng print bao quanh lời gọi mới là chỗ hiển thị.

## In ra được nhưng chưa trả về dữ liệu

Hai hàm dưới đây đều liên quan đến tổng 10 và 5, nhưng giao diện kết quả khác nhau. Ta in thêm điều nơi gọi nhận được để không nhầm số xuất hiện trên màn hình với giá trị được trả qua lời gọi.

```python
def show_total(a, b):
    print(a + b)

def get_total(a, b):
    return a + b

shown = show_total(10, 5)
received = get_total(10, 5)
print("shown result:", shown)
print("received result:", received)
```

```text
15
shown result: None
received result: 15
```

Số 15 đầu tiên do `show_total` in. Nhưng biến `shown` nhận `None`, vì hàm không trả số. `get_total` không tự in; nó giao 15 cho `received`. Khi xây hàm tính toán, chọn cách trả kết quả giúp nơi gọi chủ động quyết định cách sử dụng.

## Return khác print ở đâu?

`print` tạo nội dung hiển thị. `return` kết thúc lời gọi hiện tại và giao một giá trị cho nơi gọi. Nếu hàm chỉ in 15, nơi gọi chưa nhận được số 15 để cộng tiếp hoặc lưu vào báo cáo. Nó thường nhận `None` nếu hàm đi hết thân mà không `return` một giá trị.

Ví dụ `new_score = award(10, 5)` giữ kết quả vào tên. Dòng này chưa in gì. Bạn có thể in sau, so sánh kết quả hoặc truyền nó cho hàm khác. Tách tính toán khỏi hiển thị giúp cùng hàm phục vụ nhiều nhu cầu.

`return` cũng dừng phần còn lại của hàm ở lần gọi đó. Nếu đặt nó quá sớm trong vòng lặp cộng dồn, hàm có thể trả tổng ngay sau mục đầu. Vị trí thụt dòng tiếp tục quyết định chương trình làm gì.

## Một giao diện nhỏ, một trách nhiệm rõ

Tên tham số không phải tên bắt buộc ở nơi gọi. Bạn có thể có tên `current` bên ngoài rồi gọi `award(current, 5)`; giá trị của `current` được truyền vào tham số `score`. Với số nguyên này, gán lại `score` trong hàm không gán lại tên `current` bên ngoài.

Một hàm dễ sử dụng nên có mục đích có thể mô tả trong một câu. `award` tính điểm mới từ điểm và phần thưởng. Nó chưa đồng thời đọc bàn phím, ghi tệp và gửi thông báo. Chia trách nhiệm như vậy giúp bạn kiểm tra bằng những đầu vào nhỏ, chủ đề của bài tiếp theo.
