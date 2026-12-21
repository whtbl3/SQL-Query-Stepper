---
schema_version: 1
title: "Kiểm thử với unittest"
description: "Viết phép kiểm tra cho trường hợp thường và dữ liệu rỗng."
id: python-intermediate-unit-tests
order: 19
status: published
estimated_minutes: 31
time_breakdown:
  reading: 15
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-dataclasses"]
runtime_target: CPython 3.12
---

# Kiểm thử với unittest

Sau mỗi lần sửa code, tự nhìn output và quyết định đúng sai sẽ mất thời gian. Một **unit test** ghi lại input, kết quả mong đợi và phép so sánh để chương trình kiểm tra thay bạn. Test tốt còn nói rõ behavior nào cần giữ khi code thay đổi.

## Điều bạn cần làm được

Bạn cần thiết kế test theo hành vi quan sát được, chọn case có khả năng phát hiện lỗi và giữ các test độc lập về state.

## Kiểm tra một function nhỏ

Khi một test thất bại, `unittest` phân biệt **failure** do assertion sai và **error** do exception ngoài dự kiến. Failure thường cho biết actual khác expected; error có thể là bug khiến test không tới được assertion. Hai tín hiệu dẫn tới cách điều tra khác nhau. Nếu bạn mới đổi implementation, hãy đọc cả traceback của error và tên test trước khi quyết định sửa code hay sửa quy tắc mong đợi.

```python
import unittest

def total(values):
    return sum(values)

class TestTotal(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(total([]), 0)

    def test_multiple_values(self):
        self.assertEqual(total([2, 3]), 5)

suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestTotal)
result = suite.run(unittest.TestResult())
print(result.wasSuccessful())
```

```text
True
```

`TestTotal` gom các test cases. Mỗi method bắt đầu bằng `test_` mô tả một behavior. `assertEqual(actual, expected)` báo lỗi nếu hai value khác nhau. Ở máy cá nhân, cách thông thường để chạy một file test là `python -m unittest`; phần tạo `suite` ở đây chỉ giúp ví dụ có output xác định khi đọc độc lập.

Hai test không chỉ lặp cùng một ví dụ. `[]` kiểm tra value ban đầu của phép cộng; `[2, 3]` kiểm tra việc cộng nhiều element. Nếu function sai ở một trường hợp, tên test cho biết hợp đồng nào bị phá vỡ. Một test chỉ kiểm tra public example chưa bảo vệ được các ranh giới khác.

Test nên quan sát **behavior**, không buộc implementation phải dùng một loop hoặc một tên biến cụ thể. Nhờ vậy, ta có thể refactor mà test vẫn có ý nghĩa. Khi một test thất bại, hãy đọc assertion, input và actual output trước khi sửa code; đừng sửa test chỉ để biến màu đỏ thành xanh.

## Assertion diễn đạt một hợp đồng

Mỗi test nên có một lý do tồn tại. `test_empty` chứng minh total của collection rỗng là 0; `test_multiple_values` chứng minh các value được cộng. Nếu chỉ test `[2, 3]`, implementation sai kiểu “luôn trả 5” vẫn qua. Thêm trường hợp rỗng loại được lỗi ấy, nhưng chưa đủ để chứng minh mọi input. Ta chọn trường hợp đại diện cho những quy tắc khác nhau: zero elements, một element, nhiều elements, value âm nếu quy tắc cho phép, và input không hợp lệ nếu function cần từ chối. Test không chứng minh chương trình không còn lỗi; nó làm các lời hứa quan trọng có thể kiểm tra lặp lại.

`assertEqual(actual, expected)` so value mà function trả. Nếu bạn lỡ viết function chỉ `print(sum(values))`, màn hình có thể hiện số đúng nhưng function trả `None`, và assertion sẽ thất bại. Đây là lý do code xử lý thường trả data, còn bước giao diện quyết định in. `assertRaises` dùng khi hành vi mong đợi là exception; test cần kiểm tra đúng type thay vì chấp nhận mọi lỗi. Ví dụ một function từ chối score âm nên raise `ValueError`, không phải `NameError` do viết sai variable. Tên test nên nói trường hợp và behavior, giúp người sửa hiểu lý do khi nó đỏ.

## Test chạy độc lập

Một test không nên phụ thuộc test khác chạy trước hay sau. Nếu test đầu thay một list chung rồi test sau đọc nó, kết quả có thể đổi theo thứ tự chạy và che lỗi thật. `setUp()` có thể tạo data mới trước mỗi test method; với function thuần như `total`, chỉ cần tạo input ngay trong test. Dùng value nhỏ và expected output tính tay được để test chính nó không trở thành một chương trình phức tạp. Khi một test thất bại, đọc input, expected và actual trước khi sửa implementation; đôi khi chính expected đã diễn đạt sai quy tắc.

Bộ test ví dụ dùng `suite.run(unittest.TestResult())` để tạo output `True` gọn trong bài. Trong project, `python -m unittest` tìm và chạy test theo cấu hình của `unittest`. Nếu bạn cố ý đổi `total` thành function trả số lượng element thay vì tổng, `test_empty` vẫn qua vì cả hai cho 0, nhưng `test_multiple_values` thất bại vì actual là 2 còn expected là 5. Kết quả ấy chỉ rõ một test biên không đủ; các test khác nhau cần bảo vệ các phần khác nhau của behavior.
## Biến thể: kiểm tra exception mong đợi

Khi function phải từ chối input sai, test cần khẳng định đúng loại lỗi, không chỉ “có lỗi nào đó”:

```python
import unittest

def score(value):
    if value < 0:
        raise ValueError("negative score")
    return value

class TestScore(unittest.TestCase):
    def test_negative(self):
        with self.assertRaises(ValueError):
            score(-1)

result = unittest.TestResult()
TestScore("test_negative").run(result)
print(result.wasSuccessful())
```

```text
True
```

`assertRaises(ValueError)` chỉ qua khi đúng exception được nêu xuất hiện trong block. Nếu function không raise, test failure; nếu nó raise `NameError`, test error. Nhờ vậy test bảo vệ đúng policy từ chối score âm.

## Ba cách test có thể đánh lừa bạn

**Expected value sai.** Framework báo failure, nhưng cần đọc lại cả requirement lẫn test:

```python
import unittest

class TestMath(unittest.TestCase):
    def test_double(self):
        self.assertEqual(4 * 2, 9)

result = unittest.TestResult()
TestMath("test_double").run(result)
print(len(result.failures), len(result.errors))
```

```text
1 0
```

Phép tính đúng là 8 nên sửa expected thành 8. Đừng sửa implementation để đáp ứng một expected sai. Failure nghĩa assertion không đúng, không tự chứng minh bên nào sai.

**Exception trước khi tới assertion.** Đây là error, khác failure:

```python
import unittest

class TestMath(unittest.TestCase):
    def test_missing(self):
        value = {}["score"]
        self.assertEqual(value, 0)

result = unittest.TestResult()
TestMath("test_missing").run(result)
print(len(result.failures), len(result.errors))
```

```text
0 1
```

`KeyError` xảy ra trước `assertEqual`. Sửa đường chuẩn bị input hoặc behavior của function, rồi chạy lại để assertion thực sự được tới. Tên test và traceback giúp xác định bước hỏng.

**Chia sẻ mutable state giữa tests.** Nếu test đầu sửa list chung, test sau có thể lệch theo thứ tự chạy. Cách sửa là tạo list mới trong từng test hoặc trong `setUp`, nơi `unittest` gọi trước mỗi test method:

```python
import unittest

class TestList(unittest.TestCase):
    def setUp(self):
        self.items = []

    def test_add(self):
        self.items.append("A")
        self.assertEqual(self.items, ["A"])

    def test_empty(self):
        self.assertEqual(self.items, [])

result = unittest.TestResult()
unittest.defaultTestLoader.loadTestsFromTestCase(TestList).run(result)
print(result.wasSuccessful())
```

```text
True
```

Mỗi test nhận `self.items` mới, nên không phải đoán test nào chạy trước. Đây là phiên bản **đã sửa** của lỗi chia sẻ list; nếu đặt list ở class và dùng chung, sự độc lập sẽ mất.

## Trường hợp biên

Một test cho list rỗng có thể qua dù implementation sai với nhiều element, như function trả `len(values)` thay tổng. Thêm case có nhiều value, số âm nếu hợp lệ, và các nhánh lỗi đã nêu. Test nên kiểm tra return value hoặc exception có ý nghĩa, không kiểm tra tên biến nội bộ. `unittest` báo failure khi assertion sai, error khi exception không dự kiến thoát ra; cả hai đều cần xem traceback và input trước khi sửa. Một test chạy đúng hôm nay không chứng minh mọi input đúng, nhưng nó giữ một lời hứa cụ thể qua các lần chỉnh code.

## Một test cho mỗi lời hứa của function

```python
import unittest

def fee(total):
    if total < 0:
        raise ValueError("negative total")
    return 0 if total >= 100 else 10

class FeeTests(unittest.TestCase):
    def test_threshold_is_included(self):
        self.assertEqual(fee(100), 0)

    def test_negative_total_is_rejected(self):
        with self.assertRaises(ValueError):
            fee(-1)
```

Chạy bằng test discovery hoặc unittest runner. Test đầu bắt lỗi >= bị đổi thành >; test sau kiểm tra contract từ chối tổng âm. Chúng không cần biết function dùng if hay một biểu thức điều kiện.

### Expected không được phụ thuộc implementation cần kiểm tra

Nếu expected được tính bằng chính fee hoặc chép lại toàn bộ công thức của fee, test có thể lặp cùng lỗi. Hãy lấy ví dụ từ quy tắc nghiệp vụ và tự tính kết quả mong đợi.

Mỗi test nên tạo dữ liệu riêng nếu code có thể sửa state. Một test chỉ pass khi test khác chạy trước là dấu hiệu thiếu độc lập. Với lỗi state dùng chung, thêm một test gọi operation hai lần với hai object khác nhau thường hữu ích hơn việc tăng số lượng input chỉ cho một lần gọi.

Test xanh xác nhận các hành vi đã kiểm tra, không chứng minh mọi đầu vào đều đúng. Khi phát hiện bug mới, chọn một case nhỏ tái hiện đúng bug để bổ sung bằng chứng có ích.

## Tóm tắt

- Unit test ghi input, expected value và assertion cho một behavior.
- `assertEqual` kiểm tra value; `assertRaises` kiểm tra đúng exception dự kiến.
- Failure là assertion sai; error là exception ngoài dự kiến.
- Mỗi test nên có data riêng, không phụ thuộc thứ tự chạy.
- Chọn ca rỗng, thường và boundary vì chúng bảo vệ các rule khác nhau.

Bài tiếp theo dùng `argparse` để đưa input vào chương trình từ command line mà vẫn giữ logic chính dễ test.
