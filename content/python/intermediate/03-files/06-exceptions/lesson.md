---
schema_version: 1
title: "Traceback, try/except và raise"
description: "Bắt lỗi chuyển kiểu và báo lỗi khi dữ liệu sai quy tắc."
id: python-intermediate-exceptions
order: 6
status: published
estimated_minutes: 35
time_breakdown:
  reading: 19
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-venv"]
runtime_target: CPython 3.12
---

# Traceback, try/except và raise

Một danh sách giá được nhập dưới dạng text. Phần lớn dòng như `"12"` chuyển được sang integer, nhưng một dòng có thể là `"unknown"` hoặc rỗng. Nếu cứ gọi `int()` rồi giả định mọi dòng đều hợp lệ, chương trình dừng ở record đầu tiên không chuyển được. Nếu thay mọi lỗi bằng `0`, tổng lại có thể sai mà không ai biết. Exception cho bạn cách phân biệt “operation thất bại” với một value hợp lệ và quyết định xử lý ở đúng nơi.

Một operation đôi khi không thể hoàn thành. Python báo tình huống đó bằng một **exception**. Nếu exception không được xử lý, chương trình dừng và hiển thị **traceback**: đường đi của các lời gọi dẫn tới lỗi, cùng type và message của exception.

## Điều bạn cần làm được

Bạn cần bắt đúng lỗi ở ranh giới có thể xử lý được, giữ traceback cho lỗi ngoài dự kiến và tránh biến dữ liệu sai thành kết quả thành công.

## Mô hình luồng chạy và cú pháp

**Exception** là object báo operation không thể hoàn thành theo đường bình thường. `raise` tạo hoặc chuyển tiếp exception; `except` chọn cách xử lý một type cụ thể. Dạng thường dùng là `try: operation`, `except ValueError: handle`, rồi `else: success`. `finally` là phần dọn dẹp chạy khi rời cấu trúc, bất kể thành công hay lỗi. Không phải bài nào cũng cần đủ bốn nhánh.

```text
try operation ── thành công ──→ else ──→ finally
      │
      └── ValueError ──→ except ValueError ──→ finally
      └── lỗi khác ────→ traceback nếu không ai bắt
```

Python không “đợi đến cuối `try`” khi một dòng raise: nó bỏ các dòng còn lại trong block và đi tìm `except` phù hợp. Nếu không có nhánh phù hợp ở function hiện tại, exception đi lên caller. Traceback là dấu vết của đường đi ấy. Đọc dòng cuối trước để biết type và message; đọc các frame phía trên để biết ai đã gọi operation lỗi.

## Xử lý đúng lỗi mình dự kiến

Exception là object, và type của nó thuộc một cây inheritance. Vì thế `except ValueError` bắt `ValueError` và các subclass của nó, còn `except Exception` rộng hơn nhiều. Thứ tự các `except` cũng quan trọng: nhánh rộng đặt trước có thể nhận lỗi trước khi nhánh hẹp được thử. Khi có nhiều nhánh, đặt trường hợp cụ thể trước để message và cách xử lý đúng với nguyên nhân.

```python
text = "unknown"
try:
    number = int(text)
except ValueError:
    print("invalid number")
else:
    print(number)
```

```text
invalid number
```

`int(text)` không thể chuyển `"unknown"` thành integer nên raise `ValueError`. Python rời phần còn lại của `try` và tìm một `except` phù hợp. `else` chỉ chạy nếu `try` kết thúc mà không có exception.

| `text` | `int(text)` | Nhánh tiếp theo | Output |
| --- | --- | --- | --- |
| `"unknown"` | raise `ValueError` | `except ValueError` | `invalid number` |
| `"12"` | trả `12` | `else` | `12` |
| `""` | raise `ValueError` | `except ValueError` | `invalid number` |

Hàng cuối là một biến thể đổi đúng input: string rỗng cũng không có biểu diễn integer hợp lệ. `" 12 "` lại chuyển được thành `12`; khoảng trắng quanh số không khiến `int` thất bại. Còn `"-3"` chuyển được thành `-3`, dù một ứng dụng có thể cấm số âm. Đó là hai lớp kiểm tra khác nhau: Python kiểm tra cú pháp số, code của bạn kiểm tra quy tắc nghiệp vụ.

Nếu thay `text` bằng `"12"`, `int(text)` trả 12 và dòng trong `else` in 12. Hãy đối chiếu hai luồng chạy; `except` không phải phần code chạy sau mọi `try`.

Đừng bắt mọi lỗi bằng một `except` quá rộng rồi in `"invalid"`. Một lỗi do viết sai name hoặc sai logic không nên bị nhầm với input không hợp lệ. Bọc **phần operation có thể thất bại** trong `try`, bắt type exception bạn thực sự hiểu, và để lỗi khác lộ ra cùng traceback để còn sửa.

Function của bạn cũng có thể dùng `raise ValueError(...)` khi nhận một value trái quy tắc. `raise` báo cho caller biết lời gọi không thể trả kết quả bình thường. Ở bài sau, ta dùng `with` để bảo đảm file được đóng ngay cả khi một exception xảy ra giữa lúc đọc.

## Đọc traceback theo đường đi của lời gọi

Khi exception chưa được xử lý, traceback liệt kê các lời gọi dẫn tới dòng gây lỗi. Dòng cuối nêu exception type và message; các frame phía trên cho biết chương trình đã tới đó bằng cách nào. Hãy đọc từ cuối để nhận ra operation thất bại, rồi đi ngược lên để tìm nơi đưa data vào. `ValueError` từ `int("unknown")` khác `KeyError` từ một key không tồn tại, dù cả hai có thể xuất hiện trong cùng chức năng nhập liệu. Type là thông tin để chọn `except` phù hợp.

Phần `try` càng hẹp càng dễ hiểu. Nếu đặt cả parse, tính toán và in kết quả vào một `try`, `except ValueError` có thể bắt lỗi từ operation không liên quan tới chuyển đổi ban đầu. Chỉ bọc `int(text)` cho thấy rõ lỗi nào được dự kiến. `else` chứa code chỉ chạy khi phần `try` thành công. `finally` lại chạy khi rời cấu trúc `try` dù thành công hay exception; nó phù hợp cho dọn tài nguyên. Với file, `with` thường diễn đạt vòng đời ấy gọn hơn. Các nhánh không chỉ là cách sắp hàng code; chúng ghi lại quyết định xử lý từng luồng chạy.

## Raise khi không thể tạo kết quả đúng

Một value có thể đúng type nhưng sai quy tắc. Score `-1` chuyển bằng `int()` được, nhưng chương trình yêu cầu score không âm thì nên `raise ValueError` với message nói rõ quy tắc. Trả `0` thay thế có thể làm một record sai trông như dữ liệu hợp lệ, rồi tổng bị tính sai mà không có dấu hiệu. Raise cho caller quyền quyết định báo lỗi, bỏ record hay dừng tác vụ. Helper không biết file hoặc số dòng có thể để exception đi lên để caller có context viết message tốt hơn.

Chỉ catch ở nơi bạn hiểu cách xử lý. `except: pass` khiến lỗi biến mất và chương trình có thể tiếp tục với state cập nhật dở. Với `text = "12"`, `int()` thành công nên `else` chạy và in `12`; với `"unknown"`, `ValueError` đưa chương trình vào `except` và không chạy `else`. Nếu operation raise type khác `ValueError`, nhánh `except ValueError` không bắt nó và traceback xuất hiện. Ba kết quả ấy cho thấy `except` là lựa chọn có điều kiện, không phải đoạn code chạy sau mọi `try`.

## Ba lỗi hay gặp

Lỗi đầu: bắt nhầm exception type. Chia cho zero raise `ZeroDivisionError`, nên `except ValueError` không xử lý nó:

```python
try:
    print(10 / 0)
except ValueError:
    print("bad value")
```

```text
Traceback (most recent call last):
ZeroDivisionError: division by zero
```

Nếu phép chia có divisor đến từ data, xử lý đúng type lỗi hoặc kiểm tra divisor trước khi chia:

```python
try:
    print(10 / 0)
except ZeroDivisionError:
    print("cannot divide by zero")
```

```text
cannot divide by zero
```

Lỗi thứ hai không có traceback: `except:` quá rộng biến mọi thất bại thành `0`. Một input hỏng lúc này không phân biệt được với số zero thật:

```python
def parse(text):
    try:
        return int(text)
    except:
        return 0
print(parse("bad"))
```

```text
0
```

Ít nhất hãy bắt đúng `ValueError` và trả marker riêng nếu contract của function cho phép:

```python
def parse(text):
    try:
        return int(text)
    except ValueError:
        return None
print(parse("bad"))
```

```text
None
```

Lỗi thứ ba là raise đúng nhưng không có caller nào xử lý. Đây không phải lỗi của `raise`; traceback cho thấy caller đã gửi value trái quy tắc:

```python
def discount(rate):
    if rate < 0:
        raise ValueError("rate must be nonnegative")
    return rate
print(discount(-1))
```

```text
Traceback (most recent call last):
ValueError: rate must be nonnegative
```

Nếu caller có thể yêu cầu người dùng nhập lại, bắt lỗi tại đó:

```python
def discount(rate):
    if rate < 0:
        raise ValueError("rate must be nonnegative")
    return rate
try:
    print(discount(-1))
except ValueError:
    print("invalid rate")
```

```text
invalid rate
```

Đừng đặt `except ValueError` quanh cả một khối dài chỉ để che mọi lỗi. Càng nhiều operation trong `try`, càng khó biết `ValueError` đến từ dòng nào. Thu hẹp `try` tới operation dự kiến thất bại rồi giữ phần xử lý thành công ở `else`.

## Ranh giới của xử lý lỗi

Một exception chưa bị bắt đi lên qua các lời gọi function. Điều này hữu ích khi helper không biết đủ context để viết message cho người dùng: caller biết tên file hoặc số dòng có thể bắt và bổ sung thông tin. `finally` phù hợp để giải phóng tài nguyên, nhưng nó không biến một kết quả lỗi thành kết quả thành công. Ở bài tiếp theo, `with` giúp quản lý file mà không phải tự viết nhiều đoạn dọn dẹp.

Nếu `text` là `None` thay vì string, `int(None)` raise `TypeError`, không phải `ValueError`. Chỉ bắt `ValueError` sẽ để traceback xuất hiện, giúp bạn thấy input sai type. Một chương trình muốn chấp nhận `None` phải có quy tắc riêng. Với một file rất lớn, bắt và ghi nhận lỗi từng record giữ được các record hợp lệ khác; bắt toàn bộ file một lần có thể làm dừng sớm. Chọn phạm vi `try` theo đơn vị data bạn muốn xử lý hoặc bỏ qua.

## Lỗi ở một dòng dữ liệu nên được diễn giải thế nào?

Không phải mọi ValueError đều bắt nguồn từ cùng bước. Hãy phân loại lỗi theo ranh giới dữ liệu đang đi qua.

![3 được nhận, three sai định dạng ở int, -3 sai miền sau khi chuyển kiểu thành công.](/images/lessons/python-exceptions.svg)

Với "three", chưa có quantity dạng số để kiểm tra. Với "-3", parser đã làm xong nhiệm vụ nhưng domain không nhận số âm. Thông báo lỗi nên giúp caller biết phải sửa cách viết value hay sửa value đã nhập; bắt Exception rồi trả 0 che mất cả hai thông tin đó.

```python
def parse_quantity(text):
    try:
        quantity = int(text)
    except ValueError as exc:
        raise ValueError("quantity must be an integer") from exc
    if quantity < 0:
        raise ValueError("quantity must be non-negative")
    return quantity

print(parse_quantity("3"))
```

Output là `3`. Text "three" sai ở bước chuyển kiểu; text "-3" chuyển được nhưng vi phạm miền giá trị. Cả hai được báo rõ thay vì trả 0 và làm báo cáo trông như dữ liệu hợp lệ.

### Đặt try đủ hẹp để hiểu lỗi nào được bắt

Nếu bọc cả đọc file, parse, tính toán và ghi kết quả trong `except Exception: return 0`, một lỗi lập trình ở bước tính cũng bị che thành số 0. Hãy chỉ bắt những exception bạn biết cách chuyển thành hành vi có ý nghĩa: yêu cầu nhập lại, thêm ngữ cảnh rồi raise, hoặc dừng tác vụ với thông báo rõ ràng.

`raise ... from exc` giữ mối liên hệ với lỗi gốc. finally phục vụ cleanup, không chứng minh thao tác đã thành công. Khi đọc traceback, tìm dòng trong code của mình gây thao tác lỗi, rồi theo chuỗi lời gọi để hiểu dữ liệu nào dẫn đến đó; đừng chỉ nhìn tên exception cuối cùng.

## Ghi nhớ

- Exception báo operation không thể hoàn thành bình thường; traceback ghi đường gọi và lỗi cuối.
- `try` chứa operation có thể lỗi, `except` bắt đúng type, `else` chạy khi thành công.
- `raise` báo value vi phạm quy tắc; caller quyết định xử lý hay cho lỗi đi tiếp.
- `except` quá rộng có thể che bug; một `try` hẹp làm nguồn lỗi dễ thấy hơn.
- `finally` chạy khi rời cấu trúc để dọn dẹp, dù đường đi thành công hay lỗi.
- `ValueError` của nội dung sai khác `TypeError` của input sai type.

Bài sau đọc text file và dùng `with` để quản lý thời gian file mở. Nếu việc đọc hoặc parse raise exception, bạn sẽ thấy vì sao đóng file đúng lúc quan trọng không kém việc chọn `except` đúng type.
