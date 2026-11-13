---
schema_version: 1
title: "Nhập dữ liệu và chuyển kiểu"
description: "Đọc dữ liệu nhập và chuyển chuỗi chữ số sang số nguyên."
id: python-basic-input-conversion
order: 6
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-strings"]
runtime_target: CPython 3.12
---

# Nhập dữ liệu và chuyển kiểu

## Nhập dữ liệu không đồng nghĩa với hiểu dữ liệu

Nếu mỗi lần đổi điểm bạn đều phải mở mã nguồn và sửa số, người dùng đang làm cả công việc của lập trình viên. Ta muốn giữ nguyên chương trình và cho người dùng cung cấp dữ liệu lúc chạy. Hàm `input()` đáp ứng phần đọc một dòng nhập vào.

Nhưng người dùng có thể gõ `10`, `An` hoặc không gõ gì. Python giữ nội dung ấy dưới dạng chuỗi. Dấu nháy không được người dùng nhập thêm; nó là cách chúng ta biểu diễn chuỗi khi viết mã. Khi người dùng gõ 10, kết quả của `input()` tương đương chuỗi `"10"` trong chương trình.

Chương trình tính điểm cần quyết định rằng nội dung vừa đọc phải là số nguyên. `int()` thực hiện phép chuyển này nếu văn bản hợp lệ. Vì vậy ta tách việc đọc, chuyển kiểu và tính toán thành những bước có thể theo dõi.

```text
Người dùng gõ 10
        ↓ input()
Chuỗi "10"
        ↓ int(...)
Số nguyên 10
        ↓ cộng 5
Số nguyên 15
```

Đoạn minh họa dưới đây viết sẵn `"10"` để bạn thấy kết quả mà không cần thao tác nhập. Khi chạy tương tác, thay dòng đầu bằng `raw_score = input()` là chương trình nhận dữ liệu thật.

## Theo dõi một lần chạy

```python
raw_score = "10"
score = int(raw_score)
print(score + 5)
```

```text
15
```

Trong ví dụ, raw_score là dữ liệu giống như một dòng vừa nhập. Hãy theo nó qua ba bước. Ta đọc chữ, chuyển chữ thành số, rồi dùng số trong phép cộng. Khi nhận dữ liệu thật, dòng đầu có thể là raw_score = input().

## Dữ liệu trông giống nhau nhưng phép toán khác nhau

Ở đây cả hai phép tính đều xuất phát từ chữ số 10 và 5. Ta giữ phiên bản văn bản ở dòng đầu, rồi chuyển từng chuỗi thành số ở dòng sau. Nhờ chỉ đổi kiểu, khác biệt trong kết quả trở nên rõ ràng.

```python
first = "10"
second = "5"
print(first + second)
print(int(first) + int(second))
```

```text
105
15
```

Kết quả 105 không phải phép cộng số bị tính sai. Nó là kết quả đúng của yêu cầu ghép chuỗi. Khi một chương trình cho kết quả có vẻ lạ mà không báo lỗi, kiểm tra kiểu đầu vào thường hữu ích hơn sửa ngay công thức tính.

## Hai dấu cộng có thể mang hai ý nghĩa

`"10" + "5"` ghép hai chuỗi thành `"105"`, còn `10 + 5` cộng hai số thành 15. Kiểu của dữ liệu quyết định phép cộng có ý nghĩa nào. Trộn `"10" + 5` gây `TypeError`; Python không tự đoán bạn muốn ghép chữ hay cộng số.

Ta cũng cần phân biệt `int("10")` với `int("10.5")`. Chuỗi thứ nhất biểu diễn một số nguyên hợp lệ. Chuỗi thứ hai biểu diễn số có phần thập phân nên không được `int()` chấp nhận theo cách đó. `float("10.5")` có thể đọc nội dung ấy thành số dấu phẩy động, nhưng đổi tiếp sang `int` sẽ bỏ phần lẻ về phía 0. Với số lượng vé, âm thầm bỏ phần lẻ có thể che một dữ liệu sai; quyết định chuyển kiểu phải đi cùng ý nghĩa của dữ liệu.

## Điều gì xảy ra khi người dùng nhập sai?

`int("An")` gây `ValueError`. Nghĩa là thao tác nhận đúng loại đầu vào là chuỗi, nhưng nội dung không biểu diễn được giá trị cần chuyển. Chương trình hiện tại sẽ dừng nếu không có phần xử lý lỗi. Ở Intermediate, ta sẽ học cách báo lỗi rõ ràng và cho phép xử lý tiếp khi phù hợp.

Trong hệ thống chấm tự động, lời nhắc cũng là nội dung đầu ra. Vì vậy bài tập dùng `input()` không kèm lời nhắc khi đề yêu cầu chỉ in kết quả. Trên máy cá nhân, `input("Nhập điểm: ")` thuận tiện hơn cho người nhập. Hai cách đều trả về chuỗi.

Đến đây, chương trình đã có thể tiếp nhận một giá trị mới mỗi lần chạy. Khi cần giữ nhiều giá trị cùng lúc, chẳng hạn điểm của nhiều lượt, chúng ta sẽ dùng danh sách.
