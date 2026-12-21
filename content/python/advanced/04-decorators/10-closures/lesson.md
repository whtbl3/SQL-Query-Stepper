---
schema_version: 1
title: "Truyền hàm và tạo closure"
description: "Tạo một bộ lọc ghi nhớ ngưỡng đã chọn."
id: python-advanced-closures
order: 14
status: published
estimated_minutes: 33
time_breakdown:
  reading: 15
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-text-bytes"]
runtime_target: CPython 3.12
---

# Truyền hàm và tạo closure

## Điều bạn cần làm được

Bạn cần phân biệt capture một name với chụp một value và nhận ra state được chia sẻ giữa các function đóng trên cùng scope.

## Truyền function mà chưa gọi nó

Trong Python, function là object. Bạn có thể đặt tên khác cho nó, giữ nó trong một collection hoặc truyền nó vào một function khác. `transform` là object function; `transform(...)` là lời gọi tạo ra một kết quả. Dấu ngoặc làm nên khác biệt.

Một function được định nghĩa bên trong function khác có thể tiếp tục dùng name từ lần gọi bên ngoài, ngay cả khi function bên ngoài đã kết thúc. Function bên trong cùng những name nó giữ được tạo thành một **closure**.

## Một value được giữ lại

```python
def make_filter(minimum: int):
    def accepted(score: int) -> bool:
        return score >= minimum
    return accepted

passes = make_filter(70)
print(passes(75))
print(passes(60))
```

```text
True
False
```

`make_filter(70)` trả về function `accepted`, không gọi nó. Sau khi `make_filter` kết thúc, `accepted` vẫn đọc được `minimum` của lần gọi ấy. Gọi `make_filter(90)` sẽ tạo một closure khác với value riêng.

## Name được giữ ở đâu?

Khi `make_filter(70)` chạy, Python tạo scope cho lần gọi ấy và gắn `minimum` với `70`. Function `accepted` được tạo trong scope đó rồi trả ra ngoài. Dù lời gọi `make_filter` đã kết thúc, function được trả vẫn có đường truy cập tới name `minimum` mà nó cần. Đó là lý do `passes(75)` còn so được với `70`. Nếu gọi `make_filter(90)`, một scope mới được tạo; hai closure không dùng chung `minimum` của nhau.

Điểm tinh tế là closure giữ **binding**, không phải luôn chụp value tại lúc định nghĩa. Nếu một function bên ngoài thay đổi name ấy trước khi function bên trong chạy, function bên trong có thể thấy value mới. Trong vòng `for` tạo nhiều function, các function được định nghĩa trong cùng scope có thể cùng nhìn name loop sau khi loop kết thúc. Khi cần một value riêng cho từng function, hãy tạo một scope qua factory function hoặc cố ý bind bằng default argument. Đừng dùng default argument như một mẹo thuộc lòng; hãy giải thích nó tạo một binding tại thời điểm định nghĩa.

## Closure giữ name, nên phải chú ý lúc value đổi

Closure không đơn giản chụp một bản sao của value tại dòng `def`. Nó tham chiếu tới name trong scope bao quanh. Điều này quan trọng khi tạo nhiều function trong loop: nếu cùng giữ một name đang thay đổi, các function có thể cùng thấy value cuối cùng. Khi cần mỗi function giữ một value riêng, hãy tạo một scope mới cho mỗi lần hoặc truyền value qua parameter mặc định có chủ đích.

Closure hợp với một hành vi ngắn và ít state. Nếu state lớn, cần nhiều method hoặc cần nhìn trực tiếp các attribute, một callable object có `__call__` có thể dễ đọc hơn. Bài về decorator tiếp theo dùng closure để bọc một function khác.

## Function object và lời gọi function

Khi viết `predicate = make_filter(70)`, phần bên phải **gọi** factory và trả về một function object; `predicate` giữ object ấy. Khi viết `predicate(75)`, ta mới gọi function được giữ. Nếu truyền `predicate(75)` vào một function mong chờ callback, ta đang truyền Boolean kết quả thay vì truyền callback. Nhìn dấu ngoặc ở đúng chỗ là cách đơn giản nhất để phân biệt việc truyền hành vi với thực hiện hành vi.

Function object cũng có identity. Hai lần gọi `make_filter(70)` tạo hai function object khác nhau dù chúng có thể trả cùng kết quả với mọi score. Điều này giúp mỗi closure có state hoặc cấu hình riêng. Nó cũng có nghĩa không nên dùng identity của callback để suy ra hai callback “làm cùng việc” nếu chúng được tạo ở hai lần gọi khác nhau.

## Khi closure bắt đầu khó đọc

Một closure có thể giữ state mutable và dùng `nonlocal` để cập nhật binding ở scope ngoài. Điều đó hữu ích cho counter nhỏ, nhưng nếu phải theo dõi nhiều biến, reset, inspect và serialize state, một class thường rõ hơn. Class đặt state thành instance attributes và cho phép nhiều method có tên. Closure hợp với một hành vi ngắn được cấu hình lúc tạo, như bộ lọc ngưỡng trong bài.

Tự kiểm tra: `low = make_filter(50)` và `high = make_filter(90)` khi cùng nhận `75` lần lượt trả `True` và `False`. Mỗi closure đọc binding `minimum` của lần gọi đã tạo ra nó, không đọc một biến global dùng chung.
## Biến thể: hai cấu hình độc lập

Mỗi lần gọi factory tạo binding riêng cho `minimum`:

```python
def make_filter(minimum):
    def accepted(score):
        return score >= minimum
    return accepted

low = make_filter(50)
high = make_filter(90)
print(low(75), high(75))
```

```text
True False
```

`low` và `high` dùng cùng code của `accepted`, nhưng mỗi function object giữ scope của lần tạo nó. Đây là cách cấu hình một behavior ngắn mà không cần truyền threshold lại ở mỗi lần kiểm tra.

## Ba lỗi về thời điểm và binding

**Gọi callback quá sớm.** `make_filter(70)` trả function; thêm `(75)` ngay sẽ gọi nó và cho Boolean:

```python
def make_filter(minimum):
    def accepted(score):
        return score >= minimum
    return accepted

callback = make_filter(70)(75)
print(callback(80))
```

```text
TypeError: 'bool' object is not callable
```

Nếu nơi nhận cần callback, truyền `make_filter(70)` chưa gọi tiếp. `callback` khi ấy là function; nó chỉ được gọi lúc có score cần kiểm tra.

**Tưởng loop variable được chụp riêng ở mỗi lượt.** Các function dưới đây cùng đọc `limit` khi được gọi, sau khi loop kết thúc:

```python
checks = []
for limit in range(3):
    checks.append(lambda value: value >= limit)
print([check(1) for check in checks])
```

```text
[False, False, False]
```

Tất cả thấy `limit == 2`. Nếu cần ba ngưỡng `0`, `1`, `2`, tạo scope mới bằng factory như `make_filter(limit)` trong mỗi lượt. Code không raise lỗi, nhưng result sai với điều người viết dễ ngầm mong.

**Gán lại name ngoài mà thiếu `nonlocal`.** Khi có phép gán trong inner function, Python xem name là local ở đó:

```python
def counter():
    count = 0
    def next_count():
        count = count + 1
        return count
    return next_count

print(counter()())
```

```text
UnboundLocalError: cannot access local variable 'count' where it is not associated with a value
```

Sửa bằng `nonlocal count` ở đầu `next_count`. Nó nói rõ phép gán cập nhật binding trong scope bao quanh, không tạo local name mới. Với state nhiều field, class có attributes có thể rõ hơn.

## Trường hợp biên và giới hạn

Closure giữ reference tới object được bind, không tự copy object mutable. Nếu một list được giữ và caller còn sửa list ấy, behavior của closure có thể đổi. Với threshold là integer, value immutable nên trường hợp này đơn giản hơn. Hai closure tạo từ hai lời gọi riêng có thể cho cùng output nhưng không phải cùng function object. Khi callback cần inspect hoặc reset nhiều state, class với `__call__` có thể hợp lý hơn. Khi chỉ cần một predicate ngắn với một threshold cố định, closure giữ code gần chỗ cấu hình.

## Vì sao ba function đều có thể đọc giá trị cuối?

```python
functions = []
for factor in [1, 2, 3]:
    functions.append(lambda value: value * factor)
print([function(10) for function in functions])
```

Output là `[30, 30, 30]`. Các function đọc name factor khi được gọi, lúc vòng lặp đã để factor bằng 3. Chúng không tự chụp lần lượt 1, 2, 3.

Có thể dùng một factory tạo scope riêng cho mỗi function, hoặc default argument như `lambda value, factor=factor: value * factor` khi đúng contract. Default được đánh giá lúc tạo function nên mỗi function giữ default khác nhau trong ví dụ.

### State trong closure cần có vòng đời rõ

Một factory trả hai function cùng tham chiếu một list sẽ tạo state chung cho hai function đó. Gọi factory lần nữa có thể tạo một nhóm state độc lập. Cần xác định nhóm nào được phép nhìn thấy cùng thay đổi, giống khi thiết kế instance attributes.

nonlocal cho phép gán lại name ở scope bao ngoài phù hợp; nó không cần thiết chỉ để append vào list đã được capture. Phân biệt rebinding với mutation vẫn là nền tảng khi chuyển từ object đơn giản sang closures.

## Tóm tắt

- Function là object có thể giữ trong name, truyền đi và gọi sau.
- Closure giữ quyền truy cập tới binding trong scope tạo ra nó.
- Hai lần gọi factory tạo hai closure với state riêng.
- Loop variable có thể được đọc muộn, khiến nhiều closure thấy value cuối.
- Dùng `nonlocal` khi inner function cần gán lại binding ngoài.

Bài sau dùng closure để tạo decorator bọc một function và giữ đúng arguments, return value cùng metadata.
