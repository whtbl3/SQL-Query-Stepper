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

Ở bài CSV, `DictReader` đưa mỗi hàng về một dict. Ta cần kiểm tra cột và chuyển điểm từ text sang số trước khi cộng. Nếu một câu lạc bộ gửi điểm của cả đội trong **một** bản cấu hình, chương trình cần đọc một object chứa cả danh sách, thay vì nhận một hàng CSV cho từng người. JSON biểu diễn được cấu trúc lồng nhau này.

Ta nhận dòng `{"team":"Blue","scores":[10,5],"active":true}` và cần trả lại JSON có hai trường `count` và `total`. Quy tắc của báo cáo là `scores` bắt buộc phải có, phải là list, và mỗi phần tử phải là số nguyên. Danh sách rỗng vẫn hợp lệ. Nếu dữ liệu vi phạm quy tắc, cần báo đúng nơi sai để người gửi sửa; âm thầm trả tổng 0 sẽ biến dữ liệu hỏng thành báo cáo có vẻ hợp lệ.

## json.loads đưa text thành object Python

Bắt đầu ở biên đầu vào. Chuỗi nhận được chứa dấu ngoặc và chữ số, nhưng hiện vẫn là một `str`. Truy cập `text["scores"]` lúc này là thử dùng tên key để đánh chỉ số một string. Ta cần parser JSON, tức thành phần đọc cú pháp JSON và tạo object Python tương ứng.

```python
import json

text = '{"team":"Blue","scores":[10,5],"active":true}'
data = json.loads(text)
print(type(text).__name__, type(data).__name__)
print(data["scores"])
print(data["active"])
```

```text
str dict
[10, 5]
True
```

Object ngoài cùng thành `dict`, array bên trong thành `list`, hai số trong list thành `int`. JSON `true` trở thành Python `True` và `null` trở thành `None`. Chữ `s` trong `loads` chỉ biến thể nhận chuỗi. Với một file đang mở, `json.load(file)` làm cùng công việc từ file object. Dùng parser dành cho JSON thay vì đưa text vào `eval()`.

Đến đây đã có thể truy cập một key trong ví dụ tốt. Nhưng parser chỉ biết cú pháp. Nó cũng sẽ vui lòng tạo list từ `[]`, hoặc dict từ `{"scores":[10,true]}`. Cả hai chuỗi đều là JSON hợp lệ. Quy tắc “các điểm phải là số nguyên” thuộc về báo cáo, nên cần một bước kiểm tra trước khi tính.

## Validation tách dữ liệu sai khỏi danh sách điểm rỗng

Kiểm tra từ ngoài vào trong. Trước hết, có thật là dict không? Nếu có, key `scores` có mặt không? Sau đó mới đọc value và kiểm tra đó là list. Cuối cùng, xét từng phần tử trong list để có thể báo đúng vị trí sai. Dùng index bắt đầu từ 0, nên `scores[1]` là phần tử thứ hai.

| JSON đầu vào | Sau `json.loads` | Điểm kiểm tra hoặc báo cáo có thể tính |
| --- | --- | --- |
| `[]` | List ngoài cùng | Từ chối vì không có object cấu hình |
| `{}` | Dict rỗng | Báo thiếu `scores` |
| `{"scores":null}` | Dict, value là `None` | Báo `scores` phải là list |
| `{"scores":[10,true]}` | List gồm `10` và `True` trong dict | Báo sai type tại `scores[1]` |
| `{"scores":[]}` | List rỗng trong dict | Hợp lệ, count 0 và total 0 |
| `{"scores":[10,5]}` | List hai số nguyên trong dict | Hợp lệ, count 2 và total 15 |

Hàng có `true` dễ lọt qua kiểm tra sai. Nếu thấy `isinstance(score, int)`, bạn có thể mong `True` bị loại. Nhưng Python xem `bool` là một kiểu con của `int`. Kết quả bên dưới cho thấy code cộng vẫn chạy, chỉ có ý nghĩa của số 11 là sai với hợp đồng báo cáo.

```python
scores = [10, True]
print(isinstance(scores[1], int))
print(sum(scores))
print(type(scores[1]) is int)
```

```text
True
11
False
```

Ở đây phải kiểm tra chính xác `type(score) is int`. Số thực như `5.0` cũng bị từ chối theo quy tắc đầu bài. JSON parser không thể tự chọn quy tắc này vì một ứng dụng khác có thể chấp nhận số thực hoặc cho phép chuyển kiểu.

Với input tốt, bước validation để lại list `[10, 5]`. `len` đếm hai phần tử, `sum` cộng được 15. Tới đây kết quả là dict Python `{"count": 2, "total": 15}`. In dict trực tiếp có thể hiện dấu nháy đơn; hệ thống nhận báo cáo cần **JSON text**, nên còn một bước đưa dữ liệu qua biên đầu ra.

## json.dumps chuyển kết quả về text để gửi

Trong ví dụ cuối, `read_scores` làm nhiệm vụ đọc và kiểm tra theo đúng thứ tự của bảng. Giữ lời gọi `json.loads` và các điều kiện trong phần này giúp nơi tính báo cáo nhận được đúng một list số nguyên. Từ list đã kiểm tra, ghép hai phép tính vào dict rồi chuyển nó thành JSON bằng `dumps`.

```python
import json

def read_scores(text):
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("configuration must be an object")
    if "scores" not in data:
        raise ValueError("scores is required")
    scores = data["scores"]
    if not isinstance(scores, list):
        raise ValueError("scores must be a list")

    for index, score in enumerate(scores):
        if type(score) is not int:
            raise ValueError(f"scores[{index}] must be an integer")
    return scores

text = '{"team":"Blue","scores":[10,5],"active":true}'
scores = read_scores(text)
report = {"count": len(scores), "total": sum(scores)}
print(json.dumps(report, sort_keys=True))
```

```text
{"count": 2, "total": 15}
```

`dumps` tạo chuỗi, `dump(report, file)` ghi JSON vào file object. `sort_keys=True` giúp thứ tự key ổn định khi đọc hoặc so output, còn ý nghĩa dữ liệu giữ nguyên. Chỉ đưa vào báo cáo các kiểu biểu diễn được trong JSON. Một set, chẳng hạn, phải chuyển thành list với thứ tự đã chọn trước khi xuất.

Nếu thay dòng cấu hình bằng `{"scores":[10,True]}`, chữ `True` viết kiểu Python làm parser báo `JSONDecodeError`. Thay bằng chữ JSON `true` giúp parse thành công, nhưng `read_scores` báo `ValueError: scores[1] must be an integer`. Sửa phần tử đó thành `5` để báo cáo trở lại tổng 15. Hai lỗi thuộc hai bước khác nhau, nên sửa cú pháp không thay thế được kiểm tra dữ liệu.

Ở Practice, đề đã cho cấu trúc đầu vào hợp lệ. Tập trung tạo `count` và `total` rồi xuất theo thứ tự key yêu cầu. Hãy thử dự đoán report khi `scores` rỗng. Trong bài class tiếp theo, dữ liệu đã đọc và kiểm tra sẽ có một cách biểu diễn khác: thay vì mọi nơi cùng nhớ bộ key của dict, ta có thể đặt trạng thái của từng bản ghi lên một instance.
