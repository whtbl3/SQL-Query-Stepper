---
schema_version: 1
title: "Phép so sánh và Boolean"
description: "Đọc kết quả so sánh và nhận ra trường hợp đúng tại ngưỡng."
id: python-basic-comparisons
order: 11
status: published
estimated_minutes: 30
time_breakdown:
  reading: 14
  practice: 12
  quiz: 4
prerequisites: ["python-basic-dicts-sets"]
runtime_target: CPython 3.12
---

# Phép so sánh và Boolean

Một **comparison** hỏi về quan hệ giữa hai value và trả về `bool`: `True` hoặc `False`. `==` hỏi hai value có bằng nhau không; `!=` hỏi chúng có khác nhau không. Đừng nhầm `==` với dấu assignment `=`.

```python
score = 15
print(score == 15)
print(score != 15)
```

```text
True
False
```

Với numbers, các dấu `<`, `<=`, `>` và `>=` kiểm tra thứ tự. Chỉ thêm dấu `=` có thể đổi kết quả ngay tại **boundary**:

```python
score = 15
print(score > 15)
print(score >= 15)
```

```text
False
True
```

`score > 15` loại chính value `15`; `score >= 15` nhận nó. Khi viết một comparison, hãy thử value đúng ở ranh giới trước khi thử các value ở xa hơn. Cách này phát hiện lỗi dùng nhầm `>` và `>=` rất nhanh.

## Điều bạn cần làm được

Bạn cần đọc một phép so sánh như câu hỏi có kết quả Boolean và kiểm tra đúng các giá trị ngay sát ngưỡng.

## Equality và identity trả lời hai câu hỏi

`==` so sánh value theo quy tắc của các object liên quan. Hai list riêng `['a']` và `['a']` có nội dung bằng nhau, nên `==` cho `True`. `is` hỏi hai expression có tham chiếu đúng **cùng một object** không. Hai list vừa tạo riêng không phải cùng object, nên `is` cho `False`. Khi so sánh data, dùng `==`; chỉ dùng `is` khi identity thật sự là điều cần hỏi. Với value đặc biệt `None`, cách viết quen thuộc là `value is None`.

`!=` là “khác nhau”. Các comparison `<`, `<=`, `>` và `>=` kiểm tra thứ tự. Hãy đọc dấu `=` đi kèm như phần chấp nhận boundary. Với một điều kiện “từ 15 trở lên”, `>= 15` phải nhận chính 15. Kiểm tra 14 và 16 thôi chưa đủ vì cả `> 15` và `>= 15` đều cho cùng kết quả với hai value ấy. Một boundary test có thể phát hiện một ký tự bị thiếu.

## Type ảnh hưởng tới comparison

Number có thể được so sánh về giá trị số học, nhưng string được so sánh theo thứ tự ký tự. `"10" < "2"` là `True` vì ký tự đầu `1` đứng trước `2`, không phải vì mười nhỏ hơn hai. Nếu text thực chất biểu diễn number và bạn muốn so sánh số, hãy chuyển type trước. So sánh thứ tự giữa string và integer, như `"10" < 2`, báo `TypeError`; Python không tự đoán một cách chuyển đổi.

`True` và `False` là Boolean values được comparison trả về. Chúng có thể được gán cho name rồi dùng trong `if` ở bài tiếp theo. `print(score >= 15)` hiển thị truth value, còn `score >= 15` tự nó là một expression tạo object thuộc `bool`. Phân biệt expression với dòng output giúp bạn tái sử dụng kết quả thay vì chỉ in ra.

## Value và truth value

Kết quả comparison là Boolean object. `True` và `False` có chữ đầu viết hoa và không có dấu nháy. `"True"` chỉ là string chứa bốn ký tự; nó không phải kết quả Boolean của comparison.

Bài thực hành hỏi score có đạt ít nhất `15` không. Trước khi chạy, hãy dự đoán ba trường hợp: `14`, `15` và `16`. Nếu hiểu đúng chữ “ít nhất”, bạn sẽ chọn `>=` và nhận `False`, `True`, `True` theo thứ tự ấy.

## Nhiều điều kiện trong một expression

Python cho phép comparison dạng chuỗi như `10 <= score < 20`: nó hỏi score có ở từ 10 đến dưới 20 không. Cách viết ấy tương ứng với hai boundary cần kiểm tra. Hãy thử 9, 10, 19 và 20; đừng chỉ thử một value ở giữa. Khi expression có nhiều mốc, viết rõ từng mốc ra giấy trước khi chạy để không đổi nhầm dấu `<` thành `<=`.

Dùng chính boundary để đối chiếu: `10 <= score < 20` cho `False` với 9, `True` với 10 và 19, rồi `False` với 20. Value 10 được nhận vì có `<=`; value 20 bị loại vì chỉ có `<`. Một expression ngắn có thể chứa hai quyết định về boundary khác nhau, nên cần kiểm tra cả hai đầu khoảng. Nếu score là string `"10"`, hãy chuyển thành number trước phép so sánh chuỗi này; Python không tự đổi nó thành 10, và việc dùng text sẽ không cho phép so sánh với integer.
## Ba lỗi ở phép so sánh

**Dùng `=` khi muốn kiểm tra bằng nhau.** Trong một expression, assignment và comparison không thay thế nhau:

```python
score = 15
if score = 15:
    print("ready")
```

```text
SyntaxError: invalid syntax
```

Sửa thành `if score == 15:`. Dấu `=` gắn name với value; `==` tạo Boolean. Việc hai dấu trông gần giống không làm chúng có cùng vai trò.

**So sánh thứ tự giữa string và number.** Python không tự đoán nên đổi phía nào:

```python
score = "15"
print(score >= 10)
```

```text
TypeError: '>=' not supported between instances of 'str' and 'int'
```

Nếu `score` đến từ input text nhưng mang nghĩa số, chuyển bằng `int(score)` trước phép so sánh. Nếu input có thể không phải số, phần chuyển type cũng cần đường xử lý lỗi.

**So sánh hai string số như số.** Code chạy nhưng kết luận theo ký tự, không theo số học:

```python
print("10" < "2")
print(10 < 2)
```

```text
True
False
```

Sửa bằng conversion nếu muốn so sánh số. String `"10"` bắt đầu bằng ký tự `1`, đứng trước `2`, nên phép so sánh string cho `True`. Đây là lỗi logic không có traceback.

## Trường hợp biên

Để kiểm tra “ít nhất 15”, thử `14`, `15`, `16`; chính `15` phân biệt `>` với `>=`. `None` không có thứ tự số học với integer; nếu value có thể vắng mặt, kiểm tra `value is None` trước. Với list, `==` xét nội dung từng element, còn `is` xét hai name có cùng object không. Boolean `True` không phải string `"True"`; thêm dấu nháy đổi type và có thể khiến nhánh `if` xử lý khác ý. Chained comparison như `10 <= score < 20` cần kiểm tra cả hai boundary `10` và `20`.

## Điều kiện miễn phí giao hàng

```python
total = 100
free_shipping = total >= 100
print(free_shipping)
print(total == 100)
```

Hai dòng đều in True, nhưng hỏi hai điều khác nhau. Với total = 120, điều kiện đầu vẫn True còn điều kiện thứ hai False. >= mô tả một khoảng, == mô tả bằng đúng một giá trị.

### Dùng ba giá trị để kiểm tra một ngưỡng

Với quy tắc “từ 100 trở lên”, thử 99, 100 và 101. Nếu viết > 100, chỉ giá trị ở ranh giới cho thấy lỗi. Cách kiểm tra hai phía và đúng tại ngưỡng sẽ được dùng lại trong if, vòng lặp và unit tests.

`=` là phép gán, `==` là phép so sánh. Với string, so sánh bằng còn phụ thuộc từng ký tự: "ready" khác "Ready" và khác "ready ". Nếu cần bỏ qua hoa thường hoặc khoảng trắng, đó là một bước chuẩn hóa có chủ ý trước khi so.

Một Boolean nên được đặt tên theo điều nó khẳng định, chẳng hạn free_shipping hoặc is_valid. Khi đọc lại, bạn cần biết True đang xác nhận điều gì, thay vì chỉ thấy một name chung như result.

## Tóm tắt

- `==` hỏi value bằng nhau; `=` dùng để gán name.
- `is` hỏi identity, không thay thế `==` khi so data.
- `>=` và `<=` nhận đúng boundary; thử value tại ngưỡng.
- Chuyển text số sang number trước khi so thứ tự số học.
- Comparison trả Boolean `True` hoặc `False`, không phải string.

Bài tiếp theo dùng các Boolean ấy để chọn nhánh `if`, `elif` hoặc `else`.
