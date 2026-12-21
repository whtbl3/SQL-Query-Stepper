---
schema_version: 1
title: "Rẽ nhánh với if, elif, else"
description: "Chọn đúng một nhánh và đặt ngưỡng theo thứ tự."
id: python-basic-conditionals
order: 12
status: published
estimated_minutes: 30
time_breakdown:
  reading: 14
  practice: 12
  quiz: 4
prerequisites: ["python-basic-comparisons"]
runtime_target: CPython 3.12
---

# Rẽ nhánh với if, elif, else

Comparison tạo Boolean value; **branching** dùng value ấy để quyết định đoạn code nào được chạy. `if` kiểm tra điều kiện đầu. `elif` được xét nếu các nhánh trước chưa được chọn. `else` nhận những trường hợp còn lại. Phần code thuộc một nhánh được **indent** vào bên trong nhánh ấy.

```python
score = 15
if score >= 20:
    label = "gold"
elif score >= 15:
    label = "silver"
else:
    label = "practice"
print(label)
```

```text
silver
```

Python kiểm tra từ trên xuống. Với `score = 15`, điều kiện đầu sai; điều kiện thứ hai đúng, nên Python chạy đúng nhánh `silver` rồi bỏ qua `else`.

## Điều bạn cần làm được

Bạn cần thiết kế các nhánh không bỏ sót trường hợp và phân biệt nhiều if độc lập với một chuỗi if/elif/else.

## Một chuỗi nhánh chọn tối đa một đường

Python kiểm tra `if` trước. Chỉ nếu điều kiện ấy sai, nó mới xét `elif` tiếp theo. Một nhánh đúng khiến Python chạy phần thân của nhánh ấy rồi rời khỏi toàn bộ chuỗi `if`/`elif`/`else`. Vì vậy, một chuỗi như trong ví dụ chỉ gán một label. `else` không có condition riêng: nó nhận mọi trường hợp mà những nhánh phía trên không nhận.

Hai câu `if` đứng độc lập thì khác. Mỗi câu tự kiểm tra condition của nó, nên cả hai phần thân đều có thể chạy. Nếu bạn muốn chọn đúng một trong nhiều nhãn loại trừ nhau, `elif` thể hiện ý định đó rõ hơn. Nếu hai hành động có thể cùng xảy ra, hai câu `if` riêng có thể phù hợp. Nhìn vào cấu trúc nhánh để biết Python sẽ tiếp tục kiểm tra hay dừng sau lần đúng đầu tiên.

## Thứ tự các nhánh có ý nghĩa

Nếu đặt `score >= 15` trước `score >= 20`, một score bằng `25` sẽ dừng ở nhánh đầu và không bao giờ tới nhánh `gold`. Cả hai điều kiện đều đúng với `25`, nhưng `if`/`elif` chỉ chọn nhánh đúng **đầu tiên**.

Hãy thử các value ngay ranh giới: `14`, `15`, `19`, `20`. Mỗi value giúp kiểm tra một đoạn của logic. Bài thực hành dùng đúng ba label trên; trước khi viết, hãy đọc yêu cầu theo thứ tự ưu tiên của các nhánh. Dùng `else` khi không còn điều kiện nào cần hỏi, thay vì viết lại một comparison dài cho mọi trường hợp còn lại.

## Indentation là một phần của cú pháp

Dấu `:` mở đầu một block; những dòng indent phía dưới thuộc block ấy. Khi giảm indent về mức của `if`, bạn đã ra khỏi block. Một dòng `print(label)` đặt ngoài chuỗi nhánh sẽ chạy sau khi nhánh được chọn; nếu đặt bên trong một nhánh, nó chỉ chạy khi nhánh đó đúng. Python không dùng dấu ngoặc nhọn để đánh dấu block nên mức indent phải nhất quán. Khi output xuất hiện nhiều hoặc ít hơn dự đoán, hãy kiểm tra vị trí của dòng `print()` trước.

Condition không nhất thiết phải là comparison. Python có quy tắc **truthiness**: `0`, `""`, `[]`, `{}` và `None` được xem là false trong `if`; số khác 0 và collection không rỗng thường được xem là true. Điều này cho phép `if items:` hỏi list có element hay không. Tuy nhiên, khi cần phân biệt `0` với `None`, hãy viết comparison rõ ràng; một condition chỉ dựa vào truthiness sẽ gom chúng vào cùng nhánh.

## Kiểm tra thứ tự và độ bao phủ

Với các ngưỡng 20 và 15, viết bảng cho 14, 15, 19, 20 và 25. Ghi condition đầu đúng hay sai, rồi condition thứ hai có được xét không. Ở 25, condition đầu đúng, nên nhánh sau không được đọc dù `25 >= 15` cũng đúng. Ở 14, không nhánh nào trước `else` đúng. Bảng nhỏ này chứng minh cả **priority** lẫn **coverage** của chuỗi nhánh.

Khi thêm một trường hợp mới, hỏi nó có bị nhánh rộng hơn ở phía trên bắt mất không. Sắp xếp điều kiện từ chặt hơn đến rộng hơn là một cách thường dùng, nhưng hãy luôn kiểm tra chính logic của bài toán. Đừng tin vào việc output của một ví dụ duy nhất trông hợp lý.
## Biến thể: kiểm tra cả hai ngưỡng

Thay một score bằng vài value ngay quanh boundary. Một function nhỏ giúp dùng cùng quy tắc cho từng lần thử:

```python
def label(score):
    if score >= 20:
        return "gold"
    elif score >= 15:
        return "silver"
    else:
        return "practice"

for score in [14, 15, 19, 20]:
    print(score, label(score))
```

```text
14 practice
15 silver
19 silver
20 gold
```

`14` không qua điều kiện nào; `15` và `19` qua nhánh thứ hai; `20` được nhánh đầu nhận. Dòng `return` kết thúc function, cũng như một nhánh đúng làm Python bỏ qua các `elif` và `else` còn lại trong cùng chuỗi.

## Ba lỗi về đường đi của chương trình

**Đặt ngưỡng rộng trước ngưỡng hẹp.** Code không báo lỗi, nhưng `25` bị nhánh đầu bắt mất:

```python
score = 25
if score >= 15:
    label = "silver"
elif score >= 20:
    label = "gold"
print(label)
```

```text
silver
```

Sửa bằng cách đặt `score >= 20` trước. Với một chuỗi `if`/`elif`, Python dừng ở nhánh đúng đầu tiên; nó không chọn điều kiện “cụ thể nhất” giúp bạn.

**Viết hai `if` khi chỉ muốn một nhãn.** Hai câu `if` độc lập đều có thể chạy:

```python
score = 25
if score >= 15:
    print("silver")
if score >= 20:
    print("gold")
```

```text
silver
gold
```

Nếu hai hành động loại trừ nhau, đổi câu thứ hai thành `elif` và đặt ngưỡng cao trước. Nếu thực sự muốn cả hai thông báo, hai `if` là đúng; hãy chọn theo contract, không theo thói quen viết.

**Không gán value trên mọi đường đi.** Nếu thiếu `else`, một score thấp có thể khiến name chưa tồn tại:

```python
score = 10
if score >= 20:
    label = "gold"
elif score >= 15:
    label = "silver"
print(label)
```

```text
NameError: name 'label' is not defined
```

Sửa bằng `else: label = "practice"`, hoặc đặt default trước chuỗi nhánh. Hãy vẽ đường đi cho trường hợp không condition nào đúng, không chỉ cho ví dụ đã qua ngưỡng.

## Trường hợp biên

List rỗng, string rỗng, `0` và `None` đều được xem là false trong condition, nhưng chúng không có cùng ý nghĩa. Nếu `0` là score hợp lệ còn `None` là thiếu score, dùng `score is None` để phân biệt. Indentation xác định dòng nào thuộc nhánh; một `print` đặt sau khi giảm indent luôn chạy sau chuỗi nhánh. `else` không nhận condition riêng và chỉ chạy khi mọi nhánh trước sai.

## Một đơn hàng chỉ nhận một mức ưu đãi

```python
total = 120
if total >= 100:
    discount = 20
elif total >= 50:
    discount = 5
else:
    discount = 0
print(discount)
```

Output là `20`. Với if/elif, sau khi nhánh đầu đúng, các nhánh sau không được xét. Nếu dùng hai if độc lập rồi gán discount trong cả hai, đơn 120 có thể bị gán 20 rồi lại bị gán 5.

### Nhánh nào chịu trách nhiệm cho từng miền giá trị?

Hãy chia thành ba miền: dưới 50, từ 50 đến dưới 100, và từ 100 trở lên. Thử đúng 50 và đúng 100 để xác nhận dấu bằng nằm ở nhánh phù hợp. Nếu xét >= 50 trước >= 100 trong cùng chuỗi elif, miền cao đã bị nhánh thấp giữ lại.

Nếu chỉ có if mà không có else, một name được gán trong nhánh có thể chưa tồn tại khi điều kiện sai. Không nên sửa bằng một giá trị mặc định ngẫu nhiên; hãy xác định output mà mỗi miền đầu vào cần tạo. Một chuỗi nhánh dễ hiểu là chuỗi mà bạn có thể chỉ ra mọi đầu vào hợp lệ sẽ đi vào nhánh nào.

## Tóm tắt

- `if`/`elif`/`else` chọn tối đa một nhánh trong cùng chuỗi.
- Python xét điều kiện từ trên xuống; nhánh đúng đầu tiên thắng.
- Hai câu `if` độc lập có thể cùng chạy.
- Dấu `:` và indentation xác định phần thân của nhánh.
- Kiểm tra boundary và đường đi không nhánh nào đúng để tránh thiếu value.

Bài tiếp theo kết hợp nhiều điều kiện bằng `and`, `or` và `not`.
