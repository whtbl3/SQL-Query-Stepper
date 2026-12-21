---
schema_version: 1
title: "Lặp theo điều kiện với while"
description: "Theo dõi điều kiện, giá trị thay đổi và lúc dừng vòng lặp."
id: python-basic-while-loop
order: 15
status: published
estimated_minutes: 30
time_breakdown:
  reading: 14
  practice: 12
  quiz: 4
prerequisites: ["python-basic-for-loop"]
runtime_target: CPython 3.12
---

# Lặp theo điều kiện với while

Ở bài `for`, bạn giữ một tổng rồi cập nhật nó mỗi khi lấy một phần tử từ danh sách. Giờ hãy giữ lại cách theo dõi giá trị trước và sau mỗi lượt, nhưng đổi câu hỏi. Một bàn đóng gói còn ba đơn cần xử lý. Mỗi lượt bàn xử lý một đơn. Bộ điều khiển chỉ nhận được số đơn còn lại; nó phải kiểm tra con số ấy để quyết định có chạy thêm một lượt hay không.

Đầu vào của ví dụ là `remaining = 3`. Trong mỗi lượt, ta in số đơn **trước khi** đóng gói. Khi hết đơn, ta in `finished` một lần. Hãy thử dự đoán điều gì xảy ra nếu bàn đã hết đơn ngay khi khởi động.

## Điều kiện của while

`remaining` là **trạng thái** ta cần nhớ giữa hai lượt: nó cho biết còn bao nhiêu đơn chưa đóng gói. Với ba đơn còn lại, câu hỏi “còn đơn nào không?” có thể viết thành `remaining > 0`. Viết riêng phép kiểm tra này trước khi lặp để thấy nó trả về gì tại điểm dừng.

```python
print(3 > 0)
print(0 > 0)
```

```text
True
False
```

`while` dùng câu hỏi ấy để quyết định có chạy khối lệnh thụt vào ngay bên dưới hay không. Python kiểm tra điều kiện **trước lần chạy đầu tiên**. Sau khi chạy hết thân vòng lặp, nó quay lại kiểm tra bằng giá trị hiện tại. Vì thế thân vòng lặp cần hai việc theo thứ tự: ghi lại số đơn đang còn, rồi giảm số đó đi một để phản ánh đơn vừa xử lý.

| Lần kiểm tra | `remaining` lúc bắt đầu | `remaining > 0` | In trong thân | `remaining` sau thân |
| ---: | ---: | --- | ---: | ---: |
| 1 | 3 | `True` | 3 | 2 |
| 2 | 2 | `True` | 2 | 1 |
| 3 | 1 | `True` | 1 | 0 |
| 4 | 0 | `False` | — | — |

Đọc hàng thứ ba rồi nhìn hàng thứ tư. Số 0 xuất hiện **sau** khi xử lý đơn cuối, nên nó là đầu vào của lần kiểm tra kế tiếp. Lần kiểm tra thứ tư không có lượt xử lý. Vì vậy `print("finished")` đặt ngoài phần thân để chỉ chạy khi vòng lặp đã kết thúc.

```python
remaining = 3
while remaining > 0:
    print(remaining)
    remaining = remaining - 1
print("finished")
```

```text
3
2
1
finished
```

Với đầu vào 0, lần kiểm tra đầu đã sai nên phần thân chạy 0 lượt và output chỉ là `finished`. Với đầu vào 1, phần thân in `1` một lần rồi mới in `finished`. Cả hai ca đều dùng đúng các lệnh trên.

## Off-by-one và đường tiến tới điểm dừng

Có người viết `>= 0` vì muốn cho phép đầu vào bằng 0. Nhưng chấp nhận một giá trị làm **đầu vào** và cho phép **đóng thêm một đơn** tại giá trị đó là hai quyết định. Thử cách viết sai với đúng ca đầu vào 1 để thấy phần thân chạy thừa ở đâu.

```python
remaining = 1
while remaining >= 0:
    print(remaining)
    remaining -= 1
print("finished")
```

```text
1
0
finished
```

Sau lượt in `1`, trạng thái đã đúng là 0. Lỗi nằm ở lần kiểm tra kế tiếp: `0 >= 0` vẫn đúng. Đổi về `remaining > 0` thì hai dòng đúng là `1` và `finished`. Nếu dùng `remaining -= 2` trong ví dụ ba đơn và vẫn coi mỗi lượt xử lý một đơn, chương trình in `3` rồi `1`, bỏ qua mốc `2`. Chọn lượng cập nhật theo công việc mà một lượt thực sự làm.

Phần thân cũng có thể không đưa điều kiện đến điểm dừng. Đặt dòng giảm ở ngoài vòng lặp làm số 3 giữ nguyên sau lượt đầu. Lần kiểm tra thứ hai vẫn thấy 3 và tiếp tục lặp. Khi kiểm tra code, hãy thử đi qua hai hàng đầu của bảng trên. Nếu trạng thái ở đầu hai hàng giống nhau và không có thứ gì bên ngoài thay đổi nó, hãy tìm dòng cập nhật trước khi chạy.

Ta giả định đầu vào là số nguyên không âm. Nếu đọc từ `input()`, chuỗi `"3"` cần được chuyển bằng `int()` trước lần kiểm tra đầu. Phép `"3" > 0` báo `TypeError` ngay tại điều kiện; chuyển kiểu ở bên trong thân đã quá muộn.

## Theo dõi thêm một giá trị trong mỗi lượt

Bộ điều khiển giờ vẫn nhận ba đơn, nhưng một lượt có thể đóng **tối đa hai**. Nó cần báo số lượt đã chạy. Ta giữ `remaining` để trả lời câu hỏi còn làm việc không và thêm `rounds` để đếm những lượt đã xong. Nếu còn đúng một đơn, lượt cuối xử lý một đơn. Nhánh `if` quyết định lượng xử lý, rồi cả hai đường đi đều gặp hai dòng cập nhật ở cùng vị trí.

| Trước lượt | `packed` trong lượt | `remaining` sau lượt | `rounds` sau lượt |
| ---: | ---: | ---: | ---: |
| 3 | 2 | 1 | 1 |
| 1 | 1 | 0 | 2 |

```python
remaining = 3
rounds = 0
while remaining > 0:
    if remaining >= 2:
        packed = 2
    else:
        packed = 1
    remaining -= packed
    rounds += 1
print(rounds, remaining)
```

```text
2 0
```

Nếu thêm đơn thứ tư, hãy lần theo cùng hai cột và kiểm tra câu trả lời trước khi chạy. `rounds` tăng cùng một lượng trong cả hai ca nhưng `remaining` có thể giảm khác nhau. Một số lượt cố định biết trước sẽ phù hợp với `for`; ở đây số lượt được quyết định bởi trạng thái còn lại sau mỗi lần xử lý.

Trong Practice, quay về một đơn mỗi lượt và in số còn lại đến 1 rồi in `Go`. Xác nhận thử đầu vào 0 trong bảng trước khi viết. Bài sau thêm một quyết định mà ta chưa cần ở đây: đôi khi trạng thái vẫn cho phép lặp, nhưng dữ liệu vừa đọc yêu cầu bỏ qua lượt hiện tại hoặc dừng hẳn.
