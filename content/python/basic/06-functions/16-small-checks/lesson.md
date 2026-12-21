---
schema_version: 1
title: "Kiểm tra hàm bằng ví dụ nhỏ"
description: "Chọn trường hợp kiểm tra có kết quả tính tay và tra mô tả hàm."
id: python-basic-small-checks
order: 18
status: published
estimated_minutes: 31
time_breakdown:
  reading: 15
  practice: 12
  quiz: 4
prerequisites: ["python-basic-functions"]
runtime_target: CPython 3.12
---

# Kiểm tra hàm bằng ví dụ nhỏ

Một function chạy hết mà không báo lỗi vẫn có thể trả về kết quả sai. Để kiểm tra, ta chọn input mà mình **biết trước output đúng**, gọi function, rồi đối chiếu hai value. Bắt đầu bằng trường hợp nhỏ giúp ta thấy từng bước thay đổi state.

## Điều bạn cần làm được

Bạn cần chọn ví dụ kiểm tra có thể phát hiện lỗi ở ngưỡng và tính kết quả mong đợi độc lập với code đang kiểm tra.

## Đừng chỉ thử trường hợp thuận tiện

Giả sử function phải cộng các number trong một list:

```python
def total(values):
    result = 0
    for value in values:
        result = result + value
    return result

print(total([3, 4]))
print(total([]))
print(total([-2, 5]))
```

```text
7
0
3
```

Ba lời gọi kiểm tra ba điều khác nhau. `[3, 4]` kiểm tra việc cộng nhiều element. `[]` kiểm tra value ban đầu: vì vòng `for` không chạy, function phải trả `result` ngay sau khi khởi tạo. `[-2, 5]` cho thấy function không vô tình giả định mọi number đều dương.

Nếu `result` được khởi tạo bằng 1, lời gọi với list rỗng sẽ trả 1 và làm lộ lỗi ngay. Với một list dài, sai lệch một đơn vị có thể khó lần ra hơn. Trường hợp biên không phải phần trang trí ở cuối bài kiểm tra; nó thường là cách ngắn nhất để xem thuật toán có đúng từ đầu không.

## Expected value phải độc lập với function

Trước khi gọi function, hãy tính expected output từ quy tắc của bài. Nếu bạn nhìn actual output rồi chép nó vào cột “expected”, phép kiểm tra chỉ xác nhận code lặp lại chính nó, kể cả khi sai. Với `total([3, 4])`, expected 7 đến từ phép cộng tay 3 + 4. Với `total([])`, expected 0 đến từ ý nghĩa tổng của không element và value khởi tạo, không phải từ việc code đã in 0.

Mỗi ca kiểm tra nên có một lý do. Ca thường xem đường chạy chính, ca rỗng xem zero lượt, ca số âm thử một giả định dễ quên. Với function có ngưỡng, hãy thử ngay dưới, đúng tại và ngay trên ngưỡng để phân biệt `>` với `>=`. Mười input tương tự nhau thường ít thông tin hơn ba input đi qua ba nhánh khác nhau.

Bạn có thể ghi dự đoán bằng `assert total([3, 4]) == 7`. Nếu comparison đúng, statement đi tiếp và không in gì. Nếu sai, Python báo `AssertionError`. Đây là một cách ngắn để kiểm tra trong lúc học; về sau, test framework sẽ giúp tổ chức nhiều phép kiểm tra. Nguyên tắc quan trọng vẫn là input rõ ràng và expected output được xác định trước khi chạy code.

## Khi kết quả sai, lần theo state

Đừng sửa code bằng cách đoán. Với một input ngắn, ghi value của `result` trước và sau mỗi lượt. Xác định lần đầu nó khác value mong đợi. Sau đó mới xem dòng cập nhật hay condition liên quan. Ta có thể ghi các lời gọi mẫu thành những phép kiểm tra tự động ở các buổi sau; hôm nay, điều quan trọng là xây dựng thói quen đưa ra **dự đoán cụ thể** trước khi chạy function.

Bài tổng hợp Basic tiếp theo yêu cầu bạn kết hợp function, loop và condition. Hãy mang theo cách kiểm tra này: thử một input bình thường, một input ở ranh giới, rồi một input rỗng nếu function có thể nhận nó.

Khi một phép kiểm tra thất bại, đừng lập tức đổi expected value theo actual output. Xem lại quy tắc, tính tay một lần nữa, rồi theo dõi state trước và sau từng lượt. Với `total([-2, 5])`, `result` đi từ 0 sang -2 rồi 3. Nếu function trả 5, có thể nó đã bỏ qua number âm; nếu trả 4, có thể value khởi tạo sai. Sai lệch chỉ gợi ý chỗ xem, chưa tự chứng minh nguyên nhân.

Hãy kiểm tra return value riêng với cách hiển thị. Một function có thể trả đúng number nhưng script in sai format; ngược lại, một function chỉ in một dòng đẹp vẫn có thể trả `None`. Ở project tiếp theo, bạn sẽ cần cả phép tính đúng lẫn output đúng dòng.

**Tự kiểm tra:** nếu `total([])` trả 1, ca rỗng phát hiện lỗi vì không có lượt cộng nào, nên vấn đề nằm ở value ban đầu hoặc return. Nếu `assert total([3, 4]) == 7` chạy qua mà không hiện gì, đó là hành vi bình thường khi comparison đúng. Nếu `total([-2, 5])` trả 3, bạn biết ca âm này đúng; nó chưa chứng minh mọi list số âm đều đúng.
## Biến thể: assert viết expected value thành code

Một `assert` đúng không in gì. Ta thêm dòng cuối để thấy cả ba phép kiểm tra đã chạy qua:

```python
def total(values):
    result = 0
    for value in values:
        result += value
    return result

assert total([3, 4]) == 7
assert total([]) == 0
assert total([-2, 5]) == 3
print("checks passed")
```

```text
checks passed
```

Expected values phải được tính từ quy tắc cộng, không chép từ output vừa nhìn thấy. Khi thêm ca mới, chọn trường hợp đi qua đường chạy khác: input rỗng, số âm, hoặc nhiều element.

## Ba phép kiểm tra dễ sai

**Không thử input rỗng.** Function khởi tạo sai vẫn có thể trông gần đúng trên input thường:

```python
def total(values):
    result = 1
    for value in values:
        result += value
    return result

print(total([3, 4]))
print(total([]))
```

```text
8
1
```

Cả hai kết quả lệch một; ca rỗng chỉ ngay vào `result = 1` vì loop chưa chạy. Sửa value ban đầu thành `0`, rồi chạy lại cả ca thường lẫn ca rỗng.

**Viết expected value sai và tin actual output.** Một `assert` thất bại là tín hiệu cần xem lại cả code lẫn expected:

```python
def double(value):
    return value * 2

assert double(4) == 9
```

```text
AssertionError
```

Theo định nghĩa, expected đúng là `8`, nên sửa assertion thành `== 8`; không sửa function chỉ để làm ca kiểm tra sai qua được. Nếu requirement nói một điều khác, phải đọc lại requirement trước khi chọn phía cần sửa.

**Chỉ thử value ở giữa, bỏ boundary.** Với quy tắc “từ 15 trở lên”, ba ca này phân biệt dấu `>` với `>=`:

```python
def eligible(score):
    return score >= 15

for score in [14, 15, 16]:
    print(score, eligible(score))
```

```text
14 False
15 True
16 True
```

Nếu lỡ viết `score > 15`, ca 14 và 16 vẫn đúng; chỉ ca `15` bắt được lỗi. Mỗi case nên có lý do tồn tại, không chỉ tăng số dòng test.

## Trường hợp biên

`assert` bị bỏ qua nếu chạy Python với optimization `-O`, nên nó hợp cho test và kiểm tra giả định lúc phát triển, không thay một quy tắc validation bắt buộc ở input của chương trình. Một ca đúng không chứng minh mọi input đúng; nó chỉ cho bằng chứng ở trường hợp đó. Với function có nhiều nhánh, chọn ít nhất một case cho mỗi nhánh và các value sát ranh giới. Khi actual khác expected, lần theo state trước và sau từng lượt để tìm điểm lệch đầu tiên.

## Một test đúng phải có khả năng làm code sai thất bại

```python
def shipping_fee(total):
    if total >= 100:
        return 0
    return 10

assert shipping_fee(99) == 10
assert shipping_fee(100) == 0
assert shipping_fee(101) == 0
print("checks passed")
```

Ba assertion đi qua hai miền và đúng ranh giới. Nếu ai sửa >= thành >, case 100 sẽ thất bại. Chỉ thử 50 và 150 không bắt được lỗi ấy dù đã đi qua cả hai nhánh.

### Expected phải đến từ quy tắc

Đừng chạy function, thấy output là 10 rồi ghi expected = 10 chỉ để test xanh. Với mỗi case, hãy dùng quy tắc miễn phí từ 100 để tự xác định kết quả trước khi nhìn implementation.

Một test tốt trả lời một nghi ngờ cụ thể: có sai dấu bằng không, có xử lý số lượng 0 không, có vô tình dùng state từ lần gọi trước không? Không cần hàng trăm giá trị ngẫu nhiên nếu ba giá trị có chủ đích đã phân biệt được lỗi đang xét.

assert tiện cho các kiểm tra học tập và kiểm thử, nhưng có thể bị bỏ khi Python chạy ở chế độ tối ưu. Quy tắc xác thực đầu vào bắt buộc của chương trình thật cần được viết bằng điều kiện và cách báo lỗi phù hợp, không dựa riêng vào assert.

## Tóm tắt

- Tính expected value độc lập trước khi chạy function.
- Chọn ca thường, ca rỗng và ca boundary theo rule của function.
- `assert` đúng đi tiếp im lặng; sai báo `AssertionError`.
- Một test thất bại cần kiểm tra cả code lẫn expected value.
- Dùng bảng state nhỏ để tìm lượt đầu tiên kết quả đi lệch.

Bài project tiếp theo ghép function, loop và condition thành một báo cáo có contract input/output rõ ràng.
