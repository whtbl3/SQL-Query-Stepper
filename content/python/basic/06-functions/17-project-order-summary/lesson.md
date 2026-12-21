---
schema_version: 1
title: "Basic project: Order Summary"
description: "Kết hợp list, function và condition để tạo báo cáo."
id: python-basic-project-order-summary
order: 19
status: published
estimated_minutes: 55
time_breakdown:
  reading: 15
  practice: 34
  quiz: 6
prerequisites: ["python-basic-small-checks"]
runtime_target: CPython 3.12
---

# Basic project: Order Summary

Đến đây bạn đã gặp các phần cần thiết để làm một chương trình nhỏ: values, collections, conditions, loops và functions. Bài tổng hợp này nối chúng thành một đường đi rõ ràng từ input tới output. Trước khi viết code, hãy quyết định từng phần cần nhận gì và trả gì.

## Điều bạn cần làm được

Bạn cần nối nhập dữ liệu, chuyển kiểu, kiểm tra, tổng hợp và hiển thị thành một luồng; kiểm tra từng ranh giới trước khi chạy cả chương trình.

## Quy tắc của báo cáo

Chương trình nhận một list giá nguyên không âm. Nó cần trả ba number: số món, tổng giá, và tổng sau giảm giá. Nếu tổng giá từ 100 trở lên, giảm 10; nếu thấp hơn, giữ nguyên. Ngưỡng **đúng 100** cũng được giảm.

## Đi qua thuật toán trước khi chạy

Tách yêu cầu thành **input**, **rule** và **output**. Input là list các integer không âm; mỗi element là một món, dù hai giá bằng nhau. Rule là cộng tất cả giá rồi trừ 10 *một lần* nếu tổng từ 100 trở lên. Output của `summarize()` là tuple theo thứ tự `count`, `total`, `payable`. Nói rõ ba phần này giúp bạn tránh đổi thứ tự return hoặc giảm giá ở từng element thay vì trên toàn bộ tổng.

Với `[30, 20, 50]`, `len()` cho 3. `total` bắt đầu bằng 0, rồi thành 30, 50, 100 qua ba lượt. Chỉ sau khi loop kết thúc, condition `total >= 100` mới được kiểm tra; nó đúng nên `payable` là 90. Đặt việc giảm giá trong loop sẽ khiến bạn xử lý một tổng còn đang thay đổi và có thể giảm nhiều lần.

`payable = total` là value mặc định cho trường hợp không giảm. Nhánh `if` chỉ gán lại khi đạt ngưỡng. Vì thế, ở cả hai đường đi, `payable` đã có value trước `return`. Nếu bạn tạo `payable` chỉ trong nhánh `if`, tổng dưới 100 sẽ làm function đọc một name chưa được gán.

Function nhận list đã có, không tự hỏi người dùng bằng `input()`. Phần đọc text, nếu có, thuộc bước gọi function. Nhờ ranh giới này, bạn kiểm tra thuật toán bằng cách đưa thẳng các list nhỏ vào `summarize()` và đối chiếu tuple trả ra. Sau khi return value đúng, mới xem script in từng value thành ba dòng theo yêu cầu của bài code.

| Phần đã xử lý | Giá vừa đọc | Tổng đang giữ |
| --- | ---: | ---: |
| Chưa có món nào | — | 0 |
| Món thứ nhất | 30 | 30 |
| Món thứ hai | 20 | 50 |
| Món cuối | 50 | 100 |

Từ hàng cuối, báo cáo cần trả `(3, 100, 90)`. Viết tuple này trước khi chạy để có giá trị đối chiếu. Giờ ta ghép hai phép đếm và cộng với quyết định giảm giá sau vòng lặp.

```python
def summarize(prices):
    count = len(prices)
    total = 0
    for price in prices:
        total = total + price
    payable = total
    if total >= 100:
        payable = total - 10
    return count, total, payable

print(summarize([30, 20, 50]))
print(summarize([]))
```

```text
(3, 100, 90)
(0, 0, 0)
```

`count` đến từ độ dài list; `total` tích lũy từng giá; `payable` chỉ khác `total` khi condition đúng. Function **trả** ba value để code bên ngoài quyết định cách hiển thị. Nó không cần biết dữ liệu được nhập từ đâu.

## Kiểm tra các ranh giới

List rỗng không chạy thân `for`, nên kết quả là ba số 0. Với tổng 99, `payable` vẫn là 99. Với tổng 100, `payable` thành 90. Nếu có hai giá bằng nhau, list vẫn chứa hai element; đừng biến nó thành set chỉ để bỏ trùng, vì hai element bằng nhau vẫn có thể là hai món riêng.

Trong bài code trên trang, phần đọc input đã được chuẩn bị sẵn. Bạn chỉ cần hoàn thiện `summarize()` và in đúng ba dòng. Hãy viết phép tính trước, thử trường hợp rỗng và đúng ngưỡng, rồi mới dùng các ca khác. Một kết quả đúng cho ví dụ công khai chưa đủ để chứng minh function xử lý đúng toàn bộ quy tắc.

Hãy chuẩn bị bộ ca kiểm tra có lý do. `[]` phải trả `(0, 0, 0)` vì không có lượt cộng và không đạt ngưỡng. `[99]` trả `(1, 99, 99)`; `[100]` trả `(1, 100, 90)` vì đúng boundary được giảm. `[50, 50]` trả `(2, 100, 90)` vì hai element bằng nhau vẫn là hai món. Mỗi ca kiểm tra một điểm khác nhau của contract.

**Tự kiểm tra:** `[40, 60, 10]` cho `(3, 110, 100)`: ba element, tổng 110, trừ 10 đúng một lần. Nếu code trả 90, có thể bạn đã trừ hai lần; hãy xem discount được áp dụng ở đâu. Nếu code trả count 1 cho `[50, 50]`, có thể bạn đã bỏ phần tử trùng; hãy giữ list và dùng `len()` như đề bài. Đừng sửa output mẫu để che lỗi trong phép tính; lần theo nơi contract bị vi phạm.
## Biến thể: thử ngay hai phía ngưỡng

Giữ nguyên function, đổi input để kiểm tra rule ở `99`, `100` và trường hợp có hai giá trùng. Mỗi ca có lý do riêng:

```python
def summarize(prices):
    total = sum(prices)
    payable = total - 10 if total >= 100 else total
    return len(prices), total, payable

for prices in [[99], [100], [50, 50]]:
    print(summarize(prices))
```

```text
(1, 99, 99)
(1, 100, 90)
(2, 100, 90)
```

`sum(prices)` là built-in tính tổng; nó trả `0` cho list rỗng. Dạng viết gọn này tương đương loop cộng ở ví dụ chính, nhưng khi mới học hãy giữ loop nếu cần thấy mỗi bước. Hai món giá 50 vẫn là hai element, dù giá bằng nhau.

## Ba lỗi làm sai contract

**Giảm giá ngay trong loop.** Quy tắc nói trừ 10 một lần sau khi có tổng cuối, không phải mỗi khi tổng tạm đạt ngưỡng:

```python
total = 0
for price in [60, 40, 20]:
    total += price
    if total >= 100:
        total -= 10
print(total)
```

```text
100
```

Tổng đúng là 120, payable đúng là 110. Code sai trừ ở lượt thứ hai rồi tiếp tục cộng, đến lượt cuối lại trừ. Sửa bằng cách hoàn tất loop trước, sau đó tính `payable` một lần.

**Chỉ tạo payable trong nhánh giảm.** Tổng dưới ngưỡng làm name chưa có value:

```python
def summarize(prices):
    total = sum(prices)
    if total >= 100:
        payable = total - 10
    return payable

print(summarize([20]))
```

```text
UnboundLocalError: cannot access local variable 'payable' where it is not associated with a value
```

Sửa bằng `payable = total` trước `if`, rồi gán lại khi được giảm. Hoặc dùng một `else` gán value cho đường dưới ngưỡng.

**Biến list thành set để “làm sạch” giá trùng.** Hai món có cùng giá vẫn là hai món riêng:

```python
prices = [50, 50]
print(len(set(prices)), sum(set(prices)))
```

```text
1 50
```

Sửa bằng `len(prices)` và `sum(prices)` trên list gốc. Set dùng để đếm value khác nhau, không phù hợp khi mỗi lần xuất hiện là một món hàng.

## Trường hợp biên

Theo contract, giá phải là integer không âm. Ví dụ này chưa tự chặn `-5` hoặc string; nếu input đến từ người dùng, bước đọc cần conversion và validation trước khi gọi `summarize`. List rỗng cho `(0, 0, 0)`. Tổng đúng `100` được giảm vì dùng `>=`, còn `99` không. Output tuple của function khác ba dòng hiển thị trên trang; caller phải giải nén `count, total, payable` rồi in đúng format yêu cầu.

## Thiết kế dự án từ một ví dụ hoàn chỉnh

Trước khi code, hãy viết một đơn nhỏ trên giấy: pen giá 5 số lượng 2; book giá 20 số lượng 1. Tổng số đơn vị là 3, số dòng hàng là 2 và tổng tiền là 30. Ba chỉ số này không thay thế nhau.

### Chia việc theo dữ liệu đi qua

Đầu vào ban đầu là text. Sau khi chuyển kiểu, mỗi dòng hàng cần có mã hoặc tên, giá và số lượng. Bước tính dùng giá nhân số lượng rồi cộng vào tổng. Bước hiển thị chỉ định dạng kết quả đã tính, không lặp lại công thức theo một cách khác.

Nếu một dòng có số lượng không hợp lệ, hãy xác định chính sách trước: từ chối cả đơn hay bỏ dòng kèm thông báo? Không tự bỏ qua để chương trình chạy hết, vì người dùng có thể hiểu tổng tiền thiếu là tổng đầy đủ.

### Dùng những trường hợp làm lộ lỗi nối các bước

Thử đơn một dòng, đơn nhiều dòng, số lượng 0 và text số có khoảng trắng. Thử một giá trị không chuyển kiểu được để xem lỗi xuất hiện trước hay sau khi tổng đã bị cập nhật. Thử một tên có khoảng trắng để kiểm tra cách tách đầu vào có làm vỡ tên không.

Khi chương trình sai tổng, hãy kiểm tra lần lượt dữ liệu đã đọc, value sau chuyển kiểu và tổng sau từng dòng. Cách này xác định bước gây sai thay vì sửa đồng thời cả nhập, tính và in. Kết thúc dự án, bạn cần giải thích được vì sao từng bước nằm ở vị trí đó, không chỉ tạo được output của một ví dụ mẫu.

## Tóm tắt

- Xác định input, rule và output trước khi viết project.
- Cộng toàn bộ giá trước, rồi áp dụng discount đúng một lần.
- Tạo payable cho cả đường đạt và không đạt ngưỡng.
- Giữ list khi phần tử trùng vẫn có ý nghĩa riêng.
- Test input rỗng, ngay dưới và đúng tại ngưỡng.

Bạn đã hoàn thành mạch Basic bằng một function có thể kiểm tra độc lập. Phần Intermediate sẽ đưa chương trình ra nhiều file, đọc dữ liệu từ file và xây dựng các class để tổ chức state cùng behavior.
