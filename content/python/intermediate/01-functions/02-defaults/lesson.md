---
schema_version: 1
title: "Đối số có tên và giá trị mặc định"
description: "Dùng None để tạo list riêng mỗi lần gọi."
id: python-intermediate-defaults
order: 2
status: published
estimated_minutes: 36
time_breakdown:
  reading: 20
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-scope"]
runtime_target: CPython 3.12
---

# Đối số có tên và giá trị mặc định

Một trang hiển thị lời chào cho nhiều người: phần lớn câu kết thúc bằng `!`, đôi khi lại cần dấu `.`. Nếu mỗi lời gọi đều phải truyền cả tên lẫn dấu câu, caller phải lặp một lựa chọn giống nhau. Nếu function lặng lẽ giữ một list dùng chung cho các lời gọi, kết quả còn nguy hiểm hơn: dữ liệu của người trước xuất hiện trong lời gọi của người sau. Default value giải quyết vấn đề đầu, nhưng chỉ khi bạn hiểu lúc nào nó được tạo mới tránh được vấn đề thứ hai.

Khi gọi function, Python ghép mỗi **argument** với một **parameter**. Bạn có thể đưa argument theo vị trí hoặc theo tên. Một parameter có **default value** thì có thể được bỏ qua ở lời gọi; Python dùng default khi không có argument tương ứng.

## Điều bạn cần làm được

Bạn cần đọc signature như một contract và giải thích được thời điểm tạo default, đặc biệt khi default là object mutable.

## Mô hình ghép argument

Hãy xem signature như một danh sách chỗ nhận value. Python điền positional arguments từ trái sang phải, rồi điền keyword arguments theo tên. Chỗ nào chưa được điền mà có default thì dùng default; chỗ bắt buộc còn trống khiến lời gọi thất bại trước khi thân function chạy.

```text
greeting("Leo", punctuation=".")
           │               │
           ▼               ▼
        name="Leo"   punctuation="."
```

Trong cú pháp `def greeting(name, punctuation="!"):`, `name` là parameter bắt buộc; `punctuation` là parameter có default. Ở lời gọi `greeting("Leo", punctuation=".")`, string thứ nhất đi vào `name` theo vị trí, còn string thứ hai đi vào `punctuation` theo tên. Bạn có thể bỏ keyword thứ hai để dùng `!`. Không thể vừa điền `name` theo vị trí vừa điền nó lần nữa theo tên.

Một lời gọi có thể dùng keyword argument theo thứ tự khác với thứ tự trong signature, miễn mỗi parameter chỉ nhận một value. Nhưng positional argument phải đi trước keyword argument trong cú pháp lời gọi thông thường. Khi code báo `TypeError` ở lúc gọi, hãy kiểm tra việc ghép argument trước khi tìm lỗi trong thân function. Python chưa chạy thân nếu không ghép được đầy đủ các parameter bắt buộc.

```python
def greeting(name, punctuation="!"):
    return f"Hello, {name}{punctuation}"

print(greeting("Maya"))
print(greeting("Leo", punctuation="."))
```

```text
Hello, Maya!
Hello, Leo.
```

Ở lời gọi đầu, `name` nhận `"Maya"` theo vị trí, còn `punctuation` dùng `"!"`. Lời gọi sau truyền `punctuation` theo tên nên thay default bằng `"."`. Keyword argument làm rõ một lựa chọn, nhất là khi function có nhiều parameter cùng type.

| Lời gọi | `name` | `punctuation` | Kết quả |
| --- | --- | --- | --- |
| `greeting("Maya")` | `"Maya"` | default `"!"` | `"Hello, Maya!"` |
| `greeting("Leo", punctuation=".")` | `"Leo"` | `"."` | `"Hello, Leo."` |
| `greeting("Ava", "?")` | `"Ava"` | `"?"` | `"Hello, Ava?"` |

Hàng thứ ba là một biến thể hợp lệ: cả hai arguments đều theo vị trí. Nó chạy đúng, nhưng keyword `punctuation="?"` thường giúp người đọc nhận ra ý định nhanh hơn. Thay `"Ava"` bằng string rỗng, function vẫn trả `"Hello, !"`; Python không tự kiểm tra một tên có “hợp lý” hay không. Nếu muốn từ chối tên rỗng, bạn cần viết quy tắc ấy trong function.

## Default mutable có thể sống qua nhiều lời gọi

Default được tạo khi Python **định nghĩa** function, không tạo lại mỗi lần gọi. Với number hoặc string immutable, điều này ít gây bất ngờ. Với list mutable, hai lần gọi có thể cùng sửa một object:

```python
def collect(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items

print(collect("red"))
print(collect("blue"))
```

```text
['red']
['blue']
```

`None` là tín hiệu “người gọi chưa đưa list”. Mỗi lời gọi như vậy tạo list mới trong thân function. Nếu viết `items=[]` ngay trong phần parameter rồi append vào đó, lời gọi thứ hai sẽ nhìn lại list đã bị lời gọi đầu sửa.

Theo dõi từng bước của `collect("red")`: argument `item` nhận `"red"`, `items` nhận default `None`, điều kiện `items is None` đúng, và `items = []` tạo một list mới trước khi `append`. Lời gọi đã xong thì local `items` của nó hết vòng đời, nhưng list trả về vẫn được caller giữ nếu caller gán kết quả. Ở `collect("blue")`, function lại nhận `None` và tạo một list mới khác; đó là lý do hai dòng in không cộng dồn.

Một biến thể khác là truyền list có sẵn: `shared = []; collect("green", shared)` trả `["green"]` và `shared` cũng thành `["green"]`. Function đang sửa object do caller cung cấp. Nếu yêu cầu của function là không sửa list ấy, hãy copy nó trước khi append; default `None` chỉ giải quyết chuyện không dùng chung *default list*, không tự làm lời gọi trở nên thuần khiết.

Khi đọc một signature, hãy kiểm tra parameter nào là bắt buộc, parameter nào có default, và default ấy có mutable không. Sau đó thử hai lời gọi liên tiếp: lỗi dùng chung state thường không xuất hiện ở lời gọi đầu.

## Signature là lời hứa với caller

Signature cho caller biết những lựa chọn nào được chấp nhận. Trong `greeting(name, punctuation="!")`, `name` là bắt buộc còn `punctuation` có value sẵn. `greeting("Maya", ".")` truyền cả hai theo vị trí; `greeting("Maya", punctuation=".")` nêu rõ lựa chọn đang thay. Một parameter không thể vừa nhận positional argument vừa nhận keyword argument trong cùng lời gọi. `greeting("Maya", name="Leo")` sẽ raise `TypeError` trước khi function chạy vì `name` nhận hai value. Đó là lỗi ghép argument, không phải lỗi ở phép nối string trong thân function.

Thứ tự parameter cũng có ý nghĩa. Parameter có default thông thường đứng sau parameter bắt buộc. Với function nhiều option dễ nhầm, dấu `*` trong signature có thể buộc các parameter sau nó được truyền bằng keyword. Chẳng hạn caller nhìn `punctuation="."` sẽ dễ hiểu hơn một string thứ hai không có tên. Tuy nhiên, chỉ thêm quy tắc khi nó làm lời gọi rõ hơn; người đọc vẫn cần theo được value nào đi vào parameter nào.

## Vì sao mutable default gây bất ngờ?

Khi Python thực thi `def`, nó tạo function object và đánh giá các default expression lúc đó. Function object giữ các value ấy qua những lời gọi tiếp theo. Nếu default là `[]`, `append()` sửa chính list được giữ, nên lời gọi thứ hai thấy item từ lời gọi đầu. Với `None`, ta giữ một marker immutable rồi tạo list mới trong thân mỗi khi marker xuất hiện. Điều kiện `items is None` kiểm tra đúng marker đó. `if not items` lại coi cả list rỗng do caller cố ý đưa vào là “chưa truyền”, khiến function bỏ qua object của caller.

## Ba lỗi hay gặp

Lỗi đầu tiên là bỏ parameter bắt buộc. Thân function chưa chạy, vì Python không có value cho `name`:

```python
def greeting(name, punctuation="!"):
    return f"Hello, {name}{punctuation}"
print(greeting())
```

```text
Traceback (most recent call last):
TypeError: greeting() missing 1 required positional argument: 'name'
```

Truyền tên ở lời gọi:

```python
def greeting(name, punctuation="!"):
    return f"Hello, {name}{punctuation}"
print(greeting("Maya"))
```

```text
Hello, Maya!
```

Lỗi thứ hai là điền một parameter hai lần. `"Maya"` đã đi vào `name` theo vị trí; `name="Leo"` cố điền lại:

```python
def greeting(name, punctuation="!"):
    return f"Hello, {name}{punctuation}"
print(greeting("Maya", name="Leo"))
```

```text
Traceback (most recent call last):
TypeError: greeting() got multiple values for argument 'name'
```

Chọn một cách truyền `name`:

```python
def greeting(name, punctuation="!"):
    return f"Hello, {name}{punctuation}"
print(greeting("Leo", punctuation="."))
```

```text
Hello, Leo.
```

Lỗi thứ ba không gây traceback, nên càng dễ bỏ sót. Default list bên dưới được tạo một lần khi chạy `def`. `append` trong lần gọi thứ hai sửa lại chính list ấy:

```python
def add(item, items=[]):
    items.append(item)
    return items
print(add("red"))
print(add("blue"))
```

```text
['red']
['red', 'blue']
```

Nếu mỗi lời gọi không truyền list cần kết quả riêng, dùng marker `None` và tạo list trong thân:

```python
def add(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items
print(add("red"))
print(add("blue"))
```

```text
['red']
['blue']
```

## Ranh giới cần nhớ

`None` ở đây là marker do function tự quy ước, không phải một cách viết thần kỳ. Caller cố ý truyền `None` cũng được hiểu là “không đưa list”. Nếu `None` là một input có ý nghĩa riêng, bạn cần marker khác. Đừng thay `items is None` bằng `if not items`: một list rỗng do caller đưa vào cũng là false, và function sẽ lặng lẽ bỏ object ấy để tạo list mới.

Default là một object được giữ ở function object, không phải một đoạn code được chạy lại ở mỗi lời gọi. Điều đó áp dụng cả với expression tạo thời gian hoặc data khác: value chỉ phản ánh lúc định nghĩa function. Với một collection rất lớn, việc dùng chung object có thể tiết kiệm tạo lại, nhưng nếu function sửa nó thì state chung cần được thiết kế rõ ràng. Khi không cần giữ state giữa các lời gọi, marker và tạo mới trong thân thường dễ dự đoán hơn.

## Một list mặc định có thể nối hai lời gọi độc lập

```python
def collect(value, values=None):
    if values is None:
        values = []
    values.append(value)
    return values

print(collect("A"))
print(collect("B"))
```

Output là `['A']` và `['B']`. Mỗi lần không truyền values, thân function tạo một list mới. Nếu default là `values=[]`, object list được tạo lúc định nghĩa và có thể được dùng lại qua nhiều lời gọi.

### Không thay None bằng kiểm tra truthiness tùy tiện

Viết `if not values: values = []` sẽ thay cả list rỗng do caller chủ động truyền. Nếu contract yêu cầu thêm vào chính list của caller, điều đó làm mất liên kết mong muốn. `is None` phân biệt không cung cấp collection với cung cấp một collection đang rỗng.

Nếu None cũng là một đầu vào hợp lệ mang nghĩa riêng, cần một sentinel khác để biểu diễn “không truyền”. Đừng chọn default chỉ theo cách viết ngắn; hãy xác định ba trường hợp: caller bỏ argument, truyền một value rỗng và truyền một value đã có dữ liệu.

Argument có tên giúp lời gọi dễ đọc, nhưng tên parameter vì thế cũng là một phần của giao diện: đổi tên có thể làm lời gọi dùng keyword bị lỗi.

## Ghi nhớ

- Positional arguments đi vào parameters theo thứ tự; keyword arguments đi vào theo tên.
- Parameter bắt buộc thiếu value và parameter được điền hai lần đều gây `TypeError` trước khi thân chạy.
- Default expression được đánh giá khi định nghĩa function, không phải ở mỗi lời gọi.
- Default mutable bị sửa sẽ giữ thay đổi cho những lời gọi về sau.
- Dùng `None` làm marker rồi tạo collection trong thân khi mỗi lời gọi cần object riêng.
- Truyền một list có sẵn có thể cho function quyền sửa list ấy; hãy ghi rõ quy tắc này.

Bài tiếp theo dùng function và loop để tạo collection mới bằng comprehension. Bạn vẫn sẽ phải nhìn rõ input nào được dùng, value nào được tạo, và có object nào bị sửa hay không.
