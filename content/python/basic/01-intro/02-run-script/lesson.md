---
schema_version: 1
title: "Chạy chương trình Python và đọc thông báo lỗi"
description: "Chạy tệp Python và xác định loại lỗi, tệp và dòng cần xem."
id: python-basic-run-script
order: 3
status: published
estimated_minutes: 28
time_breakdown:
  reading: 12
  practice: 12
  quiz: 4
prerequisites: ["python-basic-variables"]
runtime_target: CPython 3.12
---

# Chạy chương trình Python và đọc thông báo lỗi

Ở bài trước, ta đã viết một chương trình tính điểm. Người chơi có `10` điểm, trả lời đúng và được cộng thêm `5`. Đọc ba dòng dưới đây, bạn đã biết vì sao kết quả phải là `15`.

```python
score = 10
score = score + 5
print(score)
```

Bây giờ hãy lưu ba dòng ấy vào tệp `score.py`. Trong trình soạn thảo, bạn thấy mã mình vừa viết. Muốn thấy số `15`, bạn cần chạy tệp đó.

## Điều gì xảy ra khi ta chạy `score.py`?

Terminal là cửa sổ nhận lệnh để khởi động chương trình. Máy cần có CPython 3.12; nếu chưa có, dùng hướng dẫn cài đặt trên [Python.org](https://www.python.org/downloads/). Trong môi trường học trên web, nút Run có thể thực hiện bước chạy thay bạn. Phần dưới mô tả chạy trên máy cá nhân.

Mở terminal ở thư mục chứa `score.py` và nhập lệnh.

```text
python score.py
```

Màn hình hiện:

```text
15
```

Nếu máy dùng tên lệnh `python3` hoặc Windows dùng `py -3.12`, thay phần `python` bằng lệnh trỏ đúng bản đã cài. Thông báo không tìm thấy lệnh thường liên quan cài đặt hoặc cách tìm chương trình, chưa phải lỗi trong `score.py`.

Hai phần trong lệnh có hai vai trò. `python` là tên lệnh dùng để khởi động phần mềm chạy Python. `score.py` là tên tệp bạn đưa cho phần mềm đó.

**Python** là ngôn ngữ bạn dùng để viết `score.py`. **CPython** là một phần mềm có thể chạy mã viết bằng ngôn ngữ đó. Khi lệnh `python score.py` gọi CPython, nó đọc tệp `score.py`, biên dịch mã nguồn thành **bytecode** rồi thực thi bytecode trong cùng lần gọi.

Từ *biên dịch* ở đây có nghĩa là chuyển các dòng bạn viết sang một dạng chỉ dẫn khác. Với `score = score + 5`, các chỉ dẫn cần lấy điểm hiện tại, cộng `5`, rồi gắn kết quả với tên `score`. Bytecode là dạng chỉ dẫn trung gian mà CPython tạo ra để làm những việc đó.

```text
python score.py
    ↓
CPython đọc mã nguồn trong score.py
    ↓
CPython biên dịch mã nguồn thành bytecode
    ↓
CPython thực thi bytecode
    ↓
print(score) hiển thị 15
```

## Khi nào việc tách biên dịch và chạy có ích?

Ta vừa chạy `score.py` để xem kết quả. Bây giờ giả sử bạn sửa chương trình và muốn kiểm tra một việc cụ thể hơn. Một chỗ đáng lẽ nhận số nguyên `20` lại nhận chuỗi `"20"`. Với một chương trình Java có biến được khai báo là `int`, bạn có thể phát hiện lỗi gán đó ngay khi biên dịch, trước khi chương trình chạy tới dòng in điểm.

Khi muốn kiểm tra mã và tạo một bản đã biên dịch, bạn gọi trình biên dịch. Khi muốn xem chương trình làm gì, bạn chạy bản đã biên dịch đó. Bạn cũng có thể dùng lại cùng một bản để chạy nhiều lần.

**Java** là tên ngôn ngữ. Trong quy trình hai lệnh, **`javac`** gọi trình biên dịch Java. Nếu biên dịch thành công, lệnh này tạo tệp `Score.class` chứa bytecode Java. **`java`** là lệnh chạy. Nó khởi động **JVM**, phần mềm nạp lớp đã biên dịch và thực thi chương trình.

```text
javac Score.java
    ↓
Kiểm tra và biên dịch mã nguồn
    ↓
Tạo Score.class nếu biên dịch thành công

java Score
    ↓
JVM nạp lớp Score từ bản đã biên dịch
    ↓
Chạy chương trình và in điểm
```

Giả sử `Score.class` được tạo lúc chương trình còn in `15`. Bạn sửa `Score.java` để in `20`, lưu lại, rồi gõ `java Score`. Kết quả vẫn là `15`. Bạn vừa sửa tệp nguồn, còn lệnh chạy đang dùng lớp đã biên dịch từ trước. Để thấy `20`, hãy biên dịch lại bằng `javac Score.java`, rồi chạy `java Score`.

Với `python score.py`, nếu bạn vừa sửa dòng cộng điểm từ `5` thành `10` rồi lưu tệp, lần chạy tiếp theo sẽ đọc bản mã vừa sửa và in `20`. Vì thế, khi đang sửa từng dòng và muốn xem kết quả ngay, một lệnh bắt đầu từ tệp nguồn rất tiện. Java cũng có cách chạy từ tệp nguồn với `java Score.java` cho ví dụ một tệp này. Hãy nhìn xem **lệnh bạn vừa gõ bắt đầu từ tệp nguồn hay từ lớp đã biên dịch**.

## Đã bấm Run. Sao số `15` chưa xuất hiện?

Quay lại bản Python ban đầu. Lần này, bạn vô tình gõ thêm chữ `s` ở dòng cuối.

```python
score = 10
score = score + 5
print(scores)
```

Khi chạy, bạn sẽ thấy thông báo tương tự dưới đây. Đường dẫn và phần đánh dấu vị trí lỗi có thể khác tùy môi trường.

```text
Traceback (most recent call last):
  File "score.py", line 3, in <module>
    print(scores)
NameError: name 'scores' is not defined
```

Hãy đọc dòng cuối trước. `NameError` là tên loại lỗi. Phần còn lại cho biết Python đã tìm tên `scores` nhưng chưa có tên nào như vậy trong chương trình.

Giờ nhìn lên dòng có `score.py` và `line 3`. Đó là chỗ Python gặp lỗi. Hai dòng đầu dùng `score`, còn dòng in dùng `scores`. Sửa dòng cuối thành `print(score)` rồi chạy lại. Số `15` xuất hiện.

`print(scores)` là một dòng viết đúng cú pháp, nên CPython vẫn biên dịch được tệp. Đến khi thực thi dòng đó, nó mới cần tìm `scores` và phát hiện tên này chưa được gán.

Lần tới khi thấy một thông báo dài, hãy bắt đầu từ **dòng cuối để biết chuyện gì xảy ra**, rồi tìm **tên tệp và số dòng để biết chỗ cần xem**. Ở bài sau, ta sẽ quay lại phép cộng điểm và xem Python xử lý số nguyên như `15` và số có phần thập phân như `7.5` ra sao.
