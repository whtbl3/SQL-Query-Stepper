---
schema_version: 1
title: "Đối số dòng lệnh với argparse"
description: "Khai báo đường dẫn bắt buộc và tùy chọn có mặc định."
id: python-intermediate-command-line
order: 20
status: published
estimated_minutes: 31
time_breakdown:
  reading: 15
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-unit-tests"]
runtime_target: CPython 3.12
---

# Đối số dòng lệnh với argparse

`input()` nhận data trong lúc chương trình đang chạy. **Command-line arguments** đi vào ngay khi chương trình được khởi động. Module `argparse` giúp khai báo những argument được chấp nhận, chuyển type và tạo message khi lời gọi không hợp lệ.

## Điều bạn cần làm được

Bạn cần tách parse argument khỏi xử lý chính và phân biệt lỗi sử dụng command line với lỗi dữ liệu của tác vụ.

## Khai báo giao diện trước khi dùng value

Tên option là một phần của interface công khai. Một script đã được người khác gọi bằng `--output` sẽ làm họ hỏng workflow nếu bạn tự đổi tên thành `--out`. Default cũng là quyết định có thể quan sát: bỏ option có nghĩa chương trình chọn `"report.json"`. Khi thay default, hãy nghĩ tới file nào sẽ được ghi và liệu caller có đang dựa vào tên cũ không. Trong test CLI, kiểm tra cả lúc có option và lúc dùng default.

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("name")
parser.add_argument("--repeat", type=int, default=1)
args = parser.parse_args(["Maya", "--repeat", "2"])
for _ in range(args.repeat):
    print(f"Hello, {args.name}")
```

```text
Hello, Maya
Hello, Maya
```

`name` là positional argument. `--repeat` là optional argument với default 1; `type=int` yêu cầu `argparse` chuyển text được truyền vào thành integer. Ở ví dụ này, list truyền cho `parse_args()` mô phỏng các argument từ command line để code chạy độc lập. Trong chương trình thật, gọi `parse_args()` không argument để đọc từ `sys.argv`.

Nếu người dùng đưa `--repeat many`, parser báo lỗi chuyển type trước khi phần loop chạy. Nhưng `type=int` không tự cấm số âm. Nếu quy tắc của chương trình yêu cầu `repeat >= 0`, bạn vẫn phải kiểm tra điều đó sau khi parse hoặc viết type kiểm tra riêng.

CLI tốt có phần giao diện rõ: argument nào bắt buộc, option nào có default, lỗi nào được báo sớm. Giữ phần parse tách khỏi function xử lý chính để cùng logic còn có thể được gọi từ test hoặc từ module khác mà không phụ thuộc command line.

## Argument parser đứng ở ranh giới chương trình

Khi chạy một script, shell đưa các argument vào dưới dạng text. `argparse` đọc text đó theo interface bạn khai báo. Positional argument như `name` phải có mặt; option như `--repeat` có thể bỏ qua để dùng default. `type=int` yêu cầu parser chuyển string sang integer trước khi trả `args`, nên loop nhận number chứ không cần tự gọi `int()`. Tuy nhiên, việc chuyển type chỉ chứng minh text có dạng integer. Số `-2` vẫn là integer, dù số lần lặp âm có thể trái ý định. Sau parse, validation của chương trình phải kiểm tra quy tắc riêng như `repeat >= 0`.

Khi gọi `parse_args(["Maya", "--repeat", "2"])`, list mô phỏng đúng những token sau tên chương trình. Trong script thật, `parse_args()` lấy token từ `sys.argv`. Vì list tường minh làm input cố định, ví dụ có thể chạy trong bài và test parser mà không phụ thuộc terminal của người học. `argparse` cũng tạo help và message lỗi từ những khai báo; một option không biết tên hoặc thiếu positional argument sẽ bị báo trước khi logic chính chạy. Giao diện CLI là một hợp đồng với người dùng script, không chỉ là cách lấy vài string.

## Giữ phần xử lý khỏi phần giao diện

Một cấu trúc dễ test là function xử lý nhận data Python đã được kiểm tra, rồi function CLI chỉ parse, gọi xử lý và trình bày kết quả. Nếu function xử lý tự gọi `parse_args()`, mỗi test phải giả lập command line; nếu nó tự `print()`, test phải thu output thay vì so return value. Tách hai phần không có nghĩa tạo thật nhiều file. Ngay trong một file, bạn vẫn có thể để `make_greeting(name, repeat)` trả data, còn `main()` xử lý argument và in. Main guard gọi `main()` khi chạy trực tiếp, không gọi khi import để test.

Với input mẫu, `args.repeat` bằng integer 2 nên vòng `for` chạy hai lần và in hai dòng. Nếu bỏ `--repeat`, default 1 làm nó in một dòng. Nếu dùng `--repeat many`, parser không tạo `args` thành công vì `"many"` không chuyển được thành integer; phần loop chưa chạy. Nếu dùng `--repeat -2`, parser nhận value `-2` nhưng `range(-2)` cho không lần lặp, thường là một lỗi thiết kế im lặng. Validation rõ ràng nên từ chối value âm và nói vì sao.
## Biến thể: bỏ option để dùng default

`parse_args` nhận list cố định cho ví dụ, nhưng default hoạt động giống khi caller không gõ option trên terminal:

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("name")
parser.add_argument("--repeat", type=int, default=1)
args = parser.parse_args(["Maya"])
print(args.name, args.repeat)
```

```text
Maya 1
```

`name` vẫn bắt buộc; chỉ `--repeat` được bỏ. Sau parse, `args.repeat` đã là integer, dù default 1 được đặt bằng integer chứ không đến từ text. Tên option và default tạo thành interface của script.

## Ba lỗi ở ranh giới command line

**Thiếu positional argument.** Parser chặn lời gọi trước khi logic xử lý chạy. Ở đây ta thu stderr để chỉ hiện exit code ổn định:

```python
import argparse
from contextlib import redirect_stderr
from io import StringIO

parser = argparse.ArgumentParser()
parser.add_argument("name")
with redirect_stderr(StringIO()):
    try:
        parser.parse_args([])
    except SystemExit as error:
        print("exit", error.code)
```

```text
exit 2
```

Sửa lời gọi bằng cách cấp name, ví dụ `parse_args(["Maya"])`. Trong CLI thật, argparse in usage và message chỉ rõ argument thiếu ra stderr; exit code 2 báo lỗi cách gọi.

**Gõ sai tên option.** Option không khai báo cũng bị từ chối:

```python
import argparse
from contextlib import redirect_stderr
from io import StringIO

parser = argparse.ArgumentParser()
parser.add_argument("name")
parser.add_argument("--repeat", type=int, default=1)
with redirect_stderr(StringIO()):
    try:
        parser.parse_args(["Maya", "--repeet", "2"])
    except SystemExit as error:
        print("exit", error.code)
```

```text
exit 2
```

Sửa `--repeet` thành `--repeat`. Trong một script đã có người dùng, đổi tên option mà không có kế hoạch chuyển tiếp cũng làm những lời gọi cũ thành lỗi tương tự.

**Tin `type=int` đã kiểm tra mọi quy tắc.** Số âm vẫn là integer hợp lệ cho parser:

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--repeat", type=int, default=1)
args = parser.parse_args(["--repeat", "-2"])
print(args.repeat, len(list(range(args.repeat))))
```

```text
-2 0
```

Nếu số lần lặp phải không âm, kiểm tra `if args.repeat < 0: parser.error("repeat must be nonnegative")` sau parse. Không để `range(-2)` âm thầm tạo zero lượt rồi coi input là hợp lệ.

## Trường hợp biên và thiết kế CLI

`--repeat 0` có thể hợp lệ nếu nghĩa là in zero lời chào; `--repeat -1` nên bị từ chối nếu contract cấm âm. `--repeat many` không qua được `type=int`. Một positional argument chứa khoảng trắng cần được shell quote đúng để đến Python như một token; đây là bước của shell trước khi `argparse` parse. Khi test, `parse_args([...])` mô phỏng token đã tách, nên không thêm dấu quote của shell vào string. Giữ phần parse trong `main()` và phần xử lý trong function nhận data Python để test calculation mà không phải giả terminal.

Nếu script có cả đường dẫn input lẫn output, hãy đặt tên argument nói rõ vai trò của từng đường dẫn. Trước khi ghi file, kiểm tra output sẽ được tạo mới hay ghi đè; `argparse` chỉ nhận token, không tự bảo vệ data trên đĩa. Một CLI dễ dùng cần nói rõ các quyết định ấy trong help và thông báo lỗi.

## Một giao diện mỏng quanh phần xử lý có thể kiểm thử

```python
import argparse

def build_parser():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=10)
    return parser

args = build_parser().parse_args(["--limit", "3"])
print(args.limit)
```

Output là `3`. Truyền list argument trực tiếp giúp thử parser mà không phụ thuộc command line của phiên chạy. Trong entry point thật, parse_args() không truyền list sẽ đọc argument của tiến trình.

### Chuyển thành int chưa xác nhận miền hợp lệ

`--limit -3` chuyển kiểu thành công nhưng có thể không hợp lệ. Hãy kiểm tra quy tắc dương sau parse hoặc khai báo một converter phù hợp. Ngược lại, `--limit three` thất bại ngay ở lớp cú pháp argument; phần đọc file và tạo báo cáo chưa nên chạy.

Một function tổng hợp dữ liệu nên nhận các value đã parse, không tự đọc sys.argv. Nhờ vậy bạn kiểm thử phép tính bằng Python objects, còn parser có test riêng cho default, argument bắt buộc và lỗi nhập.

Thông báo lỗi nên giúp người gọi biết sửa cách dùng hay sửa dữ liệu. Không biến lỗi file không tồn tại thành báo cáo rỗng thành công, vì hai tình huống có ý nghĩa vận hành khác nhau.

## Tóm tắt

- `argparse` mô tả positional arguments, options, types và defaults.
- `parse_args([...])` giúp test CLI với input cố định; `parse_args()` đọc command line thật.
- Parser kiểm tra cú pháp và conversion; rule như không âm cần validation riêng.
- Thiếu argument hoặc option lạ làm CLI báo lỗi trước logic chính.
- Giữ tên option và default ổn định vì caller có thể phụ thuộc vào chúng.

Bài project tiếp theo nối CLI với CSV parser, validation và JSON output thành một báo cáo bán hàng.
