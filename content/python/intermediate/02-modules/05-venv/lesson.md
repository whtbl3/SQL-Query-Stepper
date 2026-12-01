---
schema_version: 1
title: "Môi trường ảo với venv"
description: "Tạo môi trường và kiểm tra trình Python đang dùng."
id: python-intermediate-venv
order: 5
status: published
estimated_minutes: 38
time_breakdown:
  reading: 22
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-modules"]
runtime_target: CPython 3.12
---

# Môi trường ảo với venv

Bạn mở lại một project cũ và gặp `ModuleNotFoundError`, dù hôm qua vừa cài package. Cài lại một lần nữa vào Python đang được terminal dùng có thể làm lỗi tạm biến mất, nhưng project khác lại bắt đầu dùng version mới ấy và hỏng. Vấn đề thường nằm ở chỗ “Python nào đang chạy?” và “package được cài vào Python nào?”. Virtual environment cho mỗi project một nơi cài riêng, để bạn trả lời hai câu hỏi đó rõ ràng.

Một Python installation có interpreter và các package được cài cho nó. Hai project có thể cần những package hoặc version khác nhau. **Virtual environment**, thường viết là `venv`, tạo một môi trường cài đặt riêng cho project mà không phải thay các package của Python nền.

## Điều bạn cần làm được

Bạn cần xác định interpreter đang chạy và cài package bằng chính interpreter ấy; phân biệt môi trường đã cài với bản ghi dependency để tái tạo nó.

## Mô hình: interpreter và vùng package

**Interpreter** là chương trình chạy code Python. **Base interpreter** là bản Python dùng để tạo venv; môi trường riêng có interpreter và vùng package của nó. Tạo thư mục `.venv` trên đĩa chưa tự chuyển mọi terminal sang interpreter ấy. Việc chọn interpreter là bước riêng, qua kích hoạt shell hoặc cấu hình của editor.

```text
Project A → .venv A → Python A → packages A
Project B → .venv B → Python B → packages B
                      ↑
              may share one base Python
```

Trong terminal của project, `python -m venv .venv` yêu cầu Python hiện tại chạy module `venv` để tạo môi trường ở thư mục `.venv`. Đây là lệnh terminal, không phải một dòng Python đặt trong `lesson.py`. Sau khi chọn interpreter của venv, `python -m pip` dùng đúng interpreter ấy để chạy pip. Nhờ vậy lệnh cài và lệnh chạy có cùng đích; tên `pip` đứng một mình có thể trỏ sang môi trường khác.

## Điều gì thay đổi khi kích hoạt venv?

Sau khi tạo venv, shell có thể được cấu hình để lệnh `python` trỏ tới interpreter trong môi trường đó. Code trong project vẫn là code Python; điều thay đổi là interpreter và nơi nó tìm package. Bạn có thể xem điều này qua `sys.prefix` và `sys.base_prefix`:

Standard library đi cùng interpreter nền và thường vẫn dùng được trong venv; thứ được tách chủ yếu là các package cài thêm. Venv cũng không đóng băng version của chính Python. Nếu project cần một version Python cụ thể, hãy ghi rõ yêu cầu đó cùng dependency. Hai venv tạo từ hai Python khác version có thể có behavior hoặc package tương thích khác nhau dù cùng tên thư mục `.venv`.

```python
import sys
print(sys.prefix == sys.base_prefix)
```

Với interpreter nền thông thường, biểu thức thường là `True`; trong một venv, `sys.prefix` trỏ tới môi trường riêng còn `sys.base_prefix` trỏ tới Python nền, nên kết quả là `False`. Đây là quan hệ cần hiểu, không phải một đường dẫn cố định để học thuộc.

Vì output của đoạn code trên phụ thuộc interpreter đang dùng, đừng ghi nhớ một kết quả cố định. Để lần theo quy tắc bằng data xác định, ta có thể so sánh hai cặp đường dẫn giả định:

```python
def same_environment(current, base):
    return current == base

print(same_environment("python", "python"))
print(same_environment("project/.venv", "python"))
```

```text
True
False
```

Lời gọi đầu so sánh hai string giống nhau, mô phỏng base interpreter. Lời gọi sau có current prefix khác base prefix, mô phỏng venv. Trong Python thật, hai value đến từ `sys.prefix` và `sys.base_prefix` chứ không phải string bạn gõ. Đường dẫn cụ thể khác nhau theo máy, nhưng quan hệ bằng/khác mới là thông tin cần dùng.

| Thời điểm | `current == base` | Diễn giải |
| --- | --- | --- |
| Python nền thông thường | `True` | Đang dùng base interpreter |
| Interpreter trong venv | `False` | Prefix hiện tại khác base |

Trên máy cá nhân, lệnh tạo môi trường là `python -m venv .venv`. Cách kích hoạt tùy shell và hệ điều hành. Khi gặp lỗi “đã cài package nhưng import không thấy”, hãy kiểm tra **interpreter nào đang chạy** và **package đã được cài vào môi trường nào**. Tên lệnh `python` trong terminal có thể không trỏ tới interpreter bạn đang nghĩ.

Bạn có thể thử trên máy theo thứ tự sau: tạo venv, chọn interpreter của nó, rồi kiểm tra. Trên macOS/Linux, shell thường dùng `source .venv/bin/activate`; trên Windows, cách gọi script kích hoạt tùy PowerShell hay Command Prompt. Nếu không kích hoạt, bạn vẫn có thể gọi trực tiếp interpreter nằm trong thư mục `.venv`. Sau khi chọn, chạy `python -c "import sys; print(sys.executable)"` để nhìn đường dẫn thật, rồi mới cài package. Đừng đưa những lệnh terminal này vào ô Run của bài tập trên website.

Một biến thể là mở cùng project trong editor: terminal đã kích hoạt venv nhưng nút Run của editor vẫn có thể dùng Python nền. Biến thể khác là mở terminal mới chưa kích hoạt; lệnh `python` có thể đổi đích. Kết quả quan sát khác nhau không mâu thuẫn: mỗi process được tạo bởi một interpreter cụ thể. Hãy xem chính process đang chạy, không chỉ tên thư mục project.

Venv không tự làm code an toàn hơn hay biến hai project thành hai process tách biệt. Nó chủ yếu tách các package được cài. Bài thực hành trên trang chỉ kiểm tra cách đọc dấu hiệu `prefix` và `base_prefix`; bạn có thể tự tạo venv trên máy khi bắt đầu một project thật.

Các thuộc tính `sys.prefix`, `sys.base_prefix` và `sys.executable` là string. Ta có thể kiểm tra *type* của chúng bằng chương trình có output xác định trên CPython 3.12, dù nội dung đường dẫn thay đổi theo máy:

```python
import sys
print(type(sys.prefix).__name__)
print(type(sys.base_prefix).__name__)
print(type(sys.executable).__name__)
```

```text
str
str
str
```

Nếu cần báo lỗi, in đường dẫn thật của `sys.executable` sẽ hữu ích hơn câu “tôi đã kích hoạt rồi”. Nó cho người khác biết chính interpreter nào đã chạy code. Đường dẫn không nên trở thành expected output trong bài chấm tự động vì mỗi máy có thể khác.

## Một tên lệnh, nhiều interpreter

Terminal giải quyết tên `python` bằng cấu hình và thứ tự đường dẫn của shell. Editor hoặc notebook có thể dùng interpreter được chọn riêng. Vì vậy cùng một project mở ở hai nơi vẫn có thể chạy bằng hai Python khác nhau. Khi kích hoạt venv, shell thường đưa thư mục lệnh của venv lên trước trong đường tìm kiếm. Nó đổi nơi `python` và `pip` trỏ tới trong shell ấy; nó không sửa code. Đóng terminal, mở terminal khác hoặc đổi interpreter trong editor có thể làm lựa chọn thay đổi.

Để điều tra lỗi import, bắt đầu từ process đang chạy. `sys.executable` cho đường dẫn interpreter; `sys.prefix` cho môi trường hiện tại. Gọi `python -m pip` dùng chính interpreter đã chọn để chạy pip, giảm khả năng một lệnh `pip` độc lập đang trỏ sang Python khác. Nếu cài package báo thành công mà import vẫn thất bại, so sánh interpreter lúc cài và lúc chạy. Cài lặp vào Python nền không làm package tự xuất hiện trong venv của project.

## Venv tách package, không ghi lại dependency

Venv chứa một vùng package riêng, nhưng nó không tự tạo bản mô tả những dependency project cần. Để người khác dựng lại môi trường, project cần file khai báo package và version phù hợp với công cụ dùng để quản lý. Thư mục `.venv` thường không được chia sẻ qua Git: nó chứa executable, đường dẫn và package gắn với máy đã tạo nó. Người khác cần dựng venv của họ từ bản mô tả dependency, không dùng nguyên thư mục của bạn.

Hãy phân biệt ba thao tác: tạo venv, chọn interpreter của venv, rồi cài package vào interpreter ấy. Có venv trên đĩa không có nghĩa terminal đang dùng nó; đã kích hoạt venv không có nghĩa package cần thiết đã được cài. Khi `sys.prefix == sys.base_prefix` là `False`, interpreter đang ở trong venv; nếu là `True` trên Python nền thông thường, nó chưa ở venv. Kết quả này được giải thích bằng nơi interpreter tìm package, không phải bằng tên thư mục project. Khi thử trong editor và terminal, nếu hai kết quả khác nhau, hãy xem lại lựa chọn interpreter ở từng nơi.

## Ba lỗi khi tự kiểm tra môi trường

Lỗi thứ nhất là quên import `sys` trước khi đọc attribute:

```python
print(sys.prefix)
```

```text
Traceback (most recent call last):
NameError: name 'sys' is not defined. Did you forget to import 'sys'?
```

Sửa bằng cách import module rồi đọc attribute:

```python
import sys
print(type(sys.prefix).__name__)
```

```text
str
```

Lỗi thứ hai là gọi `sys.prefix` như function. Nó là string chứa đường dẫn, không có dấu ngoặc gọi:

```python
import sys
print(sys.prefix())
```

```text
Traceback (most recent call last):
TypeError: 'str' object is not callable
```

Đọc string trực tiếp; ở đây ta in type để output không phụ thuộc máy:

```python
import sys
print(type(sys.prefix).__name__)
```

```text
str
```

Lỗi thứ ba là viết sai `base_prefix` thành `baseprefix`. Dấu gạch dưới thuộc tên attribute:

```python
import sys
print(sys.baseprefix)
```

```text
Traceback (most recent call last):
AttributeError: module 'sys' has no attribute 'baseprefix'. Did you mean: 'base_prefix'?
```

Sửa đúng tên rồi so sánh type:

```python
import sys
print(type(sys.base_prefix).__name__)
```

```text
str
```

Ba lỗi code trên khác với lỗi chọn nhầm interpreter. Nếu code đọc `sys.prefix` đúng nhưng package vẫn không import được, xem `sys.executable` và lệnh cài package đã dùng Python nào. Sửa chính tả attribute không thể cài package vào môi trường đúng; ngược lại, tạo thêm venv không sửa được một `NameError` do quên `import sys`.

## Giới hạn của venv

Venv không phải container bảo mật: code trong đó vẫn có quyền của process đang chạy. Nó cũng không buộc editor hay terminal khác dùng cùng interpreter. Tệp `.venv` được tạo cho một máy và thường không chuyển nguyên sang máy khác; hãy chia sẻ file khai báo dependency rồi tạo venv mới. Nếu source code dùng chỉ standard library và không có yêu cầu version khác nhau, venv vẫn có thể giúp môi trường rõ ràng, nhưng không cần tưởng tượng nó thay đổi cú pháp Python.

Một project có nhiều môi trường hợp lệ, như môi trường kiểm thử và môi trường chạy thật. Đừng dựa vào tên thư mục `.venv` để quyết định code đang chạy ở đâu. Dấu hiệu đáng tin là interpreter của process và các prefix mà process ấy báo. Khi Python nền cũng được tạo bởi một môi trường quản lý khác, quan hệ prefix có thể cần đọc cùng tài liệu của công cụ đó; đừng biến một phép so sánh thành mô tả toàn bộ cách triển khai.

## Theo dấu interpreter thay vì chỉ nhìn tên môi trường

Một terminal hiện tên .venv chưa đủ chứng minh mọi công cụ đều dùng interpreter ấy. Editor, notebook và lệnh python có thể đang trỏ tới các bản khác nhau. Chương trình nhỏ sau cho bạn địa chỉ thực tế:

```python
import sys
print(sys.executable)
print(sys.prefix == sys.base_prefix)
```

Trong venv thông thường, hai prefix khác nhau. Đường dẫn cụ thể phụ thuộc máy, nên không có một output cố định chung cho mọi người.

### Cài vào đâu và chạy bằng gì phải khớp nhau

Dùng `python -m pip` gắn việc chạy pip với interpreter được lệnh python chọn. Nếu cài bằng một pip khác rồi chạy bằng .venv/bin/python, bạn có thể gặp ModuleNotFoundError dù vừa thấy thông báo cài thành công.

Venv là thư mục môi trường, không phải bản khai báo dependency hoàn chỉnh hay một vùng cách ly bảo mật. Muốn người khác tái tạo dự án, cần ghi phiên bản Python và dependency theo công cụ quản lý dự án đang dùng. Không chép nguyên thư mục venv giữa các máy rồi giả định mọi đường dẫn sẽ hoạt động.

Khi gặp lỗi môi trường, kiểm tra theo thứ tự: interpreter thực tế, nơi package được cài, phiên bản package và file module đã import. Quy trình này tách lỗi môi trường khỏi lỗi logic trong code của bạn.

## Ghi nhớ

- Venv tách vùng cài package cho project; tạo venv và chọn interpreter là hai thao tác khác nhau.
- `python -m venv .venv` là lệnh terminal chạy module `venv` bằng Python hiện tại.
- `sys.executable` cho biết interpreter thật; `sys.prefix` và `sys.base_prefix` cho biết quan hệ môi trường.
- Trong venv thông thường, current prefix khác base prefix; trên base interpreter, chúng thường bằng nhau.
- Dùng `python -m pip` để pip đi theo interpreter đã chọn; tên `pip` riêng có thể trỏ nơi khác.
- Không chia sẻ nguyên thư mục `.venv` như bản mô tả dependency và không coi venv là sandbox bảo mật.

Bài sau dùng exception để xử lý khi code không thể tiếp tục theo đường bình thường. Một import sai hoặc một attribute sai vừa thấy là ví dụ tốt để bắt đầu đọc traceback: thông báo lỗi nói điều gì thất bại, còn việc tìm nguyên nhân cần hiểu môi trường đang chạy.
