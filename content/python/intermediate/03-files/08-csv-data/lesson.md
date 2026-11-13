---
schema_version: 1
title: "Đọc và kiểm tra CSV"
description: "Đọc cột theo tên và bỏ dòng thiếu dữ liệu."
id: python-intermediate-csv-data
order: 8
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-text-files"]
runtime_target: CPython 3.12
---

# Đọc và kiểm tra CSV

## Một dấu phẩy có thể nằm trong nội dung

Báo cáo bán hàng thường có nhiều cột như tên hàng và giá. CSV biểu diễn dữ liệu dạng bảng trong văn bản, nhưng tên hàng có thể tự chứa dấu phẩy, chẳng hạn `pen, blue`. Nếu tự dùng `split(",")`, bạn sẽ tách tên thành hai cột và làm lệch phần còn lại.

CSV có quy tắc đặt trường trong dấu nháy và biểu diễn ký tự đặc biệt. Mô-đun `csv` hiểu các quy tắc đó. Ta giao việc đọc định dạng cho thư viện, rồi tập trung kiểm tra dữ liệu có phù hợp công việc hay không.

`csv.DictReader` dùng dòng tiêu đề làm khóa cho từng bản ghi. Với tiêu đề `item,price`, mỗi dòng được đọc thành một dictionary. Bạn có thể lấy `row["item"]` mà không phải nhớ cột 0 có ý nghĩa gì.

```text
Văn bản CSV
item,price
"pen, blue",10
       ↓ DictReader
{"item": "pen, blue", "price": "10"}
```

Giá vẫn là chuỗi `"10"`. Đọc được cú pháp CSV không tự chuyển mọi trường thành số hay chứng minh bản ghi hợp lệ. Ta sẽ dùng những phép chuyển và kiểm tra đã học để hoàn thiện bước đó.

`StringIO` trong ví dụ cung cấp đối tượng đọc được từ chuỗi, giống một tệp văn bản trong bộ nhớ. Nó giúp giữ ví dụ tự chạy; khi dùng tệp thật, đưa đối tượng đã mở vào `DictReader` theo cùng cách.

## Theo dõi một lần chạy

```python
import csv
from io import StringIO
data = StringIO('item,price\n"pen, blue",10\n,20\n')
for row in csv.DictReader(data):
    if row.get("item"):
        print(row["item"])
```

```text
pen, blue
```

DictReader dùng tiêu đề item,price để gắn tên cho hai trường. Dòng đầu có tên đầy đủ nên được in. Dòng tiếp có tên rỗng nên không được in. Kiểm tra trường sau khi đọc CSV giúp giữ riêng chuyện phân tích định dạng và chuyện chấp nhận dữ liệu.

## Đọc đúng dấu phẩy trong tên hàng

Giữ nguyên một dòng và so hai cách đọc giúp nhìn thấy công việc thư viện làm thay ta. Phép `split` không biết quy tắc dấu nháy CSV, còn `csv.reader` hiểu dấu phẩy nào nằm bên trong một trường.

```python
import csv
line = '"pen, blue",10'
print(line.split(","))
print(next(csv.reader([line])))
```

```text
['"pen', ' blue"', '10']
['pen, blue', '10']
```

Cách tách chuỗi tạo ba mảnh và còn giữ những dấu nháy rời. Bộ đọc CSV trả đúng hai trường. Chúng vẫn là văn bản; đọc định dạng đúng mới chỉ đưa ta tới đầu vào đáng tin cậy cho bước chuyển giá và kiểm tra nghiệp vụ.

## Dòng nào được giữ trong ví dụ?

Bản ghi đầu có tên nên được in nguyên `pen, blue`. Bản ghi thứ hai có trường tên rỗng nên không được in. `row.get("item")` cho phép kiểm tra một trường có giá trị truthy, nhưng đó mới là một quy tắc rất nhỏ. Một tên chỉ gồm khoảng trắng vẫn là chuỗi không rỗng, nên nếu muốn loại nó ta cần xử lý rõ ràng.

Trước khi xử lý nhiều dòng, một chương trình thật nên xác nhận các cột bắt buộc có trong tiêu đề. Thiếu cả cột `price` là vấn đề của cấu trúc tệp; một dòng có giá không hợp lệ là vấn đề của bản ghi. Phân biệt hai mức này giúp tránh âm thầm coi tệp sai định dạng là báo cáo không có doanh thu.

## Mở và ghi CSV đúng cách

Khi dùng tệp thật với mô-đun `csv`, mở văn bản với `newline=""` và encoding phù hợp, chẳng hạn UTF-8 theo thỏa thuận dữ liệu. Để thư viện xử lý xuống dòng theo quy tắc CSV giúp tránh các khác biệt khó hiểu giữa hệ điều hành.

Khi xuất, dùng `csv.writer` hoặc `csv.DictWriter` thay vì tự ghép các trường bằng dấu phẩy. Thư viện sẽ thêm dấu nháy khi một trường cần chúng. Điều này đặc biệt quan trọng khi nội dung có dấu phẩy, dấu nháy hoặc xuống dòng bên trong trường.

CSV phù hợp với các hàng có chung tập cột. Nếu cần lưu cấu hình có danh sách lồng trong đối tượng hoặc kết quả có nhiều tầng, một dạng biểu diễn khác sẽ thuận tiện hơn. Bài tiếp theo giới thiệu JSON và giữ nguyên nguyên tắc đọc định dạng trước, kiểm tra ý nghĩa sau.
