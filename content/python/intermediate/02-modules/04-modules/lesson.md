---
schema_version: 1
title: "Mô-đun, import và __main__"
description: "Tách điểm chạy khỏi logic tái sử dụng."
id: python-intermediate-modules
order: 4
status: published
estimated_minutes: 37
time_breakdown:
  reading: 21
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-comprehensions"]
runtime_target: CPython 3.12
---

# Mô-đun, import và __main__

Bạn viết một function tạo heading cho báo cáo. Vài ngày sau, ba script đều cần cách tạo heading ấy. Copy function vào cả ba file có vẻ nhanh, nhưng khi muốn đổi quy tắc viết hoa, bạn phải tìm và sửa ba bản. Nếu một bản bị quên, các báo cáo không còn nhất quán. Đưa function vào một file riêng rồi import nó cho phép bạn sửa một nơi và biết lời gọi đang lấy định nghĩa ở đâu.

Khi code dài lên, một file không nên gánh mọi định nghĩa. Python coi mỗi file `.py` là một **module**. Module cho ta một nơi đặt những function, class và name liên quan, rồi dùng chúng từ file khác bằng `import`.

## Điều bạn cần làm được

Bạn cần tổ chức phần có thể import mà không tự chạy giao diện và phân biệt thời điểm định nghĩa function với thời điểm thực thi lời gọi.

## Module là object có namespace

Khi Python nạp một file `labels.py`, nó tạo một module object và chạy các dòng ở cấp cao nhất của file để tạo những name trong đó. Một **namespace** là nơi các name ấy được gắn. `labels.heading` có thể đọc như “attribute `heading` của module object `labels`”, không phải một function tự xuất hiện trong file hiện tại.

```text
labels.py → module object labels → attribute heading → function object
main.py   → name labels ────────────┘
```

Cú pháp `import labels` gắn module object với name `labels` của file hiện tại. `from labels import heading` lại gắn function object trực tiếp với name `heading` ở file hiện tại. Dấu chấm trong `labels.heading(...)` giúp người đọc nhận ra nguồn. Nếu đổi name `heading` ở file hiện tại sau cách import thứ hai, attribute `labels.heading` trong module gốc không tự đổi theo.

## Import tạo một namespace

Giả sử có file `labels.py`:

Module giúp tránh việc hai function trùng tên trong hai file phải tranh cùng một name. `labels.heading` và `reports.heading` có thể cùng tồn tại vì chúng là attribute của hai module object khác nhau. Khi đọc code, tiền tố module cho bạn một dấu vết: nó không chỉ làm tên dài hơn mà nói định nghĩa ấy thuộc phần nào của chương trình. Đây là lý do namespace hữu ích trước cả khi project có nhiều package.

```python
def heading(title):
    return title.upper()
```

Trong file khác, ta viết:

```python
import labels
print(labels.heading("new arrivals"))
```

```text
NEW ARRIVALS
```

`import labels` nạp module và gắn nó với name `labels`. Cú pháp `labels.heading` nói rõ `heading` được lấy từ đâu. `from labels import heading` cũng dùng được, nhưng khi đọc code nhiều module, tên có tiền tố thường giúp lần theo nguồn gốc dễ hơn.

Theo dõi hai file theo thứ tự: Python bắt đầu ở `main.py`, gặp `import labels` và tìm `labels.py`. Nó chạy `def heading...` để tạo function trong namespace của `labels`, rồi quay lại `main.py`. Dòng cuối lấy `labels.heading`, truyền `"new arrivals"` và in string được trả về. Nếu `main.py` dùng `import labels` lần nữa trong cùng process, Python thường dùng module object đã lưu thay vì chạy lại toàn bộ file.

| Đoạn code | Name được gắn ở đâu? | Value |
| --- | --- | --- |
| `def heading...` trong `labels.py` | module `labels` | function |
| `import labels` trong `main.py` | module `main` | module object |
| `labels.heading(...)` | đọc attribute của `labels` | string trả về |

Lần import đầu tiên có thể **chạy code ở cấp cao nhất** của module. Vì thế, không đặt một thao tác chỉ dành cho lúc chạy file trực tiếp ngay ở cấp module nếu file ấy còn được import. Đặt nó dưới main guard:

```python
if __name__ == "__main__":
    print(heading("new arrivals"))
```

Khi chạy `labels.py` trực tiếp, `__name__` là `"__main__"` và phần này chạy. Khi import nó, `__name__` là tên module, nên phần này được bỏ qua. Function `heading` vẫn được định nghĩa và có thể gọi từ file khác.

Hãy thử hai biến thể về cách chạy. Nếu bạn đặt `print("loaded")` ở cấp cao nhất của `labels.py`, lần import đầu sẽ in `loaded` trước output của `main.py`. Đưa dòng đó vào main guard thì import chỉ tạo function, còn chạy `labels.py` trực tiếp mới in `loaded`. Nếu thay `import labels` bằng `from labels import heading`, lời gọi trong file hiện tại thành `heading("new arrivals")` và vẫn cho `NEW ARRIVALS`. Mỗi biến thể chỉ đổi một chỗ: thời điểm chạy hoặc nơi name được gắn.

Một module không chỉ là cách chia file cho gọn. Nó là một **namespace**: `labels.heading` là một name gắn với module object. Khi một lời gọi gây lỗi, hãy đọc traceback cùng tên file và tên module để biết luồng thực thi đã đi qua đâu.

## Hai cách import, hai nơi đặt name

Sau `import labels`, name `labels` tham chiếu module object; `heading` nằm trong namespace của module. Sau `from labels import heading`, Python gắn thêm name `heading` vào module đang import. Cả hai cách có thể gọi cùng function, nhưng cách thứ hai không giữ tiền tố ở chỗ sử dụng. Nếu sau đó viết `heading = "Title"` trong file hiện tại, bạn chỉ rebind name ở file này; function vẫn nằm ở `labels.heading`. Cách phân biệt giống bài scope: import gắn name ở một nơi, dấu chấm chọn attribute của object cụ thể.

Import còn có thời điểm chạy. Ở lần import đầu trong một process, Python thực thi code cấp module để tạo function, class và các name khác. Module đã nạp được giữ trong `sys.modules`; một import thông thường tiếp theo dùng lại module object, không chạy lại từ đầu. Vì vậy đừng dùng việc “import thêm một lần” để làm mới data. Nếu file tự mở file khác, in text hoặc gọi CLI ngay ở cấp module, bất kỳ nơi nào chỉ muốn import một function cũng kích hoạt thao tác đó. Main guard giữ bước chạy chương trình ở một chỗ có chủ đích.

## Tìm đúng module

Python tìm module theo những đường dẫn thuộc interpreter đang chạy, gồm thư mục code và nơi cài package. Một file của project tên `json.py` có thể che module `json` chuẩn. Khi `import json` cho kết quả lạ, hãy kiểm tra tên file trong project trước. Tương tự, thiếu một package có thể do bạn chạy interpreter của venv khác. `module.__file__` thường cho biết file đã được nạp từ đâu, còn `sys.executable` cho biết Python nào đang chạy. Hai dấu hiệu này chỉ ra nguyên nhân cụ thể hơn việc cài package lặp lại.

Một lỗi khác là **circular import**: A import B ở cấp module, trong khi B import A trước khi A định nghĩa xong những name B cần. Error có thể nói module “partially initialized”. Chuyển phần dùng chung sang module thứ ba hoặc đổi chiều phụ thuộc thường rõ hơn thêm import ở nhiều nơi. Khi chia code thành module, hãy xem mỗi file chịu trách nhiệm gì và file nào được phép biết đến file nào. Nếu chỉ nhìn một lời gọi `labels.heading(...)` mà bạn lần được định nghĩa và đường import của nó, cấu trúc đã đủ dễ đọc.

## Ba lỗi thường gặp

Lỗi thứ nhất là viết sai tên module. `math` thuộc standard library; `maths` không phải tên ấy:

```python
import maths
print(maths.sqrt(9))
```

```text
Traceback (most recent call last):
ModuleNotFoundError: No module named 'maths'
```

Sửa tên import và giữ tiền tố module ở lời gọi:

```python
import math
print(math.sqrt(9))
```

```text
3.0
```

Lỗi thứ hai là import module nhưng gọi function như thể đã import trực tiếp name của nó. `import math` chỉ gắn name `math`:

```python
import math
print(sqrt(9))
```

```text
Traceback (most recent call last):
NameError: name 'sqrt' is not defined
```

Dùng `math.sqrt` để nói rõ function nằm trong module nào:

```python
import math
print(math.sqrt(9))
```

```text
3.0
```

Lỗi thứ ba là quên dấu hai chấm sau main guard. Đây là lỗi cú pháp, nên Python chưa chạy function nào:

```python
if __name__ == "__main__"
    print("direct")
```

```text
Traceback (most recent call last):
SyntaxError: expected ':'
```

Thêm dấu `:` và thụt phần chỉ chạy trực tiếp vào trong block:

```python
if __name__ == "__main__":
    print("direct")
```

```text
direct
```

Một lỗi `ModuleNotFoundError` không tự động có nghĩa cần cài package. Trước hết hãy kiểm tra chính tả, tên file của project và interpreter đang chạy. Với `NameError` sau import, hỏi cách import đã gắn name nào vào file hiện tại.

## Giới hạn và lựa chọn thiết kế

Import không sao chép mã nguồn thành một file mới. Nó tạo hoặc dùng lại module object trong process hiện tại. Vì vậy, một name mutable ở cấp module có thể là shared state mà nhiều nơi nhìn thấy. Nếu bạn cần một value mới cho mỗi lần gọi, đặt nó trong function thay vì dựa vào việc import lại. Với module lớn, code ở cấp cao nhất cũng làm lần import đầu chậm hoặc có side effect; giữ cấp module cho định nghĩa và cấu hình đơn giản.

Tên file `json.py` trong project có thể che module `json` chuẩn. Circular import có thể để lại module chưa tạo xong attribute mà bên kia cần. Đây là hai tình huống cấu trúc: hãy sửa tên file hoặc hướng phụ thuộc trước khi thêm import mới. `module.__file__` cho biết file thật được nạp; `sys.executable` cho biết interpreter. Bài tiếp theo giải thích vì sao interpreter của virtual environment ảnh hưởng đến nơi Python tìm package.

## Một file phục vụ cả import lẫn chạy trực tiếp

```python
def line_total(price, quantity):
    return price * quantity

def main():
    print(line_total(5, 3))

if __name__ == "__main__":
    main()
```

Chạy file trực tiếp in 15. Khi import file như một module, Python thực thi các định nghĩa nhưng không gọi main qua nhánh bảo vệ này. Module khác có thể gọi line_total mà không bị hỏi input hoặc tự in một báo cáo.

### Import vẫn thực thi code ở cấp module

Một print nằm ngoài guard vẫn chạy khi module được import lần đầu trong interpreter. Guard không biến cả file thành “chỉ định nghĩa”; nó chỉ kiểm soát khối nằm bên trong điều kiện.

Vì module thường được cache trong sys.modules, import lần nữa trong cùng interpreter không có nghĩa thực thi lại toàn source. Nếu chỉnh file rồi thử trong một phiên interactive cũ, hãy nhớ bạn có thể đang nhìn module đã nạp trước đó.

Đặt tên file tránh trùng module chuẩn như csv.py hoặc json.py nếu không chủ ý thay thế chúng. Khi import cho hành vi lạ, kiểm tra module.__file__ giúp biết Python thực sự đã nạp file nào, trước khi sửa phần xử lý của chương trình.

## Ghi nhớ

- Mỗi file `.py` có thể là một module với namespace riêng cho các name của nó.
- `import module` gắn module object; `from module import name` gắn một name được lấy từ module.
- Import đầu chạy code cấp module, nên tránh đặt thao tác CLI hoặc in output ngoài main guard.
- Main guard chỉ chạy khi file là điểm chạy trực tiếp với `__name__ == "__main__"`.
- Import thông thường dùng lại module đã nạp trong cùng process.
- Khi import lỗi, kiểm tra tên file, chính tả và interpreter trước khi thay cấu trúc project.

Ở bài kế tiếp, ta đặt project vào virtual environment để mỗi project dùng đúng interpreter và dependencies của nó. Cơ chế tìm module vừa học sẽ giải thích vì sao chọn sai môi trường dẫn tới import sai.
