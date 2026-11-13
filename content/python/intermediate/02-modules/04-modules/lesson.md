---
schema_version: 1
title: "Mô-đun, import và __main__"
description: "Tách điểm chạy khỏi logic tái sử dụng."
id: python-intermediate-modules
order: 4
status: published
estimated_minutes: 26
time_breakdown:
  reading: 10
  practice: 12
  quiz: 4
prerequisites: ["python-intermediate-comprehensions"]
runtime_target: CPython 3.12
---

# Mô-đun, import và __main__

## Khi một tệp bắt đầu chứa quá nhiều vai trò

Hàm đã giúp tách các nhiệm vụ, nhưng nếu tất cả hàm, dữ liệu mẫu và lệnh chạy đều nằm trong một tệp, việc tìm và dùng lại một phần vẫn khó. Báo cáo khác có thể cần hàm tính điểm mà không muốn chạy toàn bộ chương trình minh họa.

Một tệp Python có thể được dùng như **mô-đun**. `import` cho phép mô-đun khác sử dụng những tên mà tệp đó định nghĩa. Ví dụ lưu `award` trong `scoring.py`, rồi dùng `import scoring` và gọi `scoring.award(10)` ở tệp khác. Tên mô-đun phía trước cho biết hàm đến từ đâu.

Nhưng import không chỉ đọc chữ ký hàm. Python thực thi mã cấp mô-đun khi nạp mô-đun lần đầu trong quy trình import thông thường. Nếu có lệnh in ở ngoài mọi hàm, việc import cũng có thể in. Ta cần tách phần định nghĩa để tái sử dụng khỏi phần minh họa chỉ chạy khi gọi trực tiếp tệp.

```text
Chạy trực tiếp scoring.py
__name__ là "__main__" → chạy phần minh họa

Import scoring từ tệp khác
__name__ là "scoring" → dùng định nghĩa, bỏ phần minh họa được bảo vệ
```

Biến `__name__` do môi trường thực thi cung cấp. Điều kiện bên dưới cho phép một tệp vừa dùng làm mô-đun, vừa chạy như chương trình nhỏ để minh họa.

## Theo dõi một lần chạy

```python
def award(score):
    return score + 5

if __name__ == "__main__":
    print(award(10))
```

```text
15
```

Chạy tệp trực tiếp, điều kiện đúng và màn hình in 15. Khi một tệp khác import nó, Python vẫn đọc và thực thi các câu lệnh cấp mô-đun cần thiết để tạo hàm, rồi bỏ qua thân điều kiện main.

## Import mô-đun chuẩn rồi gọi qua tên mô-đun

Một cách đọc import ít gây nhầm là giữ tên mô-đun làm tiền tố. Ví dụ dùng mô-đun `math` có sẵn, nên không cần chuẩn bị tệp phụ. Chương trình cũng có một hàm `main` để giữ phần khởi động riêng.

```python
import math

def main():
    print(math.sqrt(81))

if __name__ == "__main__":
    main()
```

```text
9.0
```

`math.sqrt` là hàm lấy căn bậc hai, trả số thực 9.0. Bạn nhìn tiền tố để biết hàm đến từ đâu. Nếu tệp này được import, định nghĩa `main` vẫn có, nhưng lời gọi được bảo vệ không tự chạy. Chỉ dùng tên mô-đun chuẩn ở đây để minh họa tổ chức, chưa mở một chủ đề toán mới.

## Điều kiện này không làm hàm biến mất khi import

Dòng `def award` nằm ngoài phần bảo vệ nên được thực hiện trong cả hai cách sử dụng, tạo hàm để nơi khác gọi. Chỉ lời gọi in kết quả nằm bên trong `if __name__ == "__main__"`. Nếu đặt cả định nghĩa hàm vào nhánh ấy, nơi import sẽ không có cùng giao diện như bạn dự định.

Khi chương trình lớn hơn, ta thường gom phần chạy chính vào hàm `main()` rồi gọi nó trong nhánh bảo vệ. Như vậy tham số và biến tạm của quá trình chạy cũng được giữ trong phạm vi hàm thay vì rải khắp mô-đun.

## Đường dẫn và tên tệp ảnh hưởng import

`import scoring` dùng tên mô-đun, không viết đuôi `.py`. Python tìm theo đường dẫn tìm kiếm mô-đun của môi trường đang chạy. Khi hai tệp cùng nằm trong một thư mục đơn giản, việc thử rất thuận tiện; dự án nhiều thư mục cần cấu trúc package rõ ràng hơn.

Tránh đặt tệp của mình trùng tên mô-đun chuẩn đang cần, như `json.py` hoặc `csv.py`. Python có thể tìm thấy tệp của bạn trước thư viện mong muốn, tạo lỗi khó hiểu. Cũng tránh `from module import *` khi chưa có lý do cụ thể, vì người đọc khó biết một tên đến từ đâu.

Import thông thường dùng lại mô-đun đã nạp trong cùng tiến trình. Nó không tự chạy lại toàn bộ tệp mỗi lần gặp một dòng import khác. Khi bạn sửa tệp và chạy lại chương trình từ đầu, tiến trình mới sẽ nạp mã mới. Bài tiếp theo xem cách bảo đảm chương trình đang chạy trong đúng môi trường Python của dự án.
