---
schema_version: 1
title: "Đọc và kiểm tra CSV"
description: "Đọc cột theo tên và bỏ dòng thiếu dữ liệu."
id: python-intermediate-csv-data
order: 8
status: published
estimated_minutes: 32
time_breakdown:
  reading: 16
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-text-files"]
runtime_target: CPython 3.12
---

# Đọc và kiểm tra CSV

CSV lưu data theo hàng và cột, nhưng dấu phẩy không phải lúc nào cũng chỉ ranh giới cột. Một field có thể chứa dấu phẩy bên trong dấu nháy. Vì thế, `line.split(",")` không phải cách đọc CSV tổng quát. Module `csv` hiểu các quy tắc quoting và trả từng hàng đã được tách đúng.

## Điều bạn cần làm được

Bạn cần để parser xử lý cú pháp CSV, sau đó tự kiểm tra header, kiểu dữ liệu và quy tắc của từng record.

## Đọc từng record

CSV không mang type schema. Ngay cả khi hàng đầu chứa `score` và các hàng sau đều đọc được, parser vẫn không phân biệt string `"08"` với integer 8. Nếu cần giữ cách viết gốc, chẳng hạn mã có số 0 đầu, đừng chuyển cột đó bằng `int()`. Chỉ chuyển những field sẽ được tính như number; một identifier nhìn giống số vẫn có thể là text.

```python
import csv
from io import StringIO

source = StringIO('name,score\n"Lee, Ann",8\nMaya,9\n')
rows = csv.DictReader(source)
for row in rows:
    print(row["name"], row["score"])
```

```text
Lee, Ann 8
Maya 9
```

`DictReader` lấy hàng đầu làm header. Mỗi hàng sau là dict: key là tên cột, value là text trong ô. Dấu phẩy trong `"Lee, Ann"` thuộc cùng một field. Value `"8"` vẫn là string; muốn tính toán, phải chuyển type sau khi kiểm tra nó.

## Kiểm tra trước khi tính

CSV không bảo đảm mọi hàng đều đủ cột hoặc có number hợp lệ. Hãy tách ba bước: kiểm tra header mong đợi, đọc từng record, rồi chuyển và kiểm tra value. Nếu `int(row["score"])` thất bại, traceback cho biết operation nào sai, nhưng message cho người dùng nên chỉ ra hàng và cột cần sửa.

Một file chỉ có header không phải lỗi cú pháp CSV; nó đơn giản có không record. Ngược lại, thiếu cột `score` làm `row["score"]` thất bại. Hai trường hợp ấy có ý nghĩa khác nhau và cần được thử riêng. Bài thực hành đưa CSV qua stdin, nên cùng quy tắc đọc được dùng mà không cần một file có sẵn trên website.

## Parser chỉ hiểu format, không hiểu quy tắc của bạn

`csv.DictReader` biết cách xử lý dấu nháy, dấu phân cách và newline của CSV. Nó không biết `score` phải là integer hay có được âm không. Mỗi value đọc ra ban đầu vẫn là string. Vì thế, đọc thành công một hàng chỉ chứng minh hàng ấy có thể được parse theo CSV; chưa chứng minh data phù hợp với chương trình. Nên nghĩ thành hai ranh giới: parser tạo record, rồi validation chuyển record thành value có ý nghĩa. Đặt phép tính sau hai ranh giới này giúp phần tính không phải đoán xem một string đang chứa gì.

Mỗi ô xử lý một loại vấn đề khác nhau. Dấu phẩy trong tên được CSV parser xử lý, còn số lượng âm là vấn đề của quy tắc dữ liệu.

![CSV được parse thành field text, quantity chuyển thành số, validate rồi mới tính tổng.](/images/lessons/python-data-pipeline.svg)

Input "two" thất bại khi chuyển kiểu; "-3" chuyển được sang số nhưng bị từ chối ở validate. Nếu gom cả hai thành 0 rồi tiếp tục tổng hợp, báo cáo có vẻ hoàn thành nhưng đã mất thông tin về dữ liệu sai. Cần nêu rõ chính sách dừng hoặc báo cáo một phần.

Header cũng là data cần kiểm tra. Nếu cần hai cột `name` và `score` mà header thiếu `score`, lỗi không nên đợi tới lúc truy cập `row["score"]` trong một hàng. Một file chỉ có header hợp lệ nhưng không có record lại là tình huống khác: tùy mục tiêu, kết quả có thể là collection rỗng. Nếu một hàng có ít field hơn header, `DictReader` có thể đưa `None` cho value thiếu; hàng có field thừa có thể được đặt dưới một key đặc biệt. Đọc quy tắc của parser giúp bạn không mặc định mọi dict có đủ string hợp lệ.

## Lỗi nên chỉ đúng vị trí

Khi chuyển `int(row["score"])`, hãy giữ số hàng hoặc một identifier để message có thể nói `score` của record nào sai. Catch `ValueError` chỉ giải quyết string không chuyển được; `KeyError` là dấu hiệu thiếu cột, còn value `None` là một dạng thiếu field khác. Gộp mọi lỗi thành “bad CSV” khiến người sửa file không biết bắt đầu từ đâu. Nếu bỏ qua một hàng sai, đó phải là quy tắc rõ của chương trình, không phải tác dụng phụ của `except: pass`.

Hãy tự dự đoán data `"Lee, Ann",8`: parser tạo một field tên là `"Lee, Ann"` và một field score là string `"8"`; `int()` mới biến nó thành 8. Với header `name,score` nhưng không có hàng nào, vòng `for` không chạy và một total khởi tạo bằng 0 vẫn là 0. Với một hàng thiếu score, việc truy cập và chuyển đổi phải báo thiếu data, không nên coi score là 0. Ba trường hợp khác nhau ấy cho thấy vì sao không thể thay CSV parser bằng `split(",")` rồi tính ngay.
## Biến thể: thiếu value khác thiếu header

Một hàng ngắn hơn header vẫn tạo dict; ô thiếu có value `None` theo `DictReader`:

```python
import csv
from io import StringIO

rows = csv.DictReader(StringIO("name,score\nMaya\n"))
for row in rows:
    print(row["name"], repr(row["score"]))
```

```text
Maya None
```

Key `score` tồn tại nhưng value thiếu. Đừng gọi ngay `int(row["score"])`; kiểm tra `None` và quyết định bỏ dòng, báo lỗi hay dùng default theo contract. Nếu file chỉ có header, vòng `for` chạy zero lượt và một accumulator bằng 0 vẫn là 0.

## Biến thể: header nhưng không có record

```python
import csv
from io import StringIO

rows = csv.DictReader(StringIO("name,score\n"))
print(list(rows))
```

```text
[]
```

Header hợp lệ không bắt buộc phải có record. Đây là input rỗng về mặt dữ liệu, khác với file thiếu cột bắt buộc. Hãy quyết định báo cáo rỗng là hợp lệ hay cần thông báo riêng.

## Ba lỗi khi parse và validate

**Tách bằng dấu phẩy thường.** Dấu phẩy trong field được quote không phải ranh giới cột:

```python
line = '"Lee, Ann",8'
print(line.split(","))
```

```text
['"Lee', ' Ann"', '8']
```

Code sai chia tên thành hai phần. Sửa bằng `csv.reader` hoặc `csv.DictReader`, vì parser biết quy tắc quote của CSV. Một file không chứa dấu phẩy trong field sẽ không lộ lỗi này; phải thử ca có quote.

**Chuyển score không phải số.** Parser chỉ tạo text; `int()` mới kiểm tra có thể chuyển thành integer không:

```python
import csv
from io import StringIO

row = next(csv.DictReader(StringIO("name,score\nMaya,high\n")))
print(int(row["score"]))
```

```text
ValueError: invalid literal for int() with base 10: 'high'
```

Catch `ValueError` ở ranh giới validation và báo hàng/cột sai; đừng dùng `except: pass` rồi âm thầm mất record. Nếu score âm bị cấm, `int("-2")` vẫn thành công nên còn phải kiểm tra range.

**Truy cập cột không có trong header.** Dù có record, header `name` không tạo key `score`:

```python
import csv
from io import StringIO

row = next(csv.DictReader(StringIO("name\nMaya\n")))
print(row["score"])
```

```text
KeyError: 'score'
```

Sửa bằng cách kiểm tra `reader.fieldnames` chứa những cột bắt buộc trước khi duyệt records. Thiếu header khác thiếu value trong một hàng; xử lý hai lỗi ở hai bước riêng.

## Trường hợp biên và giới hạn

CSV không tự gắn type cho cột. `"08"` có thể là score số 8 nhưng cũng có thể là mã cần giữ số 0 đầu; chỉ chuyển khi ý nghĩa field đòi tính toán. Một hàng có dấu phẩy trong tên cần quote. Header rỗng, header trùng hoặc có khoảng trắng thừa cũng cần policy riêng nếu input đến từ nguồn ngoài. Với dữ liệu lớn, duyệt `DictReader` từng hàng để không phải giữ toàn bộ file trong memory. Khi bỏ một hàng sai, hãy đếm hoặc báo nó để tổng cuối không bị hiểu nhầm là đã bao gồm mọi record.

## Dấu phẩy trong một tên hàng không phải cột mới

```python
import csv
from io import StringIO

source = StringIO('name,quantity\n"Pen, blue",2\nBook,1\n')
for row in csv.DictReader(source):
    print(row["name"], int(row["quantity"]))
```

Output là `Pen, blue 2` rồi `Book 1`. csv hiểu dấu nháy bao quanh field có dấu phẩy. Tự split(",") sẽ chia tên món thành hai phần và làm lệch cột.

### Parser biết format, bạn biết contract

DictReader vẫn trả text cho quantity. Nó không tự biết số âm bị cấm, tên trống không hợp lệ hay header quantity là bắt buộc. Hãy kiểm tra header trước khi đọc record; rồi chuyển kiểu và xác thực từng field với thông báo kèm vị trí record.

Nếu một record không hợp lệ, đừng âm thầm bỏ qua rồi gọi tổng còn lại là tổng đầy đủ. Cần chính sách rõ: dừng toàn bộ, xuất danh sách lỗi hoặc tạo báo cáo một phần có nhãn tương ứng.

Với file thật, mở bằng encoding phù hợp và newline="" theo cách dùng của csv. Một record CSV có thể chứa newline trong field được quote, nên số record không phải lúc nào cũng bằng số dòng vật lý. Thông báo lỗi nên phân biệt hai khái niệm này khi dữ liệu có field nhiều dòng.

## Tóm tắt

- Dùng `csv.reader` hoặc `DictReader` để xử lý quote và dấu phân cách.
- `DictReader` tạo dict theo header nhưng value ban đầu vẫn là string hoặc `None` khi thiếu.
- Kiểm tra header trước, rồi validate từng record và chuyển type sau.
- Phân biệt file không record, thiếu cột và score không chuyển được.
- Giữ thông tin hàng/cột khi báo lỗi để người dùng sửa được data.

Hai record của Lee, Ann và Maya có cùng hai cột, nên bảng CSV phù hợp. Nếu lần sau cả đội gửi một cấu hình với danh sách điểm nằm bên trong, ta cần biểu diễn được một record có value là cả list. Bài JSON sẽ đọc cấu trúc đó và giữ lại bước xác thực dữ liệu trước khi tính.
