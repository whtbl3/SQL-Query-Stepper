---
schema_version: 1
title: "Chuỗi và f-string"
description: "Làm sạch chữ ở hai đầu chuỗi và chèn giá trị vào thông báo."
id: python-basic-strings
order: 5
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-numbers"]
runtime_target: CPython 3.12
---

# Chuỗi và f-string

## Máy tính cần phân biệt chữ với tên biến

Một số 15 có thể tham gia phép cộng. Một tên người như An cần được giữ như văn bản. Trong Python, ta đặt văn bản trong dấu nháy, chẳng hạn `"An"`, để biểu thị một **chuỗi**, có kiểu `str`. Nếu bỏ dấu nháy và viết `An`, Python sẽ hiểu đó là tên cần tìm, giống như tên `score` ở bài trước.

Bạn có thể dùng dấu nháy đơn hoặc kép, miễn dấu mở và đóng khớp nhau. Hai cách ấy không tạo hai loại chuỗi khác nhau. Chọn cách giúp nội dung dễ đọc, nhất là khi bên trong có dấu nháy.

Trong dữ liệu nhập thực tế, tên có thể là `"  An "`. Những khoảng trắng này cũng thuộc chuỗi. Ta cần làm sạch phần thừa mà vẫn giữ khoảng trắng có ý nghĩa trong tên như `"Mai Linh"`. Phương thức `strip()` xử lý hai đầu chuỗi. Dấu chấm trong `name.strip()` có nghĩa là dùng thao tác thuộc đối tượng mà `name` đang chỉ tới. Cặp ngoặc tròn yêu cầu thực hiện thao tác ấy.

Sau khi có tên sạch và điểm số, chúng ta cần ghép chúng vào một câu dễ đọc. F-string cho phép đặt biểu thức vào trong một mẫu văn bản mà không phải tự chuyển từng con số thành chuỗi trước khi ghép.

## Theo dõi một lần chạy

```python
name = "  An "
score = 15
name = name.strip()
print(f"{name}: {score}")
```

```text
An: 15
```

Đọc f-string từ trái sang phải. Nội dung trong ngoặc nhọn được tính khi dòng đó chạy. Dấu hai chấm nằm ngoài ngoặc nhọn nên xuất hiện nguyên dạng trong lời nhắn.

## Gọi thao tác và sử dụng kết quả là hai bước

Để thấy việc chuỗi không bị sửa tại chỗ, ta giữ tên gốc và đặt kết quả làm sạch vào một tên khác. Dấu ngoặc vuông trong lời nhắn dưới đây chỉ là ký tự hiển thị, giúp nhìn ra các khoảng trắng ở hai đầu.

```python
raw_name = "  An  "
clean_name = raw_name.strip()
print(f"[{raw_name}]")
print(f"[{clean_name}]")
```

```text
[  An  ]
[An]
```

Dòng đầu vẫn còn khoảng trắng, dòng sau thì không. Không có thao tác nào sửa chuỗi mà `raw_name` đang chỉ tới. Khi viết `name = name.strip()`, ta chỉ chọn dùng một tên cho kết quả mới vì không còn cần truy cập bản cũ qua tên ấy.

## Vì sao phải gán lại kết quả của strip?

Chuỗi là dữ liệu bất biến. `strip()` không cắt sửa đối tượng chuỗi cũ, mà trả về kết quả đã xử lý. Dòng `name = name.strip()` nhận kết quả ấy và gắn lại tên `name`. Nếu chỉ gọi `name.strip()` rồi bỏ qua kết quả, lần in sau vẫn dùng liên kết cũ.

Trong `f"{name}: {score}"`, chữ `f` đứng ngay trước dấu nháy. Nội dung trong ngoặc nhọn được tính khi dòng mã chạy; phần nằm ngoài ngoặc được giữ nguyên. Dấu hai chấm ở ví dụ nằm ngoài ngoặc nhọn nên chỉ là ký tự hiển thị. Một dấu hai chấm bên trong ngoặc nhọn có thể mở phần định dạng, như `{score:.2f}` để hiển thị hai chữ số sau dấu thập phân. Việc định dạng chỉ thay cách trình bày, không sửa số ban đầu.

## Chuỗi có thể được đọc từng phần

Với `name = "Mai"`, `name[0]` cho `"M"` vì vị trí bắt đầu từ 0. `name[0:2]` lấy phần từ vị trí 0 đến trước vị trí 2, tức `"Ma"`. Đây là phép cắt chuỗi. `len(name)` cho số phần tử của chuỗi; với ví dụ này là 3. Khi làm việc sâu hơn với Unicode, một ký tự người dùng nhìn thấy có thể được tạo từ nhiều mã ký tự, nên chưa nên coi phép đếm này là mọi cách đo chiều dài văn bản.

Bạn chưa cần dùng chỉ số để tạo lời nhắn. Điều đã giải quyết ở đây là tách việc chuẩn bị dữ liệu khỏi việc trình bày. Bài kế tiếp thay những giá trị viết sẵn bằng dữ liệu người dùng nhập.
