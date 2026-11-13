---
schema_version: 1
title: "Danh sách và tuple"
description: "Lấy phần tử theo vị trí và nhóm hai giá trị thành một bản ghi."
id: python-basic-lists-tuples
order: 7
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-input-conversion"]
runtime_target: CPython 3.12
---

# Danh sách và tuple

## Khi một tên không còn đủ

Bạn có thể tạo `score_1`, `score_2`, `score_3` cho ba lượt chơi. Đến lượt thứ tư, chương trình cần thêm tên mới. Khi muốn tìm lượt cuối hoặc tính xem đã chơi bao nhiêu lượt, các tên rời rạc không thể hiện trực tiếp rằng chúng thuộc cùng một nhóm.

Ta cần một đối tượng giữ nhiều mục theo thứ tự. **Danh sách**, hay `list`, làm việc đó. Trong `[10, 15, 12]`, dấu ngoặc vuông bao phần tử và dấu phẩy ngăn cách chúng. Tên `scores` tham chiếu cả danh sách. Mỗi phần tử có một vị trí để truy cập.

```text
Chỉ số       0     1     2
Giá trị     10    15    12
                        ↑
                  vị trí -1
```

Vị trí bắt đầu từ 0. Chỉ số âm đếm từ cuối, nên `scores[-1]` lấy mục cuối mà không cần biết trước danh sách dài bao nhiêu. `len(scores)` cho số phần tử. Danh sách giữ thứ tự và cho phép phần tử trùng nhau, điều cần thiết khi hai lượt có cùng điểm.

Khi có lượt mới, `scores.append(20)` thêm một phần tử vào cuối. Đây là thao tác sửa danh sách hiện có. Nó khác với việc tạo một tên mới cho từng lượt và cũng khác với việc gán lại tên `scores` sang danh sách khác.

## Theo dõi một lần chạy

```python
scores = [10, 15, 12]
scores.append(20)
print(scores[0])
print(("An", scores[-1]))
```

```text
10
('An', 20)
```

Trước append, lượt cuối có 12 điểm. Sau append, chỉ số -1 đọc được 20, còn chỉ số 0 vẫn đọc 10. Tuple ở dòng in cuối lấy tên và điểm cuối ngay tại lúc dòng đó chạy.

## Thêm vào cuối khác với thay một mục

Danh sách giữ nhiều tham chiếu theo vị trí. Ví dụ sau thực hiện hai thao tác khác nhau trên cùng danh sách, thay mục đầu và thêm mục cuối. Chúng không có cùng ảnh hưởng đến số lượng phần tử.

```python
scores = [10, 15]
scores[0] = 12
print(scores, len(scores))
scores.append(20)
print(scores, len(scores))
```

```text
[12, 15] 2
[12, 15, 20] 3
```

Sau phép thay, vẫn có hai mục. Sau `append`, có ba mục. Khi chọn một thao tác, hãy xác định mình đang sửa dữ liệu của lượt đã tồn tại hay ghi thêm một lượt mới. Cú pháp đúng chưa bảo đảm thao tác đúng ý nghĩa nghiệp vụ.

## Đọc, sửa và lấy một phần danh sách

`scores[0] = 11` thay mục ở vị trí đầu. `scores[0:2]` tạo danh sách gồm các mục từ vị trí 0 đến trước vị trí 2. Chỉ số dùng để đọc một mục phải tồn tại; `scores[10]` trong danh sách bốn mục gây `IndexError`. Phép cắt lại có thể dừng ở cuối danh sách nếu mốc kết thúc vượt quá độ dài.

Cũng cần để ý kết quả trả về của thao tác. `append()` sửa danh sách và trả `None`, giá trị thường biểu thị không có kết quả dữ liệu cần dùng. Vì vậy không viết `scores = scores.append(20)`. Dòng đó khiến tên `scores` trỏ đến `None`, dù danh sách đã được thêm mục.

## Khi nào dùng tuple?

Trong ví dụ, `("An", scores[-1])` ghép tên và điểm thành một bản ghi hai phần. Đây là **tuple**. Tuple giữ thứ tự nhưng không cho thay các tham chiếu ở vị trí của nó sau khi tạo. Với bản ghi này, bạn đang diễn tả hai vai trò cố định thay vì một dãy lượt chơi còn tiếp tục dài ra.

Dấu phẩy là yếu tố tạo tuple. Một tuple chỉ có một mục cần dạng `(10,)`; `(10)` chỉ là số 10 trong ngoặc. Khi đã có `record = ("An", 20)`, phép `name, score = record` tách hai mục vào hai tên. Số tên phải khớp số mục trong cách tách đơn giản này.

Tuple không tự kiểm tra ý nghĩa của bản ghi và cũng không làm mọi đối tượng bên trong bất biến. Ta sẽ trở lại giới hạn đó ở phần sao chép nâng cao. Trước mắt, hãy chọn list cho nhóm mục cần cập nhật, tuple cho một nhóm vị trí muốn giữ cố định.
