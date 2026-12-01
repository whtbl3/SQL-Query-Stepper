---
schema_version: 1
title: "Biến cục bộ và phạm vi tên"
description: "Xác định tên nào được tìm trong hàm."
id: python-intermediate-scope
order: 1
status: published
estimated_minutes: 37
time_breakdown:
  reading: 21
  practice: 12
  quiz: 4
prerequisites: ["python-basic-project-order-summary"]
runtime_target: CPython 3.12
---

# Biến cục bộ và phạm vi tên

Giả sử phần chính của chương trình giữ trạng thái `"draft"` của một báo cáo. Một function cần in thử nhãn `"ready"`, nhưng sau khi gọi xong, phần chính vẫn phải giữ `"draft"`. Nếu bạn cho rằng hai chỗ viết `status` luôn là cùng một name, kết quả này sẽ có vẻ mâu thuẫn. Ta cần biết Python tìm name ở đâu trước khi hỏi nó đang giữ value nào.

Ở Basic, bạn đã truyền data vào function bằng parameter và nhận kết quả qua `return`. Bài này nhìn kỹ phần ít thấy hơn: mỗi lần gọi function có nơi riêng cho những name tạm. Hiểu nơi ấy giúp bạn đọc traceback và dự đoán tác dụng của phép gán, thay vì chỉ chạy code rồi nhìn output.

Một name không có nghĩa là một ô chứa value duy nhất trên toàn chương trình. Function tạo ra **local scope** của nó. Khi Python đọc một name trong function, nó tìm ở local scope trước; nếu không thấy, nó tiếp tục tìm ở phạm vi bên ngoài. Quy tắc này giải thích vì sao hai nơi có thể dùng cùng một cách viết mà không cùng thay đổi một value.

## Điều bạn cần làm được

Bạn cần dự đoán Python tìm một name ở đâu và thiết kế function nhận đủ dữ liệu thay vì phụ thuộc một global có thể thay đổi.

## Mô hình tìm name và cú pháp

**Scope** là phạm vi Python dùng để tìm một name. **Global scope** là nơi của các name ở mức module, ngoài function. **Local scope** là nơi của parameter và các name được gán trong một lời gọi function. Với function lồng nhau còn có **enclosing scope** ở function bao quanh. Thứ tự tìm khi *đọc* một name là:

```text
Local → Enclosing → Global → Builtins
```

Trong `def show(value):`, `value` là local parameter. Nếu thân có `result = value.upper()`, `result` cũng là local name. `return result` gửi object về caller; nó không đưa local name `result` ra global scope. Caller muốn giữ value phải tự gán, chẳng hạn `label = show("draft")`. `print(result)` chỉ hiển thị value, không chuyển nó về caller.

Việc *gán* có quy tắc khác với việc đọc. Phép gán thông thường trong function tạo hoặc thay local name. Python nhận ra các phép gán trong thân function trước khi chạy từng dòng, nên một dòng đọc nằm trước phép gán vẫn được xem là đọc local name. Đây là nguyên nhân của `UnboundLocalError` ở phần lỗi bên dưới.

## Cùng một name, hai nơi

```python
label = "outside"

def show():
    label = "inside"
    print(label)

show()
print(label)
```

```text
inside
outside
```

Trong `show()`, phép gán tạo local name `label`. Dòng `print(label)` bên trong function đọc name ấy. Sau khi lời gọi kết thúc, name bên ngoài vẫn tham chiếu tới `"outside"`. Phép gán trong function không tự sửa name ở ngoài.

| Bước | Scope đang chạy | Name được đọc | Value |
| --- | --- | --- | --- |
| Trước `show()` | global | `label` ở module | `"outside"` |
| Trong `show()` | local | `label` của lời gọi | `"inside"` |
| Sau `show()` | global | `label` ở module | `"outside"` |

Nếu gọi `show()` lần nữa, Python tạo một local scope mới cho lời gọi mới. Lần gọi thứ hai không sử dụng lại local name của lần đầu. Nhờ vậy, function có thể xử lý nhiều input mà không vô tình mang theo những variable tạm của lượt trước.

Nếu bỏ dòng `label = "inside"` trong function, Python không tìm được local `label` và sẽ đọc `label` bên ngoài. Trường hợp có phép gán trong function cần nhìn kỹ hơn: vị trí của phép gán ảnh hưởng đến lần đọc trước nó. Quy tắc ấy được giải thích ở phần tiếp theo.

## Thử ba biến thể trước khi xem lỗi

Biến thể đầu chỉ đọc global `team`; không có phép gán trong function nên Python tìm ra ngoài. Biến thể thứ hai dùng parameter cùng chữ `team`, vì vậy value do caller truyền che global name. Biến thể cuối truyền một list vào function rồi sửa chính list ấy. Chúng trả lời ba câu hỏi khác nhau về scope và object:

```python
team = "Blue"
def read_team():
    print(team)
def selected_team(team):
    print(team)
read_team()
selected_team("Red")
print(team)

tags = ["first"]
def add_tag(items):
    items.append("second")
add_tag(tags)
print(tags)
```

```text
Blue
Red
Blue
['first', 'second']
```

`selected_team("Red")` không đổi global `team`. Ngược lại, `add_tag(tags)` làm list đổi vì `items` và `tags` cùng tham chiếu một object. Nếu function cần giữ list gốc, nó phải tạo bản sao trước khi `append`. Scope không tự sao chép data cho bạn.

## Name của bạn có thể che builtin

Bước tìm name không chỉ xảy ra giữa local và global scope. Nếu bạn gán `len = 3` trong một function, `len(words)` ở function ấy sẽ thử gọi integer 3 và raise `TypeError`; Python không tiếp tục tìm builtin `len` vì đã tìm thấy local name. Tương tự, một global name cũng có thể che builtin trong module. Đây là lý do đặt name cho variable không chỉ là chuyện dễ đọc: một name trùng builtin có thể đổi ý nghĩa của lời gọi ở những dòng sau. Khi thấy lỗi “object is not callable” ở một lời gọi quen thuộc, hãy kiểm tra name ấy đang tham chiếu gì.

## Phép gán quyết định cách đọc name

Giả sử `label` đã có value ở ngoài, rồi trong function ta đặt `print(label)` trước dòng `label = "inside"`. Nhìn theo thứ tự chạy, dễ nghĩ dòng in sẽ dùng value bên ngoài vì phép gán chưa xảy ra. Python không quyết định scope bằng cách chờ tới từng dòng. Khi phân tích function, nó nhận ra `label` được gán trong thân, nên mọi lần đọc name này trong function đều là local. Lần đọc đầu truy cập local name chưa có value và raise `UnboundLocalError`. Chuyển phép gán xuống cuối cũng không làm lần đọc trở thành global.

Hãy tách chuyện tìm name khỏi chuyện sửa object. `label = "new"` rebind một name để nó tham chiếu object khác. Ngược lại, `items.append("blue")` sửa list object đang được tham chiếu. Nếu caller truyền list đó vào function, caller nhìn thấy item mới dù function không gán lại `items`. Scope trả lời “Python tìm name ở đâu?”; tính mutable trả lời “ai thấy thay đổi của object?”. Hai câu hỏi này khác nhau. Một function có thể chỉ dùng local names nhưng vẫn thay đổi object do caller sở hữu.

## Scope lồng nhau và cách thiết kế function

Python có thể tìm name theo thứ tự local scope, scope của function bao quanh, global scope của module, rồi builtins. Thứ tự ấy thường gọi là **LEGB**. Function bên trong có thể đọc name ở function bên ngoài. Nếu function bên trong được trả về, nó vẫn có thể giữ liên hệ với scope đã tạo ra nó; đó là ý tưởng của **closure**. Tuy nhiên, đọc name ở ngoài không có nghĩa phép gán trong function bên trong sẽ tự sửa name ấy. Phép gán thông thường lại tạo local name, trừ khi bạn khai báo quy tắc khác.

`global` và `nonlocal` cho phép rebind ở scope bên ngoài, nhưng chỗ thay đổi state sẽ khó nhìn hơn. Đối với function tính toán, đưa value qua parameter và trả kết quả bằng `return` thường tạo lời hứa rõ hơn. Khi đọc code, hãy xác định name được gán ở scope nào, object có mutable không, và function trả kết quả hay chỉ in ra. Ví dụ nếu `show()` chỉ `print`, value bên ngoài vẫn như cũ; muốn caller nhận value mới, caller phải dùng kết quả được `return` hoặc chủ ý chia sẻ một mutable object.

## Ba lỗi dễ gặp và cách sửa

Lỗi thứ nhất: bạn thấy global `state` đã có value nên tưởng function sẽ đọc được nó ở dòng `print`. Nhưng phép gán `state` phía sau khiến Python phân loại `state` là local trong cả function:

```python
state = "draft"
def publish():
    print(state)
    state = "live"
publish()
```

```text
Traceback (most recent call last):
UnboundLocalError: cannot access local variable 'state' where it is not associated with a value
```

Truyền value vào bằng parameter và trả value mới làm nguồn data rõ ràng:

```python
state = "draft"
def publish(current):
    print(current)
    return "live"
state = publish(state)
print(state)
```

```text
draft
live
```

Lỗi thứ hai: local name `code` không tồn tại ở ngoài function, dù function đã chạy:

```python
def make_code():
    code = "A1"
make_code()
print(code)
```

```text
Traceback (most recent call last):
NameError: name 'code' is not defined
```

Hãy `return` value rồi gán kết quả ở caller:

```python
def make_code():
    code = "A1"
    return code
code = make_code()
print(code)
```

```text
A1
```

Lỗi thứ ba: bạn gán một integer vào name `len`, che built-in function cùng tên. Python đã tìm thấy integer nên không tìm tiếp built-in:

```python
len = 3
print(len(["a", "b"]))
```

```text
Traceback (most recent call last):
TypeError: 'int' object is not callable
```

Đổi name của biến đếm để `len` vẫn là function:

```python
label_count = 3
print(len(["a", "b"]))
print(label_count)
```

```text
2
3
```

Khi thấy một lời gọi quen thuộc báo “object is not callable”, hãy tìm xem name của function đã bị gán sang object nào. Khi thấy `NameError`, hỏi name được tạo ở scope nào. Với `UnboundLocalError`, kiểm tra mọi phép gán vào name trong thân function, kể cả phép gán nằm sau dòng lỗi.

## Trường hợp biên và giới hạn

Một name giữ `0`, `None` hoặc list rỗng vẫn là name đã được tìm thấy; Python không bỏ qua nó để tìm ở scope khác chỉ vì value “rỗng”. Ngược lại, name chưa từng được gán ở bất cứ scope nào trên đường tìm sẽ gây `NameError`. Local name trỏ tới một list lớn không nhân bản list đó: scope quyết định nơi tìm tham chiếu, không quyết định kích thước object.

Function lồng nhau có thêm enclosing scope. Function bên trong có thể đọc name bên ngoài; nếu được trả về, nó còn có thể giữ liên hệ với scope ấy. Đó là **closure**, sẽ học kỹ ở Advanced. `global` và `nonlocal` cho phép rebind ở scope xa hơn nhưng không nên dùng chỉ để tránh truyền parameter: càng nhiều nơi sửa chung state, càng khó biết value tại một dòng đến từ đâu.

## Hai cách viết cùng công thức, hai mức phụ thuộc

```python
rate = 0.1

def tax(amount):
    return amount * rate

print(tax(100))
rate = 0.2
print(tax(100))
```

Output là `10.0` rồi `20.0`. Function đọc rate khi được gọi, không chụp cố định giá trị 0,1 lúc định nghĩa. Caller nhìn tax(100) không thấy rõ kết quả còn phụ thuộc state nào ngoài argument.

Một thiết kế tường minh hơn là `def tax(amount, rate): return amount * rate`. Khi đó lời gọi thể hiện đủ dữ liệu cần thiết và có thể được kiểm tra độc lập với thứ tự các lệnh gán global.

### Vì sao đọc được global nhưng gán lại gây UnboundLocalError?

Khi có phép gán cho một name trong thân function, Python thông thường coi name ấy là local trong scope đó. Một lệnh đọc trước phép gán có thể vì vậy truy cập local chưa được gán, thay vì tìm global cùng tên. Không nên thêm global chỉ để làm lỗi biến mất: trước hết hãy hỏi function có thực sự cần thay state dùng chung không, hay nên nhận value rồi trả value mới.

Scope giúp xác định name nào được tìm; thiết kế tốt còn giúp người đọc biết dữ liệu nào đang đi vào và đi ra khỏi mỗi lời gọi.

## Ghi nhớ

- Tìm name theo Local → Enclosing → Global → Builtins; nơi gần nhất tìm thấy name được dùng.
- Parameter và name được gán trong function thường là local của từng lời gọi.
- Phép gán trong function khiến name được xem là local ngay cả ở dòng đọc trước phép gán.
- `return` đưa value ra cho caller; `print` chỉ hiển thị, không truyền value về.
- Scope của name khác với tính mutable của object mà name đang tham chiếu.
- Name trùng built-in như `len` có thể khiến lời gọi quen thuộc báo `TypeError`.

Ở bài tiếp theo, ta xem function ghép argument với parameter và giữ default value qua nhiều lời gọi. Mô hình “name thuộc lời gọi nào” sẽ giúp bạn hiểu vì sao một default list có thể sống lâu hơn local scope.
