---
schema_version: 1
title: "Biến, giá trị và đối tượng"
description: "Giải thích một phép gán và theo dõi hai tên cùng tham chiếu một số."
id: python-basic-variables
order: 2
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-orientation"]
runtime_target: CPython 3.12
---

# Biến, giá trị và đối tượng

## Giữ lại một giá trị để dùng tiếp

Ở bài mở đầu, bạn đã thấy Python có thể hiển thị một lời chào. Nhưng một chương trình thường phải dùng lại thông tin. Điểm hiện tại cần xuất hiện trên màn hình, tham gia phép tính tiếp theo và được so sánh với điểm sau khi cập nhật. Nếu viết số 10 ở mọi nơi, ta sẽ phải tìm và sửa từng chỗ mỗi khi điểm thay đổi.

Ta cần một tên để gọi lại dữ liệu. Dòng `score = 10` gắn tên `score` với đối tượng số nguyên có giá trị 10. Khi gặp tên này trong một biểu thức, Python tìm đối tượng mà nó đang tham chiếu. Đây là ý nghĩa của **biến** trong ví dụ. Tên giúp ta nói về vai trò của dữ liệu thay vì liên tục chép lại giá trị.

Dấu `=` là phép gán. Hãy đọc từ phải sang trái về mặt xử lý, Python tính giá trị bên phải rồi gắn tên bên trái với kết quả. Vì thế `score = score + 5` không phải lời khẳng định hai vế bằng nhau như trong phương trình. Nó là yêu cầu lấy điểm hiện tại, cộng thêm 5, rồi cập nhật tên `score`.

## Dữ liệu có giá trị, kiểu và định danh

Với số 10, **giá trị** là 10, **kiểu** là `int`, tức số nguyên. **Định danh** phân biệt chính đối tượng ấy với đối tượng khác. `type(score)` cho biết kiểu, còn `id(score)` trả về số đại diện cho định danh trong lần chạy hiện tại. Con số từ `id()` không phải mã người dùng hay mã bản ghi để lưu lâu dài.

Bạn có thể hình dung tên biến như nhãn trỏ tới dữ liệu. Hai nhãn có thể trỏ tới cùng một đối tượng. Việc chuyển một nhãn sang đối tượng khác không kéo nhãn còn lại đi theo.

```text
Sau previous_score = score       Sau score = score + 5
previous_score ─┐                previous_score ──▶ [10]
               ├──▶ [10]
score ─────────┘                score ───────────▶ [15]
```

## Theo dõi một lần chạy

```python
score = 10
previous_score = score
score = score + 5
print("Before:", previous_score)
print("After:", score)
```

```text
Before: 10
After: 15
```

Hãy đọc lần gán thứ hai ngay tại thời điểm nó chạy. Tên ở bên phải đang chỉ đến 10. Tên mới cũng chỉ đến 10. Lúc cộng điểm, phép cộng cho 15 và chỉ có tên score được gán lại.

## Hai tên cùng giữ một điểm ban đầu

Một dòng gán được thực hiện tại thời điểm chương trình đi qua nó. Ví dụ nhỏ dưới đây tách phép gán khỏi phép cộng để bạn nhìn rõ vì sao tên thứ hai không tự cập nhật theo tên đầu. Cả hai tên ban đầu cùng chỉ số 10; dòng cuối của phần chuẩn bị chỉ gán lại `score`.

```python
score = 10
saved = score
score = 20
print(score)
print(saved)
```

```text
20
10
```

Kết quả 20 và 10 cho thấy `saved` không phải đường tắt để mỗi lần dùng lại đọc tên `score`. Nó có liên kết riêng tới đối tượng đã nhận lúc gán. Đây là nền tảng để sau này phân biệt gán lại một tên với sửa đối tượng mà nhiều tên đang dùng chung.

## Theo dõi từng lần gán

Dòng đầu tạo liên kết từ `score` đến số 10. Dòng thứ hai đọc liên kết đó và gắn thêm tên `previous_score` vào cùng đối tượng. Đến dòng thứ ba, Python thực hiện phép cộng trước. Kết quả là 15, nên `score` chuyển sang chỉ kết quả này. Số nguyên là dữ liệu không thể sửa tại chỗ. Chương trình không biến đối tượng 10 thành 15.

Hai lời gọi `print` giúp chúng ta nhìn thấy hai giá trị. Chuỗi `"Before:"` và `"After:"` là nhãn hiển thị; dấu phẩy phân cách các thông tin truyền vào `print`. Khi dùng cách này, Python mặc định đặt một khoảng trắng giữa chúng.

Điểm cần giữ lại là phép gán không tạo ra một công thức luôn được tính lại. Nếu sau đó `score` thay đổi thêm lần nữa, `previous_score` vẫn giữ liên kết cũ cho tới khi chính tên này được gán lại.

## Đặt tên để người đọc hiểu chương trình

Tên `score` cho thấy dữ liệu được dùng làm điểm. Một tên như `x` vẫn chạy được, nhưng người đọc phải đoán ý nghĩa. Ta thường dùng chữ thường và dấu gạch dưới cho tên gồm nhiều từ, chẳng hạn `previous_score`. Tên phân biệt hoa thường, nên `score` và `Score` là hai tên khác nhau.

Python không yêu cầu khai báo kiểu của tên trước phép gán này. Tuy vậy, dữ liệu luôn có kiểu và phép toán phải phù hợp với kiểu ấy. Ta sẽ tìm hiểu kỹ điều này khi làm việc với số và chuỗi. Trước hết, bài kế tiếp sẽ đưa đoạn mã vừa đọc vào một tệp và chạy nó.
