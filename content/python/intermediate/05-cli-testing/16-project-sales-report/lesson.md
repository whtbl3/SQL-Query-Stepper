---
schema_version: 1
title: "Dự án báo cáo bán hàng từ CSV"
description: "Tách hàm tổng hợp, phần dòng lệnh và kiểm thử."
id: python-intermediate-project-sales-report
order: 21
status: published
estimated_minutes: 56
time_breakdown:
  reading: 16
  practice: 34
  quiz: 6
prerequisites: ["python-intermediate-command-line"]
runtime_target: CPython 3.12
---

# Dự án báo cáo bán hàng từ CSV

Bài tổng hợp này đi từ CSV input tới JSON output. Mỗi bước dùng một khái niệm đã học: parser hiểu CSV, validation bảo vệ quy tắc data, function tính kết quả, exception báo lỗi, test giữ behavior, và CLI nhận đường dẫn hoặc option.

## Điều bạn cần làm được

Bạn cần thiết kế một luồng báo cáo có contract ở từng bước và chứng minh kết quả đầy đủ, đúng kiểu và có thứ tự xác định.

## Đặt ranh giới giữa các bước

Một bản thiết kế dễ kiểm tra có thể gồm `read_rows(source)`, `parse_sale(row)` và `summarize(sales)`. `read_rows` chỉ lo định dạng CSV và header. `parse_sale` chuyển các string trong một hàng thành value có type phù hợp, rồi từ chối giá trị sai. `summarize` nhận data đã hợp lệ và tính tổng, nên không cần biết nó đến từ file hay một test.

Với nguồn có hai dòng `Book,12` và `Pen,3`, hãy theo một dòng qua từng bước trước khi ghép báo cáo. Cột `amount` nhận từ CSV là text, nên ở bước parser chưa được phép cộng.

| Bước | Trạng thái của dữ liệu mẫu |
| --- | --- |
| Đọc header và record | `{"item": "Book", "amount": "12"}` và `{"item": "Pen", "amount": "3"}` |
| Chuyển giá trị số | Hai amount kiểu int là `12` và `3` |
| Tạo báo cáo | Dict Python có `total` bằng `15` |
| Xuất | JSON text `{"total": 15}` |

Nhìn lại hàng đầu của bảng. Một giá trị `"12"` sẵn sàng để đọc, nhưng chỉ ở hàng thứ hai ta có số 12 để cộng. Khối code sau ghép đường đi thành công để kiểm thử output trên đúng hai dòng đó.

```python
import csv
import json
from io import StringIO

source = StringIO("item,amount\nBook,12\nPen,3\n")
rows = csv.DictReader(source)
total = sum(int(row["amount"]) for row in rows)
print(json.dumps({"total": total}))
```

```text
{"total": 15}
```

Ví dụ ngắn chỉ cho thấy đường đi cơ bản. Một project hoàn chỉnh còn phải quyết định rõ: header thiếu thì sao, hàng rỗng có được bỏ qua không, amount âm có hợp lệ không, và output có cần thứ tự ổn định không. Nếu `int()` thất bại ở một hàng, hãy báo hàng nào sai thay vì để một message mơ hồ ở cuối báo cáo.

## Thử những trường hợp không thuận tiện

Một nguồn chỉ có header, một hàng sai nằm giữa hai hàng đúng, amount bằng 0, và file không tồn tại đều kiểm tra những ranh giới khác nhau. Không gom chúng thành một test lớn; khi test thất bại, bạn cần biết quy tắc nào bị phá vỡ. Sau khi các function nhỏ đã đúng, nối chúng vào CLI và kiểm tra output JSON cuối cùng.

Trong bài thực hành trên trang, input/output được giữ xác định để bộ chấm có thể so sánh. Cách chia function và kiểm tra ở đây vẫn là cách bạn dùng khi chuyển chương trình sang file thật trên máy cá nhân.

## Dữ liệu đi qua những ranh giới nào?

Ở project này, mỗi bước nên biến input ít chắc chắn hơn thành value đáng tin hơn. `read_rows(source)` hiểu format CSV và kiểm tra header. `parse_sale(row)` chuyển các field string thành value có type, kiểm tra item không rỗng và amount hợp lệ. `summarize(sales)` nhận danh sách sale đã hợp lệ nên chỉ tập trung tính total. Cuối cùng, bước xuất chuyển kết quả thành JSON text. Nếu dồn hết vào một loop, lỗi thiếu cột, số không hợp lệ và phép tính sai dễ bị lẫn. Ranh giới function cho phép mỗi lỗi được báo ở bước có đủ context.

Đừng xem `int(row["amount"])` là validation hoàn chỉnh. Nó nhận cả số âm, nhưng amount âm có thể là refund hợp lệ hoặc là data sai tùy hợp đồng bài toán. Cần quyết định trước rồi viết test. Tương tự, CSV có header nhưng không hàng nào có thể tạo total 0; header thiếu `amount` phải là lỗi, không phải total 0. Khi một hàng giữa file sai, chương trình có thể dừng toàn bộ hoặc bỏ riêng hàng đó, nhưng phải nói rõ chính sách. Nếu bỏ qua mà không báo, JSON cuối có thể trông hợp lệ trong khi đã mất data. Một error message nên nêu số hàng và field, chẳng hạn amount của hàng 3 không chuyển được.

## Test từng bước trước khi nối CLI

Test parser bằng header đúng, thiếu header, field có dấu phẩy trong quote và file chỉ có header. Test `parse_sale` bằng amount 0, amount âm theo quy tắc đã chọn, text không chuyển được và item rỗng. Test `summarize` với collection rỗng và nhiều sale. Những test này dùng string hoặc object trong memory nên chạy nhanh, không cần tạo file thật. Sau khi các function nhỏ đúng, thêm test đường đi từ CSV input tới JSON output. Test cuối chứng minh chúng kết nối đúng, còn test nhỏ chỉ ra bước nào hỏng khi có regression.

CLI nên nhận đường dẫn input và nơi xuất hoặc in JSON theo giao diện đã chọn. Đọc file có thể raise `FileNotFoundError`; đó là lỗi tài nguyên, khác lỗi CSV trong file đã đọc được. Nếu in JSON ra stdout, message lỗi nên đi tới stderr để output JSON không bị trộn text khác. Với data mẫu, hai amount 12 và 3 tạo total 15, rồi `json.dumps` tạo string `{"total": 15}`. Nếu chỉ còn header, total phải là 0 khi chính sách cho phép dataset rỗng; nếu thiếu cột `amount`, phải báo lỗi header trước phép tính. Các kết quả này phát sinh từ hợp đồng đã chọn, nên hãy viết chúng thành test thay vì chỉ kiểm tra màn hình một lần.
## Biến thể: báo cáo rỗng nhưng header hợp lệ

Với file chỉ có header, parser tạo zero record và tổng bắt đầu ở `0`:

```python
import csv
import json
from io import StringIO

rows = csv.DictReader(StringIO("item,amount\n"))
result = {"total": sum(int(row["amount"]) for row in rows)}
print(json.dumps(result))
```

```text
{"total": 0}
```

Đây là một policy hợp lý nếu báo cáo rỗng được phép. Nó khác file thiếu header: code không thể biết cột `amount` ở đâu. `sum` cho zero trên iterable rỗng nên kết quả được xác định trước, không phải một trường hợp ngẫu nhiên.

## Biến thể: dấu phẩy trong tên món

Parser CSV giữ nguyên field được quote và không làm thay tổng:

```python
import csv
from io import StringIO

rows = csv.DictReader(StringIO('item,amount\n"Notebook, blue",12\nPen,3\n'))
for row in rows:
    print(row["item"], int(row["amount"]))
```

```text
Notebook, blue 12
Pen 3
```

Nếu dùng `split(",")`, tên món đầu bị tách thành hai cột giả. Đây là lý do parser đứng trước bước validation và tính toán trong pipeline.

## Ba lỗi trước khi báo cáo có thể tin được

**Thiếu cột amount.** Một record vẫn có thể được parse, nhưng không có key mà phép tính cần:

```python
import csv
from io import StringIO

row = next(csv.DictReader(StringIO("item,price\nBook,12\n")))
print(int(row["amount"]))
```

```text
KeyError: 'amount'
```

Sửa header hoặc báo lỗi header trước khi duyệt bằng `reader.fieldnames`. Không biến thiếu cột thành tổng zero; như vậy output JSON sẽ che dữ liệu sai.

**Amount không chuyển được.** Parser trả text `"many"`, rồi conversion mới thất bại:

```python
import csv
from io import StringIO

row = next(csv.DictReader(StringIO("item,amount\nBook,many\n")))
print(int(row["amount"]))
```

```text
ValueError: invalid literal for int() with base 10: 'many'
```

Sửa data hoặc validation để nêu rõ hàng và field. Một exception có message về `int()` chưa cho người sửa file biết “amount ở hàng nào”. Giữ số hàng khi duyệt records.

**Nhận amount âm mà không quyết định policy.** `int()` nhận số âm, nên tổng có thể bị giảm:

```python
import csv
from io import StringIO

rows = csv.DictReader(StringIO("item,amount\nBook,12\nPen,-3\n"))
print(sum(int(row["amount"]) for row in rows))
```

```text
9
```

Nếu amount âm là refund, `9` có thể đúng. Nếu mọi sale phải không âm, validation cần raise `ValueError` trước khi summarize. Conversion kiểm tra dạng text, không tự quyết định rule kinh doanh.

## Trường hợp biên, lỗi và thứ tự bước

Một hàng chỉ có `item` mà thiếu `amount` có thể cho `None`, khiến `int(None)` báo `TypeError`; nó khác text `"many"` gây `ValueError`. Item rỗng có thể parse được nhưng không nên trở thành record hợp lệ nếu báo cáo cần tên món. Số `0` có thể là amount hợp lệ, còn file vắng mặt gây `FileNotFoundError` trước cả bước parse. Mỗi loại lỗi thuộc một ranh giới khác nhau. Hãy kiểm tra header, từng row, conversion, range, rồi mới tính tổng. Khi CLI in JSON ra stdout, gửi message lỗi tới stderr để không trộn báo cáo với giải thích lỗi.

## Đi từ một mẫu CSV đến thiết kế của cả báo cáo

Với đầu vào gồm pen số lượng 2 giá 5 và book số lượng 1 giá 20, tổng kỳ vọng là 30. Nếu có thêm một dòng pen số lượng 3 giá 5, tổng theo pen phải là 25 chứ không giữ riêng dòng cuối. Hãy ghi expected bằng tay trước khi cài đặt.

### Tách bốn ranh giới có trách nhiệm riêng

Bước đọc hiểu cú pháp CSV và header. Bước parse chuyển text thành value có type phù hợp. Bước validate kiểm tra tên, số lượng và giá theo domain. Bước aggregate chỉ nhận record hợp lệ và tạo dữ liệu báo cáo; một bước cuối mới sắp xếp, định dạng và ghi đầu ra.

Đặt từng function của dự án vào một bước trong sơ đồ. Không bắt buộc mỗi bước phải là một class hay một file riêng.

![Đọc, parse, chuyển kiểu, validate và aggregate là các bước riêng trước khi tạo báo cáo.](/images/lessons/python-data-pipeline.svg)

Bước aggregate nên nhận record đã hợp lệ để tập trung vào phép tính. Nếu một record hỏng, cần biết báo cáo sẽ dừng hay tạo một kết quả một phần có nhãn rõ. Tách các bước giúp test và xác định lỗi chính xác hơn việc chỉ so sánh một file output cuối cùng.

Nếu báo cáo tiền cần chính xác, hãy chọn biểu diễn phù hợp như số đơn vị tiền nhỏ nhất hoặc Decimal với quy tắc làm tròn đã xác định. Chỉ format float thành hai chữ số không tự bảo đảm phép cộng tiền chính xác.

### Kiểm tra lỗi trước khi công bố kết quả

Một file có header nhưng không có record có thể tạo báo cáo rỗng hợp lệ. Một file thiếu header bắt buộc là input sai. Một record lỗi ở giữa file không nên khiến tổng của phần trước được trình bày như tổng đầy đủ, trừ khi contract cho phép báo cáo một phần và ghi rõ điều đó.

Test riêng parse với số không hợp lệ, aggregate với mã lặp và render với thứ tự hòa. Sau đó mới có một test nối toàn luồng. Cách này giúp xác định báo cáo sai vì đọc dữ liệu, tính toán hay trình bày thay vì chỉ biết output cuối khác một file mẫu.

## Tóm tắt

- Tách parse CSV, validation từng sale, summarize và xuất JSON thành các bước rõ.
- Header hợp lệ nhưng zero record khác thiếu cột bắt buộc.
- `int()` chuyển text thành số, chưa kiểm tra amount có hợp lệ với nghiệp vụ.
- Giữ số hàng và tên field khi báo lỗi data.
- Test từng bước rồi mới test đường đi từ CSV input tới JSON output.

Bạn đã nối dữ liệu ngoài với phần tính có thể kiểm tra riêng và một giao diện CLI. Phần Advanced sẽ mở rộng cách Python quản lý object, iteration, tài nguyên và concurrency khi chương trình phức tạp hơn.
