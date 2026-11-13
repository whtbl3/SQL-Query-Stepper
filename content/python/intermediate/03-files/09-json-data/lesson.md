---
schema_version: 1
title: "Đọc cấu hình và ghi JSON"
description: "Đổi qua lại giữa văn bản JSON và đối tượng Python."
id: python-intermediate-json-data
order: 9
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-csv-data"]
runtime_target: CPython 3.12
---

# Đọc cấu hình và ghi JSON

## Khi dữ liệu không còn là một bảng phẳng

Một cấu hình có thể chứa tên báo cáo, một lựa chọn bật tắt và danh sách các điểm. Ép tất cả vào những hàng có cùng cột khiến cấu trúc trở nên khó đọc. Ta muốn một dạng văn bản giữ được quan hệ “trường này chứa một danh sách” hoặc “trường kia chứa một nhóm thông tin”.

**JSON** là một định dạng trao đổi dữ liệu. Nó có đối tượng với các cặp tên và giá trị, mảng có thứ tự, chuỗi, số, giá trị đúng sai và null. Khi đọc bằng thư viện `json`, những cấu trúc ấy được chuyển thành các đối tượng Python tương ứng như `dict`, `list`, `str`, `bool` và `None`.

```text
Văn bản JSON
'{"scores": [10, 5]}'
           ↓ json.loads
Dictionary Python chứa list
           ↓ tính toán
Dictionary báo cáo
           ↓ json.dumps
Văn bản JSON để lưu hoặc gửi
```

`loads` đọc từ một chuỗi; chữ `s` gợi nhớ đầu vào là string. `dumps` tạo một chuỗi. Hai hàm này không tự mở tệp. Với đối tượng tệp, `load` và `dump` làm việc trực tiếp qua đối tượng được cung cấp.

Dù hình thức có giống dictionary viết trong mã, JSON là định dạng riêng. Chuỗi JSON dùng dấu nháy kép, và các giá trị `true`, `false`, `null` không viết như `True`, `False`, `None` của Python.

## Theo dõi một lần chạy

```python
import json
config = json.loads('{"scores": [10, 5]}')
report = {"count": len(config["scores"]), "total": sum(config["scores"])}
print(json.dumps(report, sort_keys=True))
```

```text
{"count": 2, "total": 15}
```

Đầu tiên loads tạo dict có danh sách scores. Sau đó Python đếm hai mục và tính tổng 15. Cuối cùng dumps viết hai kết quả thành JSON để nơi nhận đọc theo khóa.

## Ghi rồi đọc lại là chuyển giữa hai dạng biểu diễn

Một dictionary Python có thể được chuyển thành JSON rồi đọc lại. Đoạn mã giữ riêng tên cho văn bản trung gian để bạn nhìn rõ thời điểm dữ liệu ra khỏi dạng đối tượng Python và lúc được phục hồi.

```python
import json
report = {"ready": True, "scores": [10, 5]}
text = json.dumps(report, sort_keys=True)
restored = json.loads(text)
print(text)
print(restored == report)
```

```text
{"ready": true, "scores": [10, 5]}
True
```

Trong văn bản JSON, giá trị đúng được viết `true`, còn dictionary ban đầu dùng `True`. Kết quả so sánh cuối đúng với các kiểu trong ví dụ. Không nên suy rộng rằng mọi đối tượng Python, chẳng hạn một thể hiện lớp tự tạo hoặc tuple, đều đi vòng như vậy mà giữ nguyên kiểu và ý nghĩa.

## Đọc được JSON chưa đủ để tính báo cáo

Sau `loads`, ví dụ truy cập khóa `scores` và dùng `len` cùng `sum`. Ta đang giả định khóa tồn tại, giá trị là danh sách và các mục là số phù hợp. Một văn bản JSON hợp lệ như `{"scores": "hello"}` vẫn vi phạm giả định đó. Kiểm tra cấu trúc và kiểu dữ liệu là bước riêng trước khi tính.

Nếu cú pháp JSON sai, thư viện báo `JSONDecodeError`. Nếu cấu trúc đúng cú pháp nhưng thiếu trường, thao tác truy cập có thể gây `KeyError`. Hai lỗi cần thông báo khác nhau vì cách sửa của người cung cấp dữ liệu cũng khác.

## Tách dữ liệu khỏi cách trình bày

`sort_keys=True` trong ví dụ làm thứ tự khóa khi xuất ổn định, thuận tiện cho đối chiếu kết quả. Nó không làm thay đổi ý nghĩa báo cáo. Có thể dùng `indent=2` để tạo văn bản dễ đọc hơn. `ensure_ascii=False` cho phép giữ chữ Unicode trực tiếp trong chuỗi JSON thay vì biểu diễn nhiều ký tự bằng escape; khi ghi tệp vẫn cần encoding phù hợp.

Không dùng `eval()` để đọc dữ liệu JSON. Một định dạng dữ liệu nên được đọc bằng bộ phân tích của nó, không được thực thi như mã Python. Các đối tượng tự tạo từ lớp cũng không tự chuyển thành JSON chỉ vì chúng có thuộc tính. Bạn cần chọn các trường muốn xuất và biến chúng thành dữ liệu mà định dạng hỗ trợ.

JSON giúp dữ liệu đi ra ngoài lần chạy hiện tại. Các bài hướng đối tượng tiếp theo quay lại cách tổ chức dữ liệu và hành vi ở bên trong chương trình, nơi một nhóm thuộc tính có thể cần những thao tác gắn với nó.
