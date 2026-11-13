---
schema_version: 1
title: "Kiểm thử với unittest"
description: "Viết phép kiểm tra cho trường hợp thường và dữ liệu rỗng."
id: python-intermediate-unit-tests
order: 14
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-inheritance"]
runtime_target: CPython 3.12
---

# Kiểm thử với unittest

## Không muốn kiểm tra bằng mắt sau mỗi lần sửa

Ở Basic, bạn chạy hàm với dữ liệu nhỏ rồi tự nhìn kết quả. Khi có nhiều hàm và nhiều trường hợp, thao tác ấy dễ bị bỏ sót. Ta muốn ghi lại điều đã kỳ vọng để máy thực hiện đối chiếu mỗi lần cần.

`unittest` là thư viện kiểm thử có sẵn của Python. Một **test case** mô tả tình huống đầu vào và điều phải đúng. `assertEqual` so kết quả thật với kết quả mong đợi và ghi nhận thất bại nếu chúng khác nhau. Đây là phương thức kiểm thử, không phải câu lệnh `assert` dùng làm kiểm tra dữ liệu đầu vào cho ứng dụng.

```text
Chuẩn bị dữ liệu nhỏ
        ↓
Gọi phần chương trình cần kiểm tra
        ↓
So kết quả thật với kết quả mong đợi
        ├─ khớp → test đạt
        └─ khác → test thất bại, xem chênh lệch
```

Lớp kiểm thử kế thừa `unittest.TestCase`. Những phương thức có tên bắt đầu bằng `test_` được cơ chế khám phá kiểm thử tìm đến. Mỗi tên nên nói về hành vi, như `test_empty`, để khi có lỗi bạn biết tình huống nào bị phá vỡ.

Ví dụ dùng `sum` chỉ để giữ phần giới thiệu thư viện thật nhỏ. Trong dự án, ta sẽ đưa hàm của mình vào vị trí thao tác cần kiểm tra, thay vì viết bộ test cho các hàm chuẩn đã có chỉ để tăng số lượng test.

## Theo dõi một lần chạy

```python
import unittest
class TestTotal(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(sum([]), 0)
    def test_two_items(self):
        self.assertEqual(sum([2, 3]), 5)
suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestTotal)
print(suite.run(unittest.TestResult()).wasSuccessful())
```

```text
True
```

Suite trong ví dụ gom hai kiểm tra. Một phép kiểm tra xác nhận điểm bắt đầu là 0, phép kia xác nhận tổng hai mục. Nếu chỉ phép thứ nhất sai, lỗi báo cho biết nên xem đường đi với giỏ rỗng.

## Test của một hàm do mình viết

Đưa hàm nhỏ của chương trình vào test giúp phần kiểm thử gắn với hành vi cần bảo vệ. Ở đây quy tắc giảm 10 bắt đầu đúng tại 100. Hai test giữ hai phía sát nhau của ranh giới để bắt lỗi chọn nhầm phép so sánh.

```python
import unittest

def due(subtotal):
    if subtotal >= 100:
        return subtotal - 10
    return subtotal

class TestDue(unittest.TestCase):
    def test_below_threshold(self):
        self.assertEqual(due(99), 99)

    def test_at_threshold(self):
        self.assertEqual(due(100), 90)

suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestDue)
result = suite.run(unittest.TestResult())
print(result.testsRun, result.wasSuccessful())
```

```text
2 True
```

Hai test được chạy và cùng đạt. Nếu vô tình đổi `>=` thành `>`, test đúng ngưỡng sẽ thất bại trong khi test dưới ngưỡng vẫn đạt. Bộ test nhỏ này giúp biết quy tắc nào bị thay đổi, dù chưa bao phủ mọi yêu cầu có thể thêm vào hàm.

## Đọc kết quả kiểm thử để tìm đúng vấn đề

Đoạn minh họa tạo một suite, chạy nó rồi in `wasSuccessful()`. Một suite là nhóm các test được chọn để chạy. Trong dự án trên máy, cách thường dùng là lưu tệp `test_*.py` và chạy `python -m unittest -v` để xem tên từng test cùng thông báo chi tiết.

Một assertion không khớp là failure, cho biết kết quả không đúng kỳ vọng. Một ngoại lệ chưa dự kiến trong lúc chạy test là error, cho biết test hoặc phần được kiểm tra không hoàn tất bình thường. Hai tình huống đều cần xem nhưng thường dẫn bạn đến những nguyên nhân khác nhau.

## Chọn test theo hành vi, không theo từng dòng mã

Với báo cáo có giảm giá, các trường hợp hữu ích là đơn rỗng, dưới ngưỡng, đúng ngưỡng và trên ngưỡng. Chúng đại diện cho quy tắc người dùng quan tâm. Một test chép lại nguyên công thức của hàm để tính “kết quả mong đợi” có thể lặp đúng lỗi của hàm.

Các test nên độc lập, không dựa vào thứ tự chạy hay tệp còn sót từ lần trước. Khi cần tệp, dùng dữ liệu mẫu nhỏ và thư mục tạm. Khi chỉ kiểm tra phép tính, truyền trực tiếp dữ liệu để tránh kéo thêm lỗi môi trường vào phép thử.

Test đạt không chứng minh chương trình đúng mọi tình huống. Nó cho biết những hành vi đã ghi thành test vẫn giữ được. Khi tìm được một lỗi thực tế, bổ sung trường hợp thể hiện lỗi ấy giúp tránh tái diễn.

Sau khi tính toán đã có kiểm tra, chúng ta cần cách cho người dùng chọn tệp đầu vào và đầu ra mà không sửa mã nguồn. `argparse` giải quyết giao diện dòng lệnh đó.
