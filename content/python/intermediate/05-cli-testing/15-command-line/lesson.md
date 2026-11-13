---
schema_version: 1
title: "Đối số dòng lệnh với argparse"
description: "Khai báo đường dẫn bắt buộc và tùy chọn có mặc định."
id: python-intermediate-command-line
order: 15
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-unit-tests"]
runtime_target: CPython 3.12
---

# Đối số dòng lệnh với argparse

## Chọn dữ liệu mà không sửa chương trình

Một công cụ báo cáo không nên bắt người dùng mở mã để thay tên tệp mỗi ngày. Tên tệp là dữ liệu của lần chạy, giống điểm nhập ở Basic. Nhưng thay vì chờ chương trình hỏi từng câu, người dùng có thể đưa lựa chọn ngay trong lệnh khởi động.

`argparse` đọc đối số dòng lệnh, cung cấp trợ giúp và kiểm tra cách gọi. Ta mô tả giao diện một lần, rồi thư viện chuyển văn bản người dùng gõ thành các thuộc tính dễ dùng.

```text
python report.py sales.csv --output result.json
                    │                 │
                    ▼                 ▼
              args.input_path    args.output
```

`input_path` trong ví dụ là đối số theo vị trí, bắt buộc xuất hiện. `--output` là tùy chọn có tên; nếu bỏ qua, chương trình dùng `report.json`. Tên có hai gạch không chỉ làm đẹp lệnh mà giúp phân biệt lựa chọn với giá trị vị trí.

Trong minh họa, `parse_args(["sales.csv"])` nhận danh sách giả lập để ví dụ có thể chạy ở mọi nơi mà không đọc lệnh thật của hệ thống bài học. Trong công cụ sử dụng thật, gọi `parse_args()` không truyền danh sách để đọc các đối số người dùng đã cung cấp.

## Theo dõi một lần chạy

```python
import argparse
parser = argparse.ArgumentParser()
parser.add_argument("input_path")
parser.add_argument("--output", default="report.json")
args = parser.parse_args(["sales.csv"])
print(args.input_path)
print(args.output)
```

```text
sales.csv
report.json
```

Ví dụ cấp một token sales.csv cho parser. Vì chưa có --output, giá trị mặc định được dùng. Nếu thêm --output may.json, đường dẫn đầu vào giữ nguyên còn đường dẫn đầu ra đổi.

## Giá trị mặc định chỉ dùng khi lựa chọn bị bỏ qua

Để thấy `--output` thực sự thay đổi gì, ta đưa nó vào danh sách đối số giả lập. Cách này cũng hữu ích cho kiểm thử parser, vì không phải khởi động một terminal mới để thử từng cách gọi.

```python
import argparse
parser = argparse.ArgumentParser()
parser.add_argument("input_path")
parser.add_argument("--output", default="report.json")
args = parser.parse_args(["sales.csv", "--output", "may.json"])
print(args.input_path)
print(args.output)
```

```text
sales.csv
may.json
```

Đường dẫn đầu vào vẫn là `sales.csv`; đầu ra trở thành `may.json`. Parser chỉ xác định các giá trị này, chưa đọc hay ghi tệp nào. Việc giữ bước tiếp nhận riêng cho phép kiểm tra giao diện mà không gây tác dụng phụ lên dữ liệu trên máy.

## Giao diện chỉ là bước tiếp nhận yêu cầu

Đọc được `sales.csv` không chứng minh tệp tồn tại hoặc nội dung hợp lệ. `argparse` giúp xác định người dùng đã cung cấp lựa chọn nào. Việc mở tệp, kiểm tra CSV và tính báo cáo vẫn thuộc các phần đã học.

Có thể dùng `type=int` cho lựa chọn số, nhưng điều kiện nghiệp vụ như “số dòng phải lớn hơn 0” vẫn cần được kiểm tra. Với đường dẫn chứa khoảng trắng, người dùng đặt dấu nháy trong terminal để cả đường dẫn được truyền thành một đối số; đó là vai trò của môi trường dòng lệnh trước khi Python nhận dữ liệu.

## Làm cho lỗi có ích với người gọi

Lựa chọn `--help` được thư viện cung cấp để xem cách sử dụng. Thiếu đối số bắt buộc hoặc dùng tùy chọn không biết thường khiến parser in thông báo lỗi và kết thúc với mã thoát khác 0. Công cụ khác có thể dựa vào mã thoát để biết lần chạy thất bại.

Khi công cụ của mình gặp lỗi mở tệp, thông báo nên nêu thao tác và đường dẫn liên quan thay vì chỉ in “Error”. Kết quả báo cáo và thông báo chẩn đoán cũng nên được tổ chức sao cho người hoặc chương trình gọi không nhầm lỗi thành dữ liệu hợp lệ.

Đưa mã khởi động vào `main()` và bảo vệ lời gọi bằng `if __name__ == "__main__"` giúp test có thể import phần tính mà không tự đọc đối số dòng lệnh. Bài tổng hợp sẽ kết nối parser, tệp CSV, xử lý dòng sai và JSON thành một công cụ có ranh giới trách nhiệm rõ ràng.
