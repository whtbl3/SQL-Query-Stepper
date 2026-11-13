---
schema_version: 1
title: "Môi trường ảo với venv"
description: "Tạo môi trường và kiểm tra trình Python đang dùng."
id: python-intermediate-venv
order: 5
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-modules"]
runtime_target: CPython 3.12
---

# Môi trường ảo với venv

## Cùng mã nguồn nhưng chạy trong môi trường khác

Bạn có thể cài nhiều bản Python hoặc làm nhiều dự án dùng những thư viện khác nhau. Khi một dự án yêu cầu phiên bản thư viện mới còn dự án khác cần bản cũ, cài mọi thứ vào một nơi khiến việc quản lý phụ thuộc trở nên khó dự đoán.

**Môi trường ảo** tạo một môi trường Python riêng cho dự án, với nơi cài các gói tách biệt theo cấu hình mặc định. Nó không phải máy ảo chạy một hệ điều hành khác và không phải hàng rào bảo mật. Mã vẫn có quyền truy cập những tài nguyên mà tiến trình của bạn được phép dùng.

Khóa học này dùng thư viện chuẩn nên chưa cần cài gói ngoài. Ta vẫn học `venv` để bạn biết lệnh Python đang trỏ về đâu và chuẩn bị cho những dự án có phụ thuộc sau này.

```text
Python nền trên máy
       ├── môi trường dự án A → các gói của A
       └── môi trường dự án B → các gói của B
```

Từ thư mục dự án, `python -m venv .venv` yêu cầu Python đang được gọi chạy mô-đun `venv` và tạo môi trường ở `.venv`. Nếu máy dùng lệnh `python3` hoặc `py -3.12` cho bản mong muốn, hãy dùng đúng lệnh ấy. Môi trường được tạo từ bản Python bạn chọn, không tự tải một phiên bản tùy ý.

## Theo dõi một lần chạy

```python
import sys
print("Environment check")
print("virtual" if sys.prefix != sys.base_prefix else "base")
```

```text
Environment check
base
```

Lệnh tạo môi trường đặt trình Python vào thư mục .venv. Gọi thẳng đường dẫn bên trong thư mục này là cách nhìn rõ mình chọn cái gì. Kích hoạt môi trường là cách tiện để terminal ưu tiên đường dẫn đó cho những lệnh sau.

## Kiểm tra đúng interpreter trong terminal

Sau khi tạo môi trường, bạn có thể chạy cùng một phép kiểm tra bằng đường dẫn Python nền và Python trong `.venv`. Đoạn dưới chỉ in loại môi trường, không in đường dẫn cá nhân. Kết quả mẫu tương ứng chạy bằng Python nền.

```python
import sys
is_virtual = sys.prefix != sys.base_prefix
print(is_virtual)
```

```text
False
```

`False` không phải lỗi nếu bạn chủ động dùng Python nền. Trong venv thông thường, kết quả là `True`. Dấu nhắc terminal có tên môi trường là một gợi ý, nhưng kiểm tra từ chính chương trình giúp xác nhận tiến trình thực tế. Cách này hữu ích khi trình soạn thảo và terminal vô tình chọn hai interpreter khác nhau.

## Kích hoạt là đổi cách tìm lệnh

Trên macOS hoặc Linux với bash, lệnh thường dùng là `source .venv/bin/activate`. Với Windows PowerShell, đó là `.venv\Scripts\Activate.ps1`, tùy chính sách thực thi của máy. Kích hoạt chủ yếu điều chỉnh môi trường terminal để lệnh `python` và các công cụ được tìm trong môi trường ảo trước.

Bạn không bắt buộc kích hoạt. Có thể gọi trực tiếp `.venv/bin/python` trên Unix hoặc `.venv\Scripts\python.exe` trên Windows. Đây là cách rõ ràng khi cần biết chắc bản Python nào thực hiện công việc. Khi cần pip, dạng `python -m pip` gắn việc cài gói với chính interpreter đang gọi.

## Đọc kết quả kiểm tra môi trường

Ví dụ dùng `sys.prefix` và `sys.base_prefix`. Trong môi trường ảo thông thường, hai đường dẫn khác nhau. Vì vậy dòng cuối in `virtual` nếu chạy trong venv, hoặc `base` nếu chạy bằng Python nền. Cả hai là kết quả có thể đúng tùy nơi bạn chạy, không phải một đáp án cố định cho mọi máy. `sys.executable` còn cho biết đường dẫn tệp thực thi Python đang dùng.

Thư mục `.venv` chứa dữ liệu phụ thuộc vào máy và môi trường. Ta thường tái tạo nó thay vì đưa nguyên thư mục vào kho mã hoặc gửi cho người khác. Những gì cần chia sẻ là mã nguồn, phiên bản Python mục tiêu và danh sách phụ thuộc thích hợp.

Biết môi trường đang chạy giúp phân biệt lỗi chương trình với tình huống dùng nhầm interpreter. Bài tiếp theo quay lại các lỗi khi chương trình thực thi và cách xử lý chúng có chủ ý.
