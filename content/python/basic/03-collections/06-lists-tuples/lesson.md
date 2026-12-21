---
schema_version: 1
title: "Danh sách và tuple"
description: "Lấy phần tử theo vị trí và nhóm hai giá trị thành một bản ghi."
id: python-basic-lists-tuples
order: 8
status: published
estimated_minutes: 31
time_breakdown:
  reading: 15
  practice: 12
  quiz: 4
prerequisites: ["python-basic-input-conversion"]
runtime_target: CPython 3.12
---

# Danh sách và tuple

Cả list và tuple đều là **sequence**: các element của chúng có thứ tự và có thể đọc theo index. Python bắt đầu đếm ở `0`; index âm đi từ cuối sequence trở lại. Điểm khác lớn nhất là list **mutable**, còn tuple **immutable**.

```python
colors = ["red", "green", "blue"]
print(colors[0])
print(colors[-1])
print(colors[1:])
```

```text
red
blue
['green', 'blue']
```

`colors[1:]` là một **slice** bắt đầu ở index `1` và đi tới cuối. Kết quả là list mới. Nếu index vượt ra ngoài giới hạn, Python báo `IndexError`, nên hãy nhìn độ dài sequence trước khi đọc một vị trí không chắc tồn tại.

## Điều bạn cần làm được

Bạn cần chọn collection theo ý nghĩa dữ liệu, đọc đúng vị trí phần tử và biết operation nào tạo collection mới hoặc sửa collection cũ.

## Thứ tự và vị trí

Thứ tự là một phần của value: `["red", "blue"]` và `["blue", "red"]` không bằng nhau dù chứa cùng hai màu. Nếu `colors = ["red", "blue", "red"]`, cả hai lần xuất hiện của `"red"` đều được giữ, ở index `0` và `2`. `len(colors)` trả về 3, không phải 2. Việc đếm element khác với việc đếm value riêng biệt.

Slice hoạt động theo cùng quy tắc đã thấy ở string: điểm dừng không thuộc kết quả. `colors[0:2]` tạo list gồm hai element đầu. Slice trả về một list mới; nó không tự xóa element khỏi list cũ. Đọc một index vượt phạm vi sẽ báo `IndexError`, trong khi một slice vượt phạm vi thường dừng ở biên sequence. Hãy dự đoán cả *type* của kết quả: `colors[0]` là một string; `colors[0:1]` là list chứa một string.

## Thay đổi list

`append()` thêm một element vào cuối list. Method này thay đổi chính list và trả về `None`; đừng gán kết quả của `append()` cho name bạn muốn giữ list.

```python
colors = ["red", "green"]
colors.append("blue")
colors[0] = "yellow"
print(colors)
```

```text
['yellow', 'green', 'blue']
```

Cả lệnh gán vào index và lời gọi `append()` đều sửa object `colors` đang tham chiếu. Những name khác cùng tham chiếu list ấy sẽ nhìn thấy thay đổi; bài sau sẽ kiểm tra kỹ điều này.

## Mutable và immutable tác động lên thao tác nào?

Một lần `append()` luôn thêm **một** element. Nếu gọi `colors.append(["black", "white"])`, element mới là cả inner list, không phải hai string riêng. `extend(["black", "white"])` mới thêm từng element của iterable vào cuối list. Cả hai method thay đổi list tại chỗ và trả về `None`; vì vậy, `colors = colors.append("green")` sẽ khiến name `colors` tham chiếu tới `None`.

Tuple là immutable: không thể gán `items[0] = ...` hoặc gọi `append()` trên tuple. Nhưng immutable không có nghĩa mọi object *nằm trong* tuple đều bất biến. Nếu một element của tuple là list, bạn vẫn có thể sửa list ấy. Điều bị cấm là thay đổi vị trí element mà tuple đang giữ. Đây là một ranh giới giữa container và object được tham chiếu bên trong nó.

## Tuple giữ nguyên element

```python
colors = ("red", "green")
print(colors[0])
print(len(colors))
```

```text
red
2
```

Ta vẫn đọc tuple theo index, nhưng không thể viết `colors[0] = "yellow"`. Bài thực hành dùng list để thêm element và đọc đầu/cuối; sau đó hãy thử tự giải thích vì sao thao tác gán tương tự trên tuple thất bại.

## Chọn cấu trúc theo thao tác cần làm

Khi các element sẽ được thêm, xóa hoặc thay trong quá trình chạy, list diễn tả ý định ấy. Khi số vị trí và thứ tự của một nhóm value cần ổn định, tuple giúp người đọc biết bạn không định thay riêng element. Cả hai đều cho phép truy cập theo index và duyệt bằng `for`; sự khác biệt nằm ở khả năng sửa container.

Trước khi sang bài copying, thử dự đoán: với `letters = ["a", "b"]`, `letters.append("c")` làm `len(letters)` thành bao nhiêu? `letters[0:1]` trả về string hay list? Với `pair = ("a", "b")`, `pair[0]` có đọc được không và `pair[0] = "c"` có chạy được không? Bốn câu hỏi ấy tách việc **đọc** khỏi việc **thay đổi** một sequence.

Đáp án: sau `append("c")`, list có ba element. `letters[0:1]` là list chứa `"a"`, còn `letters[0]` mới là string. `pair[0]` đọc được `"a"`, nhưng phép gán vào `pair[0]` báo `TypeError` vì tuple không cho thay một vị trí. Đọc được một element không đồng nghĩa với sửa được nó.
## Ba lỗi hãy thử đọc traceback

**Đọc index không tồn tại.** List hai element chỉ có index `0`, `1`, `-1`, `-2` hợp lệ:

```python
colors = ["red", "blue"]
print(colors[2])
```

```text
IndexError: list index out of range
```

Sửa bằng index hợp lệ, hoặc kiểm tra `len(colors)` trước khi đọc vị trí do input cung cấp. Slice `colors[2:5]` lại trả list rỗng thay vì lỗi; index và slice có quy tắc biên khác nhau.

**Gán kết quả của `append`.** Method sửa list tại chỗ và trả `None`:

```python
colors = ["red"]
colors = colors.append("blue")
print(colors[0])
```

```text
TypeError: 'NoneType' object is not subscriptable
```

Sửa thành `colors.append("blue")` trên một dòng riêng. Sau đó `colors` vẫn là list `['red', 'blue']`. Khi cần list mới mà không sửa list cũ, phép ghép hoặc slice có ý nghĩa khác với `append`.

**Sửa vị trí của tuple.** Tuple cho đọc theo index nhưng không cho gán lại element:

```python
pair = ("red", "blue")
pair[0] = "green"
```

```text
TypeError: 'tuple' object does not support item assignment
```

Nếu các vị trí cần thay, dùng list. Nếu tuple biểu diễn một cặp ổn định, tạo tuple mới rồi gán name `pair` tới nó; không thể sửa container cũ tại chỗ.

## Trường hợp biên và lựa chọn

Một tuple chỉ có một element cần dấu phẩy: `("red",)` là tuple, còn `("red")` chỉ là string trong ngoặc. List và tuple rỗng đều có `len(...) == 0`; đọc element đầu sẽ báo `IndexError`. Index âm vẫn có giới hạn: `colors[-3]` không hợp lệ khi list chỉ có hai element. Slicing ngoài biên thường thu hẹp về phần tồn tại, nên hữu ích khi lấy một đoạn tùy chọn; đừng dùng nó nếu bạn cần phát hiện index sai. Chọn tuple khi số vị trí và ý nghĩa từng vị trí ổn định, list khi sẽ thêm hoặc thay element.

## Một giỏ hàng thay đổi và một bản ghi cố định vị trí

```python
items = ["pen", "book"]
items.append("bag")
first_item = items[0]
point = (3, 4)
print(first_item, len(items))
print(point[0], point[1])
```

Output là `pen 3` rồi `3 4`. List phù hợp với danh sách món có thể thêm bớt. Tuple thường phù hợp khi các vị trí cùng tạo một bản ghi, chẳng hạn tọa độ x–y. Đây là lựa chọn ý nghĩa; không phải cứ tuple là bản ghi hay list là dữ liệu cùng type do Python bắt buộc.

### Vị trí hợp lệ phụ thuộc chiều dài hiện tại

List ba phần tử có index không âm 0, 1, 2; index 3 gây IndexError. List rỗng không có phần tử đầu để lấy bằng [0]. Slicing thường cho một list mới và có thể trả list rỗng thay vì báo lỗi khi phạm vi vượt biên.

Tuple không cho gán lại ô, nhưng nếu một ô tham chiếu list mutable thì list ấy vẫn có thể đổi nội dung. “Tuple immutable” nói về các tham chiếu ở các vị trí của tuple, không đảm bảo mọi object bên trong đều bất biến. Bài sao chép tiếp theo sẽ làm rõ vì sao phải theo dõi cả lớp ngoài lẫn nội dung được chia sẻ.

## Tóm tắt

- List và tuple là sequence có thứ tự, đọc được bằng index hoặc slice.
- Index vượt biên báo `IndexError`; slice vượt biên có thể trả đoạn ngắn hoặc rỗng.
- `append` sửa list tại chỗ và trả `None`; `extend` thêm từng element của iterable.
- Tuple không cho gán lại vị trí; tuple một element cần dấu phẩy.
- Chọn container theo thao tác cần làm, không chỉ theo cách nó được in ra.

Bài tiếp theo xem việc sao chép list và vì sao hai name đôi khi vẫn thấy cùng một thay đổi.
