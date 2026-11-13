---
schema_version: 1
title: "Số nguyên, số thực và phép tính"
description: "Dùng phép chia để phân biệt thương, số nhóm đầy và phần dư."
id: python-basic-numbers
order: 4
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-basic-run-script"]
runtime_target: CPython 3.12
---

# Số nguyên, số thực và phép tính

## Câu hỏi quyết định phép tính

Khi chia 17 vé vào phong bì chứa 5 vé, máy tính không biết bạn muốn trả lời câu hỏi nào. Tính số phong bì đã đầy, phần vé còn dư và tỷ lệ giữa hai số là ba yêu cầu khác nhau. Nếu chọn phép tính chỉ vì thấy chữ “chia”, kết quả có thể đúng về toán học nhưng chưa đúng với công việc.

Python dùng `int` cho số nguyên như 17 và `float` cho số dấu phẩy động như 3.4. Dấu thập phân trong mã là dấu chấm, không phải dấu phẩy. Các phép `+`, `-`, `*` lần lượt cộng, trừ, nhân; `/` thực hiện phép chia và cho kết quả `float` ngay cả khi hai số nguyên chia hết.

Với số vé không âm và sức chứa dương, `//` trả số phong bì đầy, còn `%` trả số vé dư. Có thể nhìn quan hệ ấy trước khi đọc mã.

```text
17 vé = 3 phong bì × 5 vé + 2 vé lẻ
        └── 17 // 5 ──┘    └17 % 5┘
```

Hai kết quả cùng mô tả một lần đóng gói. Nếu có 15 vé thì phần dư bằng 0; nếu có 2 vé thì chưa đủ phong bì nào. Chính các trường hợp này giúp phân biệt số nhóm với số vật còn lại.

## Theo dõi một lần chạy

```python
tickets = 17
print(tickets / 5)
print(tickets // 5)
print(tickets % 5)
```

```text
3.4
3
2
```

Có thể hình dung 17 là 5 + 5 + 5 + 2. Ba nhóm 5 là phần đóng gói được. Số 2 là phần còn lại. Đó là lý do ví dụ in riêng thương, số nhóm đầy và số dư.

## Cùng phép chia nhưng khác miền dữ liệu

Trong bài vé, mọi số đếm đều không âm nên “số nhóm đầy” là cách hiểu thuận tiện. Khi có số âm, hãy quay lại định nghĩa phép chia làm tròn xuống. Ví dụ này giữ số chia là 3 để thấy dấu của số bị chia ảnh hưởng kết quả thế nào.

```python
print(7 // 3, 7 % 3)
print(-7 // 3, -7 % 3)
```

```text
2 1
-3 2
```

Dòng đầu tương ứng `7 = 2 * 3 + 1`. Dòng sau tương ứng `-7 = -3 * 3 + 2`. Thương và phần dư vẫn phối hợp để khôi phục số ban đầu. Nếu coi `//` chỉ là bỏ phần thập phân, bạn sẽ dự đoán sai dòng thứ hai.

## Khi biểu thức có nhiều phép toán

Trong `2 + 3 * 4`, Python nhân trước rồi cộng nên kết quả là 14. Nếu ý định là cộng 2 với 3 trước, ta viết `(2 + 3) * 4` và nhận 20. Ngoặc tròn giúp người đọc thấy rõ cách nhóm phép tính. Không nên dựa vào việc người đọc có nhớ hết thứ tự ưu tiên hay không khi công thức đã dài.

Phép `**` là lũy thừa. Chẳng hạn `2 ** 3` cho 8. Tuy nhiên, chưa cần đưa mọi phép toán vào chương trình đầu tiên. Hãy bắt đầu từ câu hỏi của dữ liệu rồi chọn phép phù hợp.

## Những giới hạn cần hiểu đúng

`//` làm tròn thương xuống phía âm vô cùng, không đơn giản là xóa phần sau dấu chấm. Vì vậy `-7 // 3` là -3. Cách diễn giải “số nhóm đầy” phía trên chỉ dành cho bài toán đếm không âm. Chia cho 0 gây `ZeroDivisionError`, vì không thể chia vé thành các nhóm có sức chứa bằng 0.

`float` lưu nhiều giá trị thập phân dưới dạng gần đúng. Do đó một phép tính như `0.1 + 0.2` có thể hiển thị phần đuôi khiến bạn bất ngờ. Điều này đến từ cách biểu diễn số nhị phân, không phải dấu cộng bị sai. Với ví dụ tiền trong khóa học, ta dùng số nguyên theo đơn vị nhỏ đã thống nhất để tránh đưa vấn đề làm tròn vào quá sớm.

Sau phép tính, chương trình đã có kết quả nhưng người xem vẫn cần biết số nào là số phong bì, số nào là số vé lẻ. Đó là lúc chúng ta cần văn bản và cách ghép số vào thông báo.
