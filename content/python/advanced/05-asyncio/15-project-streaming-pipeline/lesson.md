---
schema_version: 1
title: "Dự án xử lý bản ghi theo lô"
description: "Đọc từng dòng, giới hạn tác vụ đang chạy và giữ thứ tự kết quả."
id: python-advanced-project-streaming-pipeline
order: 15
status: published
estimated_minutes: 55
time_breakdown:
  reading: 15
  practice: 34
  quiz: 6
prerequisites: ["python-advanced-timeouts"]
runtime_target: CPython 3.12
---

# Dự án xử lý bản ghi theo lô

## Không cần giữ cả nguồn và không cần chạy mọi việc cùng lúc

Một nguồn bản ghi lớn có thể gồm các dòng trống, khoảng trắng thừa và nhiều mục cần xử lý độc lập. Nếu đọc hết vào danh sách rồi tạo một task cho từng mục, chương trình có thể giữ quá nhiều dữ liệu và tạo quá nhiều công việc đang chờ cùng lúc.

Ta muốn làm sạch theo nhu cầu, giới hạn số mục hoạt động và vẫn in kết quả theo thứ tự đầu vào. Ba yêu cầu này thuộc ba phần khác nhau, generator cho luồng dữ liệu, `batched` cho nhóm hữu hạn và TaskGroup cho vòng đời các tác vụ trong nhóm.

```text
Nguồn dòng
    ↓ strip từng dòng khi được yêu cầu
Bỏ dòng rỗng
    ↓ batched(..., 2)
Một lô tối đa 2 mã
    ↓ TaskGroup
Các tác vụ trong lô cùng có thể tiến hành
    ↓ chờ nhóm xong
In kết quả theo thứ tự lô
    ↓
Mới lấy lô tiếp theo
```

Ví dụ dùng phép chuyển chữ thường và `sleep(0)` để mô phỏng một bước xử lý có thể nhường quyền. Nó không chứng minh async nhanh hơn cho chuyển chữ thường; thao tác CPU nhỏ này vốn không cần async. Ta chọn nó để không phụ thuộc mạng mà vẫn quan sát được cấu trúc điều phối.

Nguồn mẫu là list nhỏ để đọc toàn bộ ví dụ. Cấu trúc xử lý nhận iterable nên có thể dùng nguồn dòng khác, miễn nguồn còn hợp lệ trong thời gian tiêu thụ và thao tác lấy dòng không gây chặn không phù hợp với ứng dụng.

## Theo dõi một lần chạy

```python
import asyncio
from itertools import batched

async def transform(code):
    await asyncio.sleep(0)
    return code.lower()

async def process(lines):
    cleaned = (line.strip() for line in lines)
    for batch in batched((code for code in cleaned if code), 2):
        async with asyncio.TaskGroup() as group:
            tasks = [group.create_task(transform(code)) for code in batch]
        for task in tasks:
            print(task.result())

asyncio.run(process(["B\n", "\n", "A\n", "C\n"]))
```

```text
b
a
c
```

Bản ghi trống bị bỏ khi iterator đi qua. Lô đầu có B và A. Nhóm hoàn tất rồi chương trình in b và a. Sau đó mới kéo lô C và in c, dù lô đó có một mục.

## Luồng chỉ có khoảng trắng không tạo tác vụ

Trước khi ghép bất đồng bộ, ta có thể kiểm tra riêng phần làm sạch và chia lô. Đây là một ranh giới có kết quả xác định, không cần event loop. Nếu không có mã hợp lệ thì cũng không có lô để tạo task.

```python
from itertools import batched

lines = [" \n", "\t", ""]
cleaned = (line.strip() for line in lines)
batches = batched((code for code in cleaned if code), 2)
print(list(batches))
```

```text
[]
```

Danh sách lô rỗng là kết quả đúng, không phải lỗi cần chèn một task giả để “chạy cho đủ”. Tách những phần thuần xử lý dữ liệu như vậy giúp kiểm tra pipeline rõ ràng hơn. Sau khi chúng đúng, ta mới kiểm tra việc lập lịch, thứ tự kết quả và phản ứng khi một tác vụ thất bại.

## Theo dõi nguồn mẫu đến kết quả cuối

Dòng `"B\n"` thành `"B"`. Dòng chỉ có xuống dòng trở thành chuỗi rỗng và bị loại. Dòng A cùng B tạo lô đầu; C tạo lô cuối chỉ có một mục. Mỗi task trả mã viết thường. Duyệt danh sách task sau khi nhóm hoàn tất giữ thứ tự b, a, c, dù thứ tự hoàn tất thực tế có thể khác.

Comprehension tạo task chỉ áp dụng cho một lô hiện tại. Điều đó giới hạn tối đa hai task của pipeline này trong nhóm đang xử lý, không phải giới hạn mọi task có thể tồn tại trong toàn bộ ứng dụng. Các đối tượng nguồn bên ngoài vẫn có thể giữ bộ nhớ riêng, nên không tuyên bố toàn chương trình chỉ dùng bộ nhớ cho hai dòng.

## Lựa chọn này có một đánh đổi rõ ràng

Chương trình chờ cả lô xong rồi mới lấy lô kế tiếp. Nếu một mục trong lô chậm, chỗ đã rảnh của mục khác chưa được lấp ngay. Cách chia lô đổi một phần khả năng tận dụng liên tục lấy sự đơn giản về thứ tự, bộ nhớ và xử lý lỗi. Khi cần tải liên tục, thiết kế hàng đợi và worker có giới hạn có thể phù hợp hơn, nhưng đó là một bước kiến trúc khác.

Nếu một task gây lỗi, quy tắc TaskGroup áp dụng và bài này không hứa tự bỏ qua bản ghi ấy. Nếu thêm thời hạn, hãy xác định timeout cho từng tác vụ hay cả lô, vì hai lựa chọn có ý nghĩa khác nhau. Nếu nguồn là tệp, nơi mở phải giữ tệp mở cho đến khi `process` hoàn tất.

Bộ ví dụ đi kèm kiểm tra nguồn rỗng, các dòng trắng, lô cuối ngắn và thứ tự kết quả. Chúng xác nhận những hành vi đã nêu, không phải phép đo hiệu năng hay kiểm chứng dịch vụ mạng thật.

Qua ba cấp, bạn đã đi từ dữ liệu và câu lệnh đến tổ chức chương trình, rồi hiểu cách đối tượng, iterator và task phối hợp. Khi phát triển thêm, hãy tiếp tục bắt đầu từ yêu cầu, xác định trách nhiệm và chọn cơ chế Python giải quyết đúng phần việc đó.
