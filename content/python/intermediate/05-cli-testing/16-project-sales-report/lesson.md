---
schema_version: 1
title: "Dự án báo cáo bán hàng từ CSV"
description: "Tách hàm tổng hợp, phần dòng lệnh và kiểm thử."
id: python-intermediate-project-sales-report
order: 16
status: published
estimated_minutes: 55
time_breakdown:
  reading: 15
  practice: 34
  quiz: 6
prerequisites: ["python-intermediate-command-line"]
runtime_target: CPython 3.12
---

# Dự án báo cáo bán hàng từ CSV

## Từ một phép tính đến công cụ nhận dữ liệu bên ngoài

Báo cáo Basic nhận danh sách đã chuẩn bị sẵn. Một công cụ dùng hằng ngày cần nhận đường dẫn, đọc dữ liệu thật và cho biết dòng nào không tính được. Nếu gom mọi việc vào một hàm, ta sẽ khó phân biệt lỗi tệp với lỗi bản ghi hoặc kiểm tra phép tính mà không mở tệp.

Ta chia trách nhiệm theo luồng dữ liệu. Phần dòng lệnh chọn đường dẫn. Phần mở tệp quản lý tài nguyên. Hàm `summarize` nhận một nguồn văn bản có thể đọc, phân tích các dòng và trả dictionary kết quả. Cuối cùng phần xuất chuyển kết quả sang JSON.

```text
Đối số dòng lệnh → mở nguồn CSV
                         ↓
                  kiểm tra tiêu đề
                         ↓
                  đọc từng bản ghi
                   ├─ hợp lệ → cộng giá
                   └─ sai → tăng số dòng lỗi
                         ↓
                  {total, invalid}
                         ↓
                     ghi JSON
```

Trong phạm vi dự án, CSV phải có cột `price`. Giá hợp lệ là số nguyên không âm. Dòng có giá không hợp lệ bị bỏ khỏi tổng nhưng vẫn được đếm. Thiếu cột bắt buộc làm công cụ thất bại với thông báo rõ ràng, vì lúc đó chưa thể hiểu cấu trúc đầu vào theo giao diện đã hứa.

`StringIO` trong đoạn giảng thay cho tệp để bạn nhìn trọn dữ liệu mẫu và kết quả ở một chỗ. Hàm tổng hợp vẫn nhận cùng loại giao diện đọc, nên phần tính không cần biết dữ liệu đến từ bộ nhớ hay ổ đĩa.

## Theo dõi một lần chạy

```python
import csv
import json
from io import StringIO

def summarize(source):
    total = invalid = 0
    reader = csv.DictReader(source)
    if reader.fieldnames is None or "price" not in reader.fieldnames:
        raise ValueError("CSV requires a price column")
    for row in reader:
        try:
            price = int(row["price"])
            if price < 0:
                raise ValueError("negative price")
        except (TypeError, ValueError):
            invalid += 1
        else:
            total += price
    return {"total": total, "invalid": invalid}

print(json.dumps(summarize(StringIO("price\n30\nwrong\n20\n")), sort_keys=True))
```

```text
{"invalid": 1, "total": 50}
```

Theo dõi total qua ba lượt. Dòng đầu tăng total lên 30. Dòng lỗi chỉ tăng invalid. Dòng cuối đưa total lên 50. Hàm trả cả hai số để phần dòng lệnh quyết định nơi lưu.

## Kiểm tra tiêu đề trước khi tin vào các dòng

Một tệp có cột `amount` không đáp ứng giao diện yêu cầu `price`, ngay cả khi các số bên dưới trông hợp lý. Đoạn nhỏ này cô lập việc kiểm tra cấu trúc trước khi chuyển sang xử lý từng bản ghi.

```python
import csv
from io import StringIO

def require_price(source):
    reader = csv.DictReader(source)
    if reader.fieldnames is None or "price" not in reader.fieldnames:
        raise ValueError("CSV requires a price column")
    return reader

try:
    require_price(StringIO("amount\n30\n"))
except ValueError as error:
    print(error)
```

```text
CSV requires a price column
```

Thông báo nói rõ cột bị thiếu thay vì đưa tổng 0 gây hiểu nhầm. Trong công cụ đầy đủ, lỗi ấy đi đến lớp dòng lệnh và tạo mã thoát thất bại. Còn lỗi chuyển một giá trong tệp đã đúng cột vẫn được xử lý ở cấp bản ghi theo chính sách đã chọn.

## Theo một dòng qua toàn bộ quy trình

Dòng `30` được chuyển thành số và cộng vào tổng. Dòng `wrong` không chuyển được nên làm `invalid` tăng lên một. Dòng `20` vẫn được xử lý tiếp. Kết quả là tổng 50 và một dòng không hợp lệ. Số dòng lỗi giúp người xem biết báo cáo chưa phản ánh toàn bộ nguồn như thể mọi dòng đều tốt.

Khối `try` chỉ bảo vệ bước chuyển và kiểm tra giá. `else` cộng vào tổng khi những bước ấy thành công. Phần này không bắt mọi ngoại lệ, để lỗi lập trình hoặc lỗi cấu trúc chưa được dự kiến không bị biến thành một dòng lỗi bình thường.

## Kiểm tra từng ranh giới riêng

Tệp chỉ có tiêu đề cho tổng 0 và số dòng lỗi 0. Giá 0 hợp lệ, còn giá âm không hợp lệ theo hợp đồng dự án. Tệp thiếu cột `price` phải báo lỗi thay vì đưa một báo cáo trống. Đây là những hành vi cần đối chiếu với yêu cầu, không chỉ so tệp JSON có tồn tại hay chưa.

Các tệp minh họa trong thư mục dự án đi kèm nối phần tính với `argparse`, đọc UTF-8 và ghi JSON. Bộ kiểm thử dùng nguồn nhỏ trong bộ nhớ để xác định hành vi tổng hợp, còn kiểm tra dòng lệnh chạy công cụ với tệp mẫu. Hai lớp kiểm tra giải quyết hai câu hỏi khác nhau.

Khi ghi kết quả ra một đường dẫn có sẵn, nội dung cũ có thể bị thay thế. Người gọi cần lựa chọn đầu ra có chủ ý. Công cụ bài học chưa phải hệ thống xử lý giao dịch với mọi bảo đảm vận hành; mục tiêu là một quy trình nhỏ có thể đọc, giải thích và kiểm tra trọn vẹn.

Advanced sẽ tiếp tục từ những ranh giới này, xử lý dữ liệu theo luồng và phối hợp các tác vụ có thời gian chờ mà vẫn giữ được kiểm soát về tài nguyên và lỗi.
