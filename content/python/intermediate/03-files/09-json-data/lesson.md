---
schema_version: 1
title: "Đọc cấu hình và ghi JSON"
description: "Đổi qua lại giữa văn bản JSON và đối tượng Python."
id: python-intermediate-json-data
order: 9
status: published
estimated_minutes: 31
time_breakdown:
  reading: 15
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-csv-data"]
runtime_target: CPython 3.12
---

# Đọc cấu hình và ghi JSON

CSV mô tả những hàng có cùng bộ cột. JSON có thể biểu diễn object với key–value, list lồng nhau, number, string, Boolean và `null`. Python module `json` chuyển giữa JSON text và những object Python tương ứng.

## Parse trước, xử lý sau

JSON number không luôn là integer trong Python: có dấu thập phân thì parser tạo `float`. Nếu một phép tính chỉ nhận integer, hãy kiểm tra type hoặc quy tắc chuyển đổi trước khi dùng. Cũng cần nhớ JSON `true` trở thành `True`, và trong Python `bool` là subclass của `int`; phép kiểm tra `isinstance(value, int)` đơn lẻ sẽ nhận cả Boolean. Validation cần bám đúng ý nghĩa của field chứ không chỉ một phép kiểm tra type rộng.

```python
import json

text = '{"team": "Blue", "scores": [4, 7], "active": true}'
data = json.loads(text)
print(data["team"])
print(sum(data["scores"]))
print(data["active"])
```

```text
Blue
11
True
```

`json.loads()` đọc một string chứa JSON. Nó tạo dict cho JSON object, list cho JSON array, và `True` cho JSON `true`. JSON `null` trở thành Python `None`. Đừng đưa JSON text trực tiếp vào `eval()`: parse JSON bằng parser dành cho JSON.

Chiều ngược lại, `json.dumps(data)` tạo JSON text từ object Python có thể serialize. Muốn xuất một file, `json.dump(data, file)` ghi vào file object. Dù dùng cách nào, hãy nhớ JSON text và Python dict là hai thứ khác nhau: một bên là chuỗi ký tự, bên kia là object mà Python có thể tra key.

## Cấu trúc hợp lệ chưa chắc đúng quy tắc

Một chuỗi JSON có thể parse thành công nhưng thiếu key `scores`, hoặc `scores` lại là string thay vì list number. Parser chỉ kiểm tra cú pháp JSON; chương trình của bạn còn phải kiểm tra **shape** và ý nghĩa data trước khi tính. Thử riêng JSON sai cú pháp, thiếu key, list rỗng và value sai type. Những lỗi này xảy ra ở những bước khác nhau, nên traceback và cách xử lý cũng khác nhau.

## JSON text và Python object sống ở hai phía

`json.loads()` nhận text và trả Python object. Chữ `s` cuối tên là “string”: bạn đã có nội dung JSON trong một string. `json.load(file)` đọc từ file object. Chiều ngược lại, `json.dumps(data)` trả string JSON, còn `json.dump(data, file)` ghi vào file. Sự khác nhau giữa `load` và `dump` là chiều chuyển đổi, còn `s` cho biết bên text là một string thay vì file. Nhìn signature trước khi gọi sẽ tránh tình trạng đưa file object vào `loads` hoặc tưởng `dumps` đã tự ghi ra đĩa.

Một JSON object thành Python dict, array thành list, `true` thành `True`, `false` thành `False` và `null` thành `None`. Key của JSON object là string. Python có nhiều object mà JSON không biểu diễn trực tiếp, như set hoặc một instance tùy ý; `json.dumps()` có thể raise `TypeError` với chúng. Parser cũng không giữ “class” của một object bạn đã tự tạo. Nếu muốn xuất instance, hãy tự quyết định những field nào tạo thành dữ liệu trao đổi rồi chuyển sang dict hoặc cấu trúc JSON hợp lệ.

## Kiểm tra shape sau khi parse

Một đoạn text có cú pháp JSON hợp lệ vẫn có thể là list trong khi function mong dict, hoặc dict thiếu key `scores`, hoặc `scores` là string. `json.loads()` không thể đoán ý định ứng dụng. Sau khi parse, kiểm tra type ngoài cùng, những key bắt buộc và type của value trước khi tính. Chẳng hạn `sum(data["scores"])` hợp lý khi `scores` là list number, nhưng sẽ thất bại hoặc cho behavior sai nếu mỗi element là string. Validation nên nói rõ đường tới value sai, như `scores[1]`, thay vì chỉ báo “JSON invalid”.

Khi viết JSON ra ngoài, thứ tự và cách xuống dòng thường phục vụ việc đọc hoặc so sánh output. `indent` làm text dễ nhìn, còn `sort_keys` cho thứ tự key ổn định khi cần; chúng không thay ý nghĩa data. Một list rỗng `[]` vẫn là value hợp lệ và `sum([])` bằng 0; key `scores` không tồn tại lại là một lỗi shape. Nếu input là `{"scores": []}`, kết quả tổng 0 có lý do rõ ràng. Nếu input là `{}`, trả 0 mà không báo thiếu key sẽ che một lỗi khác. Hãy giữ hai trường hợp tách biệt trong test và trong message báo lỗi.
## Biến thể: đi từ object về JSON text

`json.dumps` tạo string, chưa ghi file. JSON dùng `true`/`false`/`null`, khác cách Python in `True`/`False`/`None`:

```python
import json

data = {"active": True, "score": None}
text = json.dumps(data, sort_keys=True)
print(text)
print(type(text).__name__)
print(json.loads(text) == data)
```

```text
{"active": true, "score": null}
str
True
```

`sort_keys=True` chỉ làm thứ tự key trong text ổn định để đọc hoặc so output. Nó không đổi value. `loads(text)` parse lại thành dict và khôi phục các Python values tương ứng; nếu một field đã bị đổi type trước khi dump, round trip không tự sửa ý nghĩa field đó.

## Ba lỗi ở ba ranh giới khác nhau

**JSON sai cú pháp.** Parser chưa thể tạo Python object:

```python
import json

print(json.loads('{"active": True}'))
```

```text
json.decoder.JSONDecodeError: Expecting value
```

JSON phải dùng `true` viết thường. Sửa text thành `' {"active": true} '` hoặc tạo dict Python rồi dùng `json.dumps` để xuất đúng format. Catch `json.JSONDecodeError` khi input ngoài có thể sai cú pháp.

**Object Python không serialize được.** Set không có dạng JSON tương ứng trực tiếp:

```python
import json

print(json.dumps({"tags": {"red", "blue"}}))
```

```text
TypeError: Object of type set is not JSON serializable
```

Nếu thứ tự không quan trọng nhưng output cần xác định, đổi thành `sorted(tags)` trước khi dump. Đừng đổi set thành string hiển thị, vì lần parse sau chỉ nhận lại string, không phải collection.

**Parse được nhưng thiếu key bắt buộc.** JSON hợp lệ không có nghĩa dữ liệu đáp ứng schema ứng dụng:

```python
import json

data = json.loads('{"team": "Blue"}')
print(sum(data["scores"]))
```

```text
KeyError: 'scores'
```

Sửa bằng validation ngay sau parse: kiểm tra object ngoài là dict và có key `scores` với list numbers. Nếu scores rỗng `[]` là hợp lệ, `sum([])` bằng 0; đừng nhầm nó với key không tồn tại.

## Type và shape ở trường hợp biên

JSON top level có thể là list, number hoặc `null`, không chỉ object. Vì vậy code `data["scores"]` phải biết mình thật sự có dict. `json.loads("null")` trả `None`, còn `json.loads("[]")` trả list rỗng. Trong Python, `bool` là subclass của `int`, nên `isinstance(True, int)` cho `True`; nếu một score không được là Boolean, kiểm tra `type(score) is int` hoặc một quy tắc validation rõ hơn. `json.dumps` mặc định có thể hiển thị Unicode bằng escape; option `ensure_ascii=False` giúp text dễ đọc nhưng không đổi giá trị sau parse.

## Tóm tắt

- `loads`/`dumps` làm việc với string JSON; `load`/`dump` làm việc với file object.
- Parser kiểm tra cú pháp JSON, chưa kiểm tra shape hay rule ứng dụng.
- JSON `true`, `false`, `null` trở thành Python `True`, `False`, `None`.
- Set và custom object không tự serialize thành JSON.
- Phân biệt key thiếu, list rỗng và value sai type trước khi tính.

Bài tiếp theo tạo class từ data đã đọc, để mỗi instance giữ state và behavior của riêng nó.
