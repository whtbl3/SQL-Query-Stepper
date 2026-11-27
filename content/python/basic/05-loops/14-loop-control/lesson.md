---
schema_version: 1
title: "Dừng hoặc bỏ qua một lượt"
description: "Dùng break và continue theo quy ước của dữ liệu."
id: python-basic-loop-control
order: 16
status: published
estimated_minutes: 30
time_breakdown:
  reading: 14
  practice: 12
  quiz: 4
prerequisites: ["python-basic-while-loop"]
runtime_target: CPython 3.12
---

# Dừng hoặc bỏ qua một lượt

Thông thường, một vòng lặp đi hết các element hoặc dừng khi condition sai. Đôi khi ta cần quyết định ngay trong một lượt: **dừng hẳn** hoặc **bỏ qua phần còn lại của lượt này**. Python có `break` và `continue` cho hai việc ấy.

## Hai hướng đi khác nhau

```python
codes = ["A", "SKIP", "B", "STOP", "C"]
for code in codes:
    if code == "SKIP":
        continue
    if code == "STOP":
        break
    print(code)
print("done")
```

```text
A
B
done
```

Với `"SKIP"`, `continue` kết thúc **lượt hiện tại**. Python quay lên lấy element tiếp theo, vì thế dòng `print(code)` không chạy cho `"SKIP"`. Với `"STOP"`, `break` rời **toàn bộ vòng lặp**. Element `"C"` không bao giờ được xét. Dòng `print("done")` đứng ngoài vòng lặp nên vẫn chạy sau `break`.

Thử thay `break` bằng `continue` ở nhánh `"STOP"`. Khi ấy vòng lặp sẽ tiếp tục tới `"C"` và in thêm dòng ấy. Chỉ một keyword thay đổi việc chương trình còn đọc phần tử phía sau hay không.

## Vị trí của keyword trong phần thân

`continue` và `break` chỉ ảnh hưởng tới phần code *chưa chạy*. Những statement trước chúng trong cùng lượt đã có hiệu lực. Nếu bạn cộng một number vào `total` rồi mới gặp `continue`, phép cộng không bị hoàn tác. Nếu bạn đặt `continue` trước phép cộng, number ấy không đóng góp vào tổng. Vì thế, hãy đọc phần thân từ trên xuống thay vì chỉ tìm hai keyword và đoán tác dụng chung.

Trong loop lồng nhau, hai keyword tác động lên loop gần nhất chứa chúng. Một `break` trong loop bên trong rời loop đó, còn loop bên ngoài vẫn có thể tiếp tục lượt của nó. Khi đọc nhiều tầng, hãy đánh dấu đường indent mà control trở về. Bài này chủ yếu dùng một tầng để bạn thấy rõ quy tắc trước khi gặp cấu trúc sâu hơn.

## Đọc theo từng lượt

Khi vòng lặp có nhiều nhánh, đừng đoán output bằng cách chỉ nhìn các lệnh `print`. Hãy lần lượt ghi: element hiện tại là gì, nhánh nào đúng, `continue` hoặc `break` có chạy không, rồi mới xét dòng tiếp theo. Cách này cũng giúp phát hiện một lệnh cập nhật state đặt sau `continue`: nếu nhánh ấy chạy, lệnh cập nhật sẽ bị bỏ qua. Với `while`, điều đó có thể làm condition không bao giờ thay đổi.

Hãy dùng `break` khi đã có lý do để kết thúc việc duyệt; dùng `continue` khi chỉ element hiện tại không cần xử lý tiếp. Phần code sau vòng lặp vẫn cần được đọc riêng.

`break` thể hiện **stopping rule**: đã tìm thấy điều cần tìm hoặc gặp marker kết thúc. `continue` thể hiện **skip rule**: element hiện tại không cần xử lý nhưng việc duyệt còn tiếp. Với `while`, đặc biệt kiểm tra state update có bị `continue` bỏ qua không. Nếu condition dựa vào `index` mà nhánh skip không tăng `index`, loop có thể gặp lại cùng element mãi. Cách sửa là bảo đảm mọi đường đi tiếp tục đều tạo progress.

**Tự kiểm tra:** nếu `"STOP"` là element đầu của `codes`, không dòng nào được in trong loop nhưng `"done"` vẫn in vì đứng ngoài. Nếu list rỗng, output cũng chỉ có `"done"`, lần này vì không có lượt nào, không phải vì `break`. Nếu thay `break` của ví dụ bằng `continue`, `"C"` sẽ được in trước `"done"`; `continue` chỉ bỏ lượt của `"STOP"`. Cùng output có thể đến từ nguyên nhân khác, nên hãy lần theo control flow.

Bạn có thể viết một bảng ba cột cho mỗi element: marker hiện tại, hành động của nhánh, element tiếp theo có được đọc không. Với `"STOP"`, cột cuối là “không”; với `"SKIP"`, cột cuối là “có”. Bảng này cũng làm lộ một nhánh `continue` đặt quá sớm: nếu dòng cập nhật `total` nằm phía sau, element bị skip sẽ không được cộng. Hãy quyết định skip trước hay sau phép cộng theo đúng rule của dữ liệu. Khi đọc lại code, một comment ngắn mô tả marker có thể giúp người khác hiểu quy tắc; nhưng thứ tự statement và các ca kiểm tra vẫn phải chứng minh hành vi thật của loop.
## Biến thể: vòng lặp không có element

Với nguồn rỗng, không có cơ hội chạy `break` hay `continue`, nhưng code sau loop vẫn chạy:

```python
codes = []
for code in codes:
    if code == "STOP":
        break
    print(code)
print("done")
```

```text
done
```

Output giống trường hợp marker `STOP` đứng đầu, nhưng đường đi khác nhau. Với list rỗng, thân chưa chạy lần nào. Với `STOP` đầu tiên, thân bắt đầu rồi `break` ngay. Khi debug, đừng kết luận control flow chỉ từ output cuối.

## Ba lỗi chọn sai đường đi

**Dùng `break` khi chỉ muốn bỏ một element.** Gặp `SKIP` sẽ dừng cả loop, nên `B` không được đọc:

```python
for code in ["A", "SKIP", "B"]:
    if code == "SKIP":
        break
    print(code)
```

```text
A
```

Sửa thành `continue` để bỏ phần còn lại của lượt `SKIP` nhưng vẫn đi tới `B`. Chọn keyword theo việc các element phía sau có còn cần xét không.

**Đặt `continue` trước phép cộng cần giữ.** Statement sau `continue` không chạy trong lượt ấy:

```python
total = 0
for score in [5, 0, 3]:
    if score == 5:
        continue
    total += score
print(total)
```

```text
3
```

Nếu score `5` vẫn phải tính vào tổng nhưng bỏ qua một việc khác, chuyển `total += score` lên trước nhánh `continue`. Nếu đúng là phải bỏ score `5`, code hiện tại là hợp lý; hãy đọc yêu cầu trước khi sửa.

**Tưởng `break` thoát mọi loop lồng nhau.** Nó chỉ thoát loop gần nhất:

```python
for group in ["A", "B"]:
    for code in ["STOP", "X"]:
        if code == "STOP":
            break
        print(code)
    print("group", group)
```

```text
group A
group B
```

Loop trong dừng ở mỗi group, còn loop ngoài vẫn sang group kế tiếp. Nếu cả hai phải dừng, hãy thiết kế một flag hoặc đưa logic vào function để `return`; một `break` đơn lẻ không nhảy qua hai tầng indent.

## Trường hợp biên

Trong `while`, `continue` quay lên kiểm tra condition ngay; nếu dòng tăng hoặc giảm state nằm sau nó, state có thể không đổi và loop lặp mãi. Bảo đảm mọi đường đi tiếp tục đều tạo progress, hoặc cập nhật state trước khi xét nhánh skip. `break` vẫn cho code **sau** loop chạy, trừ khi có `return` hay exception khác. Trong một loop rỗng, cả hai keyword hoàn toàn không được thực thi.

## Tóm tắt

- `break` rời loop gần nhất; `continue` bỏ phần còn lại của một lượt.
- Code sau loop vẫn có thể chạy sau `break`.
- Statement trước keyword đã có hiệu lực; statement sau `continue` bị bỏ qua.
- Với `while`, đặt update để mọi đường đi tiếp tục đều tiến tới điểm dừng.
- Lần theo từng element và mức indent để hiểu loop lồng nhau.

Bài tiếp theo đưa logic lặp lại vào function để gọi lại với input khác mà không chép code.
