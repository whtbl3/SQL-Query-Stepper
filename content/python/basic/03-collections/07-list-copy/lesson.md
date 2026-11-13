---
schema_version: 1
title: "Gán và sao chép danh sách"
description: "Phân biệt gán thêm một tên với tạo bản sao danh sách phẳng."
id: python-basic-list-copy
order: 8
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-lists-tuples"]
runtime_target: CPython 3.12
---

# Gán và sao chép danh sách

## Hai tên có thể cùng sửa một danh sách

Ở bài biến, gán `previous_score = score` rồi cập nhật điểm không làm điểm cũ đổi theo. Bạn có thể kỳ vọng điều tương tự khi viết `trial = scores`, sau đó thêm một mục vào `trial`. Nhưng hai tình huống khác nhau ở thao tác được thực hiện.

Với số nguyên, phép cộng tạo kết quả rồi tên được gán lại. Với danh sách, `append()` sửa chính đối tượng đang có. Phép gán `trial = scores` chỉ thêm một tên tham chiếu danh sách; nó không yêu cầu Python sao chép các phần tử.

```text
Sau trial = scores
scores ─┐
        ├──▶ [10, 15]
trial ──┘

Sau trial.append(20)
scores ─┐
        ├──▶ [10, 15, 20]
trial ──┘
```

Vì vậy khi in qua tên `scores`, bạn cũng thấy mục mới. Không có cơ chế bí mật cập nhật hai danh sách. Chỉ có một danh sách được nhìn qua hai tên.

Nếu muốn thử thêm điểm mà giữ nguyên dữ liệu chính thức, ta cần một danh sách ngoài khác. `scores.copy()` tạo bản sao nông. Trong ví dụ chỉ chứa số nguyên này, như vậy đã đủ để việc thêm hoặc thay một mục trong bản thử không sửa danh sách gốc.

## Theo dõi một lần chạy

```python
scores = [10, 15]
trial = scores.copy()
trial.append(20)
print(scores)
print(trial)
```

```text
[10, 15]
[10, 15, 20]
```

Ở đây copy tạo một danh sách có các mục ban đầu giống nhau. Sau đó append chỉ thay đổi danh sách được gọi. Hai lần in đặt bảng gốc và bảng thử cạnh nhau để kiểm tra đúng điều ta muốn giữ.

## Cùng nội dung chưa chắc cùng đối tượng

Ngay sau khi sao chép, hai danh sách có thể hiển thị giống hệt nhau. Hai phép kiểm tra sau trả lời hai câu hỏi riêng, nội dung có bằng nhau và hai tên có trỏ cùng đối tượng không. Phép `==` sẽ được phát triển thêm ở chủ đề điều kiện.

```python
original = [10, 15]
shared = original
copied = original.copy()
print(shared is original)
print(copied is original)
print(copied == original)
```

```text
True
False
True
```

Tên `shared` dùng đúng danh sách gốc nên kiểm tra định danh đúng. `copied` dùng danh sách khác nên kiểm tra định danh sai, dù nội dung còn bằng nhau. Việc in danh sách nhìn giống nhau không đủ để kết luận chúng có thể sửa độc lập hay không.

## Phân biệt sửa đối tượng và gán lại tên

Sau `trial = scores.copy()`, lời gọi `trial.append(20)` tác động đến danh sách mới. Nếu thay bằng `trial = [99]`, ta lại đang gán tên `trial` sang một danh sách khác nữa. Hai cách đều có thể làm kết quả đọc qua `trial` thay đổi, nhưng cơ chế khác nhau. Phân biệt chúng giúp bạn giải thích được vì sao một tên khác có nhìn thấy thay đổi hay không.

Muốn hỏi hai tên có trỏ cùng đối tượng, ta dùng `is`. Muốn hỏi hai danh sách có nội dung bằng nhau, ta dùng `==`, sẽ được học trong chủ đề so sánh. Ngay sau khi sao chép, nội dung có thể bằng nhau trong khi hai danh sách là hai đối tượng riêng. Không cần in địa chỉ bộ nhớ để hiểu tình huống này.

## Bản sao nông dừng ở đâu?

Hãy tưởng tượng mỗi mục không còn là số, mà là một danh sách điểm của một đội. Sao chép lớp ngoài vẫn giữ các tham chiếu đến những danh sách con. Khi đó thêm đội mới vào bản thử có thể độc lập, nhưng thêm điểm vào đội đang dùng chung vẫn ảnh hưởng dữ liệu gốc.

Chúng ta chưa giải quyết trường hợp lồng nhau trong bài này. Giới hạn ấy được nêu để tránh hiểu nhầm rằng `.copy()` luôn tạo một thế giới hoàn toàn độc lập. Advanced sẽ vẽ từng tầng tham chiếu và chọn cách sao chép phù hợp.

Trong công việc hiện tại, câu hỏi trước khi sửa dữ liệu là “bản thử và bản chính có cần nhìn thấy thay đổi của nhau không?”. Câu trả lời quyết định dùng chung danh sách hay tạo bản sao, thay vì sao chép mọi thứ theo thói quen.
