---
schema_version: 1
title: "Kết hợp điều kiện với and, or, not"
description: "Diễn đạt yêu cầu đồng thời, lựa chọn và phủ định."
id: python-basic-boolean-operators
order: 12
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-conditionals"]
runtime_target: CPython 3.12
---

# Kết hợp điều kiện với and, or, not

## Một quy định thường có nhiều yêu cầu

Điểm đủ cao chưa chắc đã đủ điều kiện tham gia vòng tiếp theo. Quy định có thể yêu cầu người chơi vừa đủ điểm vừa có mặt. Một quy định khác có thể cho phép tham dự khi đạt điểm tối thiểu hoặc có thư mời. Nếu chỉ so điểm, chương trình sẽ bỏ mất một phần quy định.

`and` kết hợp hai yêu cầu cùng phải đúng. `or` cho phép ít nhất một yêu cầu đúng. `not` đảo cách nhìn về một điều kiện, chẳng hạn từ “có mặt” thành “không có mặt”. Trước khi viết mã, hãy diễn đạt câu đầy đủ bằng lời để tránh chọn nhầm phép nối.

Trong ví dụ, `present` và `invited` đã là Boolean. Không cần viết thêm `present == True` để sử dụng chúng trong điều kiện. Các tên này diễn đạt một trạng thái, còn phép so sánh `score >= 15` tạo trạng thái từ con số.

```text
Đủ điểm? ── đúng ──▶ Có mặt? ── đúng ──▶ Được tham gia
    │                   │
   sai                 sai
    └────────────┬──────┘
                 ▼
          Chưa đủ điều kiện
```

Sơ đồ mô tả `and`. Với `or`, chỉ cần một con đường đủ điều kiện là quyết định có thể được đưa ra; không phải cả hai đều phải đúng.

## Theo dõi một lần chạy

```python
score = 15
present = False
invited = False
print(score >= 15 and present)
print(score >= 12 or invited)
print(not present)
```

```text
False
True
True
```

Trong dòng đầu, kết quả bên trái là True và present là False. Cả câu vì thế sai. Ở dòng dự bị, điều kiện điểm đã đúng nên người chơi đủ điều kiện dù không có lời mời.

## Vế trái có thể bảo vệ một phép tính

Chia tổng cho số mục chỉ có ý nghĩa khi số mục khác 0. Thứ tự hai vế của `and` giúp chúng ta diễn tả điều kiện cần ấy ngay trước phép chia. Đoạn mã không cần bắt lỗi vì phép chia không được thực hiện khi thiếu điều kiện.

```python
count = 0
total = 30
print(count != 0 and total / count > 10)
count = 2
print(count != 0 and total / count > 10)
```

```text
False
True
```

Lần đầu, vế trái sai nên Python dừng đánh giá và trả `False`. Lần sau, vế trái đúng nên phép chia được tính, cho trung bình 15 và kết quả `True`. Đảo thứ tự hai vế sẽ làm mất sự bảo vệ trước trường hợp bằng 0.

## Python dừng kiểm tra khi đã biết kết quả

Với `and`, nếu vế trái sai thì cả điều kiện không thể đúng, nên Python không cần tính vế phải. Với `or`, nếu vế trái đúng thì đã đủ để chọn kết quả. Cách đánh giá này gọi là đánh giá ngắn mạch.

Điều ấy hữu ích khi vế phải chỉ an toàn trong một số trường hợp. Chẳng hạn `count != 0 and total / count > 10` chỉ chia khi `count` khác 0. Đây không phải hai kiểm tra chạy song song; vế trái bảo vệ phép tính bên phải nhờ đúng thứ tự đánh giá.

## Giá trị nào được xem là sai?

Trong một điều kiện, Python xem các giá trị như `0`, `""`, `[]` và `None` là sai; số khác 0 và các tập hợp không rỗng thường được xem là đúng. Vì vậy `if names:` có thể kiểm tra danh sách có mục nào hay không. Tuy nhiên, “rỗng” không luôn đồng nghĩa với “dữ liệu lỗi”; hãy đọc điều kiện theo yêu cầu thực tế.

`and` và `or` trả về một toán hạng, không bắt buộc trả `True` hoặc `False`. Với các toán hạng Boolean trong bài, kết quả là Boolean. Khi gặp `name or "Guest"`, kết quả lại là chuỗi được chọn. Chi tiết này giúp tránh ngạc nhiên khi đọc mã Python khác.

Nếu kết hợp nhiều phép, `not` ưu tiên hơn `and`, và `and` hơn `or`. Dùng ngoặc để làm rõ nhóm điều kiện. Một quy tắc mà bạn khó diễn đạt bằng lời thường cũng khó kiểm tra bằng mã; chia thành các tên có ý nghĩa sẽ dễ đọc hơn nhồi mọi thứ vào một dòng.
