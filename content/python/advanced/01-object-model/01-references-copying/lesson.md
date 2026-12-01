---
schema_version: 1
title: "Tham chiếu và sao chép dữ liệu lồng nhau"
description: "Phân biệt bản sao nông với việc sao chép danh sách con cần sửa."
id: python-advanced-references-copying
order: 1
status: published
estimated_minutes: 39
time_breakdown:
  reading: 21
  practice: 13
  quiz: 5
prerequisites: ["python-intermediate-project-sales-report"]
runtime_target: CPython 3.12
---

# Tham chiếu và sao chép dữ liệu lồng nhau

Bạn có một danh sách gồm nhiều nhóm tag. Trước khi sửa, bạn muốn tạo bản nháp để thử thêm tag mới; bản đang dùng phải đứng yên. Cách đầu tiên thường nghĩ tới là `draft = original`. Hai name xuất hiện, trông như hai danh sách. Nhưng sửa bản nháp xong, bạn thấy bản gốc cũng đổi. Vấn đề nằm ở **object nào** được sửa, không nằm ở việc bạn đã đặt bao nhiêu name.

## Điều bạn cần làm được

Bạn cần mô tả phần dữ liệu nào phải độc lập, phần nào được phép chia sẻ và chọn cách copy theo ranh giới ấy.

## Một phép gán tạo thêm điều gì?

Khi gán `other = original`, Python tạo thêm một **name** trỏ tới cùng object. Nó không tự tạo một list mới. Nếu một trong hai name dùng method để sửa list, name còn lại cũng nhìn thấy thay đổi đó. Ngược lại, gán lại `other` sang một object khác không làm `original` đổi theo. Đó là khác biệt giữa **rebind một name** và **mutate một object**.

Với list phẳng, `original.copy()` tạo một list bên ngoài mới. Nhưng dữ liệu lồng nhau cần ta nhìn sâu thêm một tầng: các element của list mới vẫn có thể tham chiếu đến những object cũ.

Hãy hình dung name là nhãn dán trên hộp, còn list là chiếc hộp. Phép gán thêm nhãn lên cùng hộp; `list.copy()` tạo hộp ngoài mới nhưng đặt vào đó những món đồ cũ. Nếu món đồ bên trong cũng là một hộp có thể sửa, hai hộp ngoài vẫn chia sẻ nó:

```text
original ──> outer A ──> inner X
copied   ──> outer B ──> inner X
```

**Shallow copy** nghĩa là tạo bản sao ở tầng ngoài, còn reference tới các element được giữ lại. **Deep copy** đi tiếp vào các object lồng nhau để tạo bản sao thích hợp. Hình vẽ này là mô hình tư duy, không phải sơ đồ memory chính xác tới từng byte; nó giúp bạn hỏi đúng câu hỏi: thao tác tiếp theo sẽ đi đến object nào?

## Cú pháp trước khi chọn cách copy

`alias = original` chỉ gắn thêm name. `copied = original.copy()` gọi method của list và nhận outer list mới. `copied = deepcopy(original)` cần `from copy import deepcopy` và sao chép các object lồng theo quy tắc của module `copy`. Dấu ngoặc `()` quan trọng: `original.copy` là method object, còn `original.copy()` là kết quả khi gọi method. Không có cách nào tự động đúng cho mọi dữ liệu; trước khi chọn cú pháp, hãy chỉ ra tầng nào sẽ được sửa và tầng nào phải độc lập.

## Shallow copy dừng ở lớp ngoài

```python
original = [["red"], ["blue"]]
copied = original.copy()
copied[0].append("green")
print(original)
print(copied)
print(original is copied)
```

```text
[['red', 'green'], ['blue']]
[['red', 'green'], ['blue']]
False
```

Hai list bên ngoài khác nhau, nên `original is copied` là `False`. Tuy nhiên, element đầu của cả hai vẫn là cùng một inner list. `append()` sửa inner list ấy, vì vậy cả hai cách nhìn đều thấy `"green"`.

Theo từng dòng: `original.copy()` cấp outer list thứ hai; lúc này `original[0] is copied[0]` vẫn là `True`. `copied[0]` tìm inner list chung, rồi `append()` gắn `"green"` vào chính inner list đó. Hai lệnh `print` lần lượt biểu diễn outer A và outer B, nhưng mỗi outer list đọc cùng inner X ở vị trí đầu. Dòng cuối hỏi identity của hai outer list, không hỏi nội dung của chúng.

| Sau dòng | `original is copied` | `original[0] is copied[0]` | Inner list đầu |
| --- | --- | --- | --- |
| `copied = original.copy()` | `False` | `True` | `["red"]` |
| `copied[0].append("green")` | `False` | `True` | `["red", "green"]` |

Thử đổi một thao tác: nếu viết `copied[0] = ["green"]`, ta thay element trong **outer list mới**, không sửa inner list cũ. Khi dự đoán output của code, hãy hỏi phép gán hay method đang tác động vào object ở tầng nào.

## Theo dấu identity trước khi chọn cách copy

Một cách đọc code lồng nhau là vẽ sơ đồ các reference, thay vì chỉ nhìn hai biến có tên khác nhau. Sau `copied = original.copy()`, hãy tưởng tượng hai mũi tên từ `original` và `copied` đi tới hai outer list khác nhau. Từ mỗi outer list, mũi tên ở vị trí `0` lại đi tới cùng một inner list. Phép `copied[0].append("green")` đi theo mũi tên rồi sửa object ở cuối đường. Phép `copied[0] = ["green"]` đổi mũi tên nằm trong `copied`; nó không đi vào object cũ. Cách vẽ này cũng áp dụng cho dict chứa list, list chứa dict và attribute trỏ tới collection.

Bạn có thể dùng `is` để kiểm tra giả thuyết về identity. `original is copied` hỏi hai outer list có phải cùng object hay không; `original[0] is copied[0]` hỏi hai inner list có phải cùng object hay không. Đừng dùng `==` cho câu hỏi ấy: hai list có nội dung giống nhau vẫn có thể là hai object độc lập. Khi hai dòng code cho kết quả bằng nhau hôm nay, phép mutate ngày mai mới phơi bày sự khác biệt.

## Deep copy tạo các object lồng phù hợp

`copy.deepcopy()` đi vào cấu trúc lồng nhau và tạo các bản sao cần thiết. Nó hữu ích khi bản sao phải độc lập với những thay đổi sâu bên trong.

So ba lựa chọn trên cùng một mô hình list lồng. Hình chỉ mô tả dữ liệu thuần này; không suy ra mọi loại tài nguyên đều có thể deepcopy hợp lý.

![Alias chia sẻ mọi lớp, shallow copy tách lớp ngoài, deep copy của dữ liệu thuần tách cả list con.](/images/lessons/python-deep-copy.svg)

Cách copy cần được chọn từ operation sẽ thực hiện tiếp theo. Nếu chỉ thêm phần tử ở lớp ngoài, shallow copy có thể đủ. Nếu sẽ sửa list con mà cần giữ bản gốc, phải tạo sự độc lập ở lớp trong. Connection, file và service có vòng đời riêng cần quyết định khác với list/dict dữ liệu.

```python
from copy import deepcopy

original = [["red"], ["blue"]]
copied = deepcopy(original)
copied[0].append("green")
print(original)
print(copied)
```

```text
[['red'], ['blue']]
[['red', 'green'], ['blue']]
```

Không phải lúc nào cũng cần deep copy. Nó có chi phí và có thể sao chép nhiều object hơn dự định. Hãy bắt đầu bằng việc xác định tầng nào của dữ liệu cần thay đổi độc lập; khi nắm rõ references, bạn sẽ chọn đúng cách copy.

Đổi một yếu tố nữa: thay vì sửa inner list, ta thay element trong outer list mới. Shallow copy đã đủ cho thao tác ấy:

```python
original = [["red"], ["blue"]]
copied = original.copy()
copied[0] = ["green"]
print(original)
print(copied)
```

```text
[['red'], ['blue']]
[['green'], ['blue']]
```

`copied[0] = ...` thay reference ở vị trí `0` của outer B. Nó không gọi method trên inner X, nên outer A vẫn dẫn tới `["red"]`. So với ví dụ đầu, chỉ một dòng thay đổi: `copied[0].append(...)` trở thành `copied[0] = ...`. Chính vị trí của phép sửa quyết định kết quả, không phải tên `copied`.

## Copy nào đáp ứng đúng yêu cầu?

Giả sử mỗi record là một dict chứa tên và danh sách tag. Nếu bạn chỉ thêm hoặc bỏ record ở outer list, shallow copy có thể đủ: hai outer list riêng biệt. Nếu bạn sửa danh sách tag trong một record và cần bản gốc đứng yên, phải copy sâu hơn ở tầng tag. Bạn có thể dựng bản sao có chủ đích bằng list comprehension và `dict.copy()` kết hợp copy list tag, hoặc dùng `deepcopy()` khi cần sao chép toàn bộ graph mutable. Câu hỏi thiết kế là *những thay đổi nào phải được cách ly*, chứ không phải cứ thấy dữ liệu lồng nhau là gọi `deepcopy()`.

`deepcopy()` cũng không biến mọi dữ liệu thành một bản sao hoàn toàn tách biệt theo nghĩa đời thường. Nó giữ các quan hệ chia sẻ bên trong graph được copy, xử lý chu trình bằng memo, và có những object không thể hoặc không nên sao chép như file handle đang mở. Với dữ liệu domain, đôi khi cách an toàn nhất là tạo object mới từ những field cần thiết. Hãy chọn từ hành vi mong muốn, rồi thử cả thay outer list lẫn sửa một inner mutable object. Hai phép thử này kiểm tra hai tầng độc lập khác nhau.

## Ba lỗi hay gặp

**Lỗi 1 — tưởng hai name là hai bản sao.** Code này chạy, nhưng output cho thấy `original` bị sửa:

```python
original = [["red"]]
copied = original
copied[0].append("blue")
print(original)
```

```text
[['red', 'blue']]
```

`copied = original` chỉ tạo alias. Nếu mục tiêu là sửa inner list độc lập, hãy sao chép tầng ấy:

```python
original = [["red"]]
copied = [row.copy() for row in original]
copied[0].append("blue")
print(original)
```

**Lỗi 2 — dùng shallow copy rồi sửa inner list.** Kết quả vẫn giống lỗi đầu, dù hai outer list khác nhau:

```python
original = [["red"]]
copied = original.copy()
copied[0].append("blue")
print(original)
```

```text
[['red', 'blue']]
```

Nếu toàn bộ cấu trúc lồng phải độc lập, dùng `deepcopy()`; nếu chỉ vài field cần độc lập, copy riêng chúng sẽ rõ ý hơn:

```python
from copy import deepcopy

original = [["red"]]
copied = deepcopy(original)
copied[0].append("blue")
print(original)
```

**Lỗi 3 — quên gọi method `copy`.** Dòng thứ hai dưới đây lưu method object, không lưu list mới:

```python
original = [["red"]]
copied = original.copy
print(copied[0])
```

```text
TypeError: 'builtin_function_or_method' object is not subscriptable
```

Sửa bằng cách thêm `()` rồi mới đọc element:

```python
original = [["red"]]
copied = original.copy()
print(copied[0])
```

## Ranh giới của bài này

List rỗng không có inner element để sửa; `.copy()` của nó vẫn tạo list rỗng mới. Với inner value immutable như string hoặc integer, chia sẻ reference thường không gây lỗi mutate vì bạn không thể sửa object đó tại chỗ. Khi cấu trúc rất lớn, deep copy có thể tốn memory và thời gian; đôi khi chỉ copy record sẽ thay đổi là đủ. `None` cũng có thể nằm trong list; đừng mặc định mọi element đều có `.copy()`. Trường hợp của bài thực hành là các inner list có cấu trúc đã biết, nên bạn có thể copy đúng tầng cần sửa.

## Copy một cấu hình có dữ liệu lồng nhau

```python
from copy import deepcopy

original = {"tags": ["new"], "limits": {"daily": 10}}
draft = deepcopy(original)
draft["tags"].append("reviewed")
draft["limits"]["daily"] = 20
print(original)
```

Output là `{'tags': ['new'], 'limits': {'daily': 10}}`. Cả list tags và dict limits của bản nháp đã độc lập trong ví dụ. Shallow copy dict ngoài sẽ không đủ cho hai phép sửa lồng này.

### Độc lập hoàn toàn có luôn là yêu cầu đúng?

Một cấu hình có thể chứa dữ liệu cần copy nhưng cũng giữ một service hoặc connection được chủ ý dùng chung. Deepcopy toàn object không phải thiết kế mặc định phù hợp cho tài nguyên như file hay kết nối. Hãy tách dữ liệu thuần khỏi dependency có vòng đời riêng, rồi copy đúng phần cần làm bản nháp.

Deep copy còn theo dõi object đã gặp để xử lý chu trình và giữ các quan hệ chia sẻ nội bộ phù hợp. Nó không đơn giản là “gặp tham chiếu nào cũng tạo một object mới hoàn toàn”.

Trước khi sửa một bug do chia sẻ state, hãy vẽ ít nhất hai cấp tham chiếu và liệt kê operation thực tế: gán lại field, append vào list hay sửa dict con. Cách copy đúng phải ngăn đúng loại thay đổi cần cách ly, thay vì chỉ làm một phép kiểm tra identity ở lớp ngoài pass.

## Ghi nhớ

- Phép gán thêm name, không tạo bản sao của object.
- Shallow copy tạo outer list mới nhưng giữ reference tới element.
- Hãy xác định phép sửa tác động lên outer list hay inner mutable object.
- Dùng `is` để kiểm tra identity, dùng `==` để kiểm tra equality.
- Chọn copy có chủ đích trước khi dùng `deepcopy()` cho cả graph.

Bài tiếp theo đi vào property: một dấu chấm trên object có thể dẫn tới method thay vì một ô dữ liệu đơn thuần. Tư duy lần theo nơi Python tìm attribute sẽ tiếp tục quan trọng.
