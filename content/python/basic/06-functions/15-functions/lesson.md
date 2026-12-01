---
schema_version: 1
title: "Tham số và return"
description: "Viết hàm nhận dữ liệu và trả kết quả cho nơi gọi."
id: python-basic-functions
order: 17
status: published
estimated_minutes: 30
time_breakdown:
  reading: 14
  practice: 12
  quiz: 4
prerequisites: ["python-basic-loop-control"]
runtime_target: CPython 3.12
---

# Tham số và return

Khi một nhóm thao tác cần được dùng lại, ta có thể đặt nó trong một **function**. Function có tên, nhận input qua **parameters**, thực hiện phần thân khi được gọi, rồi có thể gửi một value về nơi gọi bằng `return`.

## Điều bạn cần làm được

Bạn cần xác định contract đầu vào–đầu ra của function và phân biệt trả kết quả cho caller với chỉ in ra màn hình.

## Từ định nghĩa tới lời gọi

```python
def greeting(name):
    return f"Hello, {name}"

print(greeting("Maya"))
print(greeting("Leo"))
```

```text
Hello, Maya
Hello, Leo
```

Dòng `def` chỉ **định nghĩa** function; phần thân chưa chạy tại thời điểm đó. Khi Python gặp `greeting("Maya")`, string `"Maya"` là **argument** được đưa vào parameter `name`. Function tạo string mới rồi `return` nó. Lời gọi thứ hai chạy cùng phần thân với một argument khác.

`return` kết thúc lần gọi và đưa value về expression đã gọi function. Vì vậy `print(greeting("Maya"))` nhận string do `greeting()` trả về và hiển thị nó. Nếu thay `return` bằng `print()` bên trong `greeting()`, function sẽ hiển thị text nhưng lời gọi không nhận được string để dùng tiếp. Hai hành động đó không tương đương.

## Definition, call và local scope

Khi Python chạy statement `def greeting(name):`, nó tạo một function object và gắn name `greeting` với object ấy. Phần thân chưa chạy. Chỉ khi chương trình gặp lời gọi, Python mới đưa argument vào parameter và thực hiện block indent. Vì script chạy theo thứ tự, lời gọi xuất hiện trước khi statement `def` được thực hiện sẽ chưa tìm thấy name của function.

**Argument** là value tại nơi gọi; **parameter** là name trong định nghĩa nhận value ấy. Với `greeting("Maya")`, `"Maya"` là argument, `name` là parameter. Mỗi lời gọi có một lần gắn parameter riêng. Value cũ của `name` không tự giữ lại cho lời gọi kế tiếp, nên cùng một function có thể xử lý `"Maya"` rồi `"Leo"` mà không sửa body.

Name tạo trong function thường thuộc **local scope** của lần gọi. Sau `greeting("Maya")`, code ngoài function không thể tự đọc `name` chỉ vì parameter ấy từng tồn tại. Muốn dùng kết quả bên ngoài, hãy nhận return value: `message = greeting("Maya")`. `message` là name bên ngoài trỏ tới string được trả về; `name` vẫn chỉ là parameter của function.

## Một function nên trả lời một câu hỏi rõ

Ta có thể dùng kết quả trả về trong expression khác:

```python
def double(value):
    return value * 2

total = double(4) + double(6)
print(total)
```

```text
20
```

Mỗi lời gọi trả về một value, nên ta có thể kết hợp chúng trong cùng một phép tính. Một function chỉ in kết quả sẽ không cho phép cách kết hợp ấy.

Khi viết function, hãy xác định input cần thiết, value cần trả về, và liệu phần thân có đang làm quá nhiều việc khác nhau không. Bài tiếp theo sẽ dùng những input rất nhỏ để kiểm tra function có giữ đúng lời hứa của mình hay chưa.

`return` kết thúc lần gọi ngay tại dòng ấy. Những statement phía sau `return` trên cùng đường chạy không được thực hiện. Nếu body kết thúc mà không gặp `return`, Python tự trả về `None`. Vì vậy, một function chỉ gọi `print()` có thể tạo output nhưng expression gọi nó vẫn có value `None`. Hãy tách hai câu hỏi: “người đọc nhìn thấy gì?” và “code gọi function nhận được gì?”.

Input cũng cần được mô tả rõ. `double(value)` định dùng number; nếu đưa string vào, `* 2` có thể lặp lại text thay vì tạo number gấp đôi. Python làm theo type của object thực tế, không theo điều bạn ngầm mong đợi từ tên function. Trước khi viết body, hãy nói function nhận type nào, trả type nào và có trường hợp đặc biệt nào.

**Tự kiểm tra:** `double(4) + double(6)` cho 20 vì hai lời gọi trả 8 và 12 rồi phép cộng mới chạy. Nếu `double()` chỉ `print()` hai number mà không `return`, mỗi lời gọi trả `None`, nên phép cộng không tạo được 20. Nếu không có `return` nào, `type(double(4)).__name__` sẽ là `NoneType`, dù màn hình có thể đã hiện một dòng do `print()` trong body. Đó là khác biệt giữa output và return value.
## Ba lỗi về argument và return value

**In thay vì return.** Caller nhận `None` dù màn hình đã có lời chào:

```python
def greeting(name):
    print(f"Hello, {name}")

message = greeting("Maya")
print(message)
```

```text
Hello, Maya
None
```

Nếu caller cần lưu hoặc ghép lời chào, sửa thân function thành `return f"Hello, {name}"`. Để caller quyết định lúc nào in. Output nhìn thấy và value của lời gọi là hai đường dữ liệu khác nhau.

**Thiếu argument bắt buộc.** Parameter `name` phải nhận value ở mỗi lời gọi:

```python
def greeting(name):
    return f"Hello, {name}"

print(greeting())
```

```text
TypeError: greeting() missing 1 required positional argument: 'name'
```

Sửa bằng `greeting("Maya")`. Sau này, default parameter cho phép argument tùy chọn, nhưng không có default thì Python không tự đoán name bạn muốn.

**Đọc parameter ở ngoài local scope.** Name trong function không tự tồn tại bên ngoài:

```python
def greeting(name):
    return f"Hello, {name}"

greeting("Maya")
print(name)
```

```text
NameError: name 'name' is not defined
```

Sửa bằng `message = greeting("Maya")` rồi đọc `message`. `return` là cầu nối từ local calculation ra nơi gọi; parameter chỉ là name của lần gọi đang chạy.

## Trường hợp biên và cách gọi

`greeting("")` vẫn trả `"Hello, "` vì body chưa đặt quy tắc cấm name rỗng. `double("A")` trả `"AA"` vì toán tử `*` với string mang nghĩa lặp lại; tên function không ép input thành number. Nếu function cần một type nhất định, hãy mô tả và kiểm tra ở ranh giới nhận input. `return` ở giữa một nhánh làm những dòng phía sau nhánh đó không chạy; function không có `return` trên một đường đi sẽ trả `None` ở đường ấy.

## Viết một phép tính có thể dùng ở nhiều nơi

Một lời gọi function là hành trình đi vào rồi quay ra. Theo value 30 để phân biệt tính toán, return và print.

![Argument 10 và 3 thành parameter price và quantity, return 30 để caller gán vào first.](/images/lessons/python-function-call.svg)

return đưa value về đúng vị trí lời gọi để caller dùng tiếp. print chỉ tạo output ở thời điểm được gọi. Vì thế, thay return bằng print có thể vẫn làm màn hình hiện 30 nhưng phép gán first không còn nhận 30; function không return tường minh sẽ trả None.

```python
def line_total(price, quantity):
    return price * quantity

first = line_total(10, 3)
second = line_total(5, 2)
print(first + second)
```

Output là `40`. Mỗi lời gọi có parameter riêng; return đưa một value về nơi gọi để gán hoặc dùng tiếp. Nếu thay return bằng print, function hiển thị 30 và 10 nhưng trả None, nên first + second không còn là phép cộng hai tổng tiền.

### Đặt một lời hứa nhỏ, kiểm tra được

Ở ví dụ này, contract là nhận giá và số lượng hợp lệ, trả tích của chúng, không tự in hóa đơn. Caller có thể in, cộng với dòng hàng khác hoặc kiểm tra kết quả. Tách phép tính khỏi cách hiển thị giúp cùng function phục vụ nhiều tình huống.

Nếu quantity bằng 0, kết quả là 0. Nếu số lượng âm không được phép, cần nêu điều đó trong contract và quyết định nơi kiểm tra. Không nên âm thầm đổi số âm thành số dương vì caller có thể đang dùng function cho nghiệp vụ hoàn tiền.

Khi viết function, hãy bắt đầu từ ví dụ lời gọi mong muốn và kết quả cần nhận. Sau đó mới viết thân function để đáp ứng lời hứa ấy.

## Tóm tắt

- `def` tạo function object; body chạy khi function được gọi.
- Argument ở nơi gọi được gắn vào parameter của lần gọi ấy.
- `return` kết thúc lần gọi và đưa value cho caller.
- `print` hiển thị output, không thay cho `return`.
- Parameter và local names không tự xuất hiện ở ngoài function.

Bài tiếp theo dùng những ca nhỏ, nhất là input rỗng và boundary, để kiểm tra function có giữ lời hứa hay không.
