---
schema_version: 1
title: "Biến cục bộ và phạm vi tên"
description: "Xác định tên nào được tìm trong hàm."
id: python-intermediate-scope
order: 1
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-project-order-summary"]
runtime_target: CPython 3.12
---

# Biến cục bộ và phạm vi tên

## Khi nhiều phần chương trình dùng cùng một tên

Một báo cáo tổng hợp có nhãn `all`, còn hàm tạo báo cáo ngày cần nhãn `daily`. Nếu mọi tên trong chương trình đều dùng chung một nơi, đặt tên trong hàm có thể vô tình sửa dữ liệu mà phần khác đang cần. Chương trình càng lớn, việc tránh trùng mọi tên càng khó.

Python tổ chức việc tìm tên theo **phạm vi**. Tên được gán trong thân hàm thông thường là tên cục bộ của lần gọi đó. Tên ở ngoài các hàm trong tệp thuộc phạm vi mô-đun. Hai phạm vi có thể chứa cùng chữ `label` nhưng liên kết với hai giá trị khác nhau.

```text
Phạm vi mô-đun
label ──▶ "all"

Lần gọi daily_label()
label ──▶ "daily"
```

Khi đọc `label` trong hàm, Python tìm tên cục bộ trước. Nếu không có, việc tìm có thể tiếp tục qua các phạm vi bao ngoài, phạm vi mô-đun rồi các tên dựng sẵn. Bạn chưa cần thuộc một sơ đồ cho mọi tình huống; trước hết hãy phân biệt tên do hàm quản lý với tên dùng ở cấp tệp.

Tham số cũng là tên cục bộ. Điều này giải thích vì sao nhiều hàm đều có thể dùng tên `value` mà không bắt buộc chia sẻ cùng dữ liệu. Phạm vi giúp mỗi phần chương trình có không gian làm việc riêng.

## Theo dõi một lần chạy

```python
label = "all"
def daily_label():
    label = "daily"
    return label
print(daily_label())
print(label)
```

```text
daily
all
```

Khi daily_label chạy, phép gán tạo tên label ở trong hàm. return tra tên ở đó và trả daily. Sau khi lời gọi kết thúc, print(label) ở ngoài hàm tra tên ở mô-đun và thấy all.

## Phạm vi riêng vẫn có thể trỏ đến đối tượng chung

Tên tham số nằm trong hàm, nhưng danh sách mà nó tham chiếu có thể do nơi gọi tạo. Đoạn mã thêm một dòng rồi gán lại tham số để đặt hai cơ chế cạnh nhau. Chỉ một trong hai thao tác có thể được nhìn thấy qua tên ngoài hàm.

```python
def update(rows):
    rows.append("B")
    rows = ["C"]
    return rows

original = ["A"]
result = update(original)
print(original)
print(result)
```

```text
['A', 'B']
['C']
```

Danh sách gốc nhận B vì `append` sửa đối tượng dùng chung. Phép gán sang danh sách C chỉ chuyển tên cục bộ; nơi gọi nhận danh sách đó qua `return`. Phân tích một hàm có tác dụng phụ cần theo cả tên lẫn đối tượng, không chỉ hỏi tên nằm ở phạm vi nào.

## Dòng gán có thể ảnh hưởng cách Python hiểu cả thân hàm

Nếu hàm vừa đọc `label` vừa gán `label` ở một dòng phía sau, Python thông thường xác định `label` là tên cục bộ trong thân đó. Việc đọc trước lúc gán có thể gây `UnboundLocalError`, dù bên ngoài có tên cùng chữ. Đây không phải lỗi do thứ tự tìm tên ngẫu nhiên; nó đến từ quy tắc xác định tên cục bộ.

Có thể dùng `global` để yêu cầu gán vào tên ở phạm vi mô-đun, nhưng với hàm tính toán, nhận dữ liệu qua tham số và trả kết quả thường dễ theo dõi hơn. Nơi gọi nhìn thấy rõ dữ liệu nào đi vào và kết quả nào đi ra, thay vì phải tìm các thay đổi ẩn ở cấp tệp.

## Tên cục bộ không đồng nghĩa với dữ liệu được sao chép

Nếu truyền một danh sách vào hàm, tham số cục bộ vẫn có thể tham chiếu danh sách của nơi gọi. `append()` qua tham số ấy sẽ sửa đối tượng dùng chung. Gán lại tham số sang một danh sách mới lại chỉ đổi liên kết cục bộ. Phạm vi quản lý tên; khả năng thay đổi quản lý đối tượng. Hai vấn đề cần được xem riêng.

Trong ví dụ, hàm trả `daily` còn lệnh in ngoài hàm vẫn đọc `all`. Kết quả cho thấy cùng cách viết tên không có nghĩa là cùng một liên kết. Khi muốn chia sẻ dữ liệu có chủ ý, hãy làm rõ việc đó bằng tham số, giá trị trả về hoặc một đối tượng có trách nhiệm cụ thể.

Bài tiếp theo xem những giá trị được đưa vào hàm và một trường hợp dễ gây bất ngờ, khi giá trị mặc định được nhiều lần gọi dùng chung.
