---
schema_version: 1
title: "Dự án báo cáo đơn hàng"
description: "Ghép danh sách, hàm và điều kiện để in báo cáo."
id: python-basic-project-order-summary
order: 18
status: published
estimated_minutes: 55
time_breakdown:
  reading: 15
  practice: 34
  quiz: 6
prerequisites: ["python-basic-small-checks"]
runtime_target: CPython 3.12
---

# Dự án báo cáo đơn hàng

## Ghép những phần đã học thành một quy trình

Một quầy bán cần báo số món, tổng tiền hàng và số phải thanh toán. Nếu chỉ cộng giá, báo cáo thiếu số món. Nếu trừ giảm giá ngay trong lúc duyệt, chương trình có thể áp dụng quy tắc trước khi biết tổng cuối cùng. Ta cần thống nhất quy trình trước khi ghép mã.

Trong bài này, mỗi giá là một số nguyên không âm theo cùng đơn vị. Mỗi phần tử đại diện một món; hai món có cùng giá vẫn là hai món riêng. Đơn đạt tổng từ 100 trở lên được giảm đúng 10 đơn vị một lần. Đơn rỗng có ba kết quả bằng 0.

```text
Danh sách giá
      ├── đếm mục ─────────────────────▶ số món
      └── cộng giá ──▶ tổng tiền hàng
                           ↓
                     có đạt 100?
                      ├─ có → trừ 10
                      └─ không → giữ nguyên
                           ↓
                     tiền thanh toán
```

Hàm `summarize` chịu trách nhiệm tính ba kết quả. Phần ngoài hàm chịu trách nhiệm hiển thị. Cách chia này cho phép sau này đổi báo cáo từ màn hình sang tệp mà không phải viết lại quy tắc giảm giá.

Đây là bài giảng tổng hợp một cách làm. Phần bài tập riêng sẽ giao yêu cầu để bạn tự xây dựng và đối chiếu kết quả; chúng ta chưa trộn yêu cầu luyện tập vào đoạn giải thích này.

## Theo dõi một lần chạy

```python
def summarize(prices):
    subtotal = sum(prices)
    due = subtotal
    if subtotal >= 100:
        due -= 10
    return len(prices), subtotal, due

count, subtotal, due = summarize([30, 20, 50])
print("Items:", count)
print("Subtotal:", subtotal)
print("Due:", due)
```

```text
Items: 3
Subtotal: 100
Due: 90
```

Với 30, 20 và 50, tổng là 100. Điều kiện giảm giá đúng nên số phải trả là 90. Hàm trả ba giá trị để nơi gọi gắn nhãn rõ ràng.

## Dữ liệu trùng vẫn có thể là hai món thật

Quy tắc báo cáo đếm mỗi phần tử như một món hàng. Hai món cùng giá 50 phải cho số lượng hai và tổng 100. Ví dụ giữ cả trường hợp rỗng để thấy cùng một hàm có thể xử lý hai hình dạng đầu vào mà không tạo nhánh đặc biệt cho mỗi độ dài.

```python
def summarize(prices):
    subtotal = sum(prices)
    due = subtotal
    if subtotal >= 100:
        due -= 10
    return len(prices), subtotal, due

print(summarize([]))
print(summarize([50, 50]))
```

```text
(0, 0, 0)
(2, 100, 90)
```

Tuple đầu có ba số 0. Tuple sau có hai món, tổng 100 và tiền thanh toán 90. Nếu dùng set để loại giá trùng trước khi tính, ta sẽ làm mất một món. Kiểm tra dữ liệu đôi khi nhằm bảo vệ ý nghĩa của cấu trúc, không chỉ phép toán.

## Đọc báo cáo theo luồng dữ liệu

`sum(prices)` tính tổng và `len(prices)` đếm số mục. Ban đầu `due` nhận cùng giá trị với `subtotal`. Nếu tổng đạt ngưỡng, chỉ `due` được gán kết quả sau giảm. Nhờ giữ `subtotal`, báo cáo vẫn có thể cho biết giá trước giảm.

Dòng `return len(prices), subtotal, due` trả một tuple ba phần. Nơi gọi dùng `count, subtotal, due = ...` để tách chúng vào ba tên tương ứng. Đây là cách áp dụng tuple và phép tách đã học, không phải hàm trả qua ba đường độc lập.

Với `[30, 20, 50]`, có ba món, tổng 100 và tiền thanh toán 90. Nhãn ở phần in giúp người đọc phân biệt ba số. Trong bài chấm tự động, đề có thể yêu cầu chỉ in số trên ba dòng; quy tắc tính không thay đổi, chỉ cách trình bày thay đổi.

## Những trường hợp định nghĩa chất lượng của báo cáo

Đơn rỗng không có phần tử nhưng vẫn phải có báo cáo hợp lệ. Đơn tổng 99 không được giảm; tổng 100 được giảm. Đơn có hai giá giống nhau không được loại trùng bằng set, vì việc loại trùng sẽ làm mất món đã mua. Mỗi lựa chọn cấu trúc dữ liệu đều phải bảo toàn ý nghĩa của công việc.

Bản này giả định đầu vào đã là các giá hợp lệ. Nó chưa đọc tệp, xử lý dòng lỗi hay lưu kết quả lâu dài. Các nhu cầu ấy sẽ được bổ sung trong Intermediate với cùng nguyên tắc tách đầu vào, xử lý và đầu ra.

Điều bạn đã kết hợp không chỉ là vài cú pháp. Bạn đã biến một yêu cầu thành dữ liệu đầu vào rõ ràng, một quy tắc tính có thể kiểm tra và một kết quả có thể sử dụng tiếp. Đó là nền tảng để chương trình lớn lên mà vẫn giải thích được.
