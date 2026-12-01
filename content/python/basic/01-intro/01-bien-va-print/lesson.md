---
schema_version: 1
title: "Names, values và objects"
description: "Đặt name cho object, rồi xem phép gán và print hoạt động ra sao."
id: python-basic-variables
order: 3
status: published
estimated_minutes: 35
time_breakdown:
  reading: 19
  practice: 12
  quiz: 4
prerequisites: ["python-basic-core-types"]
runtime_target: CPython 3.12
---

# Names, values và objects

Bài trước đã giới thiệu các object có type khác nhau. Nhưng nếu chỉ viết một value rồi bỏ đó, những dòng code sau sẽ không biết nhắc lại nó bằng cách nào. Ta đặt **name** cho object bằng dấu `=`:

Giả sử bạn muốn hiển thị cùng một điểm số ở vài chỗ trong chương trình. Viết lại số `12` ở mỗi chỗ có vẻ nhanh, nhưng khi điểm đổi, bạn phải tìm mọi chỗ để sửa. Một name cho phép các dòng sau nói đến value hiện tại bằng cùng một cách viết. Điều cần hiểu là Python gắn name với object như thế nào, nhất là khi name ấy được gán lần nữa.

## Điều bạn cần làm được

Bạn cần lần theo name đang tham chiếu object nào sau mỗi phép gán và phân biệt việc tính ra value với việc in value ấy.

## Mô hình một mũi tên

Hãy hình dung mỗi name như một mũi tên hướng tới một object. Object có value và type; name chỉ là cách tìm object ấy. Một phép gán tạo hoặc đổi hướng mũi tên, chứ không đóng dấu type lên name mãi mãi:

```text
score ──→ 12 (int)
score = 15
score ──→ 15 (int)       12 → separate object
```

Trong sơ đồ, dòng ở giữa là instruction được chạy. Sau nó, Python dùng name `score` để tìm `15`. Sơ đồ không khẳng định object `12` bị sửa thành `15`. Với number không thay đổi được tại chỗ, việc tính toán cho ra một object kết quả rồi name có thể tham chiếu object đó.

```python
score = 12
print(score)
```

```text
12
```

Đọc dòng đầu từ phải sang trái: Python tạo hoặc lấy object `12`, rồi gắn name `score` với object ấy. Dấu `=` ở đây là **assignment**, không phải phép so sánh. `print(score)` tìm object mà `score` đang tham chiếu rồi hiển thị value của nó.

Cú pháp tổng quát là `name = expression`. Bên trái là name bạn muốn dùng; bên phải là một value hoặc expression mà Python phải đánh giá trước. `score = 12` gắn một name với integer object. `next_score = score + 1` trước tiên đọc `score`, cộng 1, rồi mới gắn `next_score` với kết quả. Bạn không thể đảo hai vế mà giữ nguyên nghĩa của phép gán.

## Assignment diễn ra theo thứ tự nào?

Ở phép gán `new_score = score + 3`, Python đánh giá expression bên phải trước. Nó tìm object mà `score` đang tham chiếu, thực hiện phép cộng, rồi gắn name `new_score` với kết quả. Nếu `score` chưa từng được gán, Python dừng ở bước đọc name và báo `NameError`; name bên trái chưa kịp nhận value. Cách đọc từ phải sang trái này cũng giải thích `score = score + 1`: bên phải dùng value cũ, bên trái nhận value mới.

## Hai name có thể cùng tham chiếu một object

Theo dõi mũi tên sau từng instruction. Các ô số biểu diễn object được tham chiếu, không phải những chiếc hộp mang tên biến.

![score và previous cùng trỏ 12; gán score bằng 15 chỉ chuyển riêng mũi tên score.](/images/lessons/python-rebinding.svg)

Ở bước 2 chưa có bản sao số được yêu cầu bởi previous = score; hai name cùng tham chiếu giá trị đang có. Sang bước 3, previous không đổi theo score vì phép gán trước đó không tạo một công thức tự cập nhật. Hãy so hình với hai dòng print để tự dự đoán 12 rồi 15.

```python
score = 12
previous = score
score = 15
print(previous)
print(score)
```

```text
12
15
```

Sau `previous = score`, hai name cùng tham chiếu value `12`. Dòng `score = 15` gắn lại riêng `score` với object mới; nó không đi tìm và sửa mọi name từng tham chiếu object cũ. Quá trình gắn lại name như vậy gọi là **rebinding**.

| Sau dòng | `score` trỏ tới | `previous` trỏ tới |
| --- | ---: | ---: |
| `score = 12` | `12` | chưa tồn tại |
| `previous = score` | `12` | `12` |
| `score = 15` | `15` | `12` |

Bảng cho thấy Python đi từng dòng từ trên xuống. `previous = score` đọc object của `score` tại *thời điểm ấy*. Nó không tạo một công thức tự cập nhật theo `score`. Vì vậy, hai dòng `print()` cuối đọc hai object khác nhau.

Với những object mutable như list, câu chuyện còn một bước nữa: gắn lại name khác với sửa chính object đang được chia sẻ. Ta sẽ thử điều đó khi học list copying. Lúc này, hãy theo dõi name nào trỏ tới object nào sau từng dòng, thay vì xem name như một chiếc hộp chứa value.

## Hai biến thể để nhìn rõ phép gán

Trong biến thể thứ nhất, name được tính lại bằng chính value cũ của nó. Python đọc vế phải trước, nên dòng cuối cho kết quả mới:

```python
level = 2
level = level + 1
print(level)
```

```text
3
```

Không có phép toán bí mật nào mang nghĩa “tăng name”. Vế phải `level + 1` cho integer 3; vế trái gắn `level` với object kết quả. Biến thể thứ hai cho thấy name có thể chuyển sang object khác type:

```python
status = 2
print(type(status))
status = "ready"
print(type(status))
```

```text
<class 'int'>
<class 'str'>
```

Python cho phép điều này vì type thuộc về từng object. Tuy nhiên, đừng đổi nghĩa của một name giữa chừng nếu người đọc sẽ nhầm `status` là number ở mọi dòng. Khi dạy hoặc đọc code, hãy luôn hỏi *name đang trỏ tới object nào ở dòng này?*

Với list mutable, hai name có thể cùng thấy một thay đổi bên trong object. Điều đó khác với chuyển mũi tên của một name sang object khác. Bài list copying sẽ kiểm tra hai hành động này bằng code; ở đây, các ví dụ chỉ dùng number và string để tập trung vào rebinding.

## Cách đọc `print()`

`print()` nhận một hay nhiều argument và hiển thị chúng. `print(score)` đọc value qua name; `print("score")` hiển thị chính chữ `score`. Dấu nháy vì thế làm thay đổi điều Python tra cứu. `print(score, previous)` đưa hai value ra cùng một dòng và mặc định ngăn chúng bằng một khoảng trắng. Lời gọi `print()` không thay đổi object được in.

```python
score = 12
print(score)
print("score")
print("Score:", score)
```

```text
12
score
Score: 12
```

Dòng giữa in literal string. Dòng cuối nhận hai arguments; `print()` chèn một khoảng trắng giữa chúng. Vì cả hai dòng đầu có thể trông giống nhau khi value là text, hãy nhìn dấu nháy trong source thay vì chỉ nhìn màn hình.

## Ba lỗi hay gặp

Bạn gọi một name trước khi gắn nó với object:

```python
print(ticket_count)
```

```text
NameError: name 'ticket_count' is not defined
```

`print()` cần đọc `ticket_count` ngay lúc đó, nhưng name chưa tồn tại. Sửa bằng `ticket_count = 12` ở dòng trước rồi mới `print(ticket_count)`. Nếu name tồn tại nhưng bạn viết sai chính tả, Python cũng không tự đoán name nào bạn định dùng.

Bạn đặt literal ở bên trái dấu gán:

```python
12 = score
```

```text
SyntaxError: cannot assign to literal here. Maybe you meant '==' instead of '='?
```

Phép gán cần một name hợp lệ ở bên trái; integer literal `12` không thể nhận tham chiếu mới. Viết `score = 12`. Đọc vế phải trước là quy tắc đánh giá, không phải lời khuyên đổi vị trí của hai vế trong source.

Bạn cộng hai object không hỗ trợ phép cộng với nhau:

```python
score = 12
score = score + "3"
```

```text
TypeError: unsupported operand type(s) for +: 'int' and 'str'
```

`score` đang trỏ tới `int`, còn `"3"` là `str`. Python không âm thầm đổi chữ số trong string thành number. Nếu muốn cộng ba điểm, sửa thành `score = score + 3`. Nếu muốn ghép text, bạn sẽ học cách tạo string phù hợp ở bài sau. Lỗi này cho thấy type thuộc về object đang được đọc, không phải vẻ ngoài của ký tự.

## Trường hợp biên khi gán lại

Name có thể trỏ tới `0`, empty string `""` hoặc `None`. Cả ba đều là object hợp lệ; gán một trong chúng không xóa name. Nếu sau đó bạn dùng name trong một operation, type của object hiện tại vẫn quyết định kết quả. Một name cũ như `previous` chỉ giữ tham chiếu tới object tại lúc gán; nó không tự tính lại khi name khác đổi.

## Đặt name để người đọc hiểu

Python phân biệt `score` với `Score`. Name thường dùng chữ thường và dấu gạch dưới, chẳng hạn `final_score`. Chọn name mô tả đúng value giúp bạn đọc lại code mà không phải đoán. Trong bài thực hành, bạn sẽ giữ điểm cũ, tính điểm mới rồi in cả hai; việc theo dõi hai name sẽ cho thấy phép gán nào tạo value mới.

## Giữ giá cũ rồi tính giá mới

```python
price = 100
old_price = price
price = price - 10
print(old_price, price)
```

Output là `100 90`. Sau dòng thứ hai, hai name đều tham chiếu giá trị 100. Dòng thứ ba đọc giá cũ, tính 90, rồi gắn lại riêng price. Nó không phải một lệnh sửa mọi name từng đọc price.

Nếu thêm `difference = old_price - price`, difference là 10 tại thời điểm phép gán chạy. Đổi price một lần nữa không tự cập nhật difference. Python đang thực thi các instruction theo thứ tự, không tạo một bảng tính với công thức tự tính lại giữa các ô.

### Theo dõi bằng bảng trước khi chạy

Viết ba cột: dòng vừa chạy, old_price, price. Điền sau từng phép gán rồi mới xem output. Nếu hai phép gán bị đảo thứ tự, hãy làm lại bảng; đừng dùng kết quả thuộc lòng từ phiên bản trước.

Đây là kỹ năng quan trọng hơn tên gọi “biến”: khi chương trình dài, bạn phải biết value nào được đọc ở đúng thời điểm đó. Với object mutable ở bài list, ta sẽ thêm một loại thay đổi khác là sửa nội dung object mà nhiều name cùng tham chiếu.

## Mang theo sang bài sau

- Cú pháp `name = expression` đánh giá vế phải trước rồi gắn name bên trái với object kết quả.
- Hai name có thể tham chiếu cùng object; gán lại một name không tự gán lại name kia.
- Type thuộc về object, nên một name có thể trỏ tới object khác type sau khi được gán lại.
- `print(name)` đọc object qua name; `print("name")` in string literal.
- `NameError`, `SyntaxError` và `TypeError` chỉ ra ba kiểu nhầm khác nhau: name, cú pháp và operation.

Bài kế tiếp đưa các dòng này vào một script chạy từ đầu đến cuối. Khi đó, thứ tự các phép gán và dòng `print()` sẽ trở nên dễ nhìn hơn trong một file thật.
