---
schema_version: 1
title: "Tra cứu với dict và loại trùng với set"
description: "Tra cứu giá trị theo khóa và đếm phần tử duy nhất."
id: python-basic-dicts-sets
order: 10
status: published
estimated_minutes: 30
time_breakdown:
  reading: 14
  practice: 12
  quiz: 4
prerequisites: ["python-basic-list-copy"]
runtime_target: CPython 3.12
---

# Tra cứu với dict và loại trùng với set

Dict và set đều có thể bắt đầu bằng dấu `{}`, nhưng chúng tổ chức data cho hai operation khác nhau. **Dict** là một mapping từ key tới value. **Set** chỉ giữ những element khác nhau, không gắn mỗi element với value riêng.

```python
colors = {"red": 3, "blue": 2}
print(colors["red"])
print(colors.get("green"))
```

```text
3
None
```

Dấu `[]` tra value theo key và gây `KeyError` nếu key không có. `get()` trả về `None` cho key vắng mặt nếu bạn chưa chỉ định value dự phòng. Dùng `in` với dict để kiểm tra **key**, không phải value: `"red" in colors` là `True`.

## Điều bạn cần làm được

Bạn cần chọn dict khi cần tra theo khóa, set khi cần kiểm tra thành viên và nêu rõ chính sách với khóa bị lặp hoặc không tồn tại.

## Dict tìm value bằng key

Với `colors = {"first": "red", "second": "blue"}`, expression `colors["first"]` trả về `"red"`; key `"first"` chỉ là một string, không phải index số. Gán `colors["first"] = "green"` thay value gắn với key đã có. Gán một key chưa có thêm một cặp mới. `len(colors)` đếm số key–value pairs, không đếm số ký tự hay số value khác nhau.

Các key phải duy nhất trong một dict. Nếu literal ghi cùng key hai lần, value của lần sau sẽ thắng; code vẫn chạy nhưng dữ liệu trước bị thay thế. Nếu một key có thể vắng mặt, `get()` nhận default như `colors.get("third", "unknown")`. Nhưng `get()` mặc định trả `None` cho cả key vắng mặt lẫn key có value `None`; để phân biệt hai trường hợp ấy, hãy kiểm tra `"third" in colors`. Với key *bắt buộc* tồn tại, cách tra bằng `[]` và lỗi `KeyError` có thể làm data sai lộ ra sớm hơn.

Dict giữ thứ tự thêm key trong Python hiện đại, nhưng câu hỏi chính mà dict trả lời vẫn là “value nào gắn với key này?”. Nếu bạn muốn xử lý các cặp, `items()` cho từng key và value khi duyệt. Một dict rỗng là `{}`; khi cần thêm cặp, bạn có thể gán theo key vào nó.

## Set loại phần tử trùng

```python
names = ["Maya", "Leo", "Maya"]
unique = set(names)
print(len(unique))
print("Maya" in unique)
```

```text
2
True
```

`set(names)` tạo set từ các element của list. Hai lần xuất hiện `"Maya"` còn một element. Set không giữ position để đọc bằng index, và thứ tự hiển thị của set không nên được dùng làm kết quả xác định.

## Set giữ tư cách thành viên

Tạo `{"red", "red", "blue"}` cho hai element riêng biệt, nên `len()` là 2. Với hai set `a = {"red", "blue"}` và `b = {"blue", "green"}`, `a & b` là giao gồm `"blue"`; `a | b` là hợp gồm ba màu; `a - b` chỉ còn `"red"`. Các operation này dựa trên membership chứ không dựa vào vị trí. `set()` tạo empty set; `{}` tạo dict.

Các phép hợp, giao và hiệu của set hữu ích khi so sánh hai nhóm value. Nhưng set loại bỏ lần xuất hiện lặp lại. Nếu hai lần xuất hiện của `"red"` là hai element riêng cần đếm, hãy giữ list. Chọn collection dựa trên thông tin cần giữ, không chỉ vì cách viết nào ngắn hơn.

## Chọn theo câu hỏi cần trả lời

Nếu cần biết một key ứng với value nào, dict giữ quan hệ ấy. Nếu chỉ cần biết một element có mặt hay không hoặc đếm các element khác nhau, set biểu diễn trực tiếp hơn. Bài thực hành đếm số name duy nhất; hãy thử input rỗng để kiểm tra `len(set(...))` có trả về `0` như dự đoán không.

## Key và element cần ổn định

Dict key và set element phải dùng được để tra cứu ổn định; string, number và tuple chứa các value phù hợp thường dùng được, còn list mutable thì không. Nếu list thay đổi sau khi đưa vào set, việc xác định nó có còn là cùng element sẽ trở nên không đáng tin. Python chặn trường hợp ấy bằng lỗi `TypeError`. Hãy thử dự đoán trước: `{"a": 1}` thuộc type nào, `{"a", "b"}` thuộc type nào, và `{"a", "a"}` có độ dài bao nhiêu?

Đáp án: `{"a": 1}` là `dict` vì có cặp key–value với dấu `:`. `{"a", "b"}` là `set` vì chỉ có các element. `len({"a", "a"})` là 1: set giữ một bản của value trùng. Cùng là dấu ngoặc nhọn, nhưng dấu hai chấm và quy tắc uniqueness dẫn tới hai kết quả khác nhau.
## Ba lỗi cho thấy hai cấu trúc khác nhau

**Dùng `[]` với key không có.** Dict không tự trả `None` cho cách đọc này:

```python
stock = {"pen": 3}
print(stock["book"])
```

```text
KeyError: 'book'
```

Nếu thiếu key là tình huống bình thường, dùng `stock.get("book", 0)` để lấy default. Nếu key bắt buộc phải có, giữ `[]` để data sai lộ ra thay vì âm thầm dùng `0`. `get` và `[]` không phải hai cách viết hoàn toàn tương đương.

**Dùng list làm key hoặc set element.** List mutable không hashable:

```python
counts = {}
counts[["red", "blue"]] = 1
```

```text
TypeError: unhashable type: 'list'
```

Nếu cặp màu là một value ổn định, dùng tuple `("red", "blue")` làm key. Nếu thứ tự không quan trọng, bạn cần quyết định cách biểu diễn khác trước khi dùng làm key; đừng biến list thành string một cách tùy tiện rồi dựa vào định dạng hiển thị.

**Đọc set như list.** Set không có index hay thứ tự vị trí để truy cập:

```python
names = {"Maya", "Leo"}
print(names[0])
```

```text
TypeError: 'set' object is not subscriptable
```

Nếu cần giữ vị trí và phần tử trùng, dùng list. Nếu cần một thứ tự hiển thị xác định từ set, `sorted(names)` tạo list đã sắp xếp; không dựa vào thứ tự mà set được in ra.

## Trường hợp biên cần phân biệt

Một dict có key với value `None` khác dict thiếu key, dù `get(key)` đều có thể trả `None`. Kiểm tra `key in mapping` khi cần biết key thật sự tồn tại. `{}` là dict rỗng; empty set phải viết `set()`. Dict key là duy nhất: gán cùng key lần hai **thay** value cũ, không tăng `len`. Set cũng giữ mỗi element một lần; nếu bạn cần đếm số lần xuất hiện, dùng dict đếm thay vì set. Với input rỗng, `len(set([]))` bằng `0` và `len({})` cũng bằng `0`, nhưng hai type vẫn phục vụ hai câu hỏi khác nhau.

## Giữ giá và giữ danh sách mã là hai nhu cầu khác nhau

```python
prices = {"pen": 5, "book": 20}
prices["pen"] = 6
codes = {"pen", "pen", "book"}
print(prices["pen"])
print(len(codes))
print(prices.get("bag", 0))
```

Output là `6`, `2`, `0`. Dict gắn một key với value hiện tại; gán lại key pen thay value cũ. Set giữ thành viên duy nhất, không giữ số lần pen xuất hiện.

### Chọn mặc định có thể làm mất thông tin

prices.get("bag", 0) không báo lỗi, nhưng không phân biệt bag chưa có giá với bag có giá đúng bằng 0. Nếu hai tình huống cần xử lý khác nhau, kiểm tra `"bag" in prices` hoặc chọn một chính sách biểu diễn thiếu phù hợp.

Set không thay một danh sách giao dịch: hai lần mua pen là hai sự kiện cần giữ, dù mã giống nhau. Dict cũng không tự cộng dồn khi một mã xuất hiện lần nữa; bạn phải viết quy tắc cộng nếu mục tiêu là thống kê số lượng.

Thứ tự duyệt set không phải thứ tự đầu vào để bạn dựa vào khi in báo cáo. Nếu đầu ra yêu cầu thứ tự, hãy chọn cấu trúc hoặc bước sắp xếp diễn đạt điều đó rõ ràng.

## Tóm tắt

- Dict tra value bằng key; set chỉ giữ membership của các element riêng biệt.
- `mapping[key]` báo `KeyError` khi thiếu; `get` có thể trả default.
- Dict key và set element cần hashable, nên list mutable không dùng trực tiếp.
- `{}` là dict rỗng, còn `set()` là set rỗng.
- Không dùng index hoặc thứ tự in ra để hiểu set; chọn list nếu vị trí quan trọng.

Bài tiếp theo dùng comparison để tạo giá trị `True` hoặc `False` từ data đã lưu.
