---
schema_version: 1
title: "Rẽ nhánh với if, elif, else"
description: "Chọn đúng một nhánh và đặt ngưỡng theo thứ tự."
id: python-basic-conditionals
order: 11
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-comparisons"]
runtime_target: CPython 3.12
---

# Rẽ nhánh với if, elif, else

## Một chương trình, nhiều đường đi

Khi chỉ có phép tính và lệnh in, Python thường đi lần lượt từ trên xuống. Nhưng một bảng kết quả không nên chúc mừng mọi người giống nhau. Người đạt mức cao nhận nhãn gold, người đạt mức tiếp theo nhận silver, người còn lại nhận hướng dẫn luyện tập.

Ta đã biết viết điều kiện bằng phép so sánh. Việc còn thiếu là gắn mỗi điều kiện với một nhóm hành động. Câu lệnh `if` mở một nhánh chỉ chạy khi điều kiện được xem là đúng. Dấu hai chấm kết thúc dòng điều kiện; các dòng thụt vào bên dưới thuộc nhánh ấy.

```text
Điểm >= 20?
  ├─ đúng ─▶ gold
  └─ sai ──▶ Điểm >= 15?
                ├─ đúng ─▶ silver
                └─ sai ──▶ practice
```

`elif` nghĩa là kiểm tra thêm một điều kiện khi các nhánh trước chưa được chọn. `else` nhận trường hợp còn lại nên không có biểu thức điều kiện phía sau. Trong một chuỗi `if/elif/else`, Python chọn tối đa một nhánh. Đây là điều cần thiết khi mỗi người chỉ nhận một nhãn.

Thụt dòng biểu thị cấu trúc, không chỉ làm đẹp mã. Khóa học dùng bốn dấu cách cho mỗi mức. Một dòng trở lại mức thụt ngoài nhánh sẽ chạy sau phần lựa chọn, bất kể nhánh nào được chọn, nếu chương trình không bị dừng trước đó.

## Theo dõi một lần chạy

```python
score = 22
if score >= 20:
    print("gold")
elif score >= 15:
    print("silver")
else:
    print("practice")
```

```text
gold
```

Nếu chuyển kiểm tra 15 lên trước, người có 22 sẽ khớp ngay nhánh đầu. Python tiếp tục sau cả khối, nên dòng kiểm tra 20 không có cơ hội sửa hạng. Thứ tự trong mã phải phản ánh thứ tự của quy tắc.

## Hai if độc lập có thể cùng chạy

Giả sử mục đích là ghi nhận mọi điều kiện mà điểm 22 thỏa mãn. Lúc ấy hai `if` độc lập là phù hợp. Ví dụ này giữ cùng ngưỡng của phần xếp hạng nhưng thay cấu trúc lựa chọn, nên kết quả có hai dòng.

```python
score = 22
if score >= 15:
    print("passed")
if score >= 20:
    print("high score")
```

```text
passed
high score
```

Dòng thứ hai không bị bỏ qua vì nhánh thứ nhất đã đúng; chúng không thuộc một chuỗi `if/elif`. Hãy chọn cấu trúc từ yêu cầu “một trong các kết quả” hay “tất cả hành động phù hợp”, thay vì nhìn hai cách viết như những biến thể tương đương.

## Vì sao xét mức cao trước?

Với điểm 22, điều kiện `score >= 20` đúng nên Python in gold và bỏ qua những nhánh còn lại. Nếu đưa `score >= 15` lên trước, 22 cũng thỏa điều kiện đó và sẽ nhận silver. Máy tính không tìm nhánh “cụ thể nhất”; nó chọn nhánh đúng đầu tiên theo thứ tự bạn viết.

Ta cũng có thể viết nhiều `if` độc lập, nhưng ý nghĩa sẽ khác. Hai `if` kiểm tra `>= 15` và `>= 20` đều có thể chạy với điểm 22. Cách ấy phù hợp khi có hai hành động độc lập, chẳng hạn gửi thông báo và cấp thêm quyền, nhưng không phù hợp quy tắc chỉ chọn một hạng ở đây.

## Nhìn vào ranh giới để hiểu quy tắc

Điểm 20 đi vào gold, 19 đi vào silver, 15 vẫn là silver và 14 nhận practice. Các con số sát ngưỡng cho thấy rõ quy tắc có đúng ý định không. Bạn không cần hàng trăm dữ liệu để nhận ra nhầm `>` với `>=`.

Nếu không có `else`, trường hợp không thỏa nhánh nào sẽ bỏ qua toàn bộ phần ấy rồi tiếp tục phía dưới. Điều này hợp lệ khi chỉ muốn làm thêm một việc trong một số trường hợp. `else` không phải thành phần bắt buộc của mọi `if`.

Đến đây, chương trình đã chọn được đường đi dựa trên một điều kiện. Khi quy định có thêm yêu cầu như vừa đủ điểm vừa có mặt, ta cần kết hợp nhiều nhận định. Đó là vai trò của `and`, `or` và `not`.
