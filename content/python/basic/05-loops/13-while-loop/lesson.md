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

Vòng `for` phù hợp khi ta có một nguồn element để duyệt. Với `while`, Python tiếp tục lặp **chừng nào một condition còn đúng**. Điều cần đọc đầu tiên không phải số lượt lặp, mà là condition và dòng nào làm condition ấy thay đổi.

## Theo dõi condition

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

Python kiểm tra `remaining > 0` trước mỗi lượt. Với value 3, condition đúng nên thân vòng lặp chạy. Sau phép trừ, value là 2 và Python quay lên kiểm tra lại. Khi `remaining` thành 0, condition sai; thân không chạy thêm và chương trình đi tiếp tới `print("finished")`.

Lần kiểm tra đầu tiên cũng có thể sai. Nếu bắt đầu bằng `remaining = 0`, chương trình in ngay `"finished"`. `while` không bảo đảm phần thân chạy ít nhất một lần.

## Condition được đánh giá lại

`while remaining > 0:` không cố định trước số lượt. Trước *mỗi* lượt, Python tính lại expression với state hiện tại. Nếu condition sai ngay lần đầu, phần thân không chạy. Đây là điểm khác với việc đặt một statement trong block rồi hy vọng nó chạy ít nhất một lần.

Bạn có thể vẽ bảng ba cột: value trước lần kiểm tra, kết quả condition, value sau phần thân. Với ví dụ bắt đầu ở 3, lần lượt là 3 đúng rồi 2, 2 đúng rồi 1, 1 đúng rồi 0, cuối cùng 0 sai và không có value sau phần thân. Có bốn lần kiểm tra nhưng chỉ ba lượt chạy. Việc đếm riêng hai con số này giúp thấy lúc nào dòng sau loop mới được thực hiện.

## Điều gì khiến vòng lặp dừng?

Trong ví dụ trên, `remaining = remaining - 1` làm condition tiến dần tới `False`. Bỏ dòng ấy đi thì `remaining` luôn là 3: vòng lặp tiếp tục in 3 mà không tới được dòng cuối. Đây là lỗi thường gặp khi viết `while`. Trước khi chạy, hãy tự chỉ ra **state nào đổi sau mỗi lượt** và **value nào sẽ khiến condition sai**.

Không phải mọi vòng `while` đều đếm lùi. Condition có thể phụ thuộc vào input hay kết quả của một thao tác. Nhưng cách đọc vẫn giống nhau: kiểm tra, chạy thân nếu đúng, cập nhật state, rồi kiểm tra lại. Ở bài tiếp theo, ta sẽ thấy hai cách điều khiển một vòng lặp ngay trong phần thân của nó.

Một vòng `while` hữu hạn cần **progress**: một thay đổi khiến condition cuối cùng sai. Nếu đặt phép giảm `remaining` nhầm ra ngoài block, vòng lặp sẽ tiếp tục thấy cùng value 3. Nếu giảm hai lần trong mỗi lượt, bạn có thể bỏ qua value cần xử lý. Trước khi chạy, hãy chỉ ra state nào thay đổi, thay theo hướng nào, và value nào là điểm dừng. Với state đến từ input, cũng cần nghĩ tới trường hợp input không bao giờ đáp ứng điều kiện dừng.

Dấu ở boundary quyết định số lượt. Bắt đầu ở 3 và giảm 1 mỗi lượt, `remaining > 0` in 3, 2, 1; `remaining >= 0` in thêm 0 rồi dừng ở -1. Dấu `=` tạo thêm một lượt, một dạng lỗi **off-by-one**. **Tự kiểm tra:** bắt đầu ở 0 với `> 0` cho zero lượt vì condition sai ngay; bắt đầu ở 1 cho đúng một lượt, in 1 rồi giảm xuống 0; bắt đầu ở -1 cũng cho zero lượt. Các đáp án đều theo quy tắc kiểm tra trước phần thân.

Khi condition dựa vào nhiều name, kiểm tra progress của từng đường đi. Chẳng hạn, nếu `remaining` chỉ giảm trong nhánh condition phụ và một nhánh khác không thay đổi nó, loop có thể kẹt ở nhánh ấy. Một bảng với state trước/sau từng lượt sẽ chỉ ra ngay lượt đầu tiên state không tiến. Nếu loop cố ý chờ input bên ngoài, hãy ghi rõ sự kiện nào có thể thay đổi state để người đọc hiểu nó không phải lỗi lặp vô hạn.
## Biến thể: condition sai ngay từ đầu

`while` kiểm tra trước khi chạy phần thân, nên không có lời hứa “chạy ít nhất một lần”:

```python
remaining = 0
while remaining > 0:
    print(remaining)
    remaining -= 1
print("finished")
```

```text
finished
```

Với value `0`, Python bỏ qua toàn bộ block và đi thẳng tới dòng cuối. Nếu chương trình cần xử lý một lần trước khi hỏi có lặp tiếp không, hãy đặt bước đó trước `while` hoặc thiết kế condition phù hợp.

## Ba lỗi về điểm dừng

**Dùng `>=` thay vì `>`.** Chỉ một dấu `=` làm loop có thêm một lượt:

```python
remaining = 2
while remaining >= 0:
    print(remaining)
    remaining -= 1
```

```text
2
1
0
```

Nếu chỉ muốn xử lý các value dương, sửa thành `remaining > 0`. Hãy thử ở chính boundary `0`: nó là lượt cuối của code sai nhưng không thuộc code mong muốn.

**Cập nhật state quá nhiều trong một lượt.** Loop vẫn dừng, nhưng bỏ qua value:

```python
remaining = 3
while remaining > 0:
    print(remaining)
    remaining -= 2
```

```text
3
1
```

Nếu cần đi qua `3`, `2`, `1`, sửa thành `remaining -= 1`. Một bảng state trước và sau mỗi lượt sẽ cho thấy `2` bị nhảy qua. Cập nhật sai hướng còn nguy hiểm hơn: state có thể đi xa khỏi điểm dừng và loop không kết thúc.

**Dùng text từ input như number.** Comparison với integer không tự đổi type:

```python
remaining = "3"
while remaining > 0:
    remaining -= 1
```

```text
TypeError: '>' not supported between instances of 'str' and 'int'
```

Chuyển bằng `int(remaining)` trước khi vào loop và xử lý input không phải số nếu cần. Đừng đặt conversion sai chỗ trong phần thân: condition được kiểm tra **trước** lượt đầu.

## Một biến thể với nhiều state

Nếu condition phụ thuộc hai name, mọi đường đi phải tạo progress cho ít nhất điều kiện có thể dừng. Ví dụ một loop kiểm tra cả `remaining > 0` và `enabled` sẽ dừng khi một trong hai không còn đúng. Trước khi chạy, viết ra value ban đầu, value sau từng lượt, và condition ở lần kiểm tra kế tiếp. Một lệnh update đặt sau `continue` có thể bị bỏ qua, khiến cùng state lặp mãi; bài sau sẽ xét trường hợp ấy trực tiếp.

## Tóm tắt

- `while` kiểm tra condition trước **mỗi** lượt, kể cả lượt đầu.
- State phải tiến tới một value làm condition sai để loop hữu hạn.
- `>` và `>=` khác nhau ngay tại boundary zero.
- Vẽ state trước/sau từng lượt để thấy value bị bỏ qua hoặc lặp mãi.
- Chuyển input text sang number trước khi dùng trong numeric condition.

Bài tiếp theo cho bạn `break` và `continue` để dừng hẳn hoặc bỏ phần còn lại của một lượt.
