---
schema_version: 1
title: "Tra cứu với dict và loại trùng với set"
description: "Tra cứu giá trị theo khóa và đếm phần tử duy nhất."
id: python-basic-dicts-sets
order: 9
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-list-copy"]
runtime_target: CPython 3.12
---

# Tra cứu với dict và loại trùng với set

## Tìm theo ý nghĩa thay vì nhớ vị trí

Danh sách phù hợp khi ta quan tâm lượt đầu, lượt cuối hoặc thứ tự xuất hiện. Nhưng nếu muốn tìm điểm của Mai, một vị trí như 1 chưa nói rõ vì sao đó là Mai. Khi thứ tự thay đổi, vị trí cũng thay đổi.

Ta muốn dùng một thông tin có ý nghĩa để tìm một thông tin khác. **Dictionary**, viết ngắn là `dict`, lưu các cặp khóa và giá trị. Trong `{"An": 15, "Mai": 12}`, khóa là tên người, giá trị là điểm. Dấu hai chấm nối hai phần của một cặp, dấu phẩy phân cách các cặp.

```text
Khóa                 Giá trị
"An"  ───────────────▶ 15
"Mai" ───────────────▶ 12
```

`scores["Mai"]` tra theo khóa, không theo số thứ tự. Mỗi khóa chỉ xuất hiện một lần trong dictionary. Gán `scores["Mai"] = 20` cập nhật giá trị ở khóa ấy; gán một khóa mới thì thêm cặp mới. Python giữ thứ tự chèn của dictionary, nhưng mục đích tra cứu ở đây vẫn là dùng khóa.

Tên người chỉ là khóa minh họa. Trong ứng dụng thật, hai người có thể trùng tên nên thường cần mã riêng. Lựa chọn khóa là quyết định về ý nghĩa dữ liệu, không phải chỉ chọn cú pháp cho thuận tay.

## Theo dõi một lần chạy

```python
scores = {"An": 15, "Mai": 12}
print(scores["Mai"])
print(len(set(["An", "Mai", "An"])))
```

```text
12
2
```

Dòng in đầu tìm khóa Mai và nhận 12. Dòng in sau tạo set từ ba lượt xuất hiện rồi đếm hai tên. Hai mục An trong dữ liệu đầu vào góp đúng một phần tử vào set.

## Mỗi lần xuất hiện và mỗi người là hai cách đếm

Một danh sách tên có thể ghi nhận các lượt đăng ký hoặc lượt xuất hiện. Nếu An xuất hiện hai lần, ta không nên tự kết luận đó là dữ liệu thừa. Chỉ chuyển sang set khi câu hỏi thực sự cần các giá trị duy nhất.

```python
names = ["An", "Mai", "An"]
print(len(names))
print(len(set(names)))
scores = {"An": 15}
print(scores.get("Mai", "not recorded"))
```

```text
3
2
not recorded
```

Ba lượt xuất hiện chỉ có hai tên khác nhau. Ở phần điểm, thông báo `not recorded` phân biệt thiếu bản ghi với điểm bằng 0. Cùng một nguồn dữ liệu có thể phục vụ nhiều câu hỏi, nhưng mỗi phép chuyển cần giữ đúng thông tin mà câu hỏi đó quan tâm.

## Tra cứu khi chưa chắc khóa tồn tại

Dùng ngoặc vuông với khóa không có sẽ gây `KeyError`. Khi thiếu khóa là tình huống dự kiến, `scores.get("Bình", 0)` trả 0 nếu không tìm thấy. Giá trị mặc định cần phù hợp ý nghĩa. “Chưa có điểm” và “đã có điểm 0” có thể là hai trạng thái khác nhau; dùng cùng số 0 sẽ làm mất phân biệt đó.

Biểu thức `"Mai" in scores` kiểm tra khóa có tồn tại hay không. Nó không tìm trong các giá trị. Các khóa thường gặp là chuỗi và số; danh sách không dùng trực tiếp làm khóa vì nó có thể bị sửa và không đáp ứng yêu cầu hash của khóa dictionary.

## Khi chỉ cần biết ai đã xuất hiện

Danh sách `['An', 'Mai', 'An']` ghi ba lượt xuất hiện. Nếu câu hỏi là có bao nhiêu tên khác nhau, ta cần **set**, tức tập hợp các phần tử không trùng. `set(...)` trong ví dụ nhận danh sách và giữ mỗi tên một lần. `len(...)` đếm các phần tử của tập hợp đó.

Set không có chỉ số để hỏi phần tử đầu tiên. Bạn không nên dựa vào thứ tự in của nó. Tập rỗng được viết `set()`; `{}` tạo dictionary rỗng. Set cũng hỗ trợ kiểm tra thành viên bằng `in`, thêm bằng `.add()` và các phép kết hợp tập hợp, sẽ hữu ích khi so sánh hai nhóm dữ liệu.

Như vậy list, dict và set trả lời những câu hỏi khác nhau. Ta dùng vị trí khi thứ tự có ý nghĩa, dùng khóa khi cần tra thông tin gắn với một đối tượng, và dùng tập hợp khi quan tâm sự có mặt hay các giá trị duy nhất.
