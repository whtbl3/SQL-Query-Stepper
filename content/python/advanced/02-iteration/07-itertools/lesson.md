---
schema_version: 1
title: "Nối, lấy một phần và chia lô với itertools"
description: "Kết hợp các nguồn và chia dữ liệu mà chỉ lấy mục khi cần."
id: python-advanced-itertools
order: 7
status: published
estimated_minutes: 30
time_breakdown:
  reading: 12
  practice: 13
  quiz: 5
prerequisites: ["python-advanced-generators"]
runtime_target: CPython 3.12
---

# Nối, lấy một phần và chia lô với itertools

## Dùng lại những thao tác duyệt thường gặp

Khi xử lý nhiều nguồn, bạn thường lặp lại ba việc, nối các mục từ nhiều nơi, xem một phần đầu và gom thành nhóm nhỏ. Có thể tự viết vòng lặp cho từng việc, nhưng nhiều đoạn sẽ chỉ quản lý vị trí và đếm số mục thay vì thể hiện ý nghĩa công việc.

`itertools` cung cấp các công cụ ghép iterator. Trong bài này, `chain` nối nguồn theo thứ tự, `islice` lấy một đoạn theo vị trí và `batched` gom các mục thành tuple theo kích thước lô. `batched` có trong Python 3.12, đúng phiên bản mục tiêu của gói học.

```text
["A", "B"] + ["C", "D", "E"]
        ↓ chain, chưa ghép thành list mới
Luồng A → B → C → D → E
        ↓ islice(..., 2)
Xem trước A, B; luồng gốc còn C, D, E
```

Điểm cần thấy là việc xem trước cũng tiêu thụ nguồn. Không có con mắt đứng ngoài iterator để nhìn mà không làm nó tiến. Nếu cần xử lý lại phần đã xem, bạn phải giữ phần đó rồi ghép trở lại hoặc chọn một thiết kế nguồn khác.

Ví dụ lưu hai mục đầu vào `preview`, sau đó dùng `chain(preview, stream)` để luồng xử lý cuối vẫn có đủ A đến E. Việc giữ bộ nhớ chỉ dành cho phần xem trước có giới hạn.

## Theo dõi một lần chạy

```python
from itertools import batched, chain, islice
first = ["A", "B"]
second = ["C", "D", "E"]
stream = chain(first, second)
preview = list(islice(stream, 2))
print("Preview:", preview)
for batch in batched(chain(preview, stream), 2):
    print(batch)
```

```text
Preview: ['A', 'B']
('A', 'B')
('C', 'D')
('E',)
```

islice lấy A và B từ stream. Lúc này stream tiếp tục ở C. Ví dụ dùng chain lần nữa để đưa hai mục đã xem vào đầu luồng xử lý. Kết quả có các lô A B, C D và E.

## Groupby gom các đoạn liền nhau

Tên `groupby` dễ làm người mới nghĩ mọi giá trị giống nhau trong nguồn sẽ được gom chung. Ví dụ đặt A ở hai đoạn cách nhau bởi B để lộ đúng quy tắc. Ta chuyển từng nhóm thành list ngay khi đang đọc nhóm đó.

```python
from itertools import groupby

for key, group in groupby(["A", "A", "B", "A"]):
    print(key, list(group))
```

```text
A ['A', 'A']
B ['B']
A ['A']
```

Có hai nhóm A riêng. Nếu muốn gom tất cả A, cần chọn cách tổ chức dữ liệu khác, chẳng hạn sắp xếp theo khóa khi việc đổi thứ tự phù hợp. Các group iterator còn dùng chung nguồn phía sau; hãy tiêu thụ hoặc lưu nhóm cần giữ trước khi chuyển quá xa sang nhóm kế tiếp.

## Lô cuối không nhất thiết đủ kích thước

Chia năm mục thành lô hai tạo `('A', 'B')`, `('C', 'D')` và `('E',)`. Lô cuối ngắn hơn là hành vi bình thường của `batched` trong Python 3.12. Nếu công việc bắt buộc mọi lô đủ mục, bạn phải định nghĩa cách xử lý phần dư. Kích thước lô phải là số nguyên dương phù hợp API.

`islice` hoạt động bằng cách tiến trên iterator chứ không nhảy ngẫu nhiên như truy cập vị trí trong list. Bỏ qua nhiều mục đầu vẫn phải tiêu thụ chúng. Nó cũng không cung cấp cách lấy chỉ số âm từ cuối một luồng chưa biết độ dài.

## Biết thêm công cụ mà không học thuộc cả danh mục

`pairwise` tạo các cặp mục kế tiếp, hữu ích khi so hai lần đo liên tiếp. `accumulate` cung cấp các kết quả tích lũy theo từng bước. `groupby` gom những mục có khóa giống nhau **liền kề**, không tự gom mọi mục cùng khóa đang rải rác trong nguồn. Nếu muốn nhóm toàn cục, cần tổ chức thứ tự hoặc dùng cách tổng hợp khác.

`tee` tạo các iterator để tiêu thụ độc lập về mặt giao diện, nhưng có thể phải đệm dữ liệu khi một bên chạy xa hơn bên kia. Nó không phải cách nhân đôi một nguồn không mất bộ nhớ. Các nguồn vô hạn như `count` cần được giới hạn khi dùng trong công việc hữu hạn; chuyển chúng trực tiếp thành list sẽ không hoàn thành.

Không cần nhớ mọi hàm trước khi dùng. Hãy nhận ra bài toán “nối”, “lấy một phần”, “chia lô” rồi tra đúng công cụ và giới hạn của nó. Bài quản lý ngữ cảnh tiếp theo tập trung vào việc bảo đảm tài nguyên được dọn đúng lúc khi những quy trình này kết thúc hoặc gặp lỗi.
