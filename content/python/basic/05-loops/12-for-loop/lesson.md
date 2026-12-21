---
schema_version: 1
title: "Duyệt list với for"
description: "Theo dõi từng element và cập nhật kết quả qua các lượt for."
id: python-basic-for-loop
order: 14
status: published
estimated_minutes: 30
time_breakdown:
  reading: 14
  practice: 12
  quiz: 4
prerequisites: ["python-basic-boolean-operators"]
runtime_target: CPython 3.12
---

# Duyệt list với for

Một list có thể chứa nhiều element, nhưng viết riêng một lệnh cho từng element sẽ nhanh chóng trở nên cồng kềnh. Vòng `for` cho Python biết: lấy từng element theo thứ tự, rồi chạy cùng một khối code với element ấy.

## Điều bạn cần làm được

Bạn cần mô tả state trước và sau mỗi lượt lặp, đặt khởi tạo ở đúng vị trí và dự đoán kết quả với collection rỗng.

## Đọc một vòng `for`

```python
colors = ["red", "blue", "green"]
for color in colors:
    print(color)
print("done")
```

```text
red
blue
green
done
```

Ở lượt đầu, `color` tham chiếu tới `"red"`; lượt sau nó tham chiếu tới `"blue"`, rồi `"green"`. Dòng `print(color)` thụt vào nên thuộc vòng lặp và chạy ba lần. Dòng `print("done")` không thụt vào, vì thế chỉ chạy một lần sau khi vòng lặp kết thúc.

Hãy thử hình dung `colors` là `[]`. Không có element nào để lấy, nên phần thân không chạy lần nào; `"done"` vẫn được in. Python không cần một trường hợp riêng để xử lý list rỗng.

## `for` nhận element từ một iterable

Trong `for color in colors:`, Python xin element tiếp theo, gắn name `color` với element ấy, rồi chạy block indent. Sau block, nó lại xin element. Khi nguồn hết element, vòng lặp dừng. `color` được gán lại qua từng lượt; nó không phải bản sao của cả list. Vì vậy, khi chỉ cần value, bạn có thể dùng trực tiếp `color` thay vì tự tính index.

List không phải nguồn duy nhất. String đưa ra từng ký tự, tuple đưa ra từng element, còn `range(3)` lần lượt đưa ra 0, 1, 2. Trong `range(1, 4)`, 4 là stop nên ba value là 1, 2, 3. Nếu cần cả index và value, `enumerate(colors)` đưa ra một cặp ở mỗi lượt. Nhưng khi bài toán chỉ hỏi từng value, `for color in colors` đọc rõ hơn việc tạo index rồi lấy `colors[index]`.

Nếu phần thân thay đổi chính list đang được duyệt, số element và vị trí còn lại có thể thay đổi giữa chừng. Ở những bài đầu, hãy duyệt list ổn định và ghi kết quả vào một list khác nếu cần. Điều này giúp bạn đọc từng lượt theo đúng thứ tự đã dự đoán.

## Giữ kết quả qua các lượt

Đôi khi mỗi lượt cần đóng góp vào một kết quả chung. Ta tạo một name trước vòng lặp, rồi cập nhật nó trong từng lượt:

```python
scores = [4, 6, 3]
total = 0
for score in scores:
    total = total + score
print(total)
```

```text
13
```

Sau lượt đầu, `total` là 4; sau lượt hai là 10; sau lượt ba là 13. Nếu đặt `total = 0` *bên trong* vòng lặp, mỗi lượt lại xóa kết quả của lượt trước. Vị trí của dòng khởi tạo vì vậy quyết định phép tính có thực sự tích lũy hay không.

Khi cần lặp qua một dãy số nguyên, `range()` tạo một iterable phù hợp. `range(3)` lần lượt cho 0, 1, 2; số 3 là điểm dừng, không phải element cuối. Với dict, `items()` cho từng cặp key–value để ta đọc cả hai phần trong cùng một lượt. Những cách duyệt này vẫn tuân theo một ý tưởng: `for` xin element tiếp theo cho đến khi nguồn hết element.

Để xem phép cộng có đúng, hãy theo dõi `total` sau mỗi lượt: 4, 10, rồi 13. Sau lượt thứ hai, `total` phải bằng tổng của đúng hai element đã đọc. Nếu nó trở lại 6, có lẽ bạn đã đặt `total = 0` bên trong loop. Đây là một **invariant** nhỏ: sau mỗi lượt, biến tích lũy bằng tổng của phần input đã xử lý.

Đặt bảng cạnh code khi đọc: mỗi hàng tương ứng đúng một element mà `for` đã lấy. Nếu bảng có nhiều hàng hơn list, hãy xem bạn đã tính cả lần kiểm tra cuối như một lượt hay chưa; lần kiểm tra hết nguồn không chạy phần thân và không cộng thêm number.

**Tự kiểm tra.** Với `scores = []` và `total = 0`, kết quả cuối là 0 vì phần thân chạy zero lượt. Nếu đặt `print(total)` trong block với `[4, 6, 3]`, output là 4, 10, 13 ở ba dòng; đặt ngoài block chỉ in 13. Hai cách đặt không đổi phép cộng, nhưng đổi thời điểm hiển thị. Với một phép tìm maximum, khởi tạo `0` không an toàn cho list toàn số âm; value khởi tạo phải phù hợp với ý nghĩa của bài toán và trường hợp list rỗng.
## Ba lỗi khi theo dõi một vòng for

**Đặt accumulator sai vị trí.** Reset trong mỗi lượt làm mất tổng đã tính:

```python
scores = [4, 6, 3]
for score in scores:
    total = 0
    total = total + score
print(total)
```

```text
3
```

Sửa bằng `total = 0` **trước** `for`. Trong code sai, sau lượt cuối `total` chỉ bằng score cuối là `3`. Một bảng theo dõi `total` qua các lượt sẽ lộ lỗi ngay.

**Tính cả stop của `range`.** Stop không được sinh ra:

```python
for number in range(3):
    print(number)
```

```text
0
1
2
```

Nếu muốn in cả `3`, dùng `range(4)` hoặc `range(0, 4)`. `range(3)` tạo ba value bắt đầu từ zero, không phải các value từ zero đến ba. Đừng suy output từ tên argument; hãy liệt kê các value thật.

**Dùng index vượt list.** Khi đã có list, vòng `for` trên chính list tránh lỗi biên này:

```python
colors = ["red", "blue"]
for index in range(len(colors) + 1):
    print(colors[index])
```

```text
red
blue
IndexError: list index out of range
```

Sửa thành `for color in colors: print(color)` nếu chỉ cần element. Nếu cần index, `enumerate(colors)` đưa index hợp lệ cùng value. Dùng `range(len(colors))` cũng không vượt biên, nhưng dài hơn khi không cần index.

## Trường hợp biên

List rỗng làm thân `for` chạy zero lần; accumulator khởi tạo trước loop vẫn giữ value ban đầu. Một `range(0)` cũng rỗng. Vòng `for` có thể duyệt string từng ký tự, nhưng nó không tự sửa string; muốn tạo output mới, cần lưu hoặc ghép kết quả. Tránh thêm/xóa element của chính list đang duyệt khi còn học cách theo dõi các lượt, vì nguồn sẽ đổi giữa chừng.

## Tính tổng bằng một bất biến đơn giản

```python
prices = [10, 20, 5]
total = 0
for price in prices:
    total = total + price
print(total)
```

Output là `35`. Trước vòng lặp, total là tổng của không phần tử nào, bằng 0. Sau lượt đầu nó là 10; sau lượt hai là 30; sau lượt ba là 35. Ở mọi thời điểm, total là tổng những phần tử đã đi qua. Câu mô tả luôn đúng này giúp bạn kiểm tra cách cập nhật.

Nếu đặt total = 0 bên trong vòng lặp, mỗi lượt quên kết quả trước và output cuối chỉ còn 5. Nếu đặt print trong vòng lặp, bạn thấy 10, 30, 35: đó là các tổng trung gian, không phải ba lần tính tổng toàn bộ.

### Collection rỗng có cần xử lý riêng?

Với prices = [], thân vòng lặp không chạy và total vẫn 0. Khởi tạo đã cung cấp kết quả đúng cho tổng rỗng. Nhưng nếu bài toán là lấy giá lớn nhất, khởi tạo bằng 0 có thể sai với dữ liệu chỉ có số âm. Đừng mang một giá trị khởi tạo từ bài tổng sang mọi bài duyệt; hãy chọn nó theo ý nghĩa state cần giữ.

## Tóm tắt

- `for` lấy từng element từ iterable rồi chạy block indent.
- Dòng ngoài block chạy sau loop, kể cả khi nguồn rỗng.
- Khởi tạo accumulator trước loop để giữ kết quả qua các lượt.
- Stop của `range` không được sinh ra.
- Duyệt trực tiếp element khi không cần index; dùng `enumerate` khi cần cả hai.

Trong ví dụ tổng giá, kết thúc danh sách cũng là lúc hoàn thành công việc. Nếu chỉ nhận một số đếm còn lại từ bàn đóng gói, ta vẫn cần cập nhật trạng thái sau mỗi lượt, nhưng phải tự hỏi có còn việc trước khi mở lượt tiếp theo. Bài while bắt đầu với câu hỏi đó.
