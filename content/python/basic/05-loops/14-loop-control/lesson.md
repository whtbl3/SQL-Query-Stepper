---
schema_version: 1
title: "Dừng hoặc bỏ qua một lượt"
description: "Dùng break và continue theo quy ước của dữ liệu."
id: python-basic-loop-control
order: 15
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-while-loop"]
runtime_target: CPython 3.12
---

# Dừng hoặc bỏ qua một lượt

## Không phải phần tử nào cũng được xử lý giống nhau

Vòng lặp cộng mọi phần tử phù hợp khi toàn bộ nguồn đều là dữ liệu cần dùng. Trong một nguồn có quy ước đặc biệt, một mục có thể báo “bỏ qua bản ghi này” hoặc “phần dữ liệu cần đọc đã kết thúc”. Hai thông báo ấy không có cùng hậu quả.

Ví dụ này quy định số âm là mục không hợp lệ và số 0 là dấu kết thúc. Đây là quy ước của bài toán, không phải ý nghĩa mặc định của số âm hay số 0 trong Python. Với dữ liệu khác, chúng hoàn toàn có thể là giá trị hợp lệ.

Ta cần hai thao tác điều khiển. `continue` bỏ phần còn lại của lượt hiện tại rồi tiếp tục vòng lặp. `break` thoát vòng lặp gần nhất. Hãy theo dõi đường đi trước khi nhìn cú pháp.

```text
Lấy score
   ├─ bằng 0 ─────▶ thoát vòng lặp
   ├─ nhỏ hơn 0 ──▶ bỏ lượt này, lấy mục tiếp theo
   └─ còn lại ────▶ cộng vào tổng, lấy mục tiếp theo
```

Đặt các kiểm tra trước phép cộng để mục bị loại không đi vào tổng rồi mới bị phát hiện. Khi đã chạy `continue` hoặc `break`, những dòng còn lại trong thân ở lượt đó không được thực hiện.

## Theo dõi một lần chạy

```python
total = 0
for score in [2, -1, 4, 0, 9]:
    if score == 0:
        break
    if score < 0:
        continue
    total += score
print(total)
```

```text
6
```

Đi qua dãy theo thứ tự. Số 2 được cộng. Số -1 kích hoạt continue và bỏ qua dòng cộng. Số 4 được cộng. Đến 0, break đưa chương trình thẳng ra sau vòng lặp.

## Dòng sau vòng lặp vẫn được thực hiện

`break` kết thúc vòng lặp gần nhất, không phải toàn bộ chương trình. Một ví dụ tìm kiếm đơn giản cho thấy chương trình rời vòng ở đâu rồi tiếp tục làm gì. Các mục sau điểm dừng không được xử lý.

```python
for code in ["A", "B", "C"]:
    print("checking", code)
    if code == "B":
        break
print("finished")
```

```text
checking A
checking B
finished
```

Ta thấy A rồi B nhưng không thấy C, sau đó vẫn thấy `finished`. Nếu cần thông báo chỉ khi không tìm được B, không thể đặt vô điều kiện ở cuối như dòng này. Cần giữ kết quả tìm kiếm hoặc dùng phần `else` của vòng lặp theo đúng ý nghĩa đã giải thích.

## Đọc một lần duyệt cụ thể

Dãy bắt đầu bằng 2 nên tổng trở thành 2. Gặp -1, chương trình bỏ qua phép cộng nhưng chưa dừng. Mục 4 tiếp theo vẫn được cộng, đưa tổng lên 6. Đến 0, `break` kết thúc vòng lặp. Số 9 có trong danh sách nhưng không được xử lý nữa.

Nếu dùng `continue` ở chỗ 0, chương trình sẽ đi tiếp và cộng 9. Nếu dùng `break` ở chỗ số âm, chương trình sẽ dừng quá sớm trước khi gặp 4. Nhìn vào kết quả cuối có thể thấy sai, nhưng theo đường đi của từng mục mới giải thích được vì sao sai.

## Những chỗ dễ nhầm khi chương trình dài hơn

Trong vòng `while`, `continue` cũng quay lại kiểm tra điều kiện. Nếu dòng cập nhật trạng thái nằm sau `continue`, lượt đó bỏ qua cập nhật và có thể khiến chương trình lặp mãi. Vì vậy cần nhìn cả việc bỏ qua thao tác lẫn cách tiến đến lượt tiếp theo.

Với hai vòng lặp lồng nhau, `break` chỉ thoát vòng trong cùng đang chứa nó. Nó không thoát tất cả vòng lặp hay kết thúc toàn bộ chương trình. Một hàm có thể dùng `return` để rời khỏi cả hàm; bài sau sẽ phân biệt vai trò ấy.

Python còn cho phép phần `else` sau một vòng lặp. Phần ấy chạy khi vòng lặp kết thúc bình thường mà không gặp `break`, thường hữu ích khi tìm kiếm và cần biết chưa tìm thấy. Chưa cần dùng nó trong bài tổng hợp đầu tiên, nhưng khi gặp cú pháp này hãy nhớ nó gắn với việc vòng lặp có bị ngắt hay không, không phải nhánh sai của một `if` bên trong.
