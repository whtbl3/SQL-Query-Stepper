---
schema_version: 1
title: "List comprehension"
description: "Viết lại vòng lọc đơn giản thành comprehension."
id: python-intermediate-comprehensions
order: 3
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-defaults"]
runtime_target: CPython 3.12
---

# List comprehension

## Khi vòng lặp chỉ đang tạo một danh sách mới

Bạn có danh sách điểm và muốn giữ các điểm đạt từ 15. Cách quen thuộc là tạo danh sách rỗng, duyệt từng điểm, kiểm tra điều kiện rồi thêm điểm đạt vào kết quả. Cách ấy hoàn toàn đúng và làm rõ từng bước.

Khi mục đích của cả đoạn chỉ là tạo danh sách theo một quy tắc, Python cho phép viết **list comprehension**. Cú pháp gom phần giá trị cần tạo, nguồn cần duyệt và điều kiện giữ lại vào một biểu thức. Nó vẫn cần được đọc theo luồng dữ liệu, không phải đọc máy móc từ ký tự đầu tiên.

```text
scores
  ↓ lấy từng score
score >= 15?
  ├─ sai → bỏ qua
  └─ đúng → đưa score vào danh sách mới
```

Trong `[score for score in scores if score >= 15]`, hãy bắt đầu ở `for score in scores`, đi đến `if`, rồi quay lại biểu thức đầu. Nếu muốn kết quả là điểm cộng thưởng, phần đầu có thể là `score + 5` trong khi điều kiện vẫn xét điểm ban đầu.

Dấu ngoặc vuông cho biết kết quả được xây thành danh sách ngay. Đây không phải chỉ là một cách hiển thị ngắn của dữ liệu gốc; nó tạo một đối tượng danh sách khác và duyệt nguồn để thu các mục.

## Theo dõi một lần chạy

```python
scores = [14, 15, 21]
passed = [score for score in scores if score >= 15]
print(passed)
```

```text
[15, 21]
```

Với 14, điều kiện sai nên không thêm. Với 15 và 21, điều kiện đúng nên biểu thức đầu đưa chính score vào list mới. List gốc vẫn có đủ ba điểm.

## Biểu thức đầu quyết định giá trị được đưa vào

Điều kiện giữ một mục và cách biến đổi mục đó là hai bước khác nhau. Ở đây ta vẫn giữ người đạt từ 15 nhưng kết quả là điểm đã cộng thưởng. List nguồn được in thêm để thấy nó không bị gán lại qua phép cộng này.

```python
scores = [14, 15, 21]
awarded = [score + 5 for score in scores if score >= 15]
print(scores)
print(awarded)
```

```text
[14, 15, 21]
[20, 26]
```

Điểm 14 bị loại trước khi biểu thức kết quả được dùng cho nó. Hai điểm còn lại thành 20 và 26. Việc viết `score + 5` không sửa số nguyên cũ. Với dữ liệu có thể thay đổi tại chỗ, cần xem biểu thức có thực hiện thao tác sửa hay không.

## Kết quả mới không có nghĩa là mọi mục đều được sao chép

Comprehension tạo danh sách ngoài mới. Nếu biểu thức đầu chỉ lấy lại một đối tượng có thể sửa, kết quả vẫn có thể chứa tham chiếu đến đối tượng gốc. Trong ví dụ số nguyên, điều này không gây vấn đề sửa tại chỗ. Với các dòng là dictionary, bạn phải quyết định muốn dùng chung hay sao chép từng dòng.

Tên biến duyệt của comprehension trong Python 3 không rò ra phạm vi ngoài. Điều đó giúp biểu thức xây danh sách không vô tình thay tên vòng lặp ở xung quanh. Tuy nhiên, việc gọi một hàm có tác dụng phụ trong phần biểu thức vẫn có thể làm thay đổi trạng thái khác.

## Ngắn hơn có luôn dễ đọc hơn không?

Nếu thân xử lý gồm ghi log, xử lý lỗi và nhiều quyết định, một vòng `for` thông thường có thể rõ ràng hơn. Không nên dùng comprehension chỉ để gọi `print` nhiều lần, vì khi đó bạn đang tạo một danh sách các kết quả `None` mà không cần đến nó.

Ngoài list comprehension, Python có set comprehension và dict comprehension để xây tập hợp hoặc ánh xạ. Việc chọn dạng nào vẫn phụ thuộc đầu ra cần giữ thứ tự, loại trùng hay gắn khóa với giá trị. Chúng không thay thế việc xác định yêu cầu dữ liệu.

Ở Advanced, generator expression sẽ cho phép mô tả quá trình tạo từng mục mà chưa xây toàn bộ danh sách. Hiện tại hãy dùng comprehension khi một phép biến đổi và một điều kiện ngắn đã diễn đạt trọn nhu cầu. Khi cần dừng lại để giải mã một dòng quá dài, tách nó ra thường là lựa chọn tốt hơn.
